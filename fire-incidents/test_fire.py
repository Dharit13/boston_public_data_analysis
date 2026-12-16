"""Run with python3 -m unittest discover -s fire-incidents."""
from hashlib import sha256
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import analyze_fire as fire

HERE = Path(__file__).resolve().parent


class FireAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def load(name):
            return json.loads((HERE / "outputs" / (name + ".json")).read_text())
        cls.stats = load("fire_briefing_stats")
        cls.area = load("timeline_areas")
        cls.loss = load("fire_issues_loss")

    def test_repeated_ids_choose_latest_valid_date_in_either_file_order(self):
        def record(day, code="111", **fields):
            return dict({
                "incident_number": "X", "exposure_number": "0", "alarm_date": day,
                "alarm_time": "11:00", "incident_type": code, "incident_description": "",
                "estimated_property_loss": "0", "estimated_content_loss": "0",
                "district": "01", "zip": "02124", "address": "A",
                "city_section": "", "property_use": "", "property_description": "",
            }, **fields)

        rows = [
            record("2024-01-01", estimated_property_loss="20"),
            record("2024-01-01", estimated_property_loss="20"),
            record("2025-01-01", "600", address="B", property_use="900"),
            record("2025-01-01", "600", address="B"),
            record("2025-01-02", "900T"),  # invalid code cannot displace the winner
            record("2024-01-02", exposure_number="1"),
            record("2025-01-05", exposure_number="1"),
            record("2024-01-07", incident_number="Y", zip="99999"),
            record("2024-01-08", incident_number="Y"),
        ]

        def run(records):
            with patch.object(fire, "load_legacy", return_value=()), \
                    patch.object(fire, "load_modern", return_value=records), \
                    patch.object(fire, "load_code_map", return_value={}):
                primaries, quality, extra = fire.load_primaries()
            return {r["incident_number"]: r for r in primaries}, quality, extra

        first = run(rows)
        self.assertEqual(first, run(list(reversed(rows))))
        chosen, q, extra = first
        self.assertEqual(chosen["X"]["date"], "2025-01-01")
        self.assertEqual(chosen["X"]["incident_type"], "600")
        self.assertEqual(q["kept_exposures"], 1)
        self.assertEqual(q["drop_duplicate"], 5)
        self.assertEqual(sum(r["n"] for r in extra["recent_periods"]), 1)
        # The date-based comparison counts each older date once, with identical filters.
        self.assertEqual(extra["legacy_repeats"]["additional_by_year"], [
            {"year": 2024, "incidents": 1, "fires": 1, "building": 1, "loss": 20},
        ])

    def test_conflicting_dates_and_published_comparison(self):
        audit = self.stats["legacy_repeats"]
        self.assertEqual(self.stats["quality"]["drop_duplicate"], 19)
        self.assertEqual(audit["keys"], 19)
        self.assertEqual(audit["different_dates"], 17)
        self.assertEqual(audit["different_dates_and_addresses"], 17)
        self.assertEqual(audit["different_types"], 16)
        self.assertEqual(audit["additional_by_year"], [
            {"year": 2018, "incidents": 15, "fires": 12, "building": 7, "loss": 0},
            {"year": 2021, "incidents": 1, "fires": 0, "building": 0, "loss": 0},
            {"year": 2022, "incidents": 1, "fires": 0, "building": 0, "loss": 0},
        ])
        text = (HERE / "boston-fire-summary.md").read_text()
        self.assertIn("One incident in 2024 has no numeric district.", text)
        self.assertIn("| 2018 | By alarm date | 49,198 | 4,794 | 385 | $35.73M |", text)
        self.assertIn("| 2018 | Main series | 49,183 | 4,782 | 378 | $35.73M |", text)

    def test_zip_only_and_rollups(self):
        self.assertEqual({z for z in fire.ZIP_NEIGHBORHOOD if fire.area_for_zip(z) == "Dorchester"},
                         {"02121", "02122", "02124", "02125"})
        for value in ("99999", "", "02138"):
            self.assertEqual(fire.area_for_zip(value), "")
        self.assertEqual(self.stats["y2024"]["n"], 59890)
        self.assertEqual(self.stats["y2024"]["building_fires"], 352)
        self.assertEqual(self.stats["y2024"]["fires"], 3697)
        self.assertEqual(self.stats["y2024"]["cooking"], 2174)

    def test_full_2024_rankings_match_source_and_summary(self):
        # Independently grouped 2024 mapped primary IDs by code + description
        # and, for 7xx incidents, ZIP area. Pin every pair in count/label order.
        y = self.stats["y2024"]
        summary = (HERE / "boston-fire-summary.md").read_text().splitlines()
        for key, size, total, tenth, last, digest in [
            ("top_types_2024", 122, y["n"], ("552 Police matter", 1177),
             ("954 Rapid Police Response/Unable to speak freely", 1),
             "d37cee662ad013f20f9da9464f806e73e3a30880de4a288dba49f6f743645bbc"),
            ("neighborhoods_false_2024", 16, y["false_alarms"], ("East Boston", 986),
             ("West Roxbury", 428),
             "1448f0226f83a40edee444f9a9d537c055c83d1c72351690f0d686babdc2b9db"),
        ]:
            with self.subTest(key=key):
                rows = [(r["label"], r["value"]) for r in self.stats[key]]
                self.assertEqual((len(rows), sum(n for _, n in rows)), (size, total))
                self.assertEqual((rows[9], rows[-1]), (tenth, last))
                self.assertEqual(sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest(), digest)
                expected = [f"| {label} | {n:,} |" for label, n in rows]
                self.assertEqual([line for line in summary if line in expected], expected)

    def test_consistent_cohort_across_all_three_outputs(self):
        self.assertEqual(self.stats["boston_primaries"], self.area["n"])
        for key, other in [("year_fires", "fire_n_year"), ("year_building", "bldg_year"),
                           ("cooking_by_year", "cook_year")]:
            self.assertEqual([r["value"] for r in self.stats[key] if r["year"] <= 2024],
                             self.loss[other])
        self.assertEqual(sum(r["dollars"] for r in self.stats["year_loss"] if r["year"] <= 2024),
                         self.loss["total_loss_2012_2024"])
        self.assertEqual(self.area["years_fire_first"], {"Dorchester": 13})
        self.assertEqual(sum(self.area["fires_2012_2024"].values()), 63830)

    def test_separate_cooking_from_confined(self):
        self.assertEqual(self.loss["total_cooking_loss"], 5145569)
        self.assertEqual(self.loss["family_loss"]["Confined / contained fire (mostly cooking)"], 6290511)

    def test_partial_year(self):
        self.assertEqual(self.stats["y2025_span"],
                         {"min": "2025-01-01", "max": "2025-03-10", "n": 9776})
        self.assertEqual(self.stats["jan_feb"]["2024"]["n"], 8661)
        self.assertEqual(self.stats["jan_feb"]["2025"]["n"], 8521)
        self.assertEqual(self.loss["legacy_2025_loss"], 6460070)

    def test_coding_transition_and_missing_periods(self):
        periods = self.stats["recent_periods"]
        self.assertEqual([(r["first"], r["last"], r["source"], r["n"], r["fires"]) for r in periods], [
            ("2025-01-01", "2025-03-10", 10033, 9776, 698),
            ("2025-12-19", "2025-12-31", 1736, 1709, 103),
            ("2026-03-10", "2026-12-12", 45723, 44803, 2334),
        ])
        self.assertEqual([r["months"] for r in periods], [[1, 2, 3], [12], list(range(3, 13))])
        self.assertEqual([r["days"] for r in periods], [69, 13, 278])
        self.assertEqual(periods[0]["loss"], self.loss["legacy_2025_loss"])
        self.assertEqual(self.area["legacy_2025"]["n"], periods[0]["n"])
        q = self.stats["quality"]
        self.assertEqual(q["legacy_raw"] + sum(r["source"] for r in periods[1:]), q["raw"])
        self.assertEqual(q["raw"], 689074)
        self.assertEqual(self.stats["y2025_span"]["n"], periods[0]["n"])
        self.assertEqual(sum(r["n"] for r in self.stats["recent_months"]), sum(r["n"] for r in periods))

    def test_2026_zip_exclusions_reconcile(self):
        current = self.stats["recent_periods"][-1]
        excluded = self.stats["unmapped_2026"]
        self.assertEqual(excluded, {"n": 920, "fires": 50, "loss": 439000, "zero_zip": 725})
        self.assertEqual(current["source"], current["n"] + excluded["n"])
        self.assertEqual(current["fires"] + excluded["fires"], 2384)
        self.assertEqual(current["loss"] + excluded["loss"], 145796986)

    def test_transition_flags_include_non_specific_codes(self):
        flags = self.stats["transition_1xx"]
        self.assertEqual(sum(r["n"] for r in flags), self.stats["recent_periods"][1]["fires"])
        self.assertIn({"code": "135", "description": "Aircraft Emergency", "n": 1}, flags)

    def test_large_estimate_retained_and_disclosed(self):
        self.assertEqual(fire.parse_money("$100,000,000"), 100000000)
        current = self.stats["recent_periods"][-1]
        self.assertEqual(current["loss"], 145357986)
        self.assertEqual(current["largest_loss"], 110000000)
        self.assertEqual(current["largest_date"], "2026-06-14")
        self.assertEqual(current["loss"] - current["largest_loss"], 35357986)
        summary = (HERE / "boston-fire-summary.md").read_text()
        for title in ("Summary", "2025 and 2026", "Fire types and loss"):
            section = summary.split(f"\n## {title}\n", 1)[1].split("\n## ", 1)[0]
            for figure in ("$110.00M", "$145.36M", "75.7%", "$35.36M"):
                self.assertIn(figure, section)

    def test_dollar_charts_retain_exact_values(self):
        data = (HERE.parent / "docs/fire/data.js").read_text()
        charts = json.loads(data.split(" = ", 1)[1].strip().removesuffix(";"))
        for key, values in [("cLoss", [r["dollars"] for r in self.loss["loss_year"]]),
                            ("cCumLoss", self.loss["cum"])]:
            self.assertTrue(charts[key]["options"]["currency"])
            self.assertEqual(charts[key]["series"][0]["data"], values)
        self.assertEqual(charts["cLoss"]["series"][0]["data"][-1], 44875092)

    def test_labels_and_filter_boundaries(self):
        self.assertTrue(any("unintentional" in row["label"] for row in self.stats["top_types_2024"]))
        self.assertEqual(fire.parse_code("900T"), "")
        self.assertEqual(fire.parse_code("0111"), "")
        self.assertIsNone(fire.parse_money("Infinity"))
        self.assertIsNone(fire.parse_money("-10"))
        self.assertEqual(fire.parse_money("$1,000.25"), 1000.25)

    def test_published_files_are_current(self):
        subprocess.run([sys.executable, str(HERE / "publish.py"), "--check"], check=True)
