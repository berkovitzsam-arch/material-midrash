"""Getty AAT lookup over the public SPARQL endpoint.

AAT is the closest thing available to a controlled vocabulary shared between
museums and this project. It matters more here than usual because Sefaria
topics carry no Wikidata IDs, so AAT is the only stable identifier a concept
and a museum record can both point at.

The endpoint needs no key and ships Getty's default prefixes (skos, aat, xl).
"""

from dataclasses import dataclass
from pathlib import Path

from pipeline import http_cache

SPARQL_URL = "https://vocab.getty.edu/sparql.json"

# luc:term hits Getty's Lucene index. The obvious alternative - FILTER over
# every xl:prefLabel in AAT - times out with Getty's own 499 code on common
# words like "candelabrum". Do not "simplify" this back to a FILTER.
_QUERY = """SELECT ?s ?label {{
  ?s a skos:Concept ; skos:inScheme aat: ;
     luc:term "{term}" ;
     xl:prefLabel [ xl:literalForm ?label ] .
}} LIMIT 10"""


@dataclass(frozen=True)
class AATConcept:
    aat_id: str
    label: str
    uri: str


def _escape(term: str) -> str:
    """Neutralize quotes and braces so a term cannot rewrite the query."""
    return (
        term.replace("\\", "")
        .replace('"', "")
        .replace("{", "")
        .replace("}", "")
        .replace("#", "")
        .strip()
    )


def lookup(
    term: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> list[AATConcept]:
    """AAT concepts matching `term` in Getty's full-text index.

    This is a search, not an exact-label match: results are candidates for a
    human to choose between, not an answer. Returns [] on a transport error
    rather than raising, so one slow term cannot abort a whole spine check.
    """
    cleaned = _escape(term).lower()
    if not cleaned:
        return []

    try:
        payload = fetch(SPARQL_URL, {"query": _QUERY.format(term=cleaned)}, cache_dir)
    except Exception:
        return []

    bindings = (payload.get("results") or {}).get("bindings") or []

    concepts: list[AATConcept] = []
    seen: set[str] = set()
    for row in bindings:
        uri = (row.get("s") or {}).get("value", "")
        label = (row.get("label") or {}).get("value", "")
        if not uri or uri in seen:
            continue
        seen.add(uri)
        concepts.append(AATConcept(
            aat_id=uri.rsplit("/", 1)[-1],
            label=label,
            uri=uri,
        ))
    return concepts
