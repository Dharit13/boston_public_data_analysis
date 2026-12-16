from __future__ import annotations

import unittest
from pathlib import Path

from audit_pw_dump import audit_citations, audit_workzones, citation_identity

FIX = Path(__file__).parent / "fixtures"


class CitationAuditTests(unittest.TestCase):
    def test_identity_prefers_ticket(self):
        self.assertEqual(citation_identity({"ticket_no": "T1", "case_no": "CE1"}), "T1")
        self.assertEqual(citation_identity({"ticket_no": "", "case_no": "CE6"}), "CE6")

    def test_raw_exceeds_tickets_and_void_split(self):
        audit = audit_citations(FIX / "pw_citations_sample.csv")
        self.assertEqual(audit["raw_rows"], 8)
        self.assertEqual(audit["unique_tickets"], 6)
        self.assertGreater(audit["raw_rows"], audit["unique_tickets"])
        self.assertEqual(audit["multi_code_tickets"], 1)
        self.assertEqual(audit["exact_dup_rows"], 1)
        self.assertEqual(audit["void_tickets"], 1)
        self.assertEqual(audit["null_ticket_rows"], 1)


class WorkzoneAuditTests(unittest.TestCase):
    def test_permit_collapse_and_category_normalize(self):
        audit = audit_workzones(FIX / "pw_workzones_sample.csv")
        self.assertEqual(audit["raw_rows"], 4)
        self.assertEqual(audit["unique_permits"], 3)
        self.assertIn("NEW CONDUIT AND/OR MAIN", audit["categories"])


class CodeTableTests(unittest.TestCase):
    def test_fixture_codes_cover_and_trash_not_snow(self):
        from build_pw_code_table import build_table, family_for_code
        table = build_table(FIX / "pw_citations_sample.csv")
        codes = {row["code"] for row in table}
        self.assertEqual(codes, {"27b", "24", "1", "17a", "3"})
        self.assertEqual(family_for_code("1", "Improper storage trash: res", table), "Trash storage and overflow")
        self.assertEqual(family_for_code("17a", "Failure clear sidewalk - snow", table), "Sidewalk snow clearance")
        self.assertNotEqual(family_for_code("1", "Improper storage trash: res", table), "Sidewalk snow clearance")

    def test_each_reviewed_code_has_one_family_and_new_codes_are_visible(self):
        import json
        from build_pw_code_table import CODE_FAMILY, FAMILY_CODES, family_for_code

        table = json.loads((FIX.parent / "pw_code_table.json").read_text())
        codes = [c for group in FAMILY_CODES.values() for c in group.split()]
        self.assertEqual(len(codes), len(set(codes)))
        self.assertEqual(CODE_FAMILY, {row["code"]: row["family"] for row in table})
        self.assertEqual(family_for_code("34", "Littering", table), "Littering")
        self.assertEqual(family_for_code("6", "Disposal med waste", table), "Medical waste disposal")
        self.assertEqual(family_for_code("unknown", "Illegal dumping", table), "Other")


if __name__ == "__main__":
    unittest.main()
