# Boston food inspection outcomes

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/food-safety/) · [Reproduction instructions](README.md) · [City result dictionary](https://data.boston.gov/api/3/action/datastore_search?resource_id=a1d30fd7-6b66-485a-8c05-00318634c012)

**In 2025, Boston recorded 12,022 pass/fail outcomes. Of these, 5,001 failed (41.6%), compared with 3,740 of 9,805 (38.1%) in 2019.** The volume of pass/fail outcomes rose 22.6% and the failure share rose 3.5 percentage points. A business can have several inspections, including follow-ups. These numbers describe recorded outcomes and cannot establish the share of businesses that are unsafe.

## Why the denominator matters

The City recorded 12,411 result events in 2025. There were 7,021 passes, including 830 passes with minor violations. The 389 events outside the pass/fail calculation include hearings, closures and records where no inspection was required.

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
| 2025 | 12,411 | 30 | 359 | 12,022 | 7,021 | 5,001 | 41.6% |

The 8 events coded Pass from 2013 through 2018 appear in Other events. The City’s dictionary lists HE_Pass and HE_Filed as passing codes. It does not define the older Pass label. Including the 3 events coded Pass in 2014 would increase the denominator from 8,820 to 8,823 and lower the failure share from 39.0% to 38.9%.

Through **15 December 2026**, the partial 2026 extract includes 12,638 events, 12,131 pass/fail outcomes and 5,345 failures. The complete-year series ends in 2025.

## What the 2025 result codes mean

Passes include `HE_Pass` and `HE_Filed`. Failures include `HE_Fail`, `HE_FailExt`, `HE_FAILNOR`, `Fail` and `Failed`. The annual table keeps `HE_NotReq` separate. Its other-events column includes all remaining codes.

| Code | Events |
| --- | ---: |
| `HE_Pass` | 6,191 |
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

Each description counts once per failed outcome. An outcome can include multiple descriptions.

| Two- or three-star failed check | Failed outcomes in 2025 |
| --- | ---: |
| Controlling Pests (Pf) | 984 |
| (A) Equipment  Food-Contact Surfaces  Nonfood-Contact Surfaces  and Utensils (Pf) | 543 |
| (A)(2) and (B) Time/Temperature Control for Safety Food  Hot and Cold Holding (P) | 517 |
| Using a Handwashing Sink-Operation and Maintenance (Pf) | 426 |
| (A)-(P) Person-In-Charge-Duties (Pf) | 418 |
| Ready-To-Eat Time/Temperature Control for Safety Food  Date Marking (Pf) | 367 |
| Hand Drying Provision (Pf) | 360 |
| Sanitizing Solutions  Testing Devices (Pf) | 344 |
| Packaged and Unpackaged Food-Separation  Packaging  and Segregation (P) | 272 |
| Handwashing Cleanser  Availability (Pf) | 250 |

<details><summary>Show remaining 124 of 134 rows</summary>

| Two- or three-star failed check | Failed outcomes in 2025 |
| --- | ---: |
| (A)(1) Time/Temperature Control for Safety Food  Hot and Cold Holding (P) | 211 |
| Clean-up of Vomiting and Diarrheal Events (Pf) | 199 |
| (A)  (B) and (C)(1)  (4)-(16) Demonstration (Pf) | 161 |
| Backflow Prevention (P) | 154 |
| Consumption of Animal Foods that are Raw  Undercooked  or Not Otherwise Processed to Eliminate Pathogens (Pf) | 141 |
| Manual and Mechanical Warewashing Equipment  Chemical Sanitization-Temperature  pH  Concentration and Hardness (P) | 141 |
| Backflow Prevention  Air Gap (P) | 133 |
| Food Labels (Pf) | 122 |
| Common Name-Working Containers (Pf) | 118 |
| Cleaning Agents and Sanitizers  Availability (Pf) | 102 |
| Temperature Measuring Devices  Manual and Mechanical Warewashing (Pf) | 102 |
| Prohibiting Animals (Pf) | 96 |
| Cooling  Heating  and Holding Capacities-Equipment (Pf) | 95 |
| System Maintained in Good Repair (P) | 93 |
| Food-Contact Surfaces-Cleanability (Pf) | 72 |
| Shell stock  Maintaining Identification (Pf) | 72 |
| Segregation and Location-Distressed Merchandise (Pf) | 70 |
| Food Temperature Measuring Devices (Pf) | 67 |
| Cooling (P) | 64 |
| When to Wash (P) | 64 |
| Mechanical Warewashing Equipment  Hot Water Sanitization Temperatures (Pf) | 63 |
| (A )Cooling Methods (Pf) | 56 |
| Assignment (Pf) | 53 |
| Discarding or Reconditioning Unsafe  Adulterated  or Contaminated Food (P) | 53 |
| Sanitizers  Criteria-Chemicals (P) | 52 |
| Warewashing Machines  Temperature Measuring Devices (Pf) | 50 |
| Conformance with Approved Procedures (Pf) | 43 |
| Handwashing Sinks-Numbers and Capacities (Pf) | 43 |
| Safe  Unadulterated and Honestly Presented (P) | 42 |
| Compliance with Food Law (P) | 39 |
| (A) Gloves  Use Limitation (P) | 38 |
| Backflow Prevention Device  When Required (P) | 37 |
| Equipment Food-Contact Surfaces and Utensils-Frequency (P) | 37 |
| Warewashing Machines  Automatic Dispensing of Detergents and Sanitizers (Pf) | 37 |
| Where to Wash (Pf) | 33 |
| Cleaning Procedure (P) | 28 |
| Manual and Mechanical Warewashing Equipment  Chemical Sanitization-Temperature  pH  Concentration and Hardness (Pf) | 28 |
| Package Integrity (Pf) | 28 |
| Handwashing Sinks  Installation (Pf) | 27 |
| Handwashing Sinks-Location and Placement (Pf) | 27 |
| Hot Water and Chemical-Methods (P) | 27 |
| Reheating for Hot Holding (P) | 27 |
| Temperature Measuring Devices-Functionality (Pf) | 27 |
| Preventing Contamination from Hands (P) | 26 |
| Capacity-Quantity and Availability (Pf) | 23 |
| Warewashing Equipment  Determining Chemical Sanitizer Concentration (Pf) | 22 |
| Separation-Storage (P) | 19 |
| Time as a Public Health Control ( Pf) | 19 |
| Rodent Bait Stations (P) | 18 |
| (C)(2) (3) and (17) Demonstration (Pf) | 13 |
| Conformance with Approved Procedures (P) | 13 |
| Manual Warewashing  Sink Compartment Requirements (Pf) | 13 |
| Before Use After Cleaning (P) | 11 |
| Bottled Drinking Water (P) | 11 |
| Food Display-Preventing Contamination by Consumers (P) | 11 |
| Non-Continuous Cooking of Raw Animal Foods (Pf) | 11 |
| Pressure (Pf) | 11 |
| Preventing Contamination When Tasting (P) | 11 |
| Preventing Contamination from Hands (Pf) | 11 |
| Variance Requirement (Pf) | 11 |
| Restriction and Storage-Medicines (P) | 10 |
| Food Contact with Equipment  Utensils  and Linens (P) | 9 |
| Manual Warewashing Equipment  Hot Water Sanitization Temperatures (P) | 9 |
| Mechanical Warewashing Equipment  Wash Solution Temperature (Pf) | 9 |
| Ice (P) | 8 |
| Ice Used as Exterior Coolant  Prohibited as Ingredient (P) | 8 |
| Restricted Use Pesticides  Criteria (P) | 8 |
| Washing Fruits and Vegetables (Pf) | 8 |
| (B) Good Repair and Calibration (Pf) | 7 |
| Conveying Sewage (P) | 7 |
| Ready-To-Eat Time/Temperature Control for Safety Food  Disposition (P) | 7 |
| Warewashing Equipment  Cleaning Agents (Pf) | 7 |
| Conditions of Use (P) | 6 |
| Restriction-Presence and Use (Pf) | 6 |
| Approved-Materials (P) | 5 |
| Clean condition-Hands and Arms (P) | 5 |
| Cleaning Maintenance Tools  Preventing Contamination (Pf) | 5 |
| Records  Creation  & Retention (Pf) | 5 |
| (A) & (C) Responsibility of Permit Holder  Person in Charge  and Conditional Employees (P) | 4 |
| (A) Consumer Self-Service Operations (P) | 4 |
| Parasite Destruction (P) | 4 |
| Temperature Measuring Devices  Food-Accuracy (Pf) | 4 |
| (B) and (C) Consumer Self-Service Operations (Pf) | 3 |
| (O) Person in Charge-Duties (Pf) | 3 |
| Exclusions & Restrictions (P) | 3 |
| Reduced Oxygen Packaging  Criteria (Pf) | 3 |
| Separation-Storage and Display  Stock and Retail Sale (P) | 3 |
| Toilet Tissue  Availability (Pf) | 3 |
| (A) Ceasing Operations and Reporting (Pf) | 2 |
| (B) & (E) Responsibility of Permit Holder  Person in Charge  and Conditional Employees (Pf ) | 2 |
| Approved System and Cleanable Fixtures (P) | 2 |
| Characteristics-Materials for Construction and Repair (P) | 2 |
| Conditions of Use (Pf) | 2 |
| Food Temperature Measuring Devices (P) | 2 |
| Handling Prohibition-Animals (Pf) | 2 |
| Identifying Information  Prominence-Original Containers (Pf) | 2 |
| Juice Treated-Commercially Processed (P) | 2 |
| Manual Warewashing Equipment  Wash Solution Temperature (Pf) | 2 |
| Poisonous or Toxic Material Containers-Container Prohibitions (P) | 2 |
| Raw Animal Foods-Cooking (P) | 2 |
| Raw Animal Foods-Cooking (Pf) | 2 |
| Refrigerated Medicines  Storage (P) | 2 |
| Single-Service and Single-Use Articles  Required Use (P) | 2 |
| Time as a Public Health Control (P) | 2 |
| Tracking Powders  Pest Control and Monitoring (P) | 2 |
| Treating Juice (Pf) | 2 |
| (D) and (F) Responsibility of Permit Holder  Person in Charge  and Conditional Employees Responsibility of the PIC to Exclude or Restrict (P) | 1 |
| Backflow Prevention Device  Carbonator (P) | 1 |
| CIP Equipment (Pf) | 1 |
| Compliance with Food Law  (Pf) | 1 |
| Documentation of Proposed Variance and Justification (Pf) | 1 |
| Eggs (P) | 1 |
| Non-Continuous Cooking of Raw Animal Foods (P) | 1 |
| Prohibiting a Cross Connection (Pf) | 1 |
| Protection from Unapproved Additives (P) | 1 |
| Reduced Oxygen Packaging  Criteria (P) | 1 |
| Removal  Adjustment  or Retention of Exclusions & Restrictions (P) | 1 |
| Restriction and Storage-Medicines ( Pf) | 1 |
| Shell stock Identification (Pf) | 1 |
| Shucked Shellfish  Packaging and Identification (Pf) | 1 |
| System Flushing and Sanitization-Operation and Maintenance (P) | 1 |
| System-Distribution  Delivery  and Retention (Pf) | 1 |
| Temperature Measuring Devices  Ambient Air and Water-Accuracy (Pf) | 1 |
| uspension of Permit with Notice (P) | 1 |

</details>

## Time and geography

The busiest hour for recording results began at 11 a.m. Boston time (2,656 events). The clock covers every event, including administrative outcomes. It cannot establish when an inspector arrived, how long a visit took or how many inspectors were needed.

The table ranks ZIP codes with at least 80 pass/fail outcomes in 2025 by outcome count. ZIP labels approximate neighborhoods. The Dorchester label covers 02121, 02122, 02124 and 02125. Each ZIP retains its own rate. Differences in inspection mix, follow-ups and reporting limit comparisons.

| ZIP | Approximate area | Outcomes | Failures | Failure share |
| --- | --- | ---: | ---: | ---: |
| 02128 | East Boston | 996 | 310 | 31.1% |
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
| 2024 | 3,181 | 434 | 748 |
| 2025 | 3,528 | 680 | 855 |
| 2026 YTD | 3,955 | 492 | 943 |

The pass-only group requires at least two affirmative passes. A failure, closure, suspension, hearing or other unresolved result disqualifies the license. We ignore no-inspection-required records for this rule. The two groups do not exhaust the population. The separate license snapshot contains 3,371 active FS and FT rows and 3,368 distinct combinations of business name, address, ZIP and category. Rows sharing those fields can have different license dates. The snapshot lacks a license ID, so these counts do not establish the number of unique businesses. The inspection histories also cover retail and mobile food.

## Data quality

The City can revise earlier records. All years in this edition use the same inspection extract. It contains 912,460 rows. We excluded 6,398 rows without a usable in-range result timestamp, leaving 906,062. Grouping by license and result timestamp to the second yields 221,612 events from 2006-04-04 through 2026-12-15. Of these, 59,365 have no recorded violation code. We flag 20 groups with inconsistent result codes and keep them outside the pass/fail calculation. Source timestamps with offsets are converted to America/New_York before grouping. Offset-free timestamps retain the supplied clock.
