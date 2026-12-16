# Boston Public Works

Code Enforcement tickets by first observed status, 2008 through partial 2026. The annual series covers 2012–2025. Work zones, streetlights and snow routes are separate snapshots.

[Interactive charts](https://dharit13.github.io/boston_public_data_analysis/public-works/) · [Reproduction instructions](README.md)

## Summary

### Trash storage appears on 80.0% of the 2025 tickets

The City recorded 63,226 distinct non-void ticket identifiers with their earliest observed status in 2025. Of those, 50,587 included a trash-storage code. The recorded fines across all 2025 codes totaled $4,050,220. The data do not show how much the City collected.

- **63,226** Tickets first observed in 2025
- **+36.8%** Change from 46,214 in 2019
- **116,431** Open across all years at the snapshot
- **907** Work-zone report rows

The file records status timestamps. The first timestamp observed for a ticket is a proxy for when it was issued. A ticket may have several codes, and it may still be open. Keep the open count separate from annual totals.

### Separate measures of city services

| Measure | Count | Period or scope |
| --- | --- | --- |
| Code Enforcement tickets | 63,226 | First observed in 2025 |
| 311 requests | 276,093 | Opened in the legacy system in 2025 |
| Work-zone permit strings | 810 | Distinct nonblank values on 2026-09-01 |
| Work-zone rows | 907 | All entries on 2026-09-01 |

A request, citation and work-zone entry can refer to related activity. They cannot be added to count jobs or repairs.

## Tickets and fines

### Annual counts

Counting each ticket identifier once reduced 73,219 raw 2025 status rows to a first-observed group of 63,226 tickets after exclusions and year assignment. Partial 2026 contains 44,684 tickets through 2026-09-01 and is excluded from the annual chart.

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

A ticket contributes once to each family present. This produced 67,859 ticket-and-family combinations from 63,226 ticket identifiers in 2025. Each fine is counted once per ticket and code.

| Code family | Tickets | Assessed fines |
| --- | --- | --- |
| Trash storage | 50,587 | $2,424,075 |
| Snow / ice sidewalk | 6,039 | $470,500 |
| Overgrown weeds | 6,001 | $90,015 |
| Illegal dumping | 2,303 | $587,800 |
| Occupying city property | 1,638 | $123,100 |
| Illegal parking on property | 745 | $192,300 |
| Site cleanliness / admin | 458 | $145,150 |
| Signs / vending / graffiti | 65 | $12,530 |
| Other | 18 | $4,500 |
| Sidewalk cleanliness | 5 | $250 |

### Most common codes in 2025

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
| 21b | illegal parking prop owner 2 | 252 |
| 19a | Site Cleanliness license – WAR | 231 |

## Place and status

### Ticket locations in 2025

Dorchester had the largest mapped total with 10,541 tickets. The analysis groups ZIP codes 02122, 02124 and 02125 as Dorchester. ZIP areas approximate neighborhoods. Longer streets can cover more addresses, and the counts do not adjust for population or enforcement activity.

| ZIP-based area | 2025 tickets |
| --- | --- |
| Dorchester | 10,541 |
| South Boston | 4,933 |
| Brighton | 4,402 |
| Back Bay / Bay Village | 4,399 |
| East Boston | 4,187 |
| Allston | 3,333 |
| South End | 3,068 |
| Roxbury | 2,867 |
| Mattapan | 2,811 |
| Mission Hill / Roxbury | 2,779 |
| North End | 2,740 |
| West End / Beacon Hill | 2,487 |

### Open cases include older tickets

116,431 ticket identifiers had a latest status of Open across all years. This snapshot includes some of the 63,226 tickets first observed in 2025.

## Time

### When the first status was recorded

The source provides status times without a UTC offset. The analysis keeps the supplied clock time. These records cannot establish an exact issuance time, when the violation occurred or how long a repair took.

The peak hour in 2025 was 07:00 (7,210 tickets).

The peak weekday in 2025 was Tue (12,538 tickets).

The peak month in 2025 was Aug (6,475 tickets).

## Work zones and assets

### Work-zone report from 2026-09-01

The file contains 907 entries and 810 distinct nonblank permit strings. 9 rows have no permit and 34 contain apparent placeholders such as SINKHOLE or EMER-0000000. The number of distinct jobs cannot be established from these strings.

19 strings have more than one category and 14 span multiple neighborhoods. Each entry counts in its own category and neighborhood, preserving every reported location. Rows can repeat a location. The breakdowns cover every entry, including rows without a usable permit.

| Project category | Report rows |
| --- | --- |
| EMERGENCY | 283 |
| MAINTENANCE | 233 |
| NEW CONDUIT AND/OR MAIN | 163 |
| Unspecified | 104 |
| SERVICE | 87 |
| CAPITAL | 18 |
| SINKHOLE | 8 |
| POINT REPAIR | 3 |
| DRILLING | 2 |
| NEW FIRE PROTECTION SERVICE CONNECTION | 2 |
| NEW SEWER LINE SERVICE CONNECTION | 2 |
| CUT AND CAP WATER LINE | 1 |
| NEW WATER LINE SERVICE CONNECTION | 1 |

| Neighborhood | Report rows |
| --- | --- |
| ALLSTON/BRIGHTON | 110 |
| SOUTH DORCHESTER/MATTAPAN | 92 |
| SOUTH END/BACK BAY | 92 |
| ROXBURY | 91 |
| NORTH DORCHESTER | 80 |
| WEST ROXBURY/ROSLINDALE | 78 |
| SOUTH BOSTON | 67 |
| MISSION HILL/FENWAY | 66 |
| BOSTON PROPER | 61 |
| EAST BOSTON | 57 |
| JAMAICA PLAIN | 44 |
| NORTH END/BEACON HILL | 40 |
| HYDE PARK | 15 |
| CHARLESTOWN | 14 |

### Streetlights and snow routes

The 2016 streetlight inventory includes 74,065 points with coordinates. The snow-route file contains 736 segments covering 214 distinct street names. Neither file measures repair activity or plow trips.

## Methods and 311

### How tickets are counted

The analysis uses ticket number, falling back to case number if needed. It drops repeated combinations of ticket identity, case number, code, status, timestamp and amount. If any row is void, the identifier is excluded. The earliest status sets the year and address. Open takes precedence when the latest statuses tie.

146 identifiers link to multiple case numbers, and 17 retained identifiers span multiple years. The analysis keeps each such identifier together, which can undercount distinct citations if numbers were reused. For a repeated code it uses the first observed amount.

| Check | Count |
| --- | --- |
| Source rows | 916,375 |
| Rows using case number as fallback | 72 |
| Repeated keys dropped | 377 |
| Distinct identifiers before exclusions | 807,528 |
| Void identifiers excluded | 246 |
| Retained identifiers | 807,282 |
| Before 2012 and omitted from annual series | 98,711 |
| Multiple codes before exclusions | 100,993 |
| Both open and closed status rows | 41 |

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

The saved Public Works release was retrieved September 1, 2026. Status times span 2008-06-14 to 2026-09-01. The 311 comparison uses the August 31 release.

[Public Works violations](https://data.boston.gov/dataset/public-works-violations) · [Active work zones](https://data.boston.gov/dataset/public-works-active-work-zones) · [311 briefing](https://dharit13.github.io/boston_public_data_analysis/311/)
