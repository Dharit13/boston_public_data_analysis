"""Expected ranking keys and measures for the checksum-pinned release."""

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def result(project, name):
    return json.loads((ROOT / project / "outputs" / (name + ".json")).read_text())


@lru_cache
def expectations(slug):
    """Compare each paged view with its upstream rows, including true ties.

    Pin the eligible counts separately. A cutoff in the analysis must fail the
    check even when a chart and a table both read the same truncated JSON.
    """
    views = {}

    def add(ids, count, rows, label="label", value="value", column=1):
        pairs = [[r[label], r[value]] for r in rows]
        if len(pairs) != count:
            raise AssertionError(f"{slug}/{ids}: expected {count}, got {len(pairs)}")
        for key in ids.split():
            views[key] = (column, pairs)

    if slug == "earnings":
        data = result("employee-earnings", "earnings_stats")
        groups = data["departments"]
        add("largest", 85, groups, "d", "gross")
        add("ranking-2", 85, groups, "d", "rows")
        add("ranking-3", 85, sorted(groups, key=lambda r: -r["ot"]), "d", "ot")
        add("ranking-4", 25397, data["payments"], "n", "tot", 3)
        changes = sorted(data["department_changes"], key=lambda r: -r["n"])
        add("ranking-6", 85, changes, "d", "n", 2)
        add("ranking-7", 233, data["titles"], "title", "rows")
        add("ranking-8", 11, data["zips"], "area", "rows", 2)
    elif slug == "fire":
        data = result("fire-incidents", "fire_briefing_stats")
        add("ranking-7", 122, data["top_types_2024"])
        add("ranking-8", 16, data["neighborhoods_false_2024"])
        areas = result("fire-incidents", "timeline_areas")["totals_2012_2024"]
        add("ranking-10", 16, ({"label": k, "value": v} for k, v in areas.items()))
    elif slug == "crime":
        data = result("crime-incidents", "crime_briefing_stats")
        add("ranking-3", 114, data["y2025"]["top_desc"])
        add("ranking-4", 220, data["repeat_shop_streets"])
        add("ranking-5", 13, data["district_profile_2025"], "district", "incidents")
        add("ranking-8", 12, data["shootings"]["districts"])
    elif slug == "311":
        data = result("311-service-requests", "311_briefing_stats")
        add("ranking-4", 161, data["top_types_2025"])
        add("ranking-6", 13, data["district_profile_2025"], "district", "incidents")
        named = [r for r in data["neighborhoods_2025"] if r["label"] != "Boston"]
        add("ranking-7", 22, sorted(named, key=lambda r: (-r["value"], r["label"])))
        add("ranking-data-0", 73504, data["repeat_streets_2025"])
    elif slug == "vision-zero":
        data = result("vision-zero", "vision_zero_stats")
        add("streets_2025 ranking-data-0", 1527, data["streets_2025"])
    elif slug == "building-permits":
        data = result("building-permits", "permits_stats")
        add("types_2025 ranking-2", 13, data["types_2025"])
        add("neighborhoods_2025 ranking-5", 24, data["neighborhoods_2025"])
        add("zba_districts_2025 ranking-12", 28, data["zba_districts_2025"])
    elif slug == "food-safety":
        data = result("food-safety", "food_stats")
        add("resultMix", 12, data["results_2025"])
        add("ranking-1", 12, data["results_2025"], column=2)
        add("ranking-2", 134, data["fail_severity"]["y2025"]["top_major"])
        areas = sorted(
            (
                r
                for r in data["fail_rate_zip_year"]
                if r["year"] == 2025 and r["inspections"] >= 80
            ),
            key=lambda r: (-r["inspections"], r["zip"]),
        )
        add("zipVolume", 28, areas, "zip", "inspections")
        add("zipRate", 28, areas, "zip", "fail_rate")
        add("ranking-3", 28, areas, "zip", "inspections", 2)
    elif slug == "public-works":
        data = result("public-works", "pw_stats")
        add("cFamily ranking-3", 22, data["families_2025"])
        add("cFines", 22, data["fines_2025"]["by_family"])
        add("ranking-4", 44, data["top_codes_2025"], "code", "n", 2)
        add("cNb ranking-5", 24, data["neighborhoods_2025"])
        add("cStreet", 2219, data["streets_2025"])
        add("cOpen", 24, data["open_caseload"]["neighborhoods"])
        add("cWzCat ranking-6", 11, data["workzones"]["categories"])
        add("cWzNb ranking-7", 14, data["workzones"]["neighborhoods"])
    return views
