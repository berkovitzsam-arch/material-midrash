from pathlib import Path

from bridge import normalize
from bridge.vocab import periods
from bridge.vocab.getty import AATConcept

REPO_PERIODS = Path(__file__).parents[2] / "data" / "periods.json"

ASSERTION = "Silver vessels marked status in Sasanian court culture."


def fake_lookup(term, cache_dir, **kwargs):
    table = {
        "silver": [AATConcept("300011029", "silver",
                              "http://vocab.getty.edu/aat/300011029")],
        "vessels": [AATConcept("300193015", "vessels",
                               "http://vocab.getty.edu/aat/300193015")],
    }
    return table.get(term.lower(), [])


def table():
    return periods.load(REPO_PERIODS)


def test_extracts_material():
    result = normalize.from_assertion(
        ASSERTION, Path("/tmp/unused"), table(), lookup=fake_lookup
    )
    assert "silver" in result.materials


def test_extracts_period_as_year_range():
    result = normalize.from_assertion(
        ASSERTION, Path("/tmp/unused"), table(), lookup=fake_lookup
    )
    assert result.start_year == 224
    assert result.end_year == 651
    assert "Sasanian" in result.cultures


def test_collects_aat_ids_for_matched_terms():
    result = normalize.from_assertion(
        ASSERTION, Path("/tmp/unused"), table(), lookup=fake_lookup
    )
    assert "300011029" in result.aat_ids


def test_multiple_periods_widen_the_range():
    result = normalize.from_assertion(
        "Parthian and Sasanian silver", Path("/tmp/unused"), table(),
        lookup=fake_lookup,
    )
    assert result.start_year == -247
    assert result.end_year == 651


def test_assertion_with_nothing_recognizable_is_empty():
    result = normalize.from_assertion(
        "A general remark about interpretation.", Path("/tmp/unused"), table(),
        lookup=fake_lookup,
    )
    assert result.is_empty()


def test_materials_match_on_word_boundaries():
    """'silverware' should not register as the material 'silver'."""
    result = normalize.from_assertion(
        "silverware retailing", Path("/tmp/unused"), table(), lookup=fake_lookup
    )
    assert "silver" not in result.materials


def test_empty_assertion_makes_no_lookups():
    def explode(term, cache_dir, **kwargs):
        raise AssertionError("should not look anything up")

    result = normalize.from_assertion(
        "", Path("/tmp/unused"), table(), lookup=explode
    )
    assert result.is_empty()
