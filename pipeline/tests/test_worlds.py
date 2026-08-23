import json

from pipeline import worlds


def config():
    return {
        "slug": "bavli",
        "title": "The Physical World of the Bavli",
        "corpus": "Babylonian Talmud",
        "start_year": 224,
        "end_year": 651,
        "culture_terms": ["Sasanian"],
        "corpus_filters": ["Talmud/Bavli/Seder Moed"],
        "families": [{
            "slug": "lamps",
            "display": "Lamps",
            "lexemes": [{
                "term": "שרגא",
                "gloss": "lamp",
                "museum_terms": ["lamp", "lantern"],
            }],
        }],
    }


def test_loads_world_and_derives_family_museum_terms(tmp_path):
    path = tmp_path / "world.json"
    path.write_text(json.dumps(config()), encoding="utf-8")
    world = worlds.load(path)
    assert world.start_year == 224
    assert world.families[0].museum_terms == ("lamp", "lantern")
    assert worlds.validate(world) == []


def test_validation_rejects_reversed_dates(tmp_path):
    raw = config()
    raw["start_year"] = 700
    path = tmp_path / "world.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    assert "start_year must not be after end_year" in worlds.validate(
        worlds.load(path)
    )
