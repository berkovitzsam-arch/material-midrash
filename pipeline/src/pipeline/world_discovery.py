"""Object-first discovery for a bounded historical textual world."""

from collections import Counter
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import re
import sqlite3
from pathlib import Path

from pipeline import db, sefaria
from pipeline.models import MuseumObject
from pipeline.rights import is_open
from pipeline.sources import met
from pipeline.world_inventory import assess_place
from pipeline.worlds import HistoricalWorld, Lexeme, ObjectFamily


@dataclass(frozen=True)
class CatalogObject:
    family_slug: str
    object: MuseumObject
    score: int
    matched_terms: tuple[str, ...]
    reasons: tuple[str, ...]
    place_scope: str = "unknown"
    place_confidence: str = "none"
    place_evidence: str = ""


@dataclass(frozen=True)
class LexemeResult:
    lexeme: Lexeme
    hits: tuple[sefaria.SearchHit, ...]
    raw_total: int


@dataclass(frozen=True)
class WorldPairingCandidate:
    family_slug: str
    lexeme: Lexeme
    object: MuseumObject
    hit: sefaria.SearchHit
    score: int
    reasons: tuple[str, ...]


def _naming_part(field: str) -> str:
    """The part of a museum field that NAMES the object.

    Museum titles routinely name the thing before a colon and describe its
    imagery after it: "Drachm: Bust of Hormizd II Wearing Crown" is a coin, not
    a crown, and "Drachm: Fire altar, Zoroastrian priest holding sword left" is
    a coin, not a weapon. Both were harvested as the depicted object in the v3
    queue, and both records' own object_name reads "Coins".
    """
    return (field or "").split(":", 1)[0]


def _contains(field: str, term: str) -> bool:
    """Whether ``field`` names ``term``, allowing only a plural suffix.

    BOTH ends of the term are anchored. Anchoring only the start - the previous
    fix - stopped 'bit' matching inside 'inhabited' but still let a term match a
    longer word it merely prefixes: 'stand' matched 'standing noble', 'mat'
    matched 'matching cavesson', and 'pen' matched 'Pendant', which between them
    produced 29 false candidates. A trailing 's' or 'es' is still allowed so
    'lamp' keeps matching 'Two lamps'.
    """
    cleaned = (term or "").strip()
    if not cleaned:
        return False
    return re.search(
        r"\b" + re.escape(cleaned) + r"(?:e?s)?\b",
        _naming_part(field),
        flags=re.IGNORECASE,
    ) is not None


# Hebrew points and cantillation. Sefaria mixes vocalized and unvocalized
# editions, so the same sentence arrives in two spellings and reads as two
# passages unless the marks are removed before comparison.
_HEBREW_MARKS = re.compile(r"[֑-ׇ]")
_NON_WORD = re.compile(r"[^א-ת\s]")

DEFAULT_DUPLICATE_OVERLAP = 0.7
_MIN_TOKENS_TO_COMPARE = 4


def _passage_tokens(snippet: str) -> frozenset[str]:
    stripped = _NON_WORD.sub(" ", _HEBREW_MARKS.sub("", snippet or ""))
    return frozenset(token for token in stripped.split() if token)


def _overlap(left: frozenset[str], right: frozenset[str]) -> float:
    """Containment, not Jaccard.

    The duplicate pattern here is quotation: Pesachim repeats the Berakhot
    mishnah verbatim and adds a framing clause. Jaccard punishes the extra
    words; containment measures what actually matters - that one passage is
    almost entirely contained in the other.
    """
    smaller = min(len(left), len(right))
    if smaller < _MIN_TOKENS_TO_COMPARE:
        return 0.0
    return len(left & right) / smaller


def deduplicate_hits(
    hits,
    *,
    overlap_threshold: float = DEFAULT_DUPLICATE_OVERLAP,
) -> list[sefaria.SearchHit]:
    """Drop hits that restate a passage already present in the list.

    Four distinct duplication patterns were observed in the pilot and all four
    reduce to near-identical text: the same mishnah quoted in two tractates,
    the same anecdote in two tractates, a sugya re-quoting the mishnah it is
    discussing, and adjacent restatements inside one sugya. Input order wins,
    so the caller's ranking decides which copy survives.
    """
    kept: list[sefaria.SearchHit] = []
    signatures: list[frozenset[str]] = []
    for hit in hits:
        tokens = _passage_tokens(hit.snippet)
        if any(_overlap(tokens, seen) >= overlap_threshold for seen in signatures):
            continue
        kept.append(hit)
        signatures.append(tokens)
    return kept


