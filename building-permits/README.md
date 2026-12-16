# Boston building permits and zoning appeals

[Written findings](boston-building-permits-summary.md) · [Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/building-permits/) · [Derived results](outputs/permits_stats.json)

In 2025, Boston issued 36,780 permits, down 18.8% from 45,284 in 2019. Declared values totaled **$12.47B** in 2025, including **$6.79B** in certificates of occupancy. Excluding those certificates leaves **$5.67B**. The 2025 permit fees totaled **$53.41M**.

The partial 2026 extract contains 35,347 permits through December 16 with **$13.59B** in declared value. The appeal tracker includes 572 distinct appeals on 595 dated rows through December 15. The City can update historical records. The same December extracts supply all annual comparisons in this edition.

## Counting rules

The [approved permits](https://data.boston.gov/dataset/approved-building-permits) file, `building-permits.csv`, includes issue dates through December 16, 2026. One permit number counts once. Repeated numbers must agree on all analyzed fields. The calculation sums integer cents, retains negative values and flags large values for review. The 2012–2025 series omits earlier years and partial 2026. We convert UTC issue times to Boston time before grouping permits. The original City CSV includes the UTC offset. The database export drops the offset while retaining the UTC clock. Seven permits labeled January 1, 2026 in UTC belong to December 31, 2025 in Boston. Date-only zoning fields stay as recorded. ZIP areas approximate neighborhoods. The Dorchester group combines 02121, 02122, 02124 and 02125. The analysis separates missing occupancy codes from the City’s Other category. The site uses compact labels for large amounts. Hover or switch to the exact amount view to see dollars and cents.

The [Zoning Board of Appeal tracker](https://data.boston.gov/dataset/zoning-board-of-appeal-tracker), `zba-tracker.csv`, contains dates through December 15, 2026. Each appeal number (`boa_apno`) counts once. Dates use submission, receipt and final decision in that order of preference. A single appeal can reference several applications, and a tracker row may lack a parent application ID. The 924 dated tracker rows for 2025 include 783 distinct appeals. Appeals remain separate from permit counts.

Use **Show all** to search and page through the full 2025 rankings. All 13 permit types together cover 36,780 permits. The 24 ZIP-based areas cover 36,601 permits, leaving 179 without a mapped ZIP. The 28 named zoning districts account for 780 of 783 distinct appeals. Three appeals have no recorded district.

Nominal declared values can repeat across documents on a project. Between 2019 and 2025, the total rose 12.4% including certificates of occupancy and fell 24.2% without them. Both figures describe sums of declarations. Estimating construction spending requires project-level linkage and review of unusually large entries.

## How sensitive are the totals?

The analysis retains every distinct permit and flags negative declarations and those of at least $1.00B. Each flagged permit is compared with all declarations in its issue year. The $2.10B plumbing permit PL1407060 accounts for 12.6% of the 2022 total. Excluding just that permit would lower the total from $16.63B to $14.53B. Its reported value needs verification.

In 2025, 102 certificates of occupancy formed 51 groups with the same nonblank property ID and positive declaration to the cent. Counting the amount once per group would reduce the total by $552.91M (4.4%), from $12.47B to $11.91B. Distinct work can have the same declared value. This sensitivity check cannot confirm that records are duplicates. The briefing lists the two largest matching amounts and their permit numbers. All differences use the original cents before rounding.

## Reproduce

Use Python 3.11 or later. From this directory, set `BOSTON_DATA_DIR` to the folder with the two [pinned extracts](../sources.json). The default is `~/Downloads`. Missing inputs are downloaded from the City, where newer files may differ. Set `BOSTON_ANALYSIS_OUT` to redirect a trial run.

~~~sh
python3 analyze_permits.py
python3 publish.py
python3 -m unittest discover -v
python3 publish.py --check
~~~

The publisher reads saved JSON. The [root rebuild](../README.md) also verifies source hashes and regenerates the Canvas preview.
