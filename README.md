# Boston public data analysis

Eight briefings based on [Analyze Boston](https://data.boston.gov/). Each includes source notes, a reproducible analysis, a written summary and interactive charts. The [published site](https://dharit13.github.io/boston_public_data_analysis/) follows the default branch. Use the local preview to review changes on a branch.

<!-- findings -->
| Analysis | Findings | Tables |
| --- | --- | --- |
| [Employee earnings](employee-earnings/) | In 2025, 25,397 payroll rows totaled $2.456 billion. Median gross pay per row was $90,581.58. | [Summary](employee-earnings/boston-earnings-summary.md) |
| [Fire incidents](fire-incidents/) | In 2024, 3,697 of 59,890 primary incidents were fires. The 2025 extract is incomplete. | [Summary](fire-incidents/boston-fire-summary.md) |
| [Police reports](crime-incidents/) | The 2025 files contain 81,162 distinct report IDs and 120 shooting victims. A possible gap affects the March 2024 data. | [Summary](crime-incidents/boston-police-summary.md) |
| [311 service requests](311-service-requests/) | Of 276,093 legacy requests opened in 2025, 187,515 had closed with a recorded target. 87.8% of those closed on time. | [Summary](311-service-requests/boston-311-summary.md) |
| [Vision Zero](vision-zero/) | Boston recorded 3,412 crash dispatches and 13 traffic deaths in 2025. The two files cover different populations. | [Summary](vision-zero/boston-vision-zero-summary.md) |
| [Building permits](building-permits/) | Boston issued 36,801 permits in 2025. The zoning tracker separately records 783 appeal IDs on 906 rows. | [Summary](building-permits/boston-building-permits-summary.md) |
| [Food safety](food-safety/) | In 2025, 5,003 of 12,024 pass/fail outcomes were failures (41.6%). Administrative events are excluded. | [Summary](food-safety/boston-food-safety-summary.md) |
| [Public Works](public-works/) | The earliest status date places 63,226 non-void tickets in 2025. Across all years, 116,431 tickets were open at extraction. | [Summary](public-works/boston-public-works-summary.md) |
<!-- /findings -->

## What the figures cover

This edition was checked on December 16, 2026. The [input manifest](sources.json) records the City resource ID, raw row count, byte size and SHA-256 digest for each of 50 files. Raw counts exclude the first header and empty rows. They include duplicate records and embedded headers before cleaning. Most files are saved August or September extracts. We verified all eleven payroll reports against the City's December downloads and used the December 14 Vision Zero releases. City revisions can change historical totals. The individual briefings explain the reference dates, coverage, exclusions and remaining uncertainties.

The comparisons use complete calendar years. Partial years are marked separately. The reports describe recorded activity. They cannot by themselves measure staffing requirements, personal risk, or the effect of a policy. Counts in different systems can overlap.

## Preview and test without raw data

Use Python 3.11 or later with an IANA time zone database. Run from the repository root.

~~~sh
python3 -m unittest discover -v
python3 scripts/rebuild.py --publish-only --check
python3 -m http.server 8000 --directory docs
~~~

Open [the local site](http://localhost:8000/). Chart.js loads from a CDN. To regenerate the eight pages, chart data, written summaries, Canvas previews and this index from saved JSON, omit the final `--check` on the rebuild command. No command here deploys the site.

For Chromium checks on a desktop and a phone-sized viewport, install the test dependencies and browser.

~~~sh
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install chromium
python3 scripts/check_site.py
~~~

## Recompute from the City extracts

Raw City files stay outside version control. Put the files listed in [sources.json](sources.json) in `data/raw/` or pass `--data-dir /path/to/extracts`. Each project's README lists its sources. Rolling downloads may no longer match the snapshots. The root command checks every digest before computing, runs all analyses in a temporary output directory, then writes the derived files. The Public Works comparison uses the rebuilt 311 results.

~~~sh
python3 -m pip install -r requirements.txt
python3 scripts/rebuild.py
python3 scripts/rebuild.py --check
BOSTON_DATA_DIR="$PWD/data/raw" python3 -m unittest discover -v
~~~

The second run compares every rebuilt result and published view with the working tree without replacing files. Some source-level tests require the local extracts and report skips if absent. For a new City release, use the individual analysis commands and review dates, classifications, outliers and expected figures before updating the manifest or regenerating the site. Keep the historical extracts separate.

[Site maintenance notes](docs/README.md) describe generated files and review checks.
