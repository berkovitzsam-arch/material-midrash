"""The museum-queryable shape of a claim."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Facets:
    materials: tuple[str, ...] = ()
    object_types: tuple[str, ...] = ()
    aat_ids: tuple[str, ...] = ()
    cultures: tuple[str, ...] = ()
    start_year: int | None = None
    end_year: int | None = None
    places: tuple[str, ...] = ()

    def is_empty(self) -> bool:
        return not any((
            self.materials, self.object_types, self.aat_ids,
            self.cultures, self.places,
        )) and self.start_year is None
