"""Cairo Geniza document store — Princeton Geniza Project (PGP) metadata ingest.

The PGP publishes open CSV snapshots of its catalog on GitHub
(`princetongenizalab/pgp-metadata`). `documents.csv` is the primary entry
point per that repo's README; this module downloads it once into the gitignored
data cache, normalizes every row, and writes `data/geniza/pgp-documents.json`
as a first-class project artifact.

Rights: the PGP metadata dataset itself is CC BY-NC 4.0 (quoted verbatim in
LICENSE_NOTE below). Image rights belong to the *holding institution*, not PGP:
Cambridge T-S material is research-only, JTS-via-Figgy is CC0. See
docs/research/rambam-world-scoping.md §1.2 for the verified per-holder table.
Nothing here fetches or republishes images.

Documentary evidence tier (SPEC ONLY — NOT YET WIRED INTO PUBLICATION GATING):

    DOCUMENTARY_TIER defines a fifth link-type class alongside
    parallel / contextual / direct (and the proposed `documentary` would sit
    strictly below `direct`, explicitly NOT scholarship). It is recorded here
    and in bridge.claims' vocabulary as a design decision only; neither
    claims.validate() nor any build gate accepts it yet.

    Definition: "a primary document contemporaneous with (or near) the text's
    world attests the object/practice" — e.g. a 12th-century Fustat order for
    a brass inkwell beside Hilkhot Tefillin's discussion of writing implements.

    Validation rule when wired in: a `documentary` claim must carry
      1. a document reference (PGPID and/or shelfmark),
      2. an image-or-manifest link (IIIF manifest URL), and
      3. a rights note (license/holder statement for the cited image).
"""

import csv
import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

PGP_METADATA_RAW_BASE = (
    "https://raw.githubusercontent.com/princetongenizalab/pgp-metadata/main"
)
PGP_DOCUMENTS_CSV_URL = f"{PGP_METADATA_RAW_BASE}/data/documents.csv"
SOURCE_URLS = (PGP_DOCUMENTS_CSV_URL,)

# Verbatim from pgp-metadata README.md, "Licenses/restrictions placed on the data".
LICENSE_NOTE = (
    '"Dataset is released under the noncommercial Creative Commons '
    'Attribution 4.0 license (CC-BY-NC.4.0): '
    'https://creativecommons.org/licenses/by-nc/4.0/deed.en" '
    "(pgp-metadata README). Image rights are held per fragment-holding "
    "institution (e.g. Cambridge UL research-only; JTS via Princeton Figgy "
    "CC0) and are not granted by this dataset."
)

# The real snapshot carries ~36k documents; anything far below that means a
# truncated download or a renamed upstream file, so fail loudly rather than
# silently shipping a partial store.
MIN_EXPECTED_ROWS = 30_000

# Match 'Maimonides' only. Looser patterns are measured false-positive traps:
# "Maymūn"/"Maymun" is an unrelated common name (Elʿazar Maymūn, Ibn Maymūn
# lookalikes) and "Maimon Ṣayrāfī" is not Maimonides' father. The evidence
# string is stored per document so any widening can be audited by hand.
MAIMONIDES_PATTERN = re.compile(r"Maimonides", re.IGNORECASE)
MAIMONIDES_EVIDENCE_FIELDS = (
    "description",
    "tags",
    "mentioned",
    "possibly_mentioned",
    "formerly_believed_to_be_mentioned",
)

# --- evidence-tier gate ------------------------------------------------------

# The publication gate for evidence link types. Build/world code consults
# `tier_is_enabled` before accepting any pairing whose link_type is not in
# this set; the set below mirrors bridge.claims.LINK_TYPES today.
#
# ENABLING THE DOCUMENTARY TIER LATER IS A ONE-LINE CHANGE: add "documentary"
# to EVIDENCE_TIERS_ENABLED. That single edit is the whole switch. Everything
# else is already built and tested: DOCUMENTARY_TIER records the spec,
# validate_documentary_claim enforces it per claim, and the prototype family
# artifact (data/geniza/scribal-family.json) already carries per-document
# rights notes captured verbatim from live IIIF manifests. Until that line
# changes, claims.validate() rejects 'documentary' (pinned by test), so no
# pairing carrying it can reach any build or publishing path.
#
# Deliberately NOT wired here: no site code, world-build compiler, or CLI
# command reads geniza.EVIDENCE_TIERS_ENABLED yet. Wiring those consumers in
# is part of the same future decision, not a prerequisite hidden in this
# module. Nothing public changes until Sam rules and a consumer lands.
EVIDENCE_TIERS_ENABLED = frozenset({"direct", "contextual", "parallel"})


