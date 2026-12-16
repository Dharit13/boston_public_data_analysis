"""Rebuild Boston annual gross-pay summaries from the 11 source reports."""

from __future__ import annotations
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import median
import csv
import json
import os
import re

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("BOSTON_ANALYSIS_OUT", HERE / "outputs"))
DOWNLOADS = Path(os.environ.get("BOSTON_DATA_DIR", Path.home() / "Downloads"))
DEPARTMENTS = json.loads((HERE / "department_map.json").read_text())
POLICE = "Boston Police Department"
FIRE = "Boston Fire Department"
FIELDS = ["regular", "retro", "other", "ot", "injury", "detail", "quinn"]
ZIP_GROUPS = {
    "Dorchester": "02121 02122 02124 02125",
    "Hyde Park": "02136",
    "West Roxbury": "02132",
    "Roslindale": "02131",
    "Roxbury / Mission Hill": "02119 02120",
    "Jamaica Plain": "02130",
    "East Boston": "02128",
    "Allston-Brighton": "02134 02135 02163",
    "Mattapan": "02126",
    "South Boston / Seaport": "02127 02210",
    "Quincy": "02169 02170 02171",
}
PAY_FILES = [
    "employee-earnings-report-2015.csv",
    "employee-earnings-report-2016.csv",
    "employee-earnings-report-2017.csv",
    "employeeearningscy18full.csv",
    "allemployeescy2019_feb19_20final-all.csv",
    "city-of-boston-calendar-year-2020-earnings.csv",
    "employee-earnings-report-2021.csv",
    "finalconsolidatedcy22earnings_feb2023.xlsx-sheet1.csv",
    "employee-earnings-report-2023.xlsx",
    "employee_earnings_report_2024.csv",
    "employee-earnings-report-2025.csv",
]
# BLS U.S. city average CPI-U annual averages, 2015-2025.
CPI = [
    237.017,
    240.007,
    245.120,
    251.107,
    255.657,
    258.811,
    270.970,
    292.655,
    304.702,
    313.689,
    321.943,
]


