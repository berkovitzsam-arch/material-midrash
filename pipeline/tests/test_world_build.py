"""Tests for the world-pairing compiler.

The compiler's guarantees mirror pipeline.build exactly: rights are checked
first, scholarly claims need citations, output is deterministic, and nothing
outside editorial_decision == "approved" can reach site data.
"""

import json

import pytest

from pipeline import world_build
from pipeline.build import PublicationRightsError, UnsupportedClaimError
from pipeline.sefaria import Passage


def review(decisions):
    return {
        "world": "babylonian-talmud",
        "reviewed_at": "2026-08-20",
        "editorial": {
            "decided_at": "2026-08-23",
            "decided_by": "Sam (test fixture)",
            "summary": "fixture",
        },
        "decisions": decisions,
    }


def decision(
    candidate_id="babylonian-talmud::lamps-light::met:1::Shabbat 46a:7::שרגא",
    link_type="parallel",
    sources=(),
    editorial_decision="approved",
):
    return {
        "candidate_id": candidate_id,
        "decision": "shortlist",
        "family": "lamps-light",
        "object_key": "met:1",
        "text_ref": "Shabbat 46a:7",
        "lexeme": "שרגא",
        "suggested_link_type": link_type,
        "suggested_assertion": "An everyday ceramic lamp from Ctesiphon.",
        "sources": list(sources),
        "in_current_queue": True,
        "editorial_decision": editorial_decision,
    }


def inventory_object(key="met:1"):
    return {
        "key": key,
        "member_keys": [key],
        "source": "met",
        "source_id": key.split(":")[1],
        "accession_number": "32.150.163",
        "title": "Lamp",
        "date_display": "ca. 5th–6th century CE",
        "medium": "Ceramic",
        "place": {"scope": "bavli_region", "evidence": "Mesopotamia Ctesiphon"},
        "rights": "https://creativecommons.org/publicdomain/zero/1.0/",
        "rights_tier": "public-domain",
        "credit_line": "",
        "image_url": "https://images.example.test/lamp.jpg",
        "page_url": "https://museum.example.test/object",
    }


def inventory(objects=None):
    return {"objects": objects if objects is not None else [inventory_object()]}


def passage(ref="Shabbat 46a:7"):
    return Passage(
        ref=ref,
        he_ref="שבת מו ע״א",
        hebrew="תָּנוּ רַבָּנַן",
        english="The Sages taught",
        hebrew_version="William Davidson Edition",
        english_version="William Davidson Edition",
        hebrew_license="CC-BY-SA",
        english_license="CC-BY-NC",
    )


def compile_all(review_data, inv=None, passages=None, **kwargs):
    return world_build.compile_payload(
        review_data,
        world_build.load_object_index(inv if inv is not None else inventory()),
        passages if passages is not None else {d["text_ref"]: passage() for d in review_data["decisions"]},
        **kwargs,
    )


class TestOnlyApprovedPassThrough:
    def test_only_approved_decisions_reach_output(self):
        payload = compile_all(review([
            decision(candidate_id="id-a", editorial_decision="approved"),
            decision(candidate_id="id-b", editorial_decision="rejected"),
            decision(candidate_id="id-c", editorial_decision="shortlist"),
            decision(candidate_id="id-d", editorial_decision="hold"),
        ]))
        assert [p["id"] for p in payload["pairings"]] == ["id-a"]

    def test_absence_of_editorial_decision_field_is_not_approval(self):
        raw = decision(candidate_id="id-e")
        del raw["editorial_decision"]
        payload = compile_all(review([raw]))
        assert payload["pairings"] == []

    def test_world_and_editorial_provenance_are_recorded(self):
        payload = compile_all(review([decision()]))
        assert payload["world"] == "babylonian-talmud"
        assert payload["decided_at"] == "2026-08-23"
        assert payload["publication_mode"] == "noncommercial"


class TestRightsGate:
    def test_unknown_rights_rejected_before_anything_else(self):
        obj = inventory_object()
        obj["rights"] = ""
        with pytest.raises(PublicationRightsError):
            compile_all(review([decision()]), inventory([obj]))

    def test_noncommercial_image_rejected_in_commercial_mode(self):
        obj = inventory_object()
        obj["rights"] = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
        with pytest.raises(PublicationRightsError):
            compile_all(
                review([decision()]), inventory([obj]),
                publication_mode="commercial",
            )

    def test_attribution_without_credit_is_rejected(self):
        obj = inventory_object()
        obj["rights"] = "https://creativecommons.org/licenses/by/4.0/"
        obj["credit_line"] = ""
        with pytest.raises(PublicationRightsError) as excinfo:
            compile_all(review([decision()]), inventory([obj]))
        assert "credit_line" in str(excinfo.value)

    def test_missing_object_record_is_a_loud_error(self):
        with pytest.raises(world_build.MissingObjectError):
            compile_all(review([
                decision(candidate_id="id-missing"),
            ]), inventory([]))