def tier_is_enabled(name: str) -> bool:
    return name in EVIDENCE_TIERS_ENABLED


# --- selection ----------------------------------------------------------------


def _as_documents(store) -> list[dict]:
    """Accept either a full payload dict or a bare list of documents."""
    if isinstance(store, dict):
        return store.get("documents", [])
    return list(store)


def select_documents(store, query_spec: dict | None = None) -> list[dict]:
    """Pure selection over the committed document store. No network.

    `query_spec` keys (all optional, combined with AND):
      pgpids      -- list of PGPIDs to keep (unknown ids are silently absent)
      library     -- str or list; keeps documents where ANY fragment's library
                     matches one of the given names
      has_image   -- bool; True keeps only documents with IIIF manifests
      date_start / date_end -- keep documents whose [date_start, date_end]
                     range overlaps the query range. Overlap, not containment:
                     1050-1080 overlaps a 1055-1060 query. Undated documents
                     are excluded by a date filter because absence of dates
                     cannot honestly overlap anything (the unknown-findspot
                     gotcha generalized: missing data must not be rewarded).
      text        -- free text; every whitespace-separated term must appear
                     case-insensitively in the description or tags. Terms are
                     word-boundary-anchored at BOTH ends with an optional
                     plural suffix, so `pen` never matches "pendant" or
                     "opened" (the generic-substring trap documented in the
                     world-discovery matcher; see AI Handoff Gotchas)

    Returns documents ordered deterministically by pgpid.
    """
    query_spec = query_spec or {}
    pgpid_filter = query_spec.get("pgpids")
    libraries = query_spec.get("library")
    if isinstance(libraries, str):
        libraries = {libraries}
    elif libraries is not None:
        libraries = set(libraries)
    has_image = query_spec.get("has_image")
    query_start = query_spec.get("date_start")
    query_end = query_spec.get("date_end")
    text_terms = (query_spec.get("text") or "").lower().split()

    selected = []
    for doc in sorted(_as_documents(store), key=lambda doc: doc["pgpid"]):
        if pgpid_filter is not None and doc["pgpid"] not in set(pgpid_filter):
            continue
        if libraries is not None and not libraries.intersection(doc["library"]):
            continue
        if has_image is not None and doc["has_image"] != has_image:
            continue
        if query_start is not None or query_end is not None:
            if doc["date_start"] is None or doc["date_end"] is None:
                continue
            if doc["date_start"] > (query_end or float("inf")):
                continue
            if doc["date_end"] < (query_start or float("-inf")):
                continue
        if text_terms:
            haystack_parts = [doc["description"], *doc["tags"]]
            haystack = " ".join(haystack_parts).lower()
            if not all(
                re.search(rf"\b{re.escape(term)}s?\b", haystack)
                for term in text_terms
            ):
                continue
        selected.append(doc)
    return selected


# --- documentary-tier claim validation ---------------------------------------


_URL_SHAPE = re.compile(r"^https?://\S+$")


