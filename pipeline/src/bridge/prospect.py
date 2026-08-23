"""Path B: look for scholarship about a passage, automatically.

Measured expectations, so nobody is surprised: OpenAlex could not find either
Sperber work by title; records for older Jewish studies carry no references or
citations; and Sefaria's topics for Bava Kamma 117a are halakhic tags naming
no place or period. Entity extraction therefore reads the passage text with a
gazetteer rather than trusting topic tags.

The gazetteer lives here as a constant rather than under data/ so the module
is self-contained; it holds the places a rabbinic passage might name, in the
forms scholarship uses.

Nothing here publishes. Every proposal waits for a human.
"""

import re
from pathlib import Path

from bridge.scholarship import openalex
from bridge.vocab import periods
from bridge.vocab.periods import Period

GAZETTEER: tuple[str, ...] = (
    "Babylonia", "Babylon", "Persia", "Ctesiphon", "Nehardea", "Pumbedita",
    "Sura", "Mahoza", "Mesopotamia", "Assyria", "Nineveh", "Susa", "Shushan",
    "Jerusalem", "Judea", "Galilee", "Tiberias", "Sepphoris", "Caesarea",
    "Alexandria", "Egypt", "Rome", "Antioch", "Damascus", "Tyre", "Sidon",
)


def entities(
    passage_text: str,
    topics: list[str],
    period_table: list[Period],
    gazetteer: tuple[str, ...] = GAZETTEER,
) -> list[str]:
    """Searchable entities for a passage: places, periods, and topic tags."""
    found: list[str] = []

    haystack = (passage_text or "").lower()
    for name in gazetteer:
        if re.search(rf"\b{re.escape(name.lower())}\b", haystack):
            if name not in found:
                found.append(name)

    for period in periods.match(passage_text, period_table):
        if period.label not in found:
            found.append(period.label)

    for topic in topics:
        readable = topic.replace("-", " ").strip()
        if readable and readable not in found:
            found.append(readable)

    return found


def propose(
    ref: str,
    passage_text: str,
    topics: list[str],
    cache_dir: Path,
    period_table: list[Period],
    gazetteer: tuple[str, ...] = GAZETTEER,
    search=openalex.search,
) -> list[dict]:
    """Candidate works for a passage. Always unpromoted."""
    found = entities(passage_text, topics, period_table, gazetteer)
    if not found:
        return []

    query = " ".join(found[:6])
    proposals: list[dict] = []
    for work in search(query, cache_dir, rows=5):
        proposals.append({
            "ref": ref,
            "entities": found,
            "query": query,
            "source": "openalex",
            "openalex_id": work.openalex_id,
            "title": work.title,
            "year": work.year,
            "doi": work.doi,
            "authors": list(work.authors),
            "oa_url": work.oa_url,
            "promoted": False,
        })
    return proposals
