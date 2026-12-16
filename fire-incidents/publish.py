"""Generate the fire briefing and charts from the three ZIP-filtered outputs."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from briefing import Briefing, DAYS, HOURS, MONTHS, change, money, pct, ratio  # noqa: E402


def main():
    b = Briefing(HERE, "fire", "Boston fire incidents and estimated losses",
                 "Annual trends for 2012–2024 and partial 2025–2026 records · City files retrieved December 16, 2026")
    d, a, loss = (b.load(name) for name in ["fire_briefing_stats", "timeline_areas", "fire_issues_loss"])
    years = list(range(2012, 2025))
    volumes = [r["incidents"] for r in d["by_year"] if r["year"] in years]
    fires, buildings, cooking = loss["fire_n_year"], loss["bldg_year"], loss["cook_year"]
    start, y = d["y2012"], d["y2024"]
    if (sum(r["value"] for r in d["top_types_2024"]) != y["n"]
            or sum(r["value"] for r in d["neighborhoods_false_2024"]) != y["false_alarms"]):
        raise ValueError("Rebuild the complete 2024 incident type and false alarm rankings.")
    all_loss, fire_loss = loss["total_loss_2012_2024"], loss["total_fire_loss"]
    if (a["n"] != d["boston_primaries"] or volumes[-1] != y["n"]
            or fires != [r["value"] for r in d["year_fires"] if r["year"] in years]
            or buildings != [r["value"] for r in d["year_building"] if r["year"] in years]
            or sum(r["dollars"] for r in d["year_loss"] if r["year"] in years) != all_loss):
        raise ValueError("Fire outputs have different populations. Rebuild all three from the same inputs.")
    series = {r["name"]: [v for yr, v in zip(d["stacked"]["years"], r["data"], strict=True) if yr in years]
              for r in d["stacked"]["series"]}
    family = "Confined / contained fire (mostly cooking)"
    periods = d["recent_periods"]
    if [r["coding"] for r in periods] != ["legacy", "transition", "category"]:
        raise ValueError("Check the fire reporting periods and coding before publication.")
    start_25, end_25, current = periods
    if (a["legacy_2025"]["n"] != start_25["n"] or loss["legacy_2025_loss"] != start_25["loss"]
            or loss["legacy_2025_fires"] != start_25["fires"]):
        raise ValueError("Early 2025 totals disagree across the fire outputs.")
    excluded = d["unmapped_2026"]
    if current["n"] + excluded["n"] != current["source"]:
        raise ValueError("Mapped and unmapped IDs must account for every 2026 record.")
    if sum(r["n"] for r in d["transition_1xx"]) != end_25["fires"]:
        raise ValueError("December 2025 descriptions must account for every mapped 1xx code.")
    coverage = ("Annual comparisons stop in 2024. The City changed systems in December 2025. "
                f"The files cover only {start_25['days'] + end_25['days']} days in 2025 and {current['days']} days "
                f"in 2026 ({current['first']} to {current['last']}).")
    sensitivity = (f"One estimate dated {current['largest_date']} accounts for {money(current['largest_loss'])} "
                   f"of the {money(current['loss'])} in reported loss across all mapped 2026 incidents "
                   f"({pct(current['largest_loss'], current['loss'])}). Without that record, loss would be "
                   f"{money(current['loss'] - current['largest_loss'])}. We retain the reported estimate.")
    b.tab("summary", "Summary")
    b.stats([(y["n"], "Primary incidents in 2024"), (y["fires"], "Fires in 2024"),
             (y["building_fires"], "Building fires in 2024"), (money(y["loss"]), "2024 estimated loss, all incidents")])
    b.paragraph(f"Boston Fire recorded {start['n']:,} primary incidents in 2012 and {y['n']:,} in 2024 "
                f"({change(start['n'], y['n'])}). Fires changed from {fires[0]:,} to {fires[-1]:,} ({change(fires[0], fires[-1])}). "
                f"Building fires fell from {buildings[0]:,} to {buildings[-1]:,} ({change(buildings[0], buildings[-1])}).")
    b.paragraph(f"Service calls and false alarms made up {pct(y['service'] + y['false_alarms'], y['n'])} of 2024 incidents. "
                f"Fires accounted for {pct(y['fires'], y['n'])}. These figures describe recorded incidents, "
                "which can involve multiple crews or vehicles.")
    b.paragraph(coverage + " " + sensitivity, warn=True)
    b.paragraph(f"The partial 2026 file has {current['source']:,} incident IDs, including {current['n']:,} in mapped ZIPs. "
                f"The City classified {current['fires']:,} of the mapped incidents as Fire. "
                f"The ZIP filter excludes {excluded['n']:,} IDs, including {excluded['fires']:,} in the Fire category.")
    b.chart("cVol", "Primary incidents by year", years, {"Primary incidents": volumes})
    b.chart("cFire", "Fires and the building-fire subset", years, {"All fires": fires, "Building fires (111)": buildings})

    b.tab("recent", "2025 and 2026")
    b.heading("Three separate periods appear in the file")
    b.paragraph("There are no records from March 11 through December 18, 2025 or from January 1 through March 9, 2026. "
                "The table counts observed dates. A date with records can still be incomplete. "
                "Missing periods are left blank in the analysis and never treated as months with zero incidents.", warn=True)
    labels = {"legacy": "Legacy 1xx", "transition": "Transition 1xx", "category": "Fire category"}
    b.table(["First date", "Last date", "Days present", "Source rows", "Mapped IDs", "Fire measure", "Flagged IDs", "Estimated loss"],
            ((r["first"], r["last"], r["days"], r["source"], r["n"], labels[r["coding"]], r["fires"], money(r["loss"]))
             for r in periods))
    b.paragraph(f"The first period uses the legacy primary-incident rules. After the switch on {d['system_change']}, "
                f"the {end_25['n']:,} mapped December IDs had no category values. The {end_25['fires']:,} flags count "
                "codes beginning with 1. Code 135, for example, describes an aircraft emergency and does not confirm "
                "that a fire occurred. In 2026 we count the Fire category directly. Exposure numbers are blank. "
                "These definitions prevent a like-for-like comparison.")
    b.table(["December 2025 code", "Description in the new system", "Mapped IDs"],
            ((r["code"], r["description"], r["n"]) for r in d["transition_1xx"]))
    b.heading("How ZIP coverage affects the partial 2026 totals")
    b.table(["Records", "Incident IDs", "Fire category", "Loss across all categories"], [
        ("Source file", current["source"], current["fires"] + excluded["fires"], money(current["loss"] + excluded["loss"])),
        ("Excluded by ZIP", excluded["n"], excluded["fires"], money(excluded["loss"])),
        ("Mapped ZIPs", current["n"], current["fires"], money(current["loss"])),
    ])
    b.paragraph(f"Of the {excluded['n']:,} excluded records, {excluded['zero_zip']:,} have a ZIP value of 0. "
                "A missing or unmapped ZIP does not establish that an incident happened outside Boston.")
    b.paragraph(sensitivity, warn=True)
    months = [r for r in d["recent_months"] if r["coding"] == "category" and 4 <= r["months"][0] <= 11]
    b.chart("cRecent", "Mapped incident IDs · April–November 2026", MONTHS[3:11],
            {"Incident IDs": [r["n"] for r in months]}, kind="bar")
    b.heading("Observed months and partial months")
    b.table(["First date", "Last date", "Source rows", "Mapped IDs", "Fire measure", "Flagged IDs", "Estimated loss"],
            ((r["first"], r["last"], r["source"], r["n"], labels[r["coding"]], r["fires"], money(r["loss"]))
             for r in d["recent_months"]))
    b.paragraph("All loss amounts cover mapped records of every type. The 2026 chart includes only months with records on every date. "
                "March and December appear in the table with their observed dates.")

    b.tab("overview", "Incident trends")
    b.chart("cMix", "Incident counts by NFIRS group", years, series, kind="bar", stacked=True)
    b.table(["Year", "Primary incidents", "Service calls", "False alarms", "Fires", "Building fires", "Confined cooking"],
            zip(years, volumes, series["Service call"], series["False alarm / false call"], fires, buildings, cooking, strict=True))
    repeats = d["legacy_repeats"]
    additions = repeats["additional_by_year"]
    buildings_by_year = {r["year"]: r["value"] for r in d["year_building"]}
    if any(r["building"] for r in additions):
        largest = max(additions, key=lambda r: r["building"])
        year = largest["year"]
        building_count = buildings_by_year[year]
        b.paragraph(f"Some incident numbers appear with different alarm dates. Counting each date separately "
                    f"would raise the {year} building fire count from {building_count:,} to "
                    f"{building_count + largest['building']:,}. See Sources and coverage for all affected years.", warn=True)
    b.heading("The mix of recorded incidents in 2024")
    b.table(["Incident group", "Incidents", "Share"],
            ((r["label"], r["value"], ratio(r["value"], y["n"])) for r in d["mix_2024"]), ranked=True)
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
    b.table(["2024 incident type", "Count"], ((r["label"], r["value"]) for r in d["top_types_2024"]), ranked=True)
    b.heading("Recorded false alarms by ZIP area")
    b.paragraph("The refreshed extract combines address fields. ZIP groups allow comparison without inferring a street from free text. "
                "An area count cannot identify a repeatedly malfunctioning alarm or a responsible owner.")
    b.table(["ZIP area", "2024 false alarms"], ((r["label"], r["value"]) for r in d["neighborhoods_false_2024"]), ranked=True)
    b.heading("District totals")
    districts = d["district_series_2024"]
    b.table(["District", "2024 incidents", "Fires", "Fire share", "Service calls", "False alarms"],
            ((key, sum(v.values()), v.get("Fire", 0), ratio(v.get("Fire", 0), sum(v.values())),
              v.get("Service call", 0), v.get("False alarm / false call", 0)) for key, v in districts.items()))
    missing = y["n"] - sum(sum(v.values()) for v in districts.values())
    if missing:
        b.paragraph("One incident in 2024 has no numeric district." if missing == 1
                    else f"{missing:,} incidents in 2024 have no numeric district.")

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
              money(a["loss_2012_2024"][name])) for name, n in a["totals_2012_2024"].items()), ranked=True)
    b.table(["Year", "Most primary incidents", "Count", "Most fires", "Fires"],
            ((r["year"], r["top_volume"], r["top_volume_n"], r["top_fire"], r["top_fire_n"]) for r in a["yearly"] if r["year"] in years))

    b.tab("loss", "Fire types and loss")
    b.paragraph(coverage + " " + sensitivity, warn=True)
    b.heading("Annual estimates for 2012–2024")
    b.stats([(money(all_loss), "All estimated loss, 2012–2024"), (money(fire_loss), "Loss on fire incidents"),
             (money(loss["total_bldg_loss"]), "Building fires (111)"), (money(loss["total_cooking_loss"]), "Confined cooking (113)")])
    b.paragraph(f"Confined cooking fires (113) accounted for {sum(cooking):,} of {sum(fires):,} fires "
                f"({pct(sum(cooking), sum(fires))}) and {money(loss['total_cooking_loss'])} in estimated loss. "
                f"The larger confined group (113–118) includes {dict(loss['family_tot'])[family]:,} fires and "
                f"{money(loss['family_loss'][family])} in loss. The table below uses that larger group.")
    b.paragraph(f"Of {y['cooking']:,} confined cooking fires in 2024, {y['cooking_mf']:,} were in multifamily dwellings. "
                f"Across all 13 years, {sum(buildings):,} building fires (111) accounted for "
                f"{pct(loss['total_bldg_loss'], all_loss)} of all estimated loss. The broader structure group also includes codes 110 and 112.")
    b.chart("cCookBldg", "Confined cooking and building fires by individual code", years,
            {"Confined cooking (113)": cooking, "Building (111)": buildings})
    b.chart("cFamily", "Fires by broader group", years, loss["family_year"], kind="bar", stacked=True)
    b.table(["Fire group · 2012–2024", "Fires", "Fire share", "Estimated loss"],
            ((name, count, ratio(count, sum(fires)), money(loss["family_loss"][name])) for name, count in loss["family_tot"]))
    b.paragraph(f"Estimated loss combines reported property and contents damage in nominal dollars. "
                f"{loss['total_loss_events']:,} incidents recorded positive amounts. Estimates may be incomplete and differ from insurance payments.")
    b.chart("cLoss", "Estimated loss by year · nominal dollars", years,
            {label: [r[key] for r in loss["loss_year"]] for key, label in
             [("dollars", "All incidents"), ("building", "Building fires")]}, kind="bar", currency=True)
    b.chart("cCumLoss", "Cumulative estimated loss · nominal dollars", years,
            {"All incidents": loss["cum"]}, currency=True)
    b.table(["Year", "Positive loss records", "All loss", "Fire loss", "Building fire loss"],
            ((r["year"], r["events"], money(r["dollars"]), money(r["fire"]), money(r["building"])) for r in loss["loss_year"]))

    b.tab("notes", "Sources and coverage")
    b.heading("Which records enter the analysis")
    q = d["quality"]
    b.table(["Cleaning step", "Records"], [
        ("All incident rows from the three source files", q["raw"]),
        ("After the system change, analyzed separately", end_25["source"] + current["source"]),
        ("Legacy rows through March 10, 2025", q["legacy_raw"]),
        ("Excluded without a three-digit numeric incident code", q["drop_bad_incident_type"]),
        ("Extra rows with a repeated incident and exposure number", q["drop_duplicate"]), ("Retained before exposure filter", q["kept"]),
        ("Secondary exposures excluded", q["kept_exposures"]), ("Primary incidents", d["primaries"]),
        ("Unmapped or missing ZIP excluded", q["unmapped_zip_primaries"]), ("Mapped primaries through March 10, 2025", d["boston_primaries"]),
        ("Mapped primaries in 2012–2024", sum(volumes))])
    b.paragraph("The legacy analysis uses three-digit National Fire Incident Reporting System (NFIRS) codes. Some local codes contain letters, "
                "including drills and other activities. Those records fall outside the selected code format. "
                "A primary has exposure number zero. Only ZIP codes in the published mapping qualify, even if a city section is present.")
    b.paragraph("After the system change, each incident ID occurs once. We include every ID in a mapped ZIP, "
                "even when the numeric type is missing. The filing gaps and coding change prevent a full-year comparison. "
                "Loss totals retain nonnegative reported amounts, including unusually large estimates.")
    b.heading("When incident numbers repeat")
    b.paragraph(f"The legacy files contain {repeats['keys']:,} repeated combinations of incident number and exposure "
                f"number. Of these, {repeats['different_dates_and_addresses']:,} have both different dates and different "
                f"addresses and {repeats['different_types']:,} have different incident types. The records alone cannot tell us "
                "whether these are corrections or separate events.", warn=True)
    b.paragraph("The main series keeps one eligible record per combination, using the latest alarm date. "
                "For ties on the same date we sort the cleaned records by field name and value and keep the first. "
                "This makes the choice independent of file order. A later alarm date does not establish a correction.")
    if additions:
        b.paragraph("The alternative counts each distinct alarm date once for the same incident and exposure number. "
                    "Both methods exclude secondary exposures and unmapped ZIPs. Only years with additional mapped "
                    "incidents appear below.")
        volumes_by_year = {r["year"]: r["incidents"] for r in d["by_year"]}
        fires_by_year = {r["year"]: r["value"] for r in d["year_fires"]}
        loss_by_year = {r["year"]: r["dollars"] for r in d["year_loss"]}
        comparison = []
        for extra in additions:
            yr = extra["year"]
            comparison.append((yr, "Main series", volumes_by_year[yr], fires_by_year[yr],
                               buildings_by_year[yr], money(loss_by_year[yr])))
            comparison.append((yr, "By alarm date", volumes_by_year[yr] + extra["incidents"],
                               fires_by_year[yr] + extra["fires"], buildings_by_year[yr] + extra["building"],
                               money(loss_by_year[yr] + extra["loss"])))
        b.table(["Year", "Counting rule", "Primary incidents", "Fires", "Building fires", "Estimated loss"], comparison)
        added_loss = sum(r["loss"] for r in additions)
        b.paragraph(f"The alternative adds {sum(r['incidents'] for r in additions):,} mapped primary incidents "
                    f"and {money(added_loss)} in estimated loss across all years.")
    b.heading("Decisions that need more evidence")
    b.paragraph("The incident file has limited EMS coverage. Evaluating staffing, dispatch changes or overtime savings requires crew assignments, "
                "durations, simultaneous calls, safety outcomes and labor costs. Employee earnings are a separate series.")
    b.links({"City fire incident data and code lists": "https://data.boston.gov/dataset/fire-incident-reporting",
             "City release metadata": "https://data.boston.gov/api/3/action/package_show?id=fire-incident-reporting",
             "Employee earnings": "https://dharit13.github.io/boston_public_data_analysis/earnings/"})
    b.write("boston-fire-summary.md")


if __name__ == "__main__":
    main()
