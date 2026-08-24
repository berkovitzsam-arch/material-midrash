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


def test_jewelry_records_map_to_specific_subfamilies():
    """The ~70 generic 'jewelry' groups must refine without leaving the family."""
    cases = [
        (dict(title="Finger ring", object_name="Ring"), "ring"),
        (dict(title="Ring", object_name="Ring"), "ring"),
        (dict(title="Earrings", object_name="Earrings",
              classification="Metalwork-Ornaments"), "earring"),
        (dict(title="Bracelet", object_name="Bracelet"), "bracelet"),
        (dict(title="Armlet", object_name="Armlet",
              classification="Metalwork-Ornaments"), "bracelet"),
        (dict(title="Bead necklace", object_name="Necklace"), "necklace"),
        (dict(title="Pendant", object_name="Pendant"), "pendant"),
        (dict(title="Mosaic bead", object_name="Bead"), "bead"),
        (dict(title="Beads", object_name="Beads",
              classification="Glass-Ornaments"), "bead"),
        (dict(title="Glass button", object_name="Button"), "button"),
        (dict(title="Pin", object_name="Pin"), "pin"),
        (dict(title="Belt buckle", object_name="Belt buckle"), "buckle"),
    ]
    for overrides, expected in cases:
        assert world_inventory.classify_subfamily(obj(**overrides)) == expected, overrides


def test_architecture_records_map_to_specific_subfamilies():
    cases = [
        (
            dict(title="Glazed brick", object_name="Brick",
                 classification="Ceramics-Architectural-Inscribed", medium="Ceramic, glaze"),
            "brick",
        ),
        (dict(title="Drain pipe", object_name="Drain pipe", classification="Ceramics"), "pipe"),
        (
            dict(title="Window screen", object_name="Screen",
                 classification="Stucco-Architectural", medium="Stucco"),
            "window",
        ),
        (
            dict(title="Grill fragment", object_name="Grill",
                 classification="Stone-Vessels", medium="Alabaster"),
            "window",
        ),
        (
            dict(title="Colonette", object_name="Colonette",
                 classification="Ivory/Bone-Sculpture", medium="Ivory"),
            "column",
        ),
        (
            dict(title="Frieze", object_name="Relief",
                 classification="Stucco-Reliefs", medium="Stucco, originally painted"),
            "frieze",
        ),
        (
            dict(title="Fragment of a wall decoration with a reclining youth",
                 object_name="Relief", classification="Stucco-Reliefs", medium="Stucco"),
            "stucco relief",
        ),
        (
            dict(title="Wall panel with a charging boar", object_name="Relief",
                 classification="Stucco-Reliefs", medium="Stucco"),
            "stucco relief",
        ),
        (
            dict(title="Fragment of wall painting: male head", object_name="Wall painting",
                 classification="Stucco-Paintings", medium="Stucco, plaster, paint"),
            "wall painting",
        ),
        (
            dict(title="Door socket", object_name="Door socket",
                 classification="Stucco-Architectural", medium="Stone"),
            "doorway",
        ),
        (
            dict(title="Architectural fragment", object_name="",
                 classification="Stucco-Architectural", medium="Stucco"),
            "stucco relief",
        ),
    ]
    for overrides, expected in cases:
        assert world_inventory.classify_subfamily(obj(**overrides)) == expected, overrides


def test_other_pockets_also_gain_subfamilies():
    assert world_inventory.classify_subfamily(
        obj(title="Arrowhead", object_name="Arrowhead")) == "arrowhead"
    assert world_inventory.classify_subfamily(
        obj(title="Medicine dropper", object_name="Dropper")) == "dropper"
    assert world_inventory.classify_subfamily(
        obj(title="Whorl", object_name="Whorl")) == "spindle whorl"
    assert world_inventory.classify_subfamily(
        obj(title="Loom weight", object_name="Loom weight")) == "loom weight"
    assert world_inventory.classify_subfamily(
        obj(title="Chessman", object_name="Chessman")) == "chessman"


