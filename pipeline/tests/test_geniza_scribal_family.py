"""Consistency pins for data/geniza/scribal-family.json.

The prototype family artifact is hand-curated but must stay mechanically
honest: every entry resolves against the committed Geniza store, every entry
passes the documentary-claim validator (the tier was enabled 2026-08-24), and
the artifact's own tier-status fields must say so.
"""

import json
from pathlib import Path

from pipeline import geniza

REPO = Path(__file__).resolve().parents[2]
FAMILY = json.loads((REPO / "data" / "geniza" / "scribal-family.json").read_text(encoding="utf-8"))
STORE = json.loads((REPO / "data" / "geniza" / "pgp-documents.json").read_text(encoding="utf-8"))
STORE_BY_ID = {doc["pgpid"]: doc for doc in STORE["documents"]}


def test_every_entry_resolves_in_the_committed_store():
    for entry in FAMILY["documents"]:
        doc = STORE_BY_ID.get(entry["pgpid"])
        assert doc is not None, f"PGPID {entry['pgpid']} not in committed store"
        assert entry["shelfmark"] == doc["shelfmark"]
        assert entry["date_start"] == doc["date_start"]
        assert entry["date_end"] == doc["date_end"]


def test_every_entry_is_jts_imaged_and_figgy_hosted():
    for entry in FAMILY["documents"]:
        assert "JTS" in entry["library"]
        assert entry["manifest_urls"], "entry must carry at least one manifest"
        for url in entry["manifest_urls"]:
            assert url.startswith("https://figgy.princeton.edu/"), (
                "JTS-via-Figgy CC0 is the whole rights basis of this file"
            )


def test_rights_note_recorded_verbatim_cc0_for_every_entry():
    for entry in FAMILY["documents"]:
        assert entry["rights"]["license_verbatim"] == \
            "https://creativecommons.org/publicdomain/zero/1.0/"
        assert entry["rights"]["provenance_metadata_verbatim"].startswith(
            "Images provided by")


def test_no_cambridge_research_only_material_crept_in():
    for entry in FAMILY["documents"]:
        shelfmark = entry["shelfmark"]
        assert not shelfmark.startswith("T-S"), (
            "CUL/Taylor-Schecht material is research-only under the scoping "
            "dossier; it cannot appear in an openly-imaged shortlist"
        )


def test_every_entry_passes_the_documentary_claim_validator():
    for entry in FAMILY["documents"]:
        claim = {
            "claim_id": f"scribal-family-{entry['pgpid']}",
            "passage_refs": (entry["proposed_passage_ref"],),
            "assertion": entry["why_strong"],
            "link_type": "documentary",
            "pgpid": entry["pgpid"],
            "shelfmark": entry["shelfmark"],
            "manifest_url": entry["manifest_urls"][0],
            "rights_note": entry["rights"]["license_verbatim"],
        }
        assert geniza.validate_documentary_claim(claim) == []


def test_the_gate_is_now_open_and_the_artifact_records_it():
    from bridge import claims

    assert FAMILY["evidence_tier_status"].startswith("documentary tier: ENABLED")
    for entry in FAMILY["documents"]:
        assert "documentary tier: ENABLED" in entry["evidence_tier_status"]
        assert "NOT ENABLED" not in entry["evidence_tier_status"]
    assert geniza.tier_is_enabled("documentary")
    entry = FAMILY["documents"][0]
    probe = claims.Claim(
        claim_id="probe", passage_refs=(entry["proposed_passage_ref"],),
        assertion="x", link_type="documentary",
    )
    assert claims.validate([probe]) == [], (
        "with the tier enabled, the claim store must accept documentary claims"
    )
