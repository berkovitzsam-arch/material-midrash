"""Resolve a free-text citation to a DOI and a legal open-access copy.

Chain: OpenAlex for the work, then Unpaywall for the best OA location.
Returns None when the work cannot be found, which for pre-DOI Jewish studies
is the common case and not an error - the citation then renders as plain
text, which is what a footnote is.
"""

from dataclasses import dataclass
from pathlib import Path

from bridge.scholarship import openalex
from pipeline import http_cache

UNPAYWALL_URL = "https://api.unpaywall.org/v2/{doi}"


@dataclass(frozen=True)
class Resolution:
    doi: str
    oa_url: str
    matched_title: str
    source: str


def citation(
    query: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> Resolution | None:
    if not (query or "").strip():
        return None

    works = openalex.search(query, cache_dir, rows=1, fetch=fetch)
    if not works:
        return None

    work = works[0]
    if not work.doi:
        return Resolution(
            doi="",
            oa_url=work.oa_url,
            matched_title=work.title,
            source="openalex",
        )

    payload = fetch(
        UNPAYWALL_URL.format(doi=work.doi),
        {"email": openalex.contact_email()},
        cache_dir,
    )
    best = payload.get("best_oa_location") or {}
    oa_url = (best.get("url_for_pdf") or best.get("url") or "").strip()

    return Resolution(
        doi=work.doi,
        oa_url=oa_url or work.oa_url,
        matched_title=work.title,
        source="openalex+unpaywall",
    )
