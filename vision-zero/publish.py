"""Generate the Vision Zero page and summary from one dated extract."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from briefing import Briefing, DAYS, HOURS, MONTHS, change, pct  # noqa: E402


def main():
    b = Briefing(
        HERE,
        "vision-zero",
        "Boston crash dispatches and traffic deaths",
        "2015–2025 and partial 2026 · Boston local time · December 14, 2026 City releases downloaded December 16",
    )
    d = b.load("vision_zero_stats")
    y = d["y2025"]
    rows = [r for r in d["by_year"] if r["year"] in d["years"]]

    def categories(key, title, unit):
        b.md.append("### " + title)
        items = d[key]
        b.chart(
            key,
            title,
            [r["label"] for r in items],
            {unit: [r["value"] for r in items]},
            kind="horizontal",
        )
        b.table(["Category", unit], [(r["label"], r["value"]) for r in items])

    b.tab("overview", "Overview")
    b.stats(
        [
            (y["n"], "dispatch records in 2025"),
            (y["per_day"], "dispatches per day"),
            (d["deaths_2025"], "recorded traffic deaths in 2025"),
            (change(d["y2019"]["n"], y["n"]), "dispatch change since 2019"),
        ]
    )
    b.paragraph(
        f"Boston recorded {d['y2019']['n']:,} crash dispatches in 2019 and {y['n']:,} in 2025. Boston EMS changed how it identified motor vehicle cases in June 2024. That break limits what the decline can tell us about road safety.",
        warn=True,
    )
    b.paragraph(
        f"The 2026 files contain {d['y2026_ytd']['n']:,} dispatches through {d['date_span']['crashes']['max']} and {d['deaths_2026_ytd']} traffic deaths. The latest recorded death was on {d['date_span']['fatalities']['max']}. Annual comparisons end in 2025."
    )
    b.chart(
        "dispatches",
        "911 crash dispatch records by year",
        d["years"],
        {"Dispatches": [r["crashes"] for r in rows]},
    )
    b.chart(
        "fatalities",
        "Traffic deaths recorded separately by year",
        d["years"],
        {"Deaths": [r["deaths"] for r in rows]},
        kind="bar",
    )
    b.table(
        ["Year", "Dispatches", "Traffic deaths"],
        [(r["year"], r["crashes"], r["deaths"]) for r in rows],
    )

    b.tab("modes", "Travel modes")
    b.chart(
        "mix",
        "Dispatch records by travel mode",
        d["years"],
        {s["name"]: s["data"] for s in d["stacked"]["series"]},
        kind="bar",
        stacked=True,
    )
    categories("modes_2025", "Dispatches by mode in 2025", "Dispatches")
    ped = dict((r["label"], r["value"]) for r in d["deaths_modes_2025"]).get(
        "Pedestrian", 0
    )
    b.paragraph(
        f"Pedestrians accounted for {ped} of {d['deaths_2025']} recorded deaths ({pct(ped, d['deaths_2025'])}). The fatality file has narrower jurisdictional coverage, including exclusions for State Police cases. Dividing deaths by dispatches would combine different populations.",
        warn=True,
    )
    categories("deaths_modes_2025", "Recorded deaths by mode in 2025", "Deaths")
    categories("deaths_modes", "Recorded deaths by mode across 2015–2025", "Deaths")

    b.tab("timing", "Dispatch times")
    peak, quiet = y["peak_hour"], y["quiet_hour"]
    day = d["weekday_2025"].index(max(d["weekday_2025"]))
    b.paragraph(
        f"In 2025 the busiest hour started at {HOURS[peak]} with {d['hour_2025'][peak]:,} dispatches. The quietest started at {HOURS[quiet]} with {d['hour_2025'][quiet]:,}. {DAYS[day]} had the largest weekday count ({d['weekday_2025'][day]:,}). These are dispatch times. The files do not establish the precise crash time or staffing needs."
    )
    for key, labels, title in [
        ("hour", HOURS, "Boston hour"),
        ("weekday", DAYS, "weekday"),
        ("month", MONTHS, "month"),
    ]:
        counts = d[key + "_2025"]
        b.chart(
            key,
            "2025 dispatches by " + title,
            labels,
            {"Dispatches": counts},
            kind="bar",
        )
        b.table([title.capitalize(), "Dispatches"], zip(labels, counts))

    b.tab("streets", "Locations")
    b.paragraph(
        "Street names come from the primary field when available, then the reported cross streets. The counts reflect exposure, road length and reporting patterns. A risk comparison would need traffic volumes."
    )
    categories("location_2025", "2025 dispatches by location type", "Dispatches")
    categories("streets_2025", "Most frequent street labels in 2025", "Dispatches")

    b.tab("sources", "Coverage and sources")
    q = d["quality"]
    b.paragraph(
        f"The two files contain {q['crash_kept']:,} dispatch records and {q['fat_kept']:,} fatality records including partial 2026. We convert each timestamp to America/New_York before computing calendar fields, including daylight saving time."
    )
    b.paragraph(
        f"The last 2026 dispatch is dated {d['date_span']['crashes']['max']} ({d['y2026_ytd']['n']:,} records this year). The last recorded death is dated {d['date_span']['fatalities']['max']} ({d['deaths_2026_ytd']} this year). These are the last dates observed in each file. Both partial series are excluded from the annual charts."
    )
    b.paragraph(
        "City releases can revise past years. The earlier extract listed 14 deaths in 2025, including 11 pedestrians. These charts use the December revision throughout."
    )
    b.links(
        {
            "City crash dispatch metadata": "https://data.boston.gov/dataset/vision-zero-crash-records",
            "City fatality metadata": "https://data.boston.gov/dataset/vision-zero-fatality-records",
        }
    )
    b.write("boston-vision-zero-summary.md")


if __name__ == "__main__":
    main()
