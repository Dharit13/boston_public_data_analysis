"""Publish a static coverage dashboard from the same results as the briefings."""

import argparse
from datetime import date, timedelta
from html import escape
import json
from pathlib import Path

if __package__:
    from .briefing import NAV
    from .publish_home import QUALITY_NOTES, briefings, day, load
else:
    from briefing import NAV
    from publish_home import QUALITY_NOTES, briefings, day, load

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/quality/index.html"
# The year covered by the partial extracts, independent of the download date.
PARTIAL_LABEL = "Partial year (2026)"

# Use readable labels for the City's opaque download filenames.
LABELS = {
    "tmpzr3l5bxw": "Police reports · 2015 (partial)",
    "tmp3ochjtdc": "Police reports · 2016",
    "tmp3apxsafn": "Police reports · 2017",
    "tmpf_uzkqpk": "Police reports · 2018",
    "tmp6w6ts2d7": "Police reports · 2019",
    "tmpkd_w64k_": "Police reports · 2020",
    "tmpfap3hfze": "Police reports · 2021",
    "tmpdfeo3qy2": "Police reports · 2022",
    "tmpxjuw4lyi": "Police reports · 2023 onward",
    "tmptxprphg5": "Shooting victims",
    "tmpk63d1583": "Shots fired",
    "tmp2o7bnkk5": "Firearm recoveries",
    "tmpm7euesbm": "Fire incidents · 2014 onward",
    "2012-bostonfireincidentopendata": "Fire incidents · 2012",
    "2013-bostonfireincidentopendata": "Fire incidents · 2013",
    "employeeearningscy18full": "Payroll · 2018",
    "allemployeescy2019_feb19_20final-all": "Payroll · 2019",
    "city-of-boston-calendar-year-2020-earnings": "Payroll · 2020",
    "finalconsolidatedcy22earnings_feb2023.xlsx-sheet1": "Payroll · 2022",
    "zba-tracker": "Zoning appeals",
    "311-new-system": "311 new system",
}


def file_label(name):
    stem = Path(name).stem
    if stem.startswith("employee_"):
        stem = stem.replace("_", "-")
    if stem.startswith("employee-earnings-report-"):
        return "Payroll · " + stem[-4:]
    return LABELS.get(stem, stem.removeprefix("pw-").replace("-", " ").capitalize())


def source_line(name, entry):
    link = f"{entry['source']}/resource/{entry['resource_id']}"
    modified = entry["last_modified"]
    dates = (
        ("City updated", day(modified[:10]) if modified else "Not supplied"),
        ("Downloaded", day(entry["downloaded"])),
    )
    stamps = "".join(
        f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in dates
    )
    return (
        f'<li><a class="source-file" href="{escape(link)}">{escape(file_label(name))}</a>'
        f"<span>{entry['raw_rows']:,} rows</span><dl>{stamps}</dl></li>"
    )


def fire_gaps(periods):
    """Use contiguous observed dates. Neither a code change nor a future day is a gap."""
    if not periods:
        raise ValueError("Missing recent fire coverage")
    first_year = date.fromisoformat(periods[0]["first"]).year
    cursor = date(first_year, 1, 1)
    gaps = []
    for period in periods:
        start, end = (date.fromisoformat(period[k]) for k in ("first", "last"))
        if start < cursor or end < start or (end - start).days + 1 != period["days"]:
            raise ValueError("Inconsistent observed fire dates")
        if start > cursor:
            gaps.append((cursor.isoformat(), (start - timedelta(days=1)).isoformat()))
        cursor = end + timedelta(days=1)
    return gaps


