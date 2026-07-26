"""Pipeline entry points.

    python -m pipeline.cli ingest --source met
    python -m pipeline.cli candidates
    python -m pipeline.cli build
"""

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

from pipeline import candidates as candidates_mod
from pipeline import concepts as concepts_mod
from pipeline import db
from pipeline.candidates import Candidate
from pipeline.sources import aic, cleveland, europeana, met

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
DB_PATH = DATA_DIR / "objects.db"
CONCEPTS_PATH = DATA_DIR / "concepts.json"
CANDIDATES_PATH = DATA_DIR / "candidates.json"
APPROVALS_PATH = DATA_DIR / "approvals.json"
CLAIMS_PATH = DATA_DIR / "claims.json"
SITE_DATA_PATH = REPO_ROOT / "site" / "src" / "data" / "pairings.json"


def _ingest_met(conn) -> int:
    """Stream the 317 MB dump straight into SQLite without buffering it."""
    import io
    import urllib.request

    request = urllib.request.Request(
        met.MET_CSV_URL,
        headers={"User-Agent": "SefariaMuseums/0.1 (personal research project)"},
    )
    with urllib.request.urlopen(request) as response:
        handle = io.TextIOWrapper(response, encoding="utf-8-sig", newline="")
        return db.upsert_objects(conn, met.parse_csv(handle))


def cmd_ingest(args) -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = db.connect(DB_PATH)
    db.create_schema(conn)

    if args.source == "met":
        count = _ingest_met(conn)
    elif args.source == "cleveland":
        count = db.upsert_objects(conn, cleveland.fetch_all(CACHE_DIR))
    elif args.source == "aic":
        count = db.upsert_objects(conn, aic.fetch_all(CACHE_DIR))
    else:
        print(f"unknown source: {args.source}", file=sys.stderr)
        return 1

    print(f"ingested {count} objects from {args.source}")
    return 0


def candidates_payload(
    items: list[Candidate],
    concepts_by_slug: dict[str, concepts_mod.Concept],
) -> list[dict]:
    """Shape candidates for the review page."""
    payload = []
    for item in items:
        concept = concepts_by_slug[item.concept_slug]
        payload.append({
            "id": f"{item.concept_slug}::{item.object.key}",
            "score": item.score,
            "reasons": list(item.reasons),
            "concept": {
                "slug": concept.slug,
                "display_en": concept.display_en,
                "display_he": concept.display_he,
                "refs": list(concept.refs),
            },
            "object": {
                "source": item.object.source,
                "source_id": item.object.source_id,
                "title": item.object.title,
                "date_display": item.object.date_display,
                "culture": item.object.culture,
                "classification": item.object.classification,
                "medium": item.object.medium,
                "rights": item.object.rights,
                "image_url": item.object.image_url,
                "page_url": item.object.page_url,
            },
        })
    return payload


def hydrate(
    items: list[Candidate],
    cache_dir: Path,
    fetch_image=met.fetch_image,
) -> list[Candidate]:
    """Fill in Met image URLs, dropping objects that no longer qualify.

    Runs after scoring so we only spend requests on objects that matched. This
    is also the spec's re-verification against the two-year-stale dump: an
    object that lost public-domain status gets no URL and is dropped here.
    """
    hydrated: list[Candidate] = []
    for item in items:
        obj = item.object
        if obj.source not in candidates_mod.HYDRATABLE_SOURCES or obj.image_url:
            hydrated.append(item)
            continue

        image_url = fetch_image(obj.source_id, cache_dir)
        if not image_url:
            continue

        hydrated.append(Candidate(
            item.concept_slug,
            replace(obj, image_url=image_url),
            item.score,
            item.reasons,
        ))
    return hydrated


def cmd_candidates(args) -> int:
    spine = concepts_mod.load(CONCEPTS_PATH)
    problems = concepts_mod.validate(spine)
    if problems:
        for problem in problems:
            print(f"concepts.json: {problem}", file=sys.stderr)
        return 1

    conn = db.connect(DB_PATH)
    db.create_schema(conn)

    all_candidates: list[Candidate] = []
    for concept in spine:
        extra = europeana.search(
            list(concept.labels_en) + list(concept.labels_eu),
            CACHE_DIR,
        )
        found = candidates_mod.generate(conn, concept, extra_objects=extra)
        print(f"  {concept.slug}: {len(found)} candidates", file=sys.stderr)
        all_candidates.extend(found)

    all_candidates = hydrate(all_candidates, CACHE_DIR)
    payload = candidates_payload(all_candidates, {c.slug: c for c in spine})
    CANDIDATES_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"wrote {len(payload)} candidates to {CANDIDATES_PATH}")
    return 0


def cmd_build(args) -> int:
    from pipeline import build as build_mod
    from pipeline import sefaria

    spine = concepts_mod.load(CONCEPTS_PATH)
    candidate_entries = json.loads(CANDIDATES_PATH.read_text(encoding="utf-8"))
    approvals = json.loads(APPROVALS_PATH.read_text(encoding="utf-8"))
    claims = json.loads(CLAIMS_PATH.read_text(encoding="utf-8"))

    passages = {}
    for concept in spine:
        for ref in concept.refs:
            if ref not in passages:
                passages[ref] = sefaria.fetch_passage(ref, CACHE_DIR)

    portion_name, _portion_ref = sefaria.current_parashah(CACHE_DIR)
    payload = build_mod.build_payload(
        candidate_entries, approvals, spine, passages,
        claims=claims, current_portion=portion_name,
    )
    SITE_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    SITE_DATA_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(
        f"wrote {len(payload['concepts'])} concepts "
        f"across {len(payload['portions'])} portions to {SITE_DATA_PATH}"
    )
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest", help="load a museum source into SQLite")
    ingest.add_argument("--source", required=True, choices=["met", "cleveland", "aic"])
    ingest.set_defaults(func=cmd_ingest)

    cand = sub.add_parser("candidates", help="generate candidate pairings for review")
    cand.set_defaults(func=cmd_candidates)

    build_cmd = sub.add_parser("build", help="compile approvals into site JSON")
    build_cmd.set_defaults(func=cmd_build)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
