"""Checks that the dashboard follows the analysis outputs and raw file manifest."""

import json
from pathlib import Path
import unittest

from scripts import publish_quality as quality


ROOT = Path(__file__).resolve().parent


class QualityTests(unittest.TestCase):
    def test_coding_change_does_not_introduce_a_missing_day(self):
        periods = [
            {"first": "2024-01-01", "last": "2024-02-28", "days": 59},
            {"first": "2024-02-29", "last": "2024-12-31", "days": 307},
            {"first": "2025-01-02", "last": "2025-01-04", "days": 3},
        ]
        self.assertEqual(quality.fire_gaps(periods), [("2025-01-01", "2025-01-01")])

    def test_fire_gaps_exclude_days_after_the_last_reported_event(self):
        periods = json.loads(
            (ROOT / "fire-incidents/outputs/fire_briefing_stats.json").read_text()
        )["recent_periods"]
        self.assertEqual(
            quality.fire_gaps(periods),
            [("2025-03-11", "2025-12-18"), ("2026-01-01", "2026-03-09")],
        )
        self.assertEqual(
            quality.fire_gaps(
                [{"first": "2026-01-01", "last": "2026-01-05", "days": 5}]
            ),
            [],
        )

    def test_fire_coverage_fails_on_overlapping_or_inconsistent_periods(self):
        with self.assertRaises(ValueError):
            quality.fire_gaps([])
        span = {"first": "2026-01-01", "last": "2026-01-05", "days": 5}
        with self.assertRaises(ValueError):
            quality.fire_gaps([span, span])
        with self.assertRaises(ValueError):
            quality.fire_gaps([dict(span, days=4)])

    def test_download_date_does_not_replace_unknown_city_timestamp(self):
        entry = {
            "source": "https://data.boston.gov/dataset/employee-earnings-report",
            "resource_id": "example",
            "raw_rows": 12,
            "downloaded": "2026-10-14",
            "last_modified": None,
        }
        html = quality.source_line("payroll.csv", entry)
        self.assertIn("Oct 14, 2026", html)
        self.assertIn("Not supplied", html)
        self.assertEqual(html.count("Oct 14, 2026"), 1)
        entry["last_modified"] = "2026-09-02T12:23:15"
        self.assertIn("Sep 2, 2026", quality.source_line("payroll.csv", entry))

    def test_all_files_and_readable_coverage_are_published(self):
        files = json.loads((ROOT / "sources.json").read_text())
        page = (ROOT / "docs/quality/index.html").read_text()
        self.assertEqual(page, quality.render())
        self.assertEqual(page.count('class="quality-card"'), len(files))
        self.assertEqual(page.count('class="note-link"'), len(files))
        sources = [v for group in files.values() for v in group.values()]
        self.assertEqual(page.count('class="source-file"'), len(sources))
        self.assertIn(f"{sum(s['raw_rows'] for s in sources):,}", page)
        for entry in sources:
            self.assertIn(f"{entry['source']}/resource/{entry['resource_id']}", page)
        for text in (
            "Mar 11, 2025",
            "Dec 18, 2025",
            "Jan 1, 2026",
            "Mar 9, 2026",
            "Oct 31, 2026",
            "Sep 29, 2026",
            "../311/#tab=combined",
        ):
            self.assertIn(text, page)
        self.assertEqual(page.count('data-tags="partial'), 7)
        self.assertIn('data-tags="partial overlap"', page)
        self.assertIn('data-tags="partial gaps"', page)

    def test_partial_year_filter_and_cards_identify_the_year(self):
        page = (ROOT / "docs/quality/index.html").read_text()
        self.assertIn('<option value="partial">Partial year (2026)</option>', page)
        cards = page.split('<article class="quality-card"')[1:]
        for card in cards:
            badge = card.split('<span class="badge">')[1].split("</span>")[0]
            if 'data-tags="annual"' in card:
                self.assertEqual(badge, "Annual files")
                continue
            self.assertIn("2026", badge)
            self.assertIn("Partial", badge)
            if 'id="fire"' in card:
                self.assertIn("2025", badge)
                self.assertIn("Missing periods", badge)
            if 'id="311"' in card:
                self.assertIn("Service overlap", badge)

    def test_dashboard_routes_lead_to_published_sections(self):
        import re

        html = (ROOT / "docs/quality/index.html").read_text()
        routes = re.findall(r'class="note-link" href="\.\./([^/]+)/#tab=([^"]+)"', html)
        self.assertEqual(len(set(routes)), 8)
        for slug, tab in routes:
            with self.subTest(slug=slug):
                briefing = (ROOT / "docs" / slug / "index.html").read_text()
                self.assertIn(f'data-tab="{tab}"', briefing)
                self.assertIn(f'id="{tab}"', briefing)
