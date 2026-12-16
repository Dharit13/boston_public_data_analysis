"""Publish the police charts and text from the same dated results."""
from datetime import date
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from briefing import Briefing, DAYS, HOURS, MONTHS, change, pct, ratio  # noqa: E402


def main():
    b = Briefing(HERE, "crime", "Boston police reports and shooting victims",
                 "Annual trends and partial 2026 records · City files retrieved December 16, 2026")
    data = b.load("crime_briefing_stats")
    y, q, partial = data["y2025"], data["quality"], data["y2026_ytd"]
    if sum(r["value"] for r in y["top_desc"]) != y["n"]:
        raise ValueError("Rebuild the complete 2025 primary description ranking.")
    s, shots = data["shootings"], data["shots_fired"]
    years = data["years"]
    bicycle_no_mv = q["bicycle_no_mv_by_year"]
    victim_years = [r["year"] for r in s["by_year"]]
    totals = {r["year"]: r["n"] for r in s["by_year"]}
    by_year = {r["year"]: r for r in s["core_by_year"]}
    last = by_year[2025]
    lead = {r["year"]: r for r in s["leaders"]}
    districts = data["district_profile_2025"]
    before, gap, after = q["march_2024_windows"]
    low_days = q["low_days_2024"]
    flags = {r["date"]: r["reports"] for r in low_days}
    warning = (f"On {len(low_days)} dates in 2024, report counts fell below half the median for nearby matching weekdays. "
               f"February 5 had {flags['2024-02-05']} reports, March 8–13 had {gap} combined and March 14 had "
               f"{flags['2024-03-14']}. These low counts could reflect reporting gaps. The analysis keeps the "
               "published counts and makes no adjustment for possible omissions.")

    half_25, half_26 = data["matched_periods"]["jan_jun"]
    nov_25, nov_26 = data["matched_periods"]["jan_nov"]
    report_delta = nov_26["reports"] - nov_25["reports"]
    medical_delta = nov_26["sick"] - nov_25["sick"]
    b.tab("summary", "Summary")
    b.stats([(y["n"], "Distinct police report IDs in 2025"), (last["n"], "Shooting victims in 2025"),
             (pct(last["core"], last["n"]), "Victims in B2, B3 and C11 in 2025"),
             (y["shop"], "Reports mentioning shoplifting in 2025")])
    b.paragraph(f"The public police file contains {y['n']:,} reports in 2025, a change of "
                f"{change(data['volume'][3], y['n'])} from 2019. The separate shooting file recorded "
                f"{totals[2019]} victims in 2019 and {totals[2025]} in 2025 ({change(totals[2019], totals[2025])}). "
                "One shooting can injure several people. These two measures describe different events.")
    b.paragraph(f"From January through November, the report count rose from {nov_25['reports']:,} in 2025 "
                f"to {nov_26['reports']:,} in 2026 ({change(nov_25['reports'], nov_26['reports'])}). "
                f"Sick or medical reports accounted for {medical_delta:,} of the {report_delta:,} additional reports "
                f"({pct(medical_delta, report_delta)}). The change in total reports cannot establish a change in crime. "
                f"The separate shooting file recorded {nov_25['victims']} victims in those months in 2025 and {nov_26['victims']} in 2026.")
    b.paragraph(warning, warn=True)
    b.chart("cVol", "Police report IDs by year · possible gaps in 2024", years, {"Reports": data["volume"]})
    b.chart("cShootStack", "Shooting victims by outcome", victim_years,
            {"Nonfatal": [r["nonfatal"] for r in s["by_year"]], "Fatal": [r["fatal"] for r in s["by_year"]]},
            kind="bar", stacked=True)
    b.paragraph(f"In 2025, {districts[0]['district']} recorded the most reports ({districts[0]['incidents']:,}). "
                f"{lead[2025]['district']} recorded the most shooting victims ({lead[2025]['n']}). "
                "District totals reflect reporting patterns and activity. Population, visitors and time spent in each area also affect comparisons.")

    b.tab("recent", "2026 so far")
    b.heading("The same months in 2025 and 2026")
    b.paragraph(f"The first half of 2026 had {half_26['reports']:,} published report IDs, "
                f"{change(half_25['reports'], half_26['reports'])} from the first half of 2025. "
                f"The change narrowed to {change(nov_25['reports'], nov_26['reports'])} over January–November. "
                "These windows overlap. The public files can be revised after publication.")
    b.chart("cRecent", "Police reports by month · January–November", MONTHS[:11],
            {"2025": data["month_2025"][:11], "2026": data["month_2026"][:11]}, kind="bar")
    measures = [("reports", "RMS report IDs"), ("selected", "Selected offenses"),
                ("sick", "Sick or medical descriptions"), ("shop", "Shoplifting descriptions"),
                ("victims", "Shooting victims"), ("fatal", "Fatal shooting victims"),
                ("shots_rows", "Shots-fired rows"), ("shots_ids", "Distinct shots-fired IDs")]
    b.table(["Measure", "Jan–Jun 2025", "Jan–Jun 2026", "Jan–Nov 2025", "Jan–Nov 2026", "Jan–Nov change"],
            ((label, half_25[key], half_26[key], nov_25[key], nov_26[key], change(nov_25[key], nov_26[key]))
             for key, label in measures))
    b.paragraph("Selected offenses use the custom rule under Report trends. Victims and shots-fired IDs come from "
                "separate files. These measures cannot be added together or used to infer the number of unreported incidents.")
    b.paragraph(f"The last recorded RMS date, {partial['through']}, has {partial['last_day_reports']:,} reports. "
                "December is partial and excluded from these comparisons. Boston Police publishes shooting and "
                "shots-fired records with a seven-day delay. The last observed event can precede the reporting cutoff.", warn=True)

    b.tab("overview", "Report trends")
    b.paragraph("These are public records management system (RMS) reports. The City excludes some incidents and reporting practices changed. "
                "The file switches from multiple offenses per report through 2018 to one published row per report from 2019. "
                "Use caution when comparing offense groups across that boundary.")
    b.table(["Year", "Reports", "Selected offenses", "Service and admin", "Shoplifting", "Sick or medical", "Investigate person"],
            zip(years, data["volume"], data["year_serious"], data["year_service"], data["year_shop"],
                data["year_sick"], data["year_invest_person"]))
    b.heading("What the selected offense count measures")
    b.paragraph("The analysis flags reports classified as homicide, a sex offense, robbery, aggravated assault or kidnapping. "
                f"The custom count went from {data['year_serious'][0]:,} in 2016 to {y['serious']:,} in 2025 "
                f"({change(data['year_serious'][0], y['serious'])}). The public records have limited coverage. "
                "This change cannot establish a citywide change in violence or safety.", warn=True)
    b.chart("cSelected", "Reports matching the custom offense rule", years, {"Selected offenses": data["year_serious"]})
    matched = y["through_dec13"]
    b.paragraph(f"From January 1 through December 13, 2025, the public extract yielded {matched['Sex offense']} reports classified "
                f"as sex offenses and {matched['Aggravated assault']:,} classified as aggravated assault. "
                "BPD’s preliminary Part One table lists 151 rapes or attempts and 2,405 aggravated assaults for those dates. "
                "The official table has different coverage and counting rules.")
    b.links({"BPD Part One comparison, page 1": "https://police.boston.gov/wp-content/uploads/2026/12/Pages-from-Weekly-Crime-Overview_-12-13-26.pdf#page=1"})
    b.chart("cMix", "One primary report group per report ID", years,
            {row["name"]: row["data"] for row in data["stacked"]["series"]}, kind="bar", stacked=True)
    b.table(["2025 report group", "Reports", "Share of reports"],
            ((r["label"], r["value"], ratio(r["value"], y["n"])) for r in y["workload"]), ranked=True)
    b.paragraph("Service and administrative reports include investigations, medical assistance, verbal disputes and other service records. "
                "Warrants and trespassing fall under enforcement. The broader assault group also includes threats and harassment.")
    b.paragraph(f"In 2025, Other includes {bicycle_no_mv[years.index(2025)]:,} bicycle injury reports "
                "that explicitly state no motor vehicle was involved. Incidents involving both a bicycle "
                "and a motor vehicle count in Motor vehicle.")
    b.chart("cWorkload", "Descriptions mentioned in reports · flags can overlap", years,
            {"Sick or medical": data["year_sick"], "Investigate person": data["year_invest_person"], "Shoplifting": data["year_shop"]})
    b.paragraph(f"In 2025, {y['sick_or_investigate']:,} reports mentioned a sick or medical assist or an investigation of a person. "
                f"The {y['sick']:,} sick or medical flags include {y['sick_police']:,} police medical records. "
                "These counts cannot establish how many assignments another agency could handle.")

    b.tab("department", "Timing and types")
    b.paragraph(f"The 2025 RMS hour field has {data['hour_2025'][0]:,} reports in the midnight hour. "
                "Unknown times may contribute to that spike. Excluding midnight, all reports peak in the hour beginning "
                f"{HOURS[y['peak_hour']]} and the broader assault and threat group peaks at {HOURS[y['violence_peak_hour']]}. "
                "The clock records occurrence hours as supplied by BPD. Officer dispatch and work duration are unavailable.")
    b.chart("cHourAll", "2025 reports by recorded hour, including midnight", HOURS, {"Reports": data["hour_2025"]}, kind="bar")
    b.chart("cHourViol", "2025 selected offenses, assaults and threats by recorded hour", HOURS,
            {"Reports": data["hour_violence_2025"]}, kind="bar")
    b.chart("cWeek", "2025 reports by weekday", DAYS, {"Reports": data["weekday_2025"]}, kind="bar")
    b.chart("cMonth", "2025 reports by month", MONTHS, {"Reports": data["month_2025"]}, kind="bar")
    b.table(["2025 primary description", "Reports"],
            ((r["label"], r["value"]) for r in y["top_desc"]), ranked=True)
    b.heading("Shoplifting reports by street and district")
    located = sum(r["value"] for r in data["repeat_shop_streets"])
    b.paragraph(f"Of {y['shop']:,} shoplifting reports, {located:,} have both a street and a district. "
                "A street can span many addresses. Listed locations may be places of reporting.")
    b.table(["Street and district", "2025 shoplifting reports"], ((r["label"], r["value"]) for r in data["repeat_shop_streets"]), ranked=True)

    b.tab("city", "Districts")
    b.paragraph("District labels use a familiar neighborhood for orientation. Police district boundaries and neighborhood boundaries differ.")
    b.chart("cAreaVol", "Report volume in the five districts with the most reports in 2025", years,
            {r["district"]: data["area_volume"][r["district"]] for r in districts[:5]})
    b.table(["District", "2025 reports", "Selected offenses", "Service and admin", "Shoplifting"],
            ((r["district"], r["incidents"], r["serious"], r["service"], r["shoplifting"]) for r in districts), ranked=True)
    b.paragraph(f"Another {y['n'] - sum(r['incidents'] for r in districts):,} reports lack a recognized district. "
                "Shoplifting is a description flag, so the columns can overlap.")
    b.chart("cShootArea", "Shooting victims in the six highest-count districts across 2015–2025", victim_years, s["area_series"])
    b.table(["Year", "Most reports", "Reports", "Most shooting victims", "Victims"],
            ((r["year"], r["volume_district"], r["volume"], lead[r["year"]]["district"], lead[r["year"]]["n"])
             for r in data["leaders"] if r["year"] in years))
    b3_years = [str(r["year"]) for r in s["leaders"] if r["district"] == "B3"]
    b.paragraph("B3 led in shooting victims in " + ", ".join(b3_years[:-1]) + " and " + b3_years[-1]
                + ". District counts alone cannot determine staffing levels or response times.")

    b.tab("guns", "Shooting records")
    b.paragraph(f"Across 2015–2025, the file records {s['n']:,} victims, including {s['fatal']:,} fatalities. "
                f"B2, B3 and C11 account for {s['core_b2_b3_c11']:,} ({s['core_share']}%). "
                f"In 2025 the same districts account for {last['core']} of {last['n']} ({last['share']:.0f}%).")
    b.chart("cCore", "Share of shooting victims in B2, B3 and C11 (%)", victim_years, {"Percent": [r["share"] for r in s["core_by_year"]]})
    b.table(["Year", "Victims", "Fatal", "B2, B3, C11", "Share", "Shots-fired rows", "Distinct shots-fired IDs"],
            ((v["year"], v["n"], v["fatal"], c["core"], ratio(c["core"], v["n"]), t["n"], t["distinct_ids"])
             for v, c, t in zip(s["by_year"], s["core_by_year"], shots["by_year"], strict=True)))
    b.paragraph(f"The separate shots-fired file covers reports of gunfire without a struck victim. Its {shots['n']:,} rows contain "
                f"{shots['distinct_ids']:,} distinct IDs in 2015–2025. Repeated IDs can represent duplicates or differing records. "
                "The counts remain separate.")
    b.chart("cShots", "Shots-fired records without a struck victim", victim_years,
            {"Distinct IDs": [r["distinct_ids"] for r in shots["by_year"]]}, kind="bar")
    shot_rows = {r["label"]: r["value"] for r in shots["districts"]}
    b.table(["District · 2015–2025", "Victims", "Victim share", "Shots-fired rows"],
            ((r["label"], r["value"], ratio(r["value"], s["n"]), shot_rows[r["label"]]) for r in s["districts"]), ranked=True)
    b.heading("Victims in the 2015–2025 file")
    for key in ("race", "gender"):
        b.table(["Recorded " + key, "Victims", "Share of all victims"],
                ((r["label"], r["value"], ratio(r["value"], s["n"])) for r in s[key]), ranked=True)
    b.paragraph(f"The multi-victim flag appears on {s['multi_victim']:,} victim rows. Each table includes unknown values. "
                "These are descriptive counts. Risk comparisons require appropriate population and exposure measures.")
    guns = data["guns"]["by_year"]
    b.chart("cGuns", "Citywide firearm recoveries by reported category", years,
            {name: [guns[str(year)][key] for year in years] for key, name in
             [("crime", "Crime"), ("safeguard", "Safeguard"), ("buyback", "Buyback")]}, kind="bar", stacked=True)
    b.paragraph("The recovery file has 237–259 dated rows per year in 2016–2020 and 365 per year in 2021–2025. "
                "February 8, 2024 is absent. The totals sum reported counts. A missing date or blank field cannot establish zero recoveries. "
                "The series cannot establish firearm prevalence or explain changes in shootings.")

    b.tab("notes", "Sources and coverage")
    b.heading("Partial 2026 extracts")
    b.table(["Measure", "Last recorded date", "Count"],
            [("RMS reports", partial["through"], partial["n"]), ("Shooting victims", partial["victims_through"], partial["victims"]),
             ("Shots-fired rows", partial["shots_through"], partial["shots_rows"]),
             ("Crime firearm recoveries", data["guns"]["span"]["max"], guns["2026"]["crime"])])
    recovery = data["guns"]
    coverage = f"The last reported recovery counts are dated {recovery['span']['max']}. "
    if recovery["last_row"] > recovery["span"]["max"]:
        coverage += f"Later rows through {recovery['last_row']} have blank counts. "
    b.paragraph(coverage + "The table uses the last date with data in each file. "
                "All four series exclude 2026 from annual comparisons.")
    b.heading("How reports were counted")
    b.paragraph(f"The RMS extracts contained {q['raw']:,} rows and {q['unique_incidents']:,} distinct report IDs, including partial 2015 and 2026. "
                f"Of these, {q['multi_offense_incidents']:,} IDs had more than one offense row. "
                "The code prioritizes one offense using an explicit hierarchy and preserves separate flags for every matching description. "
                "The 2016–2025 window uses the supplied calendar year field and includes reports with missing or external districts.")
    b.paragraph(f"From {years[0]} to {years[-1]}, Other includes {sum(bicycle_no_mv):,} bicycle injury reports "
                "with no motor vehicle involved (code 3004, written as 03004 in older files). Codes 3810 and 3811 "
                "describe motor vehicle incidents involving a bicycle, with and without injury respectively.")
    b.heading("Unusually low daily report counts in 2024")
    b.paragraph("For each of the 366 days, we compared its report count with the median of the four preceding and four following "
                "occurrences of that weekday. This includes dates in late 2023 and early 2025 for days near the year boundaries. "
                "The table shows days below half the comparison median. This check cannot establish whether records are missing.")
    b.table(["Date", "Weekday", "Report IDs", "Same-weekday median", "Share of median"],
            ((r["date"], DAYS[date.fromisoformat(r["date"]).weekday()], r["reports"], f"{r['median']:,.1f}",
              ratio(r["reports"], r["median"])) for r in low_days))
    b.paragraph(f"March 8–13, 2024 had {gap:,} reports in six days. The same weekdays one week earlier "
                f"(March 1–6) had {before:,} reports and one week later (March 15–20) had {after:,}. "
                "All published reports remain in the annual totals.", warn=True)
    b.paragraph("Reports and victims cannot establish staffing needs or quantify hours saved by redirecting calls. "
                "That requires dispatch records, assignment durations, eligibility rules and outcomes. Payroll is analyzed separately.")
    b.links({"City RMS metadata and exclusions": "https://data.boston.gov/api/3/action/package_show?id=crime-incident-reports-august-2015-to-date-source-new-system",
             "Shooting victim reports and publication delay": "https://data.boston.gov/dataset/shootings",
             "Shots-fired reports and publication delay": "https://data.boston.gov/dataset/shots-fired",
             "Daily recovery counts": "https://data.boston.gov/dataset/boston-police-department-firearm-recovery-counts",
             "BPD definitions and dashboards": "https://www.boston.gov/departments/analytics-team/data-boston-police-department",
             "Employee earnings": "https://dharit13.github.io/boston_public_data_analysis/earnings/"})
    b.write("boston-police-summary.md")


if __name__ == "__main__":
    main()
