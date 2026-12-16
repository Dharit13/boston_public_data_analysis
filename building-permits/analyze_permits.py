#!/usr/bin/env python3
"""Clean approved building permits and ZBA tracker; produce briefing stats."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from common import DOWNLOADS, OUT, ZIP_NEIGHBORHOOD, download_dump, parse_dt, strip_null

PERMIT_ID = "6ddcd912-32a0-43df-9908-63574f8c7e77"
ZBA_ID = "0f0fa8c2-87ba-45d6-a876-0d177dd02512"
COMPLETE_YEARS = list(range(2012, 2026))
YEAR_MIN = 2006
YEAR_MAX = 2026
BILLION_CENTS = 100_000_000_000

OCC_LABEL = {
    "1-2FAM": "1–2 family",
    "1-3FAM": "1–3 family",
    "1-4FAM": "1–4 family",
    "1-7FAM": "1–7 family",
    "1Unit": "1–2 family",
    "2unit": "1–2 family",
    "3unit": "1–3 family",
    "4unit": "Multifamily",
    "4Unit": "Multifamily",
    "5unit": "Multifamily",
    "6unit": "Multifamily",
    "6Unit": "Multifamily",
    "7unit": "Multifamily",
    "7More": "Multifamily",
    "Multi": "Multifamily",
    "Comm": "Commercial",
    "COMM": "Commercial",
    "Mixed": "Mixed",
    "MIXED": "Mixed",
    "VacLd": "Vacant land",
    "Other": "Other",
}

ZBA_DECISION = {
    "appprov": "Approved",
    "approved": "Approved",
    "deniedprej": "Denied",
    "denied": "Denied",
    "withdrawn": "Withdrawn",
    "withdraw": "Withdrawn",
    "void": "Void",
}

QUALITY_NOTE = (
    "Count permit numbers and appeal IDs separately. One appeal may relate to several parent "
    "applications. Values are nominal and can repeat across project documents. "
    "Permit issue dates and hours use Boston time. 2026 is partial."
)


def parse_money(raw: str) -> int:
    """Parse dollars as integer cents. Never convert invalid source text to zero."""
    text = strip_null(raw).replace("$", "").replace(",", "")
    try:
        value = Decimal(text or "0") * 100
        if not value.is_finite() or value != value.to_integral_value():
            raise ValueError
        return int(value)
    except (InvalidOperation, ValueError) as error:
        raise ValueError(f"Invalid money field {raw!r}") from error


def zip5_of(raw: str) -> str:
    digits = "".join(ch for ch in strip_null(raw) if ch.isdigit())
    if len(digits) >= 5:
        return digits[:5]
    if len(digits) == 4:
        return digits.zfill(5)
    return ""


def occupancy_group(raw: str) -> str:
    code = strip_null(raw)
    return OCC_LABEL.get(code, "Unmapped") if code else "Unreported"


def zba_decision_of(raw: str) -> str:
    key = strip_null(raw).lower()
    if not key:
        return ""
    return ZBA_DECISION.get(key, "Other")


def _in_span(dt) -> bool:
    return YEAR_MIN <= dt.year <= YEAR_MAX


def _certificate_sensitivity(groups, total_cents):
    """Keep one positive declaration per property/amount group as a scenario only."""
    repeated = sorted(
        ((amount, sorted(ids)) for (_, amount), ids in groups.items() if len(ids) > 1),
        key=lambda item: (-item[0], item[1]),
    )
    difference = sum(amount * (len(ids) - 1) for amount, ids in repeated)
    return {
        "groups": len(repeated),
        "certificates": sum(len(ids) for _, ids in repeated),
        "difference": difference / 100,
        "scenario_total": (total_cents - difference) / 100,
        "examples": [
            {"ids": ids, "amount": amount / 100} for amount, ids in repeated[:2]
        ],
    }


def load_permits(path: Path) -> tuple[list[dict], dict]:
    quality = Counter()
    seen = {}
    repeated = set()
    totals = Counter()
    certificates = defaultdict(list)
    first = last = None
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        for raw in csv.DictReader(handle):
            quality["permit_raw"] += 1
            dt = parse_dt(raw.get("issued_date", ""), assume_utc=True)
            if dt is None or not _in_span(dt):
                quality["permit_drop"] += 1
                continue
            value = parse_money(raw.get("declared_valuation", ""))
            fees = parse_money(raw.get("total_fees", ""))
            zip5 = zip5_of(raw.get("zip", ""))
            number = strip_null(raw.get("permitnumber"))
            if not number:
                raise ValueError("Missing permit number")
            if first is None or dt < first:
                first = dt
            if last is None or dt > last:
                last = dt
            item = {
                "issued": dt.isoformat(),
                "year": dt.year,
                "month": dt.month,
                "hour": dt.hour,
                "weekday": dt.weekday(),
                "type": strip_null(raw.get("permittypedescr", "")),
                "occupancy": occupancy_group(raw.get("occupancytype", "")),
                "status": strip_null(raw.get("status", "")),
                "valuation": value,
                "fees": fees,
                "zip": zip5,
                "neighborhood": ZIP_NEIGHBORHOOD.get(zip5, ""),
                "ward": strip_null(raw.get("ward", "")),
            }
            if (
                dt.year == 2025
                and item["type"] == "Certificate of Occupancy"
                and value > 0
            ):
                item["property_id"] = strip_null(raw.get("property_id"))
            if number in seen:
                if seen[number] != item:
                    raise ValueError(f"Conflicting permit records for {number}")
                repeated.add(number)
                quality["permit_duplicates"] += 1
                continue
            seen[number] = item
            totals[dt.year] += value
            if item.get("property_id"):
                certificates[item["property_id"], value].append(number)
            quality["permit_kept"] += 1
            if value < 0:
                quality["negative_valuations"] += 1
            if value >= BILLION_CENTS:
                quality["billion_plus_valuations"] += 1
    out = dict(quality)
    out["repeated_permit_ids"] = len(repeated)
    out["certificate_sensitivity_2025"] = _certificate_sensitivity(
        certificates, totals[2025]
    )
    out["review_values"] = [
        dict(
            id=number,
            year=item["year"],
            amount=item["valuation"] / 100,
            year_total=totals[item["year"]] / 100,
            year_excluding=(totals[item["year"]] - item["valuation"]) / 100,
            kind=item["type"],
        )
        for number, item in sorted(seen.items())
        if item["valuation"] < 0 or item["valuation"] >= BILLION_CENTS
    ]
    if first is not None and last is not None:
        out["permit_min"] = first.date().isoformat()
        out["permit_max"] = last.date().isoformat()
    return list(seen.values()), out


def load_zba(path: Path) -> tuple[list[dict], dict]:
    quality = Counter()
    seen = {}
    first = last = None
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        for raw in csv.DictReader(handle):
            quality["zba_raw"] += 1
            dt = (
                parse_dt(raw.get("submitted_date", "") or "")
                or parse_dt(raw.get("received_date", "") or "")
                or parse_dt(raw.get("final_decision_date", "") or "")
            )
            if dt is None or not _in_span(dt):
                quality["zba_drop"] += 1
                continue
            zip5 = zip5_of(raw.get("zip", ""))
            quality["zba_kept"] += 1
            if first is None or dt < first:
                first = dt
            if last is None or dt > last:
                last = dt
            appeal = strip_null(raw.get("boa_apno"))
            if not appeal:
                raise ValueError("Missing appeal ID")
            item = {
                "date": dt.date().isoformat(),
                "year": dt.year,
                "decision": zba_decision_of(raw.get("decision", "")),
                "zip": zip5,
                "neighborhood": ZIP_NEIGHBORHOOD.get(zip5, ""),
                "ward": strip_null(raw.get("ward", "")),
                "zoning_district": strip_null(raw.get("zoning_district", "")),
            }
            missing = int(not strip_null(raw.get("parent_apno")))
            found = seen.get(appeal)
            if found is None:
                seen[appeal] = {**item, "tracker_rows": 1, "missing_parent": missing}
            else:
                if any(found[k] != v for k, v in item.items()):
                    raise ValueError(f"Conflicting appeal records for {appeal}")
                found["tracker_rows"] += 1
                found["missing_parent"] += missing
    out = dict(quality)
    out["zba_appeals"] = len(seen)
    if first is not None and last is not None:
        out["zba_min"] = first.date().isoformat()
        out["zba_max"] = last.date().isoformat()
    return list(seen.values()), out


def _ranking(counter: Counter) -> list[dict]:
    """Keep all named groups. The site controls the number visible at a time."""
    return [
        {"label": k, "value": v}
        for k, v in sorted(counter.items(), key=lambda x: (-x[1], x[0]))
        if k
    ]


def _days_in_year(year: int) -> int:
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    return 366 if leap else 365


def _per_day(n: int, year: int, last: str) -> float:
    if not n:
        return 0.0
    if year >= 2026 and last:
        end = date.fromisoformat(last)
        span = (end - date(year, 1, 1)).days + 1
        return round(n / max(span, 1), 1)
    return round(n / _days_in_year(year), 1)


def _year_slice(rows: list[dict], year: int) -> dict:
    n = len(rows)
    hours = Counter(r["hour"] for r in rows)
    peak = max(range(24), key=lambda h: hours.get(h, 0)) if n else 0
    quiet = min(range(24), key=lambda h: hours.get(h, 0)) if n else 0
    last = max((r["issued"][:10] for r in rows), default="")
    valuation = sum(r["valuation"] for r in rows)
    certificates = sum(
        r["valuation"] for r in rows if r["type"] == "Certificate of Occupancy"
    )
    return {
        "n": n,
        "per_day": _per_day(n, year, last),
        "peak_hour": peak,
        "quiet_hour": quiet,
        "valuation": valuation / 100,
        "certificates": certificates / 100,
        "without_certificates": (valuation - certificates) / 100,
        "fees": sum(r["fees"] for r in rows) / 100,
    }


def briefing_from_rows(permits: list[dict], zba: list[dict], quality: dict) -> dict:
    groups = defaultdict(list)
    for permit in permits:
        groups[permit["year"]].append(permit)
    y2025 = groups[2025]
    slices = {year: _year_slice(groups[year], year) for year in [*COMPLETE_YEARS, 2026]}
    by_year = [
        {
            "year": y,
            "permits": r["n"],
            "valuation": r["valuation"],
            "certificates": r["certificates"],
            "without_certificates": r["without_certificates"],
        }
        for y, r in slices.items()
    ]
    zba_years = Counter(r["year"] for r in zba)
    tracker = Counter()
    missing_parent = Counter()
    for appeal in zba:
        tracker[appeal["year"]] += appeal["tracker_rows"]
        missing_parent[appeal["year"]] += appeal["missing_parent"]

    def appeal_counts(year):
        return {
            "n": zba_years[year],
            "tracker_rows": tracker[year],
            "missing_parent": missing_parent[year],
        }

    type_year = defaultdict(Counter)
    for r in permits:
        if r["year"] in COMPLETE_YEARS:
            if r["type"]:
                type_year[r["year"]][r["type"]] += 1
    # This trend chart explicitly compares the eight most common types across years.
    totals = Counter(r["type"] for r in permits if r["year"] in COMPLETE_YEARS and r["type"])
    type_names = sorted(totals, key=lambda name: (-totals[name], name))[:8]
    stacked = {
        "years": COMPLETE_YEARS,
        "series": [
            {"name": name, "data": [type_year[y][name] for y in COMPLETE_YEARS]}
            for name in type_names
        ],
    }

    val_2025 = Counter()
    occ_2025 = Counter()
    for r in y2025:
        occ_2025[r["occupancy"]] += 1
        val_2025[r["occupancy"]] += r["valuation"]

    def change(key):
        base = slices[2019][key]
        return round(100 * (slices[2025][key] / base - 1), 1) if base else None

    quality_out = {**quality, "note": QUALITY_NOTE}
    zba_2025 = [r for r in zba if r["year"] == 2025]
    return {
        "quality": quality_out,
        "years": COMPLETE_YEARS,
        "by_year": by_year,
        "zba_by_year": [
            {"year": y, **appeal_counts(y)}
            for y in sorted(y for y in zba_years if 2013 <= y <= 2026)
        ],
        "stacked": stacked,
        "y2019": slices[2019],
        "y2020": slices[2020],
        "y2025": slices[2025],
        "y2026_ytd": slices[2026],
        "hour_2025": [Counter(r["hour"] for r in y2025).get(h, 0) for h in range(24)],
        "weekday_2025": [
            Counter(r["weekday"] for r in y2025).get(d, 0) for d in range(7)
        ],
        "month_2025": [
            Counter(r["month"] for r in y2025).get(m, 0) for m in range(1, 13)
        ],
        "types_2025": _ranking(Counter(r["type"] for r in y2025)),
        "occupancy_2025": _ranking(occ_2025),
        "valuation_2025": [
            {"label": k, "value": v / 100}
            for k, v in sorted(val_2025.items(), key=lambda kv: (-kv[1], kv[0]))
            if k
        ],
        "neighborhoods_2025": _ranking(Counter(r["neighborhood"] for r in y2025)),
        "status_2025": _ranking(Counter(r["status"] for r in y2025)),
        "zba_2019": appeal_counts(2019),
        "zba_2025": appeal_counts(2025),
        "zba_2026_ytd": appeal_counts(2026),
        "zba_decisions": _ranking(
            Counter(r["decision"] or "No decision recorded" for r in zba)
        ),
        "zba_districts_2025": _ranking(Counter(r["zoning_district"] for r in zba_2025)),
        "vs_2019": {
            "permits_pct": change("n"),
            "valuation_pct": change("valuation"),
            "without_certificates_pct": change("without_certificates"),
            "n2019": slices[2019]["n"],
            "n2025": slices[2025]["n"],
        },
    }


def main() -> None:
    permit_path = DOWNLOADS / "building-permits.csv"
    zba_path = DOWNLOADS / "zba-tracker.csv"
    print(f"fetch {permit_path.name}", flush=True)
    download_dump(PERMIT_ID, permit_path)
    print(f"fetch {zba_path.name}", flush=True)
    download_dump(ZBA_ID, zba_path)
    permits, pq = load_permits(permit_path)
    zba, zq = load_zba(zba_path)
    briefing = briefing_from_rows(permits, zba, {**pq, **zq})
    (OUT / "permits_stats.json").write_text(json.dumps(briefing, indent=2))
    print(
        json.dumps(
            {
                "quality": briefing["quality"],
                "y2019": briefing["y2019"],
                "y2020": briefing["y2020"],
                "y2025": briefing["y2025"],
                "y2026_ytd": briefing["y2026_ytd"],
                "vs_2019": briefing["vs_2019"],
                "types_2025": briefing["types_2025"][:6],
                "occupancy_2025": briefing["occupancy_2025"],
                "valuation_2025": briefing["valuation_2025"][:6],
                "neighborhoods_2025": briefing["neighborhoods_2025"][:8],
                "zba_2025": briefing["zba_2025"],
                "zba_decisions": briefing["zba_decisions"],
            },
            indent=2,
        )
    )
    print("\nby_year", briefing["by_year"])


if __name__ == "__main__":
    main()
