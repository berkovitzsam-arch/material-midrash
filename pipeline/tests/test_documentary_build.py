"""Tests for the documentary compiler (`pipeline geniza-build`).

The guarantees mirror world_build exactly: only documents whose
editorial_decision == "approved" can reach site data; rights are checked
against the declared publication mode; every document must pass
validate_documentary_claim with its assertion taken VERBATIM from the
artifact's editorial block; passage refs must be verified (cache or
verified_live flag); output is deterministic, ordered by pgpid; and any
problems fail loudly, ALL of them listed.
"""

import json

import pytest

from pipeline import documentary_build
from pipeline.documentary_build import DocumentaryBuildError


def document(pgpid=900, **overrides):
    doc = {
        "pgpid": pgpid,
        "shelfmark": "JTS MS 8254.7",
        "library": ["JTS"],
        "document_type": "Letter",
        "date_display": "Tammuz 1480 sel.",
        "manifest_urls": [
            f"https://figgy.princeton.edu/concern/scanned_resources/{pgpid}/manifest"
        ],
        "rights": {
            "license_verbatim": "https://creativecommons.org/publicdomain/zero/1.0/",
            "provenance_metadata_verbatim": (
                "Images provided by the Jewish Theological Seminary Library (JTSL)"
            ),
        },
        "credit_line_proposed": "Courtesy of the Jewish Theological Seminary Library (JTSL)",
        "proposed_passage_ref": "Mishneh Torah, Gifts to the Poor 8:10",
        "proposed_passage_ref_verified_live": True,
        "evidence_tier_status": "documentary tier: ENABLED",
        "editorial_decision": "approved",
        "link_type": "documentary",
    }
    doc.update(overrides)
    return doc


def family(documents):
    return {
        "family": "scribal-book-culture",
        "world": "rambam",
        "editorial": {
            "decided_at": "2026-08-24",
            "decided_by": "Sam (test fixture)",
            "ruling": "test ruling",
            "assertions": {
                str(doc["pgpid"]): f"Assertion for {doc['pgpid']}, verbatim."
                for doc in documents
            },
        },
        "documents": documents,
    }


def compile_all(docs, passages=None, **kwargs):
    if passages is None:
        passages = {
            doc["proposed_passage_ref"]: {"ref": doc["proposed_passage_ref"]}
            for doc in docs
            if doc.get("editorial_decision") == "approved"
        }
    return documentary_build.compile_payload(
        family(docs), passages_by_ref=passages, **kwargs
    )


class TestApprovalFilter:
    def test_only_approved_documents_compile(self):
        undecided = document(pgpid=4)
        del undecided["editorial_decision"]
        payload = compile_all([
            document(pgpid=1, editorial_decision="approved"),
            document(pgpid=2, editorial_decision="rejected"),
            document(pgpid=3, editorial_decision="hold"),
            undecided,
        ])
        assert [doc["pgpid"] for doc in payload["documents"]] == [1]

    def test_absence_of_editorial_decision_is_not_approval_and_gates_nothing(self):
        raw = document(pgpid=5)
        del raw["editorial_decision"]
        del raw["manifest_urls"]
        del raw["rights"]
        payload = compile_all([raw])
        assert payload["documents"] == []

    def test_gate_must_be_open_to_compile_anything(self, monkeypatch):
        monkeypatch.setattr(
            documentary_build, "tier_is_enabled", lambda name: False
        )
        with pytest.raises(DocumentaryBuildError):
            compile_all([document()])


