"""Tests for the Cairo Geniza document store (Princeton Geniza Project ingest).

All network access is mocked; the committed fixture is a real 10-row subset
of pgp-metadata documents.csv so normalization is tested against actual data.
"""

import csv
import json
from pathlib import Path

import pytest

from pipeline import cli, geniza

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLE_CSV = FIXTURES / "pgp-documents-sample.csv"


def read_rows(path=SAMPLE_CSV):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def row_by_pgpid(pgpid):
    return next(row for row in read_rows() if row["pgpid"] == str(pgpid))


# --- date parsing -----------------------------------------------------------

def test_date_range_from_year_span():
    assert geniza.parse_date_range("1168-1204") == (1168, 1204)


def test_date_range_from_slash_range():
    assert geniza.parse_date_range("1160/1166") == (1160, 1166)


def test_date_range_from_day_precision():
    assert geniza.parse_date_range("1116-03-05") == (1116, 1116)


def test_date_range_from_cross_year_day_range():
    assert geniza.parse_date_range("1258-08-31/1259-09-19") == (1258, 1259)


def test_date_range_zero_padded_years():
    assert geniza.parse_date_range("0977-06-21/0977-07-19") == (977, 977)


def test_date_range_unparseable_is_none_not_zero():
    assert geniza.parse_date_range("") == (None, None)
    assert geniza.parse_date_range("n/a") == (None, None)
    assert geniza.parse_date_range("unknown") == (None, None)
    # a year wrapped in prose in an ISO field is still a derivable year
    assert geniza.parse_date_range("ca. 1185 CE") == (1185, 1185)


# --- normalization ----------------------------------------------------------

def test_representative_maimonides_row_normalizes():
    doc = geniza.normalize_document(row_by_pgpid(458))
    assert doc["pgpid"] == 458
    assert doc["url"] == "https://geniza.princeton.edu/documents/458/"
    assert doc["type"] == "Legal query or responsum"
    assert doc["shelfmark"] == "BL OR 10578S.50"
    assert doc["library"] == ["BL"]
    assert doc["languages"] == ["Judaeo-Arabic"]
    assert doc["date_display"].startswith("1168")
    assert doc["date_start"] == 1168 and doc["date_end"] == 1204
    assert doc["mentions_maimonides"] is True
    assert "description" in doc["maimonides_evidence"]
    assert "Maimonides" in doc["maimonides_evidence"]
    # no invented fields: an empty place field stays absent
    assert "origin" not in doc


def test_multi_fragment_row_splits_libraries_and_manifests():
    doc = geniza.normalize_document(row_by_pgpid(444))
    assert doc["library"] == ["CUL", "AIU"]
    assert len(doc["iiif_manifests"]) == 1
    assert doc["has_image"] is True
    assert doc["tags"] == ["communal", "excommunication"]


def test_document_without_image_or_dates_tolerates_missing_fields():
    doc = geniza.normalize_document(row_by_pgpid(6575))
    assert doc["pgpid"] == 6575
    assert doc["type"] == ""
    assert doc["has_image"] is False
    assert doc["date_start"] is None and doc["date_end"] is None
    assert doc["mentions_maimonides"] is False
    assert doc["maimonides_evidence"] == ""


def test_non_maimonides_documents_are_not_flagged():
    docs = [geniza.normalize_document(r) for r in read_rows()]
    flagged = {d["pgpid"] for d in docs if d["mentions_maimonides"]}
    assert flagged == {458, 900, 635, 461}


def test_transcription_and_translation_flags_are_boolean():
    doc = geniza.normalize_document(row_by_pgpid(900))
    assert doc["has_transcription"] is True
    assert doc["has_translation"] is True
    sparse = geniza.normalize_document(row_by_pgpid(6575))
    assert sparse["has_transcription"] is False


def test_multilingual_language_field_is_split():
    doc = geniza.normalize_document(row_by_pgpid(503))
    assert doc["languages"] == ["Hebrew", "Judaeo-Arabic"]


# --- payload ----------------------------------------------------------------

