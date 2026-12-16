import unittest
import json
from pathlib import Path
from analyze_vision_zero import _unify, briefing_from_rows, street_of
from common import parse_dt


class DispatchTest(unittest.TestCase):
    def test_boston_calendar_rollover(self):
        record = _unify(
            {"dispatch_ts": "2026-01-01T02:15:00Z", "mode_type": "mv"}, "dispatch_ts"
        )
        self.assertEqual(
            (record["year"], record["month"], record["hour"]), (2025, 12, 21)
        )
        self.assertEqual(record["dt"], "2025-12-31T21:15:00-05:00")

    def test_dst_and_unknown_time(self):
        self.assertEqual(
            parse_dt("2026-07-01 03:03:12+00").isoformat(), "2026-06-30T23:03:12-04:00"
        )
        self.assertEqual(parse_dt("2025-03-09T07:01:00Z").hour, 3)
        self.assertIsNone(parse_dt("N/A"))
        with self.assertRaises(ValueError):
            parse_dt("2025-01-01 12:00:00")

    def test_aliases_preserve_ramps_and_intersections(self):
        for label in ["Interstate 93", "I93 ", "I-93", "I 93", "I93 NULL"]:
            with self.subTest(label=label):
                self.assertEqual(street_of(label, "", ""), "Interstate 93")
        self.assertNotEqual(street_of("Ramp - to I-93 North", "", ""), "Interstate 93")
        self.assertEqual(street_of("", "I93", "High St"), "Interstate 93 & High St")
        self.assertEqual(street_of("", "Main St", "First St"), "Main St & First St")

    def test_street_and_cross_street_ties_survive_the_preview_limit(self):
        labels = [f"Street {i:02d}" for i in range(18)]
        records = [{"street": name} for name in reversed(labels)]
        records.extend([{"xstreet1": "Street 16"}, {"street": ""}])
        rows = [
            _unify(dict(record, dispatch_ts="2025-05-01T12:00:00Z"), "dispatch_ts")
            for record in records
        ]
        streets = briefing_from_rows(rows, [], {})["streets_2025"]
        self.assertEqual(streets[0], {"label": "Street 16", "value": 2})
        self.assertEqual(
            streets[1:], [{"label": s, "value": 1} for s in labels if s != "Street 16"]
        )

    def test_street_ranking_keeps_all_named_dispatches_and_ties(self):
        data = json.loads(
            (Path(__file__).parent / "outputs/vision_zero_stats.json").read_text()
        )
        streets = data["streets_2025"]
        self.assertEqual(len(streets), 1527)
        self.assertEqual(len({r["label"] for r in streets}), 1527)
        self.assertEqual(sum(r["value"] for r in streets), 3412 - 169)
        self.assertEqual(
            streets[11:14],
            [
                {"label": "Commonwealth Ave", "value": 25},
                {"label": "James J Storrow Memorial Dr", "value": 25},
                {"label": "Warren St", "value": 25},
            ],
        )
        self.assertEqual(streets[-1], {"label": "Zeigler St & Warren St", "value": 1})

    def test_revised_release(self):
        data = json.loads(
            (Path(__file__).parent / "outputs/vision_zero_stats.json").read_text()
        )
        self.assertEqual(
            (data["y2019"]["n"], data["y2025"]["n"], data["fatal_incidents_2025"]),
            (4350, 3412, 13),
        )
        self.assertEqual(data["hour_2025"][17], 210)
        for period in ["hour", "weekday", "month"]:
            self.assertEqual(sum(data[period + "_2025"]), 3412)
        self.assertEqual(
            data["fatal_modes_2025"][0], {"label": "Pedestrian", "value": 10}
        )
        self.assertEqual(data["y2026_ytd"]["n"], 3184)
        self.assertEqual(data["fatal_incidents_2026_ytd"], 4)
        self.assertEqual(
            sum(r["fatal_incidents"] for r in data["by_year"]),
            data["quality"]["fat_kept"],
        )
        self.assertEqual(sum(r["value"] for r in data["fatal_modes_2025"]), 13)
        self.assertEqual(
            data["streets_2025"][0], {"label": "Interstate 93", "value": 132}
        )
        self.assertEqual(data["i93_labels_2025"], {"Interstate 93": 106, "I93": 26})
        self.assertNotIn("I93", [item["label"] for item in data["streets_2025"]])
