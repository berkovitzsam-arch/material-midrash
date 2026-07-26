"""Turn a prose assertion into museum-queryable facets.

This is the component that makes a non-obvious pairing reachable. A museum
record for a Sasanian bowl says nothing about Rav Kahana, and never will.
But it does say 'Sasanian' and 'silver', and so does the claim - once the
claim has been reduced to facets.

Extraction is dictionary-based on purpose. A model asked to 'find the
materials' will confidently invent one; a word list cannot.
"""

import re
from pathlib import Path

from bridge.facets import Facets
from bridge.vocab import getty, periods
from bridge.vocab.periods import Period

#: Materials worth filtering museum collections by. Extend as needed - a
#: missing word makes a claim less findable, never wrong.
MATERIALS = (
    "silver", "gold", "bronze", "copper", "iron", "glass", "ivory",
    "terracotta", "ceramic", "clay", "stone", "marble", "alabaster",
    "wood", "silk", "wool", "linen", "parchment", "papyrus",
)

#: Object types worth filtering by.
OBJECT_TYPES = (
    "vessel", "vessels", "bowl", "bowls", "plate", "plates", "cup", "cups",
    "lamp", "lamps", "coin", "coins", "seal", "seals", "textile", "textiles",
    "jar", "jars", "relief", "reliefs", "statue", "statues", "amulet",
    "amulets", "ring", "rings", "crown", "crowns", "scroll", "scrolls",
)


def _find_words(text: str, vocabulary: tuple[str, ...]) -> list[str]:
    """Whole-word matches, so 'silverware' does not yield 'silver'."""
    haystack = (text or "").lower()
    found: list[str] = []
    for word in vocabulary:
        if re.search(rf"\b{re.escape(word)}\b", haystack) and word not in found:
            found.append(word)
    return found


def from_assertion(
    text: str,
    cache_dir: Path,
    period_table: list[Period],
    lookup=getty.lookup,
) -> Facets:
    """Reduce an assertion to facets. Never invents; only recognizes."""
    if not (text or "").strip():
        return Facets()

    materials = _find_words(text, MATERIALS)
    object_types = _find_words(text, OBJECT_TYPES)
    matched_periods = periods.match(text, period_table)

    aat_ids: list[str] = []
    for term in (*materials, *object_types):
        for concept in lookup(term, cache_dir):
            if concept.aat_id not in aat_ids:
                aat_ids.append(concept.aat_id)

    start_year = min((p.start_year for p in matched_periods), default=None)
    end_year = max((p.end_year for p in matched_periods), default=None)

    return Facets(
        materials=tuple(materials),
        object_types=tuple(object_types),
        aat_ids=tuple(aat_ids),
        cultures=tuple(p.label for p in matched_periods),
        start_year=start_year,
        end_year=end_year,
    )
