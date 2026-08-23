import sqlite3
from collections.abc import Iterable, Sequence
from pathlib import Path

from pipeline.models import MuseumObject

_COLUMNS = (
    "source", "source_id", "title", "date_display", "culture",
    "classification", "medium", "rights", "credit_line", "image_url", "page_url",
    "aat_urls", "wikidata_urls", "start_year", "end_year",
    "accession_number", "object_name", "dimensions", "geography_type",
    "city", "country", "region", "subregion",     "locale", "locus",
    "excavation", "notes",
)

_ADDITIVE_COLUMNS = {
    "accession_number": "TEXT NOT NULL DEFAULT ''",
    "object_name": "TEXT NOT NULL DEFAULT ''",
    "dimensions": "TEXT NOT NULL DEFAULT ''",
    "geography_type": "TEXT NOT NULL DEFAULT ''",
    "city": "TEXT NOT NULL DEFAULT ''",
    "country": "TEXT NOT NULL DEFAULT ''",
    "region": "TEXT NOT NULL DEFAULT ''",
    "subregion": "TEXT NOT NULL DEFAULT ''",
    "locale": "TEXT NOT NULL DEFAULT ''",
    "locus": "TEXT NOT NULL DEFAULT ''",
    "excavation": "TEXT NOT NULL DEFAULT ''",
    "credit_line": "TEXT NOT NULL DEFAULT ''",
    "notes": "TEXT NOT NULL DEFAULT ''",
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS objects (
    source        TEXT NOT NULL,
    source_id     TEXT NOT NULL,
    title         TEXT NOT NULL DEFAULT '',
    date_display  TEXT NOT NULL DEFAULT '',
    culture       TEXT NOT NULL DEFAULT '',
    classification TEXT NOT NULL DEFAULT '',
    medium        TEXT NOT NULL DEFAULT '',
    rights        TEXT NOT NULL DEFAULT '',
    credit_line   TEXT NOT NULL DEFAULT '',
    image_url     TEXT NOT NULL DEFAULT '',
    page_url      TEXT NOT NULL DEFAULT '',
    aat_urls      TEXT NOT NULL DEFAULT '',
    wikidata_urls TEXT NOT NULL DEFAULT '',
    start_year    INTEGER,
    end_year      INTEGER,
    accession_number TEXT NOT NULL DEFAULT '',
    object_name   TEXT NOT NULL DEFAULT '',
    dimensions   TEXT NOT NULL DEFAULT '',
    geography_type TEXT NOT NULL DEFAULT '',
    city          TEXT NOT NULL DEFAULT '',
    country       TEXT NOT NULL DEFAULT '',
    region        TEXT NOT NULL DEFAULT '',
    subregion     TEXT NOT NULL DEFAULT '',
    locale        TEXT NOT NULL DEFAULT '',
    locus         TEXT NOT NULL DEFAULT '',
    excavation    TEXT NOT NULL DEFAULT '',
    notes         TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (source, source_id)
);

-- A regular (not contentless) FTS5 table: contentless tables reject DELETE,
-- and re-ingesting a source must be able to replace an object's index row.
CREATE VIRTUAL TABLE IF NOT EXISTS objects_fts USING fts5(blob);

CREATE TABLE IF NOT EXISTS objects_fts_map (
    rowid     INTEGER PRIMARY KEY,
    source    TEXT NOT NULL,
    source_id TEXT NOT NULL,
    UNIQUE (source, source_id)
);
"""


def connect(path: Path | str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    existing = {
        row["name"] for row in conn.execute("PRAGMA table_info(objects)").fetchall()
    }
    for name, declaration in _ADDITIVE_COLUMNS.items():
        if name not in existing:
            conn.execute(f"ALTER TABLE objects ADD COLUMN {name} {declaration}")
    conn.commit()


def _row_to_object(row: sqlite3.Row) -> MuseumObject:
    return MuseumObject(
        source=row["source"],
        source_id=row["source_id"],
        title=row["title"],
        date_display=row["date_display"],
        culture=row["culture"],
        classification=row["classification"],
        medium=row["medium"],
        rights=row["rights"],
        credit_line=row["credit_line"],
        image_url=row["image_url"],
        page_url=row["page_url"],
        aat_urls=tuple(u for u in row["aat_urls"].split("|") if u),
        wikidata_urls=tuple(u for u in row["wikidata_urls"].split("|") if u),
        start_year=row["start_year"],
        end_year=row["end_year"],
        accession_number=row["accession_number"],
        object_name=row["object_name"],
        dimensions=row["dimensions"],
        geography_type=row["geography_type"],
        city=row["city"],
        country=row["country"],
        region=row["region"],
        subregion=row["subregion"],
        locale=row["locale"],
        locus=row["locus"],
        excavation=row["excavation"],
        notes=row["notes"],
    )


def upsert_objects(conn: sqlite3.Connection, objects: Iterable[MuseumObject]) -> int:
    count = 0
    for obj in objects:
        conn.execute(
            f"INSERT INTO objects ({', '.join(_COLUMNS)}) "
            f"VALUES ({', '.join('?' * len(_COLUMNS))}) "
            "ON CONFLICT(source, source_id) DO UPDATE SET "
            + ", ".join(f"{c}=excluded.{c}" for c in _COLUMNS[2:]),
            (
                obj.source, obj.source_id, obj.title, obj.date_display,
                obj.culture, obj.classification, obj.medium, obj.rights,
                obj.credit_line,
                obj.image_url, obj.page_url,
                "|".join(obj.aat_urls), "|".join(obj.wikidata_urls),
                obj.start_year, obj.end_year,
                obj.accession_number, obj.object_name, obj.dimensions,
                obj.geography_type, obj.city, obj.country, obj.region,
                obj.subregion, obj.locale, obj.locus, obj.excavation,
                obj.notes,
            ),
        )
        cur = conn.execute(
            "INSERT INTO objects_fts_map (source, source_id) VALUES (?, ?) "
            "ON CONFLICT(source, source_id) DO UPDATE SET source=excluded.source "
            "RETURNING rowid",
            (obj.source, obj.source_id),
        )
        rowid = cur.fetchone()["rowid"]
        conn.execute("DELETE FROM objects_fts WHERE rowid = ?", (rowid,))
        conn.execute(
            "INSERT INTO objects_fts (rowid, blob) VALUES (?, ?)",
            (rowid, obj.search_blob),
        )
        count += 1
    conn.commit()
    return count


def search(
    conn: sqlite3.Connection,
    terms: Sequence[str],
    limit: int = 50,
) -> list[MuseumObject]:
    """Match objects against any of `terms`, best match first."""
    cleaned = [t.strip().replace('"', "") for t in terms if t.strip()]
    if not cleaned:
        return []
    query = " OR ".join(f'"{t}"' for t in cleaned)
    rows = conn.execute(
        "SELECT o.* FROM objects_fts f "
        "JOIN objects_fts_map m ON m.rowid = f.rowid "
        "JOIN objects o ON o.source = m.source AND o.source_id = m.source_id "
        "WHERE objects_fts MATCH ? ORDER BY rank LIMIT ?",
        (query, limit),
    ).fetchall()
    return [_row_to_object(r) for r in rows]


def search_facets(conn: sqlite3.Connection, facets, limit: int = 50):
    """Objects matching every non-empty facet.

    Date matching is overlap, not containment: an object dated 500-600 matches
    a 224-651 claim. Museum date ranges are approximate and a containment test
    would discard most of the collection.

    Empty facets return nothing. A claim that normalized to nothing must not
    silently match the entire collection.
    """
    clauses: list[str] = []
    params: list = []

    if facets.cultures:
        clauses.append(
            "(" + " OR ".join("LOWER(culture) LIKE ?" for _ in facets.cultures) + ")"
        )
        params.extend(f"%{c.lower()}%" for c in facets.cultures)

    if facets.materials:
        clauses.append(
            "(" + " OR ".join("LOWER(medium) LIKE ?" for _ in facets.materials) + ")"
        )
        params.extend(f"%{m.lower()}%" for m in facets.materials)

    if facets.object_types:
        clauses.append(
            "(" + " OR ".join(
                "(LOWER(title) LIKE ? OR LOWER(classification) LIKE ?)"
                for _ in facets.object_types
            ) + ")"
        )
        for object_type in facets.object_types:
            params.extend([f"%{object_type.lower()}%"] * 2)

    if facets.start_year is not None and facets.end_year is not None:
        clauses.append(
            "(start_year IS NOT NULL AND end_year IS NOT NULL "
            "AND start_year <= ? AND end_year >= ?)"
        )
        params.extend([facets.end_year, facets.start_year])

    if not clauses:
        return []

    rows = conn.execute(
        "SELECT * FROM objects WHERE " + " AND ".join(clauses)
        + " ORDER BY source, source_id LIMIT ?",
        (*params, limit),
    ).fetchall()
    return [_row_to_object(r) for r in rows]


def search_historical_world(
    conn: sqlite3.Connection,
    *,
    culture_terms: Sequence[str],
    object_terms: Sequence[str],
    start_year: int,
    end_year: int,
    limit: int = 500,
) -> list[MuseumObject]:
    """Find objects inside a bounded historical field.

    Museum metadata uses modern countries, dynasties, empires, and variant
    spellings interchangeably. Culture terms therefore match the culture field
    and the title, while object terms match titles and classifications. Dates
    use overlap because catalog ranges are approximate.
    """
    cultures = [term.strip().lower() for term in culture_terms if term.strip()]
    objects = [term.strip().lower() for term in object_terms if term.strip()]
    if not cultures or not objects or start_year > end_year:
        return []

    culture_clause = " OR ".join(
        "(LOWER(culture) LIKE ? OR LOWER(title) LIKE ?)" for _ in cultures
    )
    object_clause = " OR ".join(
        "(LOWER(title) LIKE ? OR LOWER(classification) LIKE ?)" for _ in objects
    )
    params: list[object] = []
    for term in cultures:
        params.extend([f"%{term}%", f"%{term}%"])
    for term in objects:
        params.extend([f"%{term}%", f"%{term}%"])
    params.extend([end_year, start_year, limit])

    rows = conn.execute(
        "SELECT * FROM objects WHERE (" + culture_clause + ") AND ("
        + object_clause + ") AND start_year IS NOT NULL AND end_year IS NOT NULL "
        "AND start_year <= ? AND end_year >= ? "
        "ORDER BY source, source_id LIMIT ?",
        params,
    ).fetchall()
    return [_row_to_object(row) for row in rows]


def search_historical_inventory(
    conn: sqlite3.Connection,
    *,
    culture_terms: Sequence[str],
    start_year: int,
    end_year: int,
    limit: int = 10_000,
) -> list[MuseumObject]:
    """Harvest a whole date-and-culture perimeter without object keywords.

    This is the inventory-first counterpart to ``search_historical_world``.
    It intentionally does not infer geography from the culture field; callers
    assess the normalized place fields separately.
    """
    cultures = [term.strip().lower() for term in culture_terms if term.strip()]
    if not cultures or start_year > end_year or limit < 1:
        return []
    culture_clause = " OR ".join(
        "(LOWER(culture) LIKE ? OR LOWER(title) LIKE ?)" for _ in cultures
    )
    params: list[object] = []
    for term in cultures:
        params.extend([f"%{term}%", f"%{term}%"])
    params.extend([end_year, start_year, limit])
    rows = conn.execute(
        "SELECT * FROM objects WHERE (" + culture_clause + ") "
        "AND start_year IS NOT NULL AND end_year IS NOT NULL "
        "AND start_year <= ? AND end_year >= ? "
        "ORDER BY source, source_id LIMIT ?",
        params,
    ).fetchall()
    return [_row_to_object(row) for row in rows]
