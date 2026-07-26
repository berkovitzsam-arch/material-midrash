import json
from pathlib import Path

from pipeline import sefaria

FIXTURES = Path(__file__).parent / "fixtures"


def loader(name):
    payload = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
    return lambda url, params, cache_dir, session=None: payload


def test_strip_html_removes_footnotes_with_their_contents():
    """An editor's note must never read as part of the verse."""
    raw = 'וְעָשִׂ֥יתָ<sup class="footnote-marker">*</sup><i class="footnote">note</i> מִקְשָׁ֞ה'
    assert sefaria.strip_html(raw) == "וְעָשִׂ֥יתָ מִקְשָׁ֞ה"


def test_strip_html_drops_multiple_footnotes():
    raw = ('a<sup class="footnote-marker">*</sup><i class="footnote">one</i> b'
           '<sup class="footnote-marker">**</sup><i class="footnote">two</i> c')
    assert sefaria.strip_html(raw) == "a b c"


def test_strip_html_keeps_ordinary_markup_contents():
    assert sefaria.strip_html("a <b>bold</b> c") == "a bold c"


def test_strip_html_collapses_whitespace():
    assert sefaria.strip_html("a  <b>b</b>   c") == "a b c"


def test_fetch_passage_returns_both_languages():
    passage = sefaria.fetch_passage(
        "Exodus 25:31", Path("/tmp/unused"), fetch=loader("sefaria_text.json")
    )
    assert passage.ref == "Exodus 25:31"
    assert passage.he_ref == "שמות כ״ה:ל״א"
    assert passage.english.startswith("You shall make a lampstand")
    assert passage.hebrew.startswith("וְעָשִׂ֥יתָ")
    assert "<sup" not in passage.hebrew


def test_fetch_passage_captures_licenses_for_attribution():
    passage = sefaria.fetch_passage(
        "Exodus 25:31", Path("/tmp/unused"), fetch=loader("sefaria_text.json")
    )
    assert passage.english_version == "THE JPS TANAKH: Gender-Sensitive Edition"
    assert passage.english_license == "CC-BY-NC"
    assert passage.hebrew_version == "Miqra according to the Masorah"
    assert passage.hebrew_license == "CC-BY-SA"


def test_fetch_topic_labels_splits_by_language_and_cleans_markers():
    labels = sefaria.fetch_topic_labels(
        "menorah", Path("/tmp/unused"), fetch=loader("sefaria_topic.json")
    )
    assert "Chanukkiah" in labels["en"]
    assert "Candelabras" in labels["en"]
    assert "Menorah" in labels["en"], "leading # must be stripped"
    assert labels["he"] == ["חנוכיה"]


def test_fetch_related_topics_deduplicates():
    topics = sefaria.fetch_related_topics(
        "Exodus 25:31", Path("/tmp/unused"), fetch=loader("sefaria_related.json")
    )
    assert topics.count("menorah1") == 1
    assert "temple-vessels" in topics


def test_current_parashah_extracts_name_and_ref():
    name, ref = sefaria.current_parashah(
        Path("/tmp/unused"), fetch=loader("sefaria_calendar.json")
    )
    assert name == "Eikev"
    assert ref == "Deuteronomy 7:12-11:25"


def test_url_ref_uses_underscores_not_dots():
    """"Mishnah Shabbat 2:1" -> "Mishnah.Shabbat.2:1" 404s on the live API."""
    assert sefaria._url_ref("Mishnah Shabbat 2:1") == "Mishnah_Shabbat_2:1"
    assert sefaria._url_ref("Exodus 25:31") == "Exodus_25:31"
    assert sefaria._url_ref("  Genesis 1:1  ") == "Genesis_1:1"
