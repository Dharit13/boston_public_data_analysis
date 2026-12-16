"""Run with python3 -m unittest discover -s crime-incidents."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

import analyze_crime as crime

HERE = Path(__file__).resolve().parent


class PoliceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads((HERE / "outputs/crime_briefing_stats.json").read_text())

    def test_distinguish_enforcement_and_medical_assists(self):
        for code, text in [("3126", "WARRANT ARREST - OUTSIDE OF BOSTON WARRANT"),
                           ("3130", "SEARCH WARRANT"), ("2610", "TRESPASSING")]:
            self.assertEqual(crime.classify(text, code), "Enforcement / warrants")
        self.assertEqual(crime.classify("KIDNAPPING/CUSTODIAL KIDNAPPING", "2622"), "Kidnapping")
        self.assertEqual(crime.classify("SICK ASSIST", "1831"), "Medical / sick assist")

    def test_victim_period_and_units(self):
        s = self.d["shootings"]
        self.assertEqual((s["n"], s["fatal"], s["core_b2_b3_c11"]), (2164, 360, 1566))
        self.assertEqual(s["span"]["max"][:4], "2025")
        self.assertEqual(self.d["y2026_ytd"]["victims"], 107)
        for key in ("districts", "gender", "race"):
            self.assertEqual(sum(r["value"] for r in s[key]), s["n"])
        self.assertEqual(s["core_by_year"][-1], {"year": 2025, "n": 120, "core": 84, "share": 70.0})
        self.assertEqual([r["year"] for r in s["leaders"] if r["district"] == "B3"], [2022, 2023, 2025])

    def test_shots_have_two_units(self):
        s = self.d["shots_fired"]
        self.assertEqual((s["n"], s["distinct_ids"]), (9255, 9207))
        self.assertEqual(s["by_year"][-1], {"year": 2025, "n": 604, "distinct_ids": 602})
        self.assertEqual(self.d["y2026_ytd"]["shots_rows"], 391)

    def test_coverage_and_denominators(self):
        self.assertEqual(self.d["quality"]["march_2024_windows"], [1267, 89, 1424])
        self.assertEqual(self.d["y2025"]["n"], 81225)
        self.assertEqual(self.d["y2025"]["sick_police"], 334)
        self.assertEqual(self.d["y2025"]["service"], 36876)
        self.assertEqual(self.d["y2026_ytd"]["through"], "2026-12-13")
        self.assertNotIn("n_2025_through_aug", self.d["y2026_ytd"])
        self.assertEqual([sum(x) for x in zip(*(s["data"] for s in self.d["stacked"]["series"]))],
                         self.d["volume"])

    def test_partial_periods_use_matching_months(self):
        recent = self.d["matched_periods"]
        for window, expected in [
            ("jan_jun", [(38962, 58, 296), (41440, 55, 214)]),
            ("jan_nov", [(74987, 114, 560), (77622, 107, 383)]),
        ]:
            rows = recent[window]
            self.assertEqual([(r["reports"], r["victims"], r["shots_ids"]) for r in rows], expected)
        current = self.d["y2026_ytd"]
        self.assertEqual((current["n"], current["last_day_reports"]), (80298, 12))
        self.assertEqual(current["victims_through"], "2026-11-30")
        self.assertEqual(current["shots_through"], "2026-12-05")
        self.assertEqual(sum(self.d["month_2026"][:11]), recent["jan_nov"][-1]["reports"])
        self.assertEqual(sum(self.d["month_2026"]), current["n"])

    def test_recovery_placeholders_are_not_observations(self):
        guns = self.d["guns"]
        self.assertEqual(guns["span"]["max"], "2026-12-13")
        self.assertEqual(guns["last_row"], "2026-12-15")
        self.assertEqual(guns["by_year"]["2026"]["days"], 347)
        self.assertEqual(guns["by_year"]["2026"]["crime"], 521)

    def test_official_period_comparison_is_distinct(self):
        matched = self.d["y2025"]["through_dec13"]
        self.assertEqual(matched["Sex offense"], 0)
        self.assertEqual(matched["Aggravated assault"], 1460)
        self.assertEqual(matched["Kidnapping"], 8)
        self.assertEqual(self.d["year_serious"][-1], 2213)

    def test_published_files_are_current(self):
        subprocess.run([sys.executable, str(HERE / "publish.py"), "--check"], check=True)