def test_payload_shape_and_counts():
    rows = read_rows()
    payload = geniza.build_payload(rows, fetched_at="2026-08-23T00:00:00Z")
    keys = {"fetched_at", "source_urls", "total_documents",
            "maimonides_document_count", "license_notes", "summary", "documents"}
    assert set(payload) == keys
    assert payload["total_documents"] == len(rows)
    assert payload["maimonides_document_count"] == 4
    # summary counts describe the full set even if only a subset is committed
    assert payload["summary"]["dated_documents"] == 6
    assert payload["summary"]["undated_documents"] == 4
    assert payload["summary"]["documents_by_library"]["CUL"] >= 1
    assert payload["fetched_at"] == "2026-08-23T00:00:00Z"
    assert any("raw.githubusercontent.com/princetongenizalab" in url
               for url in payload["source_urls"])
    # license notes quote the project's own terms verbatim
    assert "CC-BY-NC" in payload["license_notes"]
    assert all("mentions_maimonides" in doc for doc in payload["documents"])


# --- fetch and cache --------------------------------------------------------

class FakeDownload:
    def __init__(self, csv_text=None):
        self.calls = []
        self.text = csv_text if csv_text is not None else SAMPLE_CSV.read_text(
            encoding="utf-8"
        )

    def __call__(self, url, destination):
        self.calls.append(url)
        Path(destination).write_text(self.text, encoding="utf-8")
        return Path(destination)


def test_fetch_uses_the_cache_on_second_call(tmp_path):
    fake = FakeDownload()
    geniza.fetch_pgp_index(tmp_path, download=fake, verify_min_rows=1)
    geniza.fetch_pgp_index(tmp_path, download=fake, verify_min_rows=1)
    assert len(fake.calls) == 1, "second fetch must not re-download"
    cached = json.loads(json.dumps(geniza.fetch_pgp_index(
        tmp_path, download=FakeDownload(csv_text="pgpid\n"), verify_min_rows=1
    )))
    assert cached["total_documents"] == 10


def test_fetch_fails_loudly_when_the_csv_looks_truncated(tmp_path):
    truncated = "\n".join(SAMPLE_CSV.read_text(encoding="utf-8").splitlines()[:3])
    with pytest.raises(geniza.GenizaFetchError) as excinfo:
        geniza.fetch_pgp_index(tmp_path, download=FakeDownload(csv_text=truncated))
    assert "row" in str(excinfo.value).lower()


# --- report -----------------------------------------------------------------

@pytest.fixture
def small_payload():
    return geniza.build_payload(read_rows(), fetched_at="2026-08-23T00:00:00Z")


def test_report_states_totals_and_top_repositories(small_payload):
    report = geniza.render_report(small_payload)
    assert "**10** documents" in report or "10 documents" in report
    assert "CUL" in report and "JTS" in report
    assert "Maimonides" in report
    assert "geniza.princeton.edu/documents/458/" in report


def test_report_ranks_description_mentions_first(small_payload):
    report = geniza.render_report(small_payload)
    top_block = report.split("## Maimonides")[1]
    pos458 = top_block.find("documents/458/")
    pos461 = top_block.find("documents/461/")
    assert -1 < pos458 < pos461, (
        "a description-level mention should outrank a tags-only mention"
    )


def test_report_includes_a_date_distribution(small_payload):
    report = geniza.render_report(small_payload)
    assert "Date coverage" in report
    assert "undated" in report.lower()


# --- commit-size decision ---------------------------------------------------

def make_doc(pgpid, maimonides=False):
    return {
        "pgpid": pgpid,
        "url": f"https://geniza.princeton.edu/documents/{pgpid}/",
        "type": "Letter",
        "description": "x" * 400,
        "tags": [],
        "languages": ["Judaeo-Arabic"],
        "shelfmark": "T-S 16.314",
        "library": ["CUL"],
        "collection": [],
        "iiif_manifests": [],
        "has_image": False,
        "has_transcription": False,
        "has_translation": False,
        "date_display": "",
        "date_start": None,
        "date_end": None,
        "people_places": {},
        "mentions_maimonides": maimonides,
        "maimonides_evidence": "description: Maimonides" if maimonides else "",
    }


def test_small_store_commits_everything():
    payload = {
        "fetched_at": "t", "source_urls": ["u"], "license_notes": "n",
        "total_documents": 3, "maimonides_document_count": 1,
        "documents": [make_doc(1), make_doc(2, True), make_doc(3)],
    }
    slim, mode = geniza.commit_decision(payload, limit_bytes=10 * 1024 * 1024)
    assert mode == "full"
    assert len(slim["documents"]) == 3