_STRUCTURAL_SEGMENT = re.compile(r"^\s*(?:הדרן\s+עלך|סליק|מתני׳\s*$)")


def is_structural_segment(hit) -> bool:
    """Whether a hit is a text-structure formula rather than a passage.

    Sefaria's segment index includes chapter colophons. Eruvin 82a:9 is
    הדרן עלך חלון, "we shall return to you, [chapter] Window", with empty
    English - and it entered the v3 queue as a reviewable candidate.
    """
    return _STRUCTURAL_SEGMENT.match(_normalize_hebrew(hit.snippet)) is not None


def drop_structural_segments(hits) -> list:
    return [hit for hit in hits if not is_structural_segment(hit)]


_SEGMENT_REF = re.compile(r"^(?P<stem>.+:)(?P<segment>\d+)$")

DEFAULT_NEIGHBOR_SPAN = 2


def neighbor_refs(ref: str, *, span: int = DEFAULT_NEIGHBOR_SPAN) -> list[str]:
    """Refs of the segments immediately around ``ref``.

    Sefaria segment refs end in a segment number, so neighbours are simple
    arithmetic. A ref with no segment (a whole daf) has no neighbours here.
    """
    match = _SEGMENT_REF.match((ref or "").strip())
    if not match or span < 1:
        return []
    stem = match.group("stem")
    segment = int(match.group("segment"))
    offsets = [
        segment + delta
        for delta in range(-span, span + 1)
        if delta and segment + delta >= 1
    ]
    return [f"{stem}{value}" for value in sorted(offsets)]


def _normalize_hebrew(value: str) -> str:
    return _HEBREW_MARKS.sub("", value or "")


def expand_with_neighbors(
    hits,
    term: str,
    cache_dir: Path,
    *,
    span: int = DEFAULT_NEIGHBOR_SPAN,
    fetch_passage=sefaria.fetch_passage,
) -> list[sefaria.SearchHit]:
    """Add adjacent segments that also contain the term.

    Retrieval ranks segments in isolation, but a sugya argues across them. The
    pilot's single most informative lamp statement - Rav Yehuda on the naphtha
    lamp at Shabbat 46a:7 - sat one segment past a retrieved hit and never
    entered the queue. Neighbours are only kept when they actually contain the
    term, so this widens recall without inventing matches.
    """
    needle = _normalize_hebrew(term).strip()
    expanded = list(hits)
    seen = {hit.ref for hit in expanded}
    if not needle:
        return expanded

    for hit in list(hits):
        for ref in neighbor_refs(hit.ref, span=span):
            if ref in seen:
                continue
            seen.add(ref)
            try:
                passage = fetch_passage(ref, cache_dir)
            except Exception:
                continue
            hebrew = getattr(passage, "hebrew", "") or ""
            if needle not in _normalize_hebrew(hebrew):
                continue
            expanded.append(sefaria.SearchHit(
                ref=ref,
                language="he",
                snippet=hebrew.strip(),
                matched_forms=(term,),
                score=0.0,
            ))
    return expanded


# Findspot is evidence; culture is only the harvest perimeter. The whole
# bounded inventory is catalogued `Sasanian`, so cultural attribution cannot
# separate a lamp the Met excavated at Ctesiphon in Mesopotamia - the Bavli's
# own landscape - from a lamp stand found at Qasr-i Abu Nasr in Fars, a
# thousand km away in the dynastic homeland. These weights are deliberately
# larger than the +4 Sasanian culture bonus so that place outranks it, and
# `elsewhere` is negative rather than excluded: a Bactrian object may still be
# worth proposing in a family with nothing better, but only last and only with
# its geography stated.
FINDSPOT_SCORES = {
    ("bavli_region", "high"): 6,
    ("bavli_region", "medium"): 4,
    ("ambiguous", None): 1,
    ("other_recorded_place", None): 0,
    ("unknown", None): 0,
    # Specificity modulates the penalty. A record whose only place datum is the
    # modern country ("Iran", as on Met 65.126 Head of a king) is much weaker
    # evidence of a wrong findspot than one excavated at a named site such as
    # Qasr-i Abu Nasr. Absent provenance still scores 0: an unprovenanced object
    # could have come from anywhere, whereas a Fars findspot is known not to be
    # Babylonia.
    ("iranian_plateau", "low"): -2,
    ("iranian_plateau", None): -4,
    # `elsewhere` is NOT softened by specificity. The plateau is inside the
    # Sasanian world, so a vague "Iran" is genuinely weak evidence of a wrong
    # findspot; "Bactria" or "Greece" is outside it altogether, and softening
    # that readmitted the Varahran II drachm that AIC records as Greek.
    ("elsewhere", None): -8,
}


