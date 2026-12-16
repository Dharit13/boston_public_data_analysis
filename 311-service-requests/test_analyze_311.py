import unittest

from analyze_311 import briefing_from_rows, family_of, unify_legacy, unify_new


def legacy(n, status="Closed", flag="ONTIME", target="2025-05-02 10:00:00", close="2025-05-02 10:00:00"):
    return unify_legacy({
        "case_enquiry_id": str(n), "open_dt": "2025-05-01 08:00:00",
        "sla_target_dt": target, "closed_dt": close, "case_status": status,
        "on_time": flag, "police_district": "D4", "type": "Unshoveled Sidewalk",
    })


class ServiceTests(unittest.TestCase):
    def test_closed_with_target_uses_times_and_keeps_unscored_and_open_separate(self):
        rows = [legacy(1), legacy(2, flag="OVERDUE", close="2025-05-02 10:00:00.050"),
                legacy(3, target=""), legacy(4, "Open", "OVERDUE", close=""),
                legacy(5, "Open", "ONTIME", close="")]
        stats = briefing_from_rows(rows, {})
        sla = stats["on_time_2025"]
        self.assertEqual((sla["ontime"], sla["overdue"], sla["eligible"]), (1, 1, 2))
        self.assertEqual((sla["closed_no_target"], sla["open"], sla["open_overdue"]), (1, 2, 1))
        self.assertEqual(sla["ontime_pct"], 50.0)
        self.assertEqual(sla["flag_disagreements"], 0)
        district = stats["district_profile_2025"][0]
        self.assertEqual((district["eligible"], district["overdue_pct"]), (2, 50.0))
        self.assertEqual(stats["y2025"]["n"], 5)

    def test_empty_denominator_and_source_flag_disagreement(self):
        stats = briefing_from_rows([legacy(1, "Open", "OVERDUE", close="")], {})
        self.assertIsNone(stats["on_time_2025"]["ontime_pct"])
        self.assertIsNone(stats["district_profile_2025"][0]["overdue_pct"])
        stats = briefing_from_rows([legacy(1, flag="OVERDUE")], {})
        self.assertEqual(stats["on_time_2025"]["flag_disagreements"], 1)
        self.assertEqual(stats["on_time_2025"]["ontime"], 1)

    def test_convert_offset_before_year_and_preserve_legacy_wall_time(self):
        row = unify_new({"case_id": "BCS-1", "open_date": "2026-01-01 03:59:00+00"})
        self.assertEqual((row["year"], row["month"], row["hour"]), (2025, 12, 22))
        self.assertEqual(legacy(1)["hour"], 8)
        self.assertEqual(unify_new({"case_id": "BCS-2", "open_date": "2026-08-30 00:26:07+00"})["dt"][:13],
                         "2026-08-29T20")

    def test_exact_service_mapping(self):
        self.assertEqual(family_of("Public Works", "Unshoveled Sidewalk"), "Snow")
        self.assertEqual(family_of("Public Works", "Sidewalk Repair"), "Road defects")
        self.assertNotEqual(family_of("Fire Department", "Fire Hydrant"), "Fire / CO")
        self.assertEqual(family_of("Park", "Parking Enforcement"), "Parking / vehicles")
        self.assertEqual(family_of("Street", "Unknown service"), "Other")
        self.assertEqual(family_of("", "Pruning Request"), "Parks / trees")

    def test_saved_release_cohorts_and_families_reconcile(self):
        import json
        from pathlib import Path
        data = json.loads((Path(__file__).parent / "outputs/311_briefing_stats.json").read_text())
        sla = data["on_time_2025"]
        self.assertEqual(sla["eligible"] + sla["closed_no_target"] + sla["open"], data["y2025"]["n"])
        for i, row in enumerate(data["by_year"][:10]):
            self.assertEqual(sum(s["data"][i] for s in data["stacked"]["series"]), row["legacy"])
        self.assertEqual(data["date_span"]["max"], "2026-08-29")
        self.assertEqual(data["transition"]["new_before_october_2025"], 957)
        self.assertEqual(sla["eligible"], 187515)
        self.assertEqual(sla["overdue"], 22936)
        self.assertEqual(sla["flag_disagreements"], 0)
        self.assertEqual(data["overlap_311"]["y2025_snow_family"], 7297)
