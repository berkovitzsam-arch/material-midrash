import json
from pathlib import Path

from pipeline.sources import aic

FIXTURE = Path(__file__).parent / "fixtures" / "aic_page.json"


def load():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_keeps_only_public_domain_objects_with_images():
    objects = aic.parse_page(load())
    assert len(objects) == 1
    assert objects[0].title == "Pair of Candelabra"


def test_builds_iiif_image_url():
    obj = aic.parse_page(load())[0]
    assert obj.image_url == (
        "https://www.artic.edu/iiif/2/c5e599d7-bc66-1111-2222-333344445555"
        "/full/843,/0/default.jpg"
    )


def test_maps_fields_onto_normalized_shape():
    obj = aic.parse_page(load())[0]
    assert obj.source == "aic"
    assert obj.source_id == "24552"
    assert obj.classification == "candleholder - candelabra"
    assert obj.medium == "Bronze and gilding"
    assert obj.date_display == "c. 1789"
    assert obj.culture == "In the manner of Pierre Gouthière"
    assert obj.page_url == "https://www.artic.edu/artworks/24552"
    assert obj.rights == "https://creativecommons.org/publicdomain/zero/1.0/"
    assert obj.start_year == 1789


def test_fetch_all_stops_at_max_pages():
    calls = []

    def fake_fetch(url, params, cache_dir, session=None):
        calls.append(params["page"])
        return load()

    list(aic.fetch_all(Path("/tmp/unused"), limit=2, max_pages=3, fetch=fake_fetch))
    assert calls == [1, 2, 3]
