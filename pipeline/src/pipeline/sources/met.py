"""Met Museum adapter, reading the published Open Access CSV dump.

The dump is a Git LFS object; the raw.githubusercontent URL returns a 134-byte
pointer, so we fetch it from media.githubusercontent.com instead. It is ~317 MB
and last refreshed 2024-07-31, so approved objects are re-verified against the
live API at build time.

The Met's search API is not used: q=menorah and q=Judaica both return exactly
129 results, with an Egyptian Book of the Dead among the top hits.
"""

import csv
import re
from collections.abc import Iterator
from dataclasses import replace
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
    "Ancient West Asian Art",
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


_ORDINAL_CENTURY = re.compile(r"(\d+)\s*(?:st|nd|rd|th)\s*(?:[–—-]|\bor\b|\bto\b)?\s*"
                              r"(?:(\d+)\s*(?:st|nd|rd|th)\s*)?century", re.IGNORECASE)

# The Met's numeric date fields sometimes contain the ORDINAL rather than the
# year: "ca. 5th-6th century CE" is published with objectBeginDate 5 and
# objectEndDate 5. Verified live 2026-08-03. The same museum encodes
# "ca. 3rd-7th century CE" correctly as 200-699, so the fault is per-record and
# the repair has to be conservative - a real object dated to year 5 would not
# have "century" in its display string, so that combination is the signal.
_IMPLAUSIBLE_CENTURY_YEAR = 30


def century_span(display: str) -> tuple[int, int] | None:
    """The CE span an ordinal-century display string describes, if any.

    BCE is deliberately not handled: those records already carry sensible
    negative ranges, and guessing a sign would introduce a worse error than the
    one being corrected.
    """
    text = display or ""
    if not text or "bce" in text.casefold() or "b.c" in text.casefold():
        return None
    ordinals = [
        int(value)
        for match in _ORDINAL_CENTURY.finditer(text)
        for value in match.groups()
        if value
    ]
    if not ordinals:
        return None
    return (min(ordinals) - 1) * 100, (max(ordinals) - 1) * 100 + 99


def resolve_years(
    display: str,
    start_year: int | None,
    end_year: int | None,
) -> tuple[int | None, int | None]:
    """Prefer the museum's numbers, except where they are plainly the ordinal."""
    if start_year is None or end_year is None:
        return start_year, end_year
    if abs(start_year) > _IMPLAUSIBLE_CENTURY_YEAR:
        return start_year, end_year
    span = century_span(display)
    if span is None:
        return start_year, end_year
    return span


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
            **dict(zip(("start_year", "end_year"), resolve_years(
                row.get("Object Date", "").strip(),
                _year(row.get("Object Begin Date", "")),
                _year(row.get("Object End Date", "")),
            ))),
            accession_number=row.get("Object Number", "").strip(),
            object_name=row.get("Object Name", "").strip(),
            dimensions=row.get("Dimensions", "").strip(),
            geography_type=row.get("Geography Type", "").strip(),
            city=row.get("City", "").strip(),
            country=row.get("Country", "").strip(),
            region=row.get("Region", "").strip(),
            subregion=row.get("Subregion", "").strip(),
            locale=row.get("Locale", "").strip(),
            locus=row.get("Locus", "").strip(),
            excavation=row.get("Excavation", "").strip(),
        )


def hydrate_object(
    obj: MuseumObject,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> MuseumObject | None:
    """Refresh one Met object and carry its object and findspot metadata.

    Returning ``None`` is the default-deny rights gate: an object removed from
    the public domain must not survive merely because the bulk dump is stale.
    """
    payload = fetch(OBJECT_API_URL.format(obj.source_id), {}, cache_dir)
    if not payload.get("isPublicDomain"):
        return None
    return replace(
        obj,
        title=(payload.get("title") or obj.title).strip(),
        date_display=(payload.get("objectDate") or obj.date_display).strip(),
        culture=(payload.get("culture") or obj.culture).strip(),
        classification=(payload.get("classification") or obj.classification).strip(),
        medium=(payload.get("medium") or obj.medium).strip(),
        image_url=(
            (payload.get("primaryImageSmall") or "").strip()
            or (payload.get("primaryImage") or "").strip()
        ),
        page_url=(payload.get("objectURL") or obj.page_url).strip(),
        **dict(zip(("start_year", "end_year"), resolve_years(
            (payload.get("objectDate") or obj.date_display).strip(),
            payload.get("objectBeginDate") if isinstance(
                payload.get("objectBeginDate"), int
            ) else obj.start_year,
            payload.get("objectEndDate") if isinstance(
                payload.get("objectEndDate"), int
            ) else obj.end_year,
        ))),
        accession_number=(
            payload.get("accessionNumber") or obj.accession_number
        ).strip(),
        object_name=(payload.get("objectName") or obj.object_name).strip(),
        dimensions=(payload.get("dimensions") or obj.dimensions).strip(),
        geography_type=(
            payload.get("geographyType") or obj.geography_type
        ).strip(),
        city=(payload.get("city") or obj.city).strip(),
        country=(payload.get("country") or obj.country).strip(),
        region=(payload.get("region") or obj.region).strip(),
        subregion=(payload.get("subregion") or obj.subregion).strip(),
        locale=(payload.get("locale") or obj.locale).strip(),
        locus=(payload.get("locus") or obj.locus).strip(),
        excavation=(payload.get("excavation") or obj.excavation).strip(),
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
