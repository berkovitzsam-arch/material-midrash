from pathlib import Path

from pipeline.models import MuseumObject
from pipeline.sources import met

FIXTURE = Path(__file__).parent / "fixtures" / "met_sample.csv"


def parse_fixture():
    with FIXTURE.open(encoding="utf-8-sig", newline="") as handle:
        return list(met.parse_csv(handle))


def test_keeps_public_domain_objects_in_wanted_departments():
    titles = {o.title for o in parse_fixture()}
    assert "Torah crown (keter)" in titles
    assert "Terracotta oil lamp" in titles
    assert "Assyrian relief fragment" in titles


def test_rejects_non_public_domain_even_when_judaica():
    titles = {o.title for o in parse_fixture()}
    assert "Copyrighted Modern Lamp" not in titles


def test_rejects_departments_we_do_not_want():
    titles = {o.title for o in parse_fixture()}
    assert "Skeleton Print" not in titles


def test_maps_fields_onto_the_normalized_shape():
    crown = next(o for o in parse_fixture() if o.source_id == "239512")
    assert crown.source == "met"
    assert crown.classification == "Judaica"
    assert crown.medium == "Silver, parcel gilt"
    assert crown.date_display == "ca. 1740-50"
    assert crown.page_url.endswith("/239512")
    assert crown.rights == "https://creativecommons.org/publicdomain/zero/1.0/"


def test_collects_aat_and_wikidata_urls():
    crown = next(o for o in parse_fixture() if o.source_id == "239512")
    assert crown.aat_urls == ("http://vocab.getty.edu/page/aat/300046020",)
    assert crown.wikidata_urls == (
        "https://www.wikidata.org/wiki/Q999001",
        "https://www.wikidata.org/wiki/Q170984",
    )


def test_culture_is_carried_through():
    lamp = next(o for o in parse_fixture() if o.source_id == "241000")
    assert lamp.culture == "Roman"


def test_parse_leaves_image_empty_because_the_dump_has_no_image_column():
    assert all(o.image_url == "" for o in parse_fixture())


def test_bce_dates_are_negative_integers():
    relief = next(o for o in parse_fixture() if o.source_id == "243000")
    assert relief.start_year == -883
    assert relief.end_year == -859


def test_fetch_image_returns_url_for_public_domain_object():
    payload = {
        "isPublicDomain": True,
        "primaryImageSmall": "https://images.metmuseum.org/small.jpg",
        "primaryImage": "https://images.metmuseum.org/large.jpg",
    }
    url = met.fetch_image(
        "239512", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: payload,
    )
    assert url == "https://images.metmuseum.org/small.jpg"


def test_fetch_image_rejects_object_no_longer_public_domain():
    """The dump is from 2024-07-31; rights can have changed since."""
    payload = {"isPublicDomain": False,
               "primaryImageSmall": "https://images.metmuseum.org/small.jpg"}
    url = met.fetch_image(
        "239512", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: payload,
    )
    assert url == ""


def test_fetch_image_returns_empty_when_no_image_exists():
    url = met.fetch_image(
        "239512", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {
            "isPublicDomain": True, "primaryImageSmall": "", "primaryImage": ""},
    )
    assert url == ""


def test_hydrate_object_carries_findspot_and_object_metadata():
    obj = next(o for o in parse_fixture() if o.source_id == "241000")
    payload = {
        "isPublicDomain": True,
        "title": "Lamp",
        "objectName": "Lamp",
        "accessionNumber": "32.150.163",
        "objectDate": "ca. 3rd-7th century CE",
        "objectBeginDate": 200,
        "objectEndDate": 699,
        "culture": "Sasanian",
        "medium": "Ceramic",
        "dimensions": "H. 5.9 cm",
        "region": "Mesopotamia",
        "subregion": "Ctesiphon",
        "primaryImageSmall": "https://images.test/lamp.jpg",
    }
    hydrated = met.hydrate_object(
        obj, Path("/tmp/unused"), fetch=lambda u, p, c: payload
    )
    assert hydrated is not None
    assert hydrated.accession_number == "32.150.163"
    assert hydrated.object_name == "Lamp"
    assert hydrated.region == "Mesopotamia"
    assert hydrated.subregion == "Ctesiphon"
    assert hydrated.dimensions == "H. 5.9 cm"


def test_ordinal_century_dates_are_recovered_from_the_display_string():
    """The Met's own numeric dates read the ordinal as a literal year.

    Verified live 2026-08-03: for 'ca. 5th-6th century CE' the Met API returns
    objectBeginDate 5 and objectEndDate 5. 2,298 of its records are encoded
    that way, and 579 of them belong inside a 224-651 perimeter once the
    display string is believed instead - including the two Sasanian
    incantation bowls the Bavli review reported as missing entirely.
    """
    assert met.resolve_years("ca. 5th–6th century CE", 5, 5) == (400, 599)
    assert met.resolve_years("ca. 7th century CE", 7, 7) == (600, 699)
    assert met.resolve_years("ca. 6th–8th century CE", 6, 6) == (500, 799)


def test_a_correctly_dated_record_is_never_overwritten():
    """The error is per-record, not universal, so the fix must be conservative.

    The same museum encodes 'ca. 3rd-7th century CE' correctly as 200-699.
    Clobbering good numeric data to re-derive it from prose would be a worse
    bug than the one being fixed.
    """
    assert met.resolve_years("ca. 3rd–7th century CE", 200, 699) == (200, 699)
    assert met.resolve_years("1932", 1932, 1932) == (1932, 1932)
    assert met.resolve_years("ca. 3rd–7th century CE", None, None) == (None, None)


def test_bce_and_unparseable_dates_are_left_alone():
    """A BCE span already reads sensibly; do not invert its sign by guessing."""
    assert met.resolve_years("late 1st century BCE–early 1st century CE", -25, 14) == (-25, 14)
    assert met.resolve_years("Sasanian period", 5, 5) == (5, 5)
    assert met.resolve_years("", 5, 5) == (5, 5)


def test_the_ordinal_repair_reaches_the_live_hydrated_object():
    """The bug arrives through the API too, so the fix must sit on that path.

    Met 321885, an incantation bowl with an Aramaic inscription, is Sasanian and
    dated ca. 5th-6th century CE, and the API publishes it as year 5 to 5. It
    must land inside a 224-651 harvest, not outside it.
    """
    stub = MuseumObject(source="met", source_id="321885", title="Incantation bowl")
    payload = {
        "isPublicDomain": True,
        "title": "Incantation bowl with Aramaic inscription",
        "objectDate": "ca. 5th–6th century CE",
        "objectBeginDate": 5,
        "objectEndDate": 5,
        "culture": "Sasanian",
        "region": "Mesopotamia",
        "primaryImageSmall": "https://images.metmuseum.org/bowl.jpg",
    }
    live = met.hydrate_object(stub, Path("/tmp"), fetch=lambda *a, **k: payload)
    assert (live.start_year, live.end_year) == (400, 599)
    assert live.start_year <= 651 and live.end_year >= 224
