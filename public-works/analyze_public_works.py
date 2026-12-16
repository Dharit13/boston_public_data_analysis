#!/usr/bin/env python3
"""Collapse Code Enforcement tickets and produce a Public Works briefing."""
from __future__ import annotations

import csv
import json
import hashlib
import re
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

from audit_pw_dump import (
    CITATION_CSV,
    CITATION_ID,
    LIGHT_CSV,
    LIGHT_ID,
    SNOW_CSV,
    SNOW_ID,
    WORKZONE_CSV,
    WORKZONE_ID,
    _norm_cat,
    citation_identity,
    exact_dup_key,
)
from build_pw_code_table import TABLE_PATH, family_for_code
from common import OUT, ZIP_NEIGHBORHOOD, download_dump, parse_dt, strip_null

REPO = Path(__file__).resolve().parent
COMPLETE_YEARS = list(range(2012, 2026))
YEAR_MIN = 2008
YEAR_MAX = 2026

QUALITY_NOTE = (
    "Group by ticket number, falling back to case number when absent. Exclude identities with any Void. "
    "Reused ticket numbers stay grouped and are flagged. Dates use the first observed status timestamp, "
    "a proxy for issuance. Open means latest status Open, including ties. "
    "The work-zone charts count all source rows, including multiple sites per permit. "
    "Separate snapshots and 311 requests from ticket totals."
)


def parse_fine(raw: str) -> float:
    text = strip_null(raw)
    if text == "":
        return 0.0
    text = text.replace("$", "").replace(",", "")
    try:
        return float(text)
    except ValueError as exc:
        raise ValueError(f"Invalid citation amount: {raw!r}") from exc


def zip5_of(raw: str) -> str:
    digits = "".join(ch for ch in strip_null(raw) if ch.isdigit())
    if len(digits) >= 5:
        return digits[:5]
    if len(digits) == 4:
        return digits.zfill(5)
    return ""


def _load_table() -> list[dict]:
    if TABLE_PATH.is_file():
        return json.loads(TABLE_PATH.read_text())
    # An isolated replay may omit the optional table rebuild. Use the reviewed
    # release mapping in that case, never a synthetic fixture.
    return json.loads((REPO / "pw_code_table.json").read_text())


_TABLE = _load_table()


def family_of(code: str, description: str) -> str:
    return family_for_code(code, description, _TABLE)


def _overlap_311() -> dict:
    # Replays may point both analyses at the same isolated output directory.
    path = OUT / "311_briefing_stats.json"
    if not path.is_file():
        path = REPO.parent / "311-service-requests" / "outputs" / path.name
    return json.loads(path.read_text())["overlap_311"]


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


def _ranking(counter: Counter) -> list[dict]:
    """Keep all named groups. The site controls the number visible at a time."""
    return [
        {"label": k, "value": v}
        for k, v in sorted(counter.items(), key=lambda x: (-x[1], x[0]))
        if k
    ]


def _in_span(dt: datetime) -> bool:
    return YEAR_MIN <= dt.year <= YEAR_MAX


