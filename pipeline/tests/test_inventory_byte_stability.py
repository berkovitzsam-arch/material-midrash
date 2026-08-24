"""The Bavli's stored inventory artifacts must survive place-scope refactors.

The stored inventories and review artifacts use the scope labels the pipeline
emitted when they were generated; any refactor of ``assess_place`` must
regenerate them byte for byte (with the documented offline-regen exceptions
carried forward) or it is a defect. See AI Handoff Gotchas: offline regen
cannot re-run the live gates, so met:322960's rights exclusion and
met:327528's refresh-failure flag must be carried forward explicitly.
"""

import json
from pathlib import Path

import pytest

from pipeline import db, world_inventory, worlds

REPO = Path(__file__).resolve().parents[2]
WORLD_PATH = REPO / "data" / "worlds" / "babylonian-talmud.json"
INVENTORY_PATH = REPO / "data" / "worlds" / "babylonian-talmud-inventory.json"
REPORT_PATH = REPO / "data" / "worlds" / "babylonian-talmud-inventory-report.md"
DB_PATH = REPO / "data" / "objects.db"

RIGHTS_REMOVED = ("met:322960",)
REFRESH_FAILURES = ("met:327528",)


def _regenerate() -> tuple[bytes, str, dict]:
    world = worlds.load(WORLD_PATH)
    conn = db.connect(DB_PATH)
    db.create_schema(conn)
    objects = db.search_historical_inventory(
        conn,
        culture_terms=world.culture_terms,
        start_year=world.start_year,
        end_year=world.end_year,
    )
    objects = [o for o in objects if o.key not in RIGHTS_REMOVED]
    return world, objects


@pytest.mark.skipif(
    not (DB_PATH.exists() and INVENTORY_PATH.exists()),
    reason="requires the local objects.db and stored inventory artifact",
)
def test_bavli_offline_regen_is_byte_identical():
    """Bavli outputs are pinned: same groups, same place data, same bytes."""
    world, objects = _regenerate()
    stored_json = INVENTORY_PATH.read_bytes()
    stored_report = REPORT_PATH.read_text(encoding="utf-8")
    stored_generated_at = json.loads(stored_json.decode("utf-8"))["generated_at"]

    payload = world_inventory.build_payload(
        world,
        objects,
        generated_at=stored_generated_at,
        refresh_failures=REFRESH_FAILURES,
        rights_removed=RIGHTS_REMOVED,
    )
    regenerated_json = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
    assert regenerated_json == stored_json, (
        "offline regen diverged from the stored Bavli inventory; if the change "
        "is intentional, archive the old artifact first and update this pin"
    )
    assert world_inventory.render_report(payload) == stored_report
