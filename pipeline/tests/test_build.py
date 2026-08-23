import pytest
from pipeline import build, concepts
from pipeline.sefaria import Passage


def spine():
    return [concepts.Concept(
        slug="oil-lamp", display_en="Oil lamp", display_he="נר",
        labels_en=("oil lamp",), labels_he=("נר",), labels_eu=("Öllampe",),
        sefaria_topics=("oil-lamp",), refs=("Exodus 27:20",),
        aat="300037630", layers=("biblical-world", "ritual-object"),
        portions=("Terumah",),
    )]


def candidate_entries():
    return [
        {
            "id": "oil-lamp::met:241000",
            "score": 5,
            "reasons": ["title contains 'oil lamp'"],
            "concept": {"slug": "oil-lamp", "display_en": "Oil lamp",
                        "display_he": "נר", "refs": ["Exodus 27:20"]},
            "object": {"source": "met", "source_id": "241000",
                       "title": "Terracotta oil lamp", "date_display": "1st c.",
                       "culture": "Roman", "classification": "Vases",
                       "medium": "Terracotta",
                       "rights": "https://creativecommons.org/publicdomain/zero/1.0/",
                       "image_url": "https://example.test/a.jpg",
                       "page_url": "https://example.test/a"},
        },
        {
            "id": "oil-lamp::met:999999",
            "score": 3,
            "reasons": ["metadata mentions 'lamp'"],
            "concept": {"slug": "oil-lamp", "display_en": "Oil lamp",
                        "display_he": "נר", "refs": ["Exodus 27:20"]},
            "object": {"source": "met", "source_id": "999999",
                       "title": "Rejected lamp", "date_display": "",
                       "culture": "", "classification": "", "medium": "",
                       "rights": "https://creativecommons.org/publicdomain/zero/1.0/",
                       "image_url": "https://example.test/b.jpg",
                       "page_url": "https://example.test/b"},
        },
    ]


def passages():
    return {"Exodus 27:20": Passage(
        ref="Exodus 27:20", he_ref="שמות כ״ז:כ׳",
        hebrew="וְאַתָּה תְּצַוֶּה", english="You shall further instruct",
        hebrew_version="Miqra according to the Masorah",
        english_version="THE JPS TANAKH: Gender-Sensitive Edition",
        hebrew_license="CC-BY-SA", english_license="CC-BY-NC",
    )}


def approve(link_type="parallel", pairing_id="oil-lamp::met:241000"):
    return {"approved": [{"id": pairing_id, "link_type": link_type}], "rejected": []}


def test_only_approved_pairings_appear():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    objects = payload["concepts"][0]["objects"]
    assert len(objects) == 1
    assert objects[0]["title"] == "Terracotta oil lamp"


def test_concept_with_no_approvals_is_dropped():
    payload = build.build_payload(
        candidate_entries(), {"approved": [], "rejected": []}, spine(), passages(),
    )
    assert payload["concepts"] == []


def test_passages_carry_versions_and_licenses_for_attribution():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    passage = payload["concepts"][0]["passages"][0]
    assert passage["hebrew"] == "וְאַתָּה תְּצַוֶּה"
    assert passage["english_version"] == "THE JPS TANAKH: Gender-Sensitive Edition"
    assert passage["english_license"] == "CC-BY-NC"
    assert passage["hebrew_license"] == "CC-BY-SA"


def test_portions_index_maps_portion_to_concept_slugs():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    assert payload["portions"]["Terumah"] == ["oil-lamp"]


def test_layers_are_carried_for_card_grouping():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    assert payload["concepts"][0]["layers"] == ["biblical-world", "ritual-object"]


def test_link_type_is_carried_onto_the_object():
    payload = build.build_payload(
        candidate_entries(), approve("parallel"), spine(), passages(),
    )
    assert payload["concepts"][0]["objects"][0]["link_type"] == "parallel"


def test_assertion_is_attached_from_claims():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
        claims={"oil-lamp::met:241000": {
            "assertion": "The wick the Mishnah forbids, in clay.",
            "citation_display": "", "citation_url": "",
        }},
    )
    obj = payload["concepts"][0]["objects"][0]
    assert obj["assertion"] == "The wick the Mishnah forbids, in clay."
    assert obj["citation_display"] == ""


def test_missing_claim_yields_empty_strings_not_absent_keys():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    obj = payload["concepts"][0]["objects"][0]
    assert obj["assertion"] == ""
    assert obj["citation_display"] == ""
    assert obj["citation_url"] == ""


def test_contextual_pairing_without_citation_is_refused():
    """Rendering an unattributed scholarly claim is the one unacceptable failure."""
    with pytest.raises(build.UnsupportedClaimError) as excinfo:
        build.build_payload(
            candidate_entries(), approve("contextual"), spine(), passages(),
        )
    assert "oil-lamp::met:241000" in str(excinfo.value)


def test_direct_pairing_without_citation_is_refused():
    with pytest.raises(build.UnsupportedClaimError):
        build.build_payload(
            candidate_entries(), approve("direct"), spine(), passages(),
        )


def test_contextual_pairing_with_citation_is_allowed():
    payload = build.build_payload(
        candidate_entries(), approve("contextual"), spine(), passages(),
        claims={"oil-lamp::met:241000": {
            "assertion": "Sasanian silver marked status.",
            "citation_display": "Daniel Sperber, Persica 5 (1970-71): 103-105.",
            "citation_url": "",
        }},
    )
    obj = payload["concepts"][0]["objects"][0]
    assert obj["link_type"] == "contextual"
    assert obj["citation_display"].startswith("Daniel Sperber")


def test_parallel_pairing_needs_no_citation():
    payload = build.build_payload(
        candidate_entries(), approve("parallel"), spine(), passages(),
    )
    assert payload["concepts"][0]["objects"][0]["link_type"] == "parallel"


def test_current_portion_is_recorded_when_known():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
        current_portion="Terumah",
    )
    assert payload["current_portion"] == "Terumah"


def test_current_portion_defaults_to_empty():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    assert payload["current_portion"] == ""


def test_noncommercial_image_with_credit_is_allowed_in_project_build():
    entries = candidate_entries()
    entries[0]["object"].update({
        "source": "british-museum",
        "rights": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "credit_line": "© The Trustees of the British Museum",
    })
    payload = build.build_payload(entries, approve(), spine(), passages())
    assert payload["publication_mode"] == "noncommercial"
    assert payload["concepts"][0]["objects"][0]["credit_line"].startswith("©")


def test_noncommercial_image_is_refused_in_commercial_build():
    entries = candidate_entries()
    entries[0]["object"].update({
        "rights": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "credit_line": "© The Trustees of the British Museum",
    })
    with pytest.raises(build.PublicationRightsError):
        build.build_payload(
            entries, approve(), spine(), passages(), publication_mode="commercial"
        )


def test_attribution_license_without_credit_is_refused():
    entries = candidate_entries()
    entries[0]["object"]["rights"] = \
        "https://creativecommons.org/licenses/by-nc-sa/4.0/"
    with pytest.raises(build.PublicationRightsError) as excinfo:
        build.build_payload(entries, approve(), spine(), passages())
    assert "credit_line" in str(excinfo.value)
