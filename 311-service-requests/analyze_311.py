#!/usr/bin/env python3
"""Clean Boston 311 legacy + NEW SYSTEM files and produce briefing stats."""
from __future__ import annotations

import csv
import html
import json
import urllib.error
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from consolidated import Consolidation, NEW_ID, LEGACY_ID
from common import DOWNLOADS, OUT, download_dump, download_file, parse_dt, strip_null

SERVICE_GROUPS = json.loads(Path(__file__).with_name("service_families.json").read_text())
SERVICE_FAMILY = {
    " ".join(service.casefold().split()): group
    for group, services in SERVICE_GROUPS.items()
    for service in services
}
if len(SERVICE_FAMILY) != sum(map(len, SERVICE_GROUPS.values())):
    raise ValueError("A service name is assigned more than once")


def family_of(subject: str, typ: str) -> str:
    """Classify the service itself, avoiding broad matches against agency names."""
    return SERVICE_FAMILY.get(" ".join(typ.casefold().split()), "Other")


def _street(raw: str) -> str:
    return html.unescape(strip_null(raw)).title()


def _on_time(raw: str) -> str:
    s = strip_null(raw).upper().replace(" ", "")
    if s in {"ONTIME", "ON-TIME"}:
        return "ONTIME"
    if s in {"OVERDUE"}:
        return "OVERDUE"
    return ""


def unify_legacy(raw: dict) -> dict | None:
    inc = strip_null(raw.get("case_enquiry_id"))
    dt = parse_dt(raw.get("open_dt", ""))
    if not inc or dt is None:
        return None
    subject = strip_null(raw.get("subject"))
    typ = strip_null(raw.get("type")) or strip_null(raw.get("reason"))
    closed = parse_dt(raw.get("closed_dt", ""))
    target = parse_dt(raw.get("sla_target_dt", ""))
    # Compare at source precision before truncating anything for display.
    met_target = closed <= target if closed and target else None
    return {
        "incident": inc,
        "source_system": "legacy",
        "references": NEW_ID.findall(raw.get("closure_reason") or "") if dt.year >= 2025 else (),
        "met_target": met_target,
        "has_target": target is not None,
        "dt": dt.isoformat(timespec="seconds"),
        "source_open": raw.get("open_dt") or raw.get("open_date"),
        "year": dt.year,
        "month": dt.month,
        "hour": dt.hour,
        "weekday": dt.weekday(),
        "closed_dt": closed.isoformat(timespec="seconds") if closed else "",
        "on_time": _on_time(raw.get("on_time", "")),
        "status": strip_null(raw.get("case_status")),
        "subject": subject,
        "type": typ,
        "family": family_of(subject, typ),
        "department": strip_null(raw.get("department")),
        "neighborhood": strip_null(raw.get("neighborhood")),
        "district": strip_null(raw.get("police_district")).upper().replace(" ", ""),
        "street": _street(raw.get("location_street_name", "")),
        "zip": strip_null(raw.get("location_zipcode"))[:5],
    }


def unify_new(raw: dict) -> dict | None:
    inc = strip_null(raw.get("case_id"))
    dt = parse_dt(raw.get("open_date", ""), assume_utc=True)
    if not inc or dt is None:
        return None
    subject = strip_null(raw.get("case_topic"))
    typ = strip_null(raw.get("service_name"))
    closed = parse_dt(raw.get("close_date", ""), assume_utc=True)
    return {
        "incident": inc,
        "source_system": "new",
        "references": LEGACY_ID.findall(raw.get("closure_comments") or ""),
        "dt": dt.isoformat(timespec="seconds"),
        "source_open": raw.get("open_dt") or raw.get("open_date"),
        "year": dt.year,
        "month": dt.month,
        "hour": dt.hour,
        "weekday": dt.weekday(),
        "closed_dt": closed.isoformat(timespec="seconds") if closed else "",
        "on_time": _on_time(raw.get("on_time", "")),
        "status": strip_null(raw.get("case_status")),
        "subject": subject,
        "type": typ,
        "family": family_of(subject, typ),
        "department": strip_null(raw.get("assigned_department")),
        "neighborhood": strip_null(raw.get("neighborhood")),
        "district": strip_null(raw.get("police_district")).upper().replace(" ", ""),
        "street": _street(raw.get("street_name", "")),
        "zip": strip_null(raw.get("zip_code"))[:5],
    }


