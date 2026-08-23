from bridge.facets import Facets
from pipeline import db
from pipeline.models import MuseumObject


def obj(**overrides):
    defaults = dict(
        source="met", source_id="1", title="Bowl",
        culture="Sasanian", medium="Silver", classification="Vessels",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://example.test/a.jpg", page_url="https://example.test/a",
        start_year=300, end_year=400,
    )
    defaults.update(overrides)
    return MuseumObject(**defaults)


def seeded():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        obj(source_id="1", title="Silver bowl", culture="Sasanian",
            medium="Silver", start_year=300, end_year=400),
        obj(source_id="2", title="Bronze lamp", culture="Roman",
            medium="Bronze", start_year=100, end_year=200),
        obj(source_id="3", title="Silver plate", culture="Sasanian",
            medium="Silver", start_year=500, end_year=600),
        obj(source_id="4", title="Silver cup", culture="Byzantine",
            medium="Silver", start_year=900, end_year=1000),
    ])
    return conn


def test_filters_by_culture():
    results = db.search_facets(seeded(), Facets(cultures=("Sasanian",)))
    assert {o.source_id for o in results} == {"1", "3"}


def test_filters_by_material():
    results = db.search_facets(seeded(), Facets(materials=("bronze",)))
    assert {o.source_id for o in results} == {"2"}


def test_filters_by_date_range_with_overlap_semantics():
    """An object overlapping the range counts; it need not sit inside it."""
    results = db.search_facets(seeded(), Facets(start_year=224, end_year=651))
    assert {o.source_id for o in results} == {"1", "3"}


def test_combines_facets_conjunctively():
    results = db.search_facets(
        seeded(), Facets(cultures=("Sasanian",), materials=("silver",),
                         start_year=224, end_year=651)
    )
    assert {o.source_id for o in results} == {"1", "3"}


def test_empty_facets_return_nothing_rather_than_everything():
    """A claim that normalized to nothing must not match the whole collection."""
    assert db.search_facets(seeded(), Facets()) == []


def test_respects_limit():
    assert len(db.search_facets(
        seeded(), Facets(materials=("silver",)), limit=1
    )) == 1


def test_historical_inventory_does_not_require_object_terms():
    results = db.search_historical_inventory(
        seeded(), culture_terms=("Sasanian",), start_year=224, end_year=651
    )
    assert {o.source_id for o in results} == {"1", "3"}
