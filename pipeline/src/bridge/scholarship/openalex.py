"""OpenAlex client. No key; a contact email is sent for the polite pool.

Coverage warning, measured 2026-07-24: OpenAlex indexes this project's target
corpus unevenly. Sperber's monographs are present; his 1970 Persica article
and 1982 Irano-Judaica chapter are not findable by title. Records for older
humanities work often have no references, no citations, and useless topic
tags - one record for 'Nautica Talmudica' is a review of the book rather than
the book. Treat a miss as normal.

Semantic Scholar is deliberately absent: it returns 429 without a key, and
keys are requested by Sam personally, never by an agent.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from pipeline import http_cache

API_URL = "https://api.openalex.org/works"
DEFAULT_EMAIL = "opensource@example.invalid"


@dataclass(frozen=True)
class Work:
    openalex_id: str
    title: str
    year: int | None
    doi: str
    authors: tuple[str, ...]
    is_oa: bool
    oa_url: str


def contact_email() -> str:
    return os.environ.get("CONTACT_EMAIL") or DEFAULT_EMAIL


def _strip_doi(value: str | None) -> str:
    if not value:
        return ""
    return value.replace("https://doi.org/", "").replace("http://doi.org/", "").strip()


def search(
    query: str,
    cache_dir: Path,
    rows: int = 5,
    fetch=http_cache.get_json,
) -> list[Work]:
    cleaned = (query or "").strip()
    if not cleaned:
        return []

    payload = fetch(
        API_URL,
        {"search": cleaned, "per-page": rows, "mailto": contact_email()},
        cache_dir,
    )

    works: list[Work] = []
    for record in payload.get("results", []):
        open_access = record.get("open_access") or {}
        works.append(Work(
            openalex_id=str(record.get("id", "")).rsplit("/", 1)[-1],
            title=record.get("title") or "",
            year=record.get("publication_year"),
            doi=_strip_doi(record.get("doi")),
            authors=tuple(
                (a.get("author") or {}).get("display_name", "")
                for a in record.get("authorships", [])
            ),
            is_oa=bool(open_access.get("is_oa")),
            oa_url=open_access.get("oa_url") or "",
        ))
    return works
