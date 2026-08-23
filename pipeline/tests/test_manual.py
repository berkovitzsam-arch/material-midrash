import json

import pytest

from pipeline import cli, db, rights
from pipeline.sources import manual


VALID_ROW = {
    "source": "humboldt",
    "source_id": "17722",
    "title": "Irak, unbekanntes Siegel",
    "object_name": "Lehmziegel m. Siegel",
    "material": "fired clay",
    "classification": "Architecture",
    "culture": "",
    "date_display": "",
    "start_year": None,
    "end_year": None,
    "dimensions": "",
    "geography_type": "production place",
    "city": "",
    "country": "Iraq",
    "region": "",
    "subregion": "",
    "locale": "",
    "locus": "",
    "rights_tier": "attribution",
    "license": "CC BY-SA 4.0",
    "credit_line": "Mediathek des Instituts für Kunst- und Bildgeschichte der Humboldt-Universität zu Berlin",
    "image_url": "https://rs.cms.hu-berlin.de/ikb_mediathek/pages/download.php?ref=17722",
    "page_url": "https://rs.cms.hu-berlin.de/ikb_mediathek/pages/view.php?ref=17722",
    "notes": "facts from Europeana record 626/item_ZSXKEIOQRC4TNCGSSEYZ3R7ENRJ5QQU2",
}


def jsonl(*rows) -> str:
    return "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n"


def parse(rows):
    return manual.parse_jsonl(jsonl(*rows))


def test_valid_row_round_trips_through_db(tmp_path):
    [obj] = parse([VALID_ROW])
    assert obj.source == "humboldt"
    assert obj.source_id == "17722"
    assert obj.medium == "fired clay"
    assert obj.rights == rights.CC_BY_SA
    assert rights.tier(obj.rights) == rights.ATTRIBUTION

    conn = db.connect(tmp_path / "objects.db")
    db.create_schema(conn)
    assert db.upsert_objects(conn, [obj]) == 1
    row = conn.execute(
        "SELECT * FROM objects WHERE source='humboldt' AND source_id='17722'"
    ).fetchone()
    assert row["title"] == "Irak, unbekanntes Siegel"
    assert row["object_name"] == "Lehmziegel m. Siegel"
    assert row["medium"] == "fired clay"
    assert row["classification"] == "Architecture"
    assert row["geography_type"] == "production place"
    assert row["country"] == "Iraq"
    assert row["rights"] == rights.CC_BY_SA
    assert row["credit_line"] == VALID_ROW["credit_line"]
    assert row["image_url"] == VALID_ROW["image_url"]
    assert row["page_url"] == VALID_ROW["page_url"]
    assert row["notes"].startswith("facts from Europeana record")
    assert row["start_year"] is None and row["end_year"] is None


def test_public_domain_row_needs_a_recognized_license():
    with pytest.raises(manual.ManualManifestError) as excinfo:
        parse([{**VALID_ROW, "rights_tier": "public-domain", "license": ""}])
    assert any("license" in problem.lower() for problem in excinfo.value.problems)


def test_research_only_row_without_license_is_kept():
    [obj] = parse([{
        **VALID_ROW,
        "rights_tier": "research-only",
        "license": "",
        "image_url": "",
        "credit_line": "",
    }])
    assert rights.tier(obj.rights) == rights.RESEARCH_ONLY


def test_missing_required_fields_lists_every_problem():
    row = {k: v for k, v in VALID_ROW.items()
           if k not in {"source", "source_id", "title", "rights_tier"}}
    with pytest.raises(manual.ManualManifestError) as excinfo:
        parse([row])
    problems = excinfo.value.problems
    assert len(problems) >= 4
    assert any("source" in p for p in problems)
    assert any("source_id" in p for p in problems)
    assert any("title" in p for p in problems)
    assert any("rights_tier" in p for p in problems)


def test_unknown_rights_tier_rejected():
    with pytest.raises(manual.ManualManifestError) as excinfo:
        parse([{**VALID_ROW, "rights_tier": "fair use"}])
    assert any("fair use" in p for p in excinfo.value.problems)


def test_attribution_requires_credit_line_and_page_url():
    with pytest.raises(manual.ManualManifestError) as excinfo:
        parse([{**VALID_ROW, "credit_line": "", "page_url": ""}])
    assert len(excinfo.value.problems) == 2


