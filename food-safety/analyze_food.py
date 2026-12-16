#!/usr/bin/env python3
"""Clean food establishment inspections and active licenses; produce briefing stats."""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from common import DOWNLOADS, OUT, ZIP_NEIGHBORHOOD, download_dump, parse_dt, strip_null

INSPECT_ID = "4582bec6-2b4f-4f9e-bc55-cbaa73117f4c"
LICENSE_ID = "f1e13724-284d-478c-b8bc-ef042aa5b70b"
COMPLETE_YEARS = list(range(2012, 2026))
YEAR_MIN = 2006
YEAR_MAX = 2026

PASS_RESULTS = frozenset({"HE_Pass", "HE_Filed"})
FAIL_RESULTS = frozenset({
    "HE_Fail",
    "HE_FailExt",
    "Fail",
    "Failed",
    "HE_FAILNOR",
})
# Temporary suspension / voluntary or emergency closure — not fail codes.
SEVERE_OPS = frozenset({"HE_TSOP", "HE_VolClos", "HE_Closure"})
STAR_LEVELS = ("*", "**", "***")
SEV_MAJOR = "major"
SEV_MINOR = "minor_only"
SEV_UNSTARRED = "unstarred"
SEV_LABEL = {
    SEV_MAJOR: "Major",
    SEV_MINOR: "Minor-only",
    SEV_UNSTARRED: "Unstarred",
}
ALWAYS_PASS_MIN = 2
CAUTIOUS_MAJOR_MIN = 2
REPEAT_YEAR_MIN = 2
PLACE_DETAIL_YEARS = (2019, 2024, 2025)

CAT_FOOD_DRINKS = "Food and drinks"
CAT_TAKEOUT = "Take-out"
CAT_RETAIL = "Retail food"
CAT_MOBILE = "Mobile food"
CAT_ICE = "Ice cream"
CAT_CAFE = "Cafe"
CAT_PHARMACY = "Pharmacy"
CAT_GROCERY = "Grocery"
CAT_VARIETY = "Variety / general merchandise"
CAT_CULTURAL = "Cultural / attraction"
CAT_SCHOOL = "School"
CAT_HOSPITAL = "Hospital"
CAT_HOTEL = "Hotel"
CAT_OTHER = "Other / unclassified"
CODED_CAT = {
    "FS": CAT_FOOD_DRINKS,
    "FT": CAT_TAKEOUT,
    "RF": CAT_RETAIL,
    "MFW": CAT_MOBILE,
}
OVERLAY_ORDER = (
    CAT_ICE,
    CAT_CULTURAL,
    CAT_HOSPITAL,
    CAT_HOTEL,
    CAT_SCHOOL,
    CAT_CAFE,
    CAT_PHARMACY,
    CAT_GROCERY,
    CAT_VARIETY,
    CAT_FOOD_DRINKS,
    CAT_TAKEOUT,
    CAT_RETAIL,
    CAT_MOBILE,
    CAT_OTHER,
)
# Hospital / School / Cultural / Hotel use the same ranking math as ice cream.
# Caption those rows as kitchen/cafeteria records, not a skip-the-hospital list.
INSTITUTION_CATS = frozenset(
    {CAT_HOSPITAL, CAT_SCHOOL, CAT_CULTURAL, CAT_HOTEL}
)
RANKING_CATS = frozenset(lab for lab in OVERLAY_ORDER if lab != CAT_OTHER)
RANKING_ORDER = tuple(lab for lab in OVERLAY_ORDER if lab in RANKING_CATS)
ACTIVE_STATUS = "Active"