def validate_documentary_claim(claim: dict) -> list[str]:
    """Enforce DOCUMENTARY_TIER on one proposed documentary evidence claim.

    A documentary claim asserts that a specific primary Geniza document
    attests an object/practice beside a specific passage. Per the recorded
    spec it must carry, with problems named after what is missing:

      1. a document reference -- PGPID and/or shelfmark,
      2. an image-or-manifest link -- an http(s) IIIF manifest URL (or image URL),
      3. a rights note -- the license/holder statement for the cited image,
         recorded VERBATIM from the live manifest at capture time, and
      4. passage_refs -- the text side of the pairing.

    This validates the CLAIM'S OWN completeness only. It does NOT publish
    anything and does not open the gate: bridge.claims.validate() still
    rejects link_type 'documentary', and the tier stays closed until it is
    added to EVIDENCE_TIERS_ENABLED (see the gate block above).

    Returns human-readable problems; empty list means the claim is complete.
    """
    problems: list[str] = []
    claim_id = claim.get("claim_id", "<unnamed>")

    pgpid = claim.get("pgpid")
    shelfmark = (claim.get("shelfmark") or "").strip()
    if not (isinstance(pgpid, int) and pgpid > 0) and not shelfmark:
        problems.append(
            f"{claim_id}: missing document reference "
            "(a documentary claim needs a PGPID and/or shelfmark)"
        )

    manifest_url = (claim.get("manifest_url") or "").strip()
    image_url = (claim.get("image_url") or "").strip()
    link = manifest_url or image_url
    if not link or not _URL_SHAPE.match(link):
        problems.append(
            f"{claim_id}: missing image-or-manifest link "
            "(an http(s) IIIF manifest URL or image URL is required)"
        )

    rights_note = (claim.get("rights_note") or "").strip()
    if not rights_note:
        problems.append(
            f"{claim_id}: missing rights note "
            "(the license/holder statement must be recorded verbatim from "
            "the live manifest at capture time)"
        )

    passage_refs = claim.get("passage_refs") or ()
    if not tuple(passage_refs):
        problems.append(f"{claim_id}: missing passage_ref (no text side)")

    return problems


DOCUMENTARY_TIER = {
    "name": "documentary",
    # Fifth evidence class alongside parallel/contextual/direct.
    "definition": (
        "A primary document contemporaneous with or near the text's world "
        "attests the object/practice. It is not scholarship: no scholar is "
        "arguing anything — the document itself is the witness."
    ),
    "rank": "below direct",
    "validation_requires": (
        "document reference (PGPID and/or shelfmark)",
        "image-or-manifest link (IIIF manifest URL)",
        "rights note (license/holder statement for the cited image)",
    ),
}

_SPLIT_LIST = re.compile(r"\s*;\s*")
_SPLIT_TAGS = re.compile(r"\s*,\s*")


class GenizaFetchError(RuntimeError):
    """The downloaded CSV does not look like the real PGP snapshot."""


def parse_date_range(standard: str) -> tuple[int | None, int | None]:
    """Derive (start_year, end_year) from a `*_standard` date string.

    Handles the shapes actually present in documents.csv: bare years
    ("1131"), month/day precision ("1056-06", "1116-03-05"), year spans
    ("1168-1204"), slash ranges ("1160/1166"), and cross-year day ranges
    ("1258-08-31/1259-09-19"). Returns (None, None) when nothing derivable.
    """
    value = (standard or "").strip()
    if not value:
        return (None, None)
    # Every 4-digit group in an ISO-shaped date string is a year: bare years,
    # month/day precision, year spans, slash ranges, cross-year day ranges.
    years = [int(year) for year in re.findall(r"\d{4}", value)]
    if not years:
        return (None, None)
    return (years[0], years[-1])


def _split(value: str, pattern=_SPLIT_LIST) -> list[str]:
    return [part.strip() for part in pattern.split(value or "") if part.strip()]


def _maimonides_evidence(row: dict) -> str:
    found = []
    for field in MAIMONIDES_EVIDENCE_FIELDS:
        text = row.get(field) or ""
        match = MAIMONIDES_PATTERN.search(text)
        if match:
            start = max(match.start() - 40, 0)
            window = text[start : match.end() + 40].replace("\n", " ").strip()
            found.append(f"{field}: …{window}…")
    return " | ".join(found)


