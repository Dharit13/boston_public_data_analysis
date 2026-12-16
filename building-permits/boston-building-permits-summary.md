# Boston building permits and zoning appeals

Permits issued in 2012–2025 · Zoning appeals from 2013 · December 2026 extracts

[Interactive charts](https://dharit13.github.io/boston_public_data_analysis/building-permits/) · [Reproduction instructions](README.md)

## Overview

- **36,780** unique permits issued in 2025
- **−18.8%** count change since 2019
- **$12.47B** declared value in 2025
- **$5.67B** excluding occupancy certificates

Permit volume fell from 45,284 to 36,780 between 2019 and 2025. Declared value rose 12.4% across all permits. Excluding certificates of occupancy, declared value fell 24.2%. Neither sum measures spending on distinct projects.

| Year | Permits | Declared value | Excluding certificates |
| --- | --- | --- | --- |
| 2012 | 38,467 | $5.47B | $4.90B |
| 2013 | 40,663 | $5.90B | $3.66B |
| 2014 | 43,744 | $6.89B | $4.34B |
| 2015 | 43,519 | $8.62B | $5.37B |
| 2016 | 44,689 | $8.82B | $4.77B |
| 2017 | 45,020 | $10.87B | $6.52B |
| 2018 | 43,911 | $10.07B | $5.13B |
| 2019 | 45,284 | $11.09B | $7.48B |
| 2020 | 32,102 | $8.56B | $5.71B |
| 2021 | 37,879 | $11.80B | $5.18B |
| 2022 | 39,914 | $16.63B | $9.54B |
| 2023 | 38,509 | $17.66B | $9.56B |
| 2024 | 37,309 | $13.10B | $5.73B |
| 2025 | 36,780 | $12.47B | $5.67B |

## Declared values

Certificates of occupancy account for $3.61B in 2019 and $6.79B in 2025 (54.5% of 2025 value). Several documents can repeat the value of one project. Estimating spending would require linking permits, certificates and amendments.

### What if matching certificates were counted once?

In 2025, 102 occupancy certificates formed 51 groups with the same recorded property ID and the same positive declared value. Keeping one amount per group would reduce the total by $552.91M (4.4%), from $12.47B to $11.91B. Distinct work can share a property and value. This check does not establish duplication. The annual totals retain all certificates.

Certificates COO1723512 and COO1746817 share a property ID and each declare $175.83M.

Certificates COO1649895 and COO1682023 share a property ID and each declare $87.80M.

### Values flagged for review

The full file includes 5 negative values and 3 values of at least $1.00B. Each row shows how the year's total would change if we excluded only that permit. The charts retain all reported amounts.

The largest flagged entry, Plumbing Permit PL1407060, accounts for $2.10B (12.6%) of the 2022 total. Excluding it would lower that year's declared value from $16.63B to $14.53B. Verify the entry before interpreting that year's total.

| Permit | Year | Type | Share of year | Year without this permit | Declared value |
| --- | --- | --- | --- | --- | --- |
| A1530627 | 2023 | Amendment to a Long Form | 7.4% | $16.35B | $1.31B |
| A613433 | 2016 | Amendment to a Long Form | −0.0028% | $8.82B | −$250,000.00 |
| A687464 | 2017 | Amendment to a Long Form | −0.0083% | $10.87B | −$900,000.00 |
| A748553 | 2017 | Amendment to a Long Form | −0.0092% | $10.87B | −$1.00M |
| A771335 | 2018 | Amendment to a Long Form | −0.0004% | $10.07B | −$40,000.00 |
| A781148 | 2018 | Amendment to a Long Form | −0.0020% | $10.07B | −$200,000.00 |
| PL1407060 | 2022 | Plumbing Permit | 12.6% | $14.53B | $2.10B |
| SF119339 | 2012 | Short Form Bldg Permit | 33.5% | $3.64B | $1.83B |

## Types and occupancy

### Permits issued by type in 2025

| Category | Permits |
| --- | --- |
| Short Form Bldg Permit | 11,438 |
| Electrical Permit | 8,603 |
| Plumbing Permit | 4,993 |
| Gas Permit | 2,945 |
| Long Form/Alteration Permit | 2,888 |
| Electrical Low Voltage | 1,967 |
| Electrical Fire Alarms | 1,665 |
| Certificate of Occupancy | 1,197 |
| Electrical Temporary Service | 410 |
| Amendment to a Long Form | 393 |

<details><summary>Show remaining 3 of 13 rows</summary>

| Category | Permits |
| --- | --- |
| Erect/New Construction | 210 |
| Use of Premises | 48 |
| Foundation Permit | 23 |

</details>

### Permits by recorded occupancy group in 2025

| Category | Permits |
| --- | --- |
| 1–2 family | 14,491 |
| Commercial | 9,920 |
| Multifamily | 4,478 |
| 1–3 family | 3,690 |
| Mixed | 1,510 |
| Other | 1,272 |
| 1–4 family | 1,180 |
| Vacant land | 227 |
| Unreported | 12 |

### Declared value by occupancy in 2025, dollars

| Category | Declared value |
| --- | --- |
| Commercial | $6.08B |
| Mixed | $2.48B |
| Multifamily | $1.72B |
| Other | $956.93M |
| 1–2 family | $797.31M |
| 1–3 family | $208.17M |
| Unreported | $123.91M |
| 1–4 family | $90.65M |
| Vacant land | $12.25M |

The 2025 permits report $53.41M in total fees. Occupancy categories group the City codes and can describe overlapping building sizes. Blank codes appear as Unreported, separate from the City’s Other code. A permit count cannot establish how many housing units were built.

## Location and status

ZIP codes approximate neighborhoods. The Dorchester group combines 02121, 02122, 02124 and 02125. The area ranking covers 36,601 permits and excludes 179 without a mapped ZIP code. Status is a snapshot of the 2025 issue cohort and can change over time.

### Permits issued by ZIP-based area in 2025

| Category | Permits |
| --- | --- |
| Dorchester | 5,740 |
| Back Bay / Bay Village | 2,693 |
| Jamaica Plain | 2,278 |
| Hyde Park | 2,260 |
| West Roxbury | 2,208 |
| Roslindale | 1,994 |
| South Boston | 1,852 |
| East Boston | 1,736 |
| Brighton | 1,623 |
| South End | 1,468 |

<details><summary>Show remaining 14 of 24 rows</summary>

| Category | Permits |
| --- | --- |
| Fenway / Longwood | 1,460 |
| Financial District / Waterfront | 1,320 |
| Mattapan | 1,217 |
| Charlestown | 1,171 |
| Roxbury | 1,157 |
| Seaport / Fort Point | 1,108 |
| Fenway / Kenmore | 980 |
| West End / Beacon Hill | 947 |
| Allston | 917 |
| Beacon Hill / Downtown | 746 |
| Downtown / North End | 532 |
| Chinatown / Leather District | 503 |
| Mission Hill / Roxbury | 377 |
| North End | 314 |

</details>

### Status of 2025 permits at extraction

| Category | Permits |
| --- | --- |
| Closed | 19,975 |
| Open | 16,805 |

## Issue times

The City records issue times in UTC. We convert them to Boston time before grouping permits by year, month, weekday and hour. Issue times cannot establish construction hours or staff workloads.

| Hour in boston | Permits |
| --- | --- |
| 00:00 | 167 |
| 01:00 | 33 |
| 02:00 | 29 |
| 03:00 | 42 |
| 04:00 | 84 |
| 05:00 | 211 |
| 06:00 | 542 |
| 07:00 | 1,262 |
| 08:00 | 4,041 |
| 09:00 | 4,462 |
| 10:00 | 4,429 |
| 11:00 | 4,641 |
| 12:00 | 3,801 |
| 13:00 | 3,319 |
| 14:00 | 3,455 |
| 15:00 | 2,837 |
| 16:00 | 1,317 |
| 17:00 | 651 |
| 18:00 | 457 |
| 19:00 | 288 |
| 20:00 | 293 |
| 21:00 | 213 |
| 22:00 | 112 |
| 23:00 | 94 |

| Weekday | Permits |
| --- | --- |
| Mon | 6,854 |
| Tue | 8,142 |
| Wed | 7,751 |
| Thu | 7,224 |
| Fri | 6,295 |
| Sat | 274 |
| Sun | 240 |

| Month | Permits |
| --- | --- |
| Jan | 2,989 |
| Feb | 2,417 |
| Mar | 2,973 |
| Apr | 2,820 |
| May | 3,013 |
| Jun | 2,932 |
| Jul | 3,512 |
| Aug | 3,453 |
| Sep | 3,216 |
| Oct | 3,876 |
| Nov | 2,792 |
| Dec | 2,787 |

## Zoning appeals

- **783** distinct appeal IDs in 2025
- **924** dated tracker rows in 2025
- **−28.4%** appeal change since 2019

One appeal can reference several applications. From 2019 to 2025, distinct appeals went from 1,094 to 783. Tracker rows went from 1,620 to 924 (−43.0%). In 2025, 31 tracker rows lack a parent application ID. Neither series is included in the permit counts.

| Year | Appeals | Tracker rows | No parent ID |
| --- | --- | --- | --- |
| 2013 | 257 | 350 | 6 |
| 2014 | 792 | 1,167 | 33 |
| 2015 | 938 | 1,399 | 23 |
| 2016 | 1,027 | 1,528 | 38 |
| 2017 | 932 | 1,445 | 6 |
| 2018 | 1,178 | 1,789 | 5 |
| 2019 | 1,094 | 1,620 | 4 |
| 2020 | 781 | 1,164 | 33 |
| 2021 | 861 | 1,197 | 35 |
| 2022 | 1,139 | 1,461 | 35 |
| 2023 | 797 | 1,101 | 39 |
| 2024 | 704 | 911 | 19 |
| 2025 | 783 | 924 | 31 |

### Decisions on all 11,855 dated appeals, including partial 2026

| Category | Appeals |
| --- | --- |
| Approved | 8,852 |
| No decision recorded | 1,387 |
| Denied | 1,242 |
| Withdrawn | 366 |
| Void | 8 |

The 28 named districts account for 780 appeals in 2025. The ranking excludes 3 appeals without a district.

### Appeals by zoning district in 2025

| Category | Appeals |
| --- | --- |
| Dorchester Neighborhood | 127 |
| Jamaica Plain Neighborhood | 63 |
| South Boston Neighborhood | 62 |
| Hyde Park Neighborhood | 58 |
| Roxbury Neighborhood | 56 |
| West Roxbury Neighborhood | 53 |
| Allston/Brighton Neighborhood | 51 |
| Roslindale Neighborhood | 51 |
| South End Neighborhood | 43 |
| Boston Proper | 34 |

<details><summary>Show remaining 18 of 28 rows</summary>

| Category | Appeals |
| --- | --- |
| East Boston Neighborhood | 33 |
| Greater Mattapan Neighborhood | 30 |
| Charlestown Neighborhood | 26 |
| North End Neighborhood | 22 |
| Mission Hill Neighborhood | 15 |
| Government Center/Markets | 10 |
| Fenway Neighborhood | 9 |
| South Boston | 7 |
| Chinatown | 6 |
| Bay Village Neighborhood | 4 |
| Bulfinch Triangle | 4 |
| Audbon Circle Neighborhood | 3 |
| Huntington Avenue/Prudential Center | 3 |
| Midtown Cultural | 3 |
| Newmarket Industrial Commercial Neighborhood District | 3 |
| Leather District | 2 |
| Harborpark: Charlestown Waterfront | 1 |
| Harborpark: Fort Point Waterfront | 1 |

</details>

## Coverage and sources

The City files contain 672,631 permit rows from 2006-09-26 through 2026-12-16. We found 10 permit numbers with multiple rows. After confirming agreement on the analyzed fields, we removed 13 extra rows, leaving 672,618 unique permit numbers. Annual comparisons start in 2012. The City revises past records, so earlier extracts may show different counts.

Of 16,653 tracker rows, 16,651 have usable dates and represent 11,855 distinct appeal IDs. We use the submitted date, then the received date, then the final decision date. Dates range from 2013-01-31 to 2026-12-15.

Partial 2026 contains 35,347 permits through 2026-12-16 with $13.59B in declared value. The tracker records 572 appeal IDs on 595 rows through 2026-12-15. Annual trend charts end in 2025.

[Approved building permits](https://data.boston.gov/dataset/approved-building-permits) · [Zoning Board of Appeal tracker](https://data.boston.gov/dataset/zoning-board-of-appeal-tracker)