def test_large_store_commits_the_maimonides_subset_with_counts_intact():
    payload = {
        "fetched_at": "t", "source_urls": ["u"], "license_notes": "n",
        "total_documents": 36_000, "maimonides_document_count": 2,
        "documents": [make_doc(i, i in (1, 2)) for i in range(36_000)],
    }
    slim, mode = geniza.commit_decision(payload, limit_bytes=64 * 1024)
    assert mode == "maimonides-subset"
    assert slim["total_documents"] == 36_000
    assert slim["maimonides_document_count"] == 2
    assert len(slim["documents"]) == 2
    assert all(doc["mentions_maimonides"] for doc in slim["documents"])
    assert "subset" in slim.get("commit_note", "").lower() or \
        slim.get("committed_scope", "") == "maimonides-subset"


# --- selection ---------------------------------------------------------------

def make_store():
    docs = [
        make_doc(1, maimonides=True),
        make_doc(2),
        make_doc(3, maimonides=True),
        make_doc(4),
    ]
    docs[0]["description"] = "Letter concerning an inkwell and reed pens"
    docs[0]["library"] = ["JTS"]
    docs[0]["iiif_manifests"] = ["https://example.org/m1"]
    docs[0]["has_image"] = True
    docs[0]["date_start"] = 1165
    docs[0]["date_end"] = 1204
    docs[0]["tags"] = ["scribal", "kolmus"]
    docs[1]["shelfmark"] = "T-S 16.314"
    docs[1]["library"] = ["CUL"]
    docs[1]["date_start"] = 1050
    docs[1]["date_end"] = 1080
    docs[2]["tags"] = ["tefillin"]
    docs[3]["date_display"] = ""
    return {"documents": docs}


def test_select_by_pgpid_list():
    store = make_store()
    selected = geniza.select_documents(store, {"pgpids": [3, 1]})
    assert [doc["pgpid"] for doc in selected] == [1, 3], (
        "selection must be deterministically ordered by pgpid"
    )


def test_select_unknown_pgpids_are_silently_absent_not_errors():
    assert geniza.select_documents(make_store(), {"pgpids": [999]}) == []


def test_select_by_library_matches_any_of_the_fragments_libraries():
    store = make_store()
    assert [doc["pgpid"] for doc in geniza.select_documents(
        store, {"library": "JTS"})] == [1]
    store["documents"][1]["library"] = ["CUL", "AIU"]
    assert [doc["pgpid"] for doc in geniza.select_documents(
        store, {"library": ["AIU", "JTS"]})] == [1, 2]


def test_select_has_image_filters_on_manifest_presence():
    assert [doc["pgpid"] for doc in geniza.select_documents(
        make_store(), {"has_image": True})] == [1]


def test_select_date_range_uses_overlap_not_containment():
    # 1050-1080 overlaps a 1070-1100 query even though neither contains the other
    assert [doc["pgpid"] for doc in geniza.select_documents(
        make_store(), {"date_start": 1070, "date_end": 1100})] == [2]
    # a range after every document's end matches nothing
    assert geniza.select_documents(
        make_store(), {"date_start": 1300, "date_end": 1400}) == []
    assert sorted(doc["pgpid"] for doc in geniza.select_documents(
        make_store(),
        {"date_start": 1000, "date_end": 1250},
    )) == [1, 2]


def test_select_date_range_excludes_undated_documents():
    # doc 4 has no derived years; an overlap query cannot honestly include it
    assert all(doc["pgpid"] != 4 for doc in geniza.select_documents(
        make_store(), {"date_start": 800, "date_end": 1900}))


def test_select_free_text_searches_description_and_tags_case_insensitive():
    assert [doc["pgpid"] for doc in geniza.select_documents(
        make_store(), {"text": "inkwell"})] == [1]
    assert [doc["pgpid"] for doc in geniza.select_documents(
        make_store(), {"text": "KOLMUS"})] == [1]
    assert [doc["pgpid"] for doc in geniza.select_documents(
        make_store(), {"text": "tefillin"})] == [3]
    # multiple terms are ANDed
    assert geniza.select_documents(
        make_store(), {"text": "inkwell tefillin"}) == []


def test_select_free_text_is_word_anchored_not_substring():
    # the project's documented generic-term trap: bare `pen` once harvested
    # "Pendant", `stand` once matched "standing". Text selection must not
    # reintroduce it.
    store = make_store()
    doc = make_doc(9)
    doc["description"] = "He opened the case beside the pendant display"
    store["documents"].append(doc)
    assert [d["pgpid"] for d in geniza.select_documents(
        store, {"text": "pen"})] == [1], (
        "'pen' must match 'reed pens' but never 'opened' or 'pendant'"
    )
    assert geniza.select_documents(store, {"text": "open"}) == []
    assert [d["pgpid"] for d in geniza.select_documents(
        store, {"text": "pendant"})] == [9]
    # the plural query form also works against plural text
    assert [d["pgpid"] for d in geniza.select_documents(
        store, {"text": "pens"})] == [1]