def load_unified(legacy_paths, new_paths, quality):
    """Read one request at a time. Repeated IDs need review before publication."""
    for source, paths, parse in (("legacy", legacy_paths, unify_legacy), ("new", new_paths, unify_new)):
        seen = set()
        for path in paths:
            with path.open(newline="", encoding="utf-8-sig") as handle:
                reader = csv.DictReader(handle)
                required = {"case_enquiry_id", "open_dt", "case_status", "closed_dt", "sla_target_dt", "on_time", "type"} if source == "legacy" else {"case_id", "open_date", "service_name"}
                if source == "new":
                    required.add("closure_comments")
                elif path.name in ("311-legacy-2025.csv", "311-legacy-2026.csv"):
                    required.add("closure_reason")
                missing = required.difference(reader.fieldnames or [])
                if missing:
                    raise ValueError(f"{path.name} missing columns: {sorted(missing)}")
                for raw in reader:
                    quality[source + "_raw"] += 1
                    row = parse(raw)
                    if row is None:
                        quality[source + "_drop"] += 1
                        continue
                    if row["incident"] in seen:
                        raise ValueError(f"Duplicate {source} ID in {path.name}: {row['incident']}")
                    seen.add(row["incident"])
                    quality[source + "_kept"] += 1
                    yield row


COMPLETE_YEARS = list(range(2016, 2026))
FAMILY_ORDER = [*SERVICE_GROUPS, "Other"]
QUALITY_NOTE = (
    "Coverage changed by service during migration. Report legacy and new-system volumes separately. "
    "Convert offset-aware timestamps to Boston time. Treat offset-free new-system timestamps as UTC "
    "and preserve legacy wall times."
)
DATASET_DOWNLOAD = (
    "https://data.boston.gov/dataset/8048697b-ad64-4bfc-b090-ee00169f2323"
    "/resource/{id}/download"
)

LEGACY_IDS = {
    2016: "b7ea6b1b-3ca4-4c5b-9713-6dc1db52379a",
    2017: "30022137-709d-465e-baae-ca155b51927d",
    2018: "2be28d90-3a90-4af1-a3f6-f28c1e25880a",
    2019: "ea2e4696-4a2d-429c-9807-d02eb92e0222",
    2020: "6ff6a6fd-3141-4440-a880-6f60a37fe789",
    2021: "f53ebccd-bc61-49f9-83db-625f209c95f5",
    2022: "81a7b022-f8fc-4da5-80e4-b160058ca207",
    2023: "e6013a93-1321-4f2a-bf91-8d8a02f1e62f",
    2024: "dff4d804-5031-443a-8409-8344efd0e5c8",
    2025: "9d7c2214-4709-478a-a2e8-fb2020a5bb94",
    2026: "1a0b420d-99f1-4887-9851-990b2a5a6e17",
}
NEW_IDS = {
    "new": "254adca6-64ab-4c5c-9fc0-a6da622be185",
}

DISTRICT_NAME = {
    "A1": "Downtown",
    "A15": "Charlestown",
    "A7": "East Boston",
    "B2": "Roxbury",
    "B3": "Mattapan",
    "C6": "South Boston",
    "C11": "Dorchester",
    "D4": "South End",
    "D14": "Brighton",
    "E5": "West Roxbury",
    "E13": "Jamaica Plain",
    "E18": "Hyde Park",
}


def _ranking(counter: Counter) -> list[dict]:
    """Keep all named groups. The site controls the number visible at a time."""
    return [
        {"label": k, "value": v}
        for k, v in sorted(counter.items(), key=lambda x: (-x[1], x[0]))
        if k
    ]


def _district_label(code: str) -> str:
    if not code:
        return ""
    name = DISTRICT_NAME.get(code, "")
    return f"{code} {name}" if name else code


def _days_in_year(year: int) -> int:
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    return 366 if leap else 365


def _sla(rows):
    counts = Counter()
    for row in rows:
        status = row["status"].casefold()
        if status == "open":
            counts["open"] += 1
            counts["open_overdue"] += row["on_time"] == "OVERDUE"
        elif status != "closed" or not row["closed_dt"]:
            counts["unscored"] += 1
        elif not row["has_target"]:
            counts["closed_no_target"] += 1
        else:
            counts["eligible_closed_later_year"] += int(row["closed_dt"][:4]) > row["year"]
            met = row["met_target"]
            counts["ontime" if met else "overdue"] += 1
            counts["flag_disagreements"] += row["on_time"] != ("ONTIME" if met else "OVERDUE")
    eligible = counts["ontime"] + counts["overdue"]
    return {
        **{key: counts[key] for key in ("ontime", "overdue", "open", "open_overdue",
                                       "closed_no_target", "unscored", "flag_disagreements")},
        "eligible": eligible,
        "eligible_closed_later_year": counts["eligible_closed_later_year"],
        "ontime_pct": round(100 * counts["ontime"] / eligible, 1) if eligible else None,
        "overdue_pct": round(100 * counts["overdue"] / eligible, 1) if eligible else None,
    }


