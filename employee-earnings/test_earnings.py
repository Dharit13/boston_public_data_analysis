import unittest
import json
from pathlib import Path


class EarningsTest(unittest.TestCase):
    def test_accounting_entries_and_dashes(self):
        from analyze_earnings import cents

        self.assertEqual(cents(" ($1,012.54) "), -101254)
        self.assertEqual(cents(" - "), 0)
        with self.assertRaises(ValueError):
            cents("REGULAR")

    def test_name_keys_do_not_multiply_headcount(self):
        from analyze_earnings import name_key

        self.assertEqual(name_key("Smith, J."), name_key("SMITH,J"))
        self.assertNotEqual(name_key("Smith, K."), name_key("Smith, J."))

    def test_annual_reconciliation(self):
        d = json.loads(
            (Path(__file__).parent / "outputs/earnings_stats.json").read_text()
        )
        years = {r["year"]: r for r in d["annual"]}
        self.assertEqual(sum(r["rows"] for r in years.values()), 257455)
        self.assertEqual(years[2018]["rows"], 23603)
        self.assertEqual(years[2020]["gaps"], 0)
        from analyze_earnings import FIELDS

        self.assertEqual(
            {
                y: r["gross_less_components"]
                for y, r in years.items()
                if r["gross_less_components"]
            },
            {2024: -394.64, 2025: 3490.09},
        )
        for row in years.values():
            cents = sum(round(row[key] * 100) for key in FIELDS)
            self.assertEqual(
                cents + round(row["gross_less_components"] * 100),
                round(row["gross"] * 100),
            )
        self.assertEqual([row["gaps"] for row in d["annual"]], [0] * 9 + [1, 1])
        self.assertEqual(years[2025]["rows"], 25397)
        self.assertEqual(years[2025]["names"], 25319)
        self.assertEqual(years[2025]["gross"], 2455548218.85)
        self.assertEqual(years[2025]["real"], 2392592680.14)
        self.assertEqual(years[2025]["above_regular"], 93)
        self.assertEqual(
            round(sum(r["gross"] for r in d["departments"][10:]), 2), 300278339.25
        )
        self.assertEqual(sum(r["rows"] for r in d["departments"]), 25397)
        self.assertEqual(len(d["top20"]), 230)
        self.assertEqual(d["top20"]["Citywide"][0]["tot"], 498144.66)
