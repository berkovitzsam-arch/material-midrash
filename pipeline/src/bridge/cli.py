"""Bridge entry points.

    python -m bridge.cli seed --claim <claim_id>
    python -m bridge.cli contract
    python -m bridge.cli prospect --ref <passage>
    python -m bridge.cli report
"""

import argparse
import json
import sys
from pathlib import Path

from bridge import claims as claims_mod
from bridge import coverage as coverage_mod
from bridge import normalize
from bridge import prospect as prospect_mod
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
PROPOSALS_PATH = DATA_DIR / "proposals.json"
COVERAGE_PATH = DATA_DIR / "coverage.jsonl"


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


def prospect_ref(
    ref: str,
    passage_text: str,
    topics: list[str],
    cache_dir: Path,
    period_table: list,
    gazetteer=prospect_mod.GAZETTEER,
    search=prospect_mod.openalex.search,
    proposals_path: Path = PROPOSALS_PATH,
    coverage_path: Path = COVERAGE_PATH,
) -> list[dict]:
    """Path B for one passage: candidate works, plus a coverage line.

    A passage with no recognizable entities still records a zeroed run -
    its emptiness is coverage data, not an omission.
    """
    proposals = prospect_mod.propose(
        ref, passage_text, topics, cache_dir, period_table,
        gazetteer=gazetteer, search=search,
    )

    existing = []
    if Path(proposals_path).exists():
        existing = json.loads(
            Path(proposals_path).read_text(encoding="utf-8")
        )
    existing.extend(proposals)
    Path(proposals_path).write_text(
        json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    entities = proposals[0]["entities"] if proposals else []
    coverage_mod.record(coverage_path, {
        "ref": ref,
        "entities": len(entities),
        "candidates": len(proposals),
        "sources": {"openalex": len(proposals)},
        "promoted": 0,
    })
    return proposals


def report_text(coverage_path: Path = COVERAGE_PATH) -> str:
    summary = coverage_mod.summarize(Path(coverage_path))
    lines = [
        f"runs: {summary['runs']}  candidates: {summary['candidates']}  "
        f"promoted: {summary['promoted']}  "
        f"promotion rate: {summary['promotion_rate']:.1%}",
        coverage_mod.verdict(summary),
    ]
    return "\n".join(lines)


def cmd_prospect(args) -> int:
    from pipeline import sefaria

    period_table = periods.load(PERIODS_PATH)

    passage = sefaria.fetch_passage(args.ref, CACHE_DIR)
    related = sefaria.fetch_related_topics(args.ref, CACHE_DIR)

    proposals = prospect_ref(
        args.ref, passage.english, related, CACHE_DIR, period_table
    )
    print(f"{args.ref}: {len(proposals)} proposals -> {PROPOSALS_PATH}")
    return 0


def cmd_report(args) -> int:
    print(report_text(COVERAGE_PATH))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="bridge")
    sub = parser.add_subparsers(dest="command", required=True)

    seed_cmd = sub.add_parser("seed", help="find objects matching a claim")
    seed_cmd.add_argument("--claim", required=True)
    seed_cmd.set_defaults(func=cmd_seed)

    contract_cmd = sub.add_parser("contract", help="write the Atlas claims.json")
    contract_cmd.set_defaults(func=cmd_contract)

    prospect_cmd = sub.add_parser(
        "prospect", help="look for scholarship on a passage"
    )
    prospect_cmd.add_argument("--ref", required=True)
    prospect_cmd.set_defaults(func=cmd_prospect)

    report_cmd = sub.add_parser(
        "report", help="is Path B earning its keep?"
    )
    report_cmd.set_defaults(func=cmd_report)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
