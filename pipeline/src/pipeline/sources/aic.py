"""Art Institute of Chicago adapter.

AIC serves the Jewish-subject fine art layer. Its search endpoint
relevance-ranks the entire 132,018-object corpus on every query and reports
that full count as `pagination.total`, so its search is not used: we page the
whole collection and match locally instead.
"""

import re
from collections.abc import Iterator
from pathlib import Path

from pipeline import http_cache
from pipeline.models import MuseumObject
from pipeline.rights import CC0

API_URL = "https://api.artic.edu/api/v1/artworks"
OBJECT_API_URL = API_URL + "/{}"
IIIF_BASE = "https://www.artic.edu/iiif/2"
FIELDS = (
    "id,title,date_display,artist_display,classification_title,"
    "medium_display,is_public_domain,image_id,date_start,date_end,"
    "main_reference_number,place_of_origin,dimensions"
)

_OBJECT_PAGE = "https://www.artic.edu/artworks/{}"
_YEAR = re.compile(r"(-?\d{1,4})")


def _iiif_url(image_id: str) -> str:
    return f"{IIIF_BASE}/{image_id}/full/843,/0/default.jpg"


def _years(record: dict) -> tuple[int | None, int | None]:
    start = record.get("date_start")
    end = record.get("date_end")
    if isinstance(start, int) or isinstance(end, int):
        return (
            start if isinstance(start, int) else None,
            end if isinstance(end, int) else None,
        )
    found = _YEAR.search(record.get("date_display") or "")
    if found:
        year = int(found.group(1))
        return year, year
    return None, None


def parse_page(payload: dict) -> list[MuseumObject]:
    objects: list[MuseumObject] = []
    for record in payload.get("data", []):
        if not record.get("is_public_domain"):
            continue

        image_id = (record.get("image_id") or "").strip()
        if not image_id:
            continue

        object_id = str(record.get("id", "")).strip()
        start_year, end_year = _years(record)
        objects.append(MuseumObject(
            source="aic",
            source_id=object_id,
            title=(record.get("title") or "").strip(),
            date_display=(record.get("date_display") or "").strip(),
            culture=(record.get("artist_display") or "").strip().replace("\n", ", "),
            classification=(record.get("classification_title") or "").strip(),
            medium=(record.get("medium_display") or "").strip(),
            rights=CC0,
            image_url=_iiif_url(image_id),
            page_url=_OBJECT_PAGE.format(object_id),
            start_year=start_year,
            end_year=end_year,
            accession_number=(
                record.get("main_reference_number") or ""
            ).strip(),
            object_name=(record.get("classification_title") or "").strip(),
            dimensions=(record.get("dimensions") or "").strip(),
            country=(record.get("place_of_origin") or "").strip(),
        ))
    return objects


def fetch_all(
    cache_dir: Path,
    limit: int = 100,
    max_pages: int = 200,
    fetch=http_cache.get_json,
) -> Iterator[MuseumObject]:
    """Page the collection. max_pages bounds a full crawl of ~132k objects."""
    for page in range(1, max_pages + 1):
        payload = fetch(
            API_URL,
            {"limit": limit, "page": page, "fields": FIELDS},
            cache_dir,
        )
        if not payload.get("data"):
            return
        yield from parse_page(payload)


def hydrate_object(
    obj: MuseumObject,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> MuseumObject | None:
    """Refresh one AIC record, including its recorded place of origin."""
    payload = fetch(
        OBJECT_API_URL.format(obj.source_id), {"fields": FIELDS}, cache_dir
    )
    record = payload.get("data") or {}
    parsed = parse_page({"data": [record]}) if record else []
    return parsed[0] if parsed else None