def briefing_from_rows(rows, quality: dict, *, check_coverage=False) -> dict:
    # Keep detail only for the cohort used in district and SLA calculations.
    volumes = Counter()
    families = defaultdict(Counter)
    hours = defaultdict(Counter)
    months = defaultdict(Counter)
    last_day = {}
    first_day = {}
    before_october = Counter()
    new_clock = {"changed_dates": 0, "changed_months": 0, "changed_years": 0}
    comparison = {name: Counter() for name in ("Parking Enforcement", "Requests for Street Cleaning",
                                                "Request for Pothole Repair", "Tree Maintenance Requests")}
    bulk_labels = {"Schedule a Bulk Item Pickup", "Schedule a Bulk Item Pickup SS", "Mattress_Pickup"}
    bulk = Counter()
    types = Counter()
    y2025 = []
    combined = Consolidation()
    for row in rows:
        combined.add(row)
        source, year = row["source_system"], row["year"]
        key = source, year
        day = row["dt"][:10]
        if source == "new":
            # Compare treating offset-free values as Boston wall time with the UTC assumption.
            # Explicit offsets are converted to Boston time in both interpretations.
            alternative = parse_dt(row["source_open"]).date().isoformat()
            if year == 2026 or alternative.startswith("2026-"):
                new_clock["changed_dates"] += day != alternative
                new_clock["changed_months"] += day[:7] != alternative[:7]
                new_clock["changed_years"] += day[:4] != alternative[:4]
        first_day[key] = min(first_day.get(key, day), day)
        last_day[key] = max(last_day.get(key, day), day)
        volumes[key] += 1
        families[key][row["family"]] += 1
        hours[key][row["hour"]] += 1
        months[key][row["month"]] += 1
        if row["month"] < 10:
            before_october[key] += 1
            if source == "legacy" and year in (2024, 2025) and row["type"] in comparison:
                comparison[row["type"]][year] += 1
        if source == "legacy" and row["type"] in bulk_labels:
            bulk[year] += 1
        if key == ("legacy", 2025):
            y2025.append(row)
            types[row["type"] or "Unknown"] += 1

    if check_coverage:
        combined.check_coverage()

    def year_slice(source, year):
        key = source, year
        n = volumes[key]
        span = _days_in_year(year)
        if year >= 2026 and n:
            span = (date.fromisoformat(last_day[key]) - date(year, 1, 1)).days + 1
        return {
            "n": n, "per_day": round(n / span, 1) if n else None,
            "first_day": first_day.get(key), "last_day": last_day.get(key),
            "monthly": [months[key][i] for i in range(1, max(months[key], default=0) + 1)],
            "peak_hour": max(range(24), key=lambda h: hours[key][h]) if n else None,
            "quiet_hour": min(range(24), key=lambda h: hours[key][h]) if n else None,
            "families": _ranking(families[key]),
        }

    district_rows = defaultdict(list)
    streets = Counter()
    for row in y2025:
        district_rows[row["district"]].append(row)
        if row["street"]:
            suffix = f" ({row['neighborhood']})" if row["neighborhood"] else ""
            streets[row["street"] + suffix] += 1
    districts = [
        {"district": _district_label(code) or "Unknown", "code": code, "incidents": len(group),
         "sanitation": sum(r["family"] == "Sanitation / streets" for r in group), **_sla(group)}
        for code, group in sorted(district_rows.items(), key=lambda x: (-len(x[1]), x[0]))
    ]
    def clock(field, bins):
        counts = Counter(r[field] for r in y2025)
        return [counts[i] for i in bins]

    f25 = families["legacy", 2025]
    return {
        "quality": {**quality, "note": QUALITY_NOTE, "new_all": sum(n for (s, _), n in volumes.items() if s == "new"),
                    "new_2025": volumes["new", 2025]},
        "date_span": {"min": min(first_day.values(), default=""), "max": max(last_day.values(), default="")},
        "combined": combined.results(),
        "transition": {
            "comparable_jan_sep": [
                {"name": name, "y2024": counts[2024], "y2025": counts[2025]}
                for name, counts in comparison.items()
            ],
            "bulk_labels_2024": bulk[2024], "bulk_labels_2025": bulk[2025],
            "first_new_day": min((v for (s, _), v in first_day.items() if s == "new"), default=None),
            "new_before_october_2025": before_october["new", 2025],
            "new_2026_clock": new_clock,
            "legacy_jan_sep_2024": before_october["legacy", 2024],
            "legacy_jan_sep_2025": before_october["legacy", 2025],
        },
        "years": COMPLETE_YEARS,
        "by_year": [
            {"year": y, "incidents": volumes["legacy", y], "legacy": volumes["legacy", y], "new": volumes["new", y]}
            for y in sorted(set(COMPLETE_YEARS) | {2026} | {y for _, y in volumes})
        ],
        "stacked": {
            "years": COMPLETE_YEARS,
            "series": [{"name": name, "data": [families["legacy", y][name] for y in COMPLETE_YEARS]}
                       for name in FAMILY_ORDER],
        },
        "y2019": year_slice("legacy", 2019), "y2020": year_slice("legacy", 2020),
        "y2025": year_slice("legacy", 2025), "y2026_ytd": year_slice("legacy", 2026),
        "hour_2025": clock("hour", range(24)), "weekday_2025": clock("weekday", range(7)),
        "month_2025": clock("month", range(1, 13)),
        "neighborhoods_2025": _ranking(Counter(r["neighborhood"] for r in y2025)),
        "families_2025": _ranking(f25), "top_types_2025": _ranking(types),
        "on_time_2025": _sla(y2025), "district_profile_2025": districts,
        "repeat_streets_2025": _ranking(streets),
        "new_system_2026": year_slice("new", 2026),
        "overlap_311": {
            "caption": "The 311 counts are legacy requests opened in 2025. Keep them separate from citations.",
            "source": "311-service-requests/outputs/311_briefing_stats.json",
            "y2025_n": len(y2025),
            "y2025_pothole_repair_requests": types["Request for Pothole Repair"],
            "y2025_improper_trash_storage_requests": types["Improper Storage of Trash (Barrels)"],
            "y2025_ce_collection_requests": types["CE Collection"],
            "y2025_street_cleaning_requests": types["Requests for Street Cleaning"],
            "y2025_lights_signs_family": f25["Lights / signs"], "y2025_snow_family": f25["Snow"],
        },
    }