def normalize_document(row: dict) -> dict:
    """One CSV row -> one normalized document dict. Missing fields tolerated."""
    date_text = (row.get("doc_date_original") or "").strip()
    inferred_text = (row.get("inferred_date_display") or "").strip()
    start_year, end_year = parse_date_range(row.get("doc_date_standard"))
    if start_year is None:
        start_year, end_year = parse_date_range(row.get("inferred_date_standard"))
    manifests = _split(row.get("iiif_urls"))

    doc: dict = {
        "pgpid": int(row["pgpid"]),
        "url": (row.get("url") or "").strip(),
        "type": (row.get("type") or "").strip(),
        "description": (row.get("description") or "").strip(),
        "tags": _split(row.get("tags"), _SPLIT_TAGS),
        "languages": _split(row.get("languages_primary"), _SPLIT_TAGS)
        + _split(row.get("languages_secondary"), _SPLIT_TAGS),
        "shelfmark": (row.get("shelfmark") or "").strip(),
        "library": _split(row.get("library")),
        "collection": _split(row.get("collection")),
        "iiif_manifests": manifests,
        "has_image": bool(manifests),
        "has_transcription": (row.get("has_transcription") or "").strip() == "Y",
        "has_translation": (row.get("has_translation") or "").strip() == "Y",
        "date_display": date_text or inferred_text,
        "date_start": start_year,
        "date_end": end_year,
        "mentions_maimonides": False,
        "maimonides_evidence": "",
    }
    people_places = {
        field: _split(row.get(field))
        for field in ("origin", "destination", "location", "mentioned",
                      "possibly_mentioned", "formerly_believed_to_be_mentioned")
    }
    people_places = {key: value for key, value in people_places.items() if value}
    if people_places:
        doc["people_places"] = people_places

    evidence = _maimonides_evidence(row)
    if evidence:
        doc["mentions_maimonides"] = True
        doc["maimonides_evidence"] = evidence
    return doc


def _summarize(documents: list[dict]) -> dict:
    """Summary counts over the FULL document set.

    Computed once at build time because the committed file may carry only a
    subset of documents (commit-size budget); the report must still describe
    everything the snapshot held.
    """
    dated = [doc for doc in documents if doc["date_start"] is not None]
    centuries: dict[int, int] = {}
    for doc in dated:
        century = (doc["date_start"] - 1) // 100 + 1
        centuries[century] = centuries.get(century, 0) + 1
    libraries: dict[str, int] = {}
    for doc in documents:
        # multi-fragment rows repeat the same library ("CUL ; CUL") — count
        # each document once per library
        for library in set(doc["library"]):
            libraries[library] = libraries.get(library, 0) + 1
    return {
        "dated_documents": len(dated),
        "undated_documents": len(documents) - len(dated),
        "documents_by_century": {
            str(century): count for century, count in sorted(centuries.items())
        },
        "documents_by_library": dict(
            sorted(libraries.items(), key=lambda item: (-item[1], item[0]))
        ),
    }


def build_payload(rows: list[dict], fetched_at: str | None = None) -> dict:
    """Normalize raw CSV rows into the committed store shape."""
    documents = [normalize_document(row) for row in rows]
    return {
        "fetched_at": fetched_at
        or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_urls": list(SOURCE_URLS),
        "total_documents": len(documents),
        "maimonides_document_count": sum(
            1 for doc in documents if doc["mentions_maimonides"]
        ),
        "license_notes": LICENSE_NOTE,
        "summary": _summarize(documents),
        "documents": documents,
    }


# --- fetching ---------------------------------------------------------------


def _default_download(url: str, destination: Path) -> Path:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "SefariaMuseums/0.1 (personal research project)"},
    )
    with urllib.request.urlopen(request) as response:
        destination.write_bytes(response.read())
    return destination


def fetch_pgp_index(
    cache_dir: Path,
    download=_default_download,
    verify_min_rows: int = MIN_EXPECTED_ROWS,
) -> dict:
    """Download (or reuse the cached) documents.csv and normalize it.

    The raw CSV lives under the gitignored data cache so re-runs never
    re-download. Raises GenizaFetchError if the file does not look like the
    real ~36k-row snapshot.
    """
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cached_path = cache_dir / "pgp-documents.csv"
    if not cached_path.exists():
        download(PGP_DOCUMENTS_CSV_URL, cached_path)

    with cached_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) < verify_min_rows:
        raise GenizaFetchError(
            f"documents.csv at {cached_path} has only {len(rows)} rows; "
            f"expected >= {verify_min_rows} (~36k in the real snapshot). "
            "Delete the cached file to force a clean re-download."
        )
    return build_payload(rows)