def load_citations(path: Path) -> tuple[list[dict], list[dict], dict]:
    quality: Counter = Counter()
    seen_dup: set[tuple] = set()
    grouped: dict[str, list[dict]] = defaultdict(list)
    first = last = None
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        for raw in csv.DictReader(handle):
            quality["citation_raw"] += 1
            ident = citation_identity(raw)
            if not ident:
                quality["citation_no_id"] += 1
                continue
            key = exact_dup_key(raw)
            if key in seen_dup:
                quality["citation_exact_dup"] += 1
                continue
            seen_dup.add(key)
            grouped[ident].append(raw)
    tickets: list[dict] = []
    charges: list[dict] = []
    extra_cases_by_year = Counter()
    for ident, rows in grouped.items():
        case_ids = {strip_null(r.get("case_no")) for r in rows} - {""}
        if len(case_ids) > 1:
            quality["multiple_case_ids"] += 1
        statuses = [strip_null(r.get("status")) for r in rows]
        if any(s.lower() == "void" for s in statuses):
            quality["void_tickets"] += 1
            continue
        dated: list[tuple[datetime, dict]] = []
        for row in rows:
            dt = parse_dt(row.get("status_dttm", ""))
            if dt is None or not _in_span(dt):
                continue
            dated.append((dt, row))
        if not dated:
            quality["citation_drop"] += 1
            continue
        # Use a stable tie-breaker for the address and the first value per ticket/code.
        if len(dated) > 1:
            dated.sort(key=lambda pair: (pair[0], pair[1].get("case_no", ""), pair[1].get("_id", "")))
        issued = dated[0][0]
        if len(case_ids) > 1:
            # Keep the void rule fixed. Count the first status of each additional
            # nonblank case within this retained ticket as a sensitivity check.
            seen_cases = set()
            for dt, row in dated:
                case = strip_null(row.get("case_no"))
                if case and case not in seen_cases:
                    if seen_cases:
                        extra_cases_by_year[str(dt.year)] += 1
                    seen_cases.add(case)
        if issued.year != dated[-1][0].year:
            quality["multiple_years"] += 1
        latest_dt = max(dt for dt, _row in dated)
        latest_status = ""
        for dt, row in dated:
            status = strip_null(row.get("status"))
            if dt < latest_dt:
                continue
            if not latest_status or status.lower() == "open":
                latest_status = status
        if first is None or issued < first:
            first = issued
        if last is None or issued > last:
            last = issued
        by_code: dict[str, dict] = {}
        street = ""
        zip5 = ""
        for dt, row in dated:
            code = strip_null(row.get("code"))
            if code and code not in by_code:
                by_code[code] = row
            if not street:
                street = strip_null(row.get("violation_street"))
            if not zip5:
                zip5 = zip5_of(row.get("violation_zip", ""))
        families = []
        fine_total = 0.0
        seen_fam = set()
        for code, row in by_code.items():
            desc = strip_null(row.get("description"))
            family = family_of(code, desc)
            fine = parse_fine(row.get("value", ""))
            fine_total += fine
            charges.append({
                "ticket": ident,
                "year": issued.year,
                "code": code,
                "description": desc,
                "family": family,
                "fine": fine,
            })
            if family not in seen_fam:
                seen_fam.add(family)
                families.append(family)
        if issued.year < 2012:
            quality["pre2012"] += 1
        quality["citation_tickets"] += 1
        tickets.append({
            "ticket": ident,
            "year": issued.year,
            "month": issued.month,
            "hour": issued.hour,
            "weekday": issued.weekday(),
            "status": latest_status,
            "zip": zip5,
            "neighborhood": ZIP_NEIGHBORHOOD.get(zip5, ""),
            "street": street,
            "fine": round(fine_total, 2),
            "families": tuple(families),
        })
    out = dict(quality)
    out["extra_cases_by_year"] = dict(sorted(extra_cases_by_year.items()))
    if first is not None and last is not None:
        out["citation_min"] = first.date().isoformat()
        out["citation_max"] = last.date().isoformat()
    return tickets, charges, out


# The frozen retrieval date is pinned to the exact bytes verified in the release.
WORKZONE_SNAPSHOT = {
    "e02c40000219cda568298bd4c2a0441ff4480ebe9c591aa4ce6c21c8d1368d94": ("2026-12-16", "2026-12-16"),
    "10affaf38833ddb484587b24ea0ad05889142af34519371b0d9b6211c8d12913": ("2026-09-01", None),
    "b896a60c4bd4c7be6cb45e545094605f07ca2f75ee9ec098ae2ae477f2f25be2": ("2026-12-16", "2026-12-15"),
}


