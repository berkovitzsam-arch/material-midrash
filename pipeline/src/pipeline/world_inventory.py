"""Inventory-first museum census for a bounded historical world.

Unlike ``world_discovery``, this stage never begins with text lexemes or a
handwritten list of object families. It harvests the whole date/culture
perimeter, normalizes the collection's own object metadata, collapses known
structural record fragments, and only then reports material families that can
be taken to the target corpus.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import re
from pathlib import Path

from pipeline.models import MuseumObject
from pipeline import rights
from pipeline.sources import aic, cleveland, met
from pipeline.worlds import HistoricalWorld


@dataclass(frozen=True)
class MaterialFamily:
    slug: str
    display: str
    pilot_coverage: str
    terms: tuple[str, ...]
    classification_terms: tuple[str, ...] = ()


@dataclass(frozen=True)
class PlaceAssessment:
    scope: str
    confidence: str
    evidence: str


@dataclass(frozen=True)
class EnrichmentResult:
    objects: tuple[MuseumObject, ...]
    refreshed: tuple[MuseumObject, ...]
    removed_keys: tuple[str, ...]
    failed_keys: tuple[str, ...]


# These are object-side normalization buckets, not proposed textual matches.
# Their terms come from the titles/object names and classifications present in
# the bounded Sasanian inventory. Specific families precede generic fallbacks.
MATERIAL_FAMILIES = (
    MaterialFamily(
        "money-measurement", "Money and measurement", "covered",
        ("coin", "drachm", "drachma", "obol", "weight", "balance", "weighing scale"),
        ("coin",),
    ),
    MaterialFamily(
        "seals-writing", "Seals, writing, and documents", "covered",
        ("stamp seal", "ring seal", "seal with", "sealing", "ostracon", "ostrakon",
         "inscribed pebble", "inscription"),
        ("stamp seals", "sealings",),
    ),
    MaterialFamily(
        "lighting", "Lamps and lighting", "covered",
        ("lamp", "candelabrum", "lantern"),
    ),
    MaterialFamily(
        "games-play", "Games and play", "missed",
        ("chessman", "possibly a chessman", "die", "doll"),
    ),
    MaterialFamily(
        "medicine-grooming", "Medicine and grooming", "missed",
        ("medicine dropper", "dropper", "earspoon", "mirror", "palette"),
    ),
    MaterialFamily(
        "weapons-armor", "Weapons and armor", "missed",
        ("arrowhead", "spear", "sword", "scabbard", "knife blade", "armor"),
    ),
    MaterialFamily(
        "transport-equestrian", "Transport and equestrian equipment", "missed",
        ("horse bit", "cavesson", "harness", "equestrian", "bell"),
        ("equestrian",),
    ),
    MaterialFamily(
        "architecture-built-environment", "Architecture and built environment", "missed",
        ("archivolt", "wall decoration", "wall panel", "wall painting", "frieze",
         "glazed brick", "drain pipe", "grill fragment", "colonette"),
        ("architectural", "stucco-reliefs", "stucco-paintings"),
    ),
    MaterialFamily(
        "amulets-ritual", "Amulets and ritual objects", "missed",
        ("amulet", "scepter", "fire altar intaglio", "staff with herakles"),
    ),
    MaterialFamily(
        "dress-textiles", "Dress and textiles", "partial",
        ("textile", "silk", "costume", "garment", "cloak", "tunic", "footwear", "shoe", "sandal"),
        ("textile", "textiles", "costumes"),
    ),
    MaterialFamily(
        "personal-adornment", "Jewelry and personal adornment", "partial",
        ("bead", "pendant", "pin", "ring", "buckle", "bracelet", "earring",
         "button", "ornament", "jewelry", "neck ring", "piece of gold"),
        ("ornaments",),
    ),
    MaterialFamily(
        "tools-work", "Tools, work, and household equipment", "missed",
        ("key", "fork", "ladle", "needle", "spoon", "whetstone", "mortar",
         "pestle", "rake", "sickle", "instrument", "loom weight", "bread stand",
         "whorl", "stand", "handle", "flint"),
        ("implements",),
    ),
    MaterialFamily(
        "food-storage-vessels", "Food, drink, and storage vessels", "covered",
        ("bowl", "jar", "jug", "pitcher", "bottle", "pot", "dish", "vessel", "cup",
         "goblet", "plate", "ewer", "rhyton", "vase", "basin", "homreh",
         "pan", "lid", "sherd"),
        ("vessels", "ceramic", "glass"),
    ),
    MaterialFamily(
        "images-sculpture", "Images, sculpture, and decoration", "missed",
        ("figurine", "plaque", "relief", "sculpture", "roundel", "head of",
         "seated figure", "quadruped", "ibex", "mosaic fragment", "panel"),
        ("reliefs", "sculpture", "paintings"),
    ),
    MaterialFamily(
        "uncatalogued-fragments", "Unclassified objects and fragments", "missed",
        (), (),
    ),
)

_FAMILY_BY_SLUG = {family.slug: family for family in MATERIAL_FAMILIES}
_IRAN_TERMS = ("iran", "persia", "fars", "qasr-i abu nasr", "qazvin")
_ELSEWHERE_TERMS = ("bactria", "central asia", "afghanistan", "greece", "kabul")
_FRAGMENT_TERMS = re.compile(r"\b(fragment|fragments|sherd|sherds|rim fragment)\b", re.I)
_SPACE = re.compile(r"[^a-z0-9]+")

_TYPE_PATTERNS = (
    ("stamp seal", ("stamp seal",)),
    ("sealing", ("sealing",)),
    ("amulet", ("amulet",)),
    ("coin", ("drachm", "drachma", "obol", "coin")),
    ("textile", ("textile",)),
    ("lamp", ("lamp",)),
    ("bowl", ("bowl",)),
    ("jar", ("jar", "homreh")),
    ("jug or pitcher", ("jug", "pitcher", "ewer")),
    ("bottle", ("bottle",)),
    ("dish or plate", ("dish", "plate")),
    ("other vessel", ("vessel", "rhyton", "goblet", "cup", "pot", "vase", "basin")),
    ("equestrian equipment", ("horse bit", "cavesson", "harness", "equestrian")),
    ("jewelry", ("bead", "pendant", "ring", "bracelet", "earring", "buckle", "pin")),
    ("weapon", ("arrowhead", "spear", "sword", "armor", "knife blade")),
    ("inscribed object", ("inscription", "inscribed pebble", "ostracon", "ostrakon")),
    ("intaglio", ("intaglio",)),
    ("architectural element", ("wall decoration", "wall panel", "archivolt", "brick", "frieze")),
    ("game piece", ("chessman", "die", "doll")),
    ("tool or implement", ("key", "needle", "spoon", "fork", "mortar", "pestle", "rake", "sickle")),
    ("sculpture or relief", ("figurine", "plaque", "relief", "sculpture", "roundel", "figure")),
)


# Sub-family refinement within an already-assigned material family. The parent
# family is decided by ``classify_object`` and never changes here; a rule only
# NAMES the object more precisely so a configured lexeme's museum terms can
# reach it. Each rule is ``(sub_family, primary_terms, medium_terms)``: primary
# terms match against what NAMES the object (object name, the part of the title
# before any colon, classification); medium terms match only the medium, for
# materials like stucco that are themselves the type evidence. Rules are
# checked in order, most specific first, and every term is word-boundary
# anchored at both ends with only a plural suffix allowed.
_SUBFAMILY_RULES: dict[str, tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...]] = {
    "personal-adornment": (
        ("necklace", ("necklace", "neck ring"), ()),
        ("earring", ("earring",), ()),
        ("bracelet", ("bracelet", "armlet", "anklet"), ()),
        ("ring", ("finger ring", "signet ring", "ring"), ()),
        ("pendant", ("pendant",), ()),
        ("bead", ("bead",), ()),
        ("button", ("button",), ()),
        ("buckle", ("buckle",), ()),
        ("pin", ("pin",), ()),
        ("inlay", ("inlay",), ()),
    ),
    "architecture-built-environment": (
        ("brick", ("brick",), ()),
        ("lintel", ("lintel",), ()),
        ("doorway", ("door socket", "doorjamb", "doorway", "door"), ()),
        ("window", ("window screen", "window grille", "window", "grill"), ()),
        ("pipe", ("drain pipe", "pipe", "conduit", "spout"), ()),
        ("flooring", ("flooring", "floor tile", "pavement"), ()),
        ("wall painting", ("wall painting",), ()),
        ("frieze", ("frieze",), ()),
        ("column", ("colonette", "capital", "pillar", "pilaster", "column"), ()),
        ("moulding", ("archivolt", "moulding", "molding"), ()),
        ("stucco relief", ("wall decoration", "wall panel", "relief"), ("stucco",)),
    ),
    "weapons-armor": (
        ("arrowhead", ("arrowhead",), ()),
        ("spearhead", ("spearhead", "spear"), ()),
        ("sword", ("sword", "dagger"), ()),
        ("knife blade", ("knife blade",), ()),
        ("scabbard", ("scabbard",), ()),
        ("armor", ("armor", "mail"), ()),
    ),
    "medicine-grooming": (
        ("dropper", ("medicine dropper", "dropper"), ()),
        ("earspoon", ("earspoon",), ()),
        ("mirror", ("mirror",), ()),
        ("palette", ("palette",), ()),
        ("cosmetic vessel", ("cosmetic", "kohl"), ()),
    ),
    "games-play": (
        ("chessman", ("chessman",), ()),
        ("die", ("die", "dice"), ()),
        ("doll", ("doll",), ()),
        ("game piece", ("game piece", "gaming piece"), ()),
    ),
    "tools-work": (
        ("loom weight", ("loom weight",), ()),
        ("spindle whorl", ("whorl",), ()),
        ("bread stand", ("bread stand",), ()),
        ("ladle", ("ladle",), ()),
        ("spoon", ("spoon",), ()),
        ("needle", ("needle",), ()),
        ("key", ("key",), ()),
        ("pestle", ("pestle",), ()),
        ("mortar", ("mortar",), ()),
        ("handle", ("handle",), ()),
        ("whetstone", ("whetstone",), ()),
    ),
    "images-sculpture": (
        ("figurine", ("figurine",), ()),
        ("mosaic", ("mosaic",), ()),
        ("relief", ("relief",), ()),
        ("roundel", ("roundel",), ()),
        ("plaque", ("plaque",), ()),
        ("bust", ("bust",), ()),
        ("head", ("head of", "head"), ()),
        ("figure", ("figure",), ()),
        ("statue", ("statue",), ()),
        ("sculpture", ("sculpture",), ()),
    ),
}

def _naming_blob(obj: MuseumObject) -> str:
    """What NAMES the object: object name, the title's naming part, classification.

    A museum title describes what is DEPICTED after the colon ("Drachm: Bust of
    Hormizd II Wearing Crown" is a coin, not a crown), so only the part before
    the first colon is trusted - the same convention world_discovery applies
    when matching lexemes to objects.
    """
    naming_part = (obj.title or "").split(":", 1)[0]
    return _normal(f"{obj.object_name} {naming_part} {obj.classification}")


def _names_term(blob: str, term: str) -> bool:
    normalized = _normal(term)
    if not normalized:
        return False
    return re.search(
        rf"\b{re.escape(normalized)}(?:e?s)?\b", blob
    ) is not None


def classify_subfamily(obj: MuseumObject) -> str | None:
    """Refine an object within its parent family; None keeps the family generic.

    Deterministic and table-driven (_SUBFAMILY_RULES). Never changes the parent
    family, never touches place data, and returns None on anything the table
    does not recognize - including records with empty metadata fields.
    """
    rules = _SUBFAMILY_RULES.get(classify_object(obj).slug)
    if not rules:
        return None
    blob = _naming_blob(obj)
    medium = _normal(obj.medium)
    if not blob and not medium:
        return None
    for sub_family, primary_terms, medium_terms in rules:
        if any(_names_term(blob, term) for term in primary_terms):
            return sub_family
        if medium and any(_names_term(medium, term) for term in medium_terms):
            return sub_family
    return None


def _normal(value: str) -> str:
    return _SPACE.sub(" ", (value or "").casefold()).strip()


def _contains_term(blob: str, term: str) -> bool:
    normalized = _normal(term)
    return bool(re.search(rf"\b{re.escape(normalized)}\b", blob))


def classify_object(obj: MuseumObject) -> MaterialFamily:
    name_blob = _normal(obj.object_name)
    title_blob = _normal(obj.title)
    class_blob = _normal(obj.classification)
    if _contains_term(f"{name_blob} {title_blob}", "loom weight"):
        return _FAMILY_BY_SLUG["tools-work"]
    # A fragment title may foreground a handle while the museum's object name
    # still identifies the vessel it belongs to. Let that specific structured
    # field beat the generic fragment word, while keeping descriptive titles
    # authoritative for everything else.
    vessel_names = ("bowl", "jar", "jug", "pitcher", "bottle", "dish", "vessel", "cup")
    if _contains_term(title_blob, "handle") and any(
        _contains_term(name_blob, term) for term in vessel_names
    ):
        return _FAMILY_BY_SLUG["food-storage-vessels"]
    for family in MATERIAL_FAMILIES[:-1]:
        if any(_contains_term(title_blob, term) for term in family.terms):
            return family
    if name_blob:
        for family in MATERIAL_FAMILIES[:-1]:
            if any(_contains_term(name_blob, term) for term in family.terms):
                return family
    for family in MATERIAL_FAMILIES[:-1]:
        if any(_contains_term(class_blob, term) for term in family.classification_terms):
            return family
    return MATERIAL_FAMILIES[-1]


def canonical_object_type(obj: MuseumObject) -> str:
    blob = _normal(f"{obj.object_name} {obj.title}")
    for display, terms in _TYPE_PATTERNS:
        if any(_contains_term(blob, term) for term in terms):
            return display
    candidate = _normal(obj.object_name or obj.title or obj.classification)
    return candidate or "unclassified"


# Which fields carried the match decides how much the match is worth. A record
# whose only place datum is the modern country ("Iran") is far weaker evidence
# of a findspot than one naming a dig ("Qasr-i Abu Nasr").
_SPECIFIC_PLACE_FIELDS = ("city", "subregion", "locale", "locus", "excavation")


# --- Dynastic-attribution evidence (the weakest place tier) -----------------
#
# Cleveland records Egypt provenance ONLY inside culture strings ("Egypt,
# Fatimid period, Caliphate of al-Mustansir") with every geography field empty,
# so those records scored `unknown` despite carrying real period-place
# evidence. The rules are deliberately conservative, because the standing
# invariant is that CULTURE IS NOT A FINDSPOT (`culture: Sasanian` must never
# imply Mesopotamia):
#   * fires ONLY when no normalized place field exists at all - a recorded
#     findspot always wins;
#   * requires an explicit country word AND a recognized post-antique Islamic
#     dynasty from the table below;
#   * exactly one country word must occur - "Egypt or Syria" attributes
#     nothing - but an "or" between caliph names or periods ("Caliphate of
#     al-Musta'li or al-Amir") does not block, because the country is stated
#     once and unambiguously;
#   * Sasanian and other pre-Islamic/ancient dynasties are NOT in the table and
#     can never derive a place;
#   * the result is its own scope (`culture_derived_place`, confidence low) -
#     it is never any world's perimeter scope and scores 0 in discovery until
#     deliberately calibrated there.

_COUNTRY_TERMS = (
    ("egypt", "Egypt"),
    ("syria", "Syria"),
    ("iraq", "Iraq"),
    ("iran", "Iran"),
    ("spain", "Spain"),
    ("morocco", "Morocco"),
    ("tunisia", "Tunisia"),
    ("yemen", "Yemen"),
)

_DYNASTY_NOTES = (
    ("fatimid", "Fatimid (ruled from Cairo)"),
    ("ayyubid", "Ayyubid (ruled both Egypt and Syria)"),
    ("tulunid", "Tulunid (ruled from Egypt)"),
    ("ikhshidid", "Ikhshidid (ruled from Egypt)"),
    ("mamluk", "Mamluk (ruled from Cairo)"),
    ("abbasid", "Abbasid (ruled from Baghdad)"),
    ("umayyad", "Umayyad (ruled both Iberia and Syria)"),
    ("almohad", "Almohad (Maghreb)"),
    ("almoravid", "Almoravid (Maghreb)"),
    ("zangid", "Zangid (northern Mesopotamia/Syria)"),
    ("zengid", "Zengid (northern Mesopotamia/Syria)"),
)


def _culture_derived_place(obj: MuseumObject) -> PlaceAssessment | None:
    """Derive a WEAK place from 'Country, Dynasty period' culture strings."""
    culture = _normal(obj.culture)
    if not culture:
        return None
    country_hits = [
        label for token, label in _COUNTRY_TERMS if _contains_term(culture, token)
    ]
    if len(country_hits) != 1:  # "Egypt or Syria" attributes nothing
        return None
    country = country_hits[0]
    dynasty = next(
        (note for token, note in _DYNASTY_NOTES if _contains_term(culture, token)),
        None,
    )
    if not dynasty:
        return None
    return PlaceAssessment(
        "culture_derived_place",
        "low",
        f'Culture-derived place (weak evidence; not a recorded findspot): '
        f'"{obj.culture}" — country {country}; dynastic attribution: {dynasty}',
    )


def _specificity(obj: MuseumObject, matched_terms: list[str]) -> str:
    for field in _SPECIFIC_PLACE_FIELDS:
        value = _normal(getattr(obj, field, ""))
        if value and any(_contains_term(value, term) for term in matched_terms):
            return "medium"
    return "low"


def assess_place(world: HistoricalWorld, obj: MuseumObject) -> PlaceAssessment:
    blob = _normal(obj.place_blob)
    if not blob:
        derived = _culture_derived_place(obj)
        if derived is not None:
            return derived
        return PlaceAssessment("unknown", "none", "No findspot or place recorded")
    target_hits = [term for term in world.target_place_terms if _contains_term(blob, term)]
    iran_hits = [term for term in _IRAN_TERMS if _contains_term(blob, term)]
    if target_hits and iran_hits and " or " in f" {blob} ":
        return PlaceAssessment(
            "ambiguous", "low", f"Broad alternative attribution: {obj.place_blob}"
        )
    if target_hits:
        confidence = "high" if any(
            _contains_term(_normal(obj.subregion), term)
            or _contains_term(_normal(obj.locale), term)
            for term in world.target_place_terms
        ) else "medium"
        return PlaceAssessment(world.place_scope_label, confidence, obj.place_blob)
    if iran_hits:
        return PlaceAssessment(
            "iranian_plateau", _specificity(obj, iran_hits), obj.place_blob
        )
    elsewhere_hits = [term for term in _ELSEWHERE_TERMS if _contains_term(blob, term)]
    if elsewhere_hits:
        return PlaceAssessment(
            "elsewhere", _specificity(obj, elsewhere_hits), obj.place_blob
        )
    return PlaceAssessment("other_recorded_place", "low", obj.place_blob)


def record_group_key(obj: MuseumObject) -> str:
    """Collapse museum parent records and separately cataloged object faces."""
    if obj.source == "cleveland":
        accession = (obj.page_url or obj.accession_number or obj.source_id)
        accession = accession.rstrip("/").rsplit("/", 1)[-1]
        accession = re.sub(r"\.[a-z]$", "", accession, flags=re.I)
        return f"cleveland:{accession}"
    return obj.key


def enrich_inventory(
    objects: list[MuseumObject],
    cache_dir: Path,
    *,
    hydrators=None,
) -> EnrichmentResult:
    hydrators = hydrators or {
        "met": met.hydrate_object,
        "cleveland": cleveland.hydrate_object,
        "aic": aic.hydrate_object,
    }
    enriched: list[MuseumObject] = []
    refreshed: list[MuseumObject] = []
    removed: list[str] = []
    failures: list[str] = []
    for obj in objects:
        hydrate = hydrators.get(obj.source)
        if hydrate is None:
            enriched.append(obj)
            continue
        try:
            result = hydrate(obj, cache_dir)
        except Exception:  # one unavailable catalog record must not erase the census
            enriched.append(obj)
            failures.append(obj.key)
            continue
        if result is None:
            removed.append(obj.key)
            continue
        enriched.append(result)
        refreshed.append(result)
    return EnrichmentResult(
        tuple(enriched), tuple(refreshed), tuple(removed), tuple(failures)
    )


def _representative(group: list[MuseumObject], world: HistoricalWorld) -> MuseumObject:
    return sorted(group, key=lambda obj: (
        assess_place(world, obj).scope != world.place_scope_label,
        bool(_FRAGMENT_TERMS.search(obj.title or "")),
        bool(re.search(r"\.[a-z]$", (obj.page_url or "").rstrip("/"), re.I)),
        not bool(obj.image_url),
        -len(obj.title or ""),
        obj.key,
    ))[0]


def _object_payload(
    obj: MuseumObject,
    group: list[MuseumObject],
    world: HistoricalWorld,
) -> dict:
    family = classify_object(obj)
    place = assess_place(world, obj)
    warnings = []
    if obj.source == "aic" and "sasan" in obj.culture.casefold() and "greece" in obj.place_blob.casefold():
        warnings.append("cultural attribution conflicts with recorded place")
    return {
        "key": obj.key,
        "member_keys": [member.key for member in group],
        "record_count": len(group),
        "source": obj.source,
        "source_id": obj.source_id,
        "accession_number": obj.accession_number,
        "title": obj.title,
        "object_name": obj.object_name,
        "object_type": canonical_object_type(obj),
        "family": family.slug,
        "sub_family": classify_subfamily(obj),
        "pilot_coverage": family.pilot_coverage,
        "is_fragment": bool(_FRAGMENT_TERMS.search(obj.title or "")),
        "date_display": obj.date_display,
        "start_year": obj.start_year,
        "end_year": obj.end_year,
        "culture": obj.culture,
        "classification": obj.classification,
        "medium": obj.medium,
        "dimensions": obj.dimensions,
        "place": {
            "scope": place.scope,
            "confidence": place.confidence,
            "evidence": place.evidence,
            "geography_type": obj.geography_type,
            "city": obj.city,
            "country": obj.country,
            "region": obj.region,
            "subregion": obj.subregion,
            "locale": obj.locale,
            "locus": obj.locus,
            "excavation": obj.excavation,
        },
        "metadata_warnings": warnings,
        "rights": obj.rights,
        "rights_tier": rights.tier(obj.rights),
        "credit_line": obj.credit_line,
        "image_url": obj.image_url,
        "page_url": obj.page_url,
    }


def build_payload(
    world: HistoricalWorld,
    objects: list[MuseumObject],
    *,
    generated_at: str | None = None,
    refresh_failures: tuple[str, ...] = (),
    rights_removed: tuple[str, ...] = (),
) -> dict:
    generated = generated_at or datetime.now(timezone.utc).isoformat()
    groups: dict[str, list[MuseumObject]] = defaultdict(list)
    for obj in objects:
        groups[record_group_key(obj)].append(obj)
    representatives = [
        _representative(group, world) for _, group in sorted(groups.items())
    ]
    payload_objects = [
        _object_payload(obj, groups[record_group_key(obj)], world)
        for obj in representatives
    ]
    payload_objects.sort(key=lambda item: (
        item["family"], item["object_type"], item["title"].casefold(), item["key"]
    ))

    family_counts = Counter(item["family"] for item in payload_objects)
    type_counts: dict[str, Counter] = defaultdict(Counter)
    subfamily_counts: dict[str, Counter] = defaultdict(Counter)
    for item in payload_objects:
        type_counts[item["family"]][item["object_type"]] += 1
        if item["sub_family"]:
            subfamily_counts[item["family"]][item["sub_family"]] += 1
    source_counts = Counter(obj.source for obj in objects)
    rights_counts = Counter(rights.tier(obj.rights) for obj in objects)
    place_counts = Counter(item["place"]["scope"] for item in payload_objects)
    classification_counts = Counter(obj.classification or "Unclassified" for obj in objects)
    families = []
    for family in MATERIAL_FAMILIES:
        count = family_counts[family.slug]
        if not count:
            continue
        samples = [item for item in payload_objects if item["family"] == family.slug]
        samples.sort(key=lambda item: (
            item["place"]["scope"] != world.place_scope_label,
            item["is_fragment"],
            not bool(item["image_url"]),
            item["title"].casefold(),
        ))
        sample_keys = []
        seen_types = set()
        for sample in samples:
            if sample["object_type"] in seen_types:
                continue
            sample_keys.append(sample["key"])
            seen_types.add(sample["object_type"])
            if len(sample_keys) == 5:
                break
        if len(sample_keys) < 5:
            for sample in samples:
                if sample["key"] not in sample_keys:
                    sample_keys.append(sample["key"])
                if len(sample_keys) == 5:
                    break
        families.append({
            "slug": family.slug,
            "display": family.display,
            "pilot_coverage": family.pilot_coverage,
            "count": count,
            "object_types": [
                {"type": name, "count": n}
                for name, n in type_counts[family.slug].most_common()
            ],
            "sub_families": [
                {"sub_family": name, "count": n}
                for name, n in subfamily_counts[family.slug].most_common()
            ],
            "sample_keys": sample_keys,
        })
    families.sort(key=lambda item: (-item["count"], item["display"]))
    uncovered = [
        {"slug": item["slug"], "display": item["display"], "count": item["count"],
         "coverage": item["pilot_coverage"]}
        for item in families if item["pilot_coverage"] != "covered"
    ]
    return {
        "world": {
            "slug": world.slug,
            "title": world.title,
            "start_year": world.start_year,
            "end_year": world.end_year,
            "culture_terms": list(world.culture_terms),
            "target_place_terms": list(world.target_place_terms),
        },
        "generated_at": generated,
        "status": "research inventory; no object-text link is implied or approved",
        "method": "complete date-and-culture harvest, then object-side classification; no Sefaria terms used",
        "stats": {
            "harvested_records": len(objects) + len(rights_removed),
            "raw_records": len(objects),
            "catalog_groups": len(payload_objects),
            "collapsed_structural_records": len(objects) - len(payload_objects),
            "fragments": sum(item["is_fragment"] for item in payload_objects),
            "image_ready": sum(
                bool(item["image_url"])
                and not rights.publication_errors(
                    item["rights"],
                    publication_mode="noncommercial",
                    credit_line=item["credit_line"],
                    page_url=item["page_url"],
                )
                for item in payload_objects
            ),
            "sources": dict(sorted(source_counts.items())),
            "rights_tiers": dict(sorted(rights_counts.items())),
            "place_scopes": dict(sorted(place_counts.items())),
            "refresh_failures": len(refresh_failures),
            "rights_removed": len(rights_removed),
            "sub_typed_groups": sum(
                bool(item["sub_family"]) for item in payload_objects
            ),
        },
        "raw_classifications": [
            {"classification": name, "count": count}
            for name, count in classification_counts.most_common()
        ],
        "families": families,
        "coverage_gaps": uncovered,
        "refresh_failure_keys": list(refresh_failures),
        "rights_removed_keys": list(rights_removed),
        "objects": payload_objects,
    }


def render_report(payload: dict) -> str:
    world = payload["world"]
    stats = payload["stats"]
    by_key = {item["key"]: item for item in payload["objects"]}
    lines = [
        f"# {world['title']} — inventory-first census",
        "",
        f"**Status:** {payload['status']}",
        "",
        "This pass reversed the discovery direction. It harvested every museum record in the "
        "configured date-and-culture perimeter before looking at object names; Sefaria and the "
        "pilot lexeme list were not used to select records.",
        "",
        "## Census",
        "",
        f"- {stats['harvested_records']} source records harvested; "
        f"{stats['raw_records']} retained in the research inventory → {stats['catalog_groups']} catalog groups",
        f"- {stats['collapsed_structural_records']} structural child/face records collapsed",
        f"- {stats['fragments']} groups explicitly cataloged as fragments or sherds",
        f"- {stats['image_ready']} groups have an image publishable in the noncommercial build",
        f"- {stats['rights_removed']} source records failed the live rights gate and were excluded",
        f"- {stats['refresh_failures']} source records were unavailable during live refresh and remain flagged",
        f"- Sources: " + ", ".join(f"{name} {count}" for name, count in stats['sources'].items()),
        "",
        "## Geography is evidence, not culture",
        "",
        f"`culture: {world['culture_terms'][0]}` defines the broad harvest but does not "
        "establish a Babylonian findspot. "
        "Only normalized museum place fields determine the scopes below.",
        "",
    ]
    for scope, count in stats["place_scopes"].items():
        lines.append(f"- **{scope.replace('_', ' ')}:** {count}")
    lines.extend([
        "",
        "## Collection-derived material families",
        "",
        "| Family | Groups | Six-family pilot | Most common normalized types | Most common sub-families |",
        "|---|---:|---|---|---|",
    ])
    for family in payload["families"]:
        types = ", ".join(
            f"{item['type']} ({item['count']})" for item in family["object_types"][:4]
        )
        subs = ", ".join(
            f"{item['sub_family']} ({item['count']})"
            for item in family.get("sub_families", [])[:4]
        ) or "—"
        lines.append(
            f"| {family['display']} | {family['count']} | {family['pilot_coverage']} "
            f"| {types} | {subs} |"
        )
    lines.extend([
        "",
        f"Sub-family refinement names objects within a family from museum metadata; "
        f"{stats['sub_typed_groups']} of {stats['catalog_groups']} groups carry one, and the "
        "parent family is unchanged in every case.",
        "",
        "",
        "## What the six-family pilot missed",
        "",
    ])
    for gap in payload["coverage_gaps"]:
        lines.append(
            f"- **{gap['display']}** — {gap['count']} catalog groups; {gap['coverage']} coverage"
        )
    lines.extend(["", "## Representative objects by family", ""])
    for family in payload["families"]:
        lines.extend([f"### {family['display']}", ""])
        for key in family["sample_keys"]:
            item = by_key[key]
            place = item["place"]["evidence"]
            suffix = " · ".join(part for part in (
                item["date_display"], item["medium"], place
            ) if part)
            lines.append(f"- [{item['title']}]({item['page_url']}) — {suffix}")
        lines.append("")
    lines.extend([
        "## Interpretation boundary",
        "",
        "These are museum inventory categories, not historical claims and not object–text "
        "pairings. The next discovery stage may search the Bavli for these newly exposed object "
        "types, but provenance, lexical sense, textual layer, and scholarly support still require "
        "review before publication.",
        "",
    ])
    return "\n".join(lines)
