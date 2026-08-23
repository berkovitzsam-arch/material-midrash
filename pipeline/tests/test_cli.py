import json
from pathlib import Path

from pipeline import candidates, cli, concepts
from pipeline.models import MuseumObject


def make_concept():
    return concepts.Concept(
        slug="oil-lamp", display_en="Oil lamp", display_he="נר",
        labels_en=("oil lamp",), labels_he=("נר",), labels_eu=("Öllampe",),
        sefaria_topics=("oil-lamp",), refs=("Exodus 27:20",),
        aat="300037630", layers=("biblical-world",), portions=("Terumah",),
    )


def make_candidate():
    obj = MuseumObject(
        source="met", source_id="241000", title="Terracotta oil lamp",
        date_display="1st century A.D.", culture="Roman",
        classification="Vases", medium="Terracotta",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://example.test/a.jpg", page_url="https://example.test/a",
    )
    return candidates.Candidate("oil-lamp", obj, 5, ("title contains 'oil lamp'",))


def test_candidates_payload_is_review_page_shaped():
    payload = cli.candidates_payload(
        [make_candidate()], {"oil-lamp": make_concept()}
    )
    assert len(payload) == 1
    entry = payload[0]
    assert entry["id"] == "oil-lamp::met:241000"
    assert entry["concept"]["slug"] == "oil-lamp"
    assert entry["concept"]["display_en"] == "Oil lamp"
    assert entry["object"]["title"] == "Terracotta oil lamp"
    assert entry["object"]["image_url"] == "https://example.test/a.jpg"
    assert entry["object"]["credit_line"] == ""
    assert entry["score"] == 5
    assert entry["reasons"] == ["title contains 'oil lamp'"]


def test_candidates_payload_is_json_serializable():
    payload = cli.candidates_payload([make_candidate()], {"oil-lamp": make_concept()})
    assert json.loads(json.dumps(payload)) == payload


def test_hydrate_fills_in_met_image_urls():
    met_candidate = candidates.Candidate(
        "oil-lamp",
        MuseumObject(
            source="met", source_id="241000", title="Terracotta oil lamp",
            rights="https://creativecommons.org/publicdomain/zero/1.0/",
            image_url="", page_url="https://example.test/a",
        ),
        5, ("title contains 'oil lamp'",),
    )
    hydrated = cli.hydrate(
        [met_candidate], Path("/tmp/unused"),
        fetch_image=lambda oid, cache, **kw: "https://images.metmuseum.org/x.jpg",
    )
    assert len(hydrated) == 1
    assert hydrated[0].object.image_url == "https://images.metmuseum.org/x.jpg"
    assert hydrated[0].score == 5


def test_hydrate_drops_met_objects_with_no_usable_image():
    met_candidate = candidates.Candidate(
        "oil-lamp",
        MuseumObject(
            source="met", source_id="241000", title="Terracotta oil lamp",
            rights="https://creativecommons.org/publicdomain/zero/1.0/",
            image_url="", page_url="https://example.test/a",
        ),
        5, (),
    )
    assert cli.hydrate(
        [met_candidate], Path("/tmp/unused"),
        fetch_image=lambda oid, cache, **kw: "",
    ) == []


def test_hydrate_skips_objects_that_already_have_an_image():
    """make_candidate() is a Met object whose image_url is already set."""
    calls = []

    def spy(object_id, cache_dir, **kwargs):
        calls.append(object_id)
        return "https://should-not-be-called.test/x.jpg"

    hydrated = cli.hydrate([make_candidate()], Path("/tmp/unused"), fetch_image=spy)

    assert calls == [], "no request should be made when an image is present"
    assert len(hydrated) == 1
    assert hydrated[0].object.image_url == "https://example.test/a.jpg"
