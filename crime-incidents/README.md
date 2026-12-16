# Boston police reports and shooting victims

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/crime/) · [Written analysis](boston-police-summary.md) · [Derived data](outputs/crime_briefing_stats.json)

The City files retrieved December 16, 2026 contain **81,225 distinct RMS report IDs in 2025**. The shooting file records **120 victims in 2025**. B2, B3 and C11 account for 84 of those victims (70%). B3 had the most victims in 2022, 2023 and 2025.

## What the 2026 files cover

The first half of 2026 has 41,440 public report IDs, compared with 38,962 in the first half of 2025. From January through November, the count rose from 74,987 to 77,624 (+3.5%). Reports with sick or medical descriptions increased from 8,921 to 10,762. That increase accounts for 1,841 of the 2,637 additional report IDs (69.8%). Total report volume includes service calls and cannot establish a change in crime. Over those same eleven months the separate shooting file recorded 114 victims in 2025 and 107 in 2026. The annual series end in 2025.

| 2026 source | Latest observed date | Count in the partial file |
| --- | --- | --- |
| RMS reports | Dec 14 | 80,477 distinct IDs |
| [Shooting victims](https://data.boston.gov/dataset/shootings) | Nov 30 | 107 people, 18 fatal |
| [Shots fired](https://data.boston.gov/dataset/shots-fired) | Dec 5 | 391 rows |
| [Firearm recovery counts](https://data.boston.gov/dataset/boston-police-department-firearm-recovery-counts) | Dec 13 | 521 in the crime category |

The RMS file contains nine reports on December 14. Recovery counts are blank for December 14–16. December 13 is the last date with reported values. The shooting and shots-fired files have a seven-day reporting delay. A last event date cannot establish complete coverage. The matched comparisons exclude December and can change with later revisions.

## Unusually low report counts in 2024

For each of the 366 calendar dates, the analysis compares the observed number of distinct report IDs with the median of the four preceding and four following occurrences of that weekday. Dates near the year boundaries use late 2023 and early 2025. We flag counts below half the median for review. This threshold identifies unusual observations without estimating how many records might be missing.

Eight dates met the threshold. Monday, February 5 had 60 reports against a median of 197.5. March 8–13 had 89 reports combined, compared with 1,267 and 1,424 for the same weekdays one week earlier and later. Thursday, March 14 had 87 reports against a median of 212. The [coverage table](boston-police-summary.md#unusually-low-daily-report-counts-in-2024) lists every flagged date. The 2024 total remains 79,148 as published. The files alone cannot explain these low counts.

## Interpreting the measures

- **RMS reports** cover the public incident file. The 2016–2025 trend excludes partial 2015 and 2026. The 2024 counts may be incomplete.
- **Selected offenses** use a custom description and code rule for homicide, sex offenses, robbery, aggravated assault and kidnapping. The change in this flag measures published reports. City exclusions and a reporting-system transition limit comparisons. The [City description](https://data.boston.gov/api/3/action/package_show?id=crime-incident-reports-august-2015-to-date-source-new-system) and [BPD Part One report](https://police.boston.gov/wp-content/uploads/2026/12/Pages-from-Weekly-Crime-Overview_-12-13-26.pdf#page=1) explain the difference in coverage.
- **Report grouping** assigns a primary offense by the hierarchy in [analyze_crime.py](analyze_crime.py), breaking ties by description. The 2015–2018 files contain multiple rows for some IDs. The supplied year, hour and weekday columns govern reporting time. Description flags such as shoplifting and sick assist scan every row for that report and may overlap.
- **Bicycle injuries without a motor vehicle** (code 3004, formerly written as 03004) fall under Other. The analysis checks the code and the explicit “NO M/V INVOLVED” description before looking for the “M/V” abbreviation. This accounts for 170 reports in 2016–2025, including 27 in 2025. Codes 3810 and 3811 describe incidents involving a bicycle and a motor vehicle and remain under Motor vehicle. The [2025 table](boston-police-summary.md#what-the-selected-offense-count-measures) includes 13,112 motor vehicle reports and 773 in Other.
- **Shooting victims** count people recorded in the separate shooting extract. The 2015–2025 totals, demographics and district shares exclude 2026. The shots-fired file counts rows and distinct incident IDs separately. The recovery file provides citywide counts for reported dates. Before 2021 it has fewer than 260 recorded dates per year. Missing dates and blank fields remain unknown. See [BPD definitions](https://www.boston.gov/departments/analytics-team/data-boston-police-department).
- The data have no officer hours, staffing requirements or dispatch costs. See the [earnings analysis](../employee-earnings/) for payroll measures.

## Reproduce

Run from this folder with Python 3.11 or later and the standard library. The commands below use the verified extracts under `data/raw/` in the repository. Without `BOSTON_DATA_DIR`, the script uses `~/Downloads`. The [source manifest](../sources.json) identifies the snapshot. A newer release may contain revisions.

```sh
export BOSTON_DATA_DIR="$PWD/../data/raw"
python3 analyze_crime.py
python3 publish.py
python3 -m unittest discover -s .
```

To rebuild only the [Pages files](../docs/crime/) and written summary from tracked JSON, run `python3 publish.py`. Use `python3 publish.py --check` to verify the tracked versions without writing. Setting `BOSTON_ANALYSIS_OUT` sends results to that directory and stages generated Pages and Markdown under it. The publisher uses the [shared renderer](../scripts/briefing.py).

## Local source filenames

| Years | File |
| --- | --- |
| 2015 (partial, 15 Jun–31 Dec) | `tmpzr3l5bxw.csv` |
| 2016 | `tmp3ochjtdc.csv` |
| 2017 | `tmp3apxsafn.csv` |
| 2018 | `tmpf_uzkqpk.csv` |
| 2019 | `tmp6w6ts2d7.csv` |
| 2020 | `tmpkd_w64k_.csv` |
| 2021 | `tmpfap3hfze.csv` |
| 2022 | `tmpdfeo3qy2.csv` |
| 2023–2026 YTD | `tmpxjuw4lyi.csv` |

The manifest maps stable local names to the City resource IDs. Three additional extracts cover shootings and recoveries.

- `tmptxprphg5.csv` — shooting victims
- `tmpk63d1583.csv` — shots fired
- `tmp2o7bnkk5.csv` — gun recoveries

The Cursor Canvas is a generated chart preview. After updating the Pages files, run [publish_canvases.py](../scripts/publish_canvases.py) from the repository root to refresh it. The written analysis and interactive page include the full methodology and coverage notes.
