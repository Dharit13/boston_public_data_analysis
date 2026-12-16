"""Build the Public Works page and written briefing from the saved results."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from briefing import Briefing, DAYS, HOURS, MONTHS, change, money, pct  # noqa: E402

page = Briefing(HERE, "public-works", "Boston Public Works",
                "Code Enforcement tickets by first observed status, 2008 through partial 2026. "
                "The annual series covers 2012–2025. The streetlight inventory dates to December 2016.")
d = page.load("pw_stats")
audit = page.load("pw_dump_audit")
a = audit["citations"]
q = d["quality"]
if (a["raw_rows"], a["exact_dup_rows"], a["unique_tickets"] - a["void_tickets"]) != (
        q["citation_raw"], q["citation_exact_dup"], q["citation_tickets"]):
    raise ValueError("Citation audit and ticket data disagree. Rerun both analyses on the same snapshot.")
wz = d["workzones"]
cases = d["overlap_311"]
n = d["y2025"]["n"]
n19 = d["y2019"]["n"]
n26 = d["y2026_ytd"]["n"]
trash = next(r["value"] for r in d["families_2025"] if r["label"] == "Trash storage and overflow")
assessed = d["fines_2025"]
current = d["open_caseload"]
years = d["years"]
as_of = wz["as_of"] or "unknown retrieval date"
updated = wz["source_modified"] or "unknown update date"
matched = d["matched_months"]
prior, latest = matched["y2025"], matched["y2026"]
months = MONTHS[:matched["through_month"]]
period = f"Jan–{months[-1]}"


def bars(key, title, rows, unit, *, currency=False, show_values=False):
    page.chart(key, title, [r["label"] for r in rows], {unit: [r["value"] for r in rows]},
               kind="horizontal", currency=currency, show_values=show_values)


page.tab("summary", "Summary")
page.heading(f"Tickets and assessed fines through {q['citation_max']}")
page.stats([(n26, "Tickets first observed in 2026"), (money(d["y2026_ytd"]["fines"]), "Assessed on those tickets"),
            (current["n"], "Open across all years at the snapshot"), (wz["rows"], "Work-zone report rows")])
page.paragraph(
    f"Comparing {period} in both years, the number of tickets changed by {change(prior['n'], latest['n'])} "
    f"and assessed fines by {change(prior['fines'], latest['fines'])}. The comparison leaves out the partial "
    "final month. The records do not show how much the City collected."
)
page.table(["Period", "Tickets", "Assessed fines"], [
    (f"{period} {year}", r["n"], money(r["fines"])) for year, r in [(2025, prior), (2026, latest)]])
page.chart("cMatched", "Tickets by first observed month, matching months in 2025 and 2026",
           months, {"2025": prior["monthly"], "2026": latest["monthly"]})

page.heading(f"{pct(trash, n)} of 2025 tickets involved trash storage or overflow")
page.paragraph(
    f"The City recorded {n:,} distinct non-void ticket identifiers with their earliest observed status in 2025. "
    f"Of those, {trash:,} cited improper trash storage or an overfilled barrel or dumpster (codes 1–3). "
    "We count dumpster permits and large-building recycling separately. The recorded fines across all 2025 codes "
    f"totaled {money(assessed['total'])}."
)
page.stats([(n, "Tickets first observed in 2025"), (change(n19, n), f"Change from {n19:,} in 2019")])
page.chart("cVolume", "Non-void tickets by first observed status year", years,
           {"Tickets": [r["n"] for r in d["by_year"]]}, kind="bar")
page.paragraph(
    "The file records status timestamps. The first timestamp observed for a ticket is a proxy for when it was issued. "
    "A ticket may have several codes, and it may still be open. Keep the open count separate from annual totals.", warn=True)
page.heading("Separate measures of city services")
page.table(["Measure", "Count", "Period or scope"], [
    ("Code Enforcement tickets", n, "First observed in 2025"),
    ("311 requests", cases["y2025_n"], "Opened in the legacy system in 2025"),
    ("Work-zone permit strings", wz["identifiers"], f"Distinct nonblank values in the {updated} report"),
    ("Work-zone rows", wz["rows"], f"All entries in the {updated} report"),
    ("Streetlight inventory records", d["streetlights"]["n"], "December 2016 inventory")])
page.paragraph("A request, citation and work-zone entry can refer to related activity. They cannot be added to count jobs or repairs.")

page.tab("overview", "Tickets and fines")
page.heading("Annual counts")
page.paragraph(
    f"Counting each ticket identifier once reduced {a['year_histogram_raw']['2025']:,} raw 2025 status rows "
    f"to a first-observed group of {n:,} tickets after exclusions and year assignment. "
    f"Partial 2026 contains {n26:,} tickets through {q['citation_max']} and is excluded from the annual chart."
)
page.table(["Year", "Tickets"], [(r["year"], r["n"]) for r in d["by_year"]])
page.heading("What the tickets covered")
tot = sum(r["value"] for r in d["families_2025"])
page.paragraph(
    "We grouped the City’s violation codes by their descriptions. Each ticket counts once in every group it includes. "
    f"This produced {tot:,} ticket-and-family combinations from {n:,} ticket identifiers in 2025. "
    "Each fine counts once per ticket and code. The table lists the codes observed in 2025."
)
bars("cFamily", "Tickets with each code family, 2025", d["families_2025"], "Tickets", show_values=True)
bars("cFines", "Assessed fines by family, 2025 (US dollars)", assessed["by_family"], "Dollars",
     currency=True, show_values=True)
fines = {r["label"]: r["value"] for r in assessed["by_family"]}
page.table(["Code family", "Tickets", "Assessed fines", "2025 codes"], [
    (r["label"], r["value"], money(fines[r["label"]]), ", ".join(d["family_codes_2025"][r["label"]]))
    for r in d["families_2025"]], ranked=True)
page.chart("cMix", "Five most common families across 2012–2025, tickets per year", years,
           {r["name"]: r["data"] for r in d["stacked_families"]["series"][:5]})
page.heading("Violation codes by 2025 ticket count")
codes = d["top_codes_2025"]
page.paragraph(
    f"The {len(codes):,} codes appeared in {sum(r['n'] for r in codes):,} distinct ticket and code pairs. "
    "A ticket with several codes counts once under each of those codes."
)
page.table(["Code", "Source description", "Tickets"],
           [(r["code"], r["description"], r["n"]) for r in codes], ranked=True)

page.tab("place", "Place and status")
page.heading("Ticket locations in 2025")
top = d["neighborhoods_2025"][0]
mapped = sum(r["value"] for r in d["neighborhoods_2025"])
page.paragraph(
    f"{top['label']} had the largest mapped total with {top['value']:,} tickets. "
    f"The area ranking covers {mapped:,} tickets and excludes {n - mapped:,} without a mapped ZIP code. "
    f"The street ranking includes {len(d['streets_2025']):,} distinct labels. The analysis groups ZIP codes "
    "02121, 02122, 02124 and 02125 as Dorchester. These ZIP groups approximate neighborhoods and can differ "
    "from the City’s labels in the work-zone and 311 files. Longer streets can cover more addresses, "
    "and the counts do not adjust for population or enforcement activity."
)
bars("cNb", "2025 tickets by ZIP-based area", d["neighborhoods_2025"], "Tickets")
bars("cStreet", "2025 tickets by recorded street", d["streets_2025"], "Tickets")
page.table(["ZIP-based area", "2025 tickets"], [(r["label"], r["value"]) for r in d["neighborhoods_2025"]], ranked=True)
page.heading("Open cases include older tickets")
mapped_open = sum(r["value"] for r in current["neighborhoods"])
page.paragraph(f"{current['n']:,} ticket identifiers had a latest status of Open across all years. "
               f"This snapshot includes some of the {n:,} tickets first observed in 2025. "
               f"The chart excludes {current['n'] - mapped_open:,} open tickets without a mapped ZIP code.")
bars("cOpen", "Open tickets by ZIP-based area at the snapshot", current["neighborhoods"], "Open tickets")

page.tab("clock", "Time")
page.heading("When the first status was recorded")
page.paragraph("The source provides status times without a UTC offset. The analysis keeps the supplied clock time. "
               "These records cannot establish an exact issuance time, when the violation occurred or how long a repair took.")
for key, title, labels in [("hour", "Hour", HOURS), ("weekday", "Weekday", DAYS), ("month", "Month", MONTHS)]:
    counts = d[f"{key}_2025"]
    peak = counts.index(max(counts))
    page.paragraph(f"The peak {title.lower()} in 2025 was {labels[peak]} ({counts[peak]:,} tickets).")
    page.chart("c" + title, f"{title} of first status, 2025", labels, {"Tickets": counts}, kind="bar")

page.tab("construction", "Work zones and assets")
page.heading(f"Work-zone report updated {updated}")
page.paragraph(
    f"The file contains {wz['rows']:,} entries and {wz['identifiers']:,} distinct nonblank permit strings. "
    f"{wz['blank_rows']:,} rows have no permit and {wz['placeholder_rows']:,} contain apparent placeholders such as "
    "SINKHOLE or EXCA-. The number of distinct jobs cannot be established from these strings.", warn=True)
page.paragraph(
    f"{wz['multiple_categories']:,} strings have more than one category and {wz['multiple_neighborhoods']:,} span multiple "
    "neighborhoods. Each entry counts in its own category and neighborhood, preserving every reported location. "
    "Rows can repeat a location. The breakdowns use the City’s neighborhood labels and cover every entry, "
    "including rows without a usable permit."
)
for field, key, title in [("categories", "cWzCat", "Project category"), ("neighborhoods", "cWzNb", "Neighborhood")]:
    rows = wz[field]
    bars(key, f"Work-zone entries by {title.lower()}", rows, "Report rows")
    page.table([title, "Report rows"], [(r["label"], r["value"]) for r in rows], ranked=True)
page.heading("December 2016 streetlight inventory and December 2026 snow routes")
page.paragraph(
    f"All {d['streetlights']['n']:,} records in the December 2016 streetlight inventory have coordinates. "
    f"There are {d['streetlights']['distinct_coordinates']:,} distinct latitude and longitude pairs. "
    "Multiple records can share coordinates. This legacy inventory cannot establish how many lights are in service today. "
    "The count includes entries with a blank type. The direct CSV and the City’s "
    "database export matched on all original fields. The City updated its snow routes on December 13, 2026. "
    f"The snow-route file contains {d['snow_routes']['n']:,} segments covering {d['snow_routes']['street_names']:,} "
    "distinct street names. Neither file measures repair activity or plow trips."
)

page.tab("quality", "Methods and 311")
page.heading("How tickets are counted")
page.paragraph(
    "The analysis uses ticket number, falling back to case number if needed. It drops repeated combinations of "
    "ticket identity, case number, code, status, timestamp and amount. If any row is void, the identifier is excluded. "
    "The earliest status sets the year. We use the first available street and ZIP code. "
    "Open takes precedence when the latest statuses tie."
)
page.paragraph(
    f"Before exclusions, {q['multiple_case_ids']:,} identifiers link to multiple case numbers. "
    f"Among retained tickets, {q['multiple_years']:,} "
    "identifiers span multiple years. The analysis keeps each such identifier together, which can undercount distinct "
    "citations if numbers were reused. For a repeated code it uses the first observed amount."
)
extra = q["extra_cases_by_year"]
page.paragraph(
    "To measure the effect of possible ticket reuse, we kept the same void exclusions and counted each distinct "
    "case number within a ticket in the year of that case’s first status. "
    f"This adds {sum(extra.values()):,} records across all years, including {extra.get('2025', 0):,} in 2025 "
    f"and {extra.get('2026', 0):,} in partial 2026. The published totals count each ticket identifier once."
)
page.table(["Check", "Count"], [
    ("Source rows", q["citation_raw"]), ("Rows using case number as fallback", a["null_ticket_rows"]),
    ("Repeated keys dropped", q["citation_exact_dup"]), ("Distinct identifiers before exclusions", a["unique_tickets"]),
    ("Void identifiers excluded", q["void_tickets"]), ("Retained identifiers", q["citation_tickets"]),
    ("Before 2012 and omitted from annual series", q["pre2012"]),
    ("Multiple codes before exclusions", a["multi_code_tickets"]),
    ("Both open and closed status rows", a["closed_and_open_tickets"])])
page.heading("Related 311 services")
page.paragraph(cases["caption"])
page.table(["Legacy 311 service or group", "2025 requests"], [
    ("Pothole repair", cases["y2025_pothole_repair_requests"]),
    ("Street cleaning", cases["y2025_street_cleaning_requests"]),
    ("Improper trash storage in barrels", cases["y2025_improper_trash_storage_requests"]),
    ("CE Collection", cases["y2025_ce_collection_requests"]), ("Lights and signs", cases["y2025_lights_signs_family"]),
    ("Snow, including unshoveled sidewalks", cases["y2025_snow_family"])])
page.paragraph("The City updated the citation file on December 16, 2026. "
               f"The work-zone report was updated on {updated} and retrieved on {as_of}. "
               "The earliest recorded status dates for retained tickets span "
               f"{q['citation_min']} to {q['citation_max']}. The last day may be incomplete.")
page.links({"Public Works violations": "https://data.boston.gov/dataset/public-works-violations",
            "Active work zones": "https://data.boston.gov/dataset/public-works-active-work-zones",
            "Streetlight inventory": "https://data.boston.gov/dataset/streetlight-locations",
            "Snow routes": "https://data.boston.gov/dataset/snow-emergency-routes",
            "311 briefing": "https://dharit13.github.io/boston_public_data_analysis/311/"})
page.write("boston-public-works-summary.md")