def load_workzones(path: Path) -> tuple[list[dict], dict]:
    """Count sites at source-row grain and audit agreement across permit strings."""
    rows = []
    categories = defaultdict(set)
    neighborhoods = defaultdict(set)
    placeholders = blanks = 0
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            permit = strip_null(raw.get("Permit") or raw.get("permit"))
            cat = _norm_cat(raw.get("Project_Category") or raw.get("project_category") or "") or "Unspecified"
            nb = strip_null(raw.get("Neighborhood")) or "Unspecified"
            if permit:
                categories[permit].add(cat)
                neighborhoods[permit].add(nb)
                if re.fullmatch(r"SINKHOLE|STATE PERMIT|(?:EMER|EXCA)-0*", permit, re.IGNORECASE):
                    placeholders += 1
            else:
                blanks += 1
            rows.append({"permit": permit, "category": cat, "neighborhood": nb,
                         "street": strip_null(raw.get("Street"))})
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    as_of, modified = WORKZONE_SNAPSHOT.get(digest, (None, None))
    sidecar = path.with_suffix(".retrieval.json")
    if as_of is None and sidecar.is_file():
        meta = json.loads(sidecar.read_text())
        if meta["sha256"] == digest:
            as_of = date.fromisoformat(meta["retrieved"]).isoformat()
    return rows, {
        "workzone_raw": len(rows), "workzone_identifiers": len(categories),
        "workzone_blank_rows": blanks, "workzone_placeholder_rows": placeholders,
        "workzone_multiple_categories": sum(len(v) > 1 for v in categories.values()),
        "workzone_multiple_neighborhoods": sum(len(v) > 1 for v in neighborhoods.values()),
        "workzone_as_of": as_of, "workzone_source_modified": modified, "workzone_sha256": digest,
    }


def load_streetlights(path: Path) -> tuple[list[dict], dict]:
    quality: Counter = Counter()
    coordinates = set()
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        for raw in csv.DictReader(handle):
            quality["streetlight_raw"] += 1
            lat = strip_null(raw.get("Lat") or raw.get("lat"))
            lon = strip_null(raw.get("Long") or raw.get("Lon") or raw.get("long"))
            if lat and lon:
                quality["streetlight_n"] += 1
                coordinates.add((float(lat), float(lon)))
    quality["streetlight_distinct_coordinates"] = len(coordinates)
    return [], dict(quality)


def load_snow_routes(path: Path) -> tuple[list[dict], dict]:
    quality: Counter = Counter()
    names: set[str] = set()
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        for raw in csv.DictReader(handle):
            quality["snow_raw"] += 1
            name = strip_null(raw.get("FULL_NAME"))
            if name:
                names.add(name)
    out = dict(quality)
    out["snow_street_names"] = len(names)
    return [], out


def _year_slice(rows: list[dict], year: int, last: str) -> dict:
    n = len(rows)
    hours = Counter(r["hour"] for r in rows)
    peak = max(range(24), key=lambda h: hours.get(h, 0)) if n else 0
    quiet = min(range(24), key=lambda h: hours.get(h, 0)) if n else 0
    return {
        "n": n,
        "per_day": _per_day(n, year, last),
        "peak_hour": peak,
        "quiet_hour": quiet,
        "fines": round(sum(r["fine"] for r in rows), 2),
    }


