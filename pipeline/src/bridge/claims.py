"""The claim store: what a scholar said, about which passage, with what backing.

A claim is the unit of this layer. It is not a paper and not an object -
those are attributes. `assertion` is always written by a human or quoted from
a located source, never generated.
"""

import json
from dataclasses import dataclass
from pathlib import Path

LINK_TYPES = frozenset({"direct", "contextual", "parallel"})
SCHOLARLY_LINK_TYPES = frozenset({"direct", "contextual"})
PROVENANCE = frozenset({"manual", "resolved", "prospected"})


@dataclass(frozen=True)
class Claim:
    claim_id: str
    passage_refs: tuple[str, ...]
    assertion: str
    citation_display: str = ""
    citation_url: str = ""
    link_type: str = "parallel"
    provenance: str = "manual"
    notes: str = ""


def load(path: Path) -> list[Claim]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        Claim(
            claim_id=entry["claim_id"],
            passage_refs=tuple(entry.get("passage_refs", [])),
            assertion=entry.get("assertion", ""),
            citation_display=entry.get("citation_display", ""),
            citation_url=entry.get("citation_url", ""),
            link_type=entry.get("link_type", "parallel"),
            provenance=entry.get("provenance", "manual"),
            notes=entry.get("notes", ""),
        )
        for entry in payload
    ]


def validate(items: list[Claim]) -> list[str]:
    """Human-readable problems; empty list means the store is sound."""
    problems: list[str] = []
    seen: set[str] = set()

    for claim in items:
        if claim.claim_id in seen:
            problems.append(f"duplicate claim_id: {claim.claim_id}")
        seen.add(claim.claim_id)

        if claim.link_type not in LINK_TYPES:
            problems.append(
                f"{claim.claim_id}: unknown link_type '{claim.link_type}'"
            )
        if not claim.assertion.strip():
            problems.append(f"{claim.claim_id}: empty assertion")
        if not claim.passage_refs:
            problems.append(f"{claim.claim_id}: no passage_refs")
        if claim.provenance not in PROVENANCE:
            problems.append(
                f"{claim.claim_id}: unknown provenance '{claim.provenance}'"
            )
        if (
            claim.link_type in SCHOLARLY_LINK_TYPES
            and not claim.citation_display.strip()
        ):
            problems.append(
                f"{claim.claim_id}: link_type '{claim.link_type}' requires a citation"
            )

    return problems


def to_atlas_contract(
    items: list[Claim],
    pairings: dict[str, str],
) -> dict[str, dict]:
    """Render claims into the shape the Atlas build reads.

    `pairings` maps claim_id -> pairing_id. A claim not yet attached to a
    pairing is skipped rather than guessed at.
    """
    contract: dict[str, dict] = {}
    for claim in items:
        pairing_id = pairings.get(claim.claim_id)
        if not pairing_id:
            continue
        contract[pairing_id] = {
            "assertion": claim.assertion,
            "citation_display": claim.citation_display,
            "citation_url": claim.citation_url,
        }
    return contract
