# Boston 311 service requests

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/311/) · [Written findings](boston-311-summary.md) · [City data and transition notice](https://data.boston.gov/dataset/311-service-requests)

The briefing follows requests opened in the legacy system from 2016 through 2025. It shows partial 2026 separately. The saved August 31, 2026 extracts contain openings through August 29 in Boston time. The new file starts August 1, 2025. Its service coverage changed in stages, as the [City's transition guide](https://docs.google.com/document/d/e/2PACX-1vQ9ExKIGyrLJeyVUO92qNw0Cbj5m6Sz2IAATdBgYiAGW69Wuv7dk10PHUPR7UdawGt_e89q9VhxH-I0/pub) explains.

## Definitions

- The unit is one request ID within one system. A repeat ID stops the run for investigation. Rows missing an ID or parseable opening date are counted as exclusions. The two systems are reported separately.
- Timestamps with an offset are converted to America/New_York before extracting the date, year or hour. Legacy timestamps without offsets retain their supplied clock times. A partial year uses the inclusive span from January 1 through the final local date in its own system.
- The on-time rate uses requests opened in 2025 that were closed by the snapshot with both a closing timestamp and a recorded target. The numerator counts closing times at or before the target. The analysis checks the timestamps against the City's flag. Open overdue requests use the published flag and stay outside this rate. District figures use the same definitions.
- [Service groups](service_families.json) are analyst-defined. The program matches exact service labels after case and whitespace normalization. The legacy field is type, falling back to reason. The new system uses service name. Unmatched labels go to Other. This map assigns unshoveled sidewalks to Snow, roadway repairs to Road defects, and bulk pickups and illegal dumping to Sanitation / streets. Changes in category coverage can affect annual comparisons.
- Counts by place use the intake geography. A repeated location can be an administrative address. No population or workload adjustment is applied.

## Reproduce

Run from this directory with Python 3.11 or newer and an installed IANA time-zone database. The analysis reads the 11 files named `311-legacy-{year}.csv` for 2016 through 2026 and `311-new-system.csv`. Resource IDs are in [analyze_311.py](analyze_311.py). The default source directory is `~/Downloads`. Set `BOSTON_DATA_DIR` to use another directory. Missing files are downloaded from Analyze Boston. The City revises past years, so reproducing the published totals requires the same extracts.

```sh
python3 analyze_311.py
python3 publish.py
python3 -m unittest discover -v
python3 publish.py --check
```

The [analysis output](outputs/311_briefing_stats.json) supplies the written summary, the page and its charts. The Public Works comparison reads its 311 values from this output. Regenerate that project after updating 311.

For an isolated replay set `BOSTON_ANALYSIS_OUT` to a separate directory before running the scripts. JSON files go there and publication creates the corresponding project and docs subdirectories. The check command compares the result with the tracked briefing. Review dates, coverage and category changes before publishing a later release.

The [standalone TSX preview](canvases/boston-311-city-briefing.canvas.tsx) uses the same chart data as the page. After publishing to the tracked docs directory, regenerate it with `python3 ../scripts/publish_canvases.py --project 311`. Add `--check` to verify it without writing.
