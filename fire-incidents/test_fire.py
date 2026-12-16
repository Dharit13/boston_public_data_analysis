"""Run with python3 -m unittest discover -s fire-incidents."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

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

    def test_zip_only_and_rollups(self):
        self.assertEqual(fire.area_for_zip("02121"), "Dorchester")
        for value in ("99999", "", "02138"):
            self.assertEqual(fire.area_for_zip(value), "")
        self.assertEqual(self.stats["y2024"]["n"], 59890)
        self.assertEqual(self.stats["y2024"]["building_fires"], 352)
        self.assertEqual(self.stats["y2024"]["fires"], 3697)
        self.assertEqual(self.stats["y2024"]["cooking"], 2174)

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
        self.assertEqual(self.loss["loss_2025_ytd"], 6460070)

    def test_labels_and_filter_boundaries(self):
        self.assertTrue(any("unintentional" in row["label"] for row in self.stats["top_types_2024"]))
        self.assertEqual(fire.parse_code("900T"), "")
        self.assertEqual(fire.parse_code("0111"), "")
        self.assertIsNone(fire.parse_money("Infinity"))
        self.assertIsNone(fire.parse_money("-10"))
        self.assertEqual(fire.parse_money("$1,000.25"), 1000.25)

    def test_published_files_are_current(self):
        subprocess.run([sys.executable, str(HERE / "publish.py"), "--check"], check=True)
