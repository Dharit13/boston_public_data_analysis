# Boston Public Works

Code Enforcement tickets by first observed status, 2008 through partial 2026. The annual series covers 2012–2025. The streetlight inventory dates to December 2016.

[Interactive charts](https://dharit13.github.io/boston_public_data_analysis/public-works/) · [Reproduction instructions](README.md)

## Summary

### Tickets and assessed fines through 2026-12-16

- **63,043** Tickets first observed in 2026
- **$4.21M** Assessed on those tickets
- **119,044** Open across all years at the snapshot
- **726** Work-zone report rows

Comparing Jan–Nov in both years, the number of tickets changed by +4.0% and assessed fines by +7.1%. The comparison leaves out the partial final month. The records do not show how much the City collected.

| Period | Tickets | Assessed fines |
| --- | --- | --- |
| Jan–Nov 2025 | 57,835 | $3.72M |
| Jan–Nov 2026 | 60,143 | $3.99M |

### 79.8% of 2025 tickets involved trash storage or overflow

The City recorded 63,226 distinct non-void ticket identifiers with their earliest observed status in 2025. Of those, 50,433 cited improper trash storage or an overfilled barrel or dumpster (codes 1–3). We count dumpster permits and large-building recycling separately. The recorded fines across all 2025 codes totaled $4.05M.

- **63,226** Tickets first observed in 2025
- **+36.8%** Change from 46,214 in 2019

The file records status timestamps. The first timestamp observed for a ticket is a proxy for when it was issued. A ticket may have several codes, and it may still be open. Keep the open count separate from annual totals.

### Separate measures of city services

| Measure | Count | Period or scope |
| --- | --- | --- |
| Code Enforcement tickets | 63,226 | First observed in 2025 |
| 311 requests | 276,093 | Opened in the legacy system in 2025 |
| Work-zone permit strings | 649 | Distinct nonblank values in the 2026-12-16 report |
| Work-zone rows | 726 | All entries in the 2026-12-16 report |
| Streetlight inventory records | 74,065 | December 2016 inventory |

A request, citation and work-zone entry can refer to related activity. They cannot be added to count jobs or repairs.

## Tickets and fines

### Annual counts

Counting each ticket identifier once reduced 73,219 raw 2025 status rows to a first-observed group of 63,226 tickets after exclusions and year assignment. Partial 2026 contains 63,043 tickets through 2026-12-16 and is excluded from the annual chart.

| Year | Tickets |
| --- | --- |
| 2012 | 26,153 |
| 2013 | 29,236 |
| 2014 | 41,950 |
| 2015 | 49,009 |
| 2016 | 50,316 |
| 2017 | 49,229 |
| 2018 | 51,432 |
| 2019 | 46,214 |
| 2020 | 42,275 |
| 2021 | 44,689 |
| 2022 | 48,489 |
| 2023 | 57,066 |
| 2024 | 64,603 |
| 2025 | 63,226 |

### What the tickets covered

We grouped the City’s violation codes by their descriptions. Each ticket counts once in every group it includes. This produced 68,016 ticket-and-family combinations from 63,226 ticket identifiers in 2025. Each fine counts once per ticket and code. The table lists the codes observed in 2025.

| Code family | Tickets | Assessed fines | 2025 codes |
| --- | --- | --- | --- |
| Trash storage and overflow | 50,433 | $2.36M | 1, 2, 3 |
| Overgrown weeds | 6,001 | $90,015.00 | 24 |
| Sidewalk snow clearance | 5,934 | $462,850.00 | 17a, 17b, 17c |
| Illegal dumping | 2,296 | $586,800.00 | 8, 9a, 9b, 10a, 13 |
| Occupying city property | 1,638 | $123,100.00 | 27a, 27b, 27c |
| Illegal parking on property | 440 | $103,800.00 | 21a, 21b |
| Unregistered vehicles | 396 | $88,500.00 | 22a, 22b |
| Site cleanliness licenses | 371 | $140,000.00 | 19a, 19b |
| Dumpster permits | 215 | $64,500.00 | 4 |
| Snow removal from property | 105 | $7,650.00 | 15a, 15b, 15c, 15d, 16a, 16b |

<details><summary>Show remaining 12 of 22 rows</summary>

| Code family | Tickets | Assessed fines | 2025 codes |
| --- | --- | --- | --- |
| Missing building numbers | 85 | $4,250.00 | 25 |
| Graffiti | 21 | $3,400.00 | 33a, 33b |
| Signs | 21 | $5,900.00 | 18, 39b |
| Non-emergency auto repair | 18 | $4,500.00 | 26 |
| Illegal vending | 16 | $2,880.00 | 28, 29 |
| Refuse transport permits | 10 | $1,000.00 | 5 |
| Shopping carts | 6 | $250.00 | 23a, 23b |
| Sidewalk cleanliness | 5 | $250.00 | 7 |
| Failure to register | 2 | $600.00 | 44 |
| Calling out wares | 1 | $100.00 | 30b |
| Inspections | 1 | $300.00 | 40 |
| Large-building recycling | 1 | $150.00 | 20a |

</details>

### Violation codes by 2025 ticket count

The 44 codes appeared in 73,084 distinct ticket and code pairs. A ticket with several codes counts once under each of those codes.

| Code | Source description | Tickets |
| --- | --- | --- |
| 1 | Improper storage trash: res | 39,697 |
| 3 | Overfilling of barrel/dumpster | 11,538 |
| 24 | Overgrown Weeds On Property | 6,001 |
| 17a | Failure clear sidewalk - snow | 4,751 |
| 2 | Improper storage trash: com | 4,264 |
| 9a | Illegal dumping < 1 cubic yd | 1,950 |
| 27a | Occupying City prop wo permit | 1,264 |
| 17c | Failure clear sidewalk - snow | 1,070 |
| 22b | Unregistered motor vehicles- 2 | 295 |
| 8 | Trash illegally dump container | 278 |

<details><summary>Show remaining 34 of 44 rows</summary>

| Code | Source description | Tickets |
| --- | --- | --- |
| 21b | illegal parking prop owner 2 | 252 |
| 19a | Site Cleanliness license – WAR | 231 |
| 27c | Occupying City prop wo permit | 225 |
| 4 | Maint a dumpster wopermit | 215 |
| 21a | illegal parking prop owner 1 | 188 |
| 27b | Occupying City prop wo permit | 149 |
| 19b | Site Cleanliness license – VIO | 140 |
| 17b | Failure clear sidewalk - snow: | 113 |
| 22a | Unregistered motor vehicles-1 | 101 |
| 25 | No Number On A Building | 85 |
| 15a | Removal snow private prop | 78 |
| 9b | Illegal dumping 1-5 cubic yd.: | 65 |
| 18 | Posting signs wo authority | 19 |
| 26 | Non-Emergency Auto Repair | 18 |
| 29 | Illegal Vending | 14 |
| 33b | Graffiti on building- 2 | 13 |
| 5 | Transporting refuse without pe | 10 |
| 33a | Graffiti on building- 1 | 8 |
| 15b | Removal snow private property | 7 |
| 16b | Removal snow non-res property | 7 |
| 15c | Removal snow private property | 6 |
| 7 | Failure clean sidewalk com | 5 |
| 16a | Removal snow non-res property | 4 |
| 23b | Shopping Cart - 2 | 4 |
| 28 | Illegal vending: fruit | 4 |
| 15d | Removal snow private property | 3 |
| 13 | Illegal dumping: Haz Waste | 2 |
| 23a | Shopping Cart - 1 | 2 |
| 39b | Sign: Zoning Code Art 11-2&sub | 2 |
| 44 | Failure To Register | 2 |
| 10a | Illegal dumping park | 1 |
| 20a | Large building recycling- 1 | 1 |
| 30b | Crying out wares - 2 | 1 |
| 40 | Failure to secure a Re-Inspect | 1 |

</details>

## Place and status

### Ticket locations in 2025

Dorchester had the largest mapped total with 12,524 tickets. The area ranking covers 63,217 tickets and excludes 9 without a mapped ZIP code. The street ranking includes 2,219 distinct labels. The analysis groups ZIP codes 02121, 02122, 02124 and 02125 as Dorchester. These ZIP groups approximate neighborhoods and can differ from the City’s labels in the work-zone and 311 files. Longer streets can cover more addresses, and the counts do not adjust for population or enforcement activity.

| ZIP-based area | 2025 tickets |
| --- | --- |
| Dorchester | 12,524 |
| South Boston | 4,933 |
| Brighton | 4,402 |
| Back Bay / Bay Village | 4,399 |
| East Boston | 4,187 |
| Allston | 3,333 |
| South End | 3,068 |
| Roxbury | 2,867 |
| Mattapan | 2,811 |
| Mission Hill / Roxbury | 2,779 |

<details><summary>Show remaining 14 of 24 rows</summary>

| ZIP-based area | 2025 tickets |
| --- | --- |
| North End | 2,740 |
| West End / Beacon Hill | 2,487 |
| Jamaica Plain | 2,111 |
| Fenway / Longwood | 1,819 |
| Hyde Park | 1,643 |
| Fenway / Kenmore | 1,560 |
| Charlestown | 1,408 |
| Roslindale | 1,376 |
| Chinatown / Leather District | 772 |
| West Roxbury | 711 |
| Downtown / North End | 620 |
| Beacon Hill / Downtown | 509 |
| Financial District / Waterfront | 99 |
| Seaport / Fort Point | 59 |

</details>

### Open cases include older tickets

119,044 ticket identifiers had a latest status of Open across all years. This snapshot includes some of the 63,226 tickets first observed in 2025. The chart excludes 6 open tickets without a mapped ZIP code.

## Time

### When the first status was recorded

The source provides status times without a UTC offset. The analysis keeps the supplied clock time. These records cannot establish an exact issuance time, when the violation occurred or how long a repair took.

The peak hour in 2025 was 07:00 (7,210 tickets).

The peak weekday in 2025 was Tue (12,538 tickets).

The peak month in 2025 was Aug (6,475 tickets).

## Work zones and assets

### Work-zone report updated 2026-12-16

The file contains 726 entries and 649 distinct nonblank permit strings. 7 rows have no permit and 26 contain apparent placeholders such as SINKHOLE or EXCA-. The number of distinct jobs cannot be established from these strings.

30 strings have more than one category and 9 span multiple neighborhoods. Each entry counts in its own category and neighborhood, preserving every reported location. Rows can repeat a location. The breakdowns use the City’s neighborhood labels and cover every entry, including rows without a usable permit.

| Project category | Report rows |
| --- | --- |
| MAINTENANCE | 193 |
| NEW CONDUIT AND/OR MAIN | 153 |
| EMERGENCY | 152 |
| Unspecified | 103 |
| SERVICE | 99 |
| CAPITAL | 12 |
| SINKHOLE | 6 |
| TEST PITS | 4 |
| DRILLING | 2 |
| NEW DRAIN LINE SERVICE CONNECTION | 1 |

<details><summary>Show remaining 1 of 11 rows</summary>

| Project category | Report rows |
| --- | --- |
| NEW SEWER LINE SERVICE CONNECTION | 1 |

</details>

| Neighborhood | Report rows |
| --- | --- |
| ALLSTON/BRIGHTON | 77 |
| SOUTH DORCHESTER/MATTAPAN | 71 |
| NORTH DORCHESTER | 69 |
| WEST ROXBURY/ROSLINDALE | 65 |
| SOUTH BOSTON | 62 |
| SOUTH END/BACK BAY | 61 |
| EAST BOSTON | 59 |
| ROXBURY | 56 |
| MISSION HILL/FENWAY | 51 |
| JAMAICA PLAIN | 44 |

<details><summary>Show remaining 4 of 14 rows</summary>

| Neighborhood | Report rows |
| --- | --- |
| BOSTON PROPER | 40 |
| NORTH END/BEACON HILL | 26 |
| HYDE PARK | 25 |
| CHARLESTOWN | 20 |

</details>

### December 2016 streetlight inventory and December 2026 snow routes

All 74,065 records in the December 2016 streetlight inventory have coordinates. There are 74,049 distinct latitude and longitude pairs. Multiple records can share coordinates. This legacy inventory cannot establish how many lights are in service today. The count includes entries with a blank type. The direct CSV and the City’s database export matched on all original fields. The City updated its snow routes on December 13, 2026. The snow-route file contains 736 segments covering 214 distinct street names. Neither file measures repair activity or plow trips.

## Methods and 311

### How tickets are counted

The analysis uses ticket number, falling back to case number if needed. It drops repeated combinations of ticket identity, case number, code, status, timestamp and amount. If any row is void, the identifier is excluded. The earliest status sets the year. We use the first available street and ZIP code. Open takes precedence when the latest statuses tie.

Before exclusions, 155 identifiers link to multiple case numbers. Among retained tickets, 17 identifiers span multiple years. The analysis keeps each such identifier together, which can undercount distinct citations if numbers were reused. For a repeated code it uses the first observed amount.

To measure the effect of possible ticket reuse, we kept the same void exclusions and counted each distinct case number within a ticket in the year of that case’s first status. This adds 170 records across all years, including 14 in 2025 and 41 in partial 2026. The published totals count each ticket identifier once.

| Check | Count |
| --- | --- |
| Source rows | 938,360 |
| Rows using case number as fallback | 72 |
| Repeated keys dropped | 387 |
| Distinct identifiers before exclusions | 825,932 |
| Void identifiers excluded | 291 |
| Retained identifiers | 825,641 |
| Before 2012 and omitted from annual series | 98,711 |
| Multiple codes before exclusions | 104,234 |
| Both open and closed status rows | 40 |

### Related 311 services

The 311 counts are legacy requests opened in 2025. Keep them separate from citations.

| Legacy 311 service or group | 2025 requests |
| --- | --- |
| Pothole repair | 11,064 |
| Street cleaning | 20,917 |
| Improper trash storage in barrels | 20,083 |
| CE Collection | 18,653 |
| Lights and signs | 17,336 |
| Snow, including unshoveled sidewalks | 7,297 |

The City updated the citation file on December 16, 2026. The work-zone report was updated on 2026-12-16 and retrieved on 2026-12-16. The earliest recorded status dates for retained tickets span 2008-06-14 to 2026-12-16. The last day may be incomplete.

[Public Works violations](https://data.boston.gov/dataset/public-works-violations) · [Active work zones](https://data.boston.gov/dataset/public-works-active-work-zones) · [Streetlight inventory](https://data.boston.gov/dataset/streetlight-locations) · [Snow routes](https://data.boston.gov/dataset/snow-emergency-routes) · [311 briefing](https://dharit13.github.io/boston_public_data_analysis/311/)
