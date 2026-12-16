import unittest
from analyze_vision_zero import _unify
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

    def test_revised_release(self):
        import json
        from pathlib import Path

        data = json.loads(
            (Path(__file__).parent / "outputs/vision_zero_stats.json").read_text()
        )
        self.assertEqual(
            (data["y2019"]["n"], data["y2025"]["n"], data["deaths_2025"]),
            (4350, 3412, 13),
        )
        self.assertEqual(data["hour_2025"][17], 210)
        for period in ["hour", "weekday", "month"]:
            self.assertEqual(sum(data[period + "_2025"]), 3412)
        self.assertEqual(
            data["deaths_modes_2025"][0], {"label": "Pedestrian", "value": 10}
        )
        self.assertEqual(data["y2026_ytd"]["n"], 3184)
