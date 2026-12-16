from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from analyze_permits import load_zba, load_permits, briefing_from_rows, occupancy_group


class PermitsTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.src = Path(temp.name) / "sample.csv"

    def test_distinguishes_appeals_from_parent_links(self):
        self.src.write_text(
            "boa_apno,parent_apno,submitted_date,received_date,decision\nA,P1,,2025-02-03,AppProv\nA,P2,,2025-02-03,AppProv\nB,P3,2025-01-02,,Denied\n"
        )
        rows, qa = load_zba(self.src)
        self.assertEqual(len(rows), 2)
        data = briefing_from_rows([], rows, qa)
        self.assertEqual(
            data["zba_by_year"],
            [{"year": 2025, "n": 2, "tracker_rows": 3, "missing_parent": 0}],
        )
        self.assertEqual(sum(r["value"] for r in data["zba_decisions"]), 2)

    def test_conflicting_decisions_require_review(self):
        self.src.write_text(
            "boa_apno,submitted_date,decision\nA,2025-01-01,Denied\nA,2025-01-01,Approved\n"
        )
        with self.assertRaises(ValueError):
            load_zba(self.src)

    def test_permit_calendar_uses_boston_time_and_preserves_date_only_fields(self):
        self.src.write_text(
            "permitnumber,issued_date\n"
            "A,2026-01-01 04:59:59+00\n"
            "B,2026-01-01T05:00:00\n"
            "C,2025-07-01T04:00:00Z\n"
            "D,2025-07-01T00:00:00-04:00\n"
            "E,2025-01-01\n"
        )
        permits, _ = load_permits(self.src)
        self.assertEqual(
            [p["issued"] for p in permits],
            ["2025-12-31T23:59:59", "2026-01-01T00:00:00",
             "2025-07-01T00:00:00", "2025-07-01T00:00:00", "2025-01-01T00:00:00"],
        )
        self.assertEqual((permits[0]["year"], permits[0]["month"], permits[0]["hour"]),
                         (2025, 12, 23))

    def test_permit_ids_and_partial_year(self):
        self.src.write_text(
            "permitnumber,issued_date,declared_valuation,permittypedescr\nX,2026-01-02,75,Building\nX,2026-01-02,75,Building\nY,2026-01-04,50,Certificate of Occupancy\n"
        )
        rows, qa = load_permits(self.src)
        self.assertEqual(len(rows), 2)
        self.assertEqual(qa["repeated_permit_ids"], 1)
        self.assertEqual(qa["permit_duplicates"], 1)
        data = briefing_from_rows(rows, [], qa)
        self.assertEqual(data["y2026_ytd"]["per_day"], 0.5)
        self.assertEqual(data["y2026_ytd"]["without_certificates"], 75)

    def test_repeated_values_are_a_scenario_after_permit_deduplication(self):
        self.src.write_text(
            "permitnumber,issued_date,declared_valuation,permittypedescr,property_id\n"
            "A,2025-01-01,10.01,Certificate of Occupancy,1\n"
            "A,2025-01-01,10.01,Certificate of Occupancy,1\n"
            "B,2025-02-02,10.01,Certificate of Occupancy,1\n"
            "C,2025-01-03,10.01,Certificate of Occupancy,1\n"
            "D,2025-01-04,10.01,Certificate of Occupancy,2\n"
            "E,2025-01-05,10.02,Certificate of Occupancy,1\n"
            "F,2025-01-06,10.01,Certificate of Occupancy,\n"
            "G,2025-01-07,10.01,Certificate of Occupancy,\n"
            "H,2025-01-08,10.01,Building,1\n"
            "I,2024-01-08,10.01,Certificate of Occupancy,1\n"
            "J,2025-01-09,0,Certificate of Occupancy,1\n"
            "K,2025-01-10,0,Certificate of Occupancy,1\n"
        )
        rows, qa = load_permits(self.src)
        stats = briefing_from_rows(rows, [], qa)
        check = qa["certificate_sensitivity_2025"]
        self.assertEqual((check["groups"], check["certificates"]), (1, 3))
        self.assertEqual(check["difference"], 20.02)
        self.assertEqual(check["scenario_total"], 60.07)
        self.assertEqual(check["examples"], [{"ids": ["A", "B", "C"], "amount": 10.01}])
        self.assertEqual(stats["y2025"]["valuation"], 80.09)
        self.assertEqual(stats["y2025"]["n"], 10)

    def test_flagged_permit_uses_its_own_year_and_exact_cents(self):
        self.src.write_text(
            "permitnumber,issued_date,declared_valuation,permittypedescr\n"
            "X,2022-01-02,1000000000,Electrical Permit\n"
            "Y,2022-02-01,500000.31,Certificate of Occupancy\n"
            "Z,2022-02-03,-0.02,Amendment\n"
            "A,2023-02-01,1750.61,Electrical Permit\n"
        )
        _, qa = load_permits(self.src)
        large, negative = qa["review_values"]
        self.assertEqual(large["year_total"], 1000500000.29)
        self.assertEqual(large["year_excluding"], 500000.29)
        self.assertEqual(negative["year_excluding"], 1000500000.31)

    def test_rankings_keep_all_labels_even_when_the_trend_groups_minor_types(self):
        labels = [f"Group {i:02d}" for i in range(16)]
        self.src.write_text(
            "permitnumber,issued_date,permittypedescr\n"
            + "".join(f"{i},2025-01-02,{label}\n" for i, label in enumerate(reversed(labels)))
        )
        permits, qa = load_permits(self.src)
        for permit in permits:
            permit["neighborhood"] = permit["type"]
        appeals = [
            dict(year=2025, tracker_rows=1, missing_parent=0, decision="", zoning_district=label)
            for label in reversed(labels)
        ]
        data = briefing_from_rows(permits, appeals, qa)
        self.assertEqual([s["name"] for s in data["stacked"]["series"]], labels[:8])
        for key in ("types_2025", "neighborhoods_2025", "zba_districts_2025"):
            self.assertEqual(data[key], [{"label": label, "value": 1} for label in labels])

    def test_full_rankings_reconcile_to_named_permits_and_appeals(self):
        d = json.loads(
            (Path(__file__).parent / "outputs/permits_stats.json").read_text()
        )
        for key, size, total in [
            ("types_2025", 13, 36780),
            ("neighborhoods_2025", 24, 36780 - 179),
            ("zba_districts_2025", 28, 783 - 3),
        ]:
            with self.subTest(key=key):
                rows = d[key]
                self.assertEqual(len(rows), size)
                self.assertEqual(len({r["label"] for r in rows}), size)
                self.assertEqual(sum(r["value"] for r in rows), total)
                self.assertEqual(rows, sorted(rows, key=lambda r: (-r["value"], r["label"])))
        self.assertEqual(d["types_2025"][-1], {"label": "Foundation Permit", "value": 23})
        self.assertEqual(d["neighborhoods_2025"][12], {"label": "Mattapan", "value": 1217})
        self.assertEqual(d["zba_districts_2025"][8:10], [
            {"label": "South End Neighborhood", "value": 43},
            {"label": "Boston Proper", "value": 34},
        ])

    def test_release(self):
        d = json.loads(
            (Path(__file__).parent / "outputs/permits_stats.json").read_text()
        )
        self.assertEqual([d[k]["n"] for k in ("zba_2019", "zba_2025")], [1094, 783])
        self.assertEqual(d["zba_2025"]["tracker_rows"], 924)
        self.assertEqual(d["zba_2025"]["missing_parent"], 31)
        self.assertEqual(d["zba_2019"]["missing_parent"], 4)
        self.assertEqual(d["quality"]["zba_kept"], 16651)
        self.assertEqual(d["quality"]["zba_appeals"], 11855)
        self.assertEqual(d["quality"]["permit_duplicates"], 13)
        self.assertEqual(d["quality"]["repeated_permit_ids"], 10)
        self.assertEqual(d["quality"]["negative_valuations"], 5)
        scenario = d["quality"]["certificate_sensitivity_2025"]
        self.assertEqual((scenario["groups"], scenario["certificates"]), (51, 102))
        self.assertEqual(scenario["difference"], 552909478)
        self.assertEqual(scenario["scenario_total"], 11914695580.80)
        flagged = {r["id"]: r for r in d["quality"]["review_values"]}
        self.assertEqual(flagged["PL1407060"]["year_excluding"], 14531970703.86)
        self.assertEqual(flagged["PL1407060"]["year_total"], 16631970703.86)
        self.assertEqual(d["y2025"]["n"], 36780)
        areas = {row["label"]: row["value"] for row in d["neighborhoods_2025"]}
        self.assertEqual(areas["Dorchester"], 5740)
        self.assertAlmostEqual(d["y2025"]["valuation"], 12467605058.80)
        self.assertAlmostEqual(d["y2025"]["without_certificates"], 5673425949.15)
        self.assertEqual(d["vs_2019"]["without_certificates_pct"], -24.2)

        self.assertEqual(d["quality"]["permit_raw"], 672631)
        self.assertEqual(d["quality"]["permit_kept"], 672618)
        self.assertEqual(d["quality"]["permit_max"], "2026-12-16")
        self.assertEqual(d["quality"]["zba_max"], "2026-12-15")
        self.assertEqual(d["y2026_ytd"]["n"], 35347)
        self.assertEqual(d["zba_2026_ytd"]["n"], 572)
        self.assertEqual(d["zba_2019"]["tracker_rows"], 1620)
        self.assertEqual(d["y2019"]["n"], 45284)
        self.assertEqual(d["y2019"]["valuation"], 11090712205.67)
        self.assertEqual(d["y2025"]["certificates"], 6794179109.65)
        self.assertEqual(d["vs_2019"]["permits_pct"], -18.8)
        self.assertEqual(d["vs_2019"]["valuation_pct"], 12.4)
        self.assertEqual(sum(r["value"] for r in d["occupancy_2025"]), d["y2025"]["n"])
        self.assertEqual(
            sum(r["value"] for r in d["zba_decisions"]), d["quality"]["zba_appeals"]
        )
        self.assertEqual(
            sum(r["tracker_rows"] for r in d["zba_by_year"]), d["quality"]["zba_kept"]
        )
        self.assertEqual(
            sum(r["n"] for r in d["zba_by_year"]), d["quality"]["zba_appeals"]
        )
        self.assertEqual(
            {r["label"]: r["value"] for r in d["occupancy_2025"]}["Unreported"], 12
        )

    def test_unreported_occupancy_is_distinct_from_other(self):
        self.assertEqual(occupancy_group(""), "Unreported")
        self.assertEqual(occupancy_group("Other"), "Other")
        self.assertEqual(occupancy_group("Comm"), "Commercial")
        self.assertEqual(occupancy_group("Communication"), "Unmapped")

    def test_money_charts_retain_unscaled_dollars_and_cents(self):
        here = Path(__file__).resolve().parent
        stats = json.loads((here / "outputs/permits_stats.json").read_text())
        js = (here.parent / "docs/building-permits/data.js").read_text()
        charts = json.loads(js.partition(" = ")[2].strip().rstrip(";"))
        by_year = [r for r in stats["by_year"] if r["year"] in stats["years"]]
        for name in ("values", "certs", "valuation_2025"):
            self.assertTrue(charts[name]["options"].get("currency"), name)
        self.assertFalse(charts["permits"]["options"].get("currency"))
        self.assertEqual(charts["values"]["labels"], stats["years"])
        self.assertEqual(
            charts["values"]["series"][0]["data"], [r["valuation"] for r in by_year]
        )
        self.assertEqual(
            charts["values"]["series"][1]["data"],
            [r["without_certificates"] for r in by_year],
        )
        self.assertEqual(
            charts["certs"]["series"][0]["data"], [r["certificates"] for r in by_year]
        )
        self.assertEqual(
            charts["certs"]["series"][1]["data"],
            [r["without_certificates"] for r in by_year],
        )
        self.assertEqual(
            charts["valuation_2025"]["series"][0]["data"],
            [r["value"] for r in stats["valuation_2025"]],
        )
        self.assertEqual(
            charts["valuation_2025"]["labels"],
            [r["label"] for r in stats["valuation_2025"]],
        )

    def test_compact_labels_and_raw_dollars_match(self):
        here = Path(__file__).resolve().parent
        page = (here.parent / "docs/building-permits/index.html").read_text()
        summary = (here / "boston-building-permits-summary.md").read_text()
        for exact, short in [
            ("12,467,605,058.80", "$12.47B"),
            ("53,411,006.70", "$53.41M"),
            ("87,800,000.00", "$87.80M"),
            ("552,909,478.00", "$552.91M"),
            ("14,531,970,703.86", "$14.53B"),
            ("13,594,225,072.64", "$13.59B"),
        ]:
            self.assertIn(f'title="${exact}">{short}</data>', page)
            self.assertIn(short, summary)
            self.assertNotIn(f"${exact}", summary)
        for text in (page, summary):
            for label in ("33.5%", "12.6%", "7.4%", "4.4%", "COO1723512", "COO1746817"):
                self.assertIn(label, text)
            self.assertIn("−0.0004%", text)
            self.assertNotIn("−0.000%", text)
        self.assertNotIn("billions of dollars", page)
        self.assertNotIn("millions of dollars", page)

    def test_precise_cent_split_for_occupancy_certificates(self):
        self.src.write_text(
            "permitnumber,issued_date,declared_valuation,permittypedescr\n"
            "A,2025-01-01,0.10,Electrical Permit\n"
            "B,2025-01-02,0.20,Certificate of Occupancy\n"
        )
        rows, qa = load_permits(self.src)
        stats = briefing_from_rows(rows, [], qa)
        annual = next(r for r in stats["by_year"] if r["year"] == 2025)
        self.assertEqual(annual["valuation"], 0.30)
        self.assertEqual(annual["certificates"], 0.20)
        self.assertEqual(annual["without_certificates"], 0.10)

    def test_conflicting_duplicate_permits_are_not_summed(self):
        self.src.write_text(
            "permitnumber,issued_date,declared_valuation\nA,2025-03-02,100\nA,2025-03-02,200\n"
        )
        with self.assertRaisesRegex(ValueError, "Conflicting permit"):
            load_permits(self.src)
