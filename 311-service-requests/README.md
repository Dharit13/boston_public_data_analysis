# Boston 311 service requests

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/311/) · [Written findings](boston-311-summary.md) · [City data and transition notice](https://data.boston.gov/dataset/311-service-requests)

The annual comparison covers legacy requests opened in 2016–2025. In the [December 16, 2026 downloads](../sources.json), the latest 2026 openings were November 10 in the legacy system (191,730 cases) and December 16 in the new system (106,161 cases). The transition chart compares January–October, the complete months shared by both files. The monthly table also includes the remaining records from each system.

The new file starts August 1, 2025. Boston moved parking services on October 14, 2026 and the remaining services on November 5, according to the [City’s transition guide](https://docs.google.com/document/d/e/2PACX-1vQ9ExKIGyrLJeyVUO92qNw0Cbj5m6Sz2IAATdBgYiAGW69Wuv7dk10PHUPR7UdawGt_e89q9VhxH-I0/pub). The two systems have different service categories and overlapping coverage. A fall in legacy cases alone cannot establish a change in citywide demand.

## Combining ten comparable services

The [Combined tab](https://dharit13.github.io/boston_public_data_analysis/311/#tab=combined) compares January 1 through November 30 in 2025 and 2026. Across ten selected services, recorded requests rose from **99,829 to 108,081 (+8.3%)**. December is excluded in both years because the latest month is partial. The comparison covers a subset of services and cannot establish a change in citywide demand.

- [The service pairs](consolidated.py) match legacy type and new service name after normalizing case and spaces. We selected labels describing similar work that appear in both systems, excluding ambiguous categories such as Other. The City provides the transition dates by service group. The exact label pairings are our interpretation. The [written comparison](boston-311-summary.md#combined) lists each label, switch date and count.
- Use one source per service per Boston date. Before its switch, take only legacy openings. On and after the switch, take only new-system openings. The release check requires records on every date when each feed is needed and checks that each label contributes on its expected side of the switch. Both systems reported on 14 shared service and date combinations. This approach can miss genuine requests. On October 21, 2025 the switch excludes 17 legacy street lighting requests, while the first new records for those labels appear on October 22.
- Screen for references in either direction. Legacy closure reasons can mention a new ID (BCS- followed by eight digits), and new closure comments can mention a 12-digit legacy ID. Restrict both ends to valid cases in the two comparison windows. Count repeated references to the same pair once. Of 1,886 linked pairs, nine had both records in the selected series. All nine were opened more than a day apart. Referrals or resubmissions can create links, and some duplicates lack references.
- As a conservative sensitivity check, withhold the later record of each such pair, retaining the legacy record when local timestamps tie to the second. Withhold an ID only once even if several links mention it. Including the eight withheld records would raise the 2026 count to 108,089. The 2025 count stays the same. No cases are removed from either standalone series. We publish aggregate diagnostics only.

## Definitions

- The unit is one request ID within one system. A repeat ID stops the run for investigation. Rows missing an ID or parseable opening date are counted as exclusions. The standalone tables keep the two systems separate.
- Use Boston time for dates, years and hours. Convert explicit offsets to `America/New_York` and preserve offset-free legacy clock times. All 110,290 opening timestamps in the December 16 new-system CSV include the UTC offset `+00`. Some DataStore exports omit that offset. For those exports only, the analysis assumes UTC for new-system timestamps without an offset and checks how many dates would change if those times were local. This fallback was unnecessary for the current CSV. Date-only values keep their supplied dates.
- For partial 2026, divide each system’s case count by the number of days from January 1 through its last local opening date, inclusive.
- The City last revised the 2025 legacy file on September 18, 2026. Of 276,093 requests, 187,544 were closed with both a closing timestamp and a recorded target in that version. The on-time denominator includes all 187,544 eligible requests, including the 3,905 that closed after 2025. The numerator counts closing times at or before the target. The analysis checks the timestamps against the City's flag. Open overdue requests use the published flag and stay outside this rate. District figures use the same definitions.
- [Service groups](service_families.json) are analyst-defined. The program matches exact service labels after case and whitespace normalization. The legacy field is type, falling back to reason. The new system uses service name. Unmatched labels go to Other. This map assigns unshoveled sidewalks to Snow, roadway repairs to Road defects, and bulk pickups and illegal dumping to Sanitation / streets. Changes in category coverage can affect annual comparisons.
- The 2025 neighborhood table shows the ten most frequent intake labels. Expand it to see all 22 named neighborhoods. Requests labeled only Boston and blank entries are counted separately. Intake labels differ from the ZIP-based groups in the ticket analysis. A repeated location can be an administrative address. No population or workload adjustment is applied.
- The interactive rankings initially show up to ten rows. Choose **Show all** to search and page through all 161 legacy services or 73,504 location labels from 2025. We pair each nonblank street or address with its neighborhood when available. This covers 274,394 requests and excludes the 1,699 with blank locations. The district table starts in case-count order. Late shares sort by the exact rate before rounding.

## Reproduce

Run from this directory with Python 3.11 or newer and an installed IANA time-zone database. The analysis reads the 11 files named `311-legacy-{year}.csv` for 2016 through 2026 and `311-new-system.csv`. Resource IDs are in [analyze_311.py](analyze_311.py). The commands below use the repository’s verified extracts. Without `BOSTON_DATA_DIR`, the project script uses `~/Downloads`. It retrieves missing files from Analyze Boston and reuses existing ones. The City revises past years, so reproducing the published totals requires the [same extracts](../sources.json).

```sh
export BOSTON_DATA_DIR="$PWD/../data/raw"
python3 analyze_311.py
python3 publish.py
python3 -m unittest discover -v
python3 publish.py --check
```

The [analysis output](outputs/311_briefing_stats.json) supplies the written summary, the page and its charts. The Public Works comparison reads its 311 values from this output. Regenerate that project after updating 311.

For an isolated replay set `BOSTON_ANALYSIS_OUT` to a separate directory before running the scripts. JSON files go there and publication creates the corresponding project and docs subdirectories. The check command compares the result with the tracked briefing. Review dates, coverage and category changes before publishing a later release.

The [standalone TSX preview](canvases/boston-311-city-briefing.canvas.tsx) uses the same chart data as the page. After publishing to the tracked docs directory, regenerate it with `python3 ../scripts/publish_canvases.py --project 311`. Add `--check` to verify it without writing.
