# Boston building permits and zoning appeals

[Written findings](boston-building-permits-summary.md) · [Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/building-permits/) · [Derived results](outputs/permits_stats.json)

## Counting rules

The [approved permits](https://data.boston.gov/dataset/approved-building-permits) file, `building-permits.csv`, includes issue dates through August 29, 2026. One permit number counts once. Repeated numbers must agree on all analyzed fields. The calculation sums integer cents, retains negative values and flags large values for review. The 2012–2025 series omits earlier years and partial 2026. The issue clock has no offset. ZIP areas approximate neighborhoods.

The [Zoning Board of Appeal tracker](https://data.boston.gov/dataset/zoning-board-of-appeal-tracker), `zba-tracker.csv`, contains dates through August 28, 2026. Each appeal number (`boa_apno`) counts once. Dates use submission, receipt and final decision in that order of preference. A single appeal can reference several applications, and a tracker row may lack a parent application ID. The 906 dated tracker rows for 2025 include 783 distinct appeals. Appeals remain separate from permit counts.

Nominal declared values can repeat across documents on a project. Between 2019 and 2025, the total rose 12.4% including certificates of occupancy and fell 24.2% without them. Both figures describe sums of declarations. Estimating construction spending requires project-level linkage and review of unusually large entries.

## Reproduce

Use Python 3.11 or later. From this directory, set `BOSTON_DATA_DIR` to the folder with the two [pinned extracts](../sources.json). The default is `~/Downloads`. Missing inputs are downloaded from the City, where newer files may differ. Set `BOSTON_ANALYSIS_OUT` to redirect a trial run.

~~~sh
python3 analyze_permits.py
python3 publish.py
python3 -m unittest discover -v
python3 publish.py --check
~~~

The publisher reads saved JSON. The [root rebuild](../README.md) also verifies source hashes and regenerates the Canvas preview.
