"""Generate the fire briefing and charts from the three ZIP-filtered outputs."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from briefing import Briefing, DAYS, HOURS, MONTHS, change, pct  # noqa: E402


def millions(n):
    return f"${n / 1_000_000:,.2f}M"


def main():
    b = Briefing(HERE, "fire", "Boston fire incidents and estimated losses",
                 "Primary incidents in mapped Boston ZIP codes · 2012–2024 · August 27, 2026 snapshot")
    d, a, loss = (b.load(name) for name in ["fire_briefing_stats", "timeline_areas", "fire_issues_loss"])
    years = list(range(2012, 2025))
    volumes = [r["incidents"] for r in d["by_year"] if r["year"] in years]
    fires, buildings, cooking = loss["fire_n_year"], loss["bldg_year"], loss["cook_year"]
    start, y = d["y2012"], d["y2024"]
    all_loss, fire_loss = loss["total_loss_2012_2024"], loss["total_fire_loss"]
    if (a["n"] != d["boston_primaries"] or volumes[-1] != y["n"]
            or fires != [r["value"] for r in d["year_fires"] if r["year"] in years]
            or buildings != [r["value"] for r in d["year_building"] if r["year"] in years]
            or sum(r["dollars"] for r in d["year_loss"] if r["year"] in years) != all_loss):
        raise ValueError("Fire outputs have different populations. Rebuild all three from the same inputs.")
    series = {r["name"]: [v for yr, v in zip(d["stacked"]["years"], r["data"], strict=True) if yr in years]
              for r in d["stacked"]["series"]}
    family = "Confined / contained fire (mostly cooking)"
    span = d["y2025_span"]
    b.tab("summary", "Summary")
    b.stats([(y["n"], "Primary incidents in 2024"), (y["fires"], "Fires in 2024"),
             (y["building_fires"], "Building fires in 2024"), (millions(y["loss"]), "2024 estimated loss, all incidents")])
    b.paragraph(f"Boston Fire recorded {start['n']:,} primary incidents in 2012 and {y['n']:,} in 2024 "
                f"({change(start['n'], y['n'])}). Fires changed from {fires[0]:,} to {fires[-1]:,} ({change(fires[0], fires[-1])}). "
                f"Building fires fell from {buildings[0]:,} to {buildings[-1]:,} ({change(buildings[0], buildings[-1])}).")
    b.paragraph(f"Service calls and false alarms made up {pct(y['service'] + y['false_alarms'], y['n'])} of 2024 incidents. "
                f"Fires accounted for {pct(y['fires'], y['n'])}. These figures describe recorded incidents, "
                "which can involve multiple crews or vehicles.")
    b.chart("cVol", "Primary incidents by year", years, {"Primary incidents": volumes})
    b.chart("cFire", "Fires and the building-fire subset", years, {"All fires": fires, "Building fires (111)": buildings})
    b.paragraph(f"All charts use the same ZIP rule. The saved file contains {span['n']:,} mapped primary incidents "
                f"from {span['min']} through {span['max']}. Annual charts stop at 2024.", warn=True)

    b.tab("overview", "Incident trends")
    b.chart("cMix", "Incident counts by NFIRS group", years, series, kind="bar", stacked=True)
    b.table(["Year", "Primary incidents", "Service calls", "False alarms", "Fires", "Building fires", "Confined cooking"],
            zip(years, volumes, series["Service call"], series["False alarm / false call"], fires, buildings, cooking, strict=True))
    b.heading("The mix of recorded incidents in 2024")
    b.table(["Incident group", "Incidents", "Share"], ((r["label"], r["value"], pct(r["value"], y["n"])) for r in d["mix_2024"]))
    b.heading("January and February only")
    jan, feb = d["jan_feb"]["2024"], d["jan_feb"]["2025"]
    b.paragraph("The first two months are present in both years. The 2024 period had 60 days, including leap day, "
                f"and 2025 had 59. Daily averages were {jan['n']/60:.1f} and {feb['n']/59:.1f} primary incidents respectively. "
                "March 2025 is incomplete.")
    b.table(["Measure", "Jan–Feb 2024", "Jan–Feb 2025", "Count change"],
            ((label, jan[key], feb[key], change(jan[key], feb[key]))
             for key, label in [("n", "Primary incidents"), ("service", "Service calls"), ("false", "False alarms"),
                                ("fires", "Fires"), ("building", "Building fires")]))

    b.tab("department", "Timing and types")
    b.paragraph(f"In 2024, the most common alarm hour began at {HOURS[y['peak_hour']]}. "
                f"Among fires it began at {HOURS[y['fire_peak_hour']]}. Recorded alarm times provide no measure of time on scene.")
    for key, label, ticks, column in [("cHourAll", "Primary incidents by alarm hour", HOURS, "hour_2024"),
                                     ("cHourFire", "Fires by alarm hour", HOURS, "hour_fire_2024"),
                                     ("cWeek", "Primary incidents by weekday", DAYS, "weekday_2024"),
                                     ("cMonth", "Primary incidents by month", MONTHS, "month_2024")]:
        b.chart(key, label + " · 2024", ticks, {"Count": d[column]}, kind="bar")
    b.table(["Frequent incident types in 2024", "Count"], ((r["label"], r["value"]) for r in d["top_types_2024"]))
    b.heading("False alarms by street and ZIP")
    b.paragraph("A street and ZIP can contain many buildings. These counts cannot identify a repeatedly malfunctioning alarm or a responsible owner.")
    b.table(["Street and ZIP", "2024 false alarms"], ((r["label"], r["value"]) for r in d["repeat_false"]))
    b.heading("District totals")
    districts = d["district_series_2024"]
    b.table(["District", "2024 incidents", "Fires", "Fire share", "Service calls", "False alarms"],
            ((key, sum(v.values()), v.get("Fire", 0), pct(v.get("Fire", 0), sum(v.values())),
              v.get("Service call", 0), v.get("False alarm / false call", 0)) for key, v in districts.items()))
    missing = y["n"] - sum(sum(v.values()) for v in districts.values())
    if missing:
        b.paragraph(f"Another {missing:,} 2024 incidents have no numeric district.")

    b.tab("city", "ZIP areas")
    leader = a["fire_leader"]
    b.paragraph(f"{leader} recorded the most fires in {a['years_fire_first'][leader]} of {len(years)} years. "
                f"Its fire count changed from {a['fire_lines'][leader][0]:,} to {a['fire_lines'][leader][-1]:,}. "
                "The Dorchester group combines 02121, 02122, 02124 and 02125. ZIP groups approximate neighborhoods. "
                "Use counts for recorded volume. Comparing individual risk would require population or building exposures.")
    for key, text, field in [("cAreaFire", "Fires", "fire_lines"), ("cAreaVol", "Primary incidents", "volume_lines"),
                             ("cBldgArea", "Building fires", "building_lines")]:
        high = sorted(a[field], key=lambda area: -sum(a[field][area]))[:5]
        b.chart(key, text + " in the five highest-count areas for 2012–2024", years, {area: a[field][area] for area in high})
    b.table(["ZIP area · 2012–2024", "Incidents", "Fires", "Building fires", "Confined cooking", "All loss"],
            ((name, n, a["fires_2012_2024"][name], a["building_2012_2024"][name], a["cooking_2012_2024"][name],
              millions(a["loss_2012_2024"][name])) for name, n in a["totals_2012_2024"].items()))
    b.table(["Year", "Most primary incidents", "Count", "Most fires", "Fires"],
            ((r["year"], r["top_volume"], r["top_volume_n"], r["top_fire"], r["top_fire_n"]) for r in a["yearly"] if r["year"] in years))

    b.tab("loss", "Fire types and loss")
    b.stats([(millions(all_loss), "All estimated loss, 2012–2024"), (millions(fire_loss), "Loss on fire incidents"),
             (millions(loss["total_bldg_loss"]), "Building fires (111)"), (millions(loss["total_cooking_loss"]), "Confined cooking (113)")])
    b.paragraph(f"Confined cooking fires (113) accounted for {sum(cooking):,} of {sum(fires):,} fires "
                f"({pct(sum(cooking), sum(fires))}) and {millions(loss['total_cooking_loss'])} in estimated loss. "
                f"The larger confined group (113–118) includes {dict(loss['family_tot'])[family]:,} fires and "
                f"{millions(loss['family_loss'][family])} in loss. The table below uses that larger group.")
    b.paragraph(f"Of {y['cooking']:,} confined cooking fires in 2024, {y['cooking_mf']:,} were in multifamily dwellings. "
                f"Across all 13 years, {sum(buildings):,} building fires (111) accounted for "
                f"{pct(loss['total_bldg_loss'], all_loss)} of all estimated loss. The broader structure group also includes codes 110 and 112.")
    b.chart("cCookBldg", "Confined cooking and building fires by individual code", years,
            {"Confined cooking (113)": cooking, "Building (111)": buildings})
    b.chart("cFamily", "Fires by broader group", years, loss["family_year"], kind="bar", stacked=True)
    b.table(["Fire group · 2012–2024", "Fires", "Fire share", "Estimated loss"],
            ((name, count, pct(count, sum(fires)), millions(loss["family_loss"][name])) for name, count in loss["family_tot"]))
    b.paragraph(f"Estimated loss combines reported property and contents damage in nominal dollars. "
                f"{loss['total_loss_events']:,} incidents recorded positive amounts. Estimates may be incomplete and differ from insurance payments.")
    b.chart("cLoss", "Estimated loss by year · millions of nominal dollars", years,
            {label: [round(r[key]/1e6, 3) for r in loss["loss_year"]] for key, label in
             [("dollars", "All incidents"), ("building", "Building fires")]}, kind="bar")
    b.chart("cCumLoss", "Cumulative estimated loss · millions of nominal dollars", years,
            {"All incidents": [round(n/1e6, 3) for n in loss["cum"]]})
    b.table(["Year", "Positive loss records", "All loss", "Fire loss", "Building fire loss"],
            ((r["year"], r["events"], millions(r["dollars"]), millions(r["fire"]), millions(r["building"])) for r in loss["loss_year"]))

    b.tab("notes", "Sources and coverage")
    b.heading("Which records enter the analysis")
    q = d["quality"]
    b.table(["Cleaning step", "Records"], [
        ("Source incident rows", q["raw"]), ("Excluded without a three-digit numeric incident code", q["drop_bad_incident_type"]),
        ("Duplicate incident and exposure pairs removed", q["drop_duplicate"]), ("Retained before exposure filter", q["kept"]),
        ("Secondary exposures excluded", q["kept_exposures"]), ("Primary incidents", d["primaries"]),
        ("Unmapped or missing ZIP excluded", q["unmapped_zip_primaries"]), ("Mapped primaries through March 10, 2025", d["boston_primaries"]),
        ("Mapped primaries in 2012–2024", sum(volumes))])
    b.paragraph("The analysis uses three-digit National Fire Incident Reporting System (NFIRS) codes. Some local codes contain letters, "
                "including drills and other activities. Those records fall outside the selected code format. "
                "A primary has exposure number zero. Only ZIP codes in the published mapping qualify, even if a city section is present.")
    b.paragraph(f"The saved 2025 extract ends on {span['max']} with {loss['fires_2025_ytd']:,} fires and "
                f"{millions(loss['loss_2025_ytd'])} in estimated loss across all mapped incidents. "
                "The City documents a coding change in December 2025. Later extracts must be checked separately before combining periods.", warn=True)
    b.heading("Decisions that need more evidence")
    b.paragraph("The incident file has limited EMS coverage. Evaluating staffing, dispatch changes or overtime savings requires crew assignments, "
                "durations, simultaneous calls, safety outcomes and labor costs. Employee earnings are a separate series.")
    b.links({"City fire incident data and code lists": "https://data.boston.gov/dataset/fire-incident-reporting",
             "City release metadata": "https://data.boston.gov/api/3/action/package_show?id=fire-incident-reporting",
             "Employee earnings": "https://dharit13.github.io/boston_public_data_analysis/earnings/"})
    b.write("boston-fire-summary.md")


if __name__ == "__main__":
    main()
