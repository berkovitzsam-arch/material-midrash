"""Configuration for historical-world discovery pilots.

A world is deliberately narrower than a person or a topic: it names a corpus,
a date range, a museum metadata perimeter, and curated lexical bridges between
museum object names and the corpus's original languages.
"""

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class Lexeme:
    term: str
    gloss: str
    museum_terms: tuple[str, ...]
    note: str = ""
    search_field: str = "exact"
    pairable: bool = True


@dataclass(frozen=True)
class ObjectFamily:
    slug: str
    display: str
    lexemes: tuple[Lexeme, ...]
    # Terms that disqualify an object from this family even when one of its
    # museum terms matches. The generic-term trap has now bitten four times;
    # this is the explicit, reviewable lever for it. 'bowl' matching
    # "Incantation bowl" pulled Babylonian magic bowls into tableware and
    # displaced the plain Ctesiphon bowl from the ruling about inverting one
    # over a lamp.
    exclude_terms: tuple[str, ...] = ()

    @property
    def museum_terms(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(
            term
            for lexeme in self.lexemes
            for term in lexeme.museum_terms
        ))


@dataclass(frozen=True)
class HistoricalWorld:
    slug: str
    title: str
    corpus: str
    start_year: int
    end_year: int
    culture_terms: tuple[str, ...]
    corpus_filters: tuple[str, ...]
    families: tuple[ObjectFamily, ...]
    target_place_terms: tuple[str, ...] = ()
    # Label assess_place gives records inside this world's target perimeter.
    # Defaults to 'bavli_region' so every stored Bavli artifact stays valid;
    # worlds that declare in_perimeter_scope_label in their config get their
    # own label ('in_perimeter' for the Rambam). Read place.evidence rather
    # than trusting the label's wording.
    place_scope_label: str = "bavli_region"


DEFAULT_PERIMETER_SCOPE_LABEL = "bavli_region"


def load(path: Path | str) -> HistoricalWorld:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    families = tuple(
        ObjectFamily(
            slug=family["slug"],
            display=family["display"],
            exclude_terms=tuple(family.get("exclude_terms", ())),
            lexemes=tuple(Lexeme(
                term=lexeme["term"],
                gloss=lexeme["gloss"],
                museum_terms=tuple(lexeme["museum_terms"]),
                note=lexeme.get("note", ""),
                search_field=lexeme.get("search_field", "exact"),
                pairable=bool(lexeme.get("pairable", True)),
            ) for lexeme in family["lexemes"]),
        )
        for family in raw["families"]
    )
    return HistoricalWorld(
        slug=raw["slug"],
        title=raw["title"],
        corpus=raw["corpus"],
        start_year=int(raw["start_year"]),
        end_year=int(raw["end_year"]),
        culture_terms=tuple(raw["culture_terms"]),
        corpus_filters=tuple(raw["corpus_filters"]),
        families=families,
        target_place_terms=tuple(raw.get("target_place_terms", ())),
        place_scope_label=(
            raw.get("in_perimeter_scope_label") or DEFAULT_PERIMETER_SCOPE_LABEL
        ),
    )


def validate(world: HistoricalWorld) -> list[str]:
    problems: list[str] = []
    if not world.slug:
        problems.append("slug is required")
    if world.start_year > world.end_year:
        problems.append("start_year must not be after end_year")
    if not world.culture_terms:
        problems.append("at least one culture term is required")
    if not world.corpus_filters:
        problems.append("at least one corpus filter is required")
    if not world.families:
        problems.append("at least one object family is required")
    if not world.place_scope_label.strip():
        problems.append("place_scope_label must not be empty")

    family_slugs = [family.slug for family in world.families]
    if len(family_slugs) != len(set(family_slugs)):
        problems.append("object family slugs must be unique")
    for family in world.families:
        if not family.lexemes:
            problems.append(f"{family.slug}: at least one lexeme is required")
        for lexeme in family.lexemes:
            if not lexeme.term.strip() or not lexeme.museum_terms:
                problems.append(
                    f"{family.slug}: every lexeme needs a term and museum terms"
                )
            if lexeme.search_field not in {"exact", "naive_lemmatizer"}:
                problems.append(
                    f"{family.slug}: unsupported search field "
                    f"'{lexeme.search_field}'"
                )
    return problems
