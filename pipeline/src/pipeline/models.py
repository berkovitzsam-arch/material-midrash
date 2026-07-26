from dataclasses import dataclass, field


@dataclass(frozen=True)
class MuseumObject:
    """One artwork or artifact, normalized across every source."""

    source: str
    source_id: str
    title: str
    date_display: str = ""
    culture: str = ""
    classification: str = ""
    medium: str = ""
    rights: str = ""
    image_url: str = ""
    page_url: str = ""
    aat_urls: tuple[str, ...] = field(default_factory=tuple)
    wikidata_urls: tuple[str, ...] = field(default_factory=tuple)
    start_year: int | None = None
    end_year: int | None = None

    @property
    def key(self) -> str:
        return f"{self.source}:{self.source_id}"

    @property
    def search_blob(self) -> str:
        """Everything worth matching a concept label against."""
        return " ".join(p for p in (
            self.title, self.classification, self.culture, self.medium
        ) if p)
