"""Candidate generation: propose pairings, never publish them.

Every candidate goes to the review page. This module's job is to put good
matches near the top, not to be right - the Met's search ranked an Egyptian
Book of the Dead second for "menorah", and no scoring function fixes that.
"""

import sqlite3
from dataclasses import dataclass

from pipeline import db
from pipeline.concepts import Concept
from pipeline.models import MuseumObject
from pipeline.rights import is_open

MIN_SCORE = 3

#: Sources whose objects arrive without an image URL and get one later.
#: The Met's CSV dump has no image column, so its images are hydrated from
#: the live API in cli.cmd_candidates - after scoring, so we only spend
#: requests on objects that actually matched something.
HYDRATABLE_SOURCES = frozenset({"met"})

_AAT_POINTS = 10
_TITLE_POINTS = 3
_CLASSIFICATION_POINTS = 2
_BLOB_POINTS = 1


@dataclass(frozen=True)
class Candidate:
    concept_slug: str
    object: MuseumObject
    score: int
    reasons: tuple[str, ...]


def score_object(concept: Concept, obj: MuseumObject) -> tuple[int, tuple[str, ...]]:
    """Score one object against one concept, with the reasoning kept.

    Reasons are shown on the review page so a human can see why something was
    proposed before accepting it.
    """
    if not obj.image_url and obj.source not in HYDRATABLE_SOURCES:
        return 0, ("rejected: no image",)
    if not is_open(obj.rights):
        return 0, ("rejected: rights not open",)

    score = 0
    reasons: list[str] = []

    if concept.aat and any(concept.aat in url for url in obj.aat_urls):
        score += _AAT_POINTS
        reasons.append(f"AAT {concept.aat} asserted by the museum")

    title = obj.title.lower()
    classification = obj.classification.lower()
    blob = obj.search_blob.lower()

    for label in concept.all_labels():
        needle = label.lower()
        if needle in title:
            score += _TITLE_POINTS
            reasons.append(f"title contains '{label}'")
        elif needle in classification:
            score += _CLASSIFICATION_POINTS
            reasons.append(f"classification contains '{label}'")
        elif needle in blob:
            score += _BLOB_POINTS
            reasons.append(f"metadata mentions '{label}'")

    return score, tuple(reasons)


def generate(
    conn: sqlite3.Connection,
    concept: Concept,
    extra_objects: list[MuseumObject],
    limit: int = 20,
) -> list[Candidate]:
    """Candidates for one concept, best first.

    `extra_objects` carries results from query-driven sources (Europeana),
    which are searched per-concept rather than crawled into the database.
    """
    pool: dict[str, MuseumObject] = {}
    for obj in db.search(conn, list(concept.all_labels()), limit=limit * 5):
        pool[obj.key] = obj
    for obj in extra_objects:
        pool.setdefault(obj.key, obj)

    scored: list[Candidate] = []
    for obj in pool.values():
        score, reasons = score_object(concept, obj)
        if score >= MIN_SCORE:
            scored.append(Candidate(concept.slug, obj, score, reasons))

    scored.sort(key=lambda c: (-c.score, c.object.key))
    return scored[:limit]