def test_depicted_imagery_after_colon_never_becomes_a_subfamily():
    """A title's post-colon text describes what is DEPICTED, not what the object is."""
    assert world_inventory.classify_subfamily(obj(
        title="Drachm: Bust of Hormizd II Wearing Crown",
        object_name="Coins",
    )) is None
    # An ornament merely DEPICTING rings must not become a ring.
    assert world_inventory.classify_subfamily(obj(
        title="Ornament: openwork roundel with rings",
        object_name="Ornament",
    )) is None


def test_unmatched_objects_fall_back_to_parent_family_unchanged():
    ambiguous = obj(title="Ornament", object_name="Ornament")
    assert world_inventory.classify_subfamily(ambiguous) is None
    assert world_inventory.classify_subfamily(
        obj(title="Jewelry fragments", object_name="Jewelry")) is None
    assert world_inventory.classify_subfamily(
        obj(title="Piece of gold", object_name="Gold")) is None
    assert world_inventory.classify_object(ambiguous).slug == "personal-adornment"


def test_subfamily_classification_survives_missing_fields():
    bare = obj(title="", object_name="", classification="", medium="")
    assert world_inventory.classify_subfamily(bare) is None


def test_payload_reports_subfamily_under_intact_parent_family():
    objects = [
        obj(source_id="ring", title="Finger ring", object_name="Ring"),
        obj(source_id="ear", title="Earring", object_name="Earring"),
        obj(source_id="orn", title="Ornament", object_name="Ornament"),
    ]
    payload = world_inventory.build_payload(
        world(), objects, generated_at="2026-08-23T00:00:00+00:00"
    )
    items = {item["source_id"]: item for item in payload["objects"]}
    assert items["ring"]["family"] == "personal-adornment"
    assert items["ring"]["sub_family"] == "ring"
    assert items["orn"]["family"] == "personal-adornment"
    assert items["orn"]["sub_family"] is None
    family = next(f for f in payload["families"] if f["slug"] == "personal-adornment")
    subs = {item["sub_family"]: item["count"] for item in family["sub_families"]}
    assert subs == {"ring": 1, "earring": 1}
    assert payload["stats"]["sub_typed_groups"] == 2


def _rambam_style_world():
    return worlds.HistoricalWorld(
        "rambam", "The Physical World of the Rambam",
        "Mishneh Torah and Iggerot HaRambam", 969, 1250,
        ("Fatimid", "Ayyubid"), ("Halakhah/Mishneh Torah/Sefer Madda",), (),
        ("Egypt", "Cairo", "Fustat"),
        place_scope_label="in_perimeter",
    )


def test_perimeter_scope_label_comes_from_world_config():
    """assess_place must not hardcode bavli_region for every world.

    In rambam-inventory.json the scope label 'bavli_region' meant 'inside the
    Rambam perimeter', which forced every reader to know a per-world secret.
    The label now derives from the world config; worlds that declare nothing
    keep 'bavli_region' so every stored Bavli artifact stays valid.
    """
    egypt = obj(source="cleveland", source_id="1", region="Egypt")
    assert world_inventory.assess_place(_rambam_style_world(), egypt).scope == "in_perimeter"
    assert world_inventory.assess_place(world(), obj(region="Mesopotamia")).scope == "bavli_region"
    assert world_inventory.assess_place(
        _rambam_style_world(), obj(culture="Sasanian")
    ).scope == "unknown"


def test_fatimid_culture_string_derives_weak_egypt_place():
    """Cleveland records Egypt provenance ONLY in culture strings.

    'Egypt, Fatimid period, Caliphate of al-Mustansir' carries a real country
    and a real dynasty while every geography field is empty, so ~97 Rambam
    groups scored unknown despite carrying period-place evidence. They now get
    an explicit WEAK tier that quotes its evidence and never claims a findspot.
    """
    assessment = world_inventory.assess_place(_rambam_style_world(), obj(
        source="cleveland", source_id="127885",
        title="Textile with tiraz inscription",
        culture="Egypt, Fatimid period, Caliphate of al-Mustansir, 1000s",
    ))
    assert assessment.scope == "culture_derived_place"
    assert assessment.confidence == "low"
    assert "Egypt, Fatimid period" in assessment.evidence
    assert "not a recorded findspot" in assessment.evidence