def test_noncommercial_requires_credit_line_and_page_url():
    with pytest.raises(manual.ManualManifestError):
        parse([{**VALID_ROW, "rights_tier": "noncommercial", "credit_line": ""}])
    with pytest.raises(manual.ManualManifestError):
        parse([{**VALID_ROW, "rights_tier": "noncommercial", "page_url": ""}])


def test_image_url_without_rights_evidence_rejected():
    with pytest.raises(manual.ManualManifestError) as excinfo:
        parse([{**VALID_ROW, "rights_tier": "research-only", "license": ""}])
    assert any("image" in p.lower() for p in excinfo.value.problems)


def test_license_contradicting_declared_tier_rejected():
    with pytest.raises(manual.ManualManifestError) as excinfo:
        parse([{**VALID_ROW, "rights_tier": "noncommercial"}])
    assert any("noncommercial" in p and "BY-SA" in p.replace("-", "-")
               for p in excinfo.value.problems)


def test_bad_source_slug_rejected():
    with pytest.raises(manual.ManualManifestError):
        parse([{**VALID_ROW, "source": "Humboldt Universität!"}])


def test_unknown_field_rejected_as_probable_typo():
    with pytest.raises(manual.ManualManifestError) as excinfo:
        parse([{**VALID_ROW, "credit_lin": "oops"}])
    assert any("credit_lin" in p for p in excinfo.value.problems)


def test_malformed_json_line_reported_with_line_number():
    payload = json.dumps(VALID_ROW) + "\n{not json}\n"
    with pytest.raises(manual.ManualManifestError) as excinfo:
        manual.parse_jsonl(payload)
    assert any("line 2" in p for p in excinfo.value.problems)


def test_duplicate_key_within_file_rejected():
    with pytest.raises(manual.ManualManifestError) as excinfo:
        parse([VALID_ROW, {**VALID_ROW, "title": "again"}])
    assert any("duplicate" in p.lower() for p in excinfo.value.problems)


def test_years_must_be_plausible_pairs():
    with pytest.raises(manual.ManualManifestError):
        parse([{**VALID_ROW, "start_year": 500}])
    with pytest.raises(manual.ManualManifestError):
        parse([{**VALID_ROW, "start_year": 600, "end_year": 500}])


def test_double_ingest_is_idempotent(tmp_path):
    conn = db.connect(tmp_path / "objects.db")
    db.create_schema(conn)
    objs = parse([VALID_ROW])
    assert db.upsert_objects(conn, objs) == 1
    updated = parse([{**VALID_ROW, "dimensions": "35 x 24 cm"}])
    assert db.upsert_objects(conn, updated) == 1
    rows = conn.execute(
        "SELECT * FROM objects WHERE source='humboldt'"
    ).fetchall()
    assert len(rows) == 1
    assert rows[0]["dimensions"] == "35 x 24 cm"


def test_cli_ingest_manual_wires_the_module(monkeypatch, tmp_path):
    input_path = tmp_path / "brick.jsonl"
    input_path.write_text(jsonl(VALID_ROW), encoding="utf-8")
    monkeypatch.setattr(cli, "DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(cli, "DB_PATH", tmp_path / "data" / "objects.db")

    assert cli.main(["ingest", "--source", "manual", "--input", str(input_path)]) == 0

    conn = db.connect(cli.DB_PATH)
    db.create_schema(conn)
    rows = conn.execute("SELECT * FROM objects WHERE source='humboldt'").fetchall()
    assert len(rows) == 1
    assert rows[0]["country"] == "Iraq"


def test_cli_ingest_manual_fails_loudly_on_invalid_rows(monkeypatch, tmp_path, capsys):
    bad = {k: v for k, v in VALID_ROW.items() if k != "rights_tier"}
    input_path = tmp_path / "bad.jsonl"
    input_path.write_text(jsonl(bad), encoding="utf-8")
    monkeypatch.setattr(cli, "DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(cli, "DB_PATH", tmp_path / "data" / "objects.db")

    assert cli.main(["ingest", "--source", "manual", "--input", str(input_path)]) == 1
    err = capsys.readouterr().err
    assert "rights_tier" in err