def briefing_from_rows(
    tickets: list[dict],
    charges: list[dict],
    workzones: list[dict],
    lights: list[dict],
    quality: dict,
) -> dict:
    last = quality.get("citation_max") or ""
    y2019 = [r for r in tickets if r["year"] == 2019]
    y2020 = [r for r in tickets if r["year"] == 2020]
    y2025 = [r for r in tickets if r["year"] == 2025]
    y2026 = [r for r in tickets if r["year"] == 2026]
    # Leave the partially observed month out of the like-for-like comparison.
    through_month = date.fromisoformat(last).month - 1 if last.startswith("2026-") else 0

    def matched(rows):
        selected = [r for r in rows if r["month"] <= through_month]
        months = Counter(r["month"] for r in selected)
        return {
            "n": len(selected),
            "fines": round(sum(r["fine"] for r in selected), 2),
            "monthly": [months[m] for m in range(1, through_month + 1)],
        }

    year_n = Counter(r["year"] for r in tickets)
    by_year = [{"year": y, "n": year_n[y]} for y in COMPLETE_YEARS]

    # load_citations retains each family once per ticket, even if multiple
    # codes on that ticket fall in the same family. Fines still use each code.
    fam_counts: dict[int, Counter] = defaultdict(Counter)
    for ticket in tickets:
        if ticket["year"] in COMPLETE_YEARS:
            fam_counts[ticket["year"]].update(ticket["families"])
    overall = Counter()
    for year in COMPLETE_YEARS:
        overall.update(fam_counts[year])
    family_names = sorted(overall, key=lambda name: (-overall[name], name))
    stacked_families = {
        "years": COMPLETE_YEARS,
        "series": [
            {"name": name, "data": [fam_counts[y][name] for y in COMPLETE_YEARS]}
            for name in family_names
        ],
    }

    charges_2025 = [c for c in charges if c["year"] == 2025]
    fam_2025 = fam_counts[2025]
    observed_codes = defaultdict(set)
    codes_2025 = Counter((c["code"], c["description"]) for c in charges_2025)
    fine_fam = Counter()
    for c in charges_2025:
        fine_fam[c["family"]] += c["fine"]
        observed_codes[c["family"]].add(c["code"])

    open_rows = [r for r in tickets if r["status"].lower() == "open"]
    wz_cat = Counter(w["category"] for w in workzones)
    wz_nb = Counter(w["neighborhood"] for w in workzones)
    light_n = quality.get("streetlight_n") or len(lights)
    snow_n = quality.get("snow_raw") or 0

    quality_out = dict(quality)
    quality_out["note"] = QUALITY_NOTE

    n19 = len(y2019)
    n25 = len(y2025)
    return {
        "quality": quality_out,
        "date_span": {
            "min": quality.get("citation_min") or "",
            "max": quality.get("citation_max") or "",
        },
        "years": COMPLETE_YEARS,
        "by_year": by_year,
        "stacked_families": stacked_families,
        "y2019": _year_slice(y2019, 2019, last),
        "y2020": _year_slice(y2020, 2020, last),
        "y2025": _year_slice(y2025, 2025, last),
        "y2026_ytd": _year_slice(y2026, 2026, last),
        "matched_months": {"through_month": through_month, "y2025": matched(y2025), "y2026": matched(y2026)},
        "hour_2025": [Counter(r["hour"] for r in y2025).get(h, 0) for h in range(24)],
        "weekday_2025": [Counter(r["weekday"] for r in y2025).get(d, 0) for d in range(7)],
        "month_2025": [Counter(r["month"] for r in y2025).get(m, 0) for m in range(1, 13)],
        "neighborhoods_2025": _ranking(Counter(r["neighborhood"] for r in y2025)),
        "streets_2025": _ranking(Counter(r["street"] for r in y2025)),
        "families_2025": _ranking(fam_2025),
        "family_codes_2025": {
            family: sorted(codes, key=lambda code: (len(re.sub(r"\D", "", code)), code))
            for family, codes in sorted(observed_codes.items())
        },
        "top_codes_2025": [
            {"code": code, "description": desc, "n": n}
            for (code, desc), n in sorted(
                codes_2025.items(), key=lambda pair: (-pair[1], pair[0])
            )
        ],
        "fines_2025": {
            "total": round(sum(r["fine"] for r in y2025), 2),
            "by_family": [
                {"label": k, "value": round(v, 2)}
                for k, v in sorted(fine_fam.items(), key=lambda pair: (-pair[1], pair[0]))
                if k
            ],
        },
        "open_caseload": {
            "n": len(open_rows),
            "neighborhoods": _ranking(Counter(r["neighborhood"] for r in open_rows)),
        },
        "workzones": {
            "rows": len(workzones),
            "identifiers": quality.get("workzone_identifiers", 0),
            "blank_rows": quality.get("workzone_blank_rows", 0),
            "placeholder_rows": quality.get("workzone_placeholder_rows", 0),
            "multiple_categories": quality.get("workzone_multiple_categories", 0),
            "multiple_neighborhoods": quality.get("workzone_multiple_neighborhoods", 0),
            "as_of": quality.get("workzone_as_of"),
            "source_modified": quality.get("workzone_source_modified"),
            "categories": _ranking(wz_cat),
            "neighborhoods": _ranking(wz_nb),
        },
        "streetlights": {
            "n": light_n,
            "distinct_coordinates": quality.get("streetlight_distinct_coordinates", 0),
            "vintage_caption": (
                "Streetlight inventory records dated 2016-12-11. "
                "Outages are reported separately through 311."
            ),
        },
        "snow_routes": {
            "n": snow_n,
            "street_names": quality.get("snow_street_names") or 0,
            "grain": "One row per snow-emergency route segment.",
        },
        "overlap_311": _overlap_311(),
        "vs_2019": {
            "n2019": n19,
            "n2025": n25,
            "tickets_pct": round(100.0 * (n25 - n19) / n19, 1) if n19 else 0.0,
        },
    }


