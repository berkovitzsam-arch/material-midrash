"""The concept spine: the hand-written list of things this project is about.

labels_* are query sets, not display names. The Met's search returns an
Egyptian Book of the Dead for "menorah", and Europeana files a seder plate
under "Seder-Teller" - one label per concept finds neither.
"""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Concept:
    slug: str
    display_en: str
    display_he: str
    labels_en: tuple[str, ...]
    labels_he: tuple[str, ...]
    labels_eu: tuple[str, ...]
    sefaria_topics: tuple[str, ...]
    refs: tuple[str, ...]
    aat: str
    layers: tuple[str, ...]
    portions: tuple[str, ...]

    def all_labels(self) -> tuple[str, ...]:
        seen: list[str] = []
        for label in (*self.labels_en, *self.labels_he, *self.labels_eu):
            if label not in seen:
                seen.append(label)
        return tuple(seen)

    @property
    def aat_url(self) -> str:
        return f"http://vocab.getty.edu/page/aat/{self.aat}" if self.aat else ""


def load(path: Path) -> list[Concept]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        Concept(
            slug=entry["slug"],
            display_en=entry["display_en"],
            display_he=entry["display_he"],
            labels_en=tuple(entry.get("labels_en", [])),
            labels_he=tuple(entry.get("labels_he", [])),
            labels_eu=tuple(entry.get("labels_eu", [])),
            sefaria_topics=tuple(entry.get("sefaria_topics", [])),
            refs=tuple(entry.get("refs", [])),
            aat=entry.get("aat", ""),
            layers=tuple(entry.get("layers", [])),
            portions=tuple(entry.get("portions", [])),
        )
        for entry in payload
    ]


def validate(items: list[Concept]) -> list[str]:
    """Human-readable problems; empty list means the spine is sound."""
    problems: list[str] = []
    seen: set[str] = set()

    for concept in items:
        if concept.slug in seen:
            problems.append(f"duplicate slug: {concept.slug}")
        seen.add(concept.slug)

        if not concept.refs:
            problems.append(f"{concept.slug}: no refs")
        if not concept.labels_en:
            problems.append(f"{concept.slug}: no English labels")
        if not concept.labels_eu:
            problems.append(f"{concept.slug}: no labels_eu (Europeana needs them)")
        if not concept.portions:
            problems.append(f"{concept.slug}: no portions")

    return problems
