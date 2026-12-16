# Boston food inspection outcomes

[Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/food-safety/) · [Written findings and tables](boston-food-safety-summary.md) · [Aggregate data](outputs/food_stats.json)

In 2025, 5,001 of 12,022 pass/fail outcomes failed (41.6%). In 2019, that figure was 3,740 of 9,805 (38.1%). The inspection extract contains 12,411 result events in 2025, including 389 without a pass/fail outcome. The recorded event peak was 11 a.m. Boston time. These figures describe recorded results and cannot establish how many businesses were unsafe or when more staff were needed.

The failure share rose from 38.2% in 2021 to 41.1% in 2022. The 2022 numerator was 4,889 failures and the denominator was 11,908 pass/fail outcomes. Dividing by all 19,653 events would give 24.9% because that total includes administrative records, including 7,402 where no inspection was required.

The City's December 16, 2026 CSV contains two more 2025 passes than the earlier DataStore extract. Both were in East Boston (02128), one in March and one in December. That ZIP had 310 failures in 996 outcomes (31.1%). The citywide rate stayed at 41.6% after rounding.

From January 1 through December 15, 2026, the City recorded 12,638 events, including 12,131 pass/fail outcomes and 5,345 failures (44.1%). The annual comparison ends in 2025 because 2026 is incomplete.

ZIP codes approximate neighborhoods. The briefings use the Dorchester label for 02121, 02122, 02124 and 02125. The food tables and charts retain the separate ZIP rates.

## Reproduce the briefing

Use Python 3.11 or newer with the IANA time zone database available to `zoneinfo`. Run these commands in this folder.

```bash
python3 analyze_food.py
python3 -m unittest discover -s . -p 'test*.py'
```

The first command writes `outputs/food_stats.json`. Set `BOSTON_DATA_DIR` to change the default input directory of `~/Downloads`, and `BOSTON_ANALYSIS_OUT` to change the JSON output directory. The script reuses existing nonempty inputs and downloads missing files from Analyze Boston. The City revises past results and its DataStore can lag behind the downloadable CSVs. To reproduce this edition, place the two December 16, 2026 City CSVs in the input directory using the filenames below and verify their SHA-256 hashes against [sources.json](../sources.json) before running the analysis.

To rebuild the local site, written summary and standalone [Cursor canvas](canvases/boston-food-safety.canvas.tsx) from the saved aggregate JSON alone, run `python3 publish.py`. Use `python3 publish.py --check` to detect stale or missing files without changing them. Edit [the page template](briefing.html.in) to change the page layout. To rerun the raw analysis and regenerate all four views together, run `python3 analyze_food.py --publish`. These commands do not deploy the site.

With `BOSTON_ANALYSIS_OUT` set, the publishers use the JSON in that directory and write preview files under its `docs/food-safety/` and `food-safety/` subdirectories. The check always compares against the tracked views. Use the default output directory for a release so that the canonical JSON stays synchronized. When changing snapshots, review the checks and published interpretation before releasing.

The synthetic fixtures under `fixtures/` cover missing dates, repeated violation rows, multiple outcomes per license, closures and other edge cases. Additional raw-file audits run when the inspection CSV is available. Identifiable license records are used in memory to test the grouping logic. Published data contains aggregate counts only.

## Sources and definitions

| Local file | City source | Published extract |
| --- | --- | ---: |
| `food-establishment-inspections.csv` | [Food Establishment Inspections](https://data.boston.gov/dataset/food-establishment-inspections) | 912,460 rows |
| `active-food-licenses.csv` | [Active Food Establishment Licenses](https://data.boston.gov/dataset/active-food-establishment-licenses) | 3,371 active rows |

- **Event.** One license and result timestamp to the second, using the business name as a fallback if a license is missing. The source can contain several violation rows for a single result. There is no unique visit ID. The grouping is a proxy and can merge closely timed records. We keep conflicting results out of pass/fail rates. We convert offset-aware timestamps to `America/New_York` before deriving dates and hours, retaining the offset and original timestamp during processing. Offset-free timestamps keep their supplied time.
- **Outcome.** Following the [City result dictionary](https://data.boston.gov/api/3/action/datastore_search?resource_id=a1d30fd7-6b66-485a-8c05-00318634c012), `HE_Pass` and `HE_Filed` count as passes. We group the eight events labeled only `Pass` in 2013–2018 with other events because the dictionary does not define that label. Counting the three such events in 2014 as passes would lower the published rate from 39.0% to 38.9%. For failures the analysis uses `HE_Fail`, `HE_FailExt`, `Fail`, `Failed` and `HE_FAILNOR`. The denominator for annual and ZIP rates is passes plus failures. `HE_NotReq`, hearings, closures, suspensions and other administrative events are separate. Reinspection may give a license multiple outcomes.
- **Check status.** A failure falls in the higher star band only when a two- or three-star row is marked `Fail` in `viol_status`. The snapshot does not tell us when individual check statuses changed. This is an analytical grouping and carries no official City grade.
- **License patterns.** The filters show 2019, 2024, 2025 and partial 2026 separately. They cover licenses active at extraction with a pass/fail outcome in the selected window. The pass-only count requires two or more passes, no failure and no other result except `HE_NotReq`. The repeated-failure count requires at least two failed outcomes with a failed two- or three-star check. The active filter excludes establishments that later became inactive, especially in older years. Historical counts are unsuitable for measuring changes in the entire population.
- **Active license snapshot.** The 3,371 active rows represent 3,368 distinct combinations of business name, address, ZIP and license category. Three pairs share these fields but have different license dates. We keep the rows separate because the file lacks a unique license ID.
- **Categories.** The annual chart uses City license codes. The optional filters derive 13 mutually exclusive categories from license codes and name matching. The [ice cream](ice_cream_web_matches.json), [grocery](grocery_web_matches.json) and [variety](variety_web_matches.json) lists support classification. Name matches are imperfect. The separate FS and FT license snapshot excludes retail and mobile categories and cannot serve as the denominator for all inspections.