_ICE_RE = re.compile(
    r"\b(ice\s*cream|gelato|frozen\s+yogurt|frozen\s+dessert|fro-?yo|yoghurt\s+shop|\w*creamery)\b",
    re.I,
)
_AT_ABBREV_RE = re.compile(r"\s+at\s+(?:[A-Za-z]\.?\s*){1,3}$", re.I)
_PAREN_TAG_RE = re.compile(r"\s*\([^)]*\)\s*$")
# Trailing legal forms only (ISO 20275 / cleanco-style). Do not strip bare
# Company/Co — those are often the trade name (Atlantic Fish Company).
_LEGAL_SUFFIX_RE = re.compile(
    r"(?:,|\s)+((?:incorporated|inc|l\.l\.c|llc|l\s+l\s+c|corporation|corp|"
    r"ltd|limited)\.?)\s*(?:[ivx]{1,4}|\d+)?\s*$",
    re.I,
)
_PLACE_WORD_RE = re.compile(
    r"(?ix)\b("
    r"hospital|hotel|college|university|univ|school|institute|"
    r"medical|centre|center|"
    r"street|avenue|blvd|boulevard|"
    r"circle|square|plaza|broadway|park|wharf|hall|"
    r"market|supermarket|airport|station|mbta|library|"
    r"theater|theatre|museum|church|beach|island|golf|"
    r"garden|greenway|fitness|club|bank|kiosk|"
    r"floor|bldg|building|tower|lobby|pavilion|"
    r"convention|courthouse|track|farm|logan|"
    r"marriott|hilton|westin|sheraton|hyatt|aloft|"
    r"common|walgreens|childrens?"
    r")\b"
)
_STREET_END_RE = re.compile(
    r"(?i)\b(?:street|st|avenue|ave|road|rd|blvd|boulevard|"
    r"circle|square|plaza|broadway|park|wharf)\.?$"
)
_GENERIC_HOST_KITCHEN_RE = re.compile(
    r"(?ix)^(?:the\s+)?("
    r"patient\s+dining|basement\s+dining|"
    r"dining\s+hall|dining\s+room|"
    r"cafeteria|canteen|"
    r"\d+(?:st|nd|rd|th)\s+floor|"
    r"kitchen"
    r")$"
)
_SCHOOL_HOST_RE = re.compile(
    r"(?i)\b(bhcc|rcc|umass|berklee|emerson|simmons|suffolk|wentworth|"
    r"lesley|wheelock|harvard|northeastern|massart|mass\s*art)\b"
)
_HOSPITAL_HOST_RE = re.compile(
    r"(?i)\b(bidmc|mgh|bmc|spaulding|faulkner|children'?s)\b"
)
WEB_ICE_PATH = Path(__file__).resolve().parent / "ice_cream_web_matches.json"
WEB_GROCERY_PATH = Path(__file__).resolve().parent / "grocery_web_matches.json"
WEB_VARIETY_PATH = Path(__file__).resolve().parent / "variety_web_matches.json"
_web_ice_override: set[str] | None = None
_web_ice_file_cache: set[str] | None = None
_web_grocery_override: set[str] | None = None
_web_grocery_file_cache: set[str] | None = None
_web_variety_override: set[str] | None = None
_web_variety_file_cache: set[str] | None = None
_CULTURAL_RE = re.compile(
    r"\b(museum|aquarium|zoo|botanical\s+gardens?|stadium|fenway\s+park)\b",
    re.I,
)
_SCHOOL_STREET_RE = re.compile(r"\bschool\s+st(?:reet|\.)?\b", re.I)
_SCHOOL_RE = re.compile(
    r"\b(high\s+school|elementary\s+school|middle\s+school|university|college)\b",
    re.I,
)
_SCHOOL_WORD_RE = re.compile(r"\bschool\b", re.I)
_HOSPITAL_RE = re.compile(r"\b(hospital|medical\s+center)\b", re.I)
_HOTEL_RE = re.compile(
    r"\b(hotel|marriott|hilton|hyatt|sheraton|westin|aloft)\b",
    re.I,
)
_CAFE_RE = re.compile(
    r"\b(caf[eé]|coffeehouse|coffee\s+bar|coffee\s+shop|espresso|coffee)\b",
    re.I,
)
_PHARMACY_RE = re.compile(
    r"\b(pharmacy|drugstore|drug\s+store|walgreens?|rite\s+aid|cvs)\b",
    re.I,
)
_GROCERY_RE = re.compile(
    r"\b(grocery|supermarket|super\s+market)\b",
    re.I,
)
# NAICS 2022 455219 (dollar / variety chains) and 455211 (supercenters).
# Distinctive phrases from the dump audit plus the same class (Five Below,
# Big Lots) even when Boston has no row. Not the word "dollar", not
# neighborhood "X Variety" corner stores, not Target Pizza.
_VARIETY_GM_RE = re.compile(
    r"(?ix)(?:"
    r"\b(?:dollar\s+tree|family\s+dollar|dollar\s+general|"
    r"five\s+below|big\s+lots|amazon\s+fresh)\b"
    r"|"
    r"\bwal\s*marts?\b"
    r"|"
    r"\btargets?\s+(?:store|storeno|no\.?|depot|t[- ]?\d)"
    r")"
)
_VARIETY_GM_EXACT_RE = re.compile(r"(?ix)^(?:targets?|wal\s*marts?)$")
_GM_STORE_SUFFIX_RE = re.compile(r"(?ix)^(store|storeno|no|depot|t\d|\d)")

QUALITY_NOTE = (
    "Group result rows by license and local timestamp to the second, retaining UTC offsets. "
    "Boston time applies to offset-aware timestamps. Keep naive timestamps as supplied. "
    "Conflicting results at the same key are flagged and excluded from pass/fail comparisons. "
    "Pass/fail outcomes use HE_Pass and HE_Filed for passes, and HE_Fail, HE_FailExt, "
    "Fail, Failed and HE_FAILNOR for failures. Other results remain in the event counts. "
    "Aggregate license histories use status at extraction. Active licenses in the separate "
    "snapshot have a different scope. Name-based categories are analytical overlays."
)


def _at_tokens(text: str) -> list[str]:
    return [tok for tok in re.split(r"[^\w]+", strip_null(text)) if tok]


def _at_is_location(left: str, right: str) -> bool:
    """True when @ marks a site (street/hospital/hotel/college), not a trade name."""
    right_s = right.strip()
    left_s = left.strip()
    if not right_s or not left_s:
        return False
    if re.search(r"\d", right_s):
        return True
    if _PLACE_WORD_RE.search(right_s) or _STREET_END_RE.search(right_s):
        return True
    if _SCHOOL_HOST_RE.search(right_s) or _HOSPITAL_HOST_RE.search(right_s):
        return True
    right_toks = _at_tokens(right_s)
    left_toks = [tok for tok in _at_tokens(left_s) if tok.casefold() != "the"]
    if len(right_toks) >= 3:
        return True
    if len(left_toks) >= 2:
        return True
    return False


def split_at_location(business: str) -> tuple[str, str]:
    """Split trade name from an @ location suffix. Keep trade-name @ (A @ Time)."""
    text = strip_null(business)
    idx = text.find("@")
    if idx < 0:
        return text, ""
    left, right = text[:idx], text[idx + 1 :]
    if _at_is_location(left, right):
        return left.strip(), right.strip()
    return text, ""


def _is_generic_host_kitchen(trade: str) -> bool:
    core = " ".join(strip_null(trade).split())
    return bool(_GENERIC_HOST_KITCHEN_RE.match(core))


def zip5_of(raw: str) -> str:
    digits = "".join(ch for ch in strip_null(raw) if ch.isdigit())
    if len(digits) >= 5:
        return digits[:5]
    if len(digits) == 4:
        return digits.zfill(5)
    return ""


def is_fail(raw: str) -> bool:
    return strip_null(raw) in FAIL_RESULTS


