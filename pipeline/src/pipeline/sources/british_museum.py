"""British Museum collection-export adapter.

The collection website currently uses private ``/api/_*`` endpoints, but its
edge service rejects ordinary machine requests.  This adapter therefore makes
the stable boundary the museum's own CSV download rather than scraping HTML or
depending on a browser session.  It accepts both the museum's human-readable
column labels and normalized column names used in research exports.
"""

import csv
import re
from collections.abc import Iterable, Iterator

from pipeline.models import MuseumObject
from pipeline.rights import CC_BY_NC_SA

SOURCE = "british-museum"
TERM_ID_SASANIAN = "x14485"
TERM_URL_SASANIAN = "https://www.britishmuseum.org/collection/term/x14485"
COLLECTION_URL = "https://www.britishmuseum.org/collection/object/{}"
IMAGE_RIGHTS = CC_BY_NC_SA
CREDIT_LINE = "© The Trustees of the British Museum"

_YEAR = re.compile(r"(?<!\d)(\d{1,4})(?!\d)")


def _key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (value or "").strip().casefold()).strip("_")


def _row(record: dict) -> dict[str, str]:
    return {_key(str(key)): str(value or "").strip() for key, value in record.items()}


def _first(record: dict[str, str], *names: str) -> str:
    for name in names:
        value = record.get(_key(name), "")
        if value:
            return value
    return ""


def _years(value: str) -> tuple[int | None, int | None]:
    numbers = [int(item) for item in _YEAR.findall(value or "")]
    if not numbers:
        return None, None
    lowered = (value or "").casefold()
    sign = -1 if any(marker in lowered for marker in ("bc", "bce")) else 1
    start = numbers[0] * sign
    end = numbers[1] * sign if len(numbers) > 1 else start
    return (min(start, end), max(start, end))


def parse_csv(handle: Iterable[str]) -> Iterator[MuseumObject]:
    """Normalize rows downloaded from British Museum collection search."""
    for raw in csv.DictReader(handle):
        record = _row(raw)
        source_id = _first(
            record, "unique object id", "unique_object_id", "object id", "id",
            "museum number", "museum_number",
        )
        if not source_id:
            continue
        title = _first(record, "title", "object name", "object_name")
        object_name = _first(record, "object name", "object_name", "name")
        date_display = _first(
            record, "production date", "production_date", "date", "date_display"
        )
        start_year, end_year = _years(date_display)
        image_url = _first(
            record, "image url", "image_url", "image", "preview", "thumbnail"
        )
        page_url = _first(record, "object url", "object_url", "page url", "page_url")
        if not page_url and source_id:
            page_url = COLLECTION_URL.format(source_id)
        yield MuseumObject(
            source=SOURCE,
            source_id=source_id,
            accession_number=_first(record, "museum number", "museum_number"),
            title=title or object_name or source_id,
            object_name=object_name,
            date_display=date_display,
            start_year=start_year,
            end_year=end_year,
            culture=_first(
                record, "culture period dynasty", "culture_period_dynasty",
                "culture", "period", "material culture", "material_culture",
            ),
            classification=_first(record, "object type", "object_type", "classification"),
            medium=_first(record, "materials", "material", "medium"),
            dimensions=_first(record, "dimensions", "dimension"),
            geography_type=_first(record, "place type", "place_type", "geography type"),
            country=_first(record, "country"),
            region=_first(record, "region"),
            subregion=_first(record, "subregion"),
            locale=_first(record, "production place", "production_place", "place"),
            locus=_first(record, "findspot", "find spot", "find_spot"),
            excavation=_first(record, "excavation"),
            rights=IMAGE_RIGHTS if image_url else "",
            credit_line=CREDIT_LINE if image_url else "",
            image_url=image_url,
            page_url=page_url,
        )
