"""Met Museum adapter, reading the published Open Access CSV dump.

The dump is a Git LFS object; the raw.githubusercontent URL returns a 134-byte
pointer, so we fetch it from media.githubusercontent.com instead. It is ~317 MB
and last refreshed 2024-07-31, so approved objects are re-verified against the
live API at build time.

The Met's search API is not used: q=menorah and q=Judaica both return exactly
129 results, with an Egyptian Book of the Dead among the top hits.
"""

import csv
from collections.abc import Iterator
from pathlib import Path
from typing import TextIO

from pipeline import http_cache
from pipeline.models import MuseumObject
from pipeline.rights import CC0

MET_CSV_URL = (
    "https://media.githubusercontent.com/media/metmuseum/openaccess/master/MetObjects.csv"
)
OBJECT_API_URL = "https://collectionapi.metmuseum.org/public/collection/v1/objects/{}"

WANTED_DEPARTMENTS = frozenset({
    "Ancient Near Eastern Art",
    "Egyptian Art",
    "Greek and Roman Art",
    "Medieval Art",
    "European Sculpture and Decorative Arts",
    "The Cloisters",
    "Islamic Art",
})

_OBJECT_PAGE = "https://www.metmuseum.org/art/collection/search/{}"


def _split_urls(*values: str) -> tuple[str, ...]:
    urls: list[str] = []
    for value in values:
        for part in (value or "").split("|"):
            part = part.strip()
            if part and part not in urls:
                urls.append(part)
    return tuple(urls)


def _year(value: str) -> int | None:
    try:
        return int((value or "").strip())
    except ValueError:
        return None


def parse_csv(handle: TextIO) -> Iterator[MuseumObject]:
    """Stream the Met dump, yielding only usable objects.

    Filters: public domain only, and only departments that serve one of our
    historical layers. Everything else is dropped at parse time so the 317 MB
    dump never becomes a 317 MB database.
    """
    for row in csv.DictReader(handle):
        if row.get("Is Public Domain", "").strip().lower() != "true":
            continue
        if row.get("Department", "").strip() not in WANTED_DEPARTMENTS:
            continue

        object_id = row.get("Object ID", "").strip()
        if not object_id:
            continue

        yield MuseumObject(
            source="met",
            source_id=object_id,
            title=row.get("Title", "").strip() or row.get("Object Name", "").strip(),
            date_display=row.get("Object Date", "").strip(),
            culture=row.get("Culture", "").strip(),
            classification=row.get("Classification", "").strip(),
            medium=row.get("Medium", "").strip(),
            rights=CC0,
            image_url="",  # resolved from the live API at build time
            page_url=_OBJECT_PAGE.format(object_id),
            aat_urls=_split_urls(row.get("Tags AAT URL", "")),
            wikidata_urls=_split_urls(
                row.get("Object Wikidata URL", ""),
                row.get("Tags Wikidata URL", ""),
            ),
            start_year=_year(row.get("Object Begin Date", "")),
            end_year=_year(row.get("Object End Date", "")),
        )


def fetch_image(
    object_id: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> str:
    """Resolve an image URL from the live API, re-verifying rights.

    The CSV has no image column, and the dump is from 2024-07-31 - an object
    may have lost public-domain status since. Returns '' in that case, which
    drops the object rather than shipping it.
    """
    payload = fetch(OBJECT_API_URL.format(object_id), {}, cache_dir)
    if not payload.get("isPublicDomain"):
        return ""
    return (
        (payload.get("primaryImageSmall") or "").strip()
        or (payload.get("primaryImage") or "").strip()
    )
