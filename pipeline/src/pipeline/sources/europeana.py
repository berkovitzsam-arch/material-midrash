"""Europeana adapter - the ritual-object layer.

Europeana is query-driven rather than crawled: it aggregates far too much to
page wholesale, and its Judaica value is reached only by specific terms.
1,073 records survive reusability=open + TYPE:IMAGE + media=true.

Europeana indexes multilingually and English-only queries undercount it badly
("seder plate" returns 1 result, titled "Seder-Teller"), so callers must pass
continental-European terms alongside English ones.
"""

import os
import re
from collections.abc import Sequence
from pathlib import Path

from pipeline import http_cache
from pipeline.models import MuseumObject
from pipeline.rights import is_open, normalize

API_URL = "https://api.europeana.eu/record/v2/search.json"
DEMO_KEY = "api2demo"

_YEAR = re.compile(r"(-?\d{1,4})")


def api_key() -> str:
    """The shared demo key is development-only; set EUROPEANA_KEY before launch."""
    return os.environ.get("EUROPEANA_KEY") or DEMO_KEY


def _first(record: dict, key: str) -> str:
    value = record.get(key)
    if isinstance(value, list):
        return str(value[0]).strip() if value else ""
    return str(value).strip() if value else ""


def _year(value: str) -> int | None:
    found = _YEAR.search(value or "")
    return int(found.group(1)) if found else None


def parse_page(payload: dict) -> list[MuseumObject]:
    objects: list[MuseumObject] = []
    for record in payload.get("items", []):
        rights_value = _first(record, "rights")
        if not is_open(rights_value):
            continue

        image_url = _first(record, "edmPreview")
        page_url = _first(record, "edmIsShownAt")
        if not image_url or not page_url:
            continue

        date_display = _first(record, "year")
        year = _year(date_display)
        objects.append(MuseumObject(
            source="europeana",
            source_id=_first(record, "id"),
            title=_first(record, "title"),
            date_display=date_display,
            culture=_first(record, "dataProvider"),
            classification=_first(record, "edmDatasetName"),
            medium=_first(record, "dcDescription"),
            rights=normalize(rights_value),
            credit_line=_first(record, "dataProvider") or _first(record, "provider"),
            image_url=image_url,
            page_url=page_url,
            start_year=year,
            end_year=year,
        ))
    return objects


def search(
    terms: Sequence[str],
    cache_dir: Path,
    rows: int = 50,
    fetch=http_cache.get_json,
) -> list[MuseumObject]:
    """Search openly-licensed images for any of `terms`.

    Pass multilingual terms - English alone will undercount badly.
    """
    cleaned = [t.strip() for t in terms if t.strip()]
    if not cleaned:
        return []

    query = " OR ".join(f'"{t}"' for t in cleaned)
    payload = fetch(
        API_URL,
        {
            "wskey": api_key(),
            "query": query,
            "reusability": "open",
            "qf": "TYPE:IMAGE",
            "media": "true",
            "rows": rows,
        },
        cache_dir,
    )
    return parse_page(payload)
