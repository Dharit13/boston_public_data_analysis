# Boston public data analysis

Eight briefings based on [Analyze Boston](https://data.boston.gov/). Each includes source notes, a reproducible analysis, a written summary and interactive charts. The [published site](https://dharit13.github.io/boston_public_data_analysis/) follows the default branch. Use the local preview to review changes on a branch.

<!-- findings -->
| Analysis | Findings | Tables |
| --- | --- | --- |
| [Employee earnings](employee-earnings/) | In 2025, 25,397 payroll rows totaled $2.46B. Median gross pay per row was $90,581.58. | [Summary](employee-earnings/boston-earnings-summary.md) |
| [Fire incidents](fire-incidents/) | In 2024, 3,697 of 59,890 primary incidents in mapped ZIP codes were fires. The 2025 and 2026 files have gaps. | [Summary](fire-incidents/boston-fire-summary.md) |
| [Police reports](crime-incidents/) | The 2025 files contain 81,225 distinct report IDs and 120 shooting victims. Report counts were unusually low on 8 days in 2024. | [Summary](crime-incidents/boston-police-summary.md) |
| [311 service requests](311-service-requests/) | Across 10 matched services, January–November requests totaled 99,829 in 2025 and 108,081 in 2026. In 2025, 87.8% of eligible legacy requests closed on time. | [Summary](311-service-requests/boston-311-summary.md) |
| [Vision Zero](vision-zero/) | Boston recorded 3,412 crash dispatches and 13 fatal incidents in 2025. Each incident counts once, regardless of the number of people involved. | [Summary](vision-zero/boston-vision-zero-summary.md) |
| [Building permits](building-permits/) | Boston issued 36,780 permits in 2025. The zoning tracker separately records 783 appeal IDs on 924 rows. | [Summary](building-permits/boston-building-permits-summary.md) |
| [Food safety](food-safety/) | In 2025, 5,001 of 12,022 pass/fail outcomes were failures (41.6%). Administrative events are excluded. | [Summary](food-safety/boston-food-safety-summary.md) |
| [Public Works](public-works/) | The first recorded status places 63,226 non-void tickets in 2025. Across all years, 119,044 tickets were open at extraction. | [Summary](public-works/boston-public-works-summary.md) |
<!-- /findings -->

## What the figures cover

The [data quality dashboard](docs/quality/index.html) brings together coverage dates, exclusions and known gaps for all eight analyses. Search by analysis, issue or source. Expand each card to see its files and distinguish the City's update dates from our download date.

On December 16, 2026 we downloaded all 50 inputs from the City. We counted 7,552,195 raw rows. For the 12 feeds updated that day, we used the City's original CSVs because the searchable database can lag behind a new release. The other 38 files matched the earlier downloads byte for byte. The [input manifest](sources.json) records download dates, source links, resource IDs, modification dates where available, row counts, byte sizes and SHA-256 digests. Counts exclude the first header and empty rows. They include duplicates and embedded headers before cleaning. The City can revise historical records.

The annual payroll reports end in 2025. The other briefings show partial 2026 data separately, with the latest dates for each source. Fire records have gaps in 2025 and 2026, so the annual series ends in 2024. The two 311 systems overlap. The [matched comparison](311-service-requests/boston-311-summary.md#combined) selects one system per service per day and screens for cross-references. The ten services cover part of the citywide workload. We report each system’s full counts separately. Comparisons within a partial year use matching periods where available. Recorded activity alone cannot establish staffing needs, personal risk or the effect of a policy.

Fire, payroll, permits, food safety and Public Works group ZIPs 02121, 02122, 02124 and 02125 as Dorchester. ZIPs approximate areas. They can span neighborhoods, and payroll ZIPs describe reported postal addresses. City-supplied neighborhoods and police districts retain their original boundaries. Compare geographies only when their definitions match.

Dollar amounts of $1.00M and above use **M** for millions and **B** for billions, rounded to two decimal places. Choose **Show exact amounts** for full values in the briefing text, tables and chart tooltips. Chart axes stay compact. Tables sort on the original amounts.

Rankings start with up to ten entries. Choose **Show all** to search the entire ranking, browse 25 entries per page or jump to a page number. Select a table heading to sort all matching rows, including those on later pages. Percentages sort by the underlying rate, even when the displayed values round to the same number. **Show first 10** clears the search and returns to the first ten in the selected order. Time series and data quality checks stay visible in full.

## Preview and test without raw data

Use Python 3.11 or later with an IANA time zone database. Run from the repository root.

~~~sh
python3 -m unittest discover -v
python3 scripts/rebuild.py --publish-only --check
python3 -m http.server 8000 --directory docs
~~~

Open [the local site](http://localhost:8000/). Chart.js loads from a CDN. To regenerate the eight briefings, the data quality dashboard, chart data, written summaries, Canvas previews and this index from saved JSON, omit the final `--check` on the rebuild command. No command here deploys the site.

To test desktop and mobile layouts in Chromium and WebKit, install the test dependencies and both browsers.

~~~sh
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install chromium webkit
python3 scripts/check_site.py
python3 scripts/check_site.py --browser webkit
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