def test_select_accepts_a_bare_document_list_and_combines_filters():
    docs = make_store()["documents"]
    combined = geniza.select_documents(docs, {
        "has_image": True, "library": "JTS",
        "date_start": 1100, "date_end": 1250, "text": "pens",
    })
    assert [doc["pgpid"] for doc in combined] == [1]


def test_select_with_empty_query_returns_everything_deterministically():
    store = make_store()
    selected = geniza.select_documents(store, {})
    assert [doc["pgpid"] for doc in selected] == [1, 2, 3, 4]


# --- documentary tier machinery ---------------------------------------------

def valid_documentary_claim():
    return {
        "claim_id": "geniza-doc-1",
        "passage_refs": ("Mishneh Torah, Matnot Aniyim 8:10",),
        "assertion": "A Geniza circular about ransoming captives.",
        "link_type": "documentary",
        "pgpid": 900,
        "shelfmark": "JTS MS 8254.7",
        "manifest_url": "https://figgy.princeton.edu/concern/scanned_resources/x/manifest",
        "rights_note": "https://creativecommons.org/publicdomain/zero/1.0/",
    }


def test_valid_documentary_claim_passes():
    assert geniza.validate_documentary_claim(valid_documentary_claim()) == []


def test_documentary_claim_missing_each_element_fails_with_named_error():
    base = valid_documentary_claim()
    cases = {
        "document reference": {"pgpid": None, "shelfmark": ""},
        "image-or-manifest link": {"manifest_url": "", },
        "rights note": {"rights_note": "  "},
        "passage_ref": {"passage_refs": ()},
    }
    for expected_fragment, overrides in cases.items():
        claim = dict(base)
        claim.update(overrides)
        if expected_fragment == "document reference":
            del claim["pgpid"], claim["shelfmark"]
        if expected_fragment == "passage_ref":
            claim.pop("passage_refs")
        problems = geniza.validate_documentary_claim(claim)
        assert problems, f"{expected_fragment} removal must produce a problem"
        joined = " | ".join(problems)
        assert expected_fragment.split()[0] in joined.lower() or \
            expected_fragment in joined, (
            f"removing {expected_fragment} must name it; got: {joined}"
        )


def test_documentary_claim_requires_a_real_link_shape():
    claim = valid_documentary_claim()
    claim["manifest_url"] = "not-a-url"
    problems = geniza.validate_documentary_claim(claim)
    assert any("image-or-manifest" in problem.lower() for problem in problems)


# --- documentary tier spec ---------------------------------------------------

def test_documentary_tier_is_specified():
    assert geniza.DOCUMENTARY_TIER["name"] == "documentary"
    definition = geniza.DOCUMENTARY_TIER["definition"].lower()
    assert "document" in definition and "attests" in definition
    required = geniza.DOCUMENTARY_TIER["validation_requires"]
    assert any("pgpid" in item.lower() or "shelfmark" in item.lower()
               for item in required)
    assert any("manifest" in item.lower() or "image" in item.lower()
               for item in required)
    assert any("rights" in item.lower() for item in required)
    # strictly below direct, explicitly not scholarship
    assert geniza.DOCUMENTARY_TIER["rank"] == "below direct"
    assert "not" in geniza.DOCUMENTARY_TIER["definition"].lower()
    assert "scholarship" in geniza.DOCUMENTARY_TIER["definition"].lower()


def test_documentary_is_not_a_static_or_scholarly_link_type():
    from bridge import claims

    # LINK_TYPES itself stays static; acceptance flows through the enabled-tier
    # gate, and documentary is never a SCHOLARLY link type.
    assert "documentary" not in claims.LINK_TYPES
    assert "documentary" not in claims.SCHOLARLY_LINK_TYPES


# --- evidence-tier gate (the documentary ruling is made; it is live) ---------

def test_documentary_tier_is_now_enabled():
    assert "documentary" in geniza.EVIDENCE_TIERS_ENABLED
    assert geniza.tier_is_enabled("documentary")
    # flipping the gate must not disturb the existing tiers
    assert geniza.tier_is_enabled("direct")
    assert geniza.tier_is_enabled("contextual")
    assert geniza.tier_is_enabled("parallel")


