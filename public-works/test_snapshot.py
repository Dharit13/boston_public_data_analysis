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
        t = next(t for t in tickets if t["ticket"] == "T1")
        self.assertEqual((t["year"], t["status"], t["fine"]), (2025, "Closed", 65))

    def test_saved_release_and_311_values(self):
        root = Path(__file__).resolve().parent
        data = json.loads((root / "outputs/pw_stats.json").read_text())
        requests = json.loads((root.parent / "311-service-requests/outputs/311_briefing_stats.json").read_text())
        self.assertEqual(data["overlap_311"], requests["overlap_311"])
        self.assertEqual(data["workzones"]["rows"], 907)
        self.assertEqual(data["workzones"]["identifiers"], 810)
        self.assertEqual(data["workzones"]["as_of"], "2026-09-01")
        self.assertEqual(data["quality"]["multiple_case_ids"], 146)
        self.assertEqual(data["y2025"]["n"], 63226)
        self.assertEqual(data["fines_2025"]["total"], 4050220)
        self.assertEqual(sum(x["value"] for x in data["fines_2025"]["by_family"]), 4050220)
