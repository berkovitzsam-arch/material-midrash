"""Historical periods, as a hand-written local table.

No free API supplies clean start/end years for these periods, and deriving
them from a model's memory is precisely what this layer forbids. The years
are conventional and editorial - chosen so museum date-range filters return
sensible results, not to settle any historiographical question.

BCE years are negative, matching the Met's Object Begin/End Date columns.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Period:
    slug: str
    label: str
    start_year: int
    end_year: int
    aliases: tuple[str, ...] = ()

    def all_names(self) -> tuple[str, ...]:
        return (self.label, *self.aliases)


def load(path: Path) -> list[Period]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        Period(
            slug=entry["slug"],
            label=entry["label"],
            start_year=int(entry["start_year"]),
            end_year=int(entry["end_year"]),
            aliases=tuple(entry.get("aliases", [])),
        )
        for entry in payload
    ]


def match(text: str, table: list[Period]) -> list[Period]:
    """Periods named in `text`, on whole-word boundaries.

    Whole-word matching matters: 'Roman' must not fire on 'romantic'.
    """
    haystack = (text or "").lower()
    found: list[Period] = []
    for period in table:
        for name in period.all_names():
            if re.search(rf"\b{re.escape(name.lower())}\b", haystack):
                if period not in found:
                    found.append(period)
                break
    return found
