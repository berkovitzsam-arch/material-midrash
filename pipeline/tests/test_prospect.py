from pathlib import Path

from bridge import prospect
from bridge.vocab import periods

REPO_PERIODS = Path(__file__).parents[2] / "data" / "periods.json"

GAZETTEER = ("Babylonia", "Persia", "Ctesiphon", "Nehardea", "Pumbedita")

PASSAGE = (
    "Rav Kahana fled from Babylonia to the land of Israel, "
    "and the matter was reported in Persia."
)


def table():
    return periods.load(REPO_PERIODS)


def test_default_gazetteer_names_the_places_rabbinic_passages_use():
    for place in ("Babylonia", "Persia", "Ctesiphon", "Nehardea", "Pumbedita",
                  "Mahoza", "Sura", "Jerusalem"):
        assert place in prospect.GAZETTEER


def test_entities_found_in_passage_text_not_just_topics():
    """Sefaria's topics for Bava Kamma 117a name no place; the text does."""
    found = prospect.entities(PASSAGE, [], table(), GAZETTEER)
    assert "Babylonia" in found
    assert "Persia" in found


def test_entities_include_sefaria_topics():
    found = prospect.entities(PASSAGE, ["laws-of-theft"], table(), GAZETTEER)
    assert "laws of theft" in found


def test_entities_include_matched_periods():
    found = prospect.entities("a Sasanian silver plate", [], table(), GAZETTEER)
    assert "Sasanian" in found


def test_entities_deduplicate():
    found = prospect.entities("Persia, Persia, Persia", [], table(), GAZETTEER)
    assert found.count("Persia") == 1


def test_propose_returns_scored_candidates():
    def fake_search(query, cache_dir, rows=5):
        from bridge.scholarship.openalex import Work
        return [Work(
            openalex_id="W1", title="Silver in Sasanian Persia",
            year=1971, doi="", authors=("Daniel Sperber",),
            is_oa=False, oa_url="",
        )]

    proposals = prospect.propose(
        "Bava Kamma 117a", PASSAGE, [], Path("/tmp/unused"), table(),
        GAZETTEER, search=fake_search,
    )
    assert proposals
    assert proposals[0]["title"] == "Silver in Sasanian Persia"
    assert proposals[0]["ref"] == "Bava Kamma 117a"
    assert proposals[0]["promoted"] is False


def test_propose_never_marks_anything_promoted():
    """Promotion is a human act. Nothing here may pre-approve itself."""
    from bridge.scholarship.openalex import Work

    def fake_search(query, cache_dir, rows=5):
        return [Work("W1", "Anything", 2000, "", (), False, "")]

    proposals = prospect.propose(
        "Bava Kamma 117a", PASSAGE, [], Path("/tmp/unused"), table(),
        GAZETTEER, search=fake_search,
    )
    assert all(p["promoted"] is False for p in proposals)


def test_propose_with_no_entities_searches_nothing():
    calls = []

    def spy_search(query, cache_dir, rows=5):
        calls.append(query)
        return []

    proposals = prospect.propose(
        "Genesis 1:1", "In the beginning.", [], Path("/tmp/unused"), table(),
        GAZETTEER, search=spy_search,
    )
    assert calls == []
    assert proposals == []


def test_propose_builds_its_query_from_entities():
    captured = {}

    def fake_search(query, cache_dir, rows=5):
        captured["query"] = query
        return []

    prospect.propose(
        "Bava Kamma 117a", PASSAGE, ["laws-of-theft"], Path("/tmp/unused"),
        table(), GAZETTEER, search=fake_search,
    )
    assert "Babylonia" in captured["query"]
    assert "Persia" in captured["query"]
