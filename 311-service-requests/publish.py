"""Build the Boston 311 page and written briefing from the same analysis result."""
from html import escape
import json
from pathlib import Path
import sys

from consolidated import GUIDE

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from briefing import Briefing, DAYS, HOURS, MONTHS, RANK_LIMIT, change, pct, ratio  # noqa: E402

page = Briefing(HERE, "311", "Boston 311 service requests",
                "Cases opened from 2016 through partial 2026. The City moved services to a new system in stages. "
                "Annual comparisons use the legacy files.")
d = page.load("311_briefing_stats")
n = d["y2025"]["n"]
sla = d["on_time_2025"]
transition = d["transition"]
combined = d["combined"]
before, after = combined["periods"]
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
page.heading("Ten services across both 311 systems")
page.paragraph(
    f"From January through November, the selected services recorded {before['total']:,} requests in 2025 "
    f"and {after['total']:,} in 2026 ({change(before['total'], after['total'])}). "
    "This comparison uses one system per service each day and screens for linked cases."
)
page.panels.append('<p><a href="#tab=combined">Explore the combined comparison</a></p>')
page.md.append("[Explore the combined comparison](#combined)")
page.heading("How 311 requests moved to the new system in 2026")
page.stats([(ytd["n"], f"Legacy cases through {ytd['last_day']}"),
            (new_ytd["n"], f"New-system cases through {new_ytd['last_day']}")])
page.paragraph(
    "Boston moved parking requests to the new system on October 14, 2026 and the remaining services on November 5. "
    "The two systems overlap in time and use different service definitions and identifiers. "
    "A drop in legacy records alone cannot establish a drop in citywide demand."
)
page.heading(f"{rate} of eligible legacy requests opened in 2025 met their deadline")
page.paragraph(
    f"Of {n:,} legacy requests opened in 2025, {eligible:,} had closed with a recorded target in the "
    f"September 18, 2026 file. This includes {sla['eligible_closed_later_year']:,} that closed after 2025. "
    f"Among all eligible requests, {sla['ontime']:,} closed on time and {sla['overdue']:,} closed late. "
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
    f"The chart covers Jan–{MONTHS[common_months - 1]}, the complete months shared by both files. "
    "The table includes the partial months. A dash means the month is outside the recorded date range."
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
    (r["label"], series[r["label"]][years.index(2019)], r["value"], ratio(r["value"], n))
    for r in d["families_2025"]], ranked=True)
