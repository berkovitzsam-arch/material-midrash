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

_QUERY = """SELECT ?s ?label WHERE {{
  ?s a skos:Concept ;
     skos:inScheme aat: ;
     xl:prefLabel [ xl:literalForm ?label ] .
  FILTER(LCASE(STR(?label)) = "{term}")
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
    """AAT concepts whose preferred label exactly matches `term`."""
    cleaned = _escape(term).lower()
    if not cleaned:
        return []

    payload = fetch(SPARQL_URL, {"query": _QUERY.format(term=cleaned)}, cache_dir)
    bindings = (payload.get("results") or {}).get("bindings") or []

    concepts: list[AATConcept] = []
    for row in bindings:
        uri = (row.get("s") or {}).get("value", "")
        label = (row.get("label") or {}).get("value", "")
        if not uri:
            continue
        concepts.append(AATConcept(
            aat_id=uri.rsplit("/", 1)[-1],
            label=label,
            uri=uri,
        ))
    return concepts