def is_place_visit(row) -> bool:
    """Return true for an affirmative pass or a reported failure."""
    result = strip_null(row.get("result", "") if isinstance(row, dict) else row)
    return result in PASS_RESULTS or result in FAIL_RESULTS


def fail_severity(stars: dict) -> str:
    """Maximum star band among rows explicitly marked Fail on a failed event."""
    if stars.get("**") or stars.get("***"):
        return SEV_MAJOR
    if stars.get("*"):
        return SEV_MINOR
    return SEV_UNSTARRED


def viol_star(raw: str) -> str:
    text = strip_null(raw)
    if text in STAR_LEVELS:
        return text
    return ""


def _strip_affixes(text: str) -> str:
    text, _loc = split_at_location(text)
    changed = True
    while changed:
        changed = False
        new = _PAREN_TAG_RE.sub("", text).rstrip(" ,")
        if new != text:
            text, changed = new, True
        new = _LEGAL_SUFFIX_RE.sub("", text).rstrip(" ,")
        if new != text:
            text, changed = new, True
    text = _AT_ABBREV_RE.sub("", text).rstrip(" ,")
    return " ".join(text.split())


def _fuse_initials(tokens: list[str]) -> list[str]:
    out: list[str] = []
    buf = ""
    for tok in tokens:
        if len(tok) == 1 and tok.isalpha():
            buf += tok
            continue
        if buf:
            out.append(buf)
            buf = ""
        out.append(tok)
    if buf:
        out.append(buf)
    return out


