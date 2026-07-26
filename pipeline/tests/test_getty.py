import json
from pathlib import Path

from bridge.vocab import getty

FIXTURE = Path(__file__).parent / "fixtures" / "getty_oil_lamps.json"


def loader():
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return lambda url, params, cache_dir, session=None: payload


def test_lookup_returns_concepts():
    concepts = getty.lookup("oil lamps", Path("/tmp/unused"), fetch=loader())
    assert len(concepts) == 2
    assert concepts[0].aat_id == "300037630"
    assert concepts[0].label == "oil lamps"
    assert concepts[0].uri == "http://vocab.getty.edu/aat/300037630"


def test_lookup_sends_a_sparql_query_naming_the_term():
    captured = {}

    def fake_fetch(url, params, cache_dir, session=None):
        captured["url"] = url
        captured["query"] = params["query"]
        return json.loads(FIXTURE.read_text(encoding="utf-8"))

    getty.lookup("oil lamps", Path("/tmp/unused"), fetch=fake_fetch)

    assert captured["url"] == getty.SPARQL_URL
    assert "oil lamps" in captured["query"].lower()
    assert "skos:inScheme aat:" in captured["query"]


def test_lookup_escapes_quotes_to_prevent_query_injection():
    captured = {}

    def fake_fetch(url, params, cache_dir, session=None):
        captured["query"] = params["query"]
        return {"head": {}, "results": {"bindings": []}}

    getty.lookup('lamp" } UNION { ?s ?p ?o . #', Path("/tmp/unused"), fetch=fake_fetch)
    assert '" }' not in captured["query"]


def test_empty_result_is_empty_list():
    concepts = getty.lookup(
        "notathing", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {"head": {}, "results": {"bindings": []}},
    )
    assert concepts == []


def test_blank_term_makes_no_request():
    def explode(url, params, cache_dir, session=None):
        raise AssertionError("should not fetch for a blank term")

    assert getty.lookup("  ", Path("/tmp/unused"), fetch=explode) == []


def test_transport_error_returns_empty_rather_than_raising():
    """One slow term must not abort a whole spine verification run."""
    def boom(url, params, cache_dir, session=None):
        raise RuntimeError("499 Client Error")

    assert getty.lookup("candelabrum", Path("/tmp/unused"), fetch=boom) == []


def test_duplicate_uris_are_collapsed():
    payload = {"head": {}, "results": {"bindings": [
        {"s": {"value": "http://vocab.getty.edu/aat/300037584"},
         "label": {"value": "candelabras"}},
        {"s": {"value": "http://vocab.getty.edu/aat/300037584"},
         "label": {"value": "kandelabers"}},
    ]}}
    concepts = getty.lookup(
        "candelabrum", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: payload,
    )
    assert len(concepts) == 1
