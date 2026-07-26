from pathlib import Path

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
