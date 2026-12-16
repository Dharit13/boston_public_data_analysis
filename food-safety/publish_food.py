"""Render every published food view from the same aggregate dataset."""
from datetime import date
import json
import os
from pathlib import Path

URL = "https://dharit13.github.io/boston_public_data_analysis/food-safety/"
DICTIONARY = "https://data.boston.gov/api/3/action/datastore_search?resource_id=a1d30fd7-6b66-485a-8c05-00318634c012"


def hour_label(hour):
    return f"{hour % 12 or 12} {'a.m.' if hour < 12 else 'p.m.'}"


def headline(s):
    current, base = s["y2025"], s["y2019"]
    return (f"In 2025, Boston recorded {current['n']:,} pass/fail outcomes. "
            f"Of these, {current['fails']:,} failed ({current['fail_rate']:.1f}%), "
            f"compared with {base['fails']:,} of {base['n']:,} ({base['fail_rate']:.1f}%) in 2019.")


def clock(s):
    hours = s["hour_2025"]
    peak = max(hours)
    return (f"The busiest hour for recording results began at {hour_label(hours.index(peak))} "
            f"Boston time ({peak:,} events).")


def denominator_note(s):
    annual = {row["year"]: row for row in s["by_year"]}
    prior, spike = annual[2021], annual[2022]
    return (
        f"The failure share was {prior['fail_rate']:.1f}% in 2021. In 2022, "
        f"{spike['fails']:,} of {spike['n']:,} pass/fail outcomes failed "
        f"({spike['fail_rate']:.1f}%). Dividing those failures by all "
        f"{spike['events']:,} events would give {100 * spike['fails'] / spike['events']:.1f}%. "
        f"That denominator includes {spike['not_required']:,} records where no inspection was required."
    )


def legacy_pass_note(s):
    affected = [r for r in s["by_year"] if r["results"].get("Pass")]
    if not affected:
        return ""
    total = sum(r["results"]["Pass"] for r in affected)
    note = (
        f"The {total:,} events coded Pass from {affected[0]['year']} through {affected[-1]['year']} "
        "appear in Other events. The City’s dictionary lists HE_Pass and HE_Filed as passing codes. "
        "It does not define the older Pass label."
    )
    for r in affected:
        extra = r["results"]["Pass"]
        revised = r["n"] + extra
        rate = round(100 * r["fails"] / revised, 1)
        if rate != r["fail_rate"]:
            note += (
                f" Including the {extra:,} events coded Pass in {r['year']} would increase the "
                f"denominator from {r['n']:,} to {revised:,} and lower the failure share "
                f"from {r['fail_rate']:.1f}% to {rate:.1f}%."
            )
    return note


def intro(s):
    current = s["y2025"]
    cards = [
        (f"{current['n']:,}", "Pass/fail outcomes"),
        (f"{current['passes']:,}", "Passes, including minor violations"),
        (f"{current['fails']:,}", "Failures"),
        (f"{current['fail_rate']:.1f}%", "Failure share"),
    ]
    metrics = "\n".join(f'<div class="stat"><div class="stat-val">{v}</div>'
                        f'<div class="stat-label">{k}</div></div>' for v, k in cards)
    return f"""<h2>Food inspection outcomes in 2025</h2>
<p>{headline(s)}</p>
<div class="stats">{metrics}</div>
<p>The full file contains {current['events']:,} result events for 2025. We report the
{current['events'] - current['n']:,} records without a pass or failure separately.
{clock(s)}</p>"""


def ranked_table(header, rows):
    preview = "\n".join([header, *rows[:10]])
    if len(rows) <= 10:
        return preview
    more = "\n".join([header, *rows[10:]])
    return (f"{preview}\n\n<details><summary>Show remaining {len(rows)-10} of {len(rows)} rows</summary>"
            f"\n\n{more}\n\n</details>")


