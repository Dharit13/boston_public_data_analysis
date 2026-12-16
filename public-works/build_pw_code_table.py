#!/usr/bin/env python3
"""Generate pw_code_table.json from dump (code, description) clusters."""
from __future__ import annotations

import csv
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

from audit_pw_dump import citation_identity, exact_dup_key
from common import DOWNLOADS, OUT, strip_null

REPO = Path(__file__).resolve().parent
TABLE_PATH = (OUT if "BOSTON_ANALYSIS_OUT" in os.environ else REPO) / "pw_code_table.json"
CITATION_CSV = DOWNLOADS / "pw-code-enforcement-violations.csv"

# Analyst groupings based on the City's violation descriptions. Each code has
# one family, but a ticket can contain several codes and span multiple families.
FAMILY_CODES = {
    "Trash storage and overflow": "1 2 3",
    "Dumpster permits": "4",
    "Refuse transport permits": "5",
    "Medical waste disposal": "6",
    "Sidewalk cleanliness": "7",
    "Illegal dumping": "8 9a 9b 9c 10a 10b 10c 11 12 13 14a 14b 36",
    "Snow removal from property": "15a 15b 15c 15d 16a 16b",
    "Sidewalk snow clearance": "17a 17b 17c",
    "Signs": "18 39a 39b",
    "Site cleanliness licenses": "19a 19b",
    "Large-building recycling": "20a 20b",
    "Illegal parking on property": "21a 21b",
    "Unregistered vehicles": "22a 22b",
    "Shopping carts": "23a 23b",
    "Overgrown weeds": "24",
    "Missing building numbers": "25",
    "Non-emergency auto repair": "26",
    "Occupying city property": "27a 27b 27c",
    "Illegal vending": "28 29",
    "Calling out wares": "30a 30b 30c",
    "Use of propelled novelty": "31",
    "Abusive solicitation": "32",
    "Graffiti": "33a 33b",
    "Littering": "34",
    "Vacant property": "37 42 43",
    "Management notices": "38",
    "Inspections": "40 45 46",
    "Delivery standards": "41",
    "Failure to register": "44",
}
CODE_FAMILY = {code: name for name, codes in FAMILY_CODES.items() for code in codes.split()}
SOURCE = "https://data.boston.gov/dataset/public-works-violations"


def _cluster_codes(path: Path) -> dict[str, tuple[str, int]]:
    """Return code -> (most common description, unique ticket+code n after exact-dup drop)."""
    seen_dup: set[tuple] = set()
    pair_n: Counter[tuple[str, str]] = Counter()
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        for row in csv.DictReader(handle):
            key = exact_dup_key(row)
            if key in seen_dup:
                continue
            seen_dup.add(key)
            code = strip_null(row.get("code"))
            if not code:
                continue
            ident = citation_identity(row)
            if not ident:
                continue
            desc = strip_null(row.get("description"))
            pair_n[(ident, code, desc)] += 1
    by_code_desc: dict[str, Counter[str]] = defaultdict(Counter)
    by_code_n: Counter[str] = Counter()
    seen_ticket_code: set[tuple[str, str]] = set()
    for (ident, code, desc), _n in pair_n.items():
        by_code_desc[code][desc] += 1
        ticket_code = (ident, code)
        if ticket_code not in seen_ticket_code:
            seen_ticket_code.add(ticket_code)
            by_code_n[code] += 1
    out: dict[str, tuple[str, int]] = {}
    for code, desc_counts in by_code_desc.items():
        desc, _ = desc_counts.most_common(1)[0]
        out[code] = (desc, by_code_n[code])
    return out


def build_table(path: Path) -> list[dict]:
    clusters = _cluster_codes(path)
    rows = []
    for code in sorted(clusters, key=lambda c: (-clusters[c][1], c)):
        desc, n = clusters[code]
        family = CODE_FAMILY.get(code, "Other")
        rows.append({
            "code": code,
            "description": desc,
            "family": family,
            "n": n,
            "source": SOURCE,
        })
    return rows


def family_for_code(code: str, description: str, table: list[dict]) -> str:
    code = strip_null(code)
    for row in table:
        if row["code"] == code:
            return row["family"]
    return "Other"


def leftover_codes(table: list[dict]) -> list[dict]:
    return [row for row in table if row["family"] == "Other"]


def main() -> None:
    if not CITATION_CSV.exists() or CITATION_CSV.stat().st_size == 0:
        raise SystemExit(f"missing dump {CITATION_CSV}")
    table = build_table(CITATION_CSV)
    TABLE_PATH.write_text(json.dumps(table, indent=2))
    leftover = leftover_codes(table)
    print(json.dumps({
        "codes": len(table),
        "leftover_n": len(leftover),
        "leftover": leftover,
        "top": table[:12],
    }, indent=2))
    print(f"wrote {TABLE_PATH}", flush=True)


if __name__ == "__main__":
    main()
