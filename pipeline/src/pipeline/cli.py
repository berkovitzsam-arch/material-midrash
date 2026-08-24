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
from pipeline import geniza as geniza_mod
from pipeline.candidates import Candidate
from pipeline.sources import aic, british_museum, cleveland, europeana, manual, met
from pipeline import registrar as registrar_mod
from pipeline import world_build
from pipeline import world_discovery
from pipeline import world_inventory
from pipeline import worlds as worlds_mod

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
DB_PATH = DATA_DIR / "objects.db"
CONCEPTS_PATH = DATA_DIR / "concepts.json"
CANDIDATES_PATH = DATA_DIR / "candidates.json"
APPROVALS_PATH = DATA_DIR / "approvals.json"
CLAIMS_PATH = DATA_DIR / "claims.json"
SITE_DATA_PATH = REPO_ROOT / "site" / "src" / "data" / "pairings.json"
SITE_WORLD_PILOTS_PATH = REPO_ROOT / "site" / "src" / "data" / "world-pilots.json"
SITE_WORLD_PAIRINGS_PATH = REPO_ROOT / "site" / "src" / "data" / "world-pairings.json"
WORLDS_DIR = DATA_DIR / "worlds"
GENIZA_DIR = DATA_DIR / "geniza"
GENIZA_STORE_PATH = GENIZA_DIR / "pgp-documents.json"
GENIZA_REPORT_PATH = GENIZA_DIR / "pgp-report.md"
GENIZA_FAMILY_PATH = GENIZA_DIR / "scribal-family.json"
SITE_DOCUMENTARY_PAIRINGS_PATH = (
    REPO_ROOT / "site" / "src" / "data" / "documentary-pairings.json"
)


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
    elif args.source == "british-museum":
        if not args.input:
            print(
                "british-museum ingest requires --input PATH to a collection CSV export",
                file=sys.stderr,
            )
            return 2
        input_path = Path(args.input)
        with input_path.open(encoding="utf-8-sig", newline="") as handle:
            count = db.upsert_objects(conn, british_museum.parse_csv(handle))
    elif args.source == "manual":
        if not args.input:
            print(
                "manual ingest requires --input PATH to a reviewed JSONL manifest",
                file=sys.stderr,
            )
            return 2
        try:
            records = manual.parse_jsonl(Path(args.input))
        except manual.ManualManifestError as exc:
            print(f"manual manifest rejected; {exc}", file=sys.stderr)
            return 1
        count = db.upsert_objects(conn, records)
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
                "credit_line": item.object.credit_line,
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
        publication_mode=args.publication_mode,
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


def _load_reviewed(world_slug: str) -> tuple[frozenset, frozenset]:
    """Object keys and (object, ref, lexeme) triples that carry a review verdict.

    Discovery re-runs have destroyed adjudicated work on every iteration of this
    project. Reading the review artifact back in makes those pairings sticky:
    they still count toward the fan-out cap, but a higher-scoring newcomer can
    no longer decide which of them to discard.
    """
    path = WORLDS_DIR / f"{world_slug}-review.json"
    if not path.exists():
        return frozenset(), frozenset()
    try:
        review = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return frozenset(), frozenset()
    decisions = [
        decision for decision in review.get("decisions", [])
        if decision.get("decision") in {"shortlist", "hold"}
    ]
    keys = frozenset(d["object_key"] for d in decisions if d.get("object_key"))
    triples = frozenset(
        (d["object_key"], d["text_ref"], d["lexeme"])
        for d in decisions
        if d.get("object_key") and d.get("text_ref") and d.get("lexeme")
    )
    return keys, triples