def summary(s):
    q, y, ytd = s["quality"], s["y2025"], s["y2026_ytd"]
    sev = s["fail_severity"]["y2025"]
    trend = "\n".join(
        f"| {r['year']} | {r['events']:,} | {r['not_required']:,} | {r['other']:,} | "
        f"{r['n']:,} | {r['passes']:,} | {r['fails']:,} | {r['fail_rate']:.1f}% |"
        for r in s["by_year"]
    )
    patterns = "\n".join(
        f"| {w['year']}{' YTD' if w['ytd'] else ''} | {w['active_with_outcomes']:,} | "
        f"{w['always_pass_n']:,} | {w['repeat_n']:,} |"
        for w in s["place_windows"].values()
    )
    codes = ranked_table("| Code | Events |\n| --- | ---: |",
                         [f"| `{v['label']}` | {v['value']:,} |" for v in s["results_2025"]])
    reasons = ranked_table(
        "| Two- or three-star failed check | Failed outcomes in 2025 |\n| --- | ---: |",
        ["| " + r["label"].replace("|", r"\|") + f" | {r['value']:,} |" for r in sev["top_major"]])
    zips = sorted((r for r in s["fail_rate_zip_year"]
                   if r["year"] == 2025 and r["inspections"] >= 80),
                  key=lambda r: (-r["inspections"], r["zip"]))
    table = ranked_table(
        "| ZIP | Approximate area | Outcomes | Failures | Failure share |\n| --- | --- | ---: | ---: | ---: |",
        [f"| {r['zip']} | {r['neighborhood']} | {r['inspections']:,} | "
         f"{r['fails']:,} | {r['fail_rate']:.1f}% |" for r in zips])
    return f"""# Boston food inspection outcomes

[Interactive briefing]({URL}) · [Reproduction instructions](README.md) · [City result dictionary]({DICTIONARY})

**{headline(s)}** The volume of pass/fail outcomes rose {s['vs_2019']['insp_pct']:.1f}% and the failure share rose {s['vs_2019']['fail_change_pp']:.1f} percentage points. A business can have several inspections, including follow-ups. These numbers describe recorded outcomes and cannot establish the share of businesses that are unsafe.

## Why the denominator matters

The City recorded {y['events']:,} result events in 2025. There were {y['passes']:,} passes, including {y['results']['HE_Filed']:,} passes with minor violations. The {y['events'] - y['n']:,} events outside the pass/fail calculation include hearings, closures and records where no inspection was required.

{denominator_note(s)}

| Year | All events | No inspection required | Other events | Pass/fail outcomes | Pass | Fail | Failure share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{trend}

{legacy_pass_note(s)}

Through **{date.fromisoformat(q['insp_max']):%d %B %Y}**, the partial 2026 extract includes {ytd['events']:,} events, {ytd['n']:,} pass/fail outcomes and {ytd['fails']:,} failures. The complete-year series ends in 2025.

## What the 2025 result codes mean

Passes include `HE_Pass` and `HE_Filed`. Failures include `HE_Fail`, `HE_FailExt`, `HE_FAILNOR`, `Fail` and `Failed`. The annual table keeps `HE_NotReq` separate. Its other-events column includes all remaining codes.

{codes}

## Failed checks within failed outcomes

Of {y['fails']:,} failed outcomes, **{sev['major']:,} ({sev['major_share']:.1f}%)** had a two- or three-star check marked `Fail`. Another {sev['minor_only']:,} had only one-star failed checks among those with a star level, and {sev['unstarred']:,} had no failed starred check. Counting every high-star check regardless of status would give {sev['major_including_passed_checks']:,}. The snapshot cannot establish whether a check's status changed after inspection. This classification is an analytical description, not an official City grade.

Each description counts once per failed outcome. An outcome can include multiple descriptions.

{reasons}

## Time and geography

{clock(s)} The clock covers every event, including administrative outcomes. It cannot establish when an inspector arrived, how long a visit took or how many inspectors were needed.

The table ranks ZIP codes with at least 80 pass/fail outcomes in 2025 by outcome count. ZIP labels approximate neighborhoods. The Dorchester label covers 02121, 02122, 02124 and 02125. Each ZIP retains its own rate. Differences in inspection mix, follow-ups and reporting limit comparisons.

{table}

## License histories without business rankings

These counts cover licenses marked active in the inspection file at extraction with at least one pass/fail outcome in the window. The historical groups omit businesses that later became inactive. Comparing these counts across years would favor businesses that remained open.

| Window | Active with outcomes | Two or more passes only | Two or more failures with a failed two- or three-star check |
| --- | ---: | ---: | ---: |
{patterns}

The pass-only group requires at least two affirmative passes. A failure, closure, suspension, hearing or other unresolved result disqualifies the license. We ignore no-inspection-required records for this rule. The two groups do not exhaust the population. The separate license snapshot contains {s['active_licenses']:,} active FS and FT rows and {q['lic_distinct_name_address_zip_category']:,} distinct combinations of business name, address, ZIP and category. Rows sharing those fields can have different license dates. The snapshot lacks a license ID, so these counts do not establish the number of unique businesses. The inspection histories also cover retail and mobile food.

## Data quality

The City can revise earlier records. All years in this edition use the same inspection extract. It contains {q['insp_raw']:,} rows. We excluded {q['insp_drop']:,} rows without a usable in-range result timestamp, leaving {q['insp_kept_rows']:,}. Grouping by license and result timestamp to the second yields {q['insp_kept']:,} events from {q['insp_min']} through {q['insp_max']}. Of these, {q['events_without_violation']:,} have no recorded violation code. We flag {q['conflicting_results']:,} groups with inconsistent result codes and keep them outside the pass/fail calculation. Source timestamps with offsets are converted to America/New_York before grouping. Offset-free timestamps retain the supplied clock.
"""


