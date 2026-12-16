"""Render the site index and the summary table in the repository README."""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path

if __package__:
    from .briefing import amount_html, amount_text, money
else:
    from briefing import amount_html, amount_text, money

ROOT = Path(__file__).resolve().parents[1]


# The second route for each briefing opens the evidence behind its main caveat.
QUALITY_NOTES = {
    "earnings": ("checks", "Gross pay and component differences"),
    "fire": ("notes", "How repeated incident IDs affect fire counts"),
    "crime": ("notes", "Bicycle injuries and low daily report counts"),
    "311": ("combined", "How services are matched across the two systems"),
    "vision-zero": ("modes", "How the City counts fatal incidents"),
    "building-permits": (
        "values-detail",
        "Repeated estimates and unusual permit values",
    ),
    "food-safety": ("summary", "How administrative events affect the failure rate"),
    "public-works": ("overview", "Which codes count toward each ticket category"),
}


def load(project, filename):
    return json.loads((ROOT / project / "outputs" / (filename + ".json")).read_text())


def day(iso):
    value = date.fromisoformat(iso)
    return f"{value:%b} {value.day}, {value.year}"


def briefings():
    pay = load("employee-earnings", "earnings_stats")["annual"][-1]
    fire_data = load("fire-incidents", "fire_briefing_stats")
    fire = fire_data["y2024"]
    recent_fire = fire_data["recent_periods"][-1]
    crime = load("crime-incidents", "crime_briefing_stats")
    service = load("311-service-requests", "311_briefing_stats")
    sla = service["on_time_2025"]
    combined = service["combined"]
    earlier, later = combined["periods"]
    vision = load("vision-zero", "vision_zero_stats")
    permits = load("building-permits", "permits_stats")
    food_data = load("food-safety", "food_stats")
    food = food_data["y2025"]
    pw = load("public-works", "pw_stats")
    return [
        (
            "employee-earnings",
            "earnings",
            "Employee earnings",
            f"Latest annual report · {pay['year']}",
            f"In 2025, {pay['rows']:,} payroll rows totaled {money(pay['gross'])}. Median gross pay per row was {money(pay['median'])}.",
        ),
        (
            "fire-incidents",
            "fire",
            "Fire incidents",
            f"Latest partial period · {day(recent_fire['first'])} – {day(recent_fire['last'])}",
            f"In 2024, {fire['fires']:,} of {fire['n']:,} primary incidents in mapped ZIP codes were fires. The 2025 and 2026 files have gaps.",
        ),
        (
            "crime-incidents",
            "crime",
            "Police reports",
            f"Reports through {day(crime['y2026_ytd']['through'])}",
            f"The 2025 files contain {crime['y2025']['n']:,} distinct report IDs and {crime['shootings']['by_year'][-1]['n']:,} shooting victims. Report counts were unusually low on {len(crime['quality']['low_days_2024'])} days in 2024.",
        ),
        (
            "311-service-requests",
            "311",
            "311 service requests",
            f"Legacy through {day(service['y2026_ytd']['last_day'])} · New through {day(service['new_system_2026']['last_day'])}",
            f"Across {len(combined['services'])} matched services, January–November requests totaled "
            f"{earlier['total']:,} in {earlier['year']} and {later['total']:,} in {later['year']}. "
            f"In 2025, {sla['ontime_pct']}% of eligible legacy requests closed on time.",
        ),
        (
            "vision-zero",
            "vision-zero",
            "Vision Zero",
            f"Dispatches through {day(vision['date_span']['crashes']['max'])} · Last fatal incident {day(vision['date_span']['fatalities']['max'])}",
            f"Boston recorded {vision['y2025']['n']:,} crash dispatches and {vision['fatal_incidents_2025']} fatal incidents in 2025. Each incident counts once, regardless of the number of people involved.",
        ),
        (
            "building-permits",
            "building-permits",
            "Building permits",
            f"Permits through {day(permits['quality']['permit_max'])} · Appeals through {day(permits['quality']['zba_max'])}",
            f"Boston issued {permits['y2025']['n']:,} permits in 2025. The zoning tracker separately records {permits['zba_2025']['n']:,} appeal IDs on {permits['zba_2025']['tracker_rows']:,} rows.",
        ),
        (
            "food-safety",
            "food-safety",
            "Food safety",
            f"Inspections through {day(food_data['quality']['insp_max'])}",
            f"In 2025, {food['fails']:,} of {food['n']:,} pass/fail outcomes were failures ({food['fail_rate']}%). Administrative events are excluded.",
        ),
        (
            "public-works",
            "public-works",
            "Public Works",
            f"Ticket records through {day(pw['quality']['citation_max'])}",
            f"The first recorded status places {pw['y2025']['n']:,} non-void tickets in 2025. Across all years, {pw['open_caseload']['n']:,} tickets were open at extraction.",
        ),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    cards = []
    notes = []
    rows = []
    for project, slug, title, coverage, text in briefings():
        cards.append(
            f'<a class="home-card" href="{slug}/"><h2>{escape(title)}</h2>\n'
            f"<p>{amount_html(text)}</p><small>{escape(coverage)}</small></a>"
        )
        tab, note = QUALITY_NOTES[slug]
        notes.append(
            f'<li><a href="{slug}/#tab={tab}"><strong>{escape(title)}</strong> {escape(note)}</a></li>'
        )
        (summary,) = (ROOT / project).glob("boston-*-summary.md")
        rows.append(
            f"| [{title}]({project}/) | {amount_text(text)} | [Summary]({summary.relative_to(ROOT).as_posix()}) |"
        )
    sources = json.loads((ROOT / "sources.json").read_text())
    dates = {
        entry["downloaded"] for files in sources.values() for entry in files.values()
    }
    (downloaded,) = dates
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Boston public data analysis</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<main class="wrap">
<h1>Boston public data analysis</h1>
<p class="subtitle">Eight briefings from City of Boston open data · Data downloaded {day(downloaded)}</p>
<div class="quality-overview">
<p>Annual comparisons use full years. Each card shows where its records end.</p>
<a href="quality/">Data quality dashboard <span aria-hidden="true">→</span></a>
</div>
<div class="home-cards">
{chr(10).join(cards)}
</div>
<section aria-labelledby="quality">
<h2 id="quality">Data quality notes</h2>
<ul class="quality-links">
{chr(10).join(notes)}
</ul>
</section>
<p class="sources"><a href="https://github.com/Dharit13/boston_public_data_analysis">Methods, source files and tests</a> · <a href="https://data.boston.gov/">Analyze Boston</a></p>
</main>
</body>
</html>
"""
    readme = ROOT / "README.md"
    before, begin, rest = readme.read_text().partition("<!-- findings -->")
    _, end, after = rest.partition("<!-- /findings -->")
    if not begin or not end:
        raise ValueError("Missing README findings markers")
    markdown = (
        before
        + begin
        + "\n| Analysis | Findings | Tables |\n| --- | --- | --- |\n"
        + "\n".join(rows)
        + "\n"
        + end
        + after
    )
    for path, content in [(ROOT / "docs/index.html", page), (readme, markdown)]:
        if args.check:
            if path.read_text() != content:
                raise SystemExit(f"Stale {path}")
        else:
            path.write_text(content)


if __name__ == "__main__":
    main()
