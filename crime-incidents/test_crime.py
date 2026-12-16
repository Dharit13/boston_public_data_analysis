"""Run with python3 -m unittest discover -s crime-incidents."""
from datetime import date, timedelta
from hashlib import sha256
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

    def test_bicycle_reports_distinguish_motor_vehicle_involvement(self):
        for code, desc in [("03004", "INJURY BICYCLE NO M/V INVOLVED"),
                           ("3004", ""), ("", "injury bicycle no  m/v involved")]:
            with self.subTest(code=code, desc=desc):
                self.assertEqual(crime.WORKLOAD[crime.classify(desc, code)], "Other")
        for code, desc in [("03810", "M/V ACCIDENT - INVOLVING BICYCLE - INJURY"),
                           ("3811", "M/V ACCIDENT - INVOLVING BICYCLE - NO INJURY")]:
            with self.subTest(code=code):
                self.assertEqual(crime.WORKLOAD[crime.classify(desc, code)], "Motor vehicle")

    def test_annual_motor_vehicle_boundary_matches_published_counts(self):
        series = {r["name"]: r["data"] for r in self.d["stacked"]["series"]}
        self.assertEqual(self.d["years"], list(range(2016, 2026)))
        self.assertEqual(series["Motor vehicle"],
                         [13275, 13451, 13150, 13116, 10303, 12381, 12334, 12547, 13056, 13112])
        self.assertEqual(series["Other"], [1704, 1703, 1491, 1356, 953, 662, 615, 844, 847, 773])
        self.assertEqual(self.d["quality"]["bicycle_no_mv_by_year"],
                         [26, 16, 9, 18, 11, 14, 14, 23, 12, 27])
        chart_js = (HERE.parent / "docs/crime/data.js").read_text()
        chart = json.loads(chart_js.split(" = ", 1)[1].strip().removesuffix(";"))["cMix"]
        self.assertEqual(chart["labels"], self.d["years"])
        self.assertEqual({s["label"]: s["data"] for s in chart["series"]}, series)
        summary = (HERE / "boston-police-summary.md").read_text()
        self.assertIn("| Motor vehicle | 13,112 | 16.1% |", summary)
        self.assertIn("| Other | 773 | 1.0% |", summary)
        self.assertIn("170 bicycle injury reports", summary)

    def test_victim_period_and_units(self):
        s = self.d["shootings"]
        self.assertEqual((s["n"], s["fatal"], s["core_b2_b3_c11"]), (2164, 360, 1566))
        self.assertEqual(s["span"]["max"][:4], "2025")
        self.assertEqual(self.d["y2026_ytd"]["victims"], 107)
        for key in ("districts", "gender", "race"):
            self.assertEqual(sum(r["value"] for r in s[key]), s["n"])
        self.assertEqual(s["core_by_year"][-1], {"year": 2025, "n": 120, "core": 84, "share": 70.0})
        self.assertEqual([r["year"] for r in s["leaders"] if r["district"] == "B3"], [2022, 2023, 2025])

    def test_full_2025_rankings_match_source_and_summary(self):
        # Independent RMS counts by primary description and by nonblank street
        # and district on shoplifting reports. Pin every pair in count/label order.
        y = self.d["y2025"]
        summary = (HERE / "boston-police-summary.md").read_text().splitlines()
        self.assertEqual(y["shop"], 4340)
        for source, size, total, tenth, last, digest in [
            (y["top_desc"], 114, y["n"], ("VANDALISM", 2474),
             ("POSSESSION OF BURGLARIOUS TOOLS", 1),
             "186c8eb40f2585d8922ff9af0fc885807e2dc6f6a36c041120b668205e811611"),
            (self.d["repeat_shop_streets"], 220, y["shop"] - 3, ("BLUE HILL AVE (B2)", 108),
             ("WORCESTER SQUARE (D4)", 1),
             "41a1e07659984fd4fe0026a314eaad94ce41fc45888a230cbb37f7b5fdfda151"),
        ]:
            with self.subTest(size=size):
                rows = [(r["label"], r["value"]) for r in source]
                self.assertEqual((len(rows), sum(n for _, n in rows)), (size, total))
                self.assertEqual((rows[9], rows[-1]), (tenth, last))
                self.assertEqual(sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest(), digest)
                expected = [f"| {label} | {n:,} |" for label, n in rows]
                self.assertEqual([line for line in summary if line in expected], expected)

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
        self.assertEqual(self.d["y2026_ytd"]["through"], "2026-12-14")
        self.assertNotIn("n_2025_through_aug", self.d["y2026_ytd"])
        self.assertEqual([sum(x) for x in zip(*(s["data"] for s in self.d["stacked"]["series"]))],
                         self.d["volume"])

    def test_low_report_days_compare_matching_weekdays_only(self):
        target = date(2024, 2, 5)
        daily = {target + timedelta(weeks=i): 200 for i in range(-4, 5)}
        daily[target] = 100
        daily[target + timedelta(days=1)] = 10000
        self.assertEqual(crime.low_report_days(daily, target, target), [])
        daily[target] = 99
        self.assertEqual(crime.low_report_days(daily, target, target), [
            {"date": "2024-02-05", "reports": 99, "median": 200.0}
        ])
        del daily[target]
        with self.assertRaisesRegex(ValueError, "Missing report date"):
            crime.low_report_days(daily, target, target)

    def test_observed_2024_report_anomalies(self):
        days = self.d["quality"]["low_days_2024"]
        self.assertEqual([(d["date"], d["reports"], d["median"]) for d in days], [
            ("2024-02-05", 60, 197.5), ("2024-03-08", 8, 234.5),
            ("2024-03-09", 13, 206.0), ("2024-03-10", 13, 180.5),
            ("2024-03-11", 16, 234.5), ("2024-03-12", 17, 213.5),
            ("2024-03-13", 22, 214.5), ("2024-03-14", 87, 212.0),
        ])
        self.assertEqual(sum(r["reports"] for r in days[1:-1]), self.d["quality"]["march_2024_windows"][1])
        self.assertEqual(self.d["y2024"]["n"], 79148)
        summary = (HERE / "boston-police-summary.md").read_text()
        for row in days:
            self.assertIn(f"| {row['date']} |", summary)

    def test_partial_periods_use_matching_months(self):
        recent = self.d["matched_periods"]
        for window, expected in [
            ("jan_jun", [(38962, 58, 296), (41440, 55, 214)]),
            ("jan_nov", [(74987, 114, 560), (77624, 107, 383)]),
        ]:
            rows = recent[window]
            self.assertEqual([(r["reports"], r["victims"], r["shots_ids"]) for r in rows], expected)
        current = self.d["y2026_ytd"]
        self.assertEqual((current["n"], current["last_day_reports"]), (80477, 9))
        self.assertEqual(current["victims_through"], "2026-11-30")
        self.assertEqual(current["shots_through"], "2026-12-05")
        self.assertEqual(sum(self.d["month_2026"][:11]), recent["jan_nov"][-1]["reports"])
        self.assertEqual(sum(self.d["month_2026"]), current["n"])
        summary = (HERE / "boston-police-summary.md").read_text()
        self.assertIn("1,841 of the 2,637 additional reports (69.8%)", summary)
        self.assertIn("| RMS reports | 2026-12-14 | 80,477 |", summary)

    def test_recovery_placeholders_are_not_observations(self):
        guns = self.d["guns"]
        self.assertEqual(guns["span"]["max"], "2026-12-13")
        self.assertEqual(guns["last_row"], "2026-12-16")
        self.assertEqual(guns["by_year"]["2026"]["days"], 347)
        self.assertEqual(guns["by_year"]["2026"]["crime"], 521)
        summary = (HERE / "boston-police-summary.md").read_text()
        self.assertIn("| Crime firearm recoveries | 2026-12-13 | 521 |", summary)
        self.assertIn("Later rows through 2026-12-16 have blank counts.", summary)

    def test_official_period_comparison_is_distinct(self):
        matched = self.d["y2025"]["through_dec13"]
        self.assertEqual(matched["Sex offense"], 0)
        self.assertEqual(matched["Aggravated assault"], 1460)
        self.assertEqual(matched["Kidnapping"], 8)
        self.assertEqual(self.d["year_serious"][-1], 2213)

    def test_published_files_are_current(self):
        subprocess.run([sys.executable, str(HERE / "publish.py"), "--check"], check=True)
