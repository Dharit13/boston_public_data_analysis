"""Run every project suite in isolation and verify the published edition."""

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.rebuild import PIPELINES, ROOT


class ProjectSuites(unittest.TestCase):
    """Directories have hyphens and independent modules named common.py."""


def project_suite(project):
    def test(self):
        env = os.environ.copy()
        env.pop("BOSTON_ANALYSIS_OUT", None)
        env["BOSTON_DATA_DIR"] = str(
            Path(env.get("BOSTON_DATA_DIR", ROOT / "data/raw")).resolve()
        )
        tests = list((ROOT / project).glob("test*.py"))
        self.assertTrue(tests, f"No tests found for {project}")
        subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-v"],
            cwd=ROOT / project,
            env=env,
            check=True,
        )

    return test


for project in PIPELINES:
    setattr(ProjectSuites, "test_" + project.replace("-", "_"), project_suite(project))


def chart(slug, key):
    data = (ROOT / "docs" / slug / "data.js").read_text().split(" = ", 1)[1].strip()
    return json.loads(data.removesuffix(";"))[key]


class ReleaseTests(unittest.TestCase):
    def test_compact_currency_keeps_original_amounts(self):
        from scripts.briefing import amount_html

        for text, short, numeric in [
            ("$1,551,892,383.46", "$1.55B", "1551892383.46"),
            ("$183,319,196.79", "$183.32M", "183319196.79"),
            ("$4,050,220", "$4.05M", "4050220"),
            ("−$1,000,000.00", "−$1.00M", "-1000000.00"),
        ]:
            rendered = amount_html(text)
            self.assertIn(f">{short}</data>", rendered)
            self.assertIn(f'value="{numeric}"', rendered)
            self.assertIn(f'title="{text}"', rendered)
        self.assertEqual(amount_html("$90,581.58"), "$90,581.58")
        self.assertEqual(amount_html("A & B < $2.4M"), "A &amp; B &lt; $2.4M")

    def test_discovery_and_sources(self):
        sources = json.loads((ROOT / "sources.json").read_text())
        self.assertEqual(set(sources), set(PIPELINES))
        self.assertEqual(
            {p.parent.name for p in ROOT.glob("*/test*.py")}, set(PIPELINES)
        )
        self.assertEqual(len(sources), 8)
        self.assertEqual(len({f for files in sources.values() for f in files}), 50)
        for files in sources.values():
            for source in files.values():
                self.assertGreater(source["raw_rows"], 0)
                self.assertRegex(source["resource_id"], r"^[a-f0-9-]{36}$")
                self.assertGreater(source["size"], 0)
                self.assertRegex(source["sha256"], r"^[0-9a-f]{64}$")

    def test_charts_use_correct_years_and_units(self):
        for slug, key, year, total in [
            ("earnings", "rowCounts", 2025, 25397),
            ("fire", "cVol", 2024, 59890),
            ("crime", "cVol", 2025, 81162),
            ("311", "cVolume", 2025, 276093),
            ("building-permits", "appealCounts", 2025, 783),
            ("vision-zero", "fatalities", 2025, 13),
            ("public-works", "cVolume", 2025, 63226),
        ]:
            with self.subTest(slug=slug):
                spec = chart(slug, key)
                self.assertEqual(spec["labels"][-1], year)
                self.assertEqual(spec["series"][0]["data"][-1], total)
        self.assertEqual(
            chart("building-permits", "appealCounts")["series"][1]["data"][-1], 906
        )
        self.assertEqual(
            chart("311", "cOutcomes")["series"][0]["data"],
            [164579, 22936, 18326, 70252],
        )
        self.assertEqual(chart("vision-zero", "hour")["series"][0]["data"][17], 210)
        food = json.loads((ROOT / "food-safety/outputs/food_stats.json").read_text())[
            "y2025"
        ]
        self.assertEqual(
            (food["n"], food["fails"], food["fail_rate"]), (12024, 5003, 41.6)
        )

    def test_public_works_reuses_311_totals(self):
        service = json.loads(
            (ROOT / "311-service-requests/outputs/311_briefing_stats.json").read_text()
        )
        works = json.loads((ROOT / "public-works/outputs/pw_stats.json").read_text())
        self.assertEqual(service["overlap_311"], works["overlap_311"])
        self.assertEqual(works["overlap_311"]["y2025_snow_family"], 7297)
        self.assertEqual(sum(service["hour_2025"]), service["y2025"]["n"])

    def test_all_generated_views_are_current(self):
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/rebuild.py"),
                "--publish-only",
                "--check",
            ],
            check=True,
        )