def canvas(s):
    years = json.dumps([str(r["year"]) for r in s["by_year"]])
    n = json.dumps([r["n"] for r in s["by_year"]])
    rates = json.dumps([r["fail_rate"] for r in s["by_year"]])
    return f'''// Generated by analyze_food.py --publish. No local sidecar is required.
import {{ H1, H3, LineChart, Stack, Text }} from "cursor/canvas";

const years = {years};
export default function BostonFoodSafetyBriefing() {{
  return (
    <Stack gap={{16}}>
      <H1>Boston food inspection outcomes</H1>
      <Text>{headline(s)}</Text>
      <H3>Pass/fail outcomes by calendar year</H3>
      <LineChart categories={{years}} height={{220}}
        series={{[{{ name: "Outcomes", data: {n}, tone: "info" }}]}} />
      <H3>Failure share of pass/fail outcomes</H3>
      <LineChart categories={{years}} height={{220}} valueSuffix="%"
        series={{[{{ name: "Failure share", data: {rates}, tone: "warning" }}]}} />
      <Text>HE_Filed counts as passing with minor violations. Administrative results are separate.
        Repeated visits can contribute multiple outcomes per license.</Text>
      <Text>{legacy_pass_note(s)}</Text>
      <Text>{clock(s)} The clock covers all {s['y2025']['events']:,} recorded events in 2025.</Text>
      <Text>The 2026 extract ends on {s['quality']['insp_max']}. The charts show complete years only.</Text>
      <Text>Explore the aggregate filters and methodology at {URL}</Text>
    </Stack>
  );
}}
'''


def publish(stats: dict, *, check: bool = False):
    project = Path(__file__).resolve().parent
    root = project.parent
    if not check and "BOSTON_ANALYSIS_OUT" in os.environ:
        root = Path(os.environ["BOSTON_ANALYSIS_OUT"]).expanduser()
    site = root / "docs" / "food-safety"
    here = root / project.name
    template = (project / "briefing.html.in").read_text(encoding="utf-8")
    if not all(row["n"] for row in stats["by_year"]) or not stats["y2026_ytd"]["n"]:
        raise ValueError("Publication requires all reporting years and 2026 YTD")
    for marker, content in [("<!-- food:summary -->", intro(stats)),
                            ("<!-- food:denominator -->", denominator_note(stats)),
                            ("<!-- food:legacy -->", legacy_pass_note(stats))]:
        if template.count(marker) != 1:
            raise ValueError(f"Expected one {marker} in the HTML template")
        template = template.replace(marker, content)
    views = {
        site / "index.html": template,
        site / "data.js": "window.FOOD = " + json.dumps(stats, indent=2, allow_nan=False) + ";\n",
        here / "boston-food-safety-summary.md": summary(stats),
        here / "canvases" / "boston-food-safety.canvas.tsx": canvas(stats),
    }
    if check:
        stale = [str(path) for path, text in views.items()
                 if not path.is_file() or path.read_bytes() != text.encode("utf-8")]
        if stale:
            raise SystemExit("Stale food briefing. Run food-safety/publish.py to refresh " + ", ".join(stale))
        return
    for path, text in views.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
