# Boston fire incidents and estimated losses

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/fire/) · [Written analysis](boston-fire-summary.md) · [Derived data](outputs/)

The August 27, 2026 extract contains **59,890 primary incidents in mapped Boston ZIP codes in 2024**. Of these, 3,697 were fires, including 352 building fires. Dorchester’s ZIP group recorded the most fires in all 13 years from 2012 through 2024.

## What the analysis includes

Every output uses the same cleaning and [ZIP mapping](analyze_fire.py). The scripts retain one row per incident number and exposure number, with a valid date, a three-digit numeric incident type, and property and contents amounts of $0–$50 million each. Blank loss fields contribute zero reported dollars. The code excludes secondary exposures and unmapped ZIPs. A city section alone cannot qualify a record.

The larger geographic filter used in an earlier briefing admitted 206 additional 2024 records. The ZIP rule keeps neighborhood totals, annual counts and loss on a common basis. ZIPs approximate neighborhood boundaries, and the absolute counts do not measure residents’ risk.

- Fire types follow the incident-code lookup. Code 111 identifies a building fire. Codes 110–112 form the broader structure group. Confined cooking (113) accounts for $5.15M in recorded loss during 2012–2024. The wider group of confined fires (113–118) accounts for $6.29M.
- The 2025 snapshot contains **9,776 mapped primaries through March 10**. January and February provide the only matched monthly window. The [City’s release notes](https://data.boston.gov/api/3/action/package_show?id=fire-incident-reporting) describe a December 2025 coding change. Later releases are outside this analysis.
- Incident counts omit activities outside the selected code format and have limited EMS coverage. Staffing or dispatch decisions would also require crew assignments and durations, concurrent calls, outcomes and costs.

## Reproduce

Run from this folder with Python 3.11 or later and the standard library. Use the five [City fire files](https://data.boston.gov/dataset/fire-incident-reporting) in the [source manifest](../sources.json). Put them in `~/Downloads` or set `BOSTON_DATA_DIR`.

| Filename | Role |
| --- | --- |
| `2012-bostonfireincidentopendata.csv` | 2012 incidents |
| `2013-bostonfireincidentopendata.csv` | 2013 incidents |
| `tmpm7euesbm.csv` | 2014 through March 10, 2025 |
| `incident-type-code-list.csv` | Legacy incident code descriptions |
| `property-use-code-list.csv` | Property use descriptions |

```sh
python3 analyze_fire.py
python3 timeline_areas.py
python3 timeline_fire_loss.py
python3 publish.py
python3 -m unittest discover -s .
```

The three analyses generate [incident statistics](outputs/fire_briefing_stats.json), [area series](outputs/timeline_areas.json) and [loss series](outputs/fire_issues_loss.json). The publisher rebuilds the [Pages files](../docs/fire/) and the summary from these results using the [shared renderer](../scripts/briefing.py). To verify the tracked versions without writing, run `python3 publish.py --check`. Setting `BOSTON_ANALYSIS_OUT` sends results to that directory and stages generated Pages and Markdown under it.

The Cursor Canvas is a generated chart preview. After updating the Pages files, run [publish_canvases.py](../scripts/publish_canvases.py) from the repository root to refresh it. The written analysis and interactive page include the full methodology and coverage notes.
