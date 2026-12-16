# Boston employee earnings

[Written findings](boston-earnings-summary.md) · [Interactive briefing](https://dharit13.github.io/boston_public_data_analysis/earnings/) · [Derived results](outputs/earnings_stats.json)

## Sources and interpretation

The [City payroll reports](https://data.boston.gov/dataset/employee-earnings-report) cover calendar years 2015–2025. The exact filenames, sizes and SHA-256 digests are in the [source manifest](../sources.json). The December 16, 2026 check found 2025 was the latest available calendar year. All eleven source reports matched the earlier extracts byte for byte. The 2023 workbook requires openpyxl.

The 2025 report contains 25,397 payroll rows with $2.46B gross pay. The [department crosswalk](department_map.json) groups school units under Education in the 2024 and 2025 comparisons. It preserves other department labels. The 75 groups outside the ten largest account for $300.28M (12.23%).

- The analysis drops repeated header lines, parses accounting parentheses as negative amounts and sums integer cents. The lookup keeps the reported cents. Medians can fall halfway between cents and are rounded half up for display. Reported gross remains the reference amount. One row in 2024 and one in 2025 differ by more than $1. Across all rows, reported gross minus the component sum is −$394.64 in 2024 and $3,490.09 in 2025. Earlier annual sums balance. The source gives no explanation, so the analysis preserves the original figures.
- A name key contains lowercase ASCII letters and digits after stripping other characters. Different people can share a key and names can change. Comparisons between years describe keys appearing and disappearing. The department comparison also captures transfers.
- The inflation calculation uses national annual averages from the [BLS CPI-U table](https://www.bls.gov/regions/mid-atlantic/data/consumerpriceindexannualandsemiannual_table.htm). Values in 2024 dollars equal gross times 313.689 divided by that year's index. The 2025 index is 321.943.
- Highest pay ranks every 2025 payroll row by reported gross, breaking ties by name and reporting unit. Select the citywide list, Education or any of 228 reporting units. The first ten payments appear by default. Choose **Show all** to search and page through the full selection. The Police comparison always refers to the 20 largest citywide payments.
- The Education ranking includes all 233 titles across 144 reporting units. Pay can include partial years, multiple duties and one-time payments. The files cannot establish exact employee counts, hours worked or full-year salaries.

## Reproduce

Install the [analysis dependencies](../requirements.txt). From this directory, set `BOSTON_DATA_DIR` to the directory containing the eleven source files. The default is `~/Downloads`. Set `BOSTON_ANALYSIS_OUT` to direct a trial run to a separate directory.

~~~sh
python3 analyze_earnings.py
python3 publish.py
python3 -m unittest discover -v
python3 publish.py --check
~~~

The publisher reads saved JSON. Edit [the lookup logic](lookup.js) here and regenerate the site. Follow the [root instructions](../README.md) for all charts, including the Canvas preview.
