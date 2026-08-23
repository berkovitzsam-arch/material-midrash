"""Cleveland Museum of Art adapter.

Cleveland has no Judaica (q=judaica returns 0) but excellent biblical-world
material: Roman lamps, ancient glass, Near Eastern objects. It serves the
ancient material-culture layer, not the ritual-object layer.
"""

import re
from collections.abc import Iterator
from pathlib import Path

from pipeline import http_cache
from pipeline.models import MuseumObject
from pipeline.rights import is_open, normalize

API_URL = "https://openaccess-api.clevelandart.org/api/artworks/"
OBJECT_API_URL = API_URL + "{}"

_YEAR_RANGE = re.compile(r"(-?\d{1,4})\s*(?:-|–|to)\s*(-?\d{1,4})")
_SINGLE_YEAR = re.compile(r"(-?\d{1,4})")


def _image_url(record: dict) -> str:
    images = record.get("images") or {}
    web = images.get("web") or {}
    return (web.get("url") or "").strip()


def _flatten(value) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        return "; ".join(
            f"{key}: {_flatten(item)}" for key, item in value.items() if item
        )
    if isinstance(value, list):
        return "; ".join(_flatten(item) for item in value if item)
    return str(value).strip() if value is not None else ""


def _years(record: dict) -> tuple[int | None, int | None]:
    """Cleveland exposes numeric creation bounds; fall back to parsing the string."""
    earliest = record.get("creation_date_earliest")
    latest = record.get("creation_date_latest")
    if isinstance(earliest, int) or isinstance(latest, int):
        return (
            earliest if isinstance(earliest, int) else None,
            latest if isinstance(latest, int) else None,
        )

    text = (record.get("creation_date") or "").strip()
    ranged = _YEAR_RANGE.search(text)
    if ranged:
        return int(ranged.group(1)), int(ranged.group(2))
    single = _SINGLE_YEAR.search(text)
    if single:
        year = int(single.group(1))
        return year, year
    return None, None


def parse_page(payload: dict) -> list[MuseumObject]:
    objects: list[MuseumObject] = []
    for record in payload.get("data", []):
        license_value = record.get("share_license_status", "")
        if not is_open(license_value):
            continue

        image_url = _image_url(record)
        if not image_url:
            continue

        culture = record.get("culture") or []
        start_year, end_year = _years(record)
        objects.append(MuseumObject(
            source="cleveland",
            source_id=str(record.get("id", "")).strip(),
            title=(record.get("title") or "").strip(),
            date_display=(record.get("creation_date") or "").strip(),
            culture=culture[0].strip() if culture else "",
            classification=(record.get("type") or "").strip(),
            medium=(record.get("technique") or "").strip(),
            rights=normalize(license_value),
            image_url=image_url,
            page_url=(record.get("url") or "").strip(),
            start_year=start_year,
            end_year=end_year,
            accession_number=(record.get("accession_number") or "").strip(),
            object_name=(record.get("type") or "").strip(),
            dimensions=_flatten(record.get("dimensions")),
            subregion=_flatten(record.get("find_spot")),
        ))
    return objects


def fetch_all(
    cache_dir: Path,
    limit: int = 100,
    max_pages: int = 500,
    fetch=http_cache.get_json,
) -> Iterator[MuseumObject]:
    """Page through Cleveland's CC0 objects that have images."""
    skip = 0
    for _ in range(max_pages):
        payload = fetch(
            API_URL,
            {"limit": limit, "skip": skip, "has_image": 1, "cc0": 1},
            cache_dir,
        )
        records = payload.get("data", [])
        yield from parse_page(payload)
        if not records:
            return
        skip += limit


def hydrate_object(
    obj: MuseumObject,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> MuseumObject | None:
    """Refresh one Cleveland record, including its explicit find spot."""
    payload = fetch(OBJECT_API_URL.format(obj.source_id), {}, cache_dir)
    record = payload.get("data") or {}
    parsed = parse_page({"data": [record]}) if record else []
    return parsed[0] if parsed else None
