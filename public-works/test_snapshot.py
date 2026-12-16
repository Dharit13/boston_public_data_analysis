import json
from pathlib import Path
import tempfile
import unittest

from analyze_public_works import briefing_from_rows, load_citations, load_workzones

FIX = Path(__file__).parent / "fixtures"


class SnapshotTests(unittest.TestCase):
    def test_order_independent_workzone_rows_and_identifiers(self):
        lines = (FIX / "pw_workzones_sample.csv").read_text().splitlines()
        lines.extend(["SINKHOLE,Emergency,A,Elm,Active", "SINKHOLE,Emergency,B,Oak,Active",
                      ",Emergency,C,Main,Active", "EMER-0000000,Maintenance,D,Bell,Active"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "zones.csv"
            results = []
            for rows in (lines[1:], list(reversed(lines[1:]))):
                path.write_text("\n".join([lines[0]] + rows))
                zones, q = load_workzones(path)
                results.append(briefing_from_rows([], [], zones, [], q)["workzones"])
        self.assertEqual(*results)
        s = results[0]
        self.assertEqual((s["rows"], s["identifiers"], s["blank_rows"]), (8, 5, 1))
        self.assertEqual(s["placeholder_rows"], 3)
        self.assertEqual(s["multiple_categories"], 1)
        self.assertEqual(s["multiple_neighborhoods"], 2)
        self.assertIsNone(s["as_of"])
        self.assertEqual(sum(x["value"] for x in s["categories"]), 8)

    def test_exca_placeholder_and_misspelled_drilling(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "zones.csv"
            path.write_text("Permit,Project_Category\nEXCA-,DRILILNG\nEXCA-0123,DRILLING\n")
            zones, q = load_workzones(path)
        self.assertEqual(q["workzone_placeholder_rows"], 1)
        self.assertEqual([z["category"] for z in zones], ["DRILLING", "DRILLING"])

    def test_matching_period_excludes_last_observed_month_from_both_years(self):
        tickets, charges, q = load_citations(FIX / "pw_citations_sample.csv")
        q["citation_max"] = "2026-07-15"
        d = briefing_from_rows(tickets, charges, [], [], q)
        matched = d["matched_months"]
        self.assertEqual(matched["through_month"], 6)
        self.assertEqual(matched["y2025"]["n"], 2)
        self.assertEqual(matched["y2025"]["fines"], 90)
        self.assertEqual(matched["y2026"]["n"], 1)
        self.assertEqual(matched["y2026"]["fines"], 50)
        self.assertEqual(d["y2025"]["n"], 3)
        self.assertEqual(d["y2025"]["fines"], 115)

    def test_reused_id_keeps_case_keys_and_uses_first_status(self):
        lines = (FIX / "pw_citations_sample.csv").read_text().splitlines()
        lines.append(lines[1].replace("CE1,", "CE7,"))
        lines.append(lines[1].replace("CE1,", "CE8,").replace("2025-", "2026-").replace("Open", "Closed"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tickets.csv"
            path.write_text("\n".join(lines))
            tickets, charges, quality = load_citations(path)
        self.assertEqual(quality["citation_exact_dup"], 1)
        self.assertEqual(quality["multiple_case_ids"], 1)
        self.assertEqual(quality["multiple_years"], 1)
        self.assertEqual(quality["extra_cases_by_year"], {"2025": 1, "2026": 1})
        t = next(t for t in tickets if t["ticket"] == "T1")
        self.assertEqual((t["year"], t["status"], t["fine"]), (2025, "Closed", 65))

    def test_zip_grouping_only_changes_ticket_areas(self):
        source = (FIX / "pw_citations_sample.csv").read_text().replace("02122", "02121")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tickets.csv"
            path.write_text(source)
            tickets, _, _ = load_citations(path)
        self.assertEqual(next(t for t in tickets if t["ticket"] == "T1")["neighborhood"], "Dorchester")
        zones, _ = load_workzones(FIX / "pw_workzones_sample.csv")
        self.assertEqual({z["neighborhood"] for z in zones if z["street"] == "Pine"}, {"Roxbury"})

    def test_saved_release_and_311_values(self):
        root = Path(__file__).resolve().parent
        data = json.loads((root / "outputs/pw_stats.json").read_text())
        requests = json.loads((root.parent / "311-service-requests/outputs/311_briefing_stats.json").read_text())
        self.assertEqual(data["overlap_311"], requests["overlap_311"])
        self.assertEqual(data["workzones"]["rows"], 726)
        self.assertEqual(data["workzones"]["identifiers"], 649)
        self.assertEqual(data["workzones"]["as_of"], "2026-12-16")
        self.assertEqual(data["workzones"]["source_modified"], "2026-12-16")
        self.assertEqual(data["workzones"]["placeholder_rows"], 26)
        self.assertEqual(data["workzones"]["blank_rows"], 7)
        self.assertEqual(data["streetlights"]["n"], 74065)
        self.assertEqual(data["snow_routes"]["n"], 736)
        self.assertEqual(data["quality"]["citation_tickets"], 825641)
        self.assertEqual(data["quality"]["citation_raw"], 938360)
        self.assertEqual(data["quality"]["multiple_case_ids"], 155)
        self.assertEqual(data["quality"]["multiple_years"], 17)
        extra = data["quality"]["extra_cases_by_year"]
        self.assertEqual((sum(extra.values()), extra["2025"], extra["2026"]), (170, 14, 41))
        self.assertEqual(data["neighborhoods_2025"][0], {"label": "Dorchester", "value": 12524})
        self.assertEqual(data["open_caseload"]["neighborhoods"][0], {"label": "Dorchester", "value": 26979})
        self.assertEqual(data["y2025"]["n"], 63226)
        self.assertEqual(data["quality"]["citation_max"], "2026-12-16")
        self.assertEqual(data["open_caseload"]["n"], 119044)
        self.assertEqual(data["y2026_ytd"]["n"], 63043)
        self.assertEqual(data["y2026_ytd"]["fines"], 4214640)
        matched = data["matched_months"]
        self.assertEqual(matched["through_month"], 11)
        for year, n, fines in [("y2025", 57835, 3722125), ("y2026", 60143, 3986700)]:
            self.assertEqual(sum(matched[year]["monthly"]), n)
            self.assertEqual(matched[year]["n"], n)
            self.assertEqual(matched[year]["fines"], fines)
        self.assertEqual(data["fines_2025"]["total"], 4050220)
        self.assertEqual(sum(x["value"] for x in data["fines_2025"]["by_family"]), 4050220)

    def test_tied_tickets_and_codes_keep_every_label_in_stable_order(self):
        tickets, charges, _ = load_citations(FIX / "pw_citations_sample.csv")
        base = next(t for t in tickets if t["ticket"] == "T1")
        charge = next(c for c in charges if c["ticket"] == "T1")
        labels = [f"{i:02d}" for i in range(16)]
        data = briefing_from_rows(
            [dict(base, ticket=k, street=k, neighborhood=k) for k in reversed(labels)],
            [dict(charge, ticket=k, code=k) for k in reversed(labels)], [], [], {},
        )
        expected = [{"label": label, "value": 1} for label in labels]
        self.assertEqual(data["streets_2025"], expected)
        self.assertEqual(data["neighborhoods_2025"], expected)
        self.assertEqual(data["open_caseload"]["neighborhoods"], expected)
        self.assertEqual([r["code"] for r in data["top_codes_2025"]], labels)

    def test_complete_ticket_rankings_reconcile_to_distinct_source_counts(self):
        data = json.loads((Path(__file__).parent / "outputs/pw_stats.json").read_text())
        codes = data["top_codes_2025"]
        self.assertEqual(len(codes), 44)
        self.assertEqual(sum(r["n"] for r in codes), 73084)
        self.assertEqual((codes[12]["code"], codes[12]["n"]), ("27c", 225))
        self.assertEqual({r["code"] for r in codes},
                         {code for family in data["family_codes_2025"].values() for code in family})
        for rows, size, total, last in [
            (data["streets_2025"], 2219, 63226, ("Zeigler", 1)),
            (data["neighborhoods_2025"], 24, 63226 - 9, ("Seaport / Fort Point", 59)),
            (data["open_caseload"]["neighborhoods"], 24, 119044 - 6,
             ("Financial District / Waterfront", 89)),
        ]:
            with self.subTest(last=last):
                self.assertEqual(len(rows), size)
                self.assertEqual(len({r["label"] for r in rows}), size)
                self.assertEqual(sum(r["value"] for r in rows), total)
                self.assertEqual(rows[-1], {"label": last[0], "value": last[1]})
                self.assertEqual(rows, sorted(rows, key=lambda r: (-r["value"], r["label"])))

    def test_all_code_families_match_their_2025_counts_and_fines(self):
        root = Path(__file__).resolve().parent
        data = json.loads((root / "outputs/pw_stats.json").read_text())
        counts = {r["label"]: r["value"] for r in data["families_2025"]}
        fines = {r["label"]: r["value"] for r in data["fines_2025"]["by_family"]}
        # Independent counts of distinct ticket IDs by source code.
        # Fines use each ticket and code once.
        expected = {
            "Trash storage and overflow": (50433, 2359425),
            "Dumpster permits": (215, 64500),
            "Large-building recycling": (1, 150),
            "Illegal dumping": (2296, 586800),
            "Refuse transport permits": (10, 1000),
            "Sidewalk snow clearance": (5934, 462850),
            "Snow removal from property": (105, 7650),
            "Illegal parking on property": (440, 103800),
            "Unregistered vehicles": (396, 88500),
            "Shopping carts": (6, 250),
            "Overgrown weeds": (6001, 90015),
        }
        for name, values in expected.items():
            with self.subTest(name=name):
                self.assertEqual((counts.get(name), fines.get(name)), values)
        self.assertEqual(list(counts)[:3], ["Trash storage and overflow", "Overgrown weeds", "Sidewalk snow clearance"])
        series = data["stacked_families"]["series"]
        self.assertEqual({r["name"]: r["data"][-1] for r in series if r["data"][-1]}, counts)
        self.assertEqual(counts.keys(), fines.keys())
        self.assertEqual(sum(fines.values()), data["y2025"]["fines"])
        self.assertEqual([sum(r["data"]) for r in series], sorted((sum(r["data"]) for r in series), reverse=True))

    def test_published_code_groups_and_inventory(self):
        root = Path(__file__).resolve().parent
        summary = (root / "boston-public-works-summary.md").read_text()
        docs = root.parent / "docs" / "public-works"
        page = (docs / "index.html").read_text()
        data = json.loads((root / "outputs/pw_stats.json").read_text())
        charts = json.loads((docs / "data.js").read_text().split(" = ", 1)[1].strip().rstrip(";"))
        for name, rows in [("cFamily", data["families_2025"]), ("cFines", data["fines_2025"]["by_family"]),
                           ("cOpen", data["open_caseload"]["neighborhoods"]),
                           ("cWzCat", data["workzones"]["categories"]),
                           ("cWzNb", data["workzones"]["neighborhoods"])]:
            self.assertEqual(charts[name]["labels"], [r["label"] for r in rows])
            self.assertEqual(charts[name]["series"][0]["data"], [r["value"] for r in rows])
        expected = data["stacked_families"]["series"][:5]
        self.assertEqual([(r["label"], r["data"]) for r in charts["cMix"]["series"]],
                         [(r["name"], r["data"]) for r in expected])
        for text in (summary, page):
            for label in ("50,433", "79.8%", "Streetlight inventory records", "74,049", "21a, 21b", "22a, 22b"):
                self.assertIn(label, text)
            self.assertNotIn("50,587", text)
        self.assertEqual(data["streetlights"]["distinct_coordinates"], 74049)

    def test_split_codes_do_not_inflate_ticket_totals(self):
        rows = ["ticket_no,status_dttm,status,code,value"]
        for code, amount in [("21a", 150), ("21b", 300), ("22a", 0), ("22b", 300), ("23a", 25)]:
            rows.append(f"T1,2025-04-01 00:00:00,Open,{code},{amount}")
        rows.append("T1,2025-05-01 00:00:00,Closed,21a,150")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tickets.csv"
            path.write_text("\n".join(rows))
            tickets, charges, quality = load_citations(path)
        data = briefing_from_rows(tickets, charges, [], [], quality)
        self.assertEqual(data["y2025"]["n"], 1)
        self.assertEqual(data["y2025"]["fines"], 775)
        self.assertEqual({row["label"]: row["value"] for row in data["families_2025"]}, {
            "Illegal parking on property": 1, "Unregistered vehicles": 1, "Shopping carts": 1,
        })