def normalize_name(business: str) -> str:
    text = _strip_affixes(business).casefold()
    text = text.replace("&", " ").replace("+", " ")
    text = re.sub(r"\band\b", " ", text)
    text = text.replace("'", "").replace("’", "")
    text = re.sub(r"(?<=[a-z0-9])no\.\s*(?=\d)", " no ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    tokens = [tok for tok in text.split() if tok]
    if tokens and tokens[0] == "the":
        tokens = tokens[1:]
    return " ".join(_fuse_initials(tokens))


def brand_key(business: str) -> str:
    return normalize_name(business)


def brand_compact(business: str) -> str:
    return brand_key(business).replace(" ", "")


def _web_ice_hit(compact: str, keys: set[str]) -> bool:
    if not compact:
        return False
    if compact in keys:
        return True
    if compact.endswith("s") and compact[:-1] in keys:
        return True
    return compact + "s" in keys


def _title_case_name(stripped: str) -> str:
    out: list[str] = []
    for word in stripped.split():
        if word in {"&", "+", "@"}:
            out.append(word)
            continue
        if re.fullmatch(r"(?:[A-Za-z]\.){1,4}", word):
            out.append(word.upper())
            continue
        core = word.rstrip(".")
        if len(core) <= 2 and core.isalpha():
            out.append(core.upper())
            continue
        out.append(word.capitalize())
    return " ".join(out)


def name_display(business: str) -> str:
    stripped = _strip_affixes(business)
    if not stripped:
        return strip_null(business)
    letters = [ch for ch in stripped if ch.isalpha()]
    if letters and (sum(ch.isupper() for ch in letters) / len(letters)) >= 0.72:
        return _title_case_name(stripped)
    return stripped


def set_web_ice_names(names: list[str] | None) -> None:
    global _web_ice_override, _web_ice_file_cache
    if names is None:
        _web_ice_override = None
        _web_ice_file_cache = None
    else:
        _web_ice_override = {brand_compact(n) for n in names if n.strip()}


def _load_web_ice_compact(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    raw = json.loads(path.read_text())
    names = raw.get("names", [])
    keys: set[str] = set()
    for item in names:
        label = item.get("name", "") if isinstance(item, dict) else str(item)
        compact = brand_compact(label)
        if compact:
            keys.add(compact)
    return keys


def _web_ice_compact() -> set[str]:
    global _web_ice_file_cache
    if _web_ice_override is not None:
        return _web_ice_override
    if _web_ice_file_cache is None:
        _web_ice_file_cache = _load_web_ice_compact(WEB_ICE_PATH)
    return _web_ice_file_cache


def set_web_grocery_names(names: list[str] | None) -> None:
    global _web_grocery_override, _web_grocery_file_cache
    if names is None:
        _web_grocery_override = None
        _web_grocery_file_cache = None
    else:
        _web_grocery_override = {brand_key(n) for n in names if n.strip()}


def _load_web_grocery_keys(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    raw = json.loads(path.read_text())
    names = raw.get("names", [])
    keys: set[str] = set()
    for item in names:
        label = item.get("name", "") if isinstance(item, dict) else str(item)
        key = brand_key(label)
        if key:
            keys.add(key)
    return keys


def _web_grocery_keys() -> set[str]:
    global _web_grocery_file_cache
    if _web_grocery_override is not None:
        return _web_grocery_override
    if _web_grocery_file_cache is None:
        _web_grocery_file_cache = _load_web_grocery_keys(WEB_GROCERY_PATH)
    return _web_grocery_file_cache


def set_web_variety_names(names: list[str] | None) -> None:
    global _web_variety_override, _web_variety_file_cache
    if names is None:
        _web_variety_override = None
        _web_variety_file_cache = None
    else:
        _web_variety_override = {brand_key(n) for n in names if n.strip()}


def _web_variety_keys() -> set[str]:
    global _web_variety_file_cache
    if _web_variety_override is not None:
        return _web_variety_override
    if _web_variety_file_cache is None:
        _web_variety_file_cache = _load_web_grocery_keys(WEB_VARIETY_PATH)
    return _web_variety_file_cache


def _web_variety_hit(key: str, keys: set[str]) -> bool:
    """Prefix/equality; single-token brands need a store-number suffix, not pizza."""
    if not key:
        return False
    for web in keys:
        if not web:
            continue
        if " " not in web:
            if key == web:
                return True
            if key.startswith(web + " "):
                rest = key[len(web) + 1 :]
                if _GM_STORE_SUFFIX_RE.match(rest):
                    return True
            continue
        if key == web or key.startswith(web + " "):
            return True
        if _consecutive_tokens(key, web):
            return True
        if web.endswith("s"):
            stem = web[:-1].rstrip()
            if stem and (key == stem or key.startswith(stem + " ")):
                return True
        if key.endswith("s"):
            stem = key[:-1].rstrip()
            if stem and (stem == web or stem.startswith(web + " ")):
                return True
    return False


def _web_name_forms(web: str) -> list[str]:
    """Equality/prefix forms, including last-token singular/plural (Star Market/s)."""
    forms = [web]
    toks = web.split()
    if not toks:
        return forms
    last = toks[-1]
    head = toks[:-1]
    if last.endswith("s") and len(last) > 1:
        forms.append(" ".join(head + [last[:-1]]) if head else last[:-1])
    else:
        forms.append(" ".join(head + [last + "s"]) if head else last + "s")
    return [f for f in forms if f]


def _web_brand_key_hit(key: str, keys: set[str]) -> bool:
    if not key:
        return False
    for web in keys:
        if not web:
            continue
        for form in _web_name_forms(web):
            if key == form or key.startswith(form + " "):
                return True
            if _consecutive_tokens(key, form):
                return True
        if web.endswith("s"):
            stem = web[:-1].rstrip()
            if stem and (key == stem or key.startswith(stem + " ")):
                return True
        if key.endswith("s"):
            stem = key[:-1].rstrip()
            if stem and (stem == web or stem.startswith(web + " ")):
                return True
    return False


def is_variety_general_merchandise(business: str) -> bool:
    """True for NAICS variety / general-merchandise chains, not bodegas."""
    name = strip_null(business)
    if not name:
        return False
    key = brand_key(name)
    if _VARIETY_GM_EXACT_RE.match(key):
        return True
    if _VARIETY_GM_RE.search(name) or _VARIETY_GM_RE.search(key):
        return True
    return _web_variety_hit(key, _web_variety_keys())


def _consecutive_tokens(hay: str, needle: str) -> bool:
    h = hay.split()
    n = needle.split()
    if not n or not h or len(n) > len(h):
        return False
    span = len(n)
    for i in range(len(h) - span + 1):
        if h[i : i + span] == n:
            return True
    return False


def _is_pharmacy(norm: str) -> bool:
    text = re.sub(r"\bcvsno\b", "cvs no", norm)
    return bool(_PHARMACY_RE.search(text))


def categorize(business: str, licensecat: str) -> str:
    name = strip_null(business)
    trade, loc = split_at_location(name)
    norm = normalize_name(name)
    coded = CODED_CAT.get(strip_null(licensecat).upper(), CAT_OTHER)
    if (
        _ICE_RE.search(name)
        or _ICE_RE.search(norm)
        or _web_ice_hit(brand_compact(name), _web_ice_compact())
    ):
        return CAT_ICE
    if loc and _is_generic_host_kitchen(trade):
        if (
            _HOSPITAL_RE.search(loc)
            or re.search(r"(?i)\bmedical\s+c(?:en)?t", loc)
            or _HOSPITAL_HOST_RE.search(loc)
        ):
            return CAT_HOSPITAL
        if (
            _SCHOOL_RE.search(loc)
            or re.search(
                r"(?i)\b(?:college|university|univ\.?|school|institute)\b", loc
            )
            or _SCHOOL_HOST_RE.search(loc)
        ):
            return CAT_SCHOOL
    if _CULTURAL_RE.search(norm):
        return CAT_CULTURAL
    if _HOSPITAL_RE.search(norm):
        return CAT_HOSPITAL
    if _HOTEL_RE.search(norm):
        return CAT_HOTEL
    if _SCHOOL_RE.search(norm) or (
        _SCHOOL_WORD_RE.search(norm) and not _SCHOOL_STREET_RE.search(norm)
    ):
        return CAT_SCHOOL
    if _CAFE_RE.search(norm):
        return CAT_CAFE
    if _is_pharmacy(norm):
        return CAT_PHARMACY
    if _GROCERY_RE.search(norm) or _web_brand_key_hit(
        brand_key(name), _web_grocery_keys()
    ):
        return CAT_GROCERY
    if is_variety_general_merchandise(name):
        return CAT_VARIETY
    return coded


def is_citywide_placeholder(address: str) -> bool:
    text = " ".join(strip_null(address).upper().split())
    if not text:
        return False
    if "CITYWIDE" in text:
        return True
    return text in {"1 CITYWIDE ST", "1 CITYWIDE"}


def format_address_display(
    address: str,
    zip5: str = "",
    licenseno: str = "",
) -> str:
    if is_citywide_placeholder(address):
        if licenseno:
            return f"Mobile (citywide) · License {licenseno}"
        return "Mobile (citywide)"
    if address and zip5:
        return f"{address}, {zip5}"
    return address or zip5


def _place_key(row: dict) -> str:
    return row["licenseno"] or f"{row['business']}|{row['address']}|{row['zip']}"


def _license_id(rec: dict) -> str:
    return rec.get("license") or f"{rec['name']}|{rec['address']}|{rec['zip']}"


def _is_major_fail_row(row: dict) -> bool:
    return bool(row.get("fail")) and fail_severity(row.get("stars") or {}) == SEV_MAJOR


def _roll_places(rows: list[dict]) -> dict[str, dict]:
    by: dict[str, dict] = {}
    for row in rows:
        if row.get("result") == "HE_NotReq":
            continue
        key = _place_key(row)
        rec = by.get(key)
        if rec is None:
            rec = {
                "name": row["business"],
                "name_display": name_display(row["business"]),
                "brand_key": brand_key(row["business"]),
                "address": row["address"],
                "zip": row["zip"],
                "license": row["licenseno"],
                "category": categorize(row["business"], row["licensecat"]),
                "licstatus": "",
                "inspections": 0,
                "fails": 0,
                "major_fails": 0,
                "passes": 0,
                "other_events": 0,
                "last_fail_dt": "",
                "last_fail_severity": "",
            }
            by[key] = rec
        if row.get("licstatus") == ACTIVE_STATUS:
            rec["licstatus"] = ACTIVE_STATUS
        if not is_place_visit(row):
            rec["other_events"] += 1
            continue
        rec["inspections"] += 1
        if row["result"] in PASS_RESULTS:
            rec["passes"] += 1
        if row["fail"]:
            rec["fails"] += 1
            if _is_major_fail_row(row):
                rec["major_fails"] += 1
                dtiso = row.get("resultdttm") or ""
                if dtiso >= rec["last_fail_dt"]:
                    rec["last_fail_dt"] = dtiso
                    rec["last_fail_severity"] = SEV_MAJOR
    for rec in by.values():
        n = rec["inspections"]
        rec["fail_rate"] = round(100.0 * rec["fails"] / n, 1) if n else 0.0
    return by


def _public_place(rec: dict, extra: tuple[str, ...] = ()) -> dict:
    rec = dict(rec)
    rec["address_display"] = format_address_display(
        rec["address"], rec["zip"], rec.get("license", "")
    )
    keys = (
        "name",
        "name_display",
        "brand_key",
        "address",
        "address_display",
        "zip",
        "license",
        "category",
        "inspections",
        "passes",
        "other_events",
        "fails",
        "fail_rate",
    ) + extra
    return {k: rec[k] for k in keys if k in rec}


def _is_active_place(rec: dict) -> bool:
    return rec.get("licstatus") == ACTIVE_STATUS


def _split_window_lists(places: list[dict]) -> tuple[list[dict], list[dict]]:
    ranked = [
        p
        for p in places
        if p["category"] in RANKING_CATS and _is_active_place(p)
    ]
    cautious = [
        p for p in ranked if p.get("major_fails", 0) >= CAUTIOUS_MAJOR_MIN
    ]
    cautious.sort(
        key=lambda p: (-p["major_fails"], -p["fails"], p["name"].lower())
    )
    cautious_ids = {_license_id(p) for p in cautious}
    always = [
        p
        for p in ranked
        if p["fails"] == 0
        and p["other_events"] == 0
        and p["passes"] >= ALWAYS_PASS_MIN
        and _license_id(p) not in cautious_ids
    ]
    always.sort(key=lambda p: (-p["inspections"], p["name"].lower()))
    return always, cautious


def place_lists_for_window(places: list[dict]) -> dict:
    """Always-pass and be-cautious for one year window. Same rules every category."""
    always, cautious = _split_window_lists(places)
    extra = ("major_fails", "last_fail_severity")
    by_category: dict[str, dict] = {}
    for lab in RANKING_ORDER:
        subset = [p for p in places if p["category"] == lab]
        cat_always, cat_cautious = _split_window_lists(subset)
        by_category[lab] = {
            "always_pass": [_public_place(p) for p in cat_always[:10]],
            "places_to_avoid": [
                _public_place(p, extra=extra) for p in cat_cautious[:10]
            ],
            "active_with_outcomes": sum(_is_active_place(p) and p["inspections"] > 0 for p in subset),
            "always_pass_n": len(cat_always),
            "repeat_n": len(cat_cautious),
        }
    return {
        "always_pass": always,
        "cautious": cautious,
        "by_category": by_category,
    }


def _window_payload(by: dict[str, dict], ytd: bool) -> dict:
    places = list(by.values())
    lists = place_lists_for_window(places)
    always = lists["always_pass"]
    cautious = lists["cautious"]
    cat_n: Counter = Counter()
    cat_fail: Counter = Counter()
    for p in places:
        cat_n[p["category"]] += p["inspections"]
        cat_fail[p["category"]] += p["fails"]
    category_n = [
        {"label": lab, "inspections": cat_n[lab], "fails": cat_fail[lab]}
        for lab in OVERLAY_ORDER
        if cat_n[lab]
    ]
    extra = ("major_fails", "last_fail_severity")
    return {
        "ytd": ytd,
        "min_pass_inspections": ALWAYS_PASS_MIN,
        "min_major_fails": CAUTIOUS_MAJOR_MIN,
        "always_pass": [_public_place(p) for p in always[:10]],
        "repeat_offenders": [],
        "places_to_avoid": [_public_place(p, extra=extra) for p in cautious[:10]],
        "active_with_outcomes": sum(
            _is_active_place(p) and p["inspections"] > 0 and p["category"] in RANKING_CATS
            for p in places
        ),
        "always_pass_n": len(always),
        "repeat_n": len(cautious),
        "category_n": category_n,
        "by_category": lists["by_category"],
    }


def _insp_key(licenseno: str, business: str, dt) -> tuple:
    who = ("license", licenseno) if licenseno else ("business", business)
    return (who, dt.isoformat(timespec="seconds"))


def load_inspections(path: Path) -> tuple[list[dict], dict]:
    quality = Counter()
    groups: dict[tuple, dict] = {}
    first = last = None
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle)
        required = {"resultdttm", "licenseno", "result", "viol_status", "viol_level", "zip"}
        if missing := required - set(reader.fieldnames or []):
            raise ValueError(f"Missing inspection columns: {sorted(missing)}")
        for raw in reader:
            quality["insp_raw"] += 1
            dt = parse_dt(raw.get("resultdttm", ""))
            if dt is None or not (YEAR_MIN <= dt.year <= YEAR_MAX):
                quality["insp_drop"] += 1
                continue
            quality["insp_kept_rows"] += 1
            if first is None or dt < first:
                first = dt
            if last is None or dt > last:
                last = dt
            licenseno = strip_null(raw.get("licenseno", ""))
            business = strip_null(raw.get("businessname", ""))
            if not licenseno:
                quality["missing_license"] += 1
            key = _insp_key(licenseno, business, dt)
            zip5 = zip5_of(raw.get("zip", ""))
            star = viol_star(raw.get("viol_level", ""))
            has_viol = strip_null(raw.get("violation", "")) != ""
            if key not in groups:
                groups[key] = {
                    "year": dt.year,
                    "month": dt.month,
                    "hour": dt.hour,
                    "weekday": dt.weekday(),
                    "result": strip_null(raw.get("result", "")),
                    "fail": is_fail(raw.get("result", "")),
                    "business": business,
                    "licenseno": licenseno,
                    "address": strip_null(raw.get("address", "")),
                    "licensecat": strip_null(raw.get("licensecat", "")),
                    "descript": strip_null(raw.get("descript", "")),
                    "licstatus": strip_null(raw.get("licstatus", "")),
                    "zip": zip5,
                    "neighborhood": ZIP_NEIGHBORHOOD.get(zip5, ""),
                    "source_timestamp": raw["resultdttm"],
                    "resultdttm": dt.isoformat(timespec="seconds"),
                    "n_viol": 0,
                    "all_stars": Counter(),
                    "stars": {"*": 0, "**": 0, "***": 0},
                    "violdesc": Counter(),
                    "violdesc_star": {
                        "*": Counter(),
                        "**": Counter(),
                        "***": Counter(),
                    },
                }
            rec = groups[key]
            if rec["result"] != strip_null(raw.get("result")):
                rec["result"] = "Conflicting results"
                rec["fail"] = False
            if has_viol:
                rec["n_viol"] += 1
            failed_check = strip_null(raw.get("viol_status")) == "Fail"
            if star:
                rec["all_stars"][star] += 1
                if failed_check:
                    rec["stars"][star] += 1
            desc = strip_null(raw.get("violdesc", ""))
            if desc:
                rec["violdesc"][desc] += 1
                if star and failed_check:
                    rec["violdesc_star"][star][desc] += 1
    rows = list(groups.values())
    quality["insp_kept"] = len(rows)
    quality["conflicting_results"] = sum(r["result"] == "Conflicting results" for r in rows)
    quality["events_without_violation"] = sum(r["n_viol"] == 0 for r in rows)
    out = dict(quality)
    if first is not None and last is not None:
        out["insp_min"] = first.date().isoformat()
        out["insp_max"] = last.date().isoformat()
    return rows, out


def load_licenses(path: Path) -> tuple[list[dict], dict]:
    quality = Counter()
    rows: list[dict] = []
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle)
        required = {"licstatus", "licensecat", "zip"}
        if missing := required - set(reader.fieldnames or []):
            raise ValueError(f"Missing license columns: {sorted(missing)}")
        for raw in reader:
            quality["lic_raw"] += 1
            if strip_null(raw.get("licstatus")) != ACTIVE_STATUS:
                quality["lic_inactive"] += 1
                continue
            zip5 = zip5_of(raw.get("zip", ""))
            rows.append({
                "business": strip_null(raw.get("businessname", "")),
                "address": strip_null(raw.get("address", "")),
                "zip": zip5,
                "neighborhood": ZIP_NEIGHBORHOOD.get(zip5, ""),
                "status": strip_null(raw.get("licstatus", "")),
                "licensecat": strip_null(raw.get("licensecat", "")),
                "descript": strip_null(raw.get("descript", "")),
            })
            quality["lic_kept"] += 1
    # No license number is exposed in this separate dataset. Same-location
    # records can have different issue dates, so retain each active row.
    quality["lic_distinct_name_address_zip_category"] = len({
        (r["business"], r["address"], r["zip"], r["licensecat"]) for r in rows
    })
    return rows, dict(quality)


def _top(counter: Counter, n: int) -> list[dict]:
    return [{"label": k, "value": v} for k, v in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])) if k][:n]


