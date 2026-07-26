import json
from pathlib import Path

from pipeline import concepts

REPO_CONCEPTS = Path(__file__).parents[2] / "data" / "concepts.json"


def write(tmp_path, payload):
    path = tmp_path / "concepts.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def minimal(**overrides):
    base = {
        "slug": "oil-lamp",
        "display_en": "Oil lamp",
        "display_he": "נר",
        "labels_en": ["oil lamp", "lamp"],
        "labels_he": ["נר"],
        "labels_eu": ["Öllampe", "lampka oliwna"],
        "sefaria_topics": ["oil-lamp"],
        "refs": ["Exodus 25:31"],
        "aat": "300037630",
        "layers": ["biblical-world"],
        "portions": ["Terumah"],
    }
    base.update(overrides)
    return base


def test_loads_concepts(tmp_path):
    loaded = concepts.load(write(tmp_path, [minimal()]))
    assert len(loaded) == 1
    assert loaded[0].slug == "oil-lamp"
    assert loaded[0].labels_eu == ("Öllampe", "lampka oliwna")


def test_all_labels_merges_every_language(tmp_path):
    concept = concepts.load(write(tmp_path, [minimal()]))[0]
    labels = concept.all_labels()
    assert "oil lamp" in labels
    assert "נר" in labels
    assert "Öllampe" in labels


def test_validate_accepts_a_good_concept(tmp_path):
    assert concepts.validate(concepts.load(write(tmp_path, [minimal()]))) == []


def test_validate_rejects_duplicate_slugs(tmp_path):
    loaded = concepts.load(write(tmp_path, [minimal(), minimal()]))
    problems = concepts.validate(loaded)
    assert any("duplicate slug" in p for p in problems)


def test_validate_requires_refs_and_labels(tmp_path):
    loaded = concepts.load(write(tmp_path, [minimal(refs=[], labels_en=[])]))
    problems = concepts.validate(loaded)
    assert any("no refs" in p for p in problems)
    assert any("no English labels" in p for p in problems)


def test_validate_requires_european_labels(tmp_path):
    """Europeana is undercounted badly by English-only queries."""
    loaded = concepts.load(write(tmp_path, [minimal(labels_eu=[])]))
    assert any("no labels_eu" in p for p in concepts.validate(loaded))


def test_repo_spine_is_valid_and_in_scope():
    loaded = concepts.load(REPO_CONCEPTS)
    assert concepts.validate(loaded) == []
    assert 12 <= len(loaded) <= 15, "v1 scope is 12-15 concepts"
    portions = {p for c in loaded for p in c.portions}
    assert len(portions) == 3, "v1 scope is 3 portions"


def test_every_portion_has_at_least_three_concepts():
    loaded = concepts.load(REPO_CONCEPTS)
    for portion in {p for c in loaded for p in c.portions}:
        covering = [c for c in loaded if portion in c.portions]
        assert len(covering) >= 3, f"{portion} has only {len(covering)} concepts"
