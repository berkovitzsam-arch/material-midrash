"""Compile approved pairings into the single JSON file the site reads.

Nothing absent from approvals["approved"] reaches this output, and nothing
claiming scholarly support reaches it without a citation.
"""

from pipeline.concepts import Concept
from pipeline import rights
from pipeline.sefaria import Passage

#: Link types that assert a scholar said something, and therefore need a citation.
SCHOLARLY_LINK_TYPES = frozenset({"direct", "contextual"})


class UnsupportedClaimError(Exception):
    """A pairing claims scholarly support but carries no citation."""


class PublicationRightsError(Exception):
    """An approved object cannot be published in the declared site mode."""


def _passage_dict(passage: Passage) -> dict:
    return {
        "ref": passage.ref,
        "he_ref": passage.he_ref,
        "hebrew": passage.hebrew,
        "english": passage.english,
        "hebrew_version": passage.hebrew_version,
        "english_version": passage.english_version,
        "hebrew_license": passage.hebrew_license,
        "english_license": passage.english_license,
    }


def build_payload(
    candidate_entries: list[dict],
    approvals: dict,
    spine: list[Concept],
    passages: dict[str, Passage],
    claims: dict[str, dict] | None = None,
    current_portion: str = "",
    publication_mode: str = "noncommercial",
) -> dict:
    claims = claims or {}
    link_types = {
        entry["id"]: entry.get("link_type", "parallel")
        for entry in approvals.get("approved", [])
    }
    by_concept: dict[str, list[dict]] = {}

    for entry in candidate_entries:
        pairing_id = entry["id"]
        if pairing_id not in link_types:
            continue

        link_type = link_types[pairing_id]
        claim = claims.get(pairing_id, {})
        citation = claim.get("citation_display", "")

        if link_type in SCHOLARLY_LINK_TYPES and not citation:
            raise UnsupportedClaimError(
                f"{pairing_id} is marked '{link_type}' but has no citation_display "
                f"in claims.json. Add the citation or downgrade it to 'parallel'."
            )

        obj = dict(entry["object"])
        rights_problems = rights.publication_errors(
            obj.get("rights"),
            publication_mode=publication_mode,
            credit_line=obj.get("credit_line", ""),
            page_url=obj.get("page_url", ""),
        )
        if rights_problems:
            raise PublicationRightsError(
                f"{pairing_id} cannot enter the {publication_mode} build: "
                + "; ".join(rights_problems)
            )
        obj["link_type"] = link_type
        obj["assertion"] = claim.get("assertion", "")
        obj["citation_display"] = citation
        obj["citation_url"] = claim.get("citation_url", "")
        by_concept.setdefault(entry["concept"]["slug"], []).append(obj)

    concepts_payload = []
    for concept in spine:
        objects = by_concept.get(concept.slug, [])
        if not objects:
            continue
        concepts_payload.append({
            "slug": concept.slug,
            "display_en": concept.display_en,
            "display_he": concept.display_he,
            "layers": list(concept.layers),
            "portions": list(concept.portions),
            "objects": objects,
            "passages": [
                _passage_dict(passages[ref]) for ref in concept.refs
                if ref in passages
            ],
        })

    portions: dict[str, list[str]] = {}
    for concept in concepts_payload:
        for portion in concept["portions"]:
            portions.setdefault(portion, []).append(concept["slug"])

    return {
        "concepts": concepts_payload,
        "portions": portions,
        "current_portion": current_portion,
        "publication_mode": publication_mode,
    }
