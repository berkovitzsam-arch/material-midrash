"""Compile editorially approved documentary pairings into site data.

The documentary evidence tier (enabled 2026-08-24) publishes primary Geniza
documents beside passages from Maimonides' own corpus. This compiler is its
ONLY publication path, and it follows the world-build pattern exactly:

* single source of truth: only documents in the family artifact carrying
  ``editorial_decision == "approved"`` can reach site data;
* every document must pass ``geniza.validate_documentary_claim`` (document
  reference, image-or-manifest link, verbatim rights note, passage ref);
* rights are checked against the declared publication mode via the shared
  ``rights.publication_errors`` logic — CC0/PDM/attribution-compatible or
  refused;
* the assertion is taken VERBATIM from the artifact's editorial block, keyed
  by PGPID. A document without a drafted assertion is never compiled and an
  assertion is never invented;
* passage refs must be verified: either resolved against the Sefaria disk
  cache at compile time, or covered by the artifact's recorded
  ``verified_live`` flag (recorded honestly in the output);
* output is deterministic: documents are ordered by pgpid and every field is
  derived from the inputs; and
* ALL problems across ALL documents are collected and raised together.
"""

import json

from pipeline import rights
from pipeline.geniza import tier_is_enabled, validate_documentary_claim


class DocumentaryBuildError(Exception):
    """One or more approved documents failed a publication gate."""


def approved_documents(family: dict) -> list[dict]:
    """Approved records only, deterministically ordered by pgpid."""
    return sorted(
        (
            doc for doc in family.get("documents", [])
            if doc.get("editorial_decision") == "approved"
        ),
        key=lambda doc: doc["pgpid"],
    )


def _passage_problems(doc: dict, passages_by_ref: dict | None) -> list[str]:
    ref = (doc.get("proposed_passage_ref") or "").strip()
    if not ref:
        return [f"PGPID {doc['pgpid']}: no proposed_passage_ref"]
    if passages_by_ref is not None:
        if ref not in passages_by_ref:
            return [
                f"PGPID {doc['pgpid']}: passage ref {ref!r} was not resolved "
                "against the Sefaria cache"
            ]
        return []
    if doc.get("proposed_passage_ref_verified_live") is not True:
        return [
            f"PGPID {doc['pgpid']}: passage ref {ref!r} is not verified "
            "(no verified_live flag) and was not re-fetched at compile time"
        ]
    return []


def compile_payload(
    family: dict,
    passages_by_ref: dict | None = None,
    publication_mode: str = "noncommercial",
) -> dict:
    """Compile the approved documentary documents into site-data shape.

    ``passages_by_ref`` maps each verified ref to its fetched passage when the
    refs were resolvable from the Sefaria cache; ``None`` falls back to
    trusting the artifact's ``verified_live`` flag, which the payload then
    states explicitly. Raises DocumentaryBuildError listing EVERY problem.
    """
    if not tier_is_enabled("documentary"):
        raise DocumentaryBuildError(
            "the documentary evidence tier is not enabled; nothing may compile"
        )

    editorial = family.get("editorial") or {}
    assertions = editorial.get("assertions") or {}
    problems: list[str] = []
    documents = []

    for doc in approved_documents(family):
        pgpid = doc["pgpid"]

        link_type = doc.get("link_type", "")
        if link_type != "documentary":
            problems.append(
                f"PGPID {pgpid}: link_type must be 'documentary', "
                f"found {link_type!r}"
            )

        manifest_urls = [url for url in doc.get("manifest_urls", []) if url]
        claim = {
            "claim_id": f"geniza-{pgpid}",
            "pgpid": pgpid,
            "shelfmark": (doc.get("shelfmark") or "").strip(),
            "manifest_url": manifest_urls[0] if manifest_urls else "",
            "rights_note": ((doc.get("rights") or {}).get("license_verbatim") or "").strip(),
            "passage_refs": ((doc.get("proposed_passage_ref") or "").strip(),),
        }
        for problem in validate_documentary_claim(claim):
            problems.append(
                problem.replace(claim["claim_id"], f"PGPID {pgpid}", 1)
            )

        license_verbatim = claim["rights_note"]
        credit_line = (doc.get("credit_line_proposed") or "").strip()
        page_url = f"https://geniza.princeton.edu/documents/{pgpid}/"
        problems.extend(
            f"PGPID {pgpid}: {problem}"
            for problem in rights.publication_errors(
                license_verbatim,
                publication_mode=publication_mode,
                credit_line=credit_line,
                page_url=page_url,
            )
        )

        assertion = (assertions.get(str(pgpid)) or "").strip()
        if not assertion:
            problems.append(
                f"PGPID {pgpid}: no editorial assertion in the artifact's "
                "editorial block; assertions are never invented"
            )
        elif assertions[str(pgpid)] != assertion:
            # defensive: whitespace-only drift would still be a lie
            problems.append(
                f"PGPID {pgpid}: assertion is not byte-identical to the "
                "editorial block"
            )

        problems.extend(_passage_problems(doc, passages_by_ref))

        documents.append({
            "id": claim["claim_id"],
            "pgpid": pgpid,
            "shelfmark": claim["shelfmark"],
            "library": " ; ".join(dict.fromkeys(doc.get("library", []))),
            "document_type": (doc.get("document_type") or "").strip(),
            "date_display": (doc.get("date_display") or "").strip(),
            "description_excerpt": (doc.get("description_excerpt") or "").strip(),
            # IIIF image negotiation is deliberately NOT implemented here: an
            # image URL is carried only when the artifact itself recorded one.
            "image_url": (doc.get("image_url") or "").strip(),
            "manifest_url": claim["manifest_url"],
            "manifest_urls": manifest_urls,
            "page_url": page_url,
            "rights_label": rights.license_name(license_verbatim),
            "rights_url": rights.normalize(license_verbatim),
            "credit_line": credit_line,
            "link_type": "documentary",
            "assertion": assertion,
            "proposed_passage_ref": claim["passage_refs"][0],
        })

    if problems:
        raise DocumentaryBuildError(
            "the following approved documents failed a publication gate "
            f"({len(problems)} problem(s)):\n" + "\n".join(problems)
        )

    return {
        "family": family.get("family", ""),
        "world": family.get("world", ""),
        "publication_mode": publication_mode,
        "decided_at": editorial.get("decided_at", ""),
        "decided_by": editorial.get("decided_by", ""),
        "ruling": editorial.get("ruling", ""),
        "passage_verification": (
            "every passage ref was resolved against the Sefaria cache at "
            "compile time" if passages_by_ref is not None else
            "passage refs were NOT re-fetched at compile time; the artifact's "
            "verified_live flag is trusted"
        ),
        # Invariant of this module: only documents whose
        # editorial_decision == "approved" appear below.
        "documents": documents,
    }


def load_family(path) -> dict:
    """Read the hand-curated family artifact."""
    import pathlib

    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
