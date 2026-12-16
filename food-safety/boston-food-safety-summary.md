# Boston food inspection outcomes

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/food-safety/) · [Reproduction instructions](README.md) · [City result dictionary](https://data.boston.gov/api/3/action/datastore_search?resource_id=a1d30fd7-6b66-485a-8c05-00318634c012)

**In 2025, Boston recorded 12,024 pass/fail outcomes. Of these, 5,003 failed (41.6%), compared with 3,738 of 9,800 (38.1%) in 2019.** The volume of pass/fail outcomes rose 22.7% and the failure share rose 3.5 percentage points. A business can have several inspections, including follow-ups. These numbers describe recorded outcomes and cannot establish the share of businesses that are unsafe.

## Why the denominator matters

The City recorded 12,414 result events in 2025. There were 7,021 passes, including 830 passes with minor violations. The remaining 390 events outside the pass/fail calculation include hearings, closures and records where no inspection was required.

In 2022, 7,401 of 19,648 events required no inspection. The pass/fail series contains 11,904 outcomes that year. Mixing the two populations would make the rise in volume and fall in the failure share look much larger.

| Year | All events | No inspection required | Other events | Pass/fail outcomes | Pass | Fail | Failure share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2012 | 14,773 | 4,609 | 316 | 9,848 | 6,140 | 3,708 | 37.7% |
| 2013 | 11,444 | 2,323 | 241 | 8,880 | 5,598 | 3,282 | 37.0% |
| 2014 | 9,202 | 51 | 331 | 8,820 | 5,384 | 3,436 | 39.0% |
| 2015 | 10,038 | 67 | 388 | 9,583 | 5,727 | 3,856 | 40.2% |
| 2016 | 11,090 | 30 | 418 | 10,642 | 6,148 | 4,494 | 42.2% |
| 2017 | 10,199 | 166 | 308 | 9,725 | 6,164 | 3,561 | 36.6% |
| 2018 | 10,817 | 20 | 376 | 10,421 | 6,387 | 4,034 | 38.7% |
| 2019 | 10,116 | 24 | 292 | 9,800 | 6,062 | 3,738 | 38.1% |
| 2020 | 7,932 | 392 | 230 | 7,310 | 4,587 | 2,723 | 37.3% |
| 2021 | 11,318 | 145 | 272 | 10,901 | 6,737 | 4,164 | 38.2% |
| 2022 | 19,648 | 7,401 | 343 | 11,904 | 7,018 | 4,886 | 41.0% |
| 2023 | 13,381 | 2,601 | 207 | 10,573 | 6,442 | 4,131 | 39.1% |
| 2024 | 14,576 | 3,114 | 301 | 11,161 | 6,423 | 4,738 | 42.5% |
| 2025 | 12,414 | 30 | 360 | 12,024 | 7,021 | 5,003 | 41.6% |

Through **28 August 2026**, the partial 2026 extract includes 8,894 events, 8,564 pass/fail outcomes and 3,925 failures. The complete-year series ends in 2025.

## What the 2025 result codes mean

Passes include `HE_Pass` and `HE_Filed`. Failures include `HE_Fail`, `HE_FailExt`, `HE_FAILNOR`, `Fail` and `Failed`. The annual table keeps `HE_NotReq` separate. Its other-events column includes all remaining codes.

| Code | Events |
| --- | ---: |
| `HE_Pass` | 6,191 |
| `HE_Fail` | 3,867 |
| `HE_FailExt` | 1,134 |
| `HE_Filed` | 830 |
| `HE_Hearing` | 199 |
| `HE_VolClos` | 108 |
| `HE_OutBus` | 32 |
| `HE_NotReq` | 30 |
| `HE_TSOP` | 17 |
| `HE_Misc` | 3 |
| `HE_FAILNOR` | 2 |
| `HE_Closure` | 1 |

## Failed checks within failed outcomes

Of 5,003 failed outcomes, **3,631 (72.6%)** had a two- or three-star check marked `Fail`. Another 1,273 had only one-star failed checks among those with a star level, and 99 had no failed starred check. Counting every high-star check regardless of status would give 4,035. The snapshot cannot establish whether a check's status changed after inspection. This classification is an analytical description, not an official City grade.

## Time and geography

The busiest hour for recording results began at 11 a.m. Boston time (2,656 events). The clock covers every event, including administrative outcomes. It cannot establish when an inspector arrived, how long a visit took or how many inspectors were needed.

The table shows the eight highest-volume ZIP codes with at least 80 pass/fail outcomes in 2025. ZIP labels approximate neighborhoods. Differences in inspection mix, follow-ups and reporting limit comparisons.

| ZIP | Approximate area | Outcomes | Failures | Failure share |
| --- | --- | ---: | ---: | ---: |
| 02128 | East Boston | 995 | 310 | 31.2% |
| 02215 | Fenway / Kenmore | 906 | 345 | 38.1% |
| 02116 | Back Bay / Bay Village | 837 | 334 | 39.9% |
| 02210 | Seaport / Fort Point | 676 | 240 | 35.5% |
| 02115 | Fenway / Longwood | 589 | 257 | 43.6% |
| 02118 | South End | 521 | 272 | 52.2% |
| 02111 | Chinatown / Leather District | 518 | 245 | 47.3% |
| 02125 | Dorchester | 499 | 270 | 54.1% |

## License histories without business rankings

These counts cover licenses marked active in the inspection file at extraction with at least one pass/fail outcome in the window. The historical groups omit businesses that later became inactive. Comparing these counts across years would favor businesses that remained open.

| Window | Active with outcomes | Two or more passes only | Two or more failures with a failed two- or three-star check |
| --- | ---: | ---: | ---: |
| 2019 | 2,108 | 296 | 354 |
| 2024 | 3,244 | 447 | 768 |
| 2025 | 3,604 | 688 | 877 |
| 2026 YTD | 3,629 | 220 | 556 |

The pass-only group requires at least two affirmative passes. A failure, closure, suspension, hearing or other unresolved result disqualifies the license. We ignore no-inspection-required records for this rule. The two groups do not exhaust the population. The separate license snapshot contains 3,347 active FS and FT records. It has a different scope from the inspection histories, which also cover retail and mobile food.

## Data quality

The inspection extract contains 900,574 rows. We excluded 6,398 rows without a usable in-range result timestamp, leaving 894,176. Grouping by license and result timestamp to the second yields 217,847 events from 2006-04-04 through 2026-08-28. Of these, 58,497 have no recorded violation code. We flag 20 groups with inconsistent result codes and keep them outside the pass/fail calculation. Source timestamps with offsets are converted to America/New_York before grouping. Offset-free timestamps retain the supplied clock.
