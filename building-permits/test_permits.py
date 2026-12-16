from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from analyze_permits import load_zba, load_permits, briefing_from_rows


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
        data = briefing_from_rows(rows, [], qa)
        self.assertEqual(data["y2026_ytd"]["per_day"], 0.5)
        self.assertEqual(data["y2026_ytd"]["without_certificates"], 75)

    def test_release(self):
        d = json.loads(
            (Path(__file__).parent / "outputs/permits_stats.json").read_text()
        )
        self.assertEqual([d[k]["n"] for k in ("zba_2019", "zba_2025")], [1094, 783])
        self.assertEqual(d["zba_2025"]["tracker_rows"], 906)
        self.assertEqual(d["zba_2025"]["missing_parent"], 31)
        self.assertEqual(d["zba_2019"]["missing_parent"], 4)
        self.assertEqual(d["quality"]["zba_kept"], 16392)
        self.assertEqual(d["quality"]["zba_appeals"], 11695)
        self.assertEqual(d["quality"]["permit_duplicates"], 13)
        self.assertEqual(d["quality"]["negative_valuations"], 5)
        self.assertEqual(d["y2025"]["n"], 36801)
        self.assertAlmostEqual(d["y2025"]["valuation"], 12463006183.74)
        self.assertAlmostEqual(d["y2025"]["without_certificates"], 5667713366.43)
        self.assertEqual(d["vs_2019"]["without_certificates_pct"], -24.2)
