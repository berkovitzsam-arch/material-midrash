import json

from bridge import coverage


def test_record_appends_a_line(tmp_path):
    path = tmp_path / "coverage.jsonl"
    coverage.record(path, {"ref": "Bava Kamma 117a", "candidates": 3, "promoted": 0})
    coverage.record(path, {"ref": "Exodus 25:31", "candidates": 5, "promoted": 2})

    lines = path.read_text(encoding="utf-8").strip().split("\n")
    assert len(lines) == 2
    assert json.loads(lines[0])["ref"] == "Bava Kamma 117a"


def test_summarize_reports_promotion_rate(tmp_path):
    path = tmp_path / "coverage.jsonl"
    coverage.record(path, {"ref": "a", "candidates": 4, "promoted": 0})
    coverage.record(path, {"ref": "b", "candidates": 6, "promoted": 1})

    summary = coverage.summarize(path)
    assert summary["runs"] == 2
    assert summary["candidates"] == 10
    assert summary["promoted"] == 1
    assert summary["promotion_rate"] == 0.1


def test_summarize_of_missing_file_is_zeroed(tmp_path):
    summary = coverage.summarize(tmp_path / "nothing.jsonl")
    assert summary["runs"] == 0
    assert summary["promotion_rate"] == 0.0


def test_summarize_handles_zero_candidates_without_dividing_by_zero(tmp_path):
    path = tmp_path / "coverage.jsonl"
    coverage.record(path, {"ref": "a", "candidates": 0, "promoted": 0})
    assert coverage.summarize(path)["promotion_rate"] == 0.0


def test_verdict_says_when_nothing_was_ever_promoted(tmp_path):
    """The spec: near-zero promotion is stated honestly, never hidden."""
    path = tmp_path / "coverage.jsonl"
    for ref in ("a", "b", "c"):
        coverage.record(path, {"ref": ref, "candidates": 5, "promoted": 0})

    verdict = coverage.verdict(coverage.summarize(path))
    assert "zero" in verdict.lower()
    assert "promot" in verdict.lower()


def test_verdict_says_no_data_yet_for_an_empty_log(tmp_path):
    verdict = coverage.verdict(coverage.summarize(tmp_path / "none.jsonl"))
    assert "no " in verdict.lower()


def test_verdict_recommends_deleting_path_b_at_scale_with_near_zero_rate(tmp_path):
    path = tmp_path / "coverage.jsonl"
    for i in range(50):
        coverage.record(path, {"ref": f"r{i}", "candidates": 4, "promoted": 0})

    summary = coverage.summarize(path)
    assert summary["runs"] >= 50
    assert "delete" in coverage.verdict(summary).lower()


def test_verdict_is_neutral_while_a_rate_is_healthy(tmp_path):
    path = tmp_path / "coverage.jsonl"
    coverage.record(path, {"ref": "a", "candidates": 9, "promoted": 1})

    verdict = coverage.verdict(coverage.summarize(path))
    assert "delete" not in verdict.lower()
    assert "zero" not in verdict.lower()