def test_caliph_name_alternatives_do_not_block_derivation():
    """The 'or' guard is about ambiguous COUNTRIES, not disjunctive caliphs.

    Cleveland's real strings read 'Egypt, Fatimid period, Caliphate of
    al-Musta'li or al-Amir' — the country is stated once and unambiguously.
    """
    assessment = world_inventory.assess_place(_rambam_style_world(), obj(
        culture="Egypt, Fatimid period, Caliphate of al-Musta'li or al-Amir",
    ))
    assert assessment.scope == "culture_derived_place"


def test_culture_derivation_is_conservative():
    """Only explicit country + recognized post-antique dynasty derives a place."""
    stays_unknown = [
        # A dynasty alone is not a country, and Sasanian is never a findspot:
        obj(culture="Sasanian"),
        obj(culture="Iran, Sasanian Empire"),
        # 'Islamic' is a period, not a dynasty (145 Cleveland iranian groups):
        obj(culture="Iran, early Islamic period"),
        # Alternatives are not attributions:
        obj(culture="Egypt or Syria"),
        obj(culture="Egypt or Iran, Ayyubid period, 1100s"),
        # Pharaonic 'Dynasty 12' is not in the dynastic table:
        obj(culture="Egypt, Middle Kingdom (2040–1648 BCE), Dynasty 12"),
        # An honest non-attribution:
        obj(culture="Egypt, Modern forgery (?)"),
        obj(culture="Islamic, probably from Syria/Palestine"),
        # Country word with no dynastic period:
        obj(culture="Egypt, 10th century"),
    ]
    for case in stays_unknown:
        assert world_inventory.assess_place(world(), case).scope == "unknown", case.culture


def test_culture_derived_place_never_counts_as_a_perimeter_scope():
    """Weak culture evidence must not become bavli_region OR in_perimeter."""
    textile = obj(culture="Egypt, Fatimid period")
    assert world_inventory.assess_place(_rambam_style_world(), textile).scope \
        != _rambam_style_world().place_scope_label
    assert world_inventory.assess_place(world(), textile).scope != "bavli_region"


def test_recorded_findspot_wins_over_culture_derivation():
    """Never overrides recorded place fields — the invariant is asymmetric."""
    excavated = world_inventory.assess_place(world(), obj(
        region="Mesopotamia", subregion="Ctesiphon",
        culture="Egypt, Fatimid period",
    ))
    assert excavated.scope == "bavli_region"
    assert excavated.confidence == "high"
    other = world_inventory.assess_place(_rambam_style_world(), obj(
        source="cleveland", source_id="2", region="Iran",
        culture="Egypt, Fatimid period",
    ))
    assert other.scope == "iranian_plateau"


def test_payload_reports_the_culture_derived_tier_in_place_scopes():
    payload = world_inventory.build_payload(
        _rambam_style_world(),
        [obj(source="cleveland", source_id="3", title="Textile",
             culture="Egypt, Fatimid period")],
        generated_at="2026-08-24T00:00:00+00:00",
    )
    assert payload["stats"]["place_scopes"] == {"culture_derived_place": 1}
    assert payload["objects"][0]["place"]["scope"] == "culture_derived_place"


def test_report_geography_preamble_parameterizes_the_culture_term():
    """The template hardcoded '`culture: Sasanian`' for every world."""
    bavli_payload = world_inventory.build_payload(
        world(), [obj()], generated_at="2026-08-24T00:00:00+00:00",
    )
    assert "`culture: Sasanian` defines the broad harvest" in (
        world_inventory.render_report(bavli_payload)
    )
    rambam_payload = world_inventory.build_payload(
        _rambam_style_world(),
        [obj(culture="Fatimid")],
        generated_at="2026-08-24T00:00:00+00:00",
    )
    assert "`culture: Fatimid` defines the broad harvest" in (
        world_inventory.render_report(rambam_payload)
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