def findspot_score(scope: str, confidence: str) -> int:
    if (scope, confidence) in FINDSPOT_SCORES:
        return FINDSPOT_SCORES[(scope, confidence)]
    return FINDSPOT_SCORES.get((scope, None), 0)


def _scored_scope(world: HistoricalWorld, scope: str) -> str:
    """Map a world's own perimeter label onto the scoring table's canonical key.

    A world may rename its in-perimeter scope ('in_perimeter' for the Rambam);
    without this mapping every such object would silently score 0. Scopes
    outside the table - including 'culture_derived_place', the weak
    dynastic-attribution tier - deliberately score 0 until calibrated.
    """
    if scope == getattr(world, "place_scope_label", "bavli_region"):
        return "bavli_region"
    return scope


def score_catalog_object(
    world: HistoricalWorld,
    family: ObjectFamily,
    obj: MuseumObject,
) -> CatalogObject | None:
    if not obj.image_url and obj.source != "met":
        return None
    if not is_open(obj.rights):
        return None

    if any(
        _contains(obj.title, term) or _contains(obj.classification, term)
        for term in family.exclude_terms
    ):
        return None

    score = 1
    reasons = [f"date overlaps {world.start_year}–{world.end_year}"]
    matched_terms: list[str] = []
    for term in family.museum_terms:
        if _contains(obj.title, term):
            score += 5
            matched_terms.append(term)
            reasons.append(f"title contains '{term}'")
        elif _contains(obj.classification, term):
            score += 3
            matched_terms.append(term)
            reasons.append(f"classification contains '{term}'")

    culture_blob = f"{obj.culture} {obj.title}".casefold()
    if "sasan" in culture_blob or "sassan" in culture_blob:
        score += 4
        reasons.append("museum explicitly identifies Sasanian context")
    elif any(term.casefold() in culture_blob for term in world.culture_terms):
        score += 2
        reasons.append("museum metadata matches the world perimeter")

    place = assess_place(world, obj)
    place_points = findspot_score(
        _scored_scope(world, place.scope), place.confidence
    )
    score += place_points
    if place.scope == "unknown":
        reasons.append("no findspot recorded; geography unverified")
    else:
        reasons.append(
            f"findspot {place.scope.replace('_', ' ')} "
            f"({place.confidence} confidence): {place.evidence}"
        )

    if not matched_terms:
        return None
    return CatalogObject(
        family_slug=family.slug,
        object=obj,
        score=score,
        matched_terms=tuple(dict.fromkeys(matched_terms)),
        reasons=tuple(reasons),
        place_scope=place.scope,
        place_confidence=place.confidence,
        place_evidence=place.evidence,
    )


