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
        self.assertEqual(data["workzones"]["source_modified"], "2026-12-15")
        self.assertEqual(data["workzones"]["placeholder_rows"], 26)
        self.assertEqual(data["workzones"]["blank_rows"], 7)
        self.assertEqual(data["streetlights"]["n"], 74065)
        self.assertEqual(data["snow_routes"]["n"], 736)
        self.assertEqual(data["quality"]["citation_tickets"], 825387)
        self.assertEqual(data["quality"]["citation_raw"], 938064)
        self.assertEqual(data["quality"]["multiple_case_ids"], 155)
        self.assertEqual(data["quality"]["multiple_years"], 17)
        extra = data["quality"]["extra_cases_by_year"]
        self.assertEqual((sum(extra.values()), extra["2025"], extra["2026"]), (170, 14, 41))
        self.assertEqual(data["neighborhoods_2025"][0], {"label": "Dorchester", "value": 12524})
        self.assertEqual(data["open_caseload"]["neighborhoods"][0], {"label": "Dorchester", "value": 26960})
        self.assertEqual(data["y2025"]["n"], 63226)
        self.assertEqual(data["quality"]["citation_max"], "2026-12-15")
        self.assertEqual(data["y2026_ytd"]["n"], 62789)
        self.assertEqual(data["y2026_ytd"]["fines"], 4194115)
        matched = data["matched_months"]
        self.assertEqual(matched["through_month"], 11)
        for year, n, fines in [("y2025", 57835, 3722125), ("y2026", 60143, 3986700)]:
            self.assertEqual(sum(matched[year]["monthly"]), n)
            self.assertEqual(matched[year]["n"], n)
            self.assertEqual(matched[year]["fines"], fines)
        self.assertEqual(data["fines_2025"]["total"], 4050220)
        self.assertEqual(sum(x["value"] for x in data["fines_2025"]["by_family"]), 4050220)
