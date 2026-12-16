import json
from pathlib import Path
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

    def test_later_closures_count_only_eligible_cases_in_boston_time(self):
        rows = [
            legacy(1, flag="OVERDUE", close="2026-01-01 04:00:00+00"),
            legacy(2, flag="OVERDUE", close="2026-01-01 05:00:00+00"),
            legacy(3, target="", close="2026-01-02 08:00:00"),
            legacy(4, "Open", "OVERDUE", close=""),
        ]
        sla = briefing_from_rows(rows, {})["on_time_2025"]
        self.assertEqual((sla["eligible"], sla["eligible_closed_later_year"]), (2, 1))

    def test_clock_sensitivity_respects_explicit_offsets_and_year_boundaries(self):
        rows = [
            unify_new({"case_id": "A", "open_date": "2026-04-01 02:00:00"}),
            unify_new({"case_id": "B", "open_date": "2026-04-01 02:00:00+00"}),
            unify_new({"case_id": "C", "open_date": "2026-01-01 03:00:00"}),
        ]
        sensitivity = briefing_from_rows(rows, {})["transition"]["new_2026_clock"]
        self.assertEqual(sensitivity, {"changed_dates": 2, "changed_months": 2, "changed_years": 1})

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
        # A DataStore dump can lose the +00 suffix present in the direct CSV.
        self.assertEqual(unify_new({"case_id": "BCS-1", "open_date": "2026-01-01 03:59:00.175622+00"})["dt"],
                         row["dt"])
        self.assertEqual(unify_new({"case_id": "BCS-1", "open_date": "2026-01-01T03:59:00"})["dt"], row["dt"])
        self.assertEqual(unify_new({"case_id": "BCS-1", "open_date": "2026-01-01T03:59:00-05:00"})["hour"], 3)
        self.assertEqual(unify_new({"case_id": "BCS-1", "open_date": "2026-01-01"})["year"], 2026)
        self.assertEqual(unify_new({"case_id": "BCS-2", "open_date": "2026-08-30 00:26:07+00"})["dt"][:13],
                         "2026-08-29T20")

    def test_exact_service_mapping(self):
        self.assertEqual(family_of("Public Works", "Unshoveled Sidewalk"), "Snow")
        self.assertEqual(family_of("Public Works", "Sidewalk Repair"), "Road defects")
        self.assertNotEqual(family_of("Fire Department", "Fire Hydrant"), "Fire / CO")
        self.assertEqual(family_of("Park", "Parking Enforcement"), "Parking / vehicles")
        self.assertEqual(family_of("Street", "Unknown service"), "Other")
        self.assertEqual(family_of("", "Pruning Request"), "Parks / trees")

    def test_partial_months_use_each_system_own_coverage(self):
        data = briefing_from_rows([
            unify_legacy({"case_enquiry_id": "A", "open_dt": "2026-01-03T15:12:00"}),
            unify_legacy({"case_enquiry_id": "B", "open_dt": "2026-03-01T02:00:00+00"}),
            unify_new({"case_id": "A", "open_date": "2026-03-01T13:15:00"}),
        ], {})
        self.assertEqual(data["y2026_ytd"]["last_day"], "2026-02-28")
        self.assertEqual(data["y2026_ytd"]["monthly"], [1, 1])
        self.assertEqual(data["new_system_2026"]["monthly"], [0, 0, 1])
        self.assertEqual(data["new_system_2026"]["first_day"], "2026-03-01")

    def test_new_system_labels(self):
        self.assertEqual(family_of("", "Illegal Parking"), "Parking / vehicles")
        self.assertEqual(family_of("", "Rat Activity"), "Animals")
        self.assertEqual(family_of("", "Traffic Signal Request"), "Lights / signs")
        self.assertEqual(family_of("", "Building Maintenance Violations"), "Housing / ISD")
        self.assertEqual(family_of("", "Construction Debris"), "Sanitation / streets")

    def test_all_services_and_locations_survive_ties_and_input_reordering(self):
        rows = [
            dict(legacy(i), type=f"Type {i:02d}", street=f"Street {i:02d}", neighborhood="North")
            for i in range(20)
        ]
        rows.extend([
            dict(legacy(20), type="Type 10", street="Street 10", neighborhood="South"),
            dict(legacy(21), type="Type 10", street="", neighborhood="North"),
        ])
        stats = briefing_from_rows(rows, {})
        reverse = briefing_from_rows(reversed(rows), {})
        for key in ("top_types_2025", "repeat_streets_2025"):
            self.assertEqual(stats[key], reverse[key])
        services = stats["top_types_2025"]
        self.assertEqual(len(services), 20)
        self.assertEqual(services[0], {"label": "Type 10", "value": 3})
        self.assertEqual(services[-1], {"label": "Type 19", "value": 1})
        locations = stats["repeat_streets_2025"]
        self.assertEqual(len(locations), 21)
        self.assertEqual(locations[10:12], [
            {"label": "Street 10 (North)", "value": 1},
            {"label": "Street 10 (South)", "value": 1},
        ])

    def test_legacy_rankings_reconcile_to_2025_source_counts(self):
        data = json.loads((Path(__file__).parent / "outputs/311_briefing_stats.json").read_text())
        services = data["top_types_2025"]
        self.assertEqual(len(services), 161)
        self.assertEqual(sum(r["value"] for r in services), 276093)
        self.assertEqual(services[15], {"label": "Traffic Signal Inspection", "value": 4681})
        self.assertEqual(services[-1], {"label": "Walk-In Service Inquiry", "value": 1})
        locations = data["repeat_streets_2025"]
        self.assertEqual(len(locations), 73504)
        self.assertEqual(len({r["label"] for r in locations}), 73504)
        self.assertEqual(sum(r["value"] for r in locations), 276093 - 1699)
        self.assertEqual(locations[-1], {"label": "Pier 4 Eighth St (Charlestown)", "value": 1})

    def test_neighborhood_ranking_keeps_all_nonblank_labels(self):
        labels = [f"Area {i}" for i in range(18)] + ["Area 7", "Boston", ""]
        rows = [dict(legacy(i), neighborhood=name) for i, name in enumerate(labels)]
        places = briefing_from_rows(rows, {})["neighborhoods_2025"]
        self.assertEqual(len(places), 19)
        self.assertEqual(places[0], {"label": "Area 7", "value": 2})
        self.assertEqual(sum(r["value"] for r in places), len(labels) - 1)
        self.assertEqual({r["label"] for r in places}, set(labels) - {""})

    def test_published_new_system_coverage(self):
        root = Path(__file__).resolve().parent
        summary = (root / "boston-311-summary.md").read_text()
        page = (root.parent / "docs/311/index.html").read_text()
        for text in (summary, page):
            self.assertIn("106,161", text)
            self.assertIn("New-system cases through 2026-12-16", text)
            self.assertIn("110,290 opening timestamps", text)
            self.assertIn("UTC offset +00", text)

    def test_saved_release_cohorts_and_families_reconcile(self):
        data = json.loads((Path(__file__).parent / "outputs/311_briefing_stats.json").read_text())
        sla = data["on_time_2025"]
        self.assertEqual(sla["eligible"] + sla["closed_no_target"] + sla["open"], data["y2025"]["n"])
        for i, row in enumerate(data["by_year"][:10]):
            self.assertEqual(sum(s["data"][i] for s in data["stacked"]["series"]), row["legacy"])
        self.assertEqual(data["date_span"]["max"], "2026-12-16")
        self.assertEqual(data["y2026_ytd"]["last_day"], "2026-11-10")
        self.assertEqual(data["y2026_ytd"]["n"], 191730)
        self.assertEqual(data["new_system_2026"]["last_day"], "2026-12-16")
        self.assertEqual(data["new_system_2026"]["n"], 106161)
        self.assertEqual(data["new_system_2026"]["monthly"][-1], 9922)
        for key in ("y2026_ytd", "new_system_2026"):
            self.assertEqual(sum(data[key]["monthly"]), data[key]["n"])
            self.assertEqual(sum(r["value"] for r in data[key]["families"]), data[key]["n"])
        self.assertEqual(data["quality"]["new_all"], 110290)
        self.assertEqual(data["quality"]["new_raw"], data["quality"]["new_all"])
        self.assertEqual(data["quality"]["new_2025"], 4129)
        self.assertEqual(data["transition"]["new_before_october_2025"], 957)
        self.assertEqual(sla["eligible"], 187544)
        self.assertEqual(sla["eligible_closed_later_year"], 3905)
        self.assertEqual(sum(r["eligible_closed_later_year"] for r in data["district_profile_2025"]), 3905)
        self.assertEqual(data["transition"]["new_2026_clock"],
                         {"changed_dates": 0, "changed_months": 0, "changed_years": 0})
        self.assertEqual(sla["overdue"], 22956)
        self.assertEqual(sla["flag_disagreements"], 0)
        self.assertEqual(data["overlap_311"]["y2025_snow_family"], 7297)