page.heading("Legacy services by 2025 request count")
page.paragraph(f"The {len(d['top_types_2025']):,} service labels cover all {n:,} legacy requests opened in 2025.")
page.table(["Service", "Requests"], [(r["label"], r["value"]) for r in d["top_types_2025"]], ranked=True)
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
    "are shown separately. "
    f"Of the {eligible:,} requests in the on-time calculation, {sla['eligible_closed_later_year']:,} "
    "closed after 2025. The rate can change as more cases close."
)
page.table(["Status of requests opened in 2025", "Cases", "In on-time rate"], [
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
page.paragraph("The table starts with districts ranked by all cases. "
               f"{worst['district']} had the highest late share among districts with eligible closures "
               f"({pct(worst['overdue'], worst['eligible'])}). Differences in case mix, unresolved cases and target "
               "coverage limit comparisons between districts.")
page.table(["District", "All cases", "Closed with target", "Closed late", "Late share", "Open overdue"], [
    (r["district"], r["incidents"], r["eligible"], r["overdue"], ratio(r["overdue"], r["eligible"]),
     r["open_overdue"]) for r in districts], ranked=True)

page.tab("city", "Time and place")
page.heading("When residents and staff opened requests")
hours = d["hour_2025"]
peak_hour = hours.index(max(hours))
page.paragraph(f"The busiest opening hour in 2025 began at {HOURS[peak_hour]} Boston time, with {max(hours):,} legacy "
               "cases. These timestamps record intake. They cannot measure staff time or the duration of the underlying problem.")
for key, title, labels in [("hour", "Hour", HOURS), ("weekday", "Weekday", DAYS), ("month", "Month", MONTHS)]:
    page.chart("c" + title, f"{title} of opening, 2025 legacy requests", labels,
               {"Requests": d[f"{key}_2025"]}, kind="bar")
neighborhoods = {r["label"]: r["value"] for r in d["neighborhoods_2025"]}
missing = n - sum(neighborhoods.values())
generic = neighborhoods.pop("Boston", 0)
ranked = sorted(neighborhoods.items(), key=lambda item: (-item[1], item[0]))
remaining = ranked[RANK_LIMIT:]
page.heading("Neighborhoods by 2025 legacy requests")
page.paragraph(
    f"Of the {len(ranked)} neighborhood labels at intake, the {len(remaining)} "
    f"outside the top {RANK_LIMIT} account for {sum(count for _, count in remaining):,} requests. "
    f"The table excludes {generic:,} requests labeled "
    f"only “Boston” and {missing:,} without a neighborhood. These labels can differ from ZIP-based groups. "
    "The counts do not adjust for population or reporting rates."
)
page.table(["Neighborhood", "2025 requests"], ranked, ranked=True)
page.heading("Location labels by 2025 request count")
locations = d["repeat_streets_2025"]
located = sum(r["value"] for r in locations)
page.paragraph(
    f"The {len(locations):,} distinct location labels cover {located:,} requests. "
    "The ranking uses the recorded street or address and the neighborhood when available. "
    "Spelling and spacing variants count separately. Search finds both single and repeated spaces. "
    f"It excludes {n - located:,} requests with no street or address. "
    "A repeated address can be a shared intake location. Multiple cases can refer to one condition."
)
page.table(["Recorded location and neighborhood", "2025 requests"],
           [(r["label"], r["value"]) for r in locations], ranked=True)

page.tab("combined", "Combined")
page.heading("The same ten services, January–November")
page.stats([(before["total"], "Selected requests in 2025"), (after["total"], "Selected requests in 2026"),
            (change(before["total"], after["total"]), "Change in recorded requests")])
page.paragraph(
    "Each service contributes requests from one system per Boston calendar day. We use the legacy file "
    "before the City’s transition date for that service and the new file from that date onward. "
    "December is partial in 2026, so both comparisons end on November 30."
)
page.chart("cCombined", "Selected requests by opening month across both systems",
           MONTHS[:combined["through_month"]],
           {str(p["year"]): p["monthly"] for p in combined["periods"]}, kind="bar")
page.table(["Month", "2025", "2026", "Change"], [
    (month, a, b, change(a, b)) for month, a, b in zip(
        MONTHS[:combined["through_month"]], before["monthly"], after["monthly"], strict=True)])
page.heading("When each service switched systems")
page.paragraph(
    "The City lists dates for broad services. We paired specific request labels that describe similar work. "
    "Changes to definitions and intake can affect volumes. The comparison cannot establish "
    "how demand changed citywide.", warn=True)
page.table(["Selected service", "Switch date", "2025", "2026", "Change"], [
    (s["name"], s["cutover"], *s["counts"], change(*s["counts"])) for s in combined["services"]])
page.panels.append("<details><summary>See the exact service labels in both systems</summary><dl>")
page.md.append("### Service labels used in the comparison")
for pair in combined["services"]:
    label = f"{pair['name']} ({pair['group']})"
    mapping = f"Legacy “{pair['legacy_label']}” → New “{pair['new_label']}”"
    page.panels.append(f"<dt><strong>{escape(label)}</strong></dt><dd>{escape(mapping)}</dd>")
    page.md.append(f"**{label}** · {mapping}")
page.panels.append("</dl></details>")
page.links({"Boston’s service transition dates and field guide": GUIDE})
page.heading("Which cases count")
audit = combined["audit"]
page.paragraph(
    f"Across both periods, {audit['service_days_in_both']:,} combinations of a service and a date had records "
    "in both systems. The date rule can leave out genuine requests, including requests filed in the old "
    "system earlier on the switch day. On October 21, 2025 it excludes 16 light outage requests and "
    "one downed light request in the legacy file. Both new street lighting labels first appear on October 22."
)
page.table(["January–November", "2025", "2026"], [
    (label, before[key], after[key]) for label, key in [
        ("All valid rows across both files", "input"),
        ("Excluded · outside the ten pairs", "unmapped"),
        ("Excluded · legacy on or after switch", "legacy_after"),
        ("Excluded · new before switch", "new_before"),
        ("Excluded · later linked records", "linked"),
        ("Included · legacy", "legacy"),
        ("Included · new", "new"),
        ("Selected requests", "total")]])
page.paragraph(
    f"Before checking links, the service and date rules yielded "
    f"{before['total'] + before['linked']:,} records in 2025 and "
    f"{after['total'] + after['linked']:,} in 2026. The conservative comparison retains "
    f"{before['total']:,} and {after['total']:,}, respectively."
)
page.paragraph(
    f"Closure notes referenced {audit['linked_pairs']:,} distinct pairs of case IDs found in opposite files "
    f"within the comparison windows. Another {audit['unresolved_references']:,} references had no match. "
    f"Both cases passed the service and date rules in {audit['both_selected_links']:,} pairs. "
    f"We withheld {before['linked'] + after['linked']:,} distinct later cases, choosing the legacy record "
    "when opening times tied to the second. A case can appear in several pairs."
)
page.paragraph(
    "In the selected pairs, the openings were more than a day apart. A reference may indicate a referral "
    "or a resubmission. Some duplicates may have no reference. "
    "The totals count selected requests and cannot identify unique underlying problems. "
    "The other tabs retain each system’s original counts."
)

page.tab("notes", "Sources")
page.heading("Source coverage")
q = d["quality"]
page.paragraph("The files were retrieved December 16, 2026. The City last updated the 2016–2025 legacy files "
               "on September 18, 2026 and both current files on December 16. The opening dates span "
               f"{d['date_span']['min']} to {d['date_span']['max']} in Boston. "
               "Each 2026 file covers part of the year. The last day may also be incomplete.")
page.table(["Files", "Raw rows", "Rows with ID and date"], [
    ("Legacy annual files", q["legacy_raw"], q["legacy_kept"]), ("New system", q["new_raw"], q["new_kept"])])
page.paragraph(
    "The analysis checks IDs within each system and assigns groups by service name. Unmapped labels go to Other. "
    "It keeps offset-free legacy times as supplied and converts explicit time zones to Boston time."
)
clock = transition["new_2026_clock"]
if any(clock.values()):
    page.paragraph(
        "Some DataStore exports omit the UTC offset. The analysis treats those new-system timestamps as UTC. "
        f"Reading them as Boston time would change {clock['changed_dates']:,} dates in the 2026 comparison, "
        f"including {clock['changed_months']:,} changes of month and {clock['changed_years']:,} changes of year."
    )
else:
    page.paragraph(
        f"All {q['new_raw']:,} opening timestamps in the December 16 new-system CSV include the UTC offset +00. "
        "The analysis converts them to Boston time before assigning the opening date, month and year. "
        "Some DataStore exports omit the offset. The analysis assumes UTC for those new-system timestamps only."
    )
page.links({"City 311 data": "https://data.boston.gov/dataset/311-service-requests",
            "New-system data dictionary": "https://data.boston.gov/dataset/8048697b-ad64-4bfc-b090-ee00169f2323/resource/6e443a5d-8027-41d5-9574-35e8f84b8284/download/311-service-requests-data-dictionary-new-system.pdf",
            "City transition guide": GUIDE})
groups = json.loads((HERE / "service_families.json").read_text())
page.md.append("[Service groups and labels](service_families.json)")
page.panels.append("<details><summary>Service groups and labels</summary><dl>")
for name, services in groups.items():
    page.panels.append(f"<dt><strong>{escape(name)}</strong></dt><dd>{escape(', '.join(services))}</dd>")
page.panels.append("</dl></details>")
page.write("boston-311-summary.md")