def cmd_world_discover(args) -> int:
    """Run a world's discovery queue.

    Known side effect (documented, deliberate): a run rewrites
    site/src/data/world-pilots.json for the world it processes. Do not treat
    that file as review output; the review JSON is the record of record.
    """
    world_path = Path(args.world)
    if not world_path.is_absolute():
        world_path = REPO_ROOT / world_path
    world = worlds_mod.load(world_path)
    problems = worlds_mod.validate(world)
    if problems:
        for problem in problems:
            print(f"{world_path}: {problem}", file=sys.stderr)
        return 1

    reviewed_keys, reviewed_pairings = _load_reviewed(world.slug)
    if reviewed_keys:
        print(
            f"  protecting {len(reviewed_pairings)} adjudicated pairings across "
            f"{len(reviewed_keys)} objects from the fan-out cap",
            file=sys.stderr,
        )

    conn = db.connect(DB_PATH)
    db.create_schema(conn)
    family_runs = []
    for family in world.families:
        harvested = world_discovery.harvest_family(
            conn, world, family, limit=max(args.objects_per_family * 2, 8),
            reviewed_keys=reviewed_keys,
        )
        hydrated = world_discovery.hydrate_catalog(harvested, CACHE_DIR)
        objects = world_discovery.select_diverse(
            hydrated, args.objects_per_family, reviewed_keys=reviewed_keys
        )
        lexeme_results = world_discovery.search_family(
            family,
            world,
            CACHE_DIR,
            hits_per_lexeme=args.hits_per_lexeme,
        )
        pairings = world_discovery.pair_family(
            family, objects, lexeme_results, reviewed=reviewed_pairings
        )
        family_runs.append((family, objects, lexeme_results, pairings))
        print(
            f"  {family.slug}: {len(objects)} objects, "
            f"{sum(len(result.hits) for result in lexeme_results)} text samples, "
            f"{len(pairings)} candidates",
            file=sys.stderr,
        )

    payload = world_discovery.build_payload(world, family_runs)
    WORLDS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = WORLDS_DIR / f"{world.slug}-pilot.json"
    report_path = WORLDS_DIR / f"{world.slug}-report.md"
    json_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    report_path.write_text(
        world_discovery.render_report(payload), encoding="utf-8"
    )
    if SITE_WORLD_PILOTS_PATH.exists():
        pilot_summaries = json.loads(
            SITE_WORLD_PILOTS_PATH.read_text(encoding="utf-8")
        )
    else:
        pilot_summaries = {}
    pilot_summaries[world.slug] = world_discovery.pilot_summary(payload)
    SITE_WORLD_PILOTS_PATH.write_text(
        json.dumps(pilot_summaries, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(
        f"wrote {payload['stats']['pairing_candidates']} unreviewed candidates "
        f"to {json_path} and {report_path}; updated site pilot status"
    )
    return 0


def cmd_world_build(args) -> int:
    """Compile approved editorial decisions into the site's world-pairings data."""
    from pipeline import sefaria

    world_slug = Path(args.world).stem
    review_path = WORLDS_DIR / f"{world_slug}-review.json"
    inventory_path = WORLDS_DIR / f"{world_slug}-inventory.json"

    review = json.loads(review_path.read_text(encoding="utf-8"))
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))

    refs = world_build.required_refs(review)
    passages = world_build.fetch_passages(
        refs, CACHE_DIR, offline=args.offline,
    )

    payload = world_build.compile_payload(
        review,
        world_build.load_object_index(inventory),
        passages,
        publication_mode=args.publication_mode,
    )
    SITE_WORLD_PAIRINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    if SITE_WORLD_PAIRINGS_PATH.exists():
        site_data = json.loads(SITE_WORLD_PAIRINGS_PATH.read_text(encoding="utf-8"))
    else:
        site_data = {}
    site_data[world_slug] = payload
    SITE_WORLD_PAIRINGS_PATH.write_text(
        json.dumps(site_data, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(
        f"wrote {len(payload['pairings'])} approved pairings "
        f"({payload['decided_at']}) to {SITE_WORLD_PAIRINGS_PATH}"
    )
    return 0


def cmd_world_inventory(args) -> int:
    """Build a museum-complete census before any corpus-term search."""
    world_path = Path(args.world)
    if not world_path.is_absolute():
        world_path = REPO_ROOT / world_path
    world = worlds_mod.load(world_path)
    problems = worlds_mod.validate(world)
    if problems:
        for problem in problems:
            print(f"{world_path}: {problem}", file=sys.stderr)
        return 1

    conn = db.connect(DB_PATH)
    db.create_schema(conn)
    objects = db.search_historical_inventory(
        conn,
        culture_terms=world.culture_terms,
        start_year=world.start_year,
        end_year=world.end_year,
        limit=args.limit,
    )
    print(
        f"harvested {len(objects)} date-and-culture-qualified records",
        file=sys.stderr,
    )
    failures: tuple[str, ...] = ()
    removed: tuple[str, ...] = ()
    if not args.offline:
        result = world_inventory.enrich_inventory(objects, CACHE_DIR)
        objects = list(result.objects)
        failures = result.failed_keys
        removed = result.removed_keys
        if result.refreshed:
            db.upsert_objects(conn, result.refreshed)
        print(
            f"live-refreshed {len(result.refreshed)} records; "
            f"{len(failures)} failed; {len(removed)} no longer rights-eligible",
            file=sys.stderr,
        )

    payload = world_inventory.build_payload(
        world,
        objects,
        refresh_failures=failures,
        rights_removed=removed,
    )
    WORLDS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = WORLDS_DIR / f"{world.slug}-inventory.json"
    report_path = WORLDS_DIR / f"{world.slug}-inventory-report.md"
    json_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    report_path.write_text(
        world_inventory.render_report(payload), encoding="utf-8"
    )
    print(
        f"wrote {payload['stats']['catalog_groups']} catalog groups to "
        f"{json_path} and {report_path}"
    )
    return 0


def cmd_geniza_fetch(args) -> int:
    """Download/normalize the PGP snapshot into data/geniza/pgp-documents.json."""
    output_path = Path(args.output) if args.output else GENIZA_STORE_PATH
    payload = geniza_mod.fetch_pgp_index(CACHE_DIR)
    payload, mode = geniza_mod.commit_decision(payload)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(
        f"wrote {payload['total_documents']} documents "
        f"({payload['maimonides_document_count']} mentioning Maimonides, "
        f"{mode}) to {output_path}"
    )
    return 0


def cmd_geniza_report(args) -> int:
    """Write/print the PGP store summary; reads the store written by geniza-fetch."""
    input_path = Path(args.input) if args.input else GENIZA_STORE_PATH
    if not input_path.exists():
        print(
            f"no Geniza store at {input_path}; run `pipeline geniza-fetch` first",
            file=sys.stderr,
        )
        return 1
    output_path = Path(args.output) if args.output else GENIZA_REPORT_PATH
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    report = geniza_mod.render_report(payload)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    print(report, end="")
    return 0


def cmd_geniza_build(args) -> int:
    """Compile approved documentary documents into site data. Never invents.

    Passage refs are verified offline: first against the Sefaria disk cache,
    then — only if every ref misses the cache — by trusting the family
    artifact's recorded verified_live flags, which the output states
    explicitly. Any gate failure aborts the write and lists ALL problems.
    """
    from pipeline import documentary_build, world_build

    input_path = Path(args.input) if args.input else GENIZA_FAMILY_PATH
    if not input_path.exists():
        print(
            f"no Geniza family artifact at {input_path}",
            file=sys.stderr,
        )
        return 1
    family = documentary_build.load_family(input_path)

    refs = sorted({
        doc["proposed_passage_ref"]
        for doc in family.get("documents", [])
        if doc.get("editorial_decision") == "approved"
           and doc.get("proposed_passage_ref")
    })
    passages = None
    try:
        passages = world_build.fetch_passages(refs, CACHE_DIR, offline=True)
    except world_build.OfflineCacheMissError:
        print(
            "passage refs not in the Sefaria cache; trusting the artifact's "
            "verified_live flags (recorded in the output)",
            file=sys.stderr,
        )

    try:
        payload = documentary_build.compile_payload(
            family,
            passages_by_ref=passages,
            publication_mode=args.publication_mode,
        )
    except documentary_build.DocumentaryBuildError as exc:
        print(f"geniza-build refused to compile:\n{exc}", file=sys.stderr)
        return 1

    SITE_DOCUMENTARY_PAIRINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    SITE_DOCUMENTARY_PAIRINGS_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(
        f"wrote {len(payload['documents'])} documentary documents "
        f"({payload['decided_at']}) to {SITE_DOCUMENTARY_PAIRINGS_PATH}"
    )
    return 0


def cmd_verify_links(args) -> int:
    """Check every external URL the project publishes; write the health report."""
    root = Path(args.repo_root).resolve()
    output = Path(args.output)
    report, exit_code = registrar_mod.run_audit(
        root,
        delay=args.delay_ms / 1000.0,
        timeout=args.timeout,
        output=output,
    )
    print(f"\nreport written to {output}")
    return exit_code


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest", help="load a museum source into SQLite")
    ingest.add_argument(
        "--source", required=True,
        choices=["met", "cleveland", "aic", "british-museum", "manual"],
    )
    ingest.add_argument(
        "--input",
        help="source export file; required for british-museum and manual",
    )
    ingest.set_defaults(func=cmd_ingest)

    cand = sub.add_parser("candidates", help="generate candidate pairings for review")
    cand.set_defaults(func=cmd_candidates)

    build_cmd = sub.add_parser("build", help="compile approvals into site JSON")
    build_cmd.add_argument(
        "--publication-mode",
        choices=["public-domain-only", "commercial", "noncommercial"],
        default="noncommercial",
        help="rights ceiling enforced for every approved image",
    )
    build_cmd.set_defaults(func=cmd_build)

    world_cmd = sub.add_parser(
        "world-discover",
        help="run object-first discovery for a bounded historical world",
    )
    world_cmd.add_argument(
        "--world",
        default="data/worlds/babylonian-talmud.json",
        help="world configuration path, relative to the repository root",
    )
    world_cmd.add_argument("--objects-per-family", type=int, default=6)
    world_cmd.add_argument("--hits-per-lexeme", type=int, default=5)
    world_cmd.set_defaults(func=cmd_world_discover)

    inventory_cmd = sub.add_parser(
        "world-inventory",
        help="harvest and classify a whole historical museum perimeter",
    )
    inventory_cmd.add_argument(
        "--world",
        default="data/worlds/babylonian-talmud.json",
        help="world configuration path, relative to the repository root",
    )
    inventory_cmd.add_argument("--limit", type=int, default=10_000)
    inventory_cmd.add_argument(
        "--offline",
        action="store_true",
        help="use local database metadata without live source refresh",
    )
    inventory_cmd.set_defaults(func=cmd_world_inventory)

    world_build_cmd = sub.add_parser(
        "world-build",
        help="compile editorially approved world pairings into site data",
    )
    world_build_cmd.add_argument(
        "--world",
        default="data/worlds/babylonian-talmud.json",
        help="world configuration path; the slug selects its review and inventory artifacts",
    )
    world_build_cmd.add_argument(
        "--publication-mode",
        choices=["public-domain-only", "commercial", "noncommercial"],
        default="noncommercial",
        help="rights ceiling enforced for every approved image",
    )
    world_build_cmd.add_argument(
        "--offline",
        action="store_true",
        help="serve passages only from the disk cache; never touch the network",
    )
    world_build_cmd.set_defaults(func=cmd_world_build)

    geniza_fetch_cmd = sub.add_parser(
        "geniza-fetch",
        help="download and normalize the Princeton Geniza Project document index",
    )
    geniza_fetch_cmd.add_argument(
        "--output",
        help="store path (default data/geniza/pgp-documents.json)",
    )
    geniza_fetch_cmd.set_defaults(func=cmd_geniza_fetch)

    geniza_report_cmd = sub.add_parser(
        "geniza-report",
        help="summarize the PGP document store as markdown",
    )
    geniza_report_cmd.add_argument(
        "--input",
        help="store path (default data/geniza/pgp-documents.json)",
    )
    geniza_report_cmd.add_argument(
        "--output",
        help="report path (default data/geniza/pgp-report.md)",
    )
    geniza_report_cmd.set_defaults(func=cmd_geniza_report)

    geniza_build_cmd = sub.add_parser(
        "geniza-build",
        help="compile editorially approved documentary documents into site data",
    )
    geniza_build_cmd.add_argument(
        "--input",
        help="family artifact path (default data/geniza/scribal-family.json)",
    )
    geniza_build_cmd.add_argument(
        "--publication-mode",
        choices=["public-domain-only", "commercial", "noncommercial"],
        default="noncommercial",
        help="rights ceiling enforced for every published image",
    )
    geniza_build_cmd.set_defaults(func=cmd_geniza_build)

    verify_cmd = sub.add_parser(
        "verify-links",
        help="check every external URL the project publishes or depends on",
    )
    verify_cmd.add_argument(
        "--output",
        default="data/link-health/report.json",
        help="report path (default data/link-health/report.json)",
    )
    verify_cmd.add_argument(
        "--repo-root",
        default=str(REPO_ROOT),
        help="repository root containing data/ and site/ (default: this repo)",
    )
    verify_cmd.add_argument(
        "--delay-ms",
        type=int,
        default=250,
        help="politeness delay between sequential requests, milliseconds",
    )
    verify_cmd.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="per-request timeout in seconds",
    )
    verify_cmd.set_defaults(func=cmd_verify_links)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
