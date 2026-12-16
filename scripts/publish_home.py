"""Render the site index and the summary table in the repository README."""

import argparse
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(project, filename):
    return json.loads((ROOT / project / "outputs" / (filename + ".json")).read_text())


def briefings():
    pay = load("employee-earnings", "earnings_stats")["annual"][-1]
    fire = load("fire-incidents", "fire_briefing_stats")["y2024"]
    crime = load("crime-incidents", "crime_briefing_stats")
    service = load("311-service-requests", "311_briefing_stats")
    sla = service["on_time_2025"]
    vision = load("vision-zero", "vision_zero_stats")
    permits = load("building-permits", "permits_stats")
    food = load("food-safety", "food_stats")["y2025"]
    pw = load("public-works", "pw_stats")
    return [
        (
            "employee-earnings",
            "earnings",
            "Employee earnings",
            "City reports verified in December 2026",
            f"In 2025, {pay['rows']:,} payroll rows totaled ${pay['gross'] / 1e9:.3f} billion. Median gross pay per row was ${pay['median']:,.2f}.",
        ),
        (
            "fire-incidents",
            "fire",
            "Fire incidents",
            "Boston ZIP codes · 2012–2024",
            f"In 2024, {fire['fires']:,} of {fire['n']:,} primary incidents were fires. The 2025 extract is incomplete.",
        ),
        (
            "crime-incidents",
            "crime",
            "Police reports",
            "August 28, 2026 snapshot",
            f"The 2025 files contain {crime['y2025']['n']:,} distinct report IDs and {crime['shootings']['by_year'][-1]['n']:,} shooting victims. A possible gap affects the March 2024 data.",
        ),
        (
            "311-service-requests",
            "311",
            "311 service requests",
            "August 31, 2026 snapshot",
            f"Of {service['y2025']['n']:,} legacy requests opened in 2025, {sla['eligible']:,} had closed with a recorded target. {sla['ontime_pct']}% of those closed on time.",
        ),
        (
            "vision-zero",
            "vision-zero",
            "Vision Zero",
            "December 14, 2026 releases",
            f"Boston recorded {vision['y2025']['n']:,} crash dispatches and {vision['deaths_2025']} traffic deaths in 2025. The two files cover different populations.",
        ),
        (
            "building-permits",
            "building-permits",
            "Building permits",
            "August 2026 extracts",
            f"Boston issued {permits['y2025']['n']:,} permits in 2025. The zoning tracker separately records {permits['zba_2025']['n']:,} appeal IDs on {permits['zba_2025']['tracker_rows']:,} rows.",
        ),
        (
            "food-safety",
            "food-safety",
            "Food safety",
            "August 31, 2026 snapshot",
            f"In 2025, {food['fails']:,} of {food['n']:,} pass/fail outcomes were failures ({food['fail_rate']}%). Administrative events are excluded.",
        ),
        (
            "public-works",
            "public-works",
            "Public Works",
            "September 1, 2026 snapshot",
            f"The earliest status date places {pw['y2025']['n']:,} non-void tickets in 2025. Across all years, {pw['open_caseload']['n']:,} tickets were open at extraction.",
        ),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    cards = []
    rows = []
    for project, slug, title, date, text in briefings():
        cards.append(
            f'<a class="home-card" href="{slug}/"><h2>{escape(title)}</h2>\n'
            f"<p>{escape(text)}</p><small>{escape(date)}</small></a>"
        )
        (summary,) = (ROOT / project).glob("boston-*-summary.md")
        rows.append(
            f"| [{title}]({project}/) | {text} | [Summary]({summary.relative_to(ROOT).as_posix()}) |"
        )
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
<p class="subtitle">Eight briefings from City of Boston open data · Reviewed December 16, 2026</p>
<p>Each briefing explains which records it counts, what changed over time and where the source has gaps. The dates below identify the snapshots or years covered.</p>
<div class="home-cards">
{chr(10).join(cards)}
</div>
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
