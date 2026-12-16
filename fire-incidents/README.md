# Boston fire incidents and estimated losses

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/fire/) · [Written analysis](boston-fire-summary.md) · [Derived data](outputs/)

The City files retrieved December 16, 2026 contain **59,890 mapped primary incidents in 2024**, including 3,697 fires and 352 building fires. Total estimated loss in 2024 was $44.88M. Dorchester’s ZIP group had the most fires in each year from 2012 through 2024.

## Why the annual charts stop at 2024

The [City’s release notes](https://data.boston.gov/api/3/action/package_show?id=fire-incident-reporting) date the reporting-system change to December 18, 2025. The file has no rows from March 11 through December 18, 2025 or from January 1 through March 9, 2026. The file contains records for 82 days in 2025 and 278 days in 2026. The three observed periods use different fields.

| Dates in the file | Source rows | Mapped IDs | Fire measure | Estimated loss on all mapped IDs |
| --- | --- | --- | --- | --- |
| Jan 1–Mar 10, 2025 | 10,033 | 9,776 | 698 legacy fire codes | $6.46M |
| Dec 19–31, 2025 | 1,736 | 1,709 | 103 codes beginning with 1 | $1.69M |
| Mar 10–Dec 12, 2026 | 45,723 | 44,803 | 2,334 in the Fire category | $145.36M |

In December 2025 the descriptions changed while numeric codes still appeared. The 103 flags count mapped incidents with a code starting with 1. One code 135 record describes an aircraft emergency. The description does not establish that a fire occurred. The [transition table](boston-fire-summary.md#three-separate-periods-appear-in-the-file) shows the descriptions behind the flags. In 2026 the extract has text categories and blank exposure numbers. Each ID occurs once after the change. The analysis counts these IDs separately from legacy primary incidents and retains all mapped IDs regardless of whether a numeric code exists.

In the partial 2026 file, 45,723 distinct IDs include 2,384 in the Fire category. Reported loss across all categories totals $145.80M. The ZIP filter removes 920 records, including 50 in the Fire category and $439,000.00 of loss across all categories. The remaining 44,803 mapped IDs include 2,334 in the Fire category. Of the excluded records, 725 have a ZIP value of 0. Missing or unmapped ZIPs do not establish that an incident occurred outside Boston.

One June 14, 2026 entry reports $100.00M in property loss and $10.00M in contents loss. It accounts for 75.7% of the mapped 2026 loss. The total excluding this entry is $35.36M. The published total retains it. Dates with records can still be incomplete. The briefing shows monthly counts and limits the 2026 chart to April–November.

## What the analysis includes

- All periods use the [same ZIP mapping](analyze_fire.py). The Dorchester group combines 02121, 02122, 02124 and 02125. ZIPs approximate neighborhood boundaries. Counts describe recorded volume, and comparing risk would require a population or building denominator.
- The legacy series keeps one row per incident number and exposure number with a valid date, a three-digit numeric incident type and nonnegative property and contents loss. It excludes secondary exposures and unmapped ZIPs. Blank loss fields contribute zero to reported dollars. January and February are the only months used for a matched 2024–2025 comparison.
- In the legacy files, code 111 identifies a building fire. Codes 110–112 form the broader structure group. Confined cooking (113) accounts for $5.15M in estimated loss during 2012–2024. The wider group of confined fires (113–118) accounts for $6.29M.
- The current extract supplies combined addresses. The false-alarm table groups ZIP areas because street names are no longer separate fields. The incident records have limited EMS coverage. Staffing or dispatch decisions would also require crew assignments, durations, concurrent calls, outcomes and costs.

## Repeated incident numbers

Nineteen combinations of incident number and exposure number occur more than once in the eligible legacy data. Seventeen differ in both alarm date and address. Sixteen differ in incident type. For example, incident 18-0052319 with exposure zero appears on July 5, 2018 as a building fire (111) and on August 10 as a good intent call (600). The file does not identify corrections.

We keep one eligible record per combination to avoid counting a possible correction twice. All three analyses select the latest alarm date. Ties use the lexicographically first cleaned record serialized as JSON with sorted field names. This convention gives the same choice if the rows are reordered. It cannot establish which record is accurate. The exposure and ZIP filters apply after selection.

The [comparison by alarm date](boston-fire-summary.md#when-incident-numbers-repeat) keeps one eligible record per combination per distinct date and uses the same tie and filter rules. This adds 15 mapped primary incidents in 2018, raising fires from 4,782 to 4,794 and building fires from 378 to 385. It adds one non-fire incident each in 2021 and 2022. Estimated loss stays unchanged in every year. The annual charts use the one-record-per-combination series.

## Reproduce

Run from this folder with Python 3.11 or later and the standard library. Use the five [City fire files](https://data.boston.gov/dataset/fire-incident-reporting) in the [source manifest](../sources.json). The commands below use the repository’s verified extracts under `data/raw/`. Without `BOSTON_DATA_DIR`, the scripts use `~/Downloads`.

| Filename | Role |
| --- | --- |
| `2012-bostonfireincidentopendata.csv` | 2012 incidents |
| `2013-bostonfireincidentopendata.csv` | 2013 incidents |
| `tmpm7euesbm.csv` | 2014–2026 master extract, including the gaps above |
| `incident-type-code-list.csv` | Legacy incident code descriptions |
| `property-use-code-list.csv` | Property use descriptions |

```sh
export BOSTON_DATA_DIR="$PWD/../data/raw"
python3 analyze_fire.py
python3 timeline_areas.py
python3 timeline_fire_loss.py
python3 publish.py
python3 -m unittest discover -s .
```

The three analyses generate [incident statistics](outputs/fire_briefing_stats.json), [area series](outputs/timeline_areas.json) and [loss series](outputs/fire_issues_loss.json). The publisher rebuilds the [Pages files](../docs/fire/) and the summary from these results using the [shared renderer](../scripts/briefing.py). To verify the tracked versions without writing, run `python3 publish.py --check`. Setting `BOSTON_ANALYSIS_OUT` sends results to that directory and stages generated Pages and Markdown under it.

The Cursor Canvas is a generated chart preview. After updating the Pages files, run [publish_canvases.py](../scripts/publish_canvases.py) from the repository root to refresh it. The written analysis and interactive page include the full methodology and coverage notes.
