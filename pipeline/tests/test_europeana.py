import json
from pathlib import Path

from pipeline.sources import europeana

FIXTURE = Path(__file__).parent / "fixtures" / "europeana_page.json"


def load():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_parses_public_domain_mark_record():
    objects = europeana.parse_page(load())
    assert len(objects) == 1
    lamp = objects[0]
    assert lamp.source == "europeana"
    assert lamp.source_id == "/90402/BK_1970_116"
    assert lamp.title == "Hanukkah Lamp"
    assert lamp.date_display == "1750"
    assert lamp.culture == "Rijksmuseum"
    assert lamp.page_url == "https://www.rijksmuseum.nl/en/collection/BK-1970-116"
    assert lamp.rights == "https://creativecommons.org/publicdomain/mark/1.0/"


def test_credit_line_defaults_to_the_data_provider():
    """A regenerated candidates.json must still carry attribution.

    Hand-added credit lines on candidate records were lost on every regen;
    the default now comes from the record's own provider name so a re-run
    never publishes an attributed image without its credit.
    """
    lamp = europeana.parse_page(load())[0]
    assert lamp.credit_line == "Rijksmuseum"


def test_credit_line_falls_back_to_the_provider_field():
    """Some records carry `provider` but no `dataProvider`."""
    payload = load()
    del payload["items"][0]["dataProvider"]
    payload["items"][0]["provider"] = ["Rijksmuseum, Amsterdam"]
    lamp = europeana.parse_page(payload)[0]
    assert lamp.credit_line == "Rijksmuseum, Amsterdam"


def test_credit_line_is_empty_when_no_provider_name_exists():
    payload = load()
    del payload["items"][0]["dataProvider"]
    lamp = europeana.parse_page(payload)[0]
    assert lamp.credit_line == ""


def test_rejects_rights_reserved_record():
    titles = {o.title for o in europeana.parse_page(load())}
    assert "Restricted Menorah" not in titles


def test_search_sends_multilingual_terms_and_open_filters():
    captured = {}

    def fake_fetch(url, params, cache_dir, session=None):
        captured.update(params)
        return load()

    europeana.search(
        ["hanukkah lamp", "Chanukkaleuchter", "lampka chanukowa"],
        Path("/tmp/unused"),
        rows=20,
        fetch=fake_fetch,
    )

    assert captured["reusability"] == "open"
    assert captured["media"] == "true"
    assert captured["qf"] == "TYPE:IMAGE"
    assert captured["rows"] == 20
    assert "Chanukkaleuchter" in captured["query"]
    assert "lampka chanukowa" in captured["query"]


def test_search_returns_parsed_objects():
    objects = europeana.search(
        ["hanukkah lamp"],
        Path("/tmp/unused"),
        rows=20,
        fetch=lambda url, params, cache_dir, session=None: load(),
    )
    assert [o.title for o in objects] == ["Hanukkah Lamp"]


def test_empty_terms_make_no_request():
    def explode(url, params, cache_dir, session=None):
        raise AssertionError("should not fetch for empty terms")

    assert europeana.search([" ", ""], Path("/tmp/unused"), fetch=explode) == []


def test_api_key_defaults_to_demo(monkeypatch):
    monkeypatch.delenv("EUROPEANA_KEY", raising=False)
    assert europeana.api_key() == "api2demo"
    monkeypatch.setenv("EUROPEANA_KEY", "personal-key")
    assert europeana.api_key() == "personal-key"