def _severity_block(visits: list[dict]) -> dict:
    fails = [r for r in visits if r["fail"]]
    n = len(fails)
    bands = Counter(fail_severity(r["stars"]) for r in fails)
    major = bands[SEV_MAJOR]
    minor = bands[SEV_MINOR]
    unst = bands[SEV_UNSTARRED]
    foodborne = sum(1 for r in fails if r["stars"].get("***"))
    crit_only = sum(
        1 for r in fails if r["stars"].get("**") and not r["stars"].get("***")
    )
    major_desc: Counter = Counter()
    minor_desc: Counter = Counter()
    for r in fails:
        by_star = r.get("violdesc_star") or {}
        major_seen = set(by_star.get("**", ())) | set(by_star.get("***", ()))
        minor_seen = set(by_star.get("*", ()))
        major_desc.update(major_seen)
        minor_desc.update(minor_seen)
    ops = Counter(r["result"] for r in visits if r["result"] in SEVERE_OPS)
    by_category = []
    categories = defaultdict(list)
    for row in fails:
        categories[categorize(row["business"], row["licensecat"])].append(row)
    for lab in OVERLAY_ORDER:
        subset = categories[lab]
        if not subset:
            continue
        cb = Counter(fail_severity(r["stars"]) for r in subset)
        tot = len(subset)
        by_category.append({
            "label": lab,
            "fails": tot,
            "major": cb[SEV_MAJOR],
            "minor_only": cb[SEV_MINOR],
            "unstarred": cb[SEV_UNSTARRED],
            "major_share": round(100.0 * cb[SEV_MAJOR] / tot, 1) if tot else 0.0,
        })
    return {
        "fails": n,
        "major": major,
        "major_including_passed_checks": sum(
            fail_severity(r["all_stars"]) == SEV_MAJOR for r in fails
        ),
        "minor_only": minor,
        "unstarred": unst,
        "major_share": round(100.0 * major / n, 1) if n else 0.0,
        "minor_only_share": round(100.0 * minor / n, 1) if n else 0.0,
        "foodborne_critical": foodborne,
        "critical_not_foodborne": crit_only,
        "severe_ops": {
            "n": sum(ops.values()),
            "HE_VolClos": ops.get("HE_VolClos", 0),
            "HE_TSOP": ops.get("HE_TSOP", 0),
            "HE_Closure": ops.get("HE_Closure", 0),
        },
        "top_major": _top(major_desc, 8),
        "top_minor": _top(minor_desc, 8),
        "by_category": by_category,
    }


