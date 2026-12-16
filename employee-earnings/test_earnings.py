from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import median
import unittest

from analyze_earnings import DEPARTMENTS, HERE, OUT


class EarningsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((OUT / "earnings_stats.json").read_text())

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
        d = self.data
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
        self.assertEqual(years[2025]["above_200k_rows"], 1920)

    def test_full_payment_order_and_fields(self):
        payments = self.data["payments"]
        self.assertEqual(len(payments), 25397)
        self.assertEqual(len({p["u"] for p in payments}), 228)
        self.assertEqual(payments[0]["tot"], 498144.66)
        self.assertEqual(payments[-1]["tot"], 11.67)
        self.assertTrue(
            all(p["u"] == "Boston Police Department" for p in payments[:20])
        )
        self.assertTrue(
            all(
                set(p) == {"n", "u", "t", "tot", "rg", "ot", "dt", "qn"}
                for p in payments
            )
        )
        # Independent 2025 CSV projection in gross, name and unit order. Use
        # integer cents and a digest to avoid copying personal data into tests.
        rows = [
            (
                p["n"],
                p["u"],
                p["t"],
                *(round(p[k] * 100) for k in ("tot", "rg", "ot", "dt", "qn")),
            )
            for p in payments
        ]
        self.assertEqual(sum(p[3] for p in rows), 245554821885)
        self.assertEqual(
            sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest(),
            "de6093149912a145cc3ea165896193626354dc21a25ce4ed068f0a41e64636c4",
        )

    def test_all_education_titles_reconcile_to_reporting_units(self):
        units = set()
        gross = defaultdict(list)
        for p in self.data["payments"]:
            if DEPARTMENTS[p["u"]] == "Education":
                units.add(p["u"])
                gross[p["t"]].append(round(p["tot"] * 100))
        self.assertEqual(len(units), 144)
        self.assertEqual(self.data["education_unit_names"], sorted(units))
        self.assertEqual(sum(map(len, gross.values())), 12806)
        titles = self.data["titles"]
        self.assertEqual(len(titles), 233)
        self.assertEqual(
            [(r["title"], r["rows"], r["gross"], r["median"]) for r in titles],
            [
                (t, len(gross[t]), sum(gross[t]) / 100, median(gross[t]) / 100)
                for t in sorted(gross, key=lambda t: (-len(gross[t]), t))
            ],
        )

    def test_published_lookup_and_share_keys(self):
        root = Path(os.environ.get("BOSTON_ANALYSIS_OUT", HERE.parent))
        site = root / "docs/earnings"
        script = (site / "lookup.js").read_text()
        lookup = json.loads(script.split(" = ", 1)[1].split(";\n", 1)[0])
        self.assertEqual(lookup["payments"], self.data["payments"])
        self.assertEqual(lookup["educationUnits"], self.data["education_unit_names"])
        summary = (root / "employee-earnings/boston-earnings-summary.md").read_text()
        self.assertIn("20 of the 20 largest gross payments", summary)
        self.assertNotIn("| Name | Unit | Title |", summary)
        # Both display 0.9%, but Parks must outrank Inspectional Services.
        html = (site / "index.html").read_text()
        for group in self.data["departments"][9:11]:
            row = html.split(f"<tr><td>{group['d']}</td>", 1)[1].split("</tr>", 1)[0]
            share = 100 * group["gross"] / self.data["annual"][-1]["gross"]
            self.assertIn(f'data-sort-value="{share}">0.9%</td>', row)
