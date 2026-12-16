# Boston Vision Zero

[Written findings](boston-vision-zero-summary.md) · [Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/vision-zero/) · [Derived results](outputs/vision_zero_stats.json)

## Sources and interpretation

We downloaded the City's December 14, 2026 releases on December 16. The [manifest](../sources.json) pins both files.

| City dataset | Local file | Unit |
| --- | --- | --- |
| [Crash records](https://data.boston.gov/dataset/vision-zero-crash-records) | `vision-zero-crashes.csv` | One recorded dispatch |
| [Fatality records](https://data.boston.gov/dataset/vision-zero-fatality-records) | `vision-zero-fatalities.csv` | One recorded fatal incident |

The analysis converts offset-aware timestamps to America/New_York before extracting all calendar fields. It checks for missing or unparseable dates. Annual comparisons cover 2015–2025. The 2026 files are incomplete and the two series have different last dates.

The 2025 extract contains 3,412 dispatches. The busiest local hour began at 5 p.m. with 210 dispatches. The City counts each fatal incident once regardless of the number of people involved. Of the 13 recorded fatal incidents in 2025, 10 had pedestrian mode (76.9%). These records cannot establish how many people died. The files have different coverage. Boston EMS changed motor vehicle case identification in June 2024, and the fatality data have jurisdictional exclusions. The series cannot support a fatal-incident rate per dispatch. Street counts lack exposure denominators.

In 2025 the primary street field includes 106 records labeled Interstate 93 and 26 labeled I93. The location table combines them under Interstate 93 (132). Exact variants of the road name are standardized, including on cross streets. Ramp names and intersections remain separate. Dispatch locations can differ from crash locations.

Use **Show all** in the interactive briefing to search and page through all 1,527 street and intersection labels. Together they cover 3,243 of the 3,412 dispatches in 2025. The other 169 have no usable street or cross street. Tied counts are ordered alphabetically.

The derived JSON uses `fatal_incidents` for the annual counts, `fatal_incidents_YYYY` for individual years and `fatal_modes` for incident classifications. The original City filename is unchanged.

## Reproduce

Use Python 3.11 or later with IANA time zones. From this directory, set `BOSTON_DATA_DIR` to the folder with the two pinned files. The default is `~/Downloads`. The individual script retrieves missing files from the City. A rolling download or old local copy may produce different totals. Use the [root rebuild](../README.md) to verify the source hashes first.

~~~sh
python3 analyze_vision_zero.py
python3 publish.py
python3 -m unittest discover -v
python3 publish.py --check
~~~

Set `BOSTON_ANALYSIS_OUT` for a trial run. The publisher reads saved JSON. The root rebuild also refreshes the Canvas preview.
