"""Render the annual payroll tables and interactive unit lookup."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from briefing import Briefing, change, money, pct  # noqa: E402


def rate(value):
    return "—" if value is None else f"{value:.2f}%"


def main():
    b = Briefing(
        HERE,
        "earnings",
        "Boston employee earnings",
        "Calendar years 2015–2025 · City payroll files verified December 16, 2026",
    )
    d = b.load("earnings_stats")
    annual, groups = d["annual"], d["departments"]
    years = [r["year"] for r in annual]
    y = annual[-1]

    def series(key):
        return [r[key] for r in annual]

    def searchable(key, label):
        b.panels.append(
            f'<label for="{key}">{label}</label><input type="search" id="{key}" class="search-group" autocomplete="off">'
        )

    b.tab("summary", "Overview")
    b.stats(
        [
            (money(y["gross"]), "gross payroll in 2025"),
            (y["rows"], "payroll rows"),
            (money(y["median"]), "median gross per row"),
            (money(y["ot"]), "overtime"),
        ]
    )
    b.paragraph(
        f"The City reported {money(y['gross'])} in 2025 gross pay. Education, Police and Fire accounted for {100 * sum(r['gross'] for r in groups[:3]) / y['gross']:.2f}% of it. The reports do not include a stable employee identifier, hours worked or a full-time equivalent measure.",
        warn=True,
    )
    b.chart(
        "payroll",
        "Annual payroll",
        years,
        {"Nominal": series("gross"), "2024 dollars": series("real")},
        currency=True,
    )
    b.paragraph(
        f"The 2025 payroll equals {money(y['real'])} in 2024 dollars. Real growth since 2015 was {(y['real'] / annual[0]['real'] - 1) * 100:.2f}%, compared with {change(annual[0]['gross'], y['gross'])} nominal growth."
    )
    b.table(
        ["Year", "Payroll rows", "Gross", "Median", "CPI-U", "In 2024 dollars"],
        [
            (
                r["year"],
                r["rows"],
                money(r["gross"]),
                money(r["median"]),
                f"{r['cpi']:.3f}",
                money(r["real"]),
            )
            for r in annual
        ],
    )
    b.tab("pay", "Pay components")
    components = {
        "regular": "Regular",
        "retro": "Retroactive",
        "other": "Other",
        "ot": "Overtime",
        "injury": "Injury",
        "detail": "Detail",
        "quinn": "Quinn",
    }
    b.chart(
        "mix",
        "Annual payroll by component",
        years,
        {v: series(k) for k, v in components.items()},
        kind="bar",
        stacked=True,
        currency=True,
    )
    b.table(
        ["2025 component", "Amount", "Share of gross"],
        [(v, money(y[k]), pct(y[k], y["gross"])) for k, v in components.items()],
    )
    gap = y["gross_less_components"]
    if gap:
        direction = "higher" if gap > 0 else "lower"
        b.paragraph(
            f"The City’s reported gross payroll is {money(abs(gap))} {direction} than the seven components combined in {y['year']}. We use the reported gross for payroll totals. See Data checks for the annual differences.",
            warn=True,
        )
    b.chart(
        "median",
        "Median gross per payroll row in nominal dollars",
        years,
        {"Median": series("median")},
        currency=True,
    )
    c = d["concentration"]
    b.paragraph(
        f"In 2025 the top 1% of rows by gross pay accounted for {rate(c['top1'])} of payroll. The top tenth accounted for {rate(c['top10'])} and the bottom half for {rate(c['bottom50'])}. The row-level Gini coefficient was {c['gini']:.3f}. Partial-year payments contribute to the spread."
    )

    b.tab("departments", "Departments")
    other = groups[10:]
    gross = sum(g["gross"] for g in other)
    b.paragraph(
        f"We grouped {d['education_units']} school and education units together. The {len(other)} groups outside the ten largest total {money(gross)}, or {gross / y['gross'] * 100:.2f}% of gross pay."
    )
    b.chart(
        "largest",
        "Department groups by gross pay in 2025",
        [r["d"] for r in groups],
        {"Gross": [r["gross"] for r in groups]},
        kind="horizontal",
        currency=True,
    )
    searchable("department", "Find a department")
    b.table(
        ["Department", "Rows", "Gross pay", "Share", "Median"],
        [
            (
                r["d"],
                r["rows"],
                money(r["gross"]),
                pct(r["gross"], y["gross"]),
                money(r["median"]),
            )
            for r in groups
        ],
        ranked=True,
    )

    b.tab("overtime", "Overtime")
    police = y["police"]
    b.paragraph(
        f"The City recorded {money(y['ot'])} in overtime. Police accounted for {pct(police['ot'], y['ot'])}. In {y['above_regular']:,} rows, positive overtime exceeded regular pay. The pay records alone do not establish hours worked or why overtime was needed."
    )
    b.chart(
        "overtimeTrend",
        "Annual overtime pay",
        years,
        {
            "Citywide": series("ot"),
            "Police": [r["police"]["ot"] for r in annual],
        },
        currency=True,
    )
    b.chart(
        "policeRows",
        "Police Department payroll rows",
        years,
        {"Rows": [r["police"]["rows"] for r in annual]},
        kind="bar",
    )
    searchable("otGroup", "Filter overtime by department")
    b.table(
        ["Department", "Overtime", "Regular", "Share of city overtime"],
        [
            (r["d"], money(r["ot"]), money(r["regular"]), pct(r["ot"], y["ot"]))
            for r in sorted(groups, key=lambda r: -r["ot"])
        ],
        ranked=True,
    )

    b.tab("earners", "Highest pay")
    city = d["top20"]["Citywide"]
    n = sum(r["u"] == "Boston Police Department" for r in city)
    b.paragraph(
        f"{n} of the {len(city)} largest gross payments in 2025 were in the Police Department. Select any reporting unit, the Education group or the citywide list. Amounts include the cents reported by the City. Gross includes pay components beyond those shown."
    )
    b.panels.append(
        '<label for="unit">Reporting unit</label><select id="unit"></select>'
    )
    b.table(
        ["Name", "Unit", "Title", "Gross", "Regular", "Overtime", "Detail", "Quinn"],
        [],
        ranked=True,
    )
    b.md.pop()
    b.extra_scripts["lookup.js"] = (
        "window.earningsLookup = "
        + json.dumps(
            d["top20"], ensure_ascii=False, allow_nan=False, separators=(",", ":")
        )
        + ";\n"
        + (HERE / "lookup.js").read_text()
    )

    b.tab("changes", "Name matches")
    b.paragraph(
        f"The {y['rows']:,} rows in 2025 contain {y['names']:,} distinct name keys. Matching lowercased names after removing all characters outside a–z and 0–9 can merge different people or split one person. Changes may include spelling changes or transfers. They cannot measure hires, exits or tenure directly.",
        warn=True,
    )
    b.chart(
        "rowCounts",
        "Payroll rows and distinct name keys",
        years,
        {"Rows": series("rows"), "Name keys": series("names")},
    )
    b.chart(
        "movements",
        "Changes since the previous report",
        years[1:],
        {
            "Added keys": series_changes(annual, "new"),
            "Absent keys": series_changes(annual, "left"),
        },
        kind="bar",
    )
    b.chart(
        "rates",
        "Added keys as a share of current keys and absent keys as a share of prior keys (%)",
        years[1:],
        {
            "Added": series_changes(annual, "arrival_pct"),
            "Absent": series_changes(annual, "exit_pct"),
        },
    )
    b.table(
        [
            "Year",
            "Distinct keys",
            "Added",
            "Seen before last year among added",
            "Absent",
        ],
        [
            (r["year"], r["names"], r["new"], r["returning"], r["left"])
            for r in annual[1:]
        ],
    )
    b.chart(
        "cohort",
        "2015 name keys appearing in each year (%)",
        years,
        {"Share": series("cohort_pct")},
    )
    b.paragraph(
        f"{y['cohort']:,} keys from 2015 appeared in 2025. Of those, {d['continuous']:,} appeared in all eleven reports and accounted for {rate(d['continuous_pay_pct'])} of 2025 gross pay."
    )
    b.heading("Groups by number of distinct name keys in 2025")
    b.paragraph(
        "Group counts include transfers between departments. The added share uses current keys and the absent share uses prior keys. A dash indicates a zero denominator."
    )
    searchable("changeGroup", "Find a group")
    b.table(
        [
            "Group",
            "2024 keys",
            "2025 keys",
            "Added",
            "Added share",
            "Absent",
            "Absent share",
        ],
        [
            (
                r["d"],
                r["prev"],
                r["n"],
                r["added"],
                rate(r["added_pct"]),
                r["left"],
                rate(r["left_pct"]),
            )
            for r in sorted(d["department_changes"], key=lambda r: -r["n"])
        ],
        ranked=True,
    )

    b.tab("areas", "Education and ZIPs")
    b.heading("Most common education titles in 2025")
    b.table(
        ["Title", "Rows", "Median pay", "Gross"],
        [
            (r["title"], r["rows"], money(r["median"]), money(r["gross"]))
            for r in d["titles"]
        ],
        ranked=True,
    )
    b.heading("Selected postal areas in 2025")
    b.paragraph(
        f"These are groupings of reported postal codes. They cover only the listed ZIPs and do not establish residency. {y['zip_missing']:,} rows lack a usable postal code."
    )
    b.table(
        ["Area", "ZIP codes", "Rows"],
        [(r["area"], r["zips"], r["rows"]) for r in d["zips"]],
        ranked=True,
    )

    b.tab("checks", "Data checks")
    b.paragraph(
        f"Across the eleven reports, we retained {sum(r['rows'] for r in annual):,} payroll rows. The two repeated headers in 2018 were excluded. Parentheses represent negative amounts. We sum integer cents, preserve reported gross pay and flag rows where gross and the seven components differ by more than $1. The net difference is reported gross minus the component sum across all rows, including smaller differences. A negative value means the components exceed gross. The source does not explain the discrepancies."
    )
    b.table(
        [
            "Year",
            "Repeated headers",
            "Rows differing by over $1",
            "Net difference",
            "Overtime above regular",
            "At least $200,000",
        ],
        [
            (
                r["year"],
                len(r["headers"]),
                r["gaps"],
                money(r["gross_less_components"]),
                r["above_regular"],
                rate(r["above_200k"]),
            )
            for r in annual
        ],
    )
    b.paragraph(
        "The inflation adjustment multiplies annual gross by the 2024 national annual average CPI-U and divides by each year’s CPI-U. Medians describe payroll rows and can include part-year pay."
    )
    b.links(
        {
            "City earnings reports": "https://data.boston.gov/dataset/employee-earnings-report",
            "BLS annual CPI-U": "https://www.bls.gov/regions/mid-atlantic/data/consumerpriceindexannualandsemiannual_table.htm",
        }
    )
    b.write("boston-earnings-summary.md")


def series_changes(annual, key):
    return [r[key] for r in annual[1:]]


if __name__ == "__main__":
    main()