class TestGates:
    def test_incomplete_claims_fail_with_named_problems(self):
        broken = document(pgpid=10, manifest_urls=[])
        with pytest.raises(DocumentaryBuildError) as excinfo:
            compile_all([broken])
        message = str(excinfo.value)
        assert "image-or-manifest" in message
        assert "PGPID 10" in message

    def test_wrong_link_type_is_refused(self):
        with pytest.raises(DocumentaryBuildError) as excinfo:
            compile_all([document(pgpid=11, link_type="parallel")])
        assert "link_type must be 'documentary', found 'parallel'" in str(excinfo.value)

    def test_missing_assertion_is_refused_assertions_are_never_invented(self):
        docs = [document(pgpid=12)]
        payload_family = family(docs)
        del payload_family["editorial"]["assertions"]["12"]
        with pytest.raises(DocumentaryBuildError) as excinfo:
            documentary_build.compile_payload(
                payload_family,
                passages_by_ref={"Mishneh Torah, Gifts to the Poor 8:10": {}},
            )
        assert "no editorial assertion" in str(excinfo.value)

    def test_research_only_rights_fail_the_noncommercial_mode(self):
        broken = document(
            pgpid=13,
            rights={"license_verbatim": "rights unknown to any registry"},
        )
        with pytest.raises(DocumentaryBuildError) as excinfo:
            compile_all([broken])
        assert "Rights not cleared" in str(excinfo.value)

    def test_attribution_license_requires_the_credit_line(self):
        broken = document(
            pgpid=14,
            rights={"license_verbatim": "https://creativecommons.org/licenses/by/4.0/"},
            credit_line_proposed="",
        )
        with pytest.raises(DocumentaryBuildError) as excinfo:
            compile_all([broken])
        assert "credit_line" in str(excinfo.value)

    def test_noncommercial_license_rejected_in_commercial_mode(self):
        broken = document(
            pgpid=15,
            rights={"license_verbatim": "https://creativecommons.org/licenses/by-nc-sa/4.0/"},
        )
        with pytest.raises(DocumentaryBuildError):
            compile_all([broken], publication_mode="commercial")

    def test_unverified_passage_ref_is_a_problem_when_trusting_the_flag(self):
        broken = document(pgpid=16, proposed_passage_ref_verified_live=False)
        with pytest.raises(DocumentaryBuildError) as excinfo:
            documentary_build.compile_payload(family([broken]), passages_by_ref=None)
        assert "not verified" in str(excinfo.value)

    def test_cached_passages_must_cover_every_approved_ref(self):
        broken = document(pgpid=17)
        with pytest.raises(DocumentaryBuildError) as excinfo:
            compile_all([broken], passages={})
        assert "Mishneh Torah, Gifts to the Poor 8:10" in str(excinfo.value)

    def test_ALL_problems_are_listed_not_just_the_first(self):
        docs = [
            document(pgpid=20, manifest_urls=[]),
            document(pgpid=21, link_type="contextual"),
        ]
        with pytest.raises(DocumentaryBuildError) as excinfo:
            compile_all(docs)
        message = str(excinfo.value)
        assert "PGPID 20" in message and "PGPID 21" in message


class TestOutputShape:
    def compiled(self, **kwargs):
        return compile_all([document(**kwargs)])["documents"][0]

    def test_document_plate_fields_are_carried(self):
        doc = self.compiled()
        assert doc["id"] == "geniza-900"
        assert doc["pgpid"] == 900
        assert doc["shelfmark"] == "JTS MS 8254.7"
        assert doc["library"] == "JTS"
        assert doc["date_display"] == "Tammuz 1480 sel."
        assert doc["manifest_url"].endswith("900/manifest")
        assert doc["page_url"] == "https://geniza.princeton.edu/documents/900/"

    def test_rights_label_credit_and_link_type_are_carried(self):
        doc = self.compiled()
        assert doc["rights_label"] == "CC0 1.0"
        assert doc["rights_url"].endswith("zero/1.0/")
        assert doc["credit_line"].startswith("Courtesy of")
        assert doc["link_type"] == "documentary"

    def test_assertion_is_taken_verbatim_from_the_editorial_block(self):
        doc = self.compiled()
        assert doc["assertion"] == "Assertion for 900, verbatim."

    def test_multi_library_documents_join_deterministically(self):
        doc = self.compiled(library=["JTS", "JTS"])
        assert doc["library"] == "JTS"

    def test_no_image_url_is_ever_invented(self):
        doc = self.compiled()
        assert doc["image_url"] == ""

    def test_payload_records_ruling_and_passage_verification_basis(self):
        payload = compile_all([document()])
        assert payload["world"] == "rambam"
        assert payload["publication_mode"] == "noncommercial"
        assert payload["decided_at"] == "2026-08-24"
        assert payload["ruling"] == "test ruling"
        assert "Sefaria cache" in payload["passage_verification"]

    def test_trusted_flag_mode_is_recorded_honestly(self):
        payload = documentary_build.compile_payload(
            family([document()]), passages_by_ref=None
        )
        assert "verified_live flag is trusted" in payload["passage_verification"]
        assert "NOT re-fetched" in payload["passage_verification"]

    def test_image_ready_documents_carry_a_real_image_url(self):
        doc = self.compiled(image_url="https://figgy.example.test/full/0,default.jpg")
        assert doc["image_url"] == "https://figgy.example.test/full/0,default.jpg"


class TestDeterminism:
    def test_ordered_by_pgpid_and_identical_bytes_regardless_of_input_order(self):
        docs = [document(pgpid=900), document(pgpid=42), document(pgpid=32286)]
        one = compile_all(list(docs))
        two = compile_all(list(reversed(docs)))
        assert json.dumps(one, sort_keys=True) == json.dumps(two, sort_keys=True)
        assert [doc["pgpid"] for doc in one["documents"]] == [42, 900, 32286]