def main() -> None:
    print(f"fetch {CITATION_CSV.name}", flush=True)
    download_dump(CITATION_ID, CITATION_CSV)
    print(f"fetch {WORKZONE_CSV.name}", flush=True)
    download_dump(WORKZONE_ID, WORKZONE_CSV)
    print(f"fetch {LIGHT_CSV.name}", flush=True)
    download_dump(LIGHT_ID, LIGHT_CSV)
    print(f"fetch {SNOW_CSV.name}", flush=True)
    download_dump(SNOW_ID, SNOW_CSV)
    tickets, charges, q = load_citations(CITATION_CSV)
    workzones, wq = load_workzones(WORKZONE_CSV)
    lights, lq = load_streetlights(LIGHT_CSV)
    _snow, sq = load_snow_routes(SNOW_CSV)
    briefing = briefing_from_rows(tickets, charges, workzones, lights, {**q, **wq, **lq, **sq})
    dest = OUT / "pw_stats.json"
    dest.write_text(json.dumps(briefing, indent=2))
    print(json.dumps({
        "quality": {
            "citation_raw": briefing["quality"].get("citation_raw"),
            "citation_tickets": briefing["quality"].get("citation_tickets"),
            "citation_exact_dup": briefing["quality"].get("citation_exact_dup"),
            "void_tickets": briefing["quality"].get("void_tickets"),
            "pre2012": briefing["quality"].get("pre2012"),
            "citation_min": briefing["quality"].get("citation_min"),
            "citation_max": briefing["quality"].get("citation_max"),
        },
        "y2019": briefing["y2019"],
        "y2020": briefing["y2020"],
        "y2025": briefing["y2025"],
        "y2026_ytd": briefing["y2026_ytd"],
        "vs_2019": briefing["vs_2019"],
        "open_caseload": briefing["open_caseload"]["n"],
        "families_2025": briefing["families_2025"],
        "top_codes_2025": briefing["top_codes_2025"][:6],
        "neighborhoods_2025": briefing["neighborhoods_2025"][:8],
        "workzones": {
            "identifiers": briefing["workzones"]["identifiers"],
            "rows": briefing["workzones"]["rows"],
            "as_of": briefing["workzones"]["as_of"],
            "categories": briefing["workzones"]["categories"],
        },
        "streetlights": briefing["streetlights"],
        "snow_routes": briefing["snow_routes"],
        "overlap_311": {
            "y2025_pothole_repair_requests": briefing["overlap_311"]["y2025_pothole_repair_requests"],
            "y2025_n": briefing["overlap_311"].get("y2025_n"),
        },
    }, indent=2))
    print(f"wrote {dest}", flush=True)


if __name__ == "__main__":
    main()
