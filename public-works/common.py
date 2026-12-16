#!/usr/bin/env python3
from __future__ import annotations

import os
import hashlib
import json
import tempfile
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BOSTON = ZoneInfo("America/New_York")

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("BOSTON_ANALYSIS_OUT", HERE / "outputs"))
DOWNLOADS = Path(os.environ.get("BOSTON_DATA_DIR", Path.home() / "Downloads"))
OUT.mkdir(parents=True, exist_ok=True)

DUMP = "https://data.boston.gov/datastore/dump/{id}"

ZIP_NEIGHBORHOOD = {
    "02108": "Beacon Hill / Downtown",
    "02109": "Downtown / North End",
    "02110": "Financial District / Waterfront",
    "02111": "Chinatown / Leather District",
    "02113": "North End",
    "02114": "West End / Beacon Hill",
    "02115": "Fenway / Longwood",
    "02116": "Back Bay / Bay Village",
    "02118": "South End",
    "02119": "Roxbury",
    "02120": "Mission Hill / Roxbury",
    "02121": "Roxbury / Dorchester",
    "02122": "Dorchester",
    "02124": "Dorchester",
    "02125": "Dorchester",
    "02126": "Mattapan",
    "02127": "South Boston",
    "02128": "East Boston",
    "02129": "Charlestown",
    "02130": "Jamaica Plain",
    "02131": "Roslindale",
    "02132": "West Roxbury",
    "02134": "Allston",
    "02135": "Brighton",
    "02136": "Hyde Park",
    "02163": "Allston",
    "02199": "Back Bay / Bay Village",
    "02201": "Financial District / Waterfront",
    "02203": "Financial District / Waterfront",
    "02205": "Financial District / Waterfront",
    "02210": "Seaport / Fort Point",
    "02215": "Fenway / Kenmore",
    "02222": "Financial District / Waterfront",
}


def strip_null(value: str | None) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text.upper() in {"", "NULL", "NONE", "NAN", "N/A", "NA"}:
        return ""
    return text


def parse_dt(raw: str) -> datetime | None:
    raw = strip_null(raw)
    if not raw:
        return None
    raw = raw.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(raw.replace(" ", "T", 1))
        # Only offset-aware source values need conversion. Preserve local wall times.
        if dt.tzinfo is not None:
            dt = dt.astimezone(BOSTON).replace(tzinfo=None)
        return dt
    except ValueError:
        return None


def download_dump(resource_id: str, dest: Path, opener=urllib.request.urlopen) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    url = DUMP.format(id=resource_id)
    return download_file(url, dest, opener)


def download_file(url: str, dest: Path, opener=urllib.request.urlopen) -> Path:
    """Install a download only after it has finished and record its retrieval date."""
    digest = hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        path = Path(temp) / dest.name
        with opener(url, timeout=300) as handle, path.open("wb") as out:
            while chunk := handle.read(1024 * 1024):
                out.write(chunk)
                digest.update(chunk)
            if not out.tell():
                raise ValueError(f"Empty download: {url}")
        meta = {"url": url, "retrieved": datetime.now(BOSTON).date().isoformat(),
                "sha256": digest.hexdigest()}
        path.replace(dest)
        dest.with_suffix(".retrieval.json").write_text(json.dumps(meta, indent=2))
    return dest


def per_1000(count: int, pop: int) -> float:
    if not pop:
        return 0.0
    return round(1000.0 * count / pop, 1)