def test_claim_store_accepts_documentary_claims_while_the_tier_is_enabled():
    from bridge import claims

    complete = claims.Claim(
        claim_id="doc-ok",
        passage_refs=("Mishneh Torah, Gifts to the Poor 8:10",),
        assertion="A Geniza circular about ransoming captives.",
        link_type="documentary",
    )
    assert claims.validate([complete]) == [], (
        "with the tier enabled, a complete documentary claim must validate"
    )
    # documentary is still NOT scholarship: no citation is required or invented
    assert "documentary" not in claims.SCHOLARLY_LINK_TYPES


def test_documentary_contract_still_enforced_per_claim_via_validator():
    claim = valid_documentary_claim()
    del claim["passage_refs"]
    problems = geniza.validate_documentary_claim(claim)
    assert any("passage_ref" in p for p in problems)
    claim = valid_documentary_claim()
    claim["rights_note"] = ""
    problems = geniza.validate_documentary_claim(claim)
    assert any("rights note" in p for p in problems)


# --- CLI wiring -------------------------------------------------------------

def test_cli_geniza_fetch_writes_the_store(monkeypatch, tmp_path):
    store = tmp_path / "data" / "geniza" / "pgp-documents.json"
    report = tmp_path / "data" / "geniza" / "pgp-report.md"

    def fake_fetch(cache_dir):
        return geniza.build_payload(read_rows(), fetched_at="2026-08-23T00:00:00Z")

    monkeypatch.setattr(cli.geniza_mod, "fetch_pgp_index", fake_fetch)
    exit_code = cli.main([
        "geniza-fetch",
        "--output", str(store),
    ])
    captured = exit_code
    assert captured == 0
    payload = json.loads(store.read_text(encoding="utf-8"))
    assert payload["total_documents"] == 10
    assert store.exists() and not report.exists()


def test_cli_geniza_report_reads_the_store(monkeypatch, tmp_path):
    store = tmp_path / "data" / "geniza" / "pgp-documents.json"
    report = tmp_path / "data" / "geniza" / "pgp-report.md"
    store.parent.mkdir(parents=True)
    payload = geniza.build_payload(read_rows(), fetched_at="2026-08-23T00:00:00Z")
    store.write_text(json.dumps(payload), encoding="utf-8")

    exit_code = cli.main(["geniza-report", "--input", str(store),
                          "--output", str(report)])
    assert exit_code == 0
    text = report.read_text(encoding="utf-8")
    assert "10" in text and "Maimonides" in text

def test_cli_geniza_build_compiles_the_real_family(monkeypatch, tmp_path):
    import json
    from pathlib import Path as P

    repo = P(__file__).resolve().parents[2]
    output = tmp_path / "documentary-pairings.json"
    monkeypatch.setattr(cli, "GENIZA_FAMILY_PATH", repo / "data" / "geniza" / "scribal-family.json")
    monkeypatch.setattr(cli, "SITE_DOCUMENTARY_PAIRINGS_PATH", output)
    # offline: the Sefaria cache may or may not hold these refs; either way
    # the command must succeed by trusting verified_live flags
    exit_code = cli.main(["geniza-build"])
    captured = exit_code
    assert exit_code == 0
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert [doc["pgpid"] for doc in payload["documents"]] == \
        [900, 11114, 11395, 15830, 32286, 40551]


def test_cli_geniza_build_fails_loudly_listing_all_problems(monkeypatch, tmp_path, capsys):
    import json
    from pathlib import Path as P

    broken = {
        "family": "broken", "world": "rambam",
        "editorial": {"decided_at": "x", "decided_by": "y", "ruling": "z", "assertions": {}},
        "documents": [
            {"pgpid": 1, "editorial_decision": "approved",
             "link_type": "contextual", "manifest_urls": [], "rights": {},
             "shelfmark": "", "library": [], "proposed_passage_ref": ""},
            {"pgpid": 2, "editorial_decision": "approved",
             "link_type": "documentary", "manifest_urls": ["not-a-url"],
             "rights": {}, "shelfmark": "s", "library": ["JTS"],
             "proposed_passage_ref": ""},
        ],
    }
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(broken), encoding="utf-8")
    monkeypatch.setattr(cli, "GENIZA_FAMILY_PATH", bad)
    monkeypatch.setattr(
        cli, "SITE_DOCUMENTARY_PAIRINGS_PATH", tmp_path / "out.json"
    )
    exit_code = cli.main(["geniza-build"])
    assert exit_code == 1
    err = capsys.readouterr().err
    assert "PGPID 1" in err and "PGPID 2" in err
    assert not (tmp_path / "out.json").exists()