def _title_signature(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def _object_group_key(obj: MuseumObject) -> str:
    """Collapse museum parent records and separately cataloged object faces."""
    source_id = obj.source_id
    if obj.source == "cleveland":
        page_id = (obj.page_url or "").rstrip("/").rsplit("/", 1)[-1]
        source_id = re.sub(
            r"\.[a-z]$", "", page_id or source_id, flags=re.IGNORECASE
        )
    return f"{obj.source}:{source_id}"


def select_diverse(
    candidates: list[CatalogObject],
    limit: int,
    *,
    reviewed_keys: frozenset[str] = frozenset(),
) -> list[CatalogObject]:
    """Prefer different object words before filling by raw score.

    The vocabulary pass deliberately ignores score, which is how the Bactrian
    cup returned as its family's only 'cup' after findspot scoring had already
    pushed it to the bottom. An object recorded outside the world is therefore
    barred from that pass and can only arrive through the score-ordered fill -
    penalised, but still offered when a family has nothing better, because
    silently emptying a family hides a collection gap instead of reporting it.
    """
    # An object that already carries a review verdict is ranked first, so a
    # newly admitted higher-scoring object cannot silently push adjudicated
    # work out of the queue. Met 25.80, the ring seal behind a contextual
    # verdict, left the v4 queue exactly that way.
    ranked = sorted(candidates, key=lambda item: (
        item.object.key not in reviewed_keys, -item.score, item.object.key
    ))
    selected: list[CatalogObject] = []
    seen_keys: set[str] = set()
    seen_groups: set[str] = set()
    seen_titles: set[str] = set()
    represented_terms: set[str] = set()

    def add(item: CatalogObject) -> bool:
        # Keyed on title AND medium. The Met titles every seal "Stamp seal", so
        # a title-only signature collapsed the four Ctesiphon seals into one and
        # kept the ceramic outlier that Brunner's catalogue of the Met's own
        # Sasanian seals does not contain, discarding the three published
        # sealstones before they could be scored.
        signature = (_title_signature(item.object.title), item.object.medium.casefold())
        group = _object_group_key(item.object)
        if (
            item.object.key in seen_keys
            or group in seen_groups
            or signature in seen_titles
        ):
            return False
        selected.append(item)
        seen_keys.add(item.object.key)
        seen_groups.add(group)
        seen_titles.add(signature)
        represented_terms.update(item.matched_terms)
        return True

    for item in ranked:
        if findspot_score(item.place_scope, item.place_confidence) < 0:
            continue
        if any(term not in represented_terms for term in item.matched_terms):
            add(item)
        if len(selected) >= limit:
            return selected
    for item in ranked:
        add(item)
        if len(selected) >= limit:
            break
    return selected


def harvest_family(
    conn: sqlite3.Connection,
    world: HistoricalWorld,
    family: ObjectFamily,
    *,
    limit: int = 8,
    reviewed_keys: frozenset[str] = frozenset(),
) -> list[CatalogObject]:
    pool = db.search_historical_world(
        conn,
        culture_terms=world.culture_terms,
        object_terms=family.museum_terms,
        start_year=world.start_year,
        end_year=world.end_year,
        limit=max(500, limit * 20),
    )
    scored = [
        candidate
        for obj in pool
        if (candidate := score_catalog_object(world, family, obj)) is not None
    ]
    return select_diverse(scored, limit, reviewed_keys=reviewed_keys)


def hydrate_catalog(
    objects: list[CatalogObject],
    cache_dir: Path,
    *,
    fetch_image=met.fetch_image,
) -> list[CatalogObject]:
    hydrated: list[CatalogObject] = []
    for item in objects:
        obj = item.object
        if obj.image_url or obj.source != "met":
            hydrated.append(item)
            continue
        image_url = fetch_image(obj.source_id, cache_dir)
        if image_url:
            hydrated.append(replace(item, object=replace(obj, image_url=image_url)))
    return hydrated


def search_family(
    family: ObjectFamily,
    world: HistoricalWorld,
    cache_dir: Path,
    *,
    hits_per_lexeme: int = 5,
    neighbor_span: int = DEFAULT_NEIGHBOR_SPAN,
    search=sefaria.search_corpus,
    fetch_passage=sefaria.fetch_passage,
) -> list[LexemeResult]:
    """Retrieve, widen to neighbouring segments, then drop restatements.

    Order matters: expansion first so the wider net is cast, deduplication
    second so anything the wider net caught twice is removed. Reversing them
    would re-admit duplicates through the neighbours.
    """
    results = []
    for lexeme in family.lexemes:
        hits, total = search(
            lexeme.term,
            world.corpus_filters,
            cache_dir,
            limit=hits_per_lexeme,
            field=lexeme.search_field,
        )
        if neighbor_span:
            hits = expand_with_neighbors(
                hits, lexeme.term, cache_dir,
                span=neighbor_span, fetch_passage=fetch_passage,
            )
        hits = drop_structural_segments(deduplicate_hits(hits))
        results.append(LexemeResult(lexeme, tuple(hits), total))
    return results


DEFAULT_MAX_OBJECTS_PER_HIT = 2


def pair_family(
    family: ObjectFamily,
    objects: list[CatalogObject],
    lexeme_results: list[LexemeResult],
    *,
    max_objects_per_hit: int = DEFAULT_MAX_OBJECTS_PER_HIT,
    reviewed: frozenset[tuple[str, str, str]] = frozenset(),
) -> list[WorldPairingCandidate]:
    """Join catalog objects to lexeme hits, capping redundant object fan-out.

    One passage beside six interchangeable drachms is one research question,
    not six. The pilot produced 60 of its 108 candidates that way, so the cap
    is applied per (lexeme, ref): the highest-scoring objects win, and the rest
    are simply not proposed.
    """
    grouped: dict[tuple[str, str], list[WorldPairingCandidate]] = {}
    for catalog_object in objects:
        for result in lexeme_results:
            if not result.lexeme.pairable:
                continue
            shared = set(catalog_object.matched_terms) & set(result.lexeme.museum_terms)
            if not shared:
                continue
            for hit in result.hits:
                exact = result.lexeme.term in hit.matched_forms
                text_points = 4 if exact else 2
                reasons = list(catalog_object.reasons)
                reasons.append(
                    f"Bavli {'exactly contains' if exact else 'lemmatizer matched'} "
                    f"'{result.lexeme.term}' ({result.lexeme.gloss})"
                )
                grouped.setdefault((result.lexeme.term, hit.ref), []).append(
                    WorldPairingCandidate(
                        family_slug=family.slug,
                        lexeme=result.lexeme,
                        object=catalog_object.object,
                        hit=hit,
                        score=catalog_object.score + text_points,
                        reasons=tuple(reasons),
                    )
                )

    pairings: list[WorldPairingCandidate] = []
    for competing in grouped.values():
        # Already-adjudicated pairings sort first and therefore survive the cap.
        # Every re-run of this project (v1 to v4) has destroyed review work by
        # letting a higher-scoring newcomer evict a reviewed pairing; the cap
        # still bounds the total, it just no longer decides *which* to keep.
        competing.sort(key=lambda item: (
            (item.object.key, item.hit.ref, item.lexeme.term) not in reviewed,
            -item.score, item.object.key,
        ))
        pairings.extend(competing[:max(0, max_objects_per_hit)])

    pairings.sort(key=lambda item: (
        -item.score, item.family_slug, item.object.key, item.hit.ref, item.lexeme.term
    ))
    return pairings


def _object_payload(item: CatalogObject) -> dict:
    obj = item.object
    return {
        "key": obj.key,
        "source": obj.source,
        "source_id": obj.source_id,
        "title": obj.title,
        "date_display": obj.date_display,
        "culture": obj.culture,
        "classification": obj.classification,
        "medium": obj.medium,
        "rights": obj.rights,
        "image_url": obj.image_url,
        "page_url": obj.page_url,
        "score": item.score,
        "matched_terms": list(item.matched_terms),
        "reasons": list(item.reasons),
        "place": {
            "scope": item.place_scope,
            "confidence": item.place_confidence,
            "evidence": item.place_evidence,
            "findspot_points": findspot_score(item.place_scope, item.place_confidence),
        },
    }


def _hit_payload(hit: sefaria.SearchHit) -> dict:
    return {
        "ref": hit.ref,
        "language": hit.language,
        "snippet": hit.snippet,
        "matched_forms": list(hit.matched_forms),
        "search_score": hit.score,
        "sefaria_url": f"https://www.sefaria.org/{hit.ref.replace(' ', '_')}",
    }


def build_payload(
    world: HistoricalWorld,
    family_runs: list[tuple[
        ObjectFamily,
        list[CatalogObject],
        list[LexemeResult],
        list[WorldPairingCandidate],
    ]],
    *,
    generated_at: str | None = None,
) -> dict:
    generated = generated_at or datetime.now(timezone.utc).isoformat()
    families = []
    all_object_keys: set[str] = set()
    all_refs: set[str] = set()
    place_scopes: dict[str, str] = {}
    pairing_count = 0
    for family, objects, lexeme_results, pairings in family_runs:
        all_object_keys.update(item.object.key for item in objects)
        place_scopes.update({item.object.key: item.place_scope for item in objects})
        for result in lexeme_results:
            all_refs.update(hit.ref for hit in result.hits)
        pairing_count += len(pairings)
        families.append({
            "slug": family.slug,
            "display": family.display,
            "objects": [_object_payload(item) for item in objects],
            "lexemes": [{
                "term": result.lexeme.term,
                "gloss": result.lexeme.gloss,
                "museum_terms": list(result.lexeme.museum_terms),
                "note": result.lexeme.note,
                "search_field": result.lexeme.search_field,
                "pairable": result.lexeme.pairable,
                "raw_total": result.raw_total,
                "hits": [_hit_payload(hit) for hit in result.hits],
            } for result in lexeme_results],
            "candidates": [{
                "id": (
                    f"{world.slug}::{pairing.family_slug}::{pairing.object.key}::"
                    f"{pairing.hit.ref}::{pairing.lexeme.term}"
                ),
                "score": pairing.score,
                "relationship": "unreviewed object-type lead",
                "reasons": list(pairing.reasons),
                "lexeme": {
                    "term": pairing.lexeme.term,
                    "gloss": pairing.lexeme.gloss,
                },
                "object_key": pairing.object.key,
                "text_ref": pairing.hit.ref,
            } for pairing in pairings],
        })
    return {
        "world": {
            "slug": world.slug,
            "title": world.title,
            "corpus": world.corpus,
            "start_year": world.start_year,
            "end_year": world.end_year,
            "culture_terms": list(world.culture_terms),
            "corpus_filters": list(world.corpus_filters),
        },
        "generated_at": generated,
        "status": "unreviewed discovery output; not approved for publication",
        "stats": {
            "families": len(families),
            "catalog_objects": len(all_object_keys),
            "unique_text_refs": len(all_refs),
            "pairing_candidates": pairing_count,
            # Distinct objects, not candidates: the same lamp appears in many
            # pairings and would otherwise inflate the Bavli-region count.
            "place_scopes": dict(sorted(Counter(place_scopes.values()).items())),
        },
        "families": families,
    }


def render_report(payload: dict) -> str:
    world = payload["world"]
    stats = payload["stats"]
    lines = [
        f"# {world['title']} — discovery report",
        "",
        f"**Status:** {payload['status']}",
        "",
        f"Generated `{payload['generated_at']}` from museum records dated "
        f"{world['start_year']}–{world['end_year']} and Sefaria's "
        f"{world['corpus']} corpus.",
        "",
        "## Pilot totals",
        "",
        f"- {stats['families']} object families",
        f"- {stats['catalog_objects']} distinct museum objects",
        f"- {stats['unique_text_refs']} distinct text references",
        f"- {stats['pairing_candidates']} unreviewed object–text candidates",
        "",
        "## Findspot of the selected objects",
        "",
        "`culture: Sasanian` is the harvest perimeter, not a Babylonian findspot. "
        "Place is now a scoring input, so an object dug at Ctesiphon in Mesopotamia "
        "outranks the same object type from Fars or Bactria. Counts are distinct "
        "objects, not candidates.",
        "",
    ]
    for scope, count in stats.get("place_scopes", {}).items():
        lines.append(
            f"- **{scope.replace('_', ' ')}:** {count} "
            f"({findspot_score(scope, 'medium'):+d} to score)"
        )
    lines.append("")
    for family in payload["families"]:
        lines.extend([
            f"## {family['display']}",
            "",
            f"{len(family['objects'])} catalog objects; "
            f"{len(family['candidates'])} proposed pairings.",
            "",
            "### Objects",
            "",
        ])
        if family["objects"]:
            for obj in family["objects"]:
                place = obj.get("place", {})
                findspot = (
                    f"{place.get('scope', 'unknown').replace('_', ' ')}"
                    + (f" — {place['evidence']}" if place.get("evidence") else "")
                )
                facts = " · ".join(item for item in (
                    obj["date_display"], obj["culture"], obj["medium"], findspot
                ) if item)
                lines.append(
                    f"- [{obj['title']}]({obj['page_url']}) — {facts} "
                    f"(score {obj['score']})"
                )
        else:
            lines.append("- No image-eligible catalog object survived this pass.")
        lines.extend(["", "### Corpus terms", ""])
        for lexeme in family["lexemes"]:
            refs = ", ".join(hit["ref"] for hit in lexeme["hits"])
            lines.append(
                f"- **{lexeme['term']}** ({lexeme['gloss']}): "
                f"{lexeme['raw_total']} indexed version hits; "
                f"review sample: {refs or 'none'}"
                + ("; **lexical review only, not paired**" if not lexeme["pairable"] else "")
            )
        lines.append("")
    lines.extend([
        "## Reading this output",
        "",
        "A candidate means that a museum object fits the configured historical "
        "field and object type, and a related lexeme occurs in a Bavli segment. "
        "It does not mean that the museum object illustrates that passage. "
        "Publication requires lexical, historical, and curatorial review.",
        "",
    ])
    return "\n".join(lines)


def pilot_summary(payload: dict) -> dict:
    """Public-safe progress metadata; deliberately excludes candidate content."""
    return {
        "slug": payload["world"]["slug"],
        "title": payload["world"]["title"],
        "generated_at": payload["generated_at"],
        "status": "Pilot run complete; lexical and curatorial review underway",
        "stats": dict(payload["stats"]),
    }
