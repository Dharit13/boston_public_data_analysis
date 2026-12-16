"""Protect the selected-service comparison independently of the legacy series."""

import json
import unittest
from pathlib import Path

from analyze_311 import briefing_from_rows, unify_legacy, unify_new
from consolidated import Consolidation, SERVICES

HERE = Path(__file__).resolve().parent


def legacy(n, stamp, label="Parking Enforcement", note=""):
    return unify_legacy({"case_enquiry_id": f"{n:012d}", "open_dt": stamp, "type": label,
                         "closure_reason": note})


def new(n, stamp, label="Illegal Parking", note=""):
    return unify_new({"case_id": f"BCS-{n:08d}", "open_date": stamp, "service_name": label,
                      "closure_comments": note})


class ConsolidationTests(unittest.TestCase):
    def test_local_midnight_and_exact_labels_control_selection(self):
        rows = [
            legacy(1, "2026-10-13 23:59:59", "  Parking   ENFORCEMENT "),
            legacy(2, "2026-10-14 00:00"),
            new(1, "2026-10-14 03:59:59+00"),
            new(2, "2026-10-14 04:00:00+00"),
            new(3, "2026-10-15", "Illegal Parking Complaint"),
            new(4, "2026-12-01"),
        ]
        d = briefing_from_rows(rows, {})
        p = d["combined"]["periods"][1]
        self.assertEqual((p["input"], p["unmapped"], p["new_before"], p["legacy_after"]), (5, 1, 1, 1))
        self.assertEqual((p["legacy"], p["new"], p["total"], p["monthly"][9]), (1, 1, 2, 2))
        self.assertEqual(d["combined"]["audit"]["service_days_in_both"], 2)
        self.assertEqual((d["y2026_ytd"]["n"], d["new_system_2026"]["n"]), (2, 4))

    def test_links_are_bidirectional_and_do_not_remove_a_case_twice(self):
        rows = [
            legacy(1, "2026-10-12", note="See bcs-00000003 and BCS-00000004"),
            legacy(2, "2026-10-11", note="See BCS-00000003"),
            new(3, "2026-10-16", note="000000000001 and 000000000002"),
            new(4, "2026-10-17", label="Unmatched"),
            new(5, "2026-10-16", note="000000000009"),
            new(6, "2026-10-16", note="000000000001"),
        ]
        d = briefing_from_rows(rows, {})["combined"]
        self.assertEqual(d, briefing_from_rows(reversed(rows), {})["combined"])
        audit = d["audit"]
        self.assertEqual((audit["linked_pairs"], audit["both_selected_links"],
                          audit["unresolved_references"]), (4, 3, 1))
        p = d["periods"][1]
        self.assertEqual((p["legacy"], p["new"], p["linked"], p["unmapped"]), (2, 1, 2, 1))
        self.assertNotIn("BCS-", json.dumps(d))

    def test_exact_time_tie_keeps_legacy_only_for_a_linked_pair(self):
        d = briefing_from_rows([
            legacy(7, "2026-08-03 08:00", note="BCS-00000008"),
            new(8, "2026-08-03 12:00+00", "Pothole"),
            new(9, "2026-08-03 12:00+00", "Pothole"),
        ], {})["combined"]["periods"][1]
        self.assertEqual((d["legacy"], d["new"], d["linked"]), (1, 1, 1))

    def test_missing_required_feed_day_blocks_release(self):
        with self.assertRaisesRegex(ValueError, "Missing legacy 311 coverage on 2025-01-01"):
            Consolidation().check_coverage()

    def test_month_service_and_origin_totals_match_source_recount(self):
        # Independent SQL grouping by local opening date, service and referenced case IDs.
        d = json.loads((HERE / "outputs/311_briefing_stats.json").read_text())["combined"]
        self.assertEqual(d["audit"], {"linked_pairs": 1886, "both_selected_links": 9,
                                     "unresolved_references": 381, "service_days_in_both": 14})
        self.assertEqual(len(d["services"]), len(SERVICES))
        self.assertEqual([r["counts"] for r in d["services"]], [
            [3553, 4251], [357, 638], [10730, 11131], [9151, 10438], [11196, 8970],
            [56427, 61999], [4326, 5395], [69, 114], [2217, 2705], [1803, 2440],
        ])
        a, b = d["periods"]
        self.assertEqual(a["monthly"], [7881, 8066, 9747, 9802, 9712, 9430, 8991, 9132, 10341, 8791, 7936])
        self.assertEqual(b["monthly"], [8637, 8936, 11687, 9454, 9549, 9436, 9078, 10554, 11112, 10451, 9187])
        for i, (p, expected) in enumerate([
            (a, (262561, 162713, 19, 0, 0, 99109, 720, 99829)),
            (b, (287969, 179766, 107, 7, 8, 82519, 25562, 108081)),
        ]):
            keys = ("input", "unmapped", "legacy_after", "new_before", "linked", "legacy", "new", "total")
            self.assertEqual(tuple(p[k] for k in keys), expected)
            self.assertEqual(sum(p[k] for k in keys[1:-1]), p["input"])
            self.assertEqual(p["legacy"] + p["new"], p["total"])
            self.assertEqual(sum(p["monthly"]), p["total"])
            self.assertEqual(sum(s["counts"][i] for s in d["services"]), p["total"])

    def test_published_comparison_matches_chart_and_discloses_limitations(self):
        root = HERE.parent / "docs/311"
        js = (root / "data.js").read_text()
        chart = json.loads(js.split(" = ", 1)[1].strip().removesuffix(";"))["cCombined"]
        d = json.loads((HERE / "outputs/311_briefing_stats.json").read_text())["combined"]
        self.assertEqual([(s["label"], s["data"]) for s in chart["series"]],
                         [(str(p["year"]), p["monthly"]) for p in d["periods"]])
        self.assertEqual((chart["labels"][0], chart["labels"][-1]), ("Jan", "Nov"))
        page = (root / "index.html").read_text()
        self.assertIn('href="#tab=combined"', page)
        for text in (page, (HERE / "boston-311-summary.md").read_text()):
            for item in ("99,829", "108,089", "108,081", "October 21, 2025", "October 22",
                         "8 distinct later cases", "referral"):
                self.assertIn(item, text)