def observations(slug):
    """Return the coverage tags, recent observations, caveat and optional deep link."""
    if slug == "earnings":
        rows = load("employee-earnings", "earnings_stats")["annual"]
        last = rows[-1]
        return (
            "annual",
            [("Payroll years", f"{rows[0]['year']}–{last['year']}")],
            f"{sum(r['rows'] for r in rows):,} payroll rows retained. "
            f"In {last['year']}, {last['gaps']:,} of {last['rows']:,} rows had a difference "
            "over $1 between gross pay and the sum of pay components. Totals use reported gross pay.",
            None,
        )
    if slug == "fire":
        data = load("fire-incidents", "fire_briefing_stats")
        periods = data["recent_periods"]
        gaps = fire_gaps(periods)
        missing = " and ".join(
            f"{day(a)} – {day(b)}" if a != b else day(a) for a, b in gaps
        )
        alert = f"No records for {missing}. " if gaps else ""
        return (
            "partial gaps" if gaps else "partial",
            [
                ("Last alarm date", day(periods[-1]["last"])),
                ("Annual trends end", "2024"),
            ],
            alert + f"Boston changed systems on {day(data['system_change'])}. "
            "We leave gaps blank and exclude partial years from the annual charts.",
            ("recent", "See the observed periods"),
        )
    if slug == "crime":
        data = load("crime-incidents", "crime_briefing_stats")
        recent = data["y2026_ytd"]
        return (
            "partial",
            [
                ("Police reports", day(recent["through"])),
                ("Shooting victims", day(recent["victims_through"])),
                ("Shots fired", day(recent["shots_through"])),
                ("Recovery counts", day(data["guns"]["span"]["max"])),
            ],
            f"{len(data['quality']['low_days_2024']):,} dates in 2024 had unusually few reports. "
            "The four sources have different reporting delays. Blank recovery counts are excluded.",
            None,
        )
    if slug == "311":
        data = load("311-service-requests", "311_briefing_stats")
        combined = data["combined"]
        linked = sum(p["linked"] for p in combined["periods"])
        return (
            "partial overlap",
            [
                ("Legacy openings", day(data["y2026_ytd"]["last_day"])),
                ("New system openings", day(data["new_system_2026"]["last_day"])),
            ],
            f"Coverage overlaps from {day(data['transition']['first_new_day'])}. "
            f"For {len(combined['services'])} matched services we use one system per service per day. "
            f"We exclude {linked:,} later linked cases as possible repeats. Some may be referrals.",
            None,
        )
    if slug == "vision-zero":
        spans = load("vision-zero", "vision_zero_stats")["date_span"]
        return (
            "partial",
            [
                ("Crash dispatches", day(spans["crashes"]["max"])),
                ("Fatal incidents", day(spans["fatalities"]["max"])),
            ],
            "Each fatal incident counts once, even when multiple people died. Jurisdictional exclusions differ, "
            "so the two files cannot establish a fatality rate per dispatch.",
            None,
        )
    if slug == "building-permits":
        q = load("building-permits", "permits_stats")["quality"]
        return (
            "partial",
            [
                ("Permits issued", day(q["permit_max"])),
                ("Zoning appeals", day(q["zba_max"])),
            ],
            f"{q['permit_duplicates']:,} repeated permit rows removed. "
            f"{q['zba_raw'] - q['zba_kept']:,} appeal rows lacked a usable date. "
            "Several tracker rows may refer to a single appeal.",
            None,
        )
    if slug == "food-safety":
        q = load("food-safety", "food_stats")["quality"]
        return (
            "partial",
            [("Inspection results", day(q["insp_max"]))],
            f"{q['insp_raw']:,} raw inspection rows yielded {q['insp_kept']:,} events. "
            f"Pass/fail comparisons exclude {q['conflicting_results']:,} events with conflicting results, "
            "as well as administrative records.",
            None,
        )
    if slug == "public-works":
        data = load("public-works", "pw_stats")
        q = data["quality"]
        opened = data["open_caseload"]
        missing = opened["n"] - sum(r["value"] for r in opened["neighborhoods"])
        return (
            "partial",
            [("Tickets first recorded", day(q["citation_max"]))],
            f"{q['void_tickets']:,} void tickets excluded. {missing:,} open tickets lack a mapped ZIP. "
            "The streetlight file is a 2016 inventory. Work zones are a separate snapshot.",
            ("quality", "Review ticket exclusions"),
        )
    raise ValueError(f"Missing coverage notes for {slug}")