# --- commit-size decision ---------------------------------------------------

COMMIT_LIMIT_BYTES = 15 * 1024 * 1024


def commit_decision(payload: dict, limit_bytes: int = COMMIT_LIMIT_BYTES):
    """Full store if it fits under the commit budget, else Maimonides subset.

    Summary counts (total_documents, maimonides_document_count) always stay
    intact so the report never lies about what the full snapshot held.
    """
    serialized = len(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    if serialized <= limit_bytes:
        return payload, "full"
    subset = {
        **payload,
        "committed_scope": "maimonides-subset",
        "commit_note": (
            "The full normalized store exceeds the repository commit budget "
            f"(~{serialized // (1024 * 1024)} MB); this file commits only the "
            "Maimonides-mentioned subset plus summary counts over ALL "
            "documents. Re-run `pipeline geniza-fetch` to regenerate the full "
            "store locally from the cached CSV."
        ),
        "documents": [
            doc for doc in payload["documents"] if doc["mentions_maimonides"]
        ],
    }
    return subset, "maimonides-subset"


# --- reporting --------------------------------------------------------------


def _interesting_maimonides_documents(payload: dict, count: int = 10) -> list[dict]:
    """Deterministic ranking: description-level mentions first, then dated
    inside Maimonides' Egyptian years (1165–1204), then images/transcription."""
    def rank(doc):
        in_description = doc["maimonides_evidence"].startswith("description")
        dated_in_life = bool(
            doc["date_start"] and doc["date_end"]
            and doc["date_start"] <= 1204 and doc["date_end"] >= 1165
        )
        return (
            not in_description,
            not dated_in_life,
            not doc["has_image"],
            not doc["has_transcription"],
            doc["pgpid"],
        )

    maimonides_docs = [
        doc for doc in payload["documents"] if doc["mentions_maimonides"]
    ]
    return sorted(maimonides_docs, key=rank)[:count]


def render_report(payload: dict) -> str:
    """Markdown summary: totals, date distribution, top repositories, and the
    ten most interesting Maimonides documents with links.

    Reads the precomputed full-snapshot summary so a subset-committed store
    still reports honestly on everything the snapshot held.
    """
    total = payload["total_documents"]
    summary = payload.get("summary") or _summarize(payload["documents"])
    dated = summary["dated_documents"]
    centuries = {int(k): v for k, v in summary["documents_by_century"].items()}
    top_libraries = list(summary["documents_by_library"].items())

    lines = [
        "# Cairo Geniza document store — PGP snapshot summary",
        "",
        f"Fetched: {payload['fetched_at']}",
        "",
        f"- **{total}** documents normalized "
        f"({payload['maimonides_document_count']} mention Maimonides)",
        f"- Date coverage: {dated} dated "
        f"({100 * dated / total:.1f}%); "
        f"{total - dated} undated",
        f"- Source: {', '.join(payload['source_urls'])}",
        "",
        "## Date coverage",
        "",
        "| Century (CE) | Documents |",
        "|---|---|",
    ]
    for century in sorted(centuries):
        label = f"{(century - 1) * 100 + 1}–{century * 100}"
        lines.append(f"| {label} | {centuries[century]} |")
    lines += [
        "",
        "## Top repositories",
        "",
        "| Library | Documents |",
        "|---|---|",
    ]
    for library, count in top_libraries[:12]:
        lines.append(f"| {library} | {count} |")
    lines += ["", "## Maimonides documents (10 most interesting)", ""]
    for doc in _interesting_maimonides_documents(payload):
        bits = [doc["type"] or "untyped", doc["shelfmark"] or "no shelfmark"]
        if doc["date_display"]:
            bits.append(doc["date_display"])
        elif doc["date_start"]:
            bits.append(f"ca. {doc['date_start']}")
        lines.append(
            f"- [{doc['pgpid']}](https://geniza.princeton.edu/documents/"
            f"{doc['pgpid']}/) — {' · '.join(bits)}"
        )
    lines.append("")
    return "\n".join(lines)
