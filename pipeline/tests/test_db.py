from pipeline import db
from pipeline.models import MuseumObject


def make_object(**overrides) -> MuseumObject:
    defaults = dict(
        source="met",
        source_id="239512",
        title="Torah crown (keter)",
        date_display="ca. 1740-50",
        culture="",
        classification="Judaica",
        medium="Silver, parcel gilt",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://images.metmuseum.org/x.jpg",
        page_url="https://www.metmuseum.org/art/collection/search/239512",
        aat_urls=(),
        wikidata_urls=(),
    )
    defaults.update(overrides)
    return MuseumObject(**defaults)


def test_upsert_then_search_finds_object():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    assert db.upsert_objects(conn, [make_object()]) == 1

    results = db.search(conn, ["Torah"])
    assert len(results) == 1
    assert results[0].title == "Torah crown (keter)"
    assert results[0].source == "met"


def test_upsert_is_idempotent_on_source_and_id():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [make_object()])
    db.upsert_objects(conn, [make_object(title="Torah crown, revised")])

    results = db.search(conn, ["Torah"])
    assert len(results) == 1
    assert results[0].title == "Torah crown, revised"


def test_search_matches_any_term_and_respects_limit():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        make_object(source_id="1", title="Hanukkah lamp"),
        make_object(source_id="2", title="Oil lamp"),
        make_object(source_id="3", title="Coin"),
    ])

    assert len(db.search(conn, ["lamp"])) == 2
    assert len(db.search(conn, ["lamp"], limit=1)) == 1
    assert db.search(conn, ["lamp", "coin"]) != []


def test_tuple_fields_round_trip():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [make_object(
        aat_urls=("http://vocab.getty.edu/page/aat/300037588",),
        wikidata_urls=("https://www.wikidata.org/wiki/Q123",),
    )])

    obj = db.search(conn, ["Torah"])[0]
    assert obj.aat_urls == ("http://vocab.getty.edu/page/aat/300037588",)
    assert obj.wikidata_urls == ("https://www.wikidata.org/wiki/Q123",)


def test_object_and_place_fields_round_trip():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [make_object(
        accession_number="32.150.163",
        object_name="Lamp",
        dimensions="H. 5.9 cm",
        region="Mesopotamia",
        subregion="Ctesiphon",
        excavation="Met expedition 1931-32",
    )])
    obj = db.search(conn, ["Ctesiphon"])[0]
    assert obj.accession_number == "32.150.163"
    assert obj.object_name == "Lamp"
    assert obj.region == "Mesopotamia"
    assert obj.subregion == "Ctesiphon"
    assert obj.place_blob == "Mesopotamia Ctesiphon Met expedition 1931-32"


def test_credit_line_round_trips():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [make_object(
        credit_line="© The Trustees of the British Museum",
    )])
    assert db.search(conn, ["Torah"])[0].credit_line == \
        "© The Trustees of the British Museum"
