"""Run every project suite in isolation and verify the published edition."""

import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import unittest

from scripts.rebuild import PIPELINES, ROOT


class ProjectSuites(unittest.TestCase):
    """Directories have hyphens and independent modules named common.py."""


def project_suite(project):
    def test(self):
        env = os.environ.copy()
        env.pop("BOSTON_ANALYSIS_OUT", None)
        env["BOSTON_DATA_DIR"] = str(
            Path(env.get("BOSTON_DATA_DIR", ROOT / "data/raw")).resolve()
        )
        tests = list((ROOT / project).glob("test*.py"))
        self.assertTrue(tests, f"No tests found for {project}")
        subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-v"],
            cwd=ROOT / project,
            env=env,
            check=True,
        )

    return test


for project in PIPELINES:
    setattr(ProjectSuites, "test_" + project.replace("-", "_"), project_suite(project))


def chart(slug, key):
    data = (ROOT / "docs" / slug / "data.js").read_text().split(" = ", 1)[1].strip()
    return json.loads(data.removesuffix(";"))[key]


class ReleaseTests(unittest.TestCase):
    def test_rounded_percentages_keep_full_precision_and_missing_denominators(self):
        from scripts.briefing import Briefing, change, ratio

        b = Briefing(ROOT, "test", "Example", "Example")
        values = [ratio(77, 170), ratio(144, 318), change(8, 7), ratio(1, 0)]
        self.assertEqual(values, ["45.3%", "45.3%", "−12.5%", "—"])
        b.table(["Share"], [(value,) for value in values])
        html = "".join(b.panels)
        keys = [float(x) for x in re.findall(r'data-sort-value="([^"]+)"', html)]
        self.assertEqual(keys, [7700 / 170, 14400 / 318, -12.5])
        self.assertGreater(keys[0], keys[1])
        self.assertIn("<td>—</td>", html)
        self.assertNotIn("data-sort-value", b.md[-1])

    def test_large_rankings_keep_the_complete_payload_outside_the_initial_dom(self):
        from scripts.briefing import Briefing

        b = Briefing(ROOT, "test", "Example", "Example")
        b.tab("places", "Places")
        rows = [(f"Location {i}", 1001 - i) for i in range(1001)]
        b.table(["Place", "Count"], rows, ranked=True)
        html = "".join(b.panels)
        self.assertEqual(html.count("<tr>"), 11)
        self.assertIn("<td>Location 9</td>", html)
        self.assertNotIn("Location 10", html)
        self.assertIn("Search all 1,001", b.md[-1])
        self.assertIn("#tab=places", b.md[-1])
        script = b.extra_scripts["ranking-data-0.js"]
        payload = json.loads(script.split("), ", 1)[1].removesuffix(");\n"))
        self.assertEqual(payload, [[label, f"{n:,}"] for label, n in rows])

    def test_compact_currency_keeps_original_amounts(self):
        from scripts.briefing import amount_html

        for text, short, numeric in [
            ("$1,551,892,383.46", "$1.55B", "1551892383.46"),
            ("$183,319,196.79", "$183.32M", "183319196.79"),
            ("$4,050,220", "$4.05M", "4050220"),
            ("−$1,000,000.00", "−$1.00M", "-1000000.00"),
        ]:
            rendered = amount_html(text)
            self.assertIn(f">{short}</data>", rendered)
            self.assertIn(f'value="{numeric}"', rendered)
            self.assertIn(f'title="{text}"', rendered)
        self.assertEqual(amount_html("$90,581.58"), "$90,581.58")
        self.assertEqual(amount_html("A & B < $2.4M"), "A &amp; B &lt; $2.4M")

    def test_currency_across_formats(self):
        from scripts.briefing import amount_text, money

        self.assertEqual(money(70768.985), "$70,768.99")
        self.assertEqual(money(-900000), "−$900,000.00")
        self.assertEqual(amount_text(money(1005000)), "$1.01M")

        payroll = chart("earnings", "payroll")
        self.assertTrue(payroll["options"]["currency"])
        self.assertEqual(payroll["series"][0]["data"][0], 1551892383.46)
        self.assertEqual(
            amount_text("$1,551,892,383.46 and −$1,000,000.00"), "$1.55B and −$1.00M"
        )
        self.assertEqual(
            amount_text("$999,999.99 and $183,319,196.79"), "$999,999.99 and $183.32M"
        )
        self.assertIn(
            "$1.55B",
            (ROOT / "employee-earnings/boston-earnings-summary.md").read_text(),
        )

    def test_all_currency_charts_use_dollars(self):
        expected = {
            "earnings": {"payroll", "mix", "median", "largest", "overtimeTrend"},
            "fire": {"cLoss", "cCumLoss"},
            "building-permits": {"values", "certs", "valuation_2025"},
            "public-works": {"cFines"},
        }
        for slug, keys in expected.items():
            for key in keys:
                with self.subTest(slug=slug, key=key):
                    spec = chart(slug, key)
                    self.assertTrue(spec["options"]["currency"])
                    largest = max(max(s["data"]) for s in spec["series"])
                    self.assertGreater(largest, 10000 if key == "median" else 1_000_000)

    def test_no_unshortened_millions_in_published_text(self):
        from scripts.briefing import LARGE_DOLLARS

        summaries = list(ROOT.glob("*/boston-*-summary.md"))
        pages = list((ROOT / "docs").glob("*/index.html"))
        self.assertEqual(len(summaries), 8)
        self.assertEqual(len(pages), 9)
        self.assertIn(ROOT / "docs/quality/index.html", pages)
        for path in [*summaries, *pages, ROOT / "README.md", ROOT / "docs/index.html"]:
            with self.subTest(path=path):
                text = path.read_text()
                if path.suffix == ".html":
                    text = re.sub(r"<[^>]+>", "", text)
                self.assertIsNone(LARGE_DOLLARS.search(text))
                for label in re.findall(
                    r"\$[\d,.]+(?:[MB]\b| (?:million|billion)\b)", text
                ):
                    self.assertRegex(label, r"^\$[\d,]+\.\d{2}[MB]$")

    def test_dashboard_is_reachable_from_every_analysis(self):
        from scripts.briefing import NAV

        docs = ROOT / "docs"
        self.assertIn('href="quality/"', (docs / "index.html").read_text())
        for slug in NAV:
            if slug and slug != "quality":
                with self.subTest(slug=slug):
                    page = (docs / slug / "index.html").read_text()
                    self.assertEqual(page.count('href="../quality/"'), 1)

    def test_shared_dorchester_zip_group(self):
        expected = {"02121", "02122", "02124", "02125"}
        for project in ["building-permits", "public-works", "food-safety"]:
            with self.subTest(project=project):
                areas = runpy.run_path(str(ROOT / project / "common.py"))[
                    "ZIP_NEIGHBORHOOD"
                ]
                self.assertEqual(
                    {z for z, name in areas.items() if name == "Dorchester"}, expected
                )
        fire = runpy.run_path(str(ROOT / "fire-incidents/analyze_fire.py"))
        self.assertEqual(
            {
                z
                for z in fire["ZIP_NEIGHBORHOOD"]
                if fire["area_for_zip"](z) == "Dorchester"
            },
            expected,
        )
        pay = runpy.run_path(str(ROOT / "employee-earnings/analyze_earnings.py"))
        self.assertEqual(set(pay["ZIP_GROUPS"]["Dorchester"].split()), expected)

    def test_discovery_and_sources(self):
        sources = json.loads((ROOT / "sources.json").read_text())
        self.assertEqual(set(sources), set(PIPELINES))
        self.assertEqual(
            {p.parent.name for p in ROOT.glob("*/test*.py")}, set(PIPELINES)
        )
        self.assertEqual(len(sources), 8)
        self.assertEqual(len({f for files in sources.values() for f in files}), 50)
        all_sources = [s for files in sources.values() for s in files.values()]
        self.assertEqual(sum(s["raw_rows"] for s in all_sources), 7_552_195)
        self.assertEqual({s["downloaded"] for s in all_sources}, {"2026-12-16"})
        self.assertEqual(len({s["resource_id"] for s in all_sources}), 50)
        for files in sources.values():
            for source in files.values():
                self.assertGreater(source["raw_rows"], 0)
                self.assertRegex(source["resource_id"], r"^[a-f0-9-]{36}$")
                self.assertGreater(source["size"], 0)
                self.assertRegex(source["sha256"], r"^[0-9a-f]{64}$")

    def test_reporting_units_across_published_views(self):
        for relative in [
            "README.md",
            "docs/index.html",
            "docs/vision-zero/index.html",
            "vision-zero/boston-vision-zero-summary.md",
            "vision-zero/README.md",
            "docs/vision-zero/data.js",
            "vision-zero/canvases/boston-vision-zero.canvas.tsx",
        ]:
            with self.subTest(relative=relative):
                text = (ROOT / relative).read_text().lower()
                self.assertIn("fatal incident", text)
                self.assertNotRegex(text, r"\bdeaths?\b")
        for project, slug, phrases in [
            (
                "311-service-requests",
                "311",
                ("87.8% of eligible legacy requests opened in 2025", "3,905"),
            ),
            ("food-safety", "food-safety", ("38.2%", "41.1%", "24.9%")),
            (
                "vision-zero",
                "vision-zero",
                (
                    "10 of 13 fatal incidents",
                    "132 dispatch records",
                    "ramps and intersections",
                ),
            ),
            ("employee-earnings", "earnings", ("−$394.64", "$3,490.09")),
        ]:
            (summary,) = (ROOT / project).glob("boston-*-summary.md")
            for path in [summary, ROOT / "docs" / slug / "index.html"]:
                with self.subTest(path=path):
                    contents = path.read_text().lower()
                    for phrase in phrases:
                        self.assertIn(
                            phrase.lower(), contents, f"Missing {phrase} in {path}"
                        )

    def test_charts_use_correct_years_and_units(self):
        for slug, key, year, total in [
            ("earnings", "rowCounts", 2025, 25397),
            ("fire", "cVol", 2024, 59890),
            ("crime", "cVol", 2025, 81225),
            ("311", "cVolume", 2025, 276093),
            ("building-permits", "permits", 2025, 36780),
            ("building-permits", "appealCounts", 2025, 783),
            ("vision-zero", "fatalIncidents", 2025, 13),
            ("public-works", "cVolume", 2025, 63226),
        ]:
            with self.subTest(slug=slug):
                spec = chart(slug, key)
                self.assertEqual(spec["labels"][-1], year)
                self.assertEqual(spec["series"][0]["data"][-1], total)
        self.assertEqual(
            chart("building-permits", "appealCounts")["series"][1]["data"][-1], 924
        )
        self.assertEqual(
            chart("311", "cOutcomes")["series"][0]["data"],
            [164588, 22956, 18327, 70222],
        )
        self.assertEqual(chart("vision-zero", "hour")["series"][0]["data"][17], 210)
        food = json.loads((ROOT / "food-safety/outputs/food_stats.json").read_text())[
            "y2025"
        ]
        self.assertEqual(
            (food["n"], food["fails"], food["fail_rate"]), (12022, 5001, 41.6)
        )

    def test_311_neighborhood_ranking_retains_all_named_areas(self):
        project = ROOT / "311-service-requests"
        service = json.loads((project / "outputs/311_briefing_stats.json").read_text())
        counts = {r["label"]: r["value"] for r in service["neighborhoods_2025"]}
        missing = service["y2025"]["n"] - sum(counts.values())
        self.assertEqual((missing, counts.pop("Boston")), (1875, 12442))
        self.assertEqual(len(counts), 22)
        ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        self.assertEqual(sum(n for _, n in ranked[10:]), 60466)
        for page in [project / "boston-311-summary.md", ROOT / "docs/311/index.html"]:
            text = page.read_text()
            for phrase in ["22 neighborhood", "60,466", "12,442", "1,875"]:
                self.assertIn(phrase, text)
            for name, count in ranked:
                row = (
                    f"| {name} | {count:,} |"
                    if page.suffix == ".md"
                    else f"<td>{name}</td><td>{count:,}</td>"
                )
                self.assertEqual(text.count(row), 1)

    def test_ranking_summary_only_folds_rows_after_ten(self):
        from scripts.briefing import Briefing

        b = Briefing(ROOT, "test", "Example", "Example")
        for n in (5, 10, 11, 85):
            b.table(
                ["Group", "Count"],
                ((f"Item {i}", n - i) for i in range(n)),
                ranked=True,
            )
            preview, _, extra = b.md[-1].partition("<details>")
            self.assertEqual(preview.count("| Item "), min(n, 10))
            self.assertEqual(extra.count("| Item "), max(0, n - 10))
            if n > 10:
                self.assertIn("| Group | Count |", extra)
                self.assertIn("| Item 10 |", extra)
                self.assertTrue(extra.endswith("</details>"))
            else:
                self.assertNotIn("<details>", b.md[-1])
        b.table(["Year"], [(year,) for year in range(2012, 2026)])
        self.assertNotIn("<details>", b.md[-1])
        self.assertIn("| 2025 |", b.md[-1])

    def test_expandable_charts_include_the_full_table_series(self):
        earnings = json.loads(
            (ROOT / "employee-earnings/outputs/earnings_stats.json").read_text()
        )
        works = json.loads((ROOT / "public-works/outputs/pw_stats.json").read_text())
        for slug, key, source, label, value in [
            ("earnings", "largest", earnings["departments"], "d", "gross"),
            (
                "public-works",
                "cWzCat",
                works["workzones"]["categories"],
                "label",
                "value",
            ),
            (
                "public-works",
                "cWzNb",
                works["workzones"]["neighborhoods"],
                "label",
                "value",
            ),
        ]:
            with self.subTest(key=key):
                spec = chart(slug, key)
                self.assertGreater(len(source), 10)
                self.assertEqual(spec["labels"], [r[label] for r in source])
                self.assertEqual(spec["series"][0]["data"], [r[value] for r in source])

    def test_public_works_reuses_311_totals(self):
        service = json.loads(
            (ROOT / "311-service-requests/outputs/311_briefing_stats.json").read_text()
        )
        works = json.loads((ROOT / "public-works/outputs/pw_stats.json").read_text())
        self.assertEqual(service["overlap_311"], works["overlap_311"])
        self.assertEqual(works["overlap_311"]["y2025_snow_family"], 7297)
        self.assertEqual(sum(service["hour_2025"]), service["y2025"]["n"])

    def test_all_generated_views_are_current(self):
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/rebuild.py"),
                "--publish-only",
                "--check",
            ],
            check=True,
        )
