"""Build the permit and appeal briefing from the same results as the charts."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from briefing import Briefing, HOURS, DAYS, MONTHS, change, pct  # noqa: E402


def money(v):
    return f"${v:,.2f}" if v >= 0 else f"−${-v:,.2f}"


def billions(v):
    return f"${v / 1e9:.3f}B"


def main():
    b = Briefing(
        HERE,
        "building-permits",
        "Boston building permits and zoning appeals",
        "Permits issued in 2012–2025 · Zoning appeals from 2013 · August 2026 extracts",
    )
    d = b.load("permits_stats")
    q, y, old = d["quality"], d["y2025"], d["y2019"]
    years = d["years"]
    rows = [r for r in d["by_year"] if r["year"] in years]

    def categories(key, title, unit="Permits", divisor=1):
        b.md.append("### " + title)
        items = d[key]
        b.chart(
            key,
            title,
            [r["label"] for r in items],
            {unit: [round(r["value"] / divisor, 3) for r in items]},
            kind="horizontal",
        )
        b.table(
            ["Category", unit if divisor == 1 else "Declared value"],
            [
                (r["label"], r["value"] if divisor == 1 else money(r["value"]))
                for r in items
            ],
        )

    b.tab("overview", "Overview")
    b.stats(
        [
            (y["n"], "unique permits issued in 2025"),
            (change(old["n"], y["n"]), "count change since 2019"),
            (billions(y["valuation"]), "declared value in 2025"),
            (billions(y["without_certificates"]), "excluding occupancy certificates"),
        ]
    )
    b.paragraph(
        f"Permit volume fell from {old['n']:,} to {y['n']:,} between 2019 and 2025. Declared value rose {change(old['valuation'], y['valuation'])} across all permits. Excluding certificates of occupancy changes that trend to {change(old['without_certificates'], y['without_certificates'])}. Neither sum measures spending on distinct projects.",
        warn=True,
    )
    b.chart(
        "permits",
        "Unique permits issued by year",
        years,
        {"Permits": [r["permits"] for r in rows]},
    )
    b.chart(
        "values",
        "Declared value in nominal billions of dollars",
        years,
        {
            name: [round(r[key] / 1e9, 3) for r in rows]
            for name, key in [
                ("All permits", "valuation"),
                ("Excluding certificates", "without_certificates"),
            ]
        },
    )
    b.table(
        ["Year", "Permits", "Declared value", "Excluding certificates"],
        [
            (
                r["year"],
                r["permits"],
                money(r["valuation"]),
                money(r["without_certificates"]),
            )
            for r in rows
        ],
    )

    b.tab("values-detail", "Declared values")
    b.paragraph(
        f"Certificates of occupancy account for {billions(old['certificates'])} in 2019 and {billions(y['certificates'])} in 2025 ({pct(y['certificates'], y['valuation'])} of 2025 value). Certificates COO1649895 and COO1682023 both reference ERT1146231 and each report $87.8 million. A project estimate would require linking permits, certificates and amendments."
    )
    b.chart(
        "certs",
        "Contribution of occupancy certificates in nominal billions of dollars",
        years,
        {
            "Certificates": [
                round((r["valuation"] - r["without_certificates"]) / 1e9, 3)
                for r in rows
            ],
            "Remaining permits": [
                round(r["without_certificates"] / 1e9, 3) for r in rows
            ],
        },
        kind="bar",
        stacked=True,
    )
    b.heading("Values flagged for review")
    b.paragraph(
        f"The full file includes {q['negative_valuations']} negative values and {q['billion_plus_valuations']} values of at least $1 billion. We retain them as recorded. The $2.1 billion plumbing entry needs verification before interpreting the 2022 total.",
        warn=True,
    )
    b.table(
        ["Permit", "Year", "Type", "Declared value"],
        [
            (r["id"], r["year"], r["kind"], money(r["amount"]))
            for r in q["review_values"]
        ],
    )

    b.tab("mix", "Types and occupancy")
    selected = {r["name"]: r["data"] for r in d["stacked"]["series"]}
    other = [
        r["permits"] - sum(series[i] for series in selected.values())
        for i, r in enumerate(rows)
    ]
    b.chart(
        "mixByYear",
        "Annual permits by type",
        years,
        {**selected, "Other types": other},
        kind="bar",
        stacked=True,
    )
    categories("types_2025", "Most frequent permit types in 2025")
    categories("occupancy_2025", "Permits by recorded occupancy group in 2025")
    categories(
        "valuation_2025",
        "Declared value by occupancy in 2025, millions of dollars",
        "$ millions",
        1e6,
    )
    b.paragraph(
        f"The 2025 permits report {money(y['fees'])} in total fees. Occupancy categories group the City codes and can describe overlapping building sizes. A permit count cannot establish how many housing units were built."
    )

    b.tab("place", "Location and status")
    b.paragraph(
        "Neighborhoods approximate ZIP areas. The table shows the most frequent mapped areas. Status is a snapshot of the 2025 issue cohort and can change over time."
    )
    categories("neighborhoods_2025", "Leading ZIP areas for 2025 permit issues")
    categories("status_2025", "Status of 2025 permits at extraction")
    b.tab("timing", "Issue times")
    b.paragraph(
        "These issue fields have no time zone offset. The charts use the clock as recorded and cannot identify construction hours or staff workloads."
    )
    for key, labels, title in [
        ("hour", HOURS, "recorded hour"),
        ("weekday", DAYS, "weekday"),
        ("month", MONTHS, "month"),
    ]:
        values = d[key + "_2025"]
        b.chart(
            key,
            "2025 permits issued by " + title,
            labels,
            {"Permits": values},
            kind="bar",
        )
        b.table([title.capitalize(), "Permits"], zip(labels, values))

    b.tab("appeals", "Zoning appeals")
    a, c = d["zba_2019"], d["zba_2025"]
    b.stats(
        [
            (c["n"], "distinct appeal IDs in 2025"),
            (c["tracker_rows"], "dated tracker rows in 2025"),
            (change(a["n"], c["n"]), "appeal change since 2019"),
        ]
    )
    b.paragraph(
        f"One appeal can reference several applications. From 2019 to 2025, distinct appeals went from {a['n']:,} to {c['n']:,}. Tracker rows went from {a['tracker_rows']:,} to {c['tracker_rows']:,} ({change(a['tracker_rows'], c['tracker_rows'])}). In 2025, {c['missing_parent']} tracker rows lack a parent application ID. Neither series is included in the permit counts."
    )
    appeals = [r for r in d["zba_by_year"] if r["year"] in years]
    b.chart(
        "appealCounts",
        "Appeals and tracker rows by recorded year",
        [r["year"] for r in appeals],
        {
            "Distinct appeals": [r["n"] for r in appeals],
            "Tracker rows": [r["tracker_rows"] for r in appeals],
        },
    )
    b.table(
        ["Year", "Appeals", "Tracker rows", "No parent ID"],
        [(r["year"], r["n"], r["tracker_rows"], r["missing_parent"]) for r in appeals],
    )
    categories(
        "zba_decisions",
        f"Decisions on all {q['zba_appeals']:,} dated appeals, including partial 2026",
        "Appeals",
    )
    categories("zba_districts_2025", "Leading zoning districts in 2025", "Appeals")

    b.tab("coverage", "Coverage and sources")
    b.paragraph(
        f"The City files contain {q['permit_raw']:,} permit rows from {q['permit_min']} through {q['permit_max']}. We removed {q['permit_duplicates']} repeated permit numbers after confirming agreement on the fields used. Annual comparisons start in 2012."
    )
    b.paragraph(
        f"Of {q['zba_raw']:,} tracker rows, {q['zba_kept']:,} have usable dates and represent {q['zba_appeals']:,} distinct appeal IDs. We use the submitted date, then the received date, then the final decision date. Dates range from {q['zba_min']} to {q['zba_max']}."
    )
    b.paragraph(
        f"Partial 2026 contains {d['y2026_ytd']['n']:,} permits and {d['zba_2026_ytd']['n']:,} appeal IDs on {d['zba_2026_ytd']['tracker_rows']:,} rows. Annual trend charts end in 2025."
    )
    b.links(
        {
            "Approved building permits": "https://data.boston.gov/dataset/approved-building-permits",
            "Zoning Board of Appeal tracker": "https://data.boston.gov/dataset/zoning-board-of-appeal-tracker",
        }
    )
    b.write("boston-building-permits-summary.md")


if __name__ == "__main__":
    main()
