from pipeline import candidates, concepts, db
from pipeline.models import MuseumObject


def concept():
    return concepts.Concept(
        slug="oil-lamp",
        display_en="Oil lamp",
        display_he="נר",
        labels_en=("oil lamp", "lamp"),
        labels_he=("נר",),
        labels_eu=("Öllampe",),
        sefaria_topics=("oil-lamp",),
        refs=("Exodus 27:20",),
        aat="300037588",
        layers=("biblical-world",),
        portions=("Terumah",),
    )


def obj(**overrides):
    defaults = dict(
        source="met",
        source_id="1",
        title="Terracotta oil lamp",
        classification="Vases",
        culture="Roman",
        medium="Terracotta",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://example.test/a.jpg",
        page_url="https://example.test/a",
    )
    defaults.update(overrides)
    return MuseumObject(**defaults)


def test_aat_match_scores_highest():
    score, reasons = candidates.score_object(
        concept(), obj(aat_urls=("http://vocab.getty.edu/page/aat/300037588",))
    )
    assert score >= 10
    assert any("AAT" in r for r in reasons)


def test_title_label_match_scores():
    score, reasons = candidates.score_object(concept(), obj())
    assert score >= 3
    assert any("title" in r for r in reasons)


def test_unrelated_object_scores_below_threshold():
    score, _ = candidates.score_object(
        concept(), obj(title="Book of the Dead of the Priest of Horus",
                       classification="", culture="Egyptian", medium="Papyrus")
    )
    assert score < candidates.MIN_SCORE


def test_object_without_image_is_rejected_outright():
    score, reasons = candidates.score_object(
        concept(), obj(source="cleveland", image_url="")
    )
    assert score == 0
    assert any("no image" in r for r in reasons)


def test_met_object_without_image_still_scores():
    """The Met CSV carries no image column; images are hydrated later."""
    score, _ = candidates.score_object(concept(), obj(source="met", image_url=""))
    assert score >= candidates.MIN_SCORE


def test_closed_rights_rejected_outright():
    score, reasons = candidates.score_object(
        concept(), obj(rights="https://creativecommons.org/licenses/by/4.0/")
    )
    assert score == 0
    assert any("rights" in r for r in reasons)


def test_generate_returns_sorted_candidates_above_threshold():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        obj(source_id="1", title="Terracotta oil lamp"),
        obj(source_id="2", title="Bronze lamp",
            aat_urls=("http://vocab.getty.edu/page/aat/300037588",)),
        obj(source_id="3", title="Marble portrait bust", classification="Sculpture"),
    ])

    results = candidates.generate(conn, concept(), extra_objects=[])
    assert [c.object.source_id for c in results] == ["2", "1"]
    assert results[0].score > results[1].score
    assert all(c.concept_slug == "oil-lamp" for c in results)


def test_generate_includes_extra_objects_from_query_driven_sources():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    extra = obj(source="europeana", source_id="/1/x", title="Öllampe")

    results = candidates.generate(conn, concept(), extra_objects=[extra])
    assert any(c.object.source == "europeana" for c in results)


def test_generate_deduplicates_by_object_key():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    duplicate = obj(source_id="1", title="Terracotta oil lamp")
    db.upsert_objects(conn, [duplicate])

    results = candidates.generate(conn, concept(), extra_objects=[duplicate])
    assert len(results) == 1
