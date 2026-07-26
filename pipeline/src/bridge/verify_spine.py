"""Check the Atlas concept spine's AAT ids against the live vocabulary.

The ids in data/concepts.json were written by hand and at least one was wrong:
'oil-lamp' originally carried 300037588, but the AAT term 'oil lamps' is
300037630. This reports mismatches rather than fixing them, because picking
the right concept from several candidates is an editorial call.
"""

from pathlib import Path

from bridge.vocab import getty
from pipeline.concepts import Concept


def check(
    concepts: list[Concept],
    cache_dir: Path,
    lookup=getty.lookup,
) -> list[str]:
    """Human-readable problems; empty list means every AAT id checks out."""
    problems: list[str] = []

    for concept in concepts:
        if not concept.aat:
            # Deliberately empty for concepts that are subjects rather than
            # object types - "Creation" is a thing paintings depict, not a
            # thing AAT catalogues. Nothing to verify.
            continue

        candidates: list[getty.AATConcept] = []
        for label in concept.labels_en:
            candidates.extend(lookup(label, cache_dir))
            candidates.extend(lookup(f"{label}s", cache_dir))

        ids = {c.aat_id for c in candidates}
        if not ids:
            problems.append(
                f"{concept.slug}: no AAT concept matches any of {concept.labels_en}"
            )
        elif concept.aat not in ids:
            suggestion = ", ".join(
                f"{c.aat_id} ({c.label})" for c in candidates[:4]
            )
            problems.append(
                f"{concept.slug}: AAT {concept.aat} not among matches - try {suggestion}"
            )

    return problems