class TestCitationGate:
    def citation(self):
        return {
            "citation": "Naveh & Shaked, Amulets and Magic Bowls, p. 14.",
            "url": "https://example.test/source",
            "supports": "the object class",
        }

    def test_contextual_without_citation_is_refused(self):
        with pytest.raises(UnsupportedClaimError):
            compile_all(review([decision(link_type="contextual", sources=[])]))

    def test_contextual_with_citation_compiles_and_carries_it(self):
        payload = compile_all(review([
            decision(link_type="contextual", sources=[self.citation()])
        ]))
        pairing = payload["pairings"][0]
        assert pairing["link_type"] == "contextual"
        assert pairing["citations"][0]["citation"].startswith("Naveh")

    def test_parallel_does_not_fabricate_a_citation(self):
        payload = compile_all(review([decision(link_type="parallel", sources=[])]))
        assert payload["pairings"][0]["citations"] == []

    def test_parallel_sources_are_passed_through_as_recorded(self):
        payload = compile_all(review([
            decision(link_type="parallel", sources=[self.citation()])
        ]))
        assert len(payload["pairings"][0]["citations"]) == 1


class TestDeterminism:
    def test_two_runs_produce_identical_bytes(self):
        decisions = [
            decision(candidate_id="id-z", link_type="contextual", sources=[
                {"citation": "A work.", "url": "", "supports": "x"},
            ]),
            decision(candidate_id="id-a"),
        ]
        one = compile_all(review(decisions))
        two = compile_all(review(list(reversed(decisions))))
        assert json.dumps(one, sort_keys=True) == json.dumps(two, sort_keys=True)

    def test_pairings_are_ordered_by_candidate_id(self):
        payload = compile_all(review([
            decision(candidate_id="id-z"),
            decision(candidate_id="id-a"),
        ]))
        assert [p["id"] for p in payload["pairings"]] == ["id-a", "id-z"]


class TestPairingShape:
    def compiled(self, **kwargs):
        return compile_all(
            review([decision(link_type="contextual", sources=[
                {"citation": "Some source, p. 1.", "url": "", "supports": "x"},
            ])]),
            **kwargs,
        )["pairings"][0]

    def test_object_plate_fields_are_carried(self):
        pairing = self.compiled()
        obj = pairing["object"]
        assert obj["accession_number"] == "32.150.163"
        assert obj["image_url"] == "https://images.example.test/lamp.jpg"
        assert obj["page_url"] == "https://museum.example.test/object"
        assert obj["credit_line"] == ""
        assert obj["rights_label"] == "CC0 1.0"
        assert obj["place_scope"] == "bavli_region"
        assert obj["place"] == "Mesopotamia Ctesiphon"

    def test_assertion_link_type_and_lexeme_are_carried(self):
        pairing = self.compiled()
        assert pairing["assertion"].startswith("An everyday ceramic lamp")
        assert pairing["link_type"] == "contextual"
        assert pairing["lexeme"] == "שרגא"

    def test_passage_is_embedded_with_versions_and_licenses(self):
        pairing = self.compiled()
        assert pairing["passage"]["ref"] == "Shabbat 46a:7"
        assert pairing["passage"]["hebrew"] == "תָּנוּ רַבָּנַן"
        assert pairing["passage"]["hebrew_license"] == "CC-BY-SA"
        assert pairing["passage"]["english_license"] == "CC-BY-NC"

    def test_pairing_points_back_to_the_review_decision(self):
        payload = compile_all(review([decision()]))
        pointer = payload["pairings"][0]["review_decision"]
        assert pointer["candidate_id"] == \
            "babylonian-talmud::lamps-light::met:1::Shabbat 46a:7::שרגא"
        assert pointer["reviewed_at"] == "2026-08-20"


class TestOfflineMode:
    def test_offline_fetch_uses_only_the_disk_cache(self, tmp_path):
        import hashlib

        from pipeline import http_cache
        from pipeline.sefaria import TEXTS_URL

        url = TEXTS_URL.format(ref="Shabbat_46a:7")
        params = {"version": ["english", "hebrew"]}
        path = tmp_path / http_cache._cache_path(url, params, tmp_path).name
        path.write_text(json.dumps({
            "ref": "Shabbat 46a:7",
            "heRef": "שבת מו ע״א",
            "versions": [
                {"actualLanguage": "he", "text": "תָּנוּ רַבָּנַן",
                 "versionTitle": "Cached Hebrew", "license": "CC-BY-SA"},
                {"actualLanguage": "en", "text": "The Sages taught",
                 "versionTitle": "Cached English", "license": "CC-BY-NC"},
            ],
        }), encoding="utf-8")

        passages = world_build.fetch_passages(
            ["Shabbat 46a:7"], tmp_path, offline=True,
            fetch=http_cache.get_json,
        )
        assert passages["Shabbat 46a:7"].hebrew == "תָּנוּ רַבָּנַן"

    def test_offline_fetch_never_touches_the_network(self, tmp_path):
        def explode(*args, **kwargs):
            raise AssertionError("network access attempted in offline mode")

        with pytest.raises(world_build.OfflineCacheMissError):
            world_build.fetch_passages(
                ["Shabbat 99b:1"], tmp_path, offline=True, fetch=explode,
            )
