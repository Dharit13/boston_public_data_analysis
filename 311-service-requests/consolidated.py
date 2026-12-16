"""Compare selected Boston 311 services across the 2025–26 system migration."""

from calendar import monthrange
from collections import Counter
from datetime import date, timedelta
import re

YEARS = (2025, 2026)
THROUGH_MONTH = 11  # Both years use January–November, excluding the partial December release.
GUIDE = ("https://docs.google.com/document/d/e/"
         "2PACX-1vQ9ExKIGyrLJeyVUO92qNw0Cbj5m6Sz2IAATdBgYiAGW69Wuv7dk10PHUPR7UdawGt_e89q9VhxH-I0/pub")

# The City's guide supplies the service groups and dates. These specific pairs
# are analyst selections. Avoid broad matches such as "Other" and "Litter & Debris".
SERVICES = (
    ("Light outages", "Street Lighting", "2025-10-21", "Street Light Outages", "Street Light Outage"),
    ("Downed lights", "Street Lighting", "2025-10-21", "Street Light Knock Downs", "Street Light Knockdown"),
    ("Potholes", "Highways", "2026-06-24", "Request for Pothole Repair", "Pothole"),
    ("Missed pickups", "Waste Reduction", "2026-06-24",
     "Missed Trash/Recycling/Yard Waste/Bulk Item", "Missed Waste Pick-up"),
    ("Needle pickup", "Sharps", "2026-09-09", "Needle Pickup", "Needle Pickup"),
    ("Parking enforcement", "Parking", "2026-10-14", "Parking Enforcement", "Illegal Parking"),
    ("Abandoned vehicles", "Parking", "2026-10-14", "Abandoned Vehicles", "Abandoned Vehicles"),
    ("Parking meters", "Parking", "2026-10-14", "Parking Meter Repairs", "Parking Meter Repairs"),
    ("Living conditions", "Inspectional Services", "2026-11-05",
     "Unsatisfactory Living Conditions", "Unsatisfactory Living Conditions"),
    ("Residential pests", "Inspectional Services", "2026-11-05",
     "Pest Infestation - Residential", "Pest Infestation - Residential"),
)
NEW_ID = re.compile(r"\bBCS-[0-9]{8}\b", re.I)
LEGACY_ID = re.compile(r"\b[0-9]{12}\b")


def _label(text):
    return " ".join(text.casefold().split())


def _index():
    labels = {}
    for name, _, switch, old, new in SERVICES:
        for source, label in (("legacy", old), ("new", new)):
            key = source, _label(label)
            if key in labels:
                raise ValueError(f"Ambiguous 311 service mapping: {label}")
            labels[key] = name, switch
    return labels


LOOKUP = _index()


class Consolidation:
    """Aggregate at most one source per service and opening date in Boston time."""

    def __init__(self):
        self.days = {"legacy": set(), "new": set()}
        self.ids = {"legacy": set(), "new": set()}
        self.selected = {}
        self.links = set()
        self.service_days = {"legacy": set(), "new": set()}
        self.counts = Counter()

    def add(self, row):
        year = row["year"]
        if year not in YEARS or row["month"] > THROUGH_MONTH:
            return
        source, day = row["source_system"], row["dt"][:10]
        case = row["incident"]
        self.ids[source].add(case)
        self.days[source].add(day)
        self.counts[year, "input"] += 1
        for ref in row.get("references", ()):
            self.links.add((case, ref.upper()) if source == "legacy" else (ref, case))

        pair = LOOKUP.get((source, _label(row["type"])))
        if pair is None:
            self.counts[year, "unmapped"] += 1
            return
        name, switch = pair
        self.service_days[source].add((name, day))
        if source == "legacy" and day >= switch:
            self.counts[year, "legacy_after"] += 1
        elif source == "new" and day < switch:
            self.counts[year, "new_before"] += 1
        else:
            self.selected[source, case] = (row["dt"], name)

    def check_coverage(self):
        """Stop a release if a required feed has a missing day or label."""
        dates = [service[2] for service in SERVICES]
        for year in YEARS:
            day = date(year, 1, 1)
            while day.month <= THROUGH_MONTH:
                stamp = day.isoformat()
                for source, needed in (("legacy", stamp < max(dates)), ("new", stamp >= min(dates))):
                    if needed and stamp not in self.days[source]:
                        raise ValueError(f"Missing {source} 311 coverage on {stamp}")
                day += timedelta(days=1)
        present = {(source, name) for (source, _), (_, name) in self.selected.items()}
        for source in self.service_days:
            for name, *_ in SERVICES:
                if (source, name) not in present:
                    raise ValueError(f"Missing {source} service in 311 comparison: {name}")

    def results(self):
        # A reference is evidence of a link, not proof of a duplicate. Count
        # each direction only once. A case can be mentioned by multiple others.
        matched = selected_links = 0
        withheld = set()
        for old, new in self.links:
            if old not in self.ids["legacy"] or new not in self.ids["new"]:
                continue
            matched += 1
            a, b = ("legacy", old), ("new", new)
            if a in self.selected and b in self.selected:
                selected_links += 1
                withheld.add(b if self.selected[a][0] <= self.selected[b][0] else a)

        counts = self.counts.copy()
        for key, (stamp, name) in self.selected.items():
            year, month = int(stamp[:4]), int(stamp[5:7])
            if key in withheld:
                counts[year, "linked"] += 1
                continue
            counts[year, key[0]] += 1
            counts[year, month] += 1
            counts[year, name] += 1

        periods = []
        for year in YEARS:
            last = date(year, THROUGH_MONTH, monthrange(year, THROUGH_MONTH)[1])
            periods.append({
                "year": year, "start": f"{year}-01-01", "end": last.isoformat(),
                **{k: counts[year, k] for k in
                   ("input", "unmapped", "legacy_after", "new_before", "linked", "legacy", "new")},
                "monthly": [counts[year, m] for m in range(1, THROUGH_MONTH + 1)],
                "total": counts[year, "legacy"] + counts[year, "new"],
            })
        return {
            "through_month": THROUGH_MONTH, "periods": periods,
            "services": [
                {"name": name, "group": group, "cutover": switch, "legacy_label": old, "new_label": new,
                 "counts": [counts[y, name] for y in YEARS]}
                for name, group, switch, old, new in SERVICES
            ],
            "audit": {
                "linked_pairs": matched, "both_selected_links": selected_links,
                "unresolved_references": len(self.links) - matched,
                "service_days_in_both": len(self.service_days["legacy"] & self.service_days["new"]),
            },
        }
