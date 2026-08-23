"""Compile editorially approved world pairings into site data.

Single source of truth: the decisions in ``{world}-review.json`` carrying
``editorial_decision == "approved"``. Nothing else — no config list, no code
constant, no site-side file — can put a pairing into this output. A decision
that is shortlisted, held, rejected, or simply missing the field never
reaches site data, and every compiled pairing points back to the decision
that authorized it.

The guarantees mirror pipeline.build exactly:

* rights are checked FIRST, against the declared publication mode;
* a link type that asserts scholarship (direct/contextual) without at least
  one recorded source citation raises UnsupportedClaimError;
* citations are only ever passed through as the reviewer recorded them — a
  parallel pairing never acquires a fabricated one;
* output is deterministic: pairings are ordered by candidate id and every
  field is derived from the inputs.
"""

import hashlib
import json
from pathlib import Path

from pipeline import http_cache, rights
from pipeline.build import PublicationRightsError, SCHOLARLY_LINK_TYPES, UnsupportedClaimError
from pipeline.sefaria import TEXTS_URL, fetch_passage


class MissingObjectError(Exception):
    """An approved decision references an object absent from the inventory."""


class OfflineCacheMissError(Exception):
    """Offline mode needed a response that was never cached on disk."""


def load_object_index(inventory: dict) -> dict[str, dict]:
    """Map every object key (and member key) to its normalized catalog record."""
    index: dict[str, dict] = {}
    for record in inventory.get("objects", []):
        index[record["key"]] = record
        for member in record.get("member_keys", []):
            index.setdefault(member, record)
    return index


def approved_decisions(review: dict) -> list[dict]:
    approved = [
        decision for decision in review.get("decisions", [])
        if decision.get("editorial_decision") == "approved"
    ]
    return sorted(approved, key=lambda decision: decision["candidate_id"])


def required_refs(review: dict) -> list[str]:
    """Unique passage refs needed to compile this review, deterministically."""
    return sorted({
        decision["text_ref"]
        for decision in approved_decisions(review)
        if decision.get("text_ref")
    })


def fetch_passages(
    refs: list[str],
    cache_dir: Path,
    offline: bool = False,
    fetch=http_cache.get_json,
) -> dict:
    """Fetch each ref via the existing Sefaria client.

    Offline mode serves only from the disk cache and raises
    OfflineCacheMissError rather than touching the network.
    """
    if not offline:
        return {ref: fetch_passage(ref, cache_dir, fetch=fetch) for ref in refs}

    cache_dir = Path(cache_dir)

    def cache_only(url: str, params: dict, directory: Path) -> dict:
        payload = json.dumps({"url": url, "params": params}, sort_keys=True)
        digest = hashlib.sha256(payload.encode()).hexdigest()[:24]
        path = directory / f"{digest}.json"
        if not path.exists():
            raise OfflineCacheMissError(
                f"{url}: not in the disk cache; run once online or drop "
                f"the offline flag"
            )
        return json.loads(path.read_text(encoding="utf-8"))

    return {
        ref: fetch_passage(ref, cache_dir, fetch=cache_only)
        for ref in refs
    }


def _object_dict(record: dict) -> dict:
    place = record.get("place") or {}
    return {
        "key": record["key"],
        "source": record.get("source", ""),
        "source_id": record.get("source_id", ""),
        "accession_number": record.get("accession_number", ""),
        "title": record.get("title", ""),
        "date_display": record.get("date_display", ""),
        "medium": record.get("medium", ""),
        "image_url": record.get("image_url", ""),
        "page_url": record.get("page_url", ""),
        "credit_line": record.get("credit_line", ""),
        "rights_label": rights.license_name(record.get("rights")),
        "rights_url": rights.normalize(record.get("rights")),
        "place_scope": place.get("scope", ""),
        "place": place.get("evidence", ""),
    }


def _passage_dict(passage) -> dict:
    return {
        "ref": passage.ref,
        "he_ref": passage.he_ref,
        "hebrew": passage.hebrew,
        "english": passage.english,
        "hebrew_version": passage.hebrew_version,
        "english_version": passage.english_version,
        "hebrew_license": passage.hebrew_license,
        "english_license": passage.english_license,
    }


def compile_payload(
    review: dict,
    objects_by_key: dict[str, dict],
    passages_by_ref: dict,
    publication_mode: str = "noncommercial",
) -> dict:
    editorial = review.get("editorial") or {}
    pairings = []

    for decision in approved_decisions(review):
        pairing_id = decision["candidate_id"]
        object_key = decision.get("object_key", "")
        record = objects_by_key.get(object_key)
        if record is None:
            raise MissingObjectError(
                f"{pairing_id} is approved but {object_key} is not in the "
                f"world inventory. Refresh the inventory or withdraw the approval."
            )

        # Rights gate first, before any claim or text work.
        problems = rights.publication_errors(
            record.get("rights"),
            publication_mode=publication_mode,
            credit_line=record.get("credit_line", ""),
            page_url=record.get("page_url", ""),
        )
        if problems:
            raise PublicationRightsError(
                f"{pairing_id} cannot enter the {publication_mode} build: "
                + "; ".join(problems)
            )

        link_type = decision.get("suggested_link_type", "")
        citations = [
            {"citation": source.get("citation", ""), "url": source.get("url", "")}
            for source in decision.get("sources", [])
            if source.get("citation")
        ]
        if link_type in SCHOLARLY_LINK_TYPES and not citations:
            raise UnsupportedClaimError(
                f"{pairing_id} is marked '{link_type}' but carries no source "
                f"citation in the review JSON. Add the citation or downgrade "
                f"it to 'parallel'."
            )

        ref = decision["text_ref"]
        passage = passages_by_ref.get(ref)
        if passage is None:
            raise MissingObjectError(
                f"{pairing_id} needs passage {ref!r}, which was not fetched."
            )

        pairings.append({
            "id": pairing_id,
            "family": decision.get("family", ""),
            "link_type": link_type,
            "assertion": decision.get("suggested_assertion", ""),
            "lexeme": decision.get("lexeme", ""),
            "citations": citations,
            "object": _object_dict(record),
            "passage": _passage_dict(passage),
            "review_decision": {
                "candidate_id": pairing_id,
                "decision": decision.get("decision", ""),
                "reviewed_at": review.get("reviewed_at", ""),
            },
        })

    return {
        "world": review.get("world", ""),
        "publication_mode": publication_mode,
        "decided_at": editorial.get("decided_at", ""),
        "decided_by": editorial.get("decided_by", ""),
        "summary": editorial.get("summary", ""),
        # Invariant of this module: only decisions whose
        # editorial_decision == "approved" appear below.
        "pairings": pairings,
    }
