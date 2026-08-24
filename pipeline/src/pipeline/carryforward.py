"""Plan the migration of review verdicts across a discovery re-run.

Re-running ``world-discover`` regenerates every candidate id from
(world slug, family, object key, ref, lexeme), so matcher and config fixes
change the population and a decision's id can vanish while its pairing - the
same object beside the same passage - survives under a new id. The editorial
approvals reference those ids directly (``world-build`` reads them from the
review JSON), so before any queue is overwritten the migration must be
planned.

This module is pure analysis: it writes nothing. For each non-reject decision
it reports one of:

* ``survived``  - the candidate id exists unchanged in the new queue;
* ``rematched`` - the id is gone but an (object_key, text_ref) pair exists in
  the new queue; the pick is deterministic and flagged when ambiguous;
* ``orphaned``  - neither; the verdict no longer resolves to anything.

Usage::

    python -m pipeline.carryforward OLD-PILOT.json NEW-PILOT.json [REVIEW.json]

The review path defaults to the sibling of the old queue named after its
world slug. Output is a markdown plan on stdout.
"""

from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import sys

SURVIVED = "survived"
REMATCHED = "rematched"
ORPHANED = "orphaned"

_NON_REJECT = {"shortlist", "hold"}


def queue_candidates(queue: dict) -> list[dict]:
    return [
        candidate
        for family in queue.get("families", [])
        for candidate in family.get("candidates", [])
    ]


def _candidate_lexeme(candidate: dict) -> str:
    lexeme = candidate.get("lexeme")
    if isinstance(lexeme, dict):
        return lexeme.get("term", "")
    return lexeme or ""


def _index_by_id(candidates: list[dict]) -> dict[str, dict]:
    return {candidate["id"]: candidate for candidate in candidates}


def _index_by_pair(candidates: list[dict]) -> dict[tuple[str, str], list[dict]]:
    pairs: dict[tuple[str, str], list[dict]] = {}
    for candidate in candidates:
        key = (candidate.get("object_key", ""), candidate.get("text_ref", ""))
        pairs.setdefault(key, []).append(candidate)
    for matches in pairs.values():
        matches.sort(key=lambda item: item["id"])
    return pairs


@dataclass(frozen=True)
class CarryOutcome:
    candidate_id: str
    decision: str
    editorial_decision: str | None
    object_key: str
    text_ref: str
    lexeme: str
    status: str
    new_candidate_id: str | None = None
    note: str = ""


def classify(decision: dict, by_id: dict, by_pair: dict) -> CarryOutcome:
    old_id = decision.get("candidate_id", "")
    base = CarryOutcome(
        candidate_id=old_id,
        decision=decision.get("decision", ""),
        editorial_decision=decision.get("editorial_decision"),
        object_key=decision.get("object_key", ""),
        text_ref=decision.get("text_ref", ""),
        lexeme=decision.get("lexeme", ""),
        status=ORPHANED,
    )
    if old_id in by_id:
        return replace_status(base, SURVIVED, by_id[old_id]["id"])

    key = (base.object_key, base.text_ref)
    if not key[0] or not key[1] or key not in by_pair:
        return replace_status(
            base, ORPHANED, None,
            "no object_key/text_ref recorded" if not key[0] or not key[1] else "",
        )

    matches = by_pair[key]
    same_lexeme = [
        c for c in matches if _candidate_lexeme(c) == base.lexeme
    ]
    if len(matches) > 1:
        # Deterministic: prefer the shared lexeme, then lowest id. Flagged so
        # a human confirms the rematch rather than trusting the tiebreak.
        pool = same_lexeme or matches
        chosen = min(pool, key=lambda item: item["id"])
        note = (
            f"ambiguous: {len(matches)} candidates share "
            f"{key[0]} × {key[1]}"
            + ("; matched the decision's lexeme" if same_lexeme else "")
            + "; picked deterministically"
        )
    else:
        chosen, note = matches[0], ""
    return replace_status(base, REMATCHED, chosen["id"], note)


def replace_status(outcome: CarryOutcome, status: str, new_id: str | None, note: str = "") -> CarryOutcome:
    from dataclasses import replace

    return replace(outcome, status=status, new_candidate_id=new_id, note=note)


def plan(old_queue: dict, review: dict, new_queue: dict) -> list[CarryOutcome]:
    """Classify every non-reject decision against the new queue."""
    new_candidates = queue_candidates(new_queue)
    by_id = _index_by_id(new_candidates)
    by_pair = _index_by_pair(new_candidates)
    outcomes = []
    for decision in review.get("decisions", []):
        if decision.get("decision") not in _NON_REJECT:
            continue
        outcomes.append(classify(decision, by_id, by_pair))
    return outcomes


def counts(outcomes: list[CarryOutcome]) -> Counter:
    return Counter(outcome.status for outcome in outcomes)


def render_markdown(outcomes: list[CarryOutcome]) -> str:
    lines = ["# Carry-forward plan", ""]
    lines.append("| Status | Decision | Editorial | Object | Text ref | Lexeme | New candidate id | Note |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for outcome in outcomes:
        lines.append(
            f"| {outcome.status} | {outcome.decision} "
            f"| {outcome.editorial_decision or '—'} "
            f"| {outcome.object_key} | {outcome.text_ref} | {outcome.lexeme} "
            f"| {outcome.new_candidate_id or '—'} | {outcome.note} |"
        )
    approved = [o for o in outcomes if o.editorial_decision == "approved"]
    if approved:
        tally = counts(approved)
        lines.append("")
        lines.append(
            f"**Approved:** {len(approved)} decisions — "
            f"{tally[SURVIVED]} survived · {tally[REMATCHED]} rematched · "
            f"{tally[ORPHANED]} orphaned"
        )
    other = [o for o in outcomes if o.editorial_decision != "approved"]
    if other:
        tally = counts(other)
        label = ", ".join(sorted({o.decision for o in other}))
        lines.append("")
        lines.append(
            f"**{label.capitalize()}:** {len(other)} decisions — "
            f"{tally[SURVIVED]} survived · {tally[REMATCHED]} rematched · "
            f"{tally[ORPHANED]} orphaned"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(
            "usage: python -m pipeline.carryforward OLD-PILOT NEW-PILOT [REVIEW]",
            file=sys.stderr,
        )
        return 2
    old_path, new_path = Path(argv[0]), Path(argv[1])
    review_path = Path(argv[2]) if len(argv) > 2 else _default_review_path(old_path)
    old_queue = json.loads(old_path.read_text(encoding="utf-8"))
    new_queue = json.loads(new_path.read_text(encoding="utf-8"))
    review = json.loads(review_path.read_text(encoding="utf-8"))
    print(render_markdown(plan(old_queue, review, new_queue)), end="")
    return 0


def _default_review_path(old_queue_path: Path) -> Path:
    old_queue = json.loads(old_queue_path.read_text(encoding="utf-8"))
    slug = old_queue.get("world", {}).get("slug", old_queue_path.stem.replace("-pilot", ""))
    return old_queue_path.parent / f"{slug}-review.json"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
