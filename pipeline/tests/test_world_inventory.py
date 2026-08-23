from pathlib import Path

from pipeline.models import MuseumObject
from pipeline import world_inventory, worlds


def world():
    family = worlds.ObjectFamily(
        "lamps", "Lamps", (worlds.Lexeme("שרגא", "lamp", ("lamp",)),)
    )
    return worlds.HistoricalWorld(
        "bavli", "The Physical World", "Babylonian Talmud", 224, 651,
        ("Sasanian",), ("Talmud/Bavli/Seder Moed",), (family,),
        ("Ctesiphon", "Mesopotamia", "Babylonia", "Iraq"),
    )


def obj(**overrides):
    defaults = dict(
        source="met", source_id="1", title="Lamp", object_name="Lamp",
        culture="Sasanian", classification="Ceramics-Vessels", medium="Ceramic",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://images.test/a.jpg", page_url="https://example.test/1",
        start_year=300, end_year=600,
    )
    defaults.update(overrides)
    return MuseumObject(**defaults)


def test_collection_side_taxonomy_exposes_missed_families():
    assert world_inventory.classify_object(
        obj(title="Chessman", object_name="Chessman")
    ).slug == "games-play"
    assert world_inventory.classify_object(
        obj(title="Medicine dropper", object_name="Dropper", classification="Glass-Implements")
    ).slug == "medicine-grooming"
    assert world_inventory.classify_object(
        obj(title="Arrowhead", object_name="Arrowhead", classification="Metalwork-Implements")
    ).slug == "weapons-armor"
    assert world_inventory.classify_object(
        obj(title="Fragment of large scale roundel", object_name="Roundel", classification="Stucco-Reliefs")
    ).slug == "images-sculpture"


def test_geography_uses_place_fields_not_culture():
    no_place = obj(culture="Sasanian, Mesopotamia")
    ctesiphon = obj(region="Mesopotamia", subregion="Ctesiphon")
    fars = obj(region="Iran", subregion="Qasr-i Abu Nasr")
    assert world_inventory.assess_place(world(), no_place).scope == "unknown"
    assert world_inventory.assess_place(world(), ctesiphon).scope == "bavli_region"
    assert world_inventory.assess_place(world(), ctesiphon).confidence == "high"
    assert world_inventory.assess_place(world(), fars).scope == "iranian_plateau"


def test_cleveland_parent_and_face_records_share_a_catalog_group():
    parent = obj(
        source="cleveland", source_id="10",
        page_url="https://clevelandart.org/art/1964.377",
    )
    face = obj(
        source="cleveland", source_id="11",
        page_url="https://clevelandart.org/art/1964.377.a",
    )
    assert world_inventory.record_group_key(parent) == world_inventory.record_group_key(face)


def test_payload_reports_inventory_and_pilot_gaps_without_text_claims():
    objects = [
        obj(source_id="lamp", title="Lamp", region="Mesopotamia", subregion="Ctesiphon"),
        obj(source_id="chess", title="Chessman", object_name="Chessman"),
        obj(source_id="dropper", title="Medicine dropper", object_name="Dropper"),
    ]
    payload = world_inventory.build_payload(
        world(), objects, generated_at="2026-08-02T00:00:00+00:00"
    )
    assert payload["stats"]["raw_records"] == 3
    assert payload["stats"]["catalog_groups"] == 3
    assert payload["stats"]["rights_tiers"] == {"public-domain": 3}
    assert payload["method"].endswith("no Sefaria terms used")
    gaps = {item["slug"] for item in payload["coverage_gaps"]}
    assert {"games-play", "medicine-grooming"} <= gaps
    assert payload["status"].startswith("research inventory")
    report = world_inventory.render_report(payload)
    assert "reversed the discovery direction" in report
    assert "Chessman" in report


def test_research_only_record_stays_in_inventory_but_not_image_ready():
    payload = world_inventory.build_payload(
        world(),
        [obj(rights="", image_url="https://images.test/uncleared.jpg")],
        generated_at="2026-08-02T00:00:00+00:00",
    )
    assert payload["stats"]["catalog_groups"] == 1
    assert payload["stats"]["image_ready"] == 0
    assert payload["stats"]["rights_tiers"] == {"research-only": 1}
    assert payload["objects"][0]["rights_tier"] == "research-only"


def test_enrichment_is_resilient_per_record():
    objects = [obj(source_id="ok"), obj(source_id="bad"), obj(source="other", source_id="x")]

    def hydrate(item, cache_dir):
        if item.source_id == "bad":
            raise RuntimeError("temporary source failure")
        return item

    result = world_inventory.enrich_inventory(
        objects, Path("/tmp/unused"), hydrators={"met": hydrate}
    )
    assert len(result.objects) == 3
    assert result.failed_keys == ("met:bad",)
    assert [item.key for item in result.refreshed] == ["met:ok"]


def _bavli_world():
    return worlds.HistoricalWorld(
        "bavli", "Physical World", "Babylonian Talmud", 224, 651,
        ("Sasanian",), ("Talmud/Bavli",), (),
        target_place_terms=("Ctesiphon", "Mesopotamia", "Babylonia", "Iraq"),
    )


def test_place_confidence_reflects_how_specific_the_record_is():
    """A country name is weaker evidence than a named excavation.

    Met 65.126 'Head of a king' records its place only as 'Iran'; Met 36.30.295
    was excavated at Qasr-i Abu Nasr. Both were scored identically at -4, which
    treats a vague attribution as if it were a dig report.
    """
    world = _bavli_world()
    vague = world_inventory.assess_place(world, MuseumObject(
        source="met", source_id="65126", title="Head of a king", region="Iran"))
    precise = world_inventory.assess_place(world, MuseumObject(
        source="met", source_id="36302", title="Splint armor",
        region="Iran", subregion="Qasr-i Abu Nasr"))
    assert vague.scope == precise.scope == "iranian_plateau"
    assert vague.confidence == "low"
    assert precise.confidence == "medium"
