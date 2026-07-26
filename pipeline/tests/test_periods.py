from pathlib import Path

from bridge.vocab import periods

REPO_PERIODS = Path(__file__).parents[2] / "data" / "periods.json"


def test_loads_the_repo_table():
    table = periods.load(REPO_PERIODS)
    assert len(table) >= 10
    sasanian = next(p for p in table if p.slug == "sasanian")
    assert sasanian.start_year == 224
    assert sasanian.end_year == 651


def test_match_finds_period_by_label():
    table = periods.load(REPO_PERIODS)
    found = periods.match("silver vessels in Sasanian Persia", table)
    assert [p.slug for p in found] == ["sasanian"]


def test_match_finds_period_by_alias():
    table = periods.load(REPO_PERIODS)
    found = periods.match("a Sassanid silver plate", table)
    assert [p.slug for p in found] == ["sasanian"]


def test_match_is_case_insensitive():
    table = periods.load(REPO_PERIODS)
    assert [p.slug for p in periods.match("SASANIAN", table)] == ["sasanian"]


def test_match_returns_multiple_periods_when_text_mentions_them():
    table = periods.load(REPO_PERIODS)
    found = periods.match("from Parthian through Sasanian rule", table)
    assert {p.slug for p in found} == {"parthian", "sasanian"}


def test_match_does_not_match_substrings_of_other_words():
    table = periods.load(REPO_PERIODS)
    assert periods.match("romantic literature", table) == []


def test_bce_years_are_negative():
    table = periods.load(REPO_PERIODS)
    iron_age = next(p for p in table if p.slug == "iron-age")
    assert iron_age.start_year < 0
    assert iron_age.end_year < 0
