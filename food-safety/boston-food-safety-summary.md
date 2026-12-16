# Boston food inspection outcomes

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/food-safety/) · [Reproduction instructions](README.md) · [City result dictionary](https://data.boston.gov/api/3/action/datastore_search?resource_id=a1d30fd7-6b66-485a-8c05-00318634c012)

**In 2025, Boston recorded 12,020 pass/fail outcomes. Of these, 5,001 failed (41.6%), compared with 3,740 of 9,805 (38.1%) in 2019.** The volume of pass/fail outcomes rose 22.6% and the failure share rose 3.5 percentage points. A business can have several inspections, including follow-ups. These numbers describe recorded outcomes and cannot establish the share of businesses that are unsafe.

## Why the denominator matters

The City recorded 12,409 result events in 2025. There were 7,019 passes, including 830 passes with minor violations. The 389 events outside the pass/fail calculation include hearings, closures and records where no inspection was required.

The failure share was 38.2% in 2021. In 2022, 4,889 of 11,908 pass/fail outcomes failed (41.1%). Dividing those failures by all 19,653 events would give 24.9%. That denominator includes 7,402 records where no inspection was required.

| Year | All events | No inspection required | Other events | Pass/fail outcomes | Pass | Fail | Failure share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2012 | 14,773 | 4,609 | 316 | 9,848 | 6,140 | 3,708 | 37.7% |
| 2013 | 11,444 | 2,323 | 241 | 8,880 | 5,598 | 3,282 | 37.0% |
| 2014 | 9,202 | 51 | 331 | 8,820 | 5,384 | 3,436 | 39.0% |
| 2015 | 10,038 | 67 | 388 | 9,583 | 5,727 | 3,856 | 40.2% |
| 2016 | 11,090 | 30 | 418 | 10,642 | 6,148 | 4,494 | 42.2% |
| 2017 | 10,200 | 166 | 308 | 9,726 | 6,165 | 3,561 | 36.6% |
| 2018 | 10,820 | 20 | 376 | 10,424 | 6,389 | 4,035 | 38.7% |
| 2019 | 10,121 | 24 | 292 | 9,805 | 6,065 | 3,740 | 38.1% |
| 2020 | 7,935 | 392 | 230 | 7,313 | 4,589 | 2,724 | 37.2% |
| 2021 | 11,322 | 145 | 272 | 10,905 | 6,739 | 4,166 | 38.2% |
| 2022 | 19,653 | 7,402 | 343 | 11,908 | 7,019 | 4,889 | 41.1% |
| 2023 | 13,383 | 2,602 | 207 | 10,574 | 6,443 | 4,131 | 39.1% |
| 2024 | 14,577 | 3,114 | 301 | 11,162 | 6,424 | 4,738 | 42.4% |
| 2025 | 12,409 | 30 | 359 | 12,020 | 7,019 | 5,001 | 41.6% |

The 8 events coded Pass from 2013 through 2018 appear in Other events. The City’s dictionary lists HE_Pass and HE_Filed as passing codes. It does not define the older Pass label. Including the 3 events coded Pass in 2014 would increase the denominator from 8,820 to 8,823 and lower the failure share from 39.0% to 38.9%.

Through **14 December 2026**, the partial 2026 extract includes 12,569 events, 12,066 pass/fail outcomes and 5,314 failures. The complete-year series ends in 2025.

## What the 2025 result codes mean

Passes include `HE_Pass` and `HE_Filed`. Failures include `HE_Fail`, `HE_FailExt`, `HE_FAILNOR`, `Fail` and `Failed`. The annual table keeps `HE_NotReq` separate. Its other-events column includes all remaining codes.

| Code | Events |
| --- | ---: |
| `HE_Pass` | 6,189 |
| `HE_Fail` | 3,865 |
| `HE_FailExt` | 1,134 |
| `HE_Filed` | 830 |
| `HE_Hearing` | 199 |
| `HE_VolClos` | 107 |
| `HE_OutBus` | 32 |
| `HE_NotReq` | 30 |
| `HE_TSOP` | 17 |
| `HE_Misc` | 3 |

<details><summary>Show remaining 2 of 12 rows</summary>

| Code | Events |
| --- | ---: |
| `HE_FAILNOR` | 2 |
| `HE_Closure` | 1 |

</details>

## Failed checks within failed outcomes

Of 5,001 failed outcomes, **3,628 (72.5%)** had a two- or three-star check marked `Fail`. Another 1,274 had only one-star failed checks among those with a star level, and 99 had no failed starred check. Counting every high-star check regardless of status would give 4,032. The snapshot cannot establish whether a check's status changed after inspection. This classification is an analytical description, not an official City grade.

## Time and geography

The busiest hour for recording results began at 11 a.m. Boston time (2,656 events). The clock covers every event, including administrative outcomes. It cannot establish when an inspector arrived, how long a visit took or how many inspectors were needed.

The table ranks ZIP codes with at least 80 pass/fail outcomes in 2025 by outcome count. ZIP labels approximate neighborhoods. The Dorchester label covers 02121, 02122, 02124 and 02125. Each ZIP retains its own rate. Differences in inspection mix, follow-ups and reporting limit comparisons.

| ZIP | Approximate area | Outcomes | Failures | Failure share |
| --- | --- | ---: | ---: | ---: |
| 02128 | East Boston | 994 | 310 | 31.2% |
| 02215 | Fenway / Kenmore | 904 | 344 | 38.1% |
| 02116 | Back Bay / Bay Village | 837 | 334 | 39.9% |
| 02210 | Seaport / Fort Point | 676 | 240 | 35.5% |
| 02115 | Fenway / Longwood | 589 | 257 | 43.6% |
| 02118 | South End | 521 | 272 | 52.2% |
| 02111 | Chinatown / Leather District | 520 | 246 | 47.3% |
| 02125 | Dorchester | 499 | 270 | 54.1% |
| 02135 | Brighton | 479 | 165 | 34.4% |
| 02134 | Allston | 478 | 207 | 43.3% |

<details><summary>Show remaining 18 of 28 rows</summary>

| ZIP | Approximate area | Outcomes | Failures | Failure share |
| --- | --- | ---: | ---: | ---: |
| 02130 | Jamaica Plain | 457 | 233 | 51.0% |
| 02127 | South Boston | 434 | 179 | 41.2% |
| 02114 | West End / Beacon Hill | 420 | 116 | 27.6% |
| 02122 | Dorchester | 392 | 189 | 48.2% |
| 02119 | Roxbury | 383 | 171 | 44.6% |
| 02124 | Dorchester | 352 | 159 | 45.2% |
| 02109 | Downtown / North End | 345 | 149 | 43.2% |
| 02110 | Financial District / Waterfront | 330 | 129 | 39.1% |
| 02108 | Beacon Hill / Downtown | 318 | 144 | 45.3% |
| 02131 | Roslindale | 293 | 132 | 45.1% |
| 02132 | West Roxbury | 290 | 147 | 50.7% |
| 02113 | North End | 268 | 97 | 36.2% |
| 02136 | Hyde Park | 260 | 133 | 51.2% |
| 02129 | Charlestown | 204 | 43 | 21.1% |
| 02126 | Mattapan | 197 | 93 | 47.2% |
| 02120 | Mission Hill / Roxbury | 193 | 102 | 52.8% |
| 02121 | Dorchester | 170 | 77 | 45.3% |
| 02199 | Back Bay / Bay Village | 113 | 41 | 36.3% |

</details>

## License histories without business rankings

These counts cover licenses marked active in the inspection file at extraction with at least one pass/fail outcome in the window. The historical groups omit businesses that later became inactive. Comparing these counts across years would favor businesses that remained open.

| Window | Active with outcomes | Two or more passes only | Two or more failures with a failed two- or three-star check |
| --- | ---: | ---: | ---: |
| 2019 | 2,074 | 294 | 344 |
| 2024 | 3,183 | 434 | 749 |
| 2025 | 3,529 | 679 | 856 |
| 2026 YTD | 3,951 | 490 | 937 |

The pass-only group requires at least two affirmative passes. A failure, closure, suspension, hearing or other unresolved result disqualifies the license. We ignore no-inspection-required records for this rule. The two groups do not exhaust the population. The separate license snapshot contains 3,368 active FS and FT rows and 3,365 distinct combinations of business name, address, ZIP and category. Rows sharing those fields can have different license dates. The snapshot lacks a license ID, so these counts do not establish the number of unique businesses. The inspection histories also cover retail and mobile food.

## Data quality

The City can revise earlier records. All years in this edition use the same inspection extract. It contains 912,218 rows. We excluded 6,398 rows without a usable in-range result timestamp, leaving 905,820. Grouping by license and result timestamp to the second yields 221,541 events from 2006-04-04 through 2026-12-14. Of these, 59,350 have no recorded violation code. We flag 20 groups with inconsistent result codes and keep them outside the pass/fail calculation. Source timestamps with offsets are converted to America/New_York before grouping. Offset-free timestamps retain the supplied clock.
