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
    credit_line: str = ""
    image_url: str = ""
    page_url: str = ""
    aat_urls: tuple[str, ...] = field(default_factory=tuple)
    wikidata_urls: tuple[str, ...] = field(default_factory=tuple)
    start_year: int | None = None
    end_year: int | None = None
    accession_number: str = ""
    object_name: str = ""
    dimensions: str = ""
    geography_type: str = ""
    city: str = ""
    country: str = ""
    region: str = ""
    subregion: str = ""
    locale: str = ""
    locus: str = ""
    excavation: str = ""
    notes: str = ""

    @property
    def key(self) -> str:
        return f"{self.source}:{self.source_id}"

    @property
    def search_blob(self) -> str:
        """Everything worth matching a concept label against."""
        return " ".join(p for p in (
            self.title, self.object_name, self.classification, self.culture,
            self.medium, self.city, self.country, self.region, self.subregion,
            self.locale, self.locus, self.excavation,
        ) if p)

    @property
    def place_blob(self) -> str:
        """Geographic evidence, deliberately excluding cultural attribution."""
        return " ".join(p for p in (
            self.city, self.country, self.region, self.subregion,
            self.locale, self.locus, self.excavation,
        ) if p)
