# Boston fire incidents and estimated losses

Annual trends for 2012–2024 and partial 2025–2026 records · City files retrieved December 16, 2026

[Interactive charts](https://dharit13.github.io/boston_public_data_analysis/fire/) · [Reproduction instructions](README.md)

## Summary

- **59,890** Primary incidents in 2024
- **3,697** Fires in 2024
- **352** Building fires in 2024
- **$44.88M** 2024 estimated loss, all incidents

Boston Fire recorded 37,290 primary incidents in 2012 and 59,890 in 2024 (+60.6%). Fires changed from 5,609 to 3,697 (−34.1%). Building fires fell from 491 to 352 (−28.3%).

Service calls and false alarms made up 79.4% of 2024 incidents. Fires accounted for 6.2%. These figures describe recorded incidents, which can involve multiple crews or vehicles.

Annual comparisons stop in 2024. The City changed systems in December 2025. The files cover only 82 days in 2025 and 278 days in 2026 (2026-03-10 to 2026-12-12). One estimate dated 2026-06-14 accounts for $110.00M of the $145.36M in reported loss across all mapped 2026 incidents (75.7%). Without that record, loss would be $35.36M. We retain the reported estimate.

The partial 2026 file has 45,723 incident IDs, including 44,803 in mapped ZIPs. The City classified 2,334 of the mapped incidents as Fire. The ZIP filter excludes 920 IDs, including 50 in the Fire category.

## 2025 and 2026

### Three separate periods appear in the file

There are no records from March 11 through December 18, 2025 or from January 1 through March 9, 2026. The table counts observed dates. A date with records can still be incomplete. Missing periods are left blank in the analysis and never treated as months with zero incidents.

| First date | Last date | Days present | Source rows | Mapped IDs | Fire measure | Flagged IDs | Estimated loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-01-01 | 2025-03-10 | 69 | 10,033 | 9,776 | Legacy 1xx | 698 | $6.46M |
| 2025-12-19 | 2025-12-31 | 13 | 1,736 | 1,709 | Transition 1xx | 103 | $1.69M |
| 2026-03-10 | 2026-12-12 | 278 | 45,723 | 44,803 | Fire category | 2,334 | $145.36M |

The first period uses the legacy primary-incident rules. After the switch on 2025-12-18, the 1,709 mapped December IDs had no category values. The 103 flags count codes beginning with 1. Code 135, for example, describes an aircraft emergency and does not confirm that a fire occurred. In 2026 we count the Fire category directly. Exposure numbers are blank. These definitions prevent a like-for-like comparison.

| December 2025 code | Description in the new system | Mapped IDs |
| --- | --- | --- |
| 111 | Room and Contents Fire | 11 |
| 111 | Structural Involvement | 2 |
| 113 | Confined Cooking / Appliance Fire | 73 |
| 131 | Vehicle Fire - Passenger | 2 |
| 132 | Vehicle Fire - Commercial | 2 |
| 135 | Aircraft Emergency | 1 |
| 141 | Vegetation / Grass Fire | 3 |
| 151 | Trash / Rubbish Fire | 5 |
| 154 | Dumpster / Other Outdoor Container Fire | 1 |
| 160 | Other Outside Fire | 3 |

### How ZIP coverage affects the partial 2026 totals

| Records | Incident IDs | Fire category | Loss across all categories |
| --- | --- | --- | --- |
| Source file | 45,723 | 2,384 | $145.80M |
| Excluded by ZIP | 920 | 50 | $439,000.00 |
| Mapped ZIPs | 44,803 | 2,334 | $145.36M |

Of the 920 excluded records, 725 have a ZIP value of 0. A missing or unmapped ZIP does not establish that an incident happened outside Boston.

One estimate dated 2026-06-14 accounts for $110.00M of the $145.36M in reported loss across all mapped 2026 incidents (75.7%). Without that record, loss would be $35.36M. We retain the reported estimate.

### Observed months and partial months

| First date | Last date | Source rows | Mapped IDs | Fire measure | Flagged IDs | Estimated loss |
| --- | --- | --- | --- | --- | --- | --- |
| 2025-01-01 | 2025-01-31 | 4,842 | 4,722 | Legacy 1xx | 290 | $1.43M |
| 2025-02-01 | 2025-02-28 | 3,916 | 3,799 | Legacy 1xx | 311 | $4.50M |
| 2025-03-01 | 2025-03-10 | 1,275 | 1,255 | Legacy 1xx | 97 | $533,542.00 |
| 2025-12-19 | 2025-12-31 | 1,736 | 1,709 | Transition 1xx | 103 | $1.69M |
| 2026-03-10 | 2026-03-31 | 3,137 | 3,096 | Fire category | 184 | $3.96M |
| 2026-04-01 | 2026-04-30 | 4,053 | 4,002 | Fire category | 256 | $2.41M |
| 2026-05-01 | 2026-05-31 | 4,940 | 4,890 | Fire category | 331 | $5.42M |
| 2026-06-01 | 2026-06-30 | 5,108 | 4,852 | Fire category | 264 | $111.90M |
| 2026-07-01 | 2026-07-31 | 5,756 | 5,555 | Fire category | 306 | $4.91M |
| 2026-08-01 | 2026-08-31 | 5,327 | 5,259 | Fire category | 240 | $4.05M |
| 2026-09-01 | 2026-09-30 | 5,458 | 5,377 | Fire category | 223 | $4.11M |
| 2026-10-01 | 2026-10-31 | 5,270 | 5,189 | Fire category | 226 | $3.75M |
| 2026-11-01 | 2026-11-30 | 4,765 | 4,698 | Fire category | 215 | $2.88M |
| 2026-12-01 | 2026-12-12 | 1,909 | 1,885 | Fire category | 89 | $1.98M |

All loss amounts cover mapped records of every type. The 2026 chart includes only months with records on every date. March and December appear in the table with their observed dates.

## Incident trends

| Year | Primary incidents | Service calls | False alarms | Fires | Building fires | Confined cooking |
| --- | --- | --- | --- | --- | --- | --- |
| 2012 | 37,290 | 9,147 | 12,264 | 5,609 | 491 | 3,319 |
| 2013 | 39,356 | 10,000 | 13,598 | 5,751 | 479 | 3,453 |
| 2014 | 40,975 | 10,852 | 13,997 | 5,638 | 448 | 3,536 |
| 2015 | 46,147 | 13,422 | 14,794 | 5,935 | 427 | 3,440 |
| 2016 | 45,871 | 11,632 | 15,281 | 5,976 | 474 | 3,398 |
| 2017 | 46,119 | 11,721 | 15,899 | 5,433 | 405 | 3,431 |
| 2018 | 49,183 | 14,275 | 17,564 | 4,782 | 378 | 3,124 |
| 2019 | 48,694 | 14,213 | 17,977 | 4,445 | 374 | 2,880 |
| 2020 | 43,758 | 13,629 | 15,856 | 4,591 | 361 | 2,599 |
| 2021 | 48,062 | 16,308 | 17,767 | 3,862 | 369 | 2,289 |
| 2022 | 53,174 | 19,702 | 19,381 | 4,284 | 348 | 2,304 |
| 2023 | 57,952 | 25,027 | 20,740 | 3,827 | 304 | 2,290 |
| 2024 | 59,890 | 25,853 | 21,675 | 3,697 | 352 | 2,174 |

Some incident numbers appear with different alarm dates. Counting each date separately would raise the 2018 building fire count from 378 to 385. See Sources and coverage for all affected years.

### The mix of recorded incidents in 2024

| Incident group | Incidents | Share |
| --- | --- | --- |
| Service call | 25,853 | 43.2% |
| False alarm / false call | 21,675 | 36.2% |
| Good intent | 6,299 | 10.5% |
| Fire | 3,697 | 6.2% |
| Hazardous condition | 2,128 | 3.6% |
| Special incident | 196 | 0.3% |
| Explosion / overpressure (no fire) | 34 | 0.1% |
| Severe weather | 8 | 0.0% |

### January and February only

The first two months are present in both years. The 2024 period had 60 days, including leap day, and 2025 had 59. Daily averages were 144.3 and 144.4 primary incidents respectively. March 2025 is incomplete.

| Measure | Jan–Feb 2024 | Jan–Feb 2025 | Count change |
| --- | --- | --- | --- |
| Primary incidents | 8,661 | 8,521 | −1.6% |
| Service calls | 3,677 | 3,373 | −8.3% |
| False alarms | 3,159 | 3,187 | +0.9% |
| Fires | 564 | 601 | +6.6% |
| Building fires | 59 | 51 | −13.6% |

## Timing and types

In 2024, the most common alarm hour began at 11:00. Among fires it began at 18:00. Recorded alarm times provide no measure of time on scene.

| Frequent incident types in 2024 | Count |
| --- | --- |
| 553 Public service | 18,160 |
| 745 Alarm system activation, no fire - unintentional | 5,958 |
| 600 Good intent call, Other | 4,100 |
| 743 Smoke detector activation, no fire - unintentional | 4,075 |
| 714 Central station, malicious false alarm | 2,815 |
| 554 Assist invalid | 2,581 |
| 735 Alarm system sounded due to malfunction | 2,346 |
| 113 Cooking fire, confined to container | 2,174 |
| 733 Smoke detector activation due to malfunction | 1,376 |
| 552 Police matter | 1,177 |

<details><summary>Show remaining 2 of 12 rows</summary>

| Frequent incident types in 2024 | Count |
| --- | --- |
| 522 Water or steam leak | 941 |
| 715 Local alarm system, malicious false alarm | 928 |

</details>

### ZIP areas with the most recorded false alarms

The refreshed extract combines address fields. ZIP groups allow comparison without inferring a street from free text. An area count cannot identify a repeatedly malfunctioning alarm or a responsible owner.

| ZIP area | 2024 false alarms |
| --- | --- |
| Dorchester | 3,835 |
| Downtown core | 2,562 |
| Allston-Brighton | 2,058 |
| Fenway / Longwood / Kenmore | 2,026 |
| Roxbury | 1,964 |
| Back Bay / Bay Village | 1,472 |
| South End | 1,374 |
| Jamaica Plain | 1,154 |
| South Boston | 1,077 |
| East Boston | 986 |

<details><summary>Show remaining 2 of 12 rows</summary>

| ZIP area | 2024 false alarms |
| --- | --- |
| Mattapan | 800 |
| Charlestown | 563 |

</details>

### District totals

| District | 2024 incidents | Fires | Fire share | Service calls | False alarms |
| --- | --- | --- | --- | --- | --- |
| 1 | 2,875 | 160 | 5.6% | 1,336 | 986 |
| 3 | 7,778 | 272 | 3.5% | 3,619 | 2,807 |
| 4 | 10,737 | 605 | 5.6% | 4,120 | 4,376 |
| 6 | 5,859 | 328 | 5.6% | 2,708 | 1,982 |
| 7 | 7,545 | 496 | 6.6% | 3,329 | 2,604 |
| 8 | 4,138 | 334 | 8.1% | 1,760 | 1,413 |
| 9 | 8,695 | 566 | 6.5% | 3,497 | 3,302 |
| 10 | 3,298 | 238 | 7.2% | 1,899 | 796 |
| 11 | 4,829 | 329 | 6.8% | 1,745 | 2,146 |
| 12 | 4,135 | 369 | 8.9% | 1,840 | 1,263 |

One incident in 2024 has no numeric district.

## ZIP areas

Dorchester recorded the most fires in 13 of 13 years. Its fire count changed from 1,178 to 830. The Dorchester group combines 02121, 02122, 02124 and 02125. ZIP groups approximate neighborhoods. Use counts for recorded volume. Comparing individual risk would require population or building exposures.

| ZIP area · 2012–2024 | Incidents | Fires | Building fires | Confined cooking | All loss |
| --- | --- | --- | --- | --- | --- |
| Dorchester | 112,703 | 14,566 | 1,519 | 8,570 | $172.49M |
| Downtown core | 74,878 | 4,533 | 336 | 2,604 | $34.22M |
| Roxbury | 53,828 | 6,222 | 509 | 3,876 | $39.32M |
| Fenway / Longwood / Kenmore | 51,756 | 6,620 | 271 | 4,834 | $43.66M |
| Allston-Brighton | 48,119 | 5,957 | 407 | 3,621 | $43.75M |
| South End | 46,618 | 3,876 | 205 | 2,758 | $13.30M |
| Back Bay / Bay Village | 36,042 | 2,783 | 149 | 1,841 | $33.89M |
| Jamaica Plain | 32,450 | 3,356 | 348 | 1,788 | $16.61M |
| South Boston | 30,764 | 2,561 | 217 | 1,475 | $20.76M |
| East Boston | 28,625 | 2,704 | 289 | 1,305 | $52.51M |

<details><summary>Show remaining 6 of 16 rows</summary>

| ZIP area · 2012–2024 | Incidents | Fires | Building fires | Confined cooking | All loss |
| --- | --- | --- | --- | --- | --- |
| Mattapan | 22,546 | 3,025 | 261 | 1,998 | $26.69M |
| West Roxbury | 18,167 | 1,668 | 137 | 837 | $13.69M |
| Hyde Park | 18,138 | 2,318 | 223 | 1,266 | $21.86M |
| Roslindale | 16,717 | 1,688 | 194 | 760 | $18.98M |
| Charlestown | 15,742 | 1,337 | 100 | 477 | $13.65M |
| Seaport / Fort Point | 9,378 | 616 | 45 | 227 | $6.90M |

</details>

| Year | Most primary incidents | Count | Most fires | Fires |
| --- | --- | --- | --- | --- |
| 2012 | Dorchester | 6,750 | Dorchester | 1,178 |
| 2013 | Dorchester | 7,313 | Dorchester | 1,229 |
| 2014 | Dorchester | 7,332 | Dorchester | 1,294 |
| 2015 | Dorchester | 8,193 | Dorchester | 1,379 |
| 2016 | Dorchester | 8,852 | Dorchester | 1,335 |
| 2017 | Dorchester | 8,544 | Dorchester | 1,247 |
| 2018 | Dorchester | 8,534 | Dorchester | 1,147 |
| 2019 | Dorchester | 8,476 | Dorchester | 1,049 |
| 2020 | Dorchester | 8,093 | Dorchester | 1,107 |
| 2021 | Dorchester | 9,123 | Dorchester | 892 |
| 2022 | Dorchester | 9,742 | Dorchester | 990 |
| 2023 | Dorchester | 10,832 | Dorchester | 889 |
| 2024 | Dorchester | 10,919 | Dorchester | 830 |

## Fire types and loss

Annual comparisons stop in 2024. The City changed systems in December 2025. The files cover only 82 days in 2025 and 278 days in 2026 (2026-03-10 to 2026-12-12). One estimate dated 2026-06-14 accounts for $110.00M of the $145.36M in reported loss across all mapped 2026 incidents (75.7%). Without that record, loss would be $35.36M. We retain the reported estimate.

### Annual estimates for 2012–2024

- **$572.29M** All estimated loss, 2012–2024
- **$559.81M** Loss on fire incidents
- **$513.94M** Building fires (111)
- **$5.15M** Confined cooking (113)

Confined cooking fires (113) accounted for 38,237 of 63,830 fires (59.9%) and $5.15M in estimated loss. The larger confined group (113–118) includes 40,841 fires and $6.29M in loss. The table below uses that larger group.

Of 2,174 confined cooking fires in 2024, 1,029 were in multifamily dwellings. Across all 13 years, 5,210 building fires (111) accounted for 89.8% of all estimated loss. The broader structure group also includes codes 110 and 112.

| Fire group · 2012–2024 | Fires | Fire share | Estimated loss |
| --- | --- | --- | --- |
| Confined / contained fire (mostly cooking) | 40,841 | 64.0% | $6.29M |
| Building / structure fire | 5,548 | 8.7% | $516.04M |
| Outside trash / dumpster | 6,474 | 10.1% | $548,540.00 |
| Vegetation / brush / grass | 6,136 | 9.6% | $1.21M |
| Vehicle fire | 2,936 | 4.6% | $33.39M |
| Other outside fire | 1,039 | 1.6% | $885,005.00 |
| Other fire | 856 | 1.3% | $1.44M |

Estimated loss combines reported property and contents damage in nominal dollars. 18,380 incidents recorded positive amounts. Estimates may be incomplete and differ from insurance payments.

| Year | Positive loss records | All loss | Fire loss | Building fire loss |
| --- | --- | --- | --- | --- |
| 2012 | 2,409 | $53.28M | $53.12M | $49.65M |
| 2013 | 2,185 | $48.03M | $36.79M | $33.69M |
| 2014 | 2,033 | $38.57M | $38.44M | $34.63M |
| 2015 | 1,934 | $28.64M | $28.48M | $25.03M |
| 2016 | 1,745 | $47.78M | $47.65M | $43.36M |
| 2017 | 1,393 | $74.68M | $74.31M | $71.04M |
| 2018 | 1,165 | $35.73M | $35.71M | $32.81M |
| 2019 | 1,059 | $51.23M | $51.18M | $46.80M |
| 2020 | 991 | $34.76M | $34.75M | $32.56M |
| 2021 | 917 | $38.68M | $38.62M | $35.85M |
| 2022 | 985 | $41.10M | $41.03M | $37.20M |
| 2023 | 785 | $34.95M | $34.89M | $29.96M |
| 2024 | 779 | $44.88M | $44.83M | $41.35M |

## Sources and coverage

### Which records enter the analysis

| Cleaning step | Records |
| --- | --- |
| All incident rows from the three source files | 689,074 |
| After the system change, analyzed separately | 47,459 |
| Legacy rows through March 10, 2025 | 641,615 |
| Excluded without a three-digit numeric incident code | 9,706 |
| Extra rows with a repeated incident and exposure number | 19 |
| Retained before exposure filter | 631,890 |
| Secondary exposures excluded | 305 |
| Primary incidents | 631,585 |
| Unmapped or missing ZIP excluded | 5,338 |
| Mapped primaries through March 10, 2025 | 626,247 |
| Mapped primaries in 2012–2024 | 616,471 |

The legacy analysis uses three-digit National Fire Incident Reporting System (NFIRS) codes. Some local codes contain letters, including drills and other activities. Those records fall outside the selected code format. A primary has exposure number zero. Only ZIP codes in the published mapping qualify, even if a city section is present.

After the system change, each incident ID occurs once. We include every ID in a mapped ZIP, even when the numeric type is missing. The filing gaps and coding change prevent a full-year comparison. Loss totals retain nonnegative reported amounts, including unusually large estimates.

### When incident numbers repeat

The legacy files contain 19 repeated combinations of incident number and exposure number. Of these, 17 have both different dates and different addresses and 16 have different incident types. The records alone cannot tell us whether these are corrections or separate events.

The main series keeps one eligible record per combination, using the latest alarm date. For ties on the same date we sort the cleaned records by field name and value and keep the first. This makes the choice independent of file order. A later alarm date does not establish a correction.

The alternative counts each distinct alarm date once for the same incident and exposure number. Both methods exclude secondary exposures and unmapped ZIPs. Only years with additional mapped incidents appear below.

| Year | Counting rule | Primary incidents | Fires | Building fires | Estimated loss |
| --- | --- | --- | --- | --- | --- |
| 2018 | Main series | 49,183 | 4,782 | 378 | $35.73M |
| 2018 | By alarm date | 49,198 | 4,794 | 385 | $35.73M |
| 2021 | Main series | 48,062 | 3,862 | 369 | $38.68M |
| 2021 | By alarm date | 48,063 | 3,862 | 369 | $38.68M |
| 2022 | Main series | 53,174 | 4,284 | 348 | $41.10M |
| 2022 | By alarm date | 53,175 | 4,284 | 348 | $41.10M |

The alternative adds 17 mapped primary incidents and $0.00 in estimated loss across all years.

### Decisions that need more evidence

The incident file has limited EMS coverage. Evaluating staffing, dispatch changes or overtime savings requires crew assignments, durations, simultaneous calls, safety outcomes and labor costs. Employee earnings are a separate series.

[City fire incident data and code lists](https://data.boston.gov/dataset/fire-incident-reporting) · [City release metadata](https://data.boston.gov/api/3/action/package_show?id=fire-incident-reporting) · [Employee earnings](https://dharit13.github.io/boston_public_data_analysis/earnings/)