def card(project, slug, title, files):
    tags, observed, caveat, target = observations(slug)
    badge = {
        "annual": "Annual files",
        "partial": PARTIAL_LABEL,
        "gaps": "Partial 2025 and 2026 · Missing periods",
        "overlap": f"{PARTIAL_LABEL} · Service overlap",
    }[tags.split()[-1]]
    tab, label = target or QUALITY_NOTES[slug]
    coverage = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in observed)
    rows = sum(e["raw_rows"] for e in files.values())
    lines = "\n".join(source_line(n, files[n]) for n in sorted(files, key=file_label))
    return f"""<article class="quality-card" id="{slug}" data-tags="{tags}" aria-labelledby="{slug}-title">
<header><h2 id="{slug}-title"><a href="../{slug}/">{escape(title)}</a></h2>
<span class="badge">{badge}</span></header>
<dl class="observations">{coverage}</dl>
<p>{escape(caveat)}</p>
<a class="note-link" href="../{slug}/#tab={tab}">{escape(label)}</a>
<details>
<summary>{len(files)} source files · {rows:,} raw rows</summary>
<ul>{lines}</ul>
</details>
</article>"""


def render():
    manifest = json.loads((ROOT / "sources.json").read_text())
    entries = [entry for files in manifest.values() for entry in files.values()]
    downloads = sorted({entry["downloaded"] for entry in entries})
    date_label = (
        day(downloads[0])
        if len(downloads) == 1
        else f"{day(downloads[0])} – {day(downloads[-1])}"
    )
    # Lead with missing records and overlap, the two exceptions to standard coverage.
    order = {"fire": 0, "311": 1}
    reports = sorted(briefings(), key=lambda row: order.get(row[1], 2))
    if {project for project, *_ in reports} != set(manifest):
        raise ValueError("The file manifest and dashboard cover different analyses")
    cards = [
        card(project, slug, title, manifest[project])
        for project, slug, title, *_ in reports
    ]
    navigation = []
    for slug, title in NAV.items():
        href = f"../{slug}/" if slug else "../"
        active = ' class="active" aria-current="page"' if slug == "quality" else ""
        navigation.append(f'<a{active} href="{href}">{escape(title)}</a>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Data quality · Boston public data analysis</title>
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="quality.css">
<script defer src="quality.js"></script>
</head>
<body>
<main class="wrap">
<nav class="nav" aria-label="Analyses">{" ".join(navigation)}</nav>
<h1>Data quality</h1>
<p class="subtitle">Compare the latest recorded dates and see where gaps or exclusions affect the figures.</p>
<dl class="totals">
<div><dt>Downloaded</dt><dd>{date_label}</dd></div>
<div><dt>Source files</dt><dd>{len(entries):,}</dd></div>
<div><dt>Raw rows</dt><dd>{sum(e["raw_rows"] for e in entries):,}</dd></div>
</dl>
<form id="quality-controls" role="search" hidden>
<label>Search analyses<input id="quality-search" type="search" placeholder="Analysis, source or issue"></label>
<label>Coverage<select id="quality-filter">
<option value="all">All coverage</option>
<option value="partial">{PARTIAL_LABEL}</option>
<option value="gaps">Missing periods</option>
<option value="overlap">Service overlap</option>
<option value="annual">Annual files</option>
</select></label>
<button id="quality-reset" type="reset">Reset</button>
</form>
<p id="quality-count" role="status">{len(cards)} analyses</p>
<section aria-label="Coverage by analysis" id="quality-cards">
{chr(10).join(cards)}
</section>
<p class="sources">Each source list distinguishes the City’s update date from our download date. Raw counts include repeated records and reference codes. A recent download can contain older data.</p>
</main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    page = render()
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text() != page:
            raise SystemExit(f"Stale {OUTPUT}")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(page)


if __name__ == "__main__":
    main()
