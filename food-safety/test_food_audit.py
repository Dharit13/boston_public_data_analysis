"""Regression checks for event grain, local dates, populations and public outputs."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import analyze_food as food
from common import parse_dt

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "docs" / "food-safety"


class AuditTests(unittest.TestCase):
    def load(self, lines):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "events.csv"
            p.write_text("licenseno,businessname,licstatus,licensecat,result,resultdttm,viol_level,viol_status,zip\n" +
                         "".join("1,Test,Active,FS," + line + ",02120\n" for line in lines))
            return food.load_inspections(p)

    def test_paths_and_cli_work_with_synthetic_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, fixture in [("food-establishment-inspections", "food_inspections_sample"),
                                  ("active-food-licenses", "food_licenses_sample")]:
                (root / (name + ".csv")).write_bytes((HERE / "fixtures" / (fixture + ".csv")).read_bytes())
            env = dict(os.environ, BOSTON_DATA_DIR=tmp, BOSTON_ANALYSIS_OUT=str(root / "build"))
            self.assertNotIn("/Users/", (HERE / "common.py").read_text())
            subprocess.run([sys.executable, str(HERE / "analyze_food.py")], cwd=tmp,
                           env=env, check=True, capture_output=True)
            result = json.loads((root / "build" / "food_stats.json").read_text())
            self.assertEqual(result["y2025"]["n"], 4)

    def test_utc_conversion_respects_dst_and_naive_times(self):
        self.assertEqual(parse_dt("2025-01-01T03:00:00+00").isoformat(), "2024-12-31T22:00:00-05:00")
        self.assertEqual(parse_dt("2025-07-01T15:00:00Z").hour, 11)
        self.assertEqual(parse_dt("2025-07-01T15:00:00").hour, 15)
        rows, _ = self.load(["HE_Pass,2025-11-02T05:30:00+00,,", "HE_Pass,2025-11-02T06:30:00+00,,"])
        self.assertEqual([r["hour"] for r in rows], [1, 1])
        self.assertEqual(rows[0]["source_timestamp"], "2025-11-02T05:30:00+00")

    def test_split_events_and_pass_fail_denominators(self):
        rows, q = self.load([f"{code},2025-08-0{i}T15:00:00Z,," for i, code in enumerate(
            ("HE_Filed", "HE_Pass", "HE_Fail", "HE_NotReq", "HE_Hearing", "HE_TSOP", "Other"), 1)])
        stats = food.briefing_from_rows(rows, [], q)
        self.assertEqual(stats["y2025"]["n"], 3)
        self.assertEqual(stats["y2025"]["events"], 7)
        self.assertEqual(stats["y2025"]["passes"], 2)
        self.assertEqual(stats["y2025"]["fail_rate"], 33.3)
        self.assertEqual(stats["hour_2025"][11], 7)
        self.assertEqual(stats["fail_rate_zip_year"][0]["inspections"], 3)
        self.assertEqual(stats["fail_severity"]["y2025"]["severe_ops"]["HE_TSOP"], 1)
        self.assertIsNone(stats["y2019"]["fail_rate"])

    def test_legacy_pass_code_is_an_event_outside_the_rate(self):
        rows, q = self.load([f"{code},2014-01-0{i}T12:00:00,,"
                             for i, code in enumerate(("Pass", "HE_Pass", "HE_Filed", "HE_Fail"), 1)])
        stats = food.briefing_from_rows(rows, [], q)
        annual = next(r for r in stats["by_year"] if r["year"] == 2014)
        self.assertEqual((annual["events"], annual["other"], annual["passes"], annual["n"]), (4, 1, 2, 3))
        self.assertEqual(annual["fail_rate"], 33.3)
        self.assertEqual(annual["results"]["Pass"], 1)

    def test_license_snapshot_keeps_separate_rows_for_shared_locations(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "licenses.csv"
            p.write_text("businessname,address,zip,licensecat,licstatus,license_add_dt_tm\n"
                         "Test,1 Sample St,02119,FT,Active,2024-05-01\n"
                         "Test,1 Sample St,02119,FT,Active,2026-01-01\n"
                         "Test,1 Sample St,02119,FS,Inactive,2025-01-01\n")
            rows, q = food.load_licenses(p)
            self.assertEqual(len(rows), 2)
            self.assertEqual(q["lic_distinct_name_address_zip_category"], 1)
            self.assertEqual(q["lic_inactive"], 1)

    def test_mixed_result_is_flagged_not_first_row_wins(self):
        lines = ["HE_Fail,2025-01-01T12:00:00,**,Fail", "HE_Pass,2025-01-01T12:00:00,*,Pass"]
        for pair in (lines, lines[::-1]):
            rows, quality = self.load(pair)
            self.assertEqual(quality["conflicting_results"], 1)
            self.assertFalse(food.is_place_visit(rows[0]))

    def test_only_failed_checks_contribute_to_severity(self):
        rows, _ = self.load(["HE_FailExt,2025-01-01T12:00:00,**,Pass",
                             "HE_FailExt,2025-01-01T12:00:00,*,Fail",
                             "HE_Fail,2025-02-01T12:00:00,***,Fail",
                             "HE_Fail,2025-03-01T12:00:00,***,"])
        block = food._severity_block(rows)
        self.assertEqual((block["major"], block["minor_only"], block["unstarred"]), (1, 1, 1))
        self.assertEqual(food._roll_places(rows)["1"]["major_fails"], 1)

    def test_closure_hearing_or_unknown_disqualifies_pass_only(self):
        for code in (*food.SEVERE_OPS, "HE_Hearing", "HE_OutBus", "HE_Misc", "Other", "HE_NotReq"):
            rows, _ = self.load(["HE_Filed,2025-01-01T12:00:00,,", "HE_Pass,2025-02-01T12:00:00,,",
                                 f"{code},2025-03-01T12:00:00,,"])
            by = food._roll_places(rows)
            self.assertEqual(by["1"]["inspections"], 2)
            self.assertEqual(len(food.place_lists_for_window(list(by.values()))["always_pass"]),
                             int(code == "HE_NotReq"), code)


class PublishedBriefingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = json.loads((HERE / "outputs" / "food_stats.json").read_text())
        cls.html = (SITE / "index.html").read_text()
        cls.data = (SITE / "data.js").read_text()
        cls.canvas = (HERE / "canvases" / "boston-food-safety.canvas.tsx").read_text()
        cls.summary = (HERE / "boston-food-safety-summary.md").read_text()

    def test_complete_site_data_matches_canonical_json(self):
        self.assertTrue(self.data.startswith("window.FOOD = "))
        self.assertTrue(json.loads(self.data.partition(" = ")[2].strip().rstrip(";")) == self.stats, "Pages data differs from JSON")
        self.assertFalse((HERE / "food_stats.json").exists())
        self.assertIn('src="data.js"', self.html)

    def test_all_failed_check_descriptions_match_source_and_summary(self):
        # Count distinct (license, result timestamp) pairs per description on
        # failed 2025 outcomes with a failed ** or *** check. Descriptions overlap.
        source = self.stats["fail_severity"]["y2025"]["top_major"]
        rows = [(r["label"], r["value"]) for r in source]
        self.assertEqual((len(rows), sum(n for _, n in rows)), (134, 8124))
        self.assertEqual(rows[8:10], [
            ("Packaged and Unpackaged Food-Separation  Packaging  and Segregation (P)", 272),
            ("Handwashing Cleanser  Availability (Pf)", 250),
        ])
        self.assertEqual(rows[-1], ("uspension of Permit with Notice (P)", 1))
        self.assertEqual(sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest(),
                         "211fe076606ba9252701d4f4dc8f5e7e30418a471f25551bcaa31ab31c21ee66")
        expected = [f"| {label} | {n:,} |" for label, n in rows]
        self.assertEqual([line for line in self.summary.splitlines() if line in expected], expected)
        self.assertIn("Show remaining 124 of 134 rows", self.summary)
        self.assertRegex(self.html, r'<table data-limit="10">\s*<thead><tr><th>Check description</th>')

    def test_generated_text_and_canvas_are_current(self):
        from publish_food import canvas, summary, intro
        self.assertEqual(self.canvas, canvas(self.stats))
        self.assertEqual(self.summary, summary(self.stats))
        self.assertIn(intro(self.stats), self.html)
        for text in [self.html, self.canvas, self.summary]:
            for number in ("12,022", "5,001", "41.6%", "38.1%", "11 a.m."):
                self.assertIn(number, text)
            for stale in ("4 p.m.", "40.3%", "80.7%", "Be cautious", "Always-pass"):
                self.assertNotIn(stale, text)
        self.assertNotIn("/Users/", self.canvas)
        self.assertNotIn("fetch(", self.canvas)
        self.assertIn("https://dharit13.github.io/boston_public_data_analysis/food-safety/", self.canvas)

    def test_legacy_pass_sensitivity_is_derived_and_published(self):
        from publish_food import legacy_pass_note

        note = legacy_pass_note(self.stats)
        for phrase in ("8 events", "2013", "2018", "Other events", "2014", "8,823", "39.0%", "38.9%"):
            self.assertIn(phrase, note)
        for view in (self.html, self.summary, self.canvas):
            self.assertIn(note, view)
        changed = json.loads(json.dumps(self.stats))
        year = next(r for r in changed["by_year"] if r["year"] == 2014)
        year["results"]["Pass"] = 4
        self.assertIn("8,824", legacy_pass_note(changed))
        for year in changed["by_year"]:
            year["results"].pop("Pass", None)
        self.assertEqual(legacy_pass_note(changed), "")

    def test_2022_denominator_explanation_matches_results(self):
        from publish_food import denominator_note
        note = denominator_note(self.stats)
        for text in (self.html, self.summary):
            self.assertIn(note, text)
            self.assertNotIn("fall in the failure share", text)
        for label in ("38.2%", "41.1%", "4,889", "11,908", "19,653", "24.9%", "7,402"):
            self.assertIn(label, note)
        altered = json.loads(json.dumps(self.stats))
        spike = next(r for r in altered["by_year"] if r["year"] == 2022)
        spike.update(events=20_000, not_required=7_749)
        self.assertIn("24.4%", denominator_note(altered))

    def test_public_data_contains_no_named_lists(self):
        for text in [self.data, json.dumps(self.stats), self.canvas, self.summary, self.html]:
            for forbidden in ('"license":', '"address":', '"places_to_avoid":', '"always_pass":',
                              'Mass General Hospital Cafe', '1 CITYWIDE ST', 'Dans Mini Dogs'):
                self.assertNotIn(forbidden, text)
        self.assertIn('id="placeYear"', self.html)
        self.assertIn('id="placeCategory"', self.html)
        self.assertIn("ranking_labels", self.html)

    def test_every_series_reconciles_and_has_the_right_denominator(self):
        s = self.stats
        self.assertEqual(s["years"], list(range(2012, 2026)))
        for row, cats in zip(s["by_year"], s["category_by_year"], strict=True):
            self.assertEqual(row["year"], cats["year"])
            self.assertEqual(row["events"], sum(row["results"].values()))
            self.assertEqual(row["n"] + row["not_required"] + row["other"], row["events"])
            self.assertEqual(row["passes"] + row["fails"], row["n"])
            self.assertEqual(sum(v for k, v in cats.items() if k != "year"), row["n"])
            self.assertEqual(row["fail_rate"], round(100 * row["fails"] / row["n"], 1))
        for key, n in (("hour_2025", 24), ("weekday_2025", 7), ("month_2025", 12)):
            self.assertEqual(len(s[key]), n)
            self.assertEqual(sum(s[key]), 12411)
        self.assertEqual(s["hour_2025"].index(max(s["hour_2025"])), 11)
        self.assertEqual(s["hour_2025"][11], 2656)
        self.assertEqual(sum(v["value"] for v in s["license_cats"]), s["active_licenses"])
        self.assertEqual(sum(v["value"] for v in s["levels_2025"]), 40628)
        self.assertEqual(s["ranking_labels"], list(food.RANKING_ORDER))
        self.assertEqual(s["y2025"]["passes"], 7021)
        self.assertEqual(s["y2025"]["results"]["HE_Filed"], 830)
        self.assertEqual(s["y2026_ytd"]["events"], 12638)
        self.assertEqual(s["y2026_ytd"]["n"], 12131)
        self.assertEqual(s["y2026_ytd"]["fail_rate"], 44.1)
        self.assertEqual(s["by_year"][10]["not_required"], 7402)
        self.assertEqual(s["by_year"][10]["n"], 11908)
        self.assertEqual(s["quality"]["conflicting_results"], 20)
        self.assertEqual(s["quality"]["insp_raw"], 912460)
        self.assertEqual(s["quality"]["insp_kept"], 221612)
        self.assertEqual(s["quality"]["events_without_violation"], 59365)
        self.assertEqual(s["quality"]["insp_max"], "2026-12-15")
        self.assertEqual(s["active_licenses"], 3371)
        self.assertEqual(s["quality"]["lic_distinct_name_address_zip_category"], 3368)
        self.assertEqual(s["y2026_ytd"]["fails"], 5345)
        self.assertEqual(s["y2025"]["fails"], 5001)
        self.assertEqual(s["y2019"]["n"], 9805)
        self.assertEqual(s["quality"]["insp_raw"], s["quality"]["insp_kept_rows"] + s["quality"]["insp_drop"])
        areas = {r["zip"]: r["neighborhood"] for r in s["fail_rate_zip_year"] if r["year"] == 2025}
        for code in ("02121", "02122", "02124", "02125"):
            self.assertEqual(areas[code], "Dorchester")
        for row in s["fail_rate_zip_year"]:
            self.assertEqual(row["fail_rate"], round(100 * row["fails"] / row["inspections"], 1))
        for key in ("y2025", "y2026_ytd"):
            sev = s["fail_severity"][key]
            self.assertEqual(sev["major"] + sev["minor_only"] + sev["unstarred"], s[key]["fails"])
            self.assertEqual(sum(c["major"] for c in sev["by_category"]), sev["major"])
        self.assertEqual(s["fail_severity"]["y2025"]["major"], 3628)
        self.assertEqual(s["fail_severity"]["y2025"]["major_including_passed_checks"], 4032)

    def test_revised_2025_passes_are_in_city_and_east_boston_totals(self):
        city = self.stats["y2025"]
        self.assertEqual((city["events"], city["n"], city["results"]["HE_Pass"]), (12411, 12022, 6191))
        east = [r for r in self.stats["fail_rate_zip_year"] if r["year"] == 2025 and r["zip"] == "02128"]
        self.assertEqual([(r["inspections"], r["fails"], r["fail_rate"]) for r in east], [(996, 310, 31.1)])
        self.assertIn("| 02128 | East Boston | 996 | 310 | 31.1% |", self.summary)

    def test_each_year_and_category_is_available_without_ranking_names(self):
        for key, counts in {"2019": (2074, 294, 344), "2024": (3181, 434, 748), "2025": (3528, 680, 855),
                            "2026_ytd": (3955, 492, 943)}.items():
            window = self.stats["place_windows"][key]
            self.assertEqual((window["active_with_outcomes"], window["always_pass_n"], window["repeat_n"]), counts)
            self.assertEqual(list(window["by_category"]), self.stats["ranking_labels"])
            for field in ("always_pass_n", "repeat_n", "active_with_outcomes"):
                self.assertEqual(window[field], sum(b[field] for b in window["by_category"].values()))
            for b in window["by_category"].values():
                self.assertLessEqual(b["always_pass_n"] + b["repeat_n"], b["active_with_outcomes"])
            series = self.stats["y2026_ytd"] if key == "2026_ytd" else self.stats["by_year"][int(key) - 2012]
            self.assertEqual(sum(c["inspections"] for c in window["category_n"]), series["n"])
            self.assertEqual(sum(c["fails"] for c in window["category_n"]), series["fails"])

    def test_all_charts_and_tabs_are_connected(self):
        import re
        ids = re.findall(r'<canvas id="([^"]+)"', self.html)
        scripts = re.findall(r'(?:lineChart|barChart|pieChart)\("([^"]+)"', self.html)
        self.assertGreaterEqual(len(ids), 10)
        self.assertCountEqual(ids, scripts)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertCountEqual(re.findall(r'data-tab="([^"]+)"', self.html),
                              re.findall(r'id="([^"]+)" class="tab-panel', self.html))
        self.assertIn('id="patterns"', self.html)
        self.assertIn("America/New_York", self.html)


class PublisherTests(unittest.TestCase):
    def test_saved_outputs_rebuild_and_check_without_raw_files(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "food-safety"
            project.mkdir()
            for name in ("publish.py", "publish_food.py", "briefing.html.in"):
                self.assertTrue((HERE / name).is_file(), name)
                shutil.copy(HERE / name, project)
            shutil.copytree(HERE / "outputs", project / "outputs")
            env = dict(os.environ, BOSTON_DATA_DIR=str(root / "empty"))
            env.pop("BOSTON_ANALYSIS_OUT", None)

            def run(*args):
                return subprocess.run([sys.executable, str(project / "publish.py"), *args],
                                      cwd=root, env=env, capture_output=True, text=True)

            self.assertNotEqual(run("--check").returncode, 0)
            self.assertFalse((root / "docs").exists())
            run().check_returncode()
            run("--check").check_returncode()
            files = ["docs/food-safety/index.html", "docs/food-safety/data.js",
                     "food-safety/boston-food-safety-summary.md",
                     "food-safety/canvases/boston-food-safety.canvas.tsx"]
            for rel in files:
                target = root / rel
                original = target.read_bytes()
                self.assertEqual(original, (HERE.parent / rel).read_bytes())
                target.write_bytes(original + b"stale")
                result = run("--check")
                self.assertNotEqual(result.returncode, 0, rel)
                self.assertIn(target.name, result.stderr)
                self.assertEqual(target.read_bytes(), original + b"stale")
                run().check_returncode()
                self.assertEqual(target.read_bytes(), original)
            scratch = root / "alternative"
            shutil.copytree(project / "outputs", scratch)
            env["BOSTON_ANALYSIS_OUT"] = str(scratch)
            run("--check").check_returncode()
            run().check_returncode()
            for rel in files:
                self.assertEqual((root / rel).read_bytes(), (scratch / rel).read_bytes())
            stats_file = scratch / "food_stats.json"
            changed = json.loads(stats_file.read_text())
            changed["y2025"]["events"] += 1
            stats_file.write_text(json.dumps(changed))
            self.assertNotEqual(run("--check").returncode, 0)
            self.assertEqual((root / files[0]).read_bytes(), (HERE.parent / files[0]).read_bytes())
