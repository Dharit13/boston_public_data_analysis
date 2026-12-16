"""Build the Boston 311 page and written briefing from the same analysis result."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from briefing import Briefing, DAYS, HOURS, MONTHS, change, pct  # noqa: E402

page = Briefing(HERE, "311", "Boston 311 service requests",
                "Cases opened from 2016 through partial 2026. The City moved services to a new system in stages. "
                "Annual comparisons use the legacy files.")
d = page.load("311_briefing_stats")
n = d["y2025"]["n"]
sla = d["on_time_2025"]
transition = d["transition"]
annual = {r["year"]: r for r in d["by_year"]}
years = d["years"]
volume = [annual[y]["legacy"] for y in years]
series = {r["name"]: r["data"] for r in d["stacked"]["series"]}
san = series["Sanitation / streets"]
parking = series["Parking / vehicles"]
new_25 = annual[2025]["new"]
ytd = d["y2026_ytd"]
new_ytd = d["new_system_2026"]
delta = annual[2024]["legacy"] - n
early_delta = transition["legacy_jan_sep_2024"] - transition["legacy_jan_sep_2025"]
eligible = sla["eligible"]
rate = pct(sla["ontime"], eligible)

page.tab("summary", "Summary")
page.heading("How 311 requests moved to the new system in 2026")
page.stats([(ytd["n"], f"Legacy cases through {ytd['last_day']}"),
            (new_ytd["n"], f"New-system cases through {new_ytd['last_day']}")])
page.paragraph(
    "Boston moved parking requests to the new system on October 14 and the remaining services on November 5. "
    "The two files have different service definitions and identifiers. Their separate counts show the change in "
    "coverage, so a drop in legacy records alone cannot establish a drop in citywide demand."
)
page.heading(f"In 2025, {rate} of eligible legacy requests closed on time")
page.paragraph(
    f"Boston recorded {n:,} legacy requests opened in 2025. In the September 18, 2026 version of that file, {eligible:,} had closed with a recorded "
    f"target. Of those, {sla['ontime']:,} closed on time and {sla['overdue']:,} closed late. "
    f"Another {sla['open_overdue']:,} were flagged overdue and still open."
)
page.stats([(n, "Legacy requests opened in 2025"), (rate, "On time among closed cases with targets"),
            (sla["open"], "Still open in the 2025 file"), (new_25, "New-system requests opened in 2025")])
page.chart("cOutcomes", "2025 legacy cases by status in the September 2026 file",
           ["On time", "Closed late", "Closed without target", "Open"],
           {"Requests": [sla["ontime"], sla["overdue"], sla["closed_no_target"], sla["open"]]}, kind="horizontal")
page.paragraph(
    f"The legacy file recorded {change(annual[2019]['legacy'], n)} compared with 2019 and "
    f"{change(annual[2024]['legacy'], n)} compared with 2024. Changes in service coverage make it impossible "
    "to tell from these totals alone how demand changed across Boston.", warn=True)
page.tab("overview", "Volume")
page.heading("Monthly openings during the 2026 transition")
common_months = min(len(ytd["monthly"]), len(new_ytd["monthly"])) - 1
page.chart("cTransition", "2026 openings in months fully covered by both files", MONTHS[:common_months],
           {"Legacy": ytd["monthly"][:common_months], "New system": new_ytd["monthly"][:common_months]})
page.paragraph(
    f"The last legacy case opened on {ytd['last_day']} and the last new-system case on {new_ytd['last_day']}. "
    "The chart omits the final, partial months. The table includes them. A dash means the month is outside "
    "the recorded date range."
)
page.table(["Month in 2026", "Legacy cases", "New-system cases"], [
    (month, *(r["monthly"][i] if i < len(r["monthly"]) else "—" for r in (ytd, new_ytd)))
    for i, month in enumerate(MONTHS)])
peak = max(years, key=lambda y: annual[y]["legacy"])
page.heading(f"The legacy series peaked in {peak}")
page.paragraph(
    f"The legacy series reached {annual[peak]['legacy']:,} requests in {peak}. "
    f"From 2024 to 2025 the count fell by {delta:,}. January through September accounted for "
    f"{early_delta:,} of that difference, or {pct(early_delta, delta)}."
)
page.chart("cVolume", "Legacy requests opened per year", years, {"Requests": volume}, kind="bar")
page.table(["Year", "Legacy requests", "Change from prior year"], [
    (y, annual[y]["legacy"], change(annual[y - 1]["legacy"], annual[y]["legacy"]) if y - 1 in annual else "—")
    for y in years])
page.heading("Compare matching months and services")
page.paragraph(
    f"The new file starts on {transition['first_new_day']} and includes {transition['new_before_october_2025']:,} "
    "cases before October 2025. Different services moved at different times. The following table holds "
    "the months and legacy service labels fixed. It cannot adjust for changes in reporting."
)
page.table(["January–September", "2024", "2025", "Change"], [
    (r["name"], r["y2024"], r["y2025"], change(r["y2024"], r["y2025"]))
    for r in transition["comparable_jan_sep"]])
page.paragraph(
    f"Three bulk-item and mattress pickup labels accounted for {transition['bulk_labels_2024']:,} legacy records "
    f"in 2024 and {transition['bulk_labels_2025']:,} in 2025. Their disappearance from this file tells us "
    "nothing about how often residents needed a pickup.", warn=True)

page.tab("services", "Services")
page.heading(f"Sanitation and parking accounted for {pct(san[-1] + parking[-1], n)} of 2025 legacy requests")
page.paragraph(
    "The same service list applies across years. Unshoveled sidewalks count as snow requests. "
    "Road defects include roadway, sidewalk and pothole repairs. Fire hydrant requests are in Other."
)
shares = [round(100 * a / v, 4) for a, v in zip(san, volume)]
park_shares = [round(100 * a / v, 4) for a, v in zip(parking, volume)]
page.chart("cMix", "Share of all legacy requests by year (%)", years, {
    "Sanitation / streets": shares, "Parking / vehicles": park_shares,
    "All other services": [round(100 - a - b, 4) for a, b in zip(shares, park_shares)]}, kind="bar", stacked=True, percent_stack=True)
page.table(["Legacy service group", "2019", "2025", "Share of 2025"], [
    (r["label"], series[r["label"]][years.index(2019)], r["value"], pct(r["value"], n))
    for r in d["families_2025"]])
page.heading("Most common legacy services in 2025")
page.table(["Service", "Requests"], [(r["label"], r["value"]) for r in d["top_types_2025"]])
new = new_ytd["families"]
page.chart("cNew", f"New-system requests by group through {new_ytd['last_day']}", [r["label"] for r in new],
           {"Requests": [r["value"] for r in new]}, kind="horizontal")
page.paragraph(f"The new system recorded {new_ytd['n']:,} cases in partial 2026. It covers a different mix of services "
               "than the legacy system, so its distribution cannot be interpreted as the citywide mix.")

page.tab("department", "Timeliness")
page.heading("How the deadline calculation works")
page.paragraph(
    "For each legacy request opened in 2025, compare the closing timestamp with the recorded deadline. "
    "Closing exactly at the deadline counts as on time. Cases that remain open and closed cases without a target "
    "are shown separately. The results describe this snapshot and can change as more cases close."
)
page.table(["Status", "Cases", "In closure rate"], [
    ("Closed on or before target", sla["ontime"], "Yes"), ("Closed after target", sla["overdue"], "Yes"),
    ("Closed without a target", sla["closed_no_target"], "No"),
    ("Open and flagged overdue", sla["open_overdue"], "No"),
    ("Other open cases", sla["open"] - sla["open_overdue"], "No"),
    ("Other or incomplete status", sla["unscored"], "No")])
page.paragraph(f"The timestamp comparison disagreed with the published on-time flag for "
               f"{sla['flag_disagreements']:,} of {eligible:,} eligible closures.")
districts = d["district_profile_2025"]
worst = max((r for r in districts if r["code"] and r["eligible"]), key=lambda r: r["overdue"] / r["eligible"])
page.heading("How deadlines varied across police districts")
page.paragraph(f"{worst['district']} had the highest late share among eligible closures "
               f"({pct(worst['overdue'], worst['eligible'])}). Differences in case mix, unresolved cases and target "
               "coverage limit comparisons between districts.")
page.table(["District", "All cases", "Closed with target", "Closed late", "Late share", "Open overdue"], [
    (r["district"], r["incidents"], r["eligible"], r["overdue"], pct(r["overdue"], r["eligible"]),
     r["open_overdue"]) for r in districts])

page.tab("city", "Time and place")
page.heading("When residents and staff opened requests")
hours = d["hour_2025"]
peak_hour = hours.index(max(hours))
page.paragraph(f"The busiest opening hour in 2025 began at {HOURS[peak_hour]} Boston time, with {max(hours):,} legacy "
               "cases. These timestamps record intake. They cannot measure staff time or the duration of the underlying problem.")
for key, title, labels in [("hour", "Hour", HOURS), ("weekday", "Weekday", DAYS), ("month", "Month", MONTHS)]:
    page.chart("c" + title, f"{title} of opening, 2025 legacy requests", labels,
               {"Requests": d[f"{key}_2025"]}, kind="bar")
places = [r for r in d["neighborhoods_2025"] if r["label"] != "Boston"][:12]
page.heading("Where requests were recorded")
page.paragraph("The legacy neighborhood field comes from intake. The table excludes the generic Boston label and blank "
               "locations. The figures are counts without adjustment for population or reporting rates.")
page.table(["Neighborhood", "2025 requests"], [(r["label"], r["value"]) for r in places])
page.heading("Most frequent location labels")
page.paragraph("A repeated address can be a shared intake location. Multiple cases can refer to one condition.")
page.table(["Recorded location and neighborhood", "2025 requests"],
           [(r["label"], r["value"]) for r in d["repeat_streets_2025"]])

page.tab("notes", "Sources")
page.heading("Source coverage")
q = d["quality"]
page.paragraph("The files were retrieved December 16, 2026. The City last updated the 2016–2025 legacy files "
               "on September 18, 2026 and both current files on December 15. The opening dates span "
               f"{d['date_span']['min']} to {d['date_span']['max']} in Boston. The 2026 counts are partial.")
page.table(["Files", "Raw rows", "Rows with ID and date"], [
    ("Legacy annual files", q["legacy_raw"], q["legacy_kept"]), ("New system", q["new_raw"], q["new_kept"])])
page.paragraph(
    "The analysis checks IDs within each system and assigns groups by service name. Unmapped labels go to Other. "
    "It keeps offset-free legacy times as supplied and converts explicit time zones to Boston time."
)
page.paragraph(
    "The December new-system export omits the time zone. We assume UTC before converting to Boston time. "
    "The City’s data dictionary shows +00, and all 46,344 IDs shared with the earlier August export retained "
    "the same UTC clock value to the second. This assumption can change which month a case falls in near midnight."
)
page.links({"City 311 data": "https://data.boston.gov/dataset/311-service-requests",
            "New-system data dictionary": "https://data.boston.gov/dataset/8048697b-ad64-4bfc-b090-ee00169f2323/resource/6e443a5d-8027-41d5-9574-35e8f84b8284/download/311-service-requests-data-dictionary-new-system.pdf",
            "City transition guide": "https://docs.google.com/document/d/e/2PACX-1vQ9ExKIGyrLJeyVUO92qNw0Cbj5m6Sz2IAATdBgYiAGW69Wuv7dk10PHUPR7UdawGt_e89q9VhxH-I0/pub",
            "Service mapping": "https://github.com/Dharit13/boston_public_data_analysis/blob/main/311-service-requests/service_families.json"})
page.write("boston-311-summary.md")
