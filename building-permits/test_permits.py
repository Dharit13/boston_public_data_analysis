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

    def test_release(self):
        d = json.loads(
            (Path(__file__).parent / "outputs/permits_stats.json").read_text()
        )
        self.assertEqual([d[k]["n"] for k in ("zba_2019", "zba_2025")], [1094, 783])
        self.assertEqual(d["zba_2025"]["tracker_rows"], 923)
        self.assertEqual(d["zba_2025"]["missing_parent"], 31)
        self.assertEqual(d["zba_2019"]["missing_parent"], 4)
        self.assertEqual(d["quality"]["zba_kept"], 16643)
        self.assertEqual(d["quality"]["zba_appeals"], 11850)
        self.assertEqual(d["quality"]["permit_duplicates"], 13)
        self.assertEqual(d["quality"]["repeated_permit_ids"], 10)
        self.assertEqual(d["quality"]["negative_valuations"], 5)
        self.assertEqual(d["y2025"]["n"], 36774)
        self.assertAlmostEqual(d["y2025"]["valuation"], 12467275466.46)
        self.assertAlmostEqual(d["y2025"]["without_certificates"], 5673082649.15)
        self.assertEqual(d["vs_2019"]["without_certificates_pct"], -24.2)

        self.assertEqual(d["quality"]["permit_raw"], 672509)
        self.assertEqual(d["quality"]["permit_kept"], 672496)
        self.assertEqual(d["quality"]["permit_max"], "2026-12-15")
        self.assertEqual(d["quality"]["zba_max"], "2026-12-10")
        self.assertEqual(d["y2026_ytd"]["n"], 35230)
        self.assertEqual(d["zba_2026_ytd"]["n"], 567)
        self.assertEqual(d["zba_2019"]["tracker_rows"], 1620)
        self.assertEqual(d["y2019"]["n"], 45284)
        self.assertEqual(d["y2019"]["valuation"], 11090712205.67)
        self.assertEqual(d["y2025"]["certificates"], 6794192817.31)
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
            ("12,467,275,466.46", "$12.47B"),
            ("53,405,833.94", "$53.41M"),
            ("87,800,000.00", "$87.80M"),
            ("13,513,200,435.28", "$13.51B"),
        ]:
            self.assertIn(f'title="${exact}">{short}</data>', page)
            self.assertIn(short, summary)
            self.assertNotIn(f"${exact}", summary)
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
