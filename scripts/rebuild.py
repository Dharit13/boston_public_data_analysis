"""Verify release inputs, recompute results and render all eight briefings."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
# Run 311 before Public Works, which reads its legacy comparison figures.
PIPELINES = {
    "311-service-requests": ["analyze_311"],
    "fire-incidents": ["analyze_fire", "timeline_areas", "timeline_fire_loss"],
    "crime-incidents": ["analyze_crime"],
    "employee-earnings": ["analyze_earnings"],
    "vision-zero": ["analyze_vision_zero"],
    "building-permits": ["analyze_permits"],
    "food-safety": ["analyze_food"],
    "public-works": ["build_pw_code_table", "audit_pw_dump", "analyze_public_works"],
}


def verify_sources(folder):
    manifest = json.loads((ROOT / "sources.json").read_text())
    if set(manifest) != set(PIPELINES):
        raise ValueError("Source manifest does not match the analyses")
    errors = []
    count = 0
    for sources in manifest.values():
        for name, source in sources.items():
            path = folder / name
            if not path.is_file():
                errors.append(f"Missing {path}")
                continue
            with path.open("rb") as f:
                if (
                    path.stat().st_size != source["size"]
                    or hashlib.file_digest(f, "sha256").hexdigest() != source["sha256"]
                ):
                    errors.append(f"Different extract for {path}")
            count += 1
    if errors:
        raise SystemExit(
            "\n".join(
                errors
                + [
                    "Use files matching sources.json or --publish-only for the saved results."
                ]
            )
        )
    print(f"Verified {count} inputs in {folder}", flush=True)


def run(folder, script, env, check=False):
    print(f"{folder}/{script}.py", flush=True)
    command = [sys.executable, script + ".py"]
    if check:
        command.append("--check")
    subprocess.run(
        command, check=True, cwd=ROOT / folder, env=env, stdout=subprocess.DEVNULL
    )


def compute(folder, env, check):
    verify_sources(folder)
    with TemporaryDirectory(prefix="boston-results-") as tmp:
        scratch = Path(tmp)
        analysis_env = dict(env, BOSTON_ANALYSIS_OUT=tmp, BOSTON_DATA_DIR=str(folder))
        results = {}
        for project, scripts in PIPELINES.items():
            before = set(scratch.glob("*.json"))
            for script in scripts:
                run(project, script, analysis_env)
            outputs = set(scratch.glob("*.json")) - before
            if len(outputs) != len(scripts):
                raise RuntimeError(f"Unexpected results for {project}: {outputs}")
            for output in outputs:
                target = ROOT / project
                if output.name != "pw_code_table.json":
                    target = target / "outputs"
                results[output] = target / output.name
        for output, path in results.items():
            if check:
                if not path.is_file() or path.read_bytes() != output.read_bytes():
                    raise SystemExit(f"Result differs from recomputation: {path}")
            else:
                path.parent.mkdir(exist_ok=True)
                shutil.copyfile(output, path)
        print(
            f"{len(results)} results {'verified' if check else 'rebuilt'}", flush=True
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=os.environ.get("BOSTON_DATA_DIR", ROOT / "data/raw"),
    )
    parser.add_argument(
        "--publish-only",
        action="store_true",
        help="Use the saved JSON without raw data",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail on differences without changing tracked files",
    )
    args = parser.parse_args()
    env = os.environ.copy()
    env.pop("BOSTON_ANALYSIS_OUT", None)
    if not args.publish_only:
        compute(args.data_dir.expanduser().resolve(), env, args.check)
    for project in PIPELINES:
        run(project, "publish", env, args.check)
    for script in ["publish_home", "publish_quality", "publish_canvases"]:
        run("scripts", script, env, args.check)
    print("All eight briefings " + ("verified" if args.check else "rebuilt"))


if __name__ == "__main__":
    main()
