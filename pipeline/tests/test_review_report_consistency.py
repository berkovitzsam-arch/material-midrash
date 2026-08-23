"""The review report's headline numbers must match the review JSON.

The report's narrative is hand-written, but its coverage line is derived. It has
already drifted once: a generator was re-run and silently reverted a hand edit,
and later that generator was lost to a temp-directory cleanup while the report it
produced stayed in the repo. This test makes the drift impossible to miss.
"""

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
REVIEW = REPO / "data" / "worlds" / "babylonian-talmud-review.json"
REPORT = REPO / "data" / "worlds" / "babylonian-talmud-review-report.md"
PILOT = REPO / "data" / "worlds" / "babylonian-talmud-pilot.json"


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_every_current_candidate_has_exactly_one_verdict():
    review, pilot = _load(REVIEW), _load(PILOT)
    queue = [c["id"] for f in pilot["families"] for c in f["candidates"]]
    decided = [d for d in review["decisions"] if d.get("in_current_queue")]
    ids = [d["candidate_id"] for d in decided]
    assert len(ids) == len(set(ids)), "a candidate was adjudicated twice"
    assert set(ids) == set(queue), "the review and the queue disagree about which candidates exist"


def test_coverage_totals_sum_and_match_the_queue():
    review, pilot = _load(REVIEW), _load(PILOT)
    coverage = review["coverage"]
    queue_size = sum(len(f["candidates"]) for f in pilot["families"])
    assert coverage["input_candidates"] == queue_size
    assert coverage["reviewed_candidates"] == queue_size
    assert (
        coverage["shortlisted"] + coverage["held"] + coverage["rejected"] == queue_size
    ), "coverage totals do not sum to the queue"


def test_the_report_headline_matches_the_review_json():
    review = _load(REVIEW)
    coverage = review["coverage"]
    line = next(
        l for l in REPORT.read_text(encoding="utf-8").splitlines()
        if l.startswith("**Coverage:**")
    )
    numbers = [int(n) for n in re.findall(r"\d+", line)]
    assert numbers[:5] == [
        coverage["reviewed_candidates"], coverage["input_candidates"],
        coverage["shortlisted"], coverage["held"], coverage["rejected"],
    ], f"report headline {numbers[:5]} disagrees with the review JSON {coverage}"


def test_no_contextual_or_direct_verdict_lacks_a_citation():
    for decision in _load(REVIEW)["decisions"]:
        if decision["suggested_link_type"] in {"contextual", "direct"}:
            assert decision["sources"], (
                f"{decision['candidate_id']} claims "
                f"{decision['suggested_link_type']} with no source"
            )


def test_only_shortlisted_candidates_carry_a_link_type_or_assertion():
    for decision in _load(REVIEW)["decisions"]:
        if decision["decision"] != "shortlist":
            assert decision["suggested_link_type"] is None
            assert decision["suggested_assertion"] == ""