def cents(raw):
    text = str(raw or "").replace("$", "").replace(",", "").strip()
    if text in {"", "-"}:
        return 0
    if text.startswith("(") and text.endswith(")"):
        text = "-" + text[1:-1]
    try:
        return int((Decimal(text) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except ArithmeticError as e:
        raise ValueError(f"Invalid earnings value {raw!r}") from e


def name_key(name):
    return re.sub("[^a-z0-9]", "", name.lower())


def read_rows(path, year):
    if year == 2023:
        from openpyxl import load_workbook

        workbook = load_workbook(path, read_only=True, data_only=True)
        try:
            yield from workbook.active.values
        finally:
            workbook.close()
    else:
        encoding = "cp1252" if year in (2016, 2018, 2020, 2021) else "utf-8-sig"
        with path.open(newline="", encoding=encoding) as file:
            yield from csv.reader(file)


def load_year(path, year):
    stream = read_rows(path, year)
    header = next(stream)
    labels = [re.sub("[^A-Z]", "", k.upper()) for k in header]
    if (
        labels[:8]
        != [
            "NAME",
            "DEPARTMENTNAME",
            "TITLE",
            "REGULAR",
            "RETRO",
            "OTHER",
            "OVERTIME",
            "INJURED",
        ]
        or labels[8] not in {"DETAIL", "DETAILS"}
        or not labels[9].startswith("QUINN")
        or labels[10] not in {"TOTALGROSS", "TOTALEARNINGS"}
        or labels[11:] != ["POSTAL"]
    ):
        raise ValueError(f"Check payroll schema in {path.name}")
    rows = []
    embedded = []
    for line, raw in enumerate(stream, 2):
        if not any(raw):
            continue
        if raw == header:
            embedded.append(line)
            continue
        if len(raw) != 12 or not raw[0] or raw[10] is None or not str(raw[10]).strip():
            raise ValueError(f"Check payroll row {line} in {path.name}")
        name, unit, title = (" ".join((v or "").split()) for v in raw[:3])
        code = str(raw[11] or "").split("-")[0].strip()
        amounts = [cents(x) for x in raw[3:10]]
        gross = cents(raw[10])
        rows.append(
            dict(
                name=name,
                key=name_key(name),
                title=title,
                unit=unit,
                group=DEPARTMENTS[unit] if year >= 2024 else unit,
                zip=code.zfill(5) if code.isdigit() and len(code) <= 5 else "",
                gross=gross,
                gap=gross - sum(amounts),
                **dict(zip(FIELDS, amounts)),
            )
        )
    if not rows:
        raise ValueError(f"Empty payroll for {year}")
    return rows, embedded


def total(rows, field="gross"):
    return sum(r[field] for r in rows) / 100


def group_by(rows, field):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r[field]].append(r)
    return grouped


def describe(rows):
    return dict(
        rows=len(rows),
        gross=total(rows),
        median=median(r["gross"] for r in rows) / 100,
        **{k: total(rows, k) for k in FIELDS},
    )


def percent(n, d):
    return round(100 * n / d, 2) if d else None


def ranked_payments(rows):
    """Keep each source payment once, in gross-pay order, without postal codes."""
    return [
        dict(
            n=re.sub(r",\s*", ", ", r["name"]),
            t=r["title"],
            u=r["unit"],
            **{
                k: r[v] / 100
                for k, v in [
                    ("tot", "gross"),
                    ("rg", "regular"),
                    ("ot", "ot"),
                    ("dt", "detail"),
                    ("qn", "quinn"),
                ]
            },
        )
        for r in sorted(rows, key=lambda r: (-r["gross"], r["name"], r["unit"]))
    ]


def analyze(folder):
    annual = []
    prior = set()
    ever = set()
    for i, filename in enumerate(PAY_FILES):
        year = 2015 + i
        rows, headers = load_year(folder / filename, year)
        names = {r["key"] for r in rows}
        if not i:
            first = names
            continuous = names.copy()
        continuous &= names
        item = describe(rows)
        above_200k = sum(r["gross"] >= 20000000 for r in rows)
        item.update(
            year=year,
            headers=headers,
            names=len(names),
            cpi=CPI[i],
            real=round(item["gross"] * CPI[-2] / CPI[i], 2),
            gaps=sum(abs(r["gap"]) > 100 for r in rows),
            gross_less_components=total(rows, "gap"),
            zip_missing=sum(not r["zip"] for r in rows),
            above_regular=sum(r["ot"] > 0 and r["ot"] > r["regular"] for r in rows),
            above_200k_rows=above_200k,
            above_200k=percent(above_200k, len(rows)),
            cohort=len(first & names),
            cohort_pct=percent(len(first & names), len(first)),
            police=describe([r for r in rows if r["unit"] == POLICE]),
        )
        if prior:
            item.update(
                new=len(names - prior),
                left=len(prior - names),
                returning=len((names - prior) & ever),
                arrival_pct=percent(len(names - prior), len(names)),
                exit_pct=percent(len(prior - names), len(prior)),
            )
        annual.append(item)
        if year == 2024:
            old = {
                d: {r["key"] for r in items}
                for d, items in group_by(rows, "group").items()
            }
        prior = names
        ever |= names
    groups = group_by(rows, "group")
    departments = sorted(
        [dict(d=k, **describe(v)) for k, v in groups.items()],
        key=lambda x: (-x["gross"], x["d"]),
    )
    movement = []
    for d in sorted(set(groups) | set(old)):
        before = old.get(d, set())
        now = {r["key"] for r in groups.get(d, [])}
        movement.append(
            dict(
                d=d,
                n=len(now),
                prev=len(before),
                added=len(now - before),
                left=len(before - now),
                added_pct=percent(len(now - before), len(now)),
                left_pct=percent(len(before - now), len(before)),
            )
        )
    education = group_by(groups["Education"], "title")
    education_units = sorted({r["unit"] for r in groups["Education"]})
    titles = [
        dict(title=k, **describe(v))
        for k, v in sorted(education.items(), key=lambda x: (-len(x[1]), x[0]))
    ]
    zips = Counter(r["zip"] for r in rows)
    local = [
        dict(area=k, zips=v, rows=sum(zips[z] for z in v.split()))
        for k, v in ZIP_GROUPS.items()
    ]
    pay = sorted(r["gross"] for r in rows)
    n = len(pay)
    return dict(
        annual=annual,
        departments=departments,
        department_changes=movement,
        payments=ranked_payments(rows),
        education_unit_names=education_units,
        education_units=len(education_units),
        titles=titles,
        zips=local,
        continuous=len(continuous),
        continuous_pay_pct=percent(
            sum(r["gross"] for r in rows if r["key"] in continuous), sum(pay)
        ),
        concentration=dict(
            top1=percent(sum(pay[-round(n * 0.01) :]), sum(pay)),
            top10=percent(sum(pay[-round(n * 0.1) :]), sum(pay)),
            bottom50=percent(sum(pay[: n // 2]), sum(pay)),
            gini=round(
                2 * sum(j * g for j, g in enumerate(pay, 1)) / (n * sum(pay))
                - (n + 1) / n,
                3,
            ),
        ),
    )


if __name__ == "__main__":
    result = analyze(DOWNLOADS)
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "earnings_stats.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print("Payroll rows", sum(y["rows"] for y in result["annual"]))