def fetch_311(resource_id: str, dest: Path) -> Path:
    try:
        return download_dump(resource_id, dest)
    except urllib.error.HTTPError:
        if dest.exists() and dest.stat().st_size == 0:
            dest.unlink()
        url = DATASET_DOWNLOAD.format(id=resource_id)
        dest.parent.mkdir(parents=True, exist_ok=True)
        return download_file(url, dest)


def main() -> None:
    legacy_paths = []
    for year, rid in LEGACY_IDS.items():
        dest = DOWNLOADS / f"311-legacy-{year}.csv"
        print(f"fetch {dest.name}", flush=True)
        fetch_311(rid, dest)
        legacy_paths.append(dest)
    new_dest = DOWNLOADS / "311-new-system.csv"
    print(f"fetch {new_dest.name}", flush=True)
    fetch_311(NEW_IDS["new"], new_dest)
    quality = Counter()
    rows = load_unified(legacy_paths, [new_dest], quality)
    briefing = briefing_from_rows(rows, quality, check_coverage=True)
    (OUT / "311_briefing_stats.json").write_text(json.dumps(briefing, indent=2))
    print(json.dumps({
        "quality": briefing["quality"],
        "date_span": briefing["date_span"],
        "y2019": briefing["y2019"],
        "y2020": briefing["y2020"],
        "y2025": briefing["y2025"],
        "y2026_ytd": briefing["y2026_ytd"],
        "new_system_2026": briefing["new_system_2026"],
        "on_time_2025": briefing["on_time_2025"],
    }, indent=2))
    print("\nby_year", briefing["by_year"])
    print("\nfamilies_2025", briefing["families_2025"][:8])
    print("\nneighborhoods_2025", briefing["neighborhoods_2025"][:8])


if __name__ == "__main__":
    main()
