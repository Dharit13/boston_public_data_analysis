# Boston 311 service requests

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/311/) · [Written findings](boston-311-summary.md) · [City data and transition notice](https://data.boston.gov/dataset/311-service-requests)

The annual comparison covers legacy requests opened in 2016–2025. In the [December 16, 2026 downloads](../sources.json), the latest 2026 openings were November 10 in the legacy system (191,730 cases) and December 15 in the new system (105,517 cases). The transition chart compares January–October, the complete months shared by both files. The monthly table also includes the remaining records from each system.

The new file starts August 1, 2025. Boston moved parking services on October 14, 2026 and the remaining services on November 5, according to the [City’s transition guide](https://docs.google.com/document/d/e/2PACX-1vQ9ExKIGyrLJeyVUO92qNw0Cbj5m6Sz2IAATdBgYiAGW69Wuv7dk10PHUPR7UdawGt_e89q9VhxH-I0/pub). The two systems have different service categories and overlapping coverage. A fall in legacy cases alone cannot establish a change in citywide demand.

## Definitions

- The unit is one request ID within one system. A repeat ID stops the run for investigation. Rows missing an ID or parseable opening date are counted as exclusions. The two systems are reported separately.
- Use Boston time for dates, years and hours. Convert explicit offsets to `America/New_York` and preserve offset-free legacy clock times. The December new-system file omits the UTC offset. We treat its timestamps as UTC because all 46,344 case IDs shared with the August file kept the same opening time to the second after the `+00` suffix disappeared. A sensitivity check treats offset-free timestamps as Boston wall time instead. That changes 2,197 opening dates in 2026, including 62 that change month. Annual totals stay the same. Both interpretations preserve explicit offsets and date-only fields.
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
