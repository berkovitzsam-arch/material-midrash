import json
from pathlib import Path

from bridge.vocab import pleiades

FIXTURE = Path(__file__).parent / "fixtures" / "pleiades_dura.json"


def loader():
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return lambda url, params, cache_dir, session=None: payload


def test_fetch_place_maps_fields():
    place = pleiades.fetch_place("893990", Path("/tmp/unused"), fetch=loader())
    assert place.pleiades_id == "893990"
    assert place.title == "D(o)ura/Europos"
    assert place.place_types == ("settlement", "archaeological-site")
    assert place.uri == "https://pleiades.stoa.org/places/893990"


def test_names_include_romanized_and_attested_forms():
    place = pleiades.fetch_place("893990", Path("/tmp/unused"), fetch=loader())
    assert "Doura" in place.names
    assert "Δοῦρα" in place.names
    assert "Europos" in place.names


def test_missing_place_returns_none():
    place = pleiades.fetch_place(
        "000", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {},
    )
    assert place is None


def test_blank_id_makes_no_request():
    def explode(url, params, cache_dir, session=None):
        raise AssertionError("should not fetch for a blank id")

    assert pleiades.fetch_place("", Path("/tmp/unused"), fetch=explode) is None