SEVERITY_RULE = (
    "On a failed outcome, count only rows with viol_status = Fail. A two- or three-star "
    "viol_level on any such row puts the event in the higher band. One-star only and "
    "no failed starred check are separate. This is not an official ISD rating. "
    "The data do not establish when individual check statuses were last changed."
)
REPEAT_ACROSS_WINDOW = "2012–2026 · methods appendix · not a Places year pill"
REPEAT_ACROSS_RULE = (
    "Active at extraction, with a two- or three-star failed check on a failed "
    "outcome in at least two calendar years. Repeats in the same year count once."
)


def _year_summary(events: list[dict]) -> dict:
    codes = Counter(r["result"] for r in events)
    passed = sum(codes[k] for k in PASS_RESULTS)
    failed = sum(codes[k] for k in FAIL_RESULTS)
    n = passed + failed
    return {
        "events": len(events), "n": n, "passes": passed, "fails": failed,
        "fail_rate": round(100 * failed / n, 1) if n else None,
        "not_required": codes["HE_NotReq"],
        "other": len(events) - n - codes["HE_NotReq"],
        "results": dict(sorted(codes.items())),
    }


def _days_in_year(year: int) -> int:
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    return 366 if leap else 365


def briefing_from_rows(
    inspections: list[dict],
    licenses: list[dict],
    quality: dict,
) -> dict:
    events_by_year = defaultdict(list)
    for r in inspections:
        events_by_year[r["year"]].append(r)
    years = {year: _year_summary(events_by_year[year]) for year in [*COMPLETE_YEARS, YEAR_MAX]}
    outcomes = [r for r in inspections if is_place_visit(r)]
    y2025, y2026 = events_by_year[2025], events_by_year[2026]
    by_year = [{"year": y, "inspections": years[y]["n"], **years[y]} for y in COMPLETE_YEARS]

    zip_year_n: dict[tuple[int, str], int] = Counter()
    zip_year_fail: dict[tuple[int, str], int] = Counter()
    zip_nb: dict[str, str] = {}
    for r in outcomes:
        if r["year"] not in COMPLETE_YEARS or not r["zip"]:
            continue
        key = (r["year"], r["zip"])
        zip_year_n[key] += 1
        if r["fail"]:
            zip_year_fail[key] += 1
        zip_nb[r["zip"]] = r["neighborhood"]
    fail_rate_zip_year = [
        {
            "year": year,
            "zip": zip5,
            "neighborhood": zip_nb.get(zip5, ""),
            "inspections": zip_year_n[(year, zip5)],
            "fails": zip_year_fail[(year, zip5)],
            "fail_rate": round(
                100.0 * zip_year_fail[(year, zip5)] / zip_year_n[(year, zip5)],
                1,
            ),
        }
        for year, zip5 in sorted(zip_year_n)
    ]

    stars_2025 = Counter()
    violdesc_2025 = Counter()
    for r in y2025:
        for star, n in r["all_stars"].items():
            stars_2025[star] += n
        violdesc_2025.update(r["violdesc"])

    n19, n25 = years[2019]["n"], years[2025]["n"]
    quality_out = {**quality, "note": QUALITY_NOTE}
    years[2025]["per_day"] = round(n25 / _days_in_year(2025), 1)
    if y2026:
        last_day = date.fromisoformat(quality["insp_max"])
        days = (last_day - date(2026, 1, 1)).days + 1
        years[2026]["per_day"] = round(years[2026]["n"] / days, 1)

    place_windows = {}
    for year in PLACE_DETAIL_YEARS:
        subset = events_by_year[year]
        payload = _window_payload(_roll_places(subset), ytd=False)
        payload["year"] = year
        place_windows[str(year)] = payload
    ytd_payload = _window_payload(_roll_places(y2026), ytd=True)
    ytd_payload["year"] = 2026
    place_windows["2026_ytd"] = ytd_payload

    years_major: dict[str, set[int]] = defaultdict(set)
    across_roll: dict[str, dict] = {}
    for row in inspections:
        if not (2012 <= row["year"] <= YEAR_MAX):
            continue
        if not is_place_visit(row):
            continue
        key = _place_key(row)
        rec = across_roll.get(key)
        if rec is None:
            rec = {
                "name": row["business"],
                "name_display": name_display(row["business"]),
                "brand_key": brand_key(row["business"]),
                "address": row["address"],
                "zip": row["zip"],
                "license": row["licenseno"],
                "category": categorize(row["business"], row["licensecat"]),
                "licstatus": "",
                "inspections": 0,
                "fails": 0,
                "last_fail_dt": "",
                "last_fail_severity": "",
            }
            across_roll[key] = rec
        if row.get("licstatus") == ACTIVE_STATUS:
            rec["licstatus"] = ACTIVE_STATUS
        rec["inspections"] += 1
        if row["fail"] and fail_severity(row["stars"]) == SEV_MAJOR:
            rec["fails"] += 1
            years_major[key].add(row["year"])
            dtiso = row.get("resultdttm") or ""
            if dtiso >= rec["last_fail_dt"]:
                rec["last_fail_dt"] = dtiso
                rec["last_fail_severity"] = SEV_MAJOR
    across_places = []
    for key, rec in across_roll.items():
        nyears = len(years_major.get(key, ()))
        if nyears < REPEAT_YEAR_MIN:
            continue
        if rec["category"] not in RANKING_CATS:
            continue
        if rec.get("licstatus") != ACTIVE_STATUS:
            continue
        rec["years_failed"] = nyears
        rec["fail_rate"] = round(
            100.0 * rec["fails"] / rec["inspections"], 1
        ) if rec["inspections"] else 0.0
        across_places.append(rec)
    across_places.sort(
        key=lambda p: (-p["years_failed"], -p["fails"], p["name"].lower())
    )
    across_by_cat: dict[str, dict] = {}
    for lab in RANKING_ORDER:
        subset = [p for p in across_places if p["category"] == lab]
        if not subset:
            continue
        across_by_cat[lab] = {
            "places_to_avoid": [
                _public_place(
                    p, extra=("years_failed", "last_fail_severity")
                )
                for p in subset[:10]
            ],
            "repeat_n": len(subset),
        }
    repeat_across = {
        "window": REPEAT_ACROSS_WINDOW,
        "rule": REPEAT_ACROSS_RULE,
        "years": list(range(2012, YEAR_MAX + 1)),
        "repeat_n": len(across_places),
        "places": [
            _public_place(p, extra=("years_failed", "last_fail_severity"))
            for p in across_places[:15]
        ],
        "by_category": across_by_cat,
    }

    category_by_year = []
    for year in COMPLETE_YEARS:
        coded_n = Counter()
        for row in outcomes:
            if row["year"] != year:
                continue
            coded_n[CODED_CAT.get(row["licensecat"].upper(), CAT_OTHER)] += 1
        category_by_year.append({
            "year": year,
            CAT_FOOD_DRINKS: coded_n[CAT_FOOD_DRINKS],
            CAT_TAKEOUT: coded_n[CAT_TAKEOUT],
            CAT_RETAIL: coded_n[CAT_RETAIL],
            CAT_MOBILE: coded_n[CAT_MOBILE],
            CAT_OTHER: coded_n[CAT_OTHER],
        })

    return {
        "quality": quality_out,
        "years": COMPLETE_YEARS,
        "by_year": by_year,
        "y2019": years[2019],
        "y2020": years[2020],
        "y2025": years[2025],
        "y2026_ytd": years[2026],
        "hour_2025": [Counter(r["hour"] for r in y2025).get(h, 0) for h in range(24)],
        "weekday_2025": [Counter(r["weekday"] for r in y2025).get(d, 0) for d in range(7)],
        "month_2025": [Counter(r["month"] for r in y2025).get(m, 0) for m in range(1, 13)],
        "results_2025": _top(Counter(r["result"] or "Missing" for r in y2025), len(y2025)),
        "levels_2025": [
            {"label": star, "value": stars_2025[star]}
            for star in STAR_LEVELS
            if stars_2025[star]
        ],
        "violdesc_2025": _top(violdesc_2025, 12),
        "fail_severity": {
            "rule": SEVERITY_RULE,
            "y2025": _severity_block(y2025),
            "y2026_ytd": _severity_block(y2026),
        },
        "neighborhoods_2025": _top(Counter(r["neighborhood"] for r in y2025 if is_place_visit(r)), 12),
        "fail_rate_zip_year": fail_rate_zip_year,
        "active_licenses": len(licenses),
        "license_cats": _top(Counter(r["licensecat"] for r in licenses), 8),
        "license_nb": _top(Counter(r["neighborhood"] for r in licenses), 12),
        "vs_2019": {
            "n2019": n19,
            "n2025": n25,
            "insp_pct": round(100 * (n25 - n19) / n19, 1) if n19 else None,
            "fail_change_pp": round(100 * (years[2025]["fails"] / n25 - years[2019]["fails"] / n19), 1)
            if n19 and n25 else None,
        },
        "place_windows": place_windows,
        "repeat_across_years": repeat_across,
        "ranking_labels": list(RANKING_ORDER),
        "category_by_year": category_by_year,
    }


