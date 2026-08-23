"""Path B CLI plumbing: prospect a ref into proposals + coverage, and report.

All file writes go through injected paths so tests never touch data/.
"""

import json
from pathlib import Path

from bridge import cli as bridge_cli
from bridge import coverage, prospect
from bridge.vocab import periods

REPO_PERIODS = Path(__file__).parents[2] / "data" / "periods.json"

GAZETTEER = ("Babylonia", "Persia")

PASSAGE = (
    "Rav Kahana fled from Babylonia to the land of Israel, "
    "and the matter was reported in Persia."
)


def work():
    from bridge.scholarship.openalex import Work
    return Work("W1", "Silver in Sasanian Persia", 1971, "",
                ("Daniel Sperber",), False, "")


def test_prospect_ref_writes_proposals_and_coverage(tmp_path):
    proposals_path = tmp_path / "proposals.json"
    coverage_path = tmp_path / "coverage.jsonl"

    proposals = bridge_cli.prospect_ref(
        "Bava Kamma 117a", PASSAGE, ["laws-of-theft"],
        Path("/tmp/unused"), periods.load(REPO_PERIODS),
        gazetteer=GAZETTEER, search=lambda q, c, rows=5: [work()],
        proposals_path=proposals_path, coverage_path=coverage_path,
    )

    assert len(proposals) == 1
    stored = json.loads(proposals_path.read_text(encoding="utf-8"))
    assert stored[0]["ref"] == "Bava Kamma 117a"
    assert stored[0]["promoted"] is False

    summary = coverage.summarize(coverage_path)
    assert summary["runs"] == 1
    assert summary["candidates"] == 1
    assert summary["promoted"] == 0


def test_prospect_ref_appends_to_existing_proposals(tmp_path):
    proposals_path = tmp_path / "proposals.json"
    coverage_path = tmp_path / "coverage.jsonl"

    for _ in range(2):
        bridge_cli.prospect_ref(
            "Bava Kamma 117a", PASSAGE, [],
            Path("/tmp/unused"), periods.load(REPO_PERIODS),
            gazetteer=GAZETTEER, search=lambda q, c, rows=5: [work()],
            proposals_path=proposals_path, coverage_path=coverage_path,
        )

    stored = json.loads(proposals_path.read_text(encoding="utf-8"))
    assert len(stored) == 2
    assert coverage.summarize(coverage_path)["runs"] == 2


def test_prospect_ref_with_no_entities_writes_a_zeroed_coverage_line(tmp_path):
    """A passage with no entities still counts as a run — its emptiness is data."""
    proposals_path = tmp_path / "proposals.json"
    coverage_path = tmp_path / "coverage.jsonl"

    def explode(query, cache_dir, rows=5):
        raise AssertionError("no entities means no search")

    proposals = bridge_cli.prospect_ref(
        "Genesis 1:1", "In the beginning.", [],
        Path("/tmp/unused"), periods.load(REPO_PERIODS),
        gazetteer=GAZETTEER, search=explode,
        proposals_path=proposals_path, coverage_path=coverage_path,
    )

    assert proposals == []
    summary = coverage.summarize(coverage_path)
    assert summary["runs"] == 1
    assert summary["candidates"] == 0


def test_prospect_ref_coverage_entry_counts_per_source(tmp_path):
    """The spec wants per-API candidate counts, so value is attributable."""
    coverage_path = tmp_path / "coverage.jsonl"

    bridge_cli.prospect_ref(
        "Bava Kamma 117a", PASSAGE, [],
        Path("/tmp/unused"), periods.load(REPO_PERIODS),
        gazetteer=GAZETTEER, search=lambda q, c, rows=5: [work(), work()],
        proposals_path=tmp_path / "proposals.json", coverage_path=coverage_path,
    )

    entry = json.loads(coverage_path.read_text(encoding="utf-8").splitlines()[0])
    assert entry["sources"]["openalex"] == 2


def test_report_text_states_the_promotion_rate_plainly(tmp_path):
    coverage_path = tmp_path / "coverage.jsonl"
    coverage.record(coverage_path, {"ref": "a", "candidates": 4, "promoted": 1})

    text = bridge_cli.report_text(coverage_path)
    assert "25.0%" in text
    assert "promoted" in text.lower()


def test_report_text_is_honest_about_zero_promotions(tmp_path):
    coverage_path = tmp_path / "coverage.jsonl"
    coverage.record(coverage_path, {"ref": "a", "candidates": 4, "promoted": 0})

    text = bridge_cli.report_text(coverage_path)
    assert "zero" in text.lower()
