"""Pleiades gazetteer of ancient places. No API key.

Ancient and modern place names overlap badly - Ctesiphon, Babylonia,
Mesopotamia, and Iran all describe the region a claim about Sasanian silver
concerns, and museum records pick whichever their cataloguer preferred.
"""

from dataclasses import dataclass
from pathlib import Path

from pipeline import http_cache

PLACE_URL = "https://pleiades.stoa.org/places/{place_id}/json"


@dataclass(frozen=True)
class Place:
    pleiades_id: str
    title: str
    place_types: tuple[str, ...]
    names: tuple[str, ...]
    uri: str


def fetch_place(
    place_id: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> Place | None:
    cleaned = (place_id or "").strip()
    if not cleaned:
        return None

    payload = fetch(PLACE_URL.format(place_id=cleaned), {}, cache_dir)
    if not payload.get("id"):
        return None

    names: list[str] = []
    for entry in payload.get("names", []):
        for key in ("romanized", "attested"):
            value = (entry.get(key) or "").strip()
            if value and value not in names:
                names.append(value)

    return Place(
        pleiades_id=str(payload["id"]),
        title=payload.get("title", ""),
        place_types=tuple(payload.get("placeTypes", [])),
        names=tuple(names),
        uri=payload.get("uri", ""),
    )
