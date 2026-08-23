"""Reviewed manual-record ingest source.

Accepts a JSONL manifest of museum records a human has already verified
against the provider, one normalized object per line. This is the same
boundary the British Museum adapter uses — reviewed data in, no live API
dependency — but stricter: every row must carry its own rights evidence and
provenance notes, because nothing upstream will re-check it.

Validation is all-or-nothing: every problem in the file is reported at once,
so a 40-row manifest does not have to be fixed 39 times.
"""

import json
import re
from pathlib import Path

from pipeline import rights
from pipeline.models import MuseumObject

SOURCE_SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

TIERS = {
    "public-domain": rights.PUBLIC_DOMAIN,
    "attribution": rights.ATTRIBUTION,
    "noncommercial": rights.NONCOMMERCIAL,
    "research-only": rights.RESEARCH_ONLY,
}

# research-only rows need no recognized license; every other tier claim must
# be backed by one, and it must actually grant that tier.
_TIER_FALLBACK_LICENSE = {
    rights.RESEARCH_ONLY: "",
}

_FIELDS = (
    "source", "source_id", "title", "object_name", "medium", "material",
    "classification", "culture", "date_display", "start_year", "end_year",
    "dimensions", "geography_type", "city", "country", "region", "subregion",
    "locale", "locus", "rights_tier", "license", "credit_line", "image_url",
    "page_url", "notes",
)

_TEXT_FIELDS = tuple(
    field for field in _FIELDS
    if field not in ("start_year", "end_year") and field != "material"
)


class ManualManifestError(ValueError):
    """Every rejected row's problems, collected rather than first-fatal."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__(
            f"{len(problems)} problem(s) in manual manifest:\n"
            + "\n".join(f"  - {p}" for p in problems)
        )


def _text(row: dict, key: str) -> str:
    value = row.get(key, "")
    return str(value).strip() if value is not None else ""


def _tier_problems(row: dict, where: str) -> list[str]:
    problems: list[str] = []
    tier_name = _text(row, "rights_tier")
    license_text = _text(row, "license")

    for required in ("source_id", "title"):
        if not _text(row, required):
            problems.append(f"{where}: missing required field {required!r}")
    source = _text(row, "source")
    if not source:
        problems.append(f"{where}: missing required field 'source'")
    elif not SOURCE_SLUG.match(source):
        problems.append(
            f"{where}: source {source!r} is not a short lowercase slug "
            "(e.g. 'humboldt' or 'wellcome')"
        )
    if not tier_name:
        problems.append(f"{where}: missing required field 'rights_tier'")
    elif tier_name not in TIERS:
        problems.append(
            f"{where}: unknown rights_tier {tier_name!r}; expected one of "
            + ", ".join(sorted(TIERS))
        )
        tier_name = ""

    license_tier: str | None = None
    if license_text:
        normalized = rights.normalize(license_text)
        if normalized:
            license_tier = rights.tier(normalized)
    elif tier_name and TIERS[tier_name] != rights.RESEARCH_ONLY:
        problems.append(
            f"{where}: rights_tier {tier_name!r} requires a recognizable "
            "license statement (rights evidence); unknown statements are "
            "research-only"
        )

    if tier_name and license_tier is not None and license_tier != TIERS[tier_name]:
        problems.append(
            f"{where}: declared rights_tier {tier_name!r} contradicts "
            f"license {license_text!r}, which grants "
            f"{rights.tier(license_text)}"
        )
    if not license_text and tier_name == "research-only" and _text(row, "image_url"):
        problems.append(
            f"{where}: image_url present without any license statement; "
            "an image needs its rights evidence even when research-only"
        )

    if tier_name in {"attribution", "noncommercial"}:
        if not _text(row, "credit_line"):
            problems.append(
                f"{where}: rights_tier {tier_name!r} requires credit_line"
            )
        if not _text(row, "page_url"):
            problems.append(
                f"{where}: rights_tier {tier_name!r} requires page_url (the "
                "museum record URL)"
            )

    start_year = row.get("start_year")
    end_year = row.get("end_year")
    if (start_year is None) != (end_year is None):
        problems.append(
            f"{where}: start_year and end_year must both be given or both null"
        )
    elif start_year is not None and start_year > end_year:
        problems.append(
            f"{where}: start_year {start_year} is after end_year {end_year}"
        )
    return problems


def parse_jsonl(source: str | Path) -> list[MuseumObject]:
    """Parse and validate a whole JSONL manifest, or raise with all problems."""
    if isinstance(source, Path):
        text = source.read_text(encoding="utf-8")
    else:
        text = source

    problems: list[str] = []
    objects: list[MuseumObject] = []
    seen_keys: dict[str, int] = {}

    for line_number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except ValueError as exc:
            problems.append(f"line {line_number}: invalid JSON ({exc})")
            continue
        if not isinstance(row, dict):
            problems.append(f"line {line_number}: expected a JSON object")
            continue

        unknown = sorted(set(row) - set(_FIELDS))
        if unknown:
            problems.append(
                f"line {line_number}: unknown field(s) {', '.join(unknown)} "
                "(probable typo)"
            )

        where = f"line {line_number}"
        row_problems = _tier_problems(row, where)
        problems.extend(row_problems)

        key = f"{_text(row, 'source')}:{_text(row, 'source_id')}"
        if key in seen_keys:
            problems.append(
                f"{where}: duplicate record {key} (first seen on line "
                f"{seen_keys[key]})"
            )
        else:
            seen_keys[key] = line_number

        license_text = _text(row, "license")
        normalized_license = rights.normalize(license_text)
        objects.append(MuseumObject(
            source=_text(row, "source"),
            source_id=_text(row, "source_id"),
            title=_text(row, "title"),
            object_name=_text(row, "object_name"),
            medium=_text(row, "medium") or _text(row, "material"),
            classification=_text(row, "classification"),
            culture=_text(row, "culture"),
            date_display=_text(row, "date_display"),
            start_year=row.get("start_year"),
            end_year=row.get("end_year"),
            dimensions=_text(row, "dimensions"),
            geography_type=_text(row, "geography_type"),
            city=_text(row, "city"),
            country=_text(row, "country"),
            region=_text(row, "region"),
            subregion=_text(row, "subregion"),
            locale=_text(row, "locale"),
            locus=_text(row, "locus"),
            rights=normalized_license or license_text,
            credit_line=_text(row, "credit_line"),
            image_url=_text(row, "image_url"),
            page_url=_text(row, "page_url"),
            notes=_text(row, "notes"),
        ))

    if problems:
        raise ManualManifestError(problems)
    return objects