def public_summary(briefing: dict) -> dict:
    """Publish cohort sizes, never names, addresses or lists of businesses."""
    def counts(block):
        return {k: block[k] for k in ("active_with_outcomes", "always_pass_n", "repeat_n")}

    windows = {}
    for key, win in briefing["place_windows"].items():
        windows[key] = {
            **counts(win), "year": win["year"], "ytd": win["ytd"],
            "min_pass_inspections": win["min_pass_inspections"],
            "min_major_fails": win["min_major_fails"],
            "category_n": win["category_n"],
            "by_category": {k: counts(v) for k, v in win["by_category"].items()},
        }
    career = briefing["repeat_across_years"]
    return {
        **briefing, "place_windows": windows,
        "repeat_across_years": {k: career[k] for k in ("window", "rule", "years", "repeat_n")},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true",
                        help="Also refresh the local Pages data and written summary")
    args = parser.parse_args()
    insp_path = download_dump(INSPECT_ID, DOWNLOADS / "food-establishment-inspections.csv")
    lic_path = download_dump(LICENSE_ID, DOWNLOADS / "active-food-licenses.csv")
    inspections, iq = load_inspections(insp_path)
    licenses, lq = load_licenses(lic_path)
    if not inspections or not licenses:
        raise ValueError("Input contains no dated events or no active licenses")
    stats = public_summary(briefing_from_rows(inspections, licenses, {**iq, **lq}))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "food_stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    if args.publish:
        from publish_food import publish
        publish(stats)
    print(json.dumps({k: stats[k] for k in ("quality", "y2019", "y2025", "y2026_ytd", "vs_2019")}, indent=2))


if __name__ == "__main__":
    main()
