from pathlib import Path

from bridge import cli as bridge_cli
from bridge.claims import Claim
from bridge.vocab import periods
from pipeline import db
from pipeline.models import MuseumObject

REPO_PERIODS = Path(__file__).parents[2] / "data" / "periods.json"


def claim(**overrides):
    base = dict(
        claim_id="sperber-rav-kahana-silver",
        passage_refs=("Bava Kamma 117a",),
        assertion="Silver vessels marked status in Sasanian court culture.",
        citation_display="Daniel Sperber, Persica 5 (1970-71): 103-105.",
        citation_url="",
        link_type="contextual",
        provenance="manual",
        notes="",
    )
    base.update(overrides)
    return Claim(**base)


def seeded_db():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        MuseumObject(
            source="met", source_id="1", title="Silver bowl",
            culture="Sasanian", medium="Silver", classification="Vessels",
            rights="https://creativecommons.org/publicdomain/zero/1.0/",
            image_url="https://example.test/a.jpg",
            page_url="https://example.test/a",
            start_year=300, end_year=400,
        ),
        MuseumObject(
            source="met", source_id="2", title="Roman bronze lamp",
            culture="Roman", medium="Bronze", classification="Lamps",
            rights="https://creativecommons.org/publicdomain/zero/1.0/",
            image_url="https://example.test/b.jpg",
            page_url="https://example.test/b",
            start_year=100, end_year=200,
        ),
    ])
    return conn


def no_lookup(term, cache_dir, **kwargs):
    return []


def test_seed_finds_objects_matching_the_claims_facets():
    objects = bridge_cli.seed(
        claim(), Path("/tmp/unused"), seeded_db(),
        periods.load(REPO_PERIODS), lookup=no_lookup,
    )
    assert [o.source_id for o in objects] == ["1"]


def test_seed_returns_nothing_when_the_assertion_normalizes_to_nothing():
    objects = bridge_cli.seed(
        claim(assertion="A general remark about interpretation."),
        Path("/tmp/unused"), seeded_db(),
        periods.load(REPO_PERIODS), lookup=no_lookup,
    )
    assert objects == []


def test_pairing_id_is_claim_id_plus_object_key():
    assert bridge_cli.pairing_id(
        claim(),
        MuseumObject(source="met", source_id="1", title="Silver bowl"),
    ) == "sperber-rav-kahana-silver::met:1"
