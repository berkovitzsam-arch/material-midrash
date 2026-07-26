import json

from bridge import claims


def minimal(**overrides):
    base = {
        "claim_id": "sperber-rav-kahana-silver",
        "passage_refs": ["Bava Kamma 117a"],
        "assertion": "Silver vessels marked status in Sasanian court culture.",
        "citation_display": "Daniel Sperber, \"Silver as a Status-Symbol in "
                            "Sasanian Persia,\" Persica 5 (1970-71): 103-105.",
        "citation_url": "",
        "link_type": "contextual",
        "provenance": "manual",
        "notes": "",
    }
    base.update(overrides)
    return base


def write(tmp_path, payload):
    path = tmp_path / "claims_store.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_loads_claims(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal()]))
    assert len(loaded) == 1
    assert loaded[0].claim_id == "sperber-rav-kahana-silver"
    assert loaded[0].passage_refs == ("Bava Kamma 117a",)


def test_validate_accepts_a_good_claim(tmp_path):
    assert claims.validate(claims.load(write(tmp_path, [minimal()]))) == []


def test_scholarly_claim_without_citation_is_invalid(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal(citation_display="")]))
    problems = claims.validate(loaded)
    assert any("citation" in p for p in problems)


def test_parallel_claim_needs_no_citation(tmp_path):
    loaded = claims.load(
        write(tmp_path, [minimal(link_type="parallel", citation_display="")])
    )
    assert claims.validate(loaded) == []


def test_unknown_link_type_is_invalid(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal(link_type="probably")]))
    assert any("link_type" in p for p in claims.validate(loaded))


def test_claim_without_assertion_is_invalid(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal(assertion="  ")]))
    assert any("assertion" in p for p in claims.validate(loaded))


def test_duplicate_claim_ids_are_invalid(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal(), minimal()]))
    assert any("duplicate" in p for p in claims.validate(loaded))


def test_to_atlas_contract_keys_by_pairing_id(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal()]))
    contract = claims.to_atlas_contract(
        loaded, {"sperber-rav-kahana-silver": "menorah::met:1234"}
    )
    assert "menorah::met:1234" in contract
    entry = contract["menorah::met:1234"]
    assert entry["assertion"].startswith("Silver vessels")
    assert entry["citation_display"].startswith("Daniel Sperber")
    assert entry["citation_url"] == ""


def test_to_atlas_contract_skips_claims_with_no_pairing(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal()]))
    assert claims.to_atlas_contract(loaded, {}) == {}
