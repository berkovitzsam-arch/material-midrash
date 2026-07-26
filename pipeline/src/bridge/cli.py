"""Bridge entry points.

    python -m bridge.cli seed --claim <claim_id>
    python -m bridge.cli contract
"""

import argparse
import json
import sys
from pathlib import Path

from bridge import claims as claims_mod
from bridge import normalize
from bridge.claims import Claim
from bridge.vocab import getty, periods
from pipeline import db
from pipeline.models import MuseumObject

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
DB_PATH = DATA_DIR / "objects.db"
PERIODS_PATH = DATA_DIR / "periods.json"
CLAIM_STORE_PATH = DATA_DIR / "claim_store.json"
PAIRINGS_PATH = DATA_DIR / "claim_pairings.json"
ATLAS_CONTRACT_PATH = DATA_DIR / "claims.json"


def pairing_id(claim: Claim, obj: MuseumObject) -> str:
    return f"{claim.claim_id}::{obj.key}"


def seed(
    claim: Claim,
    cache_dir: Path,
    conn,
    period_table: list,
    lookup=getty.lookup,
    limit: int = 20,
) -> list[MuseumObject]:
    """Objects whose facets match the claim's assertion.

    Returns nothing when the assertion normalizes to nothing - a claim the
    machine cannot reduce to facets must not match the whole collection.
    """
    facets = normalize.from_assertion(
        claim.assertion, cache_dir, period_table, lookup=lookup
    )
    if facets.is_empty():
        return []
    return db.search_facets(conn, facets, limit=limit)


def cmd_seed(args) -> int:
    store = claims_mod.load(CLAIM_STORE_PATH)
    problems = claims_mod.validate(store)
    if problems:
        for problem in problems:
            print(f"claim_store.json: {problem}", file=sys.stderr)
        return 1

    matching = [c for c in store if c.claim_id == args.claim]
    if not matching:
        print(f"no claim with id {args.claim}", file=sys.stderr)
        return 1

    claim = matching[0]
    conn = db.connect(DB_PATH)
    db.create_schema(conn)
    period_table = periods.load(PERIODS_PATH)

    facets = normalize.from_assertion(claim.assertion, CACHE_DIR, period_table)
    print(f"facets: materials={facets.materials} types={facets.object_types} "
          f"cultures={facets.cultures} years={facets.start_year}..{facets.end_year}")

    objects = seed(claim, CACHE_DIR, conn, period_table)
    if not objects:
        print(f"{claim.claim_id}: no objects matched. "
              "Widen the assertion's vocabulary or check the ingest.")
        return 0

    print(f"\n{claim.claim_id}: {len(objects)} candidate objects")
    for obj in objects:
        print(f"  {pairing_id(claim, obj)}\n"
              f"    {obj.title} — {obj.culture}, {obj.date_display}, {obj.medium}")
    return 0


def cmd_contract(args) -> int:
    store = claims_mod.load(CLAIM_STORE_PATH)
    problems = claims_mod.validate(store)
    if problems:
        for problem in problems:
            print(f"claim_store.json: {problem}", file=sys.stderr)
        return 1

    pairings = json.loads(PAIRINGS_PATH.read_text(encoding="utf-8"))
    contract = claims_mod.to_atlas_contract(store, pairings)
    ATLAS_CONTRACT_PATH.write_text(
        json.dumps(contract, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"wrote {len(contract)} claims to {ATLAS_CONTRACT_PATH}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="bridge")
    sub = parser.add_subparsers(dest="command", required=True)

    seed_cmd = sub.add_parser("seed", help="find objects matching a claim")
    seed_cmd.add_argument("--claim", required=True)
    seed_cmd.set_defaults(func=cmd_seed)

    contract_cmd = sub.add_parser("contract", help="write the Atlas claims.json")
    contract_cmd.set_defaults(func=cmd_contract)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
