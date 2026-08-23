import json
from pathlib import Path

from pipeline.sources import cleveland

FIXTURE = Path(__file__).parent / "fixtures" / "cleveland_page.json"


def load():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_parses_cc0_object():
    objects = cleveland.parse_page(load())
    assert len(objects) == 1
    lamp = objects[0]
    assert lamp.source == "cleveland"
    assert lamp.source_id == "1335"
    assert lamp.title == "Roman Oil Lamp"
    assert lamp.culture == "Roman"
    assert lamp.classification == "Ceramic"
    assert lamp.date_display == "100-200"
    assert lamp.image_url.endswith("web.jpg")
    assert lamp.page_url == "https://www.clevelandart.org/art/1915.501"
    assert lamp.rights == "https://creativecommons.org/publicdomain/zero/1.0/"


def test_rejects_copyrighted_object():
    titles = {o.title for o in cleveland.parse_page(load())}
    assert "Modern Sculpture" not in titles


def test_skips_records_without_an_image():
    payload = load()
    payload["data"][0]["images"] = {}
    assert cleveland.parse_page(payload) == []


def test_uses_numeric_creation_bounds_when_present():
    lamp = cleveland.parse_page(load())[0]
    assert lamp.start_year == 100
    assert lamp.end_year == 200


def test_maps_accession_dimensions_and_find_spot():
    payload = load()
    record = payload["data"][0]
    record["accession_number"] = "1935.242"
    record["dimensions"] = {"overall": "H. 12 cm"}
    record["find_spot"] = "Ctesiphon"
    obj = cleveland.parse_page(payload)[0]
    assert obj.accession_number == "1935.242"
    assert obj.dimensions == "overall: H. 12 cm"
    assert obj.subregion == "Ctesiphon"


def test_falls_back_to_parsing_the_date_string():
    payload = load()
    record = payload["data"][0]
    del record["creation_date_earliest"]
    del record["creation_date_latest"]
    record["creation_date"] = "c. 300-400"
    lamp = cleveland.parse_page(payload)[0]
    assert lamp.start_year == 300
    assert lamp.end_year == 400


def test_fetch_all_paginates_until_exhausted():
    pages = [
        {"info": {"total": 3}, "data": load()["data"][:1]},
        {"info": {"total": 3}, "data": []},
    ]
    calls = []

    def fake_fetch(url, params, cache_dir, session=None):
        calls.append(params["skip"])
        return pages[len(calls) - 1]

    objects = list(cleveland.fetch_all(Path("/tmp/unused"), limit=1, fetch=fake_fetch))
    assert len(objects) == 1
    assert calls == [0, 1]
