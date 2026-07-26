# Sefaria × Museums v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A static website pairing Jewish texts with open-access museum objects — an Atlas of 12–15 curated concepts plus a weekly Parashah Gallery view.

**Architecture:** A Python pipeline ingests museum collections into SQLite (bulk CSV for the Met; paginated APIs with an on-disk cache for Cleveland, AIC, and Europeana), generates candidate text↔object pairings scored against a hand-written concept spine, and emits static JSON only for pairings a human approved through a local review page. An Astro site renders that JSON. No runtime API calls; the built site is pure static files.

**Tech Stack:** Python 3.11+, SQLite with FTS5, `requests`, `pytest`; Astro 4 for the site; GitHub Actions for the weekly rebuild.

## Global Constraints

- **Python 3.11 or newer.** Dependencies limited to `requests` and `pytest`. No ORM, no scraping frameworks.
- **Tests never hit the network.** Every adapter test uses a committed fixture from `pipeline/tests/fixtures/`. A test that calls a real API is a defect.
- **Image rights are default-deny.** Only CC0 and Public Domain Mark pass the gate. Ambiguous, missing, or unrecognized rights are rejected, never flagged-and-shipped.
- **Sefaria text is licensed separately from images and is not CC0.** The JPS English is `CC-BY-NC`, the Masoretic Hebrew is `CC-BY-SA`. Every rendered passage must display its `versionTitle` and license, and the site must remain non-commercial.
- **Europeana queries must be multilingual.** English-only queries undercount it severely (`seder plate` → 1 result, titled *Seder-Teller*). Every concept carries a `labels_eu` list.
- **The `api2demo` Europeana key is development-only.** Read the key from the `EUROPEANA_KEY` environment variable, defaulting to `api2demo`. Never commit a personal key.
- **Nothing renders unapproved.** The build reads `data/approvals.json`; a pairing absent from it does not appear on the site.
- **Every approved pairing carries a `link_type`**: `direct` (a named scholar discusses this text *and* this object), `contextual` (a scholar connects the text to this object type or practice; the specific object is our choice), or `parallel` (no scholarly claim — period, place, and material match, offered as a visual parallel). Most v1 pairings are honestly `parallel`, and the card says so. See [the Bridge spec](../specs/2026-07-24-bridge-layer-design.md).
- **A `direct` or `contextual` pairing must have a citation.** The build fails rather than rendering an unsupported scholarly claim.
- **v1 scope is 12–15 concepts across 3 Torah portions.** Do not expand the spine. Out of scope: full-text search, atlas-wide filtering, user accounts, NLI, DPLA, Smithsonian.

## File Structure

```
pipeline/
  pyproject.toml                 # deps, pytest config
  src/pipeline/
    models.py                    # MuseumObject dataclass — the normalized shape
    rights.py                    # license gate (safety-critical, isolated)
    db.py                        # SQLite schema, upsert, FTS search
    sources/met.py               # 317MB CSV stream-parse
    sources/cleveland.py         # paginated API + cache
    sources/aic.py               # paginated API + cache
    sources/europeana.py         # query-driven API + cache
    http_cache.py                # shared on-disk JSON cache
    sefaria.py                   # topics, bilingual texts, calendar
    concepts.py                  # load + validate concepts.json
    candidates.py                # scoring, candidate generation
    build.py                     # approvals -> site JSON
  tests/                         # mirrors src layout
data/
  concepts.json                  # the hand-written spine
  approvals.json                 # written by the review page
  cache/                         # gitignored HTTP cache
  objects.db                     # gitignored SQLite
review/index.html                # local-only curation UI
site/                            # Astro
  src/components/PairingCard.astro
  src/pages/index.astro
  src/pages/atlas/[slug].astro
  src/pages/parashah.astro
  src/data/pairings.json         # written by build.py
.github/workflows/weekly.yml
```

Split by responsibility: `rights.py` is alone because it is the one module whose failure has consequences outside the project. Each source adapter is isolated because they share nothing but the output type — their input shapes are wildly different.

**One deliberate deviation from the spec.** The spec says to ingest bulk dumps for all crawled sources. Only the Met's dump URL was verified (a 317 MB Git LFS object at a known path); Cleveland's and AIC's dump layouts were not, and guessing filenames would put an unverified path in every implementer's way. Cleveland and AIC are therefore read through their **paginated APIs with the on-disk cache**, which are verified working and, unlike the Met's, are well-behaved. The cache makes a re-crawl cheap, so this costs little. Revisit if crawling proves slow.

---

### Task 1: Normalized object model and SQLite store

**Files:**
- Create: `pipeline/pyproject.toml`
- Create: `pipeline/src/pipeline/__init__.py`
- Create: `pipeline/src/pipeline/models.py`
- Create: `pipeline/src/pipeline/db.py`
- Test: `pipeline/tests/test_db.py`

**Interfaces:**
- Consumes: nothing (first task)
- Produces:
  - `MuseumObject` frozen dataclass with fields `source: str`, `source_id: str`, `title: str`, `date_display: str`, `culture: str`, `classification: str`, `medium: str`, `rights: str`, `image_url: str`, `page_url: str`, `aat_urls: tuple[str, ...]`, `wikidata_urls: tuple[str, ...]`
  - `db.connect(path: Path) -> sqlite3.Connection`
  - `db.create_schema(conn: sqlite3.Connection) -> None`
  - `db.upsert_objects(conn: sqlite3.Connection, objects: Iterable[MuseumObject]) -> int`
  - `db.search(conn: sqlite3.Connection, terms: Sequence[str], limit: int = 50) -> list[MuseumObject]`

- [ ] **Step 1: Create the project skeleton**

`pipeline/pyproject.toml`:

```toml
[project]
name = "sefaria-museums-pipeline"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["requests>=2.31"]

[project.optional-dependencies]
dev = ["pytest>=8.0"]

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
```

`pipeline/src/pipeline/__init__.py`: empty file.

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_db.py`:

```python
import sqlite3
from pipeline import db
from pipeline.models import MuseumObject


def make_object(**overrides) -> MuseumObject:
    defaults = dict(
        source="met",
        source_id="239512",
        title="Torah crown (keter)",
        date_display="ca. 1740-50",
        culture="",
        classification="Judaica",
        medium="Silver, parcel gilt",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://images.metmuseum.org/x.jpg",
        page_url="https://www.metmuseum.org/art/collection/search/239512",
        aat_urls=(),
        wikidata_urls=(),
    )
    defaults.update(overrides)
    return MuseumObject(**defaults)


def test_upsert_then_search_finds_object():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    assert db.upsert_objects(conn, [make_object()]) == 1

    results = db.search(conn, ["Torah"])
    assert len(results) == 1
    assert results[0].title == "Torah crown (keter)"
    assert results[0].source == "met"


def test_upsert_is_idempotent_on_source_and_id():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [make_object()])
    db.upsert_objects(conn, [make_object(title="Torah crown, revised")])

    results = db.search(conn, ["Torah"])
    assert len(results) == 1
    assert results[0].title == "Torah crown, revised"


def test_search_matches_any_term_and_respects_limit():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        make_object(source_id="1", title="Hanukkah lamp"),
        make_object(source_id="2", title="Oil lamp"),
        make_object(source_id="3", title="Coin"),
    ])

    assert len(db.search(conn, ["lamp"])) == 2
    assert len(db.search(conn, ["lamp"], limit=1)) == 1
    assert db.search(conn, ["lamp", "coin"]) != []


def test_tuple_fields_round_trip():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [make_object(
        aat_urls=("http://vocab.getty.edu/page/aat/300037588",),
        wikidata_urls=("https://www.wikidata.org/wiki/Q123",),
    )])

    obj = db.search(conn, ["Torah"])[0]
    assert obj.aat_urls == ("http://vocab.getty.edu/page/aat/300037588",)
    assert obj.wikidata_urls == ("https://www.wikidata.org/wiki/Q123",)
```

- [ ] **Step 3: Run the tests to verify they fail**

Run: `cd pipeline && python -m pytest tests/test_db.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'pipeline.models'`

- [ ] **Step 4: Write the model**

`pipeline/src/pipeline/models.py`:

```python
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

    @property
    def key(self) -> str:
        return f"{self.source}:{self.source_id}"

    @property
    def search_blob(self) -> str:
        """Everything worth matching a concept label against."""
        return " ".join(p for p in (
            self.title, self.classification, self.culture, self.medium
        ) if p)
```

- [ ] **Step 5: Write the store**

`pipeline/src/pipeline/db.py`:

```python
import sqlite3
from collections.abc import Iterable, Sequence
from pathlib import Path

from pipeline.models import MuseumObject

_COLUMNS = (
    "source", "source_id", "title", "date_display", "culture",
    "classification", "medium", "rights", "image_url", "page_url",
    "aat_urls", "wikidata_urls",
)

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
    image_url     TEXT NOT NULL DEFAULT '',
    page_url      TEXT NOT NULL DEFAULT '',
    aat_urls      TEXT NOT NULL DEFAULT '',
    wikidata_urls TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (source, source_id)
);

CREATE VIRTUAL TABLE IF NOT EXISTS objects_fts USING fts5(
    blob,
    content=''
);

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
        image_url=row["image_url"],
        page_url=row["page_url"],
        aat_urls=tuple(u for u in row["aat_urls"].split("|") if u),
        wikidata_urls=tuple(u for u in row["wikidata_urls"].split("|") if u),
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
                obj.image_url, obj.page_url,
                "|".join(obj.aat_urls), "|".join(obj.wikidata_urls),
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
```

- [ ] **Step 6: Run the tests to verify they pass**

Run: `cd pipeline && python -m pytest tests/test_db.py -v`
Expected: PASS — 4 passed

- [ ] **Step 7: Commit**

```bash
git add pipeline/pyproject.toml pipeline/src/pipeline/__init__.py pipeline/src/pipeline/models.py pipeline/src/pipeline/db.py pipeline/tests/test_db.py
git commit -m "feat(pipeline): normalized object model and SQLite FTS store"
```

---

### Task 2: The rights gate

**Files:**
- Create: `pipeline/src/pipeline/rights.py`
- Test: `pipeline/tests/test_rights.py`

**Interfaces:**
- Consumes: nothing
- Produces:
  - `rights.is_open(value: str) -> bool` — True only for CC0 and Public Domain Mark
  - `rights.normalize(value: str) -> str` — canonical https URI, or `""` if unrecognized

This module is isolated because it is the only one whose failure has consequences beyond the project: a wrongly-passed image gets republished publicly.

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_rights.py`:

```python
import pytest
from pipeline import rights

OPEN_VALUES = [
    "https://creativecommons.org/publicdomain/zero/1.0/",
    "http://creativecommons.org/publicdomain/zero/1.0/",
    "http://creativecommons.org/publicdomain/mark/1.0/",
    "https://creativecommons.org/publicdomain/mark/1.0",
    "CC0",
    "cc0",
    "  CC0  ",
    "Public Domain",
]

CLOSED_VALUES = [
    "",
    "   ",
    "https://creativecommons.org/licenses/by/4.0/",
    "https://creativecommons.org/licenses/by-nc/4.0/",
    "https://creativecommons.org/licenses/by-sa/4.0/",
    "http://rightsstatements.org/vocab/InC/1.0/",
    "Copyrighted",
    "Unknown",
    "CC0-adjacent nonsense",
]


@pytest.mark.parametrize("value", OPEN_VALUES)
def test_open_values_pass(value):
    assert rights.is_open(value) is True


@pytest.mark.parametrize("value", CLOSED_VALUES)
def test_everything_else_is_denied(value):
    assert rights.is_open(value) is False


def test_none_is_denied():
    assert rights.is_open(None) is False


def test_normalize_returns_canonical_uri():
    assert rights.normalize("CC0") == "https://creativecommons.org/publicdomain/zero/1.0/"
    assert rights.normalize("http://creativecommons.org/publicdomain/mark/1.0/") == \
        "https://creativecommons.org/publicdomain/mark/1.0/"


def test_normalize_returns_empty_for_unrecognized():
    assert rights.normalize("https://creativecommons.org/licenses/by/4.0/") == ""
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_rights.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'pipeline.rights'`

- [ ] **Step 3: Write the implementation**

`pipeline/src/pipeline/rights.py`:

```python
"""Image rights gate. Default-deny: only CC0 and Public Domain Mark pass.

Anything unrecognized is rejected rather than flagged, because this project
republishes images on a public site.
"""

CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"
PD_MARK = "https://creativecommons.org/publicdomain/mark/1.0/"

_ALIASES = {
    "cc0": CC0,
    "creativecommons.org/publicdomain/zero/1.0": CC0,
    "public domain": PD_MARK,
    "public domain mark": PD_MARK,
    "creativecommons.org/publicdomain/mark/1.0": PD_MARK,
}


def normalize(value: str | None) -> str:
    """Canonical URI for an open license, or '' if not recognized as open."""
    if not value:
        return ""
    cleaned = value.strip().lower().rstrip("/")
    for prefix in ("https://", "http://"):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix):]
            break
    return _ALIASES.get(cleaned, "")


def is_open(value: str | None) -> bool:
    return normalize(value) != ""
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_rights.py -v`
Expected: PASS — 20 passed

- [ ] **Step 5: Commit**

```bash
git add pipeline/src/pipeline/rights.py pipeline/tests/test_rights.py
git commit -m "feat(pipeline): default-deny image rights gate"
```

---

### Task 3: Shared HTTP cache

**Files:**
- Create: `pipeline/src/pipeline/http_cache.py`
- Test: `pipeline/tests/test_http_cache.py`

**Interfaces:**
- Consumes: nothing
- Produces: `http_cache.get_json(url: str, params: dict, cache_dir: Path, session=None) -> dict` — returns cached JSON if present, otherwise fetches and writes it

Every API adapter depends on this, so it comes before them. Caching is not an optimization here: it is what makes a rebuild cheap and keeps us inside Europeana's unknown demo-key rate limit.

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_http_cache.py`:

```python
import json
from pipeline import http_cache


class FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, payload):
        self.payload = payload
        self.calls = 0

    def get(self, url, params=None, timeout=None):
        self.calls += 1
        return FakeResponse(self.payload)


def test_fetches_and_caches(tmp_path):
    session = FakeSession({"total": 7})
    result = http_cache.get_json(
        "https://example.test/api", {"q": "lamp"}, tmp_path, session=session
    )
    assert result == {"total": 7}
    assert session.calls == 1
    assert list(tmp_path.glob("*.json"))


def test_second_call_uses_cache(tmp_path):
    session = FakeSession({"total": 7})
    args = ("https://example.test/api", {"q": "lamp"}, tmp_path)
    http_cache.get_json(*args, session=session)
    result = http_cache.get_json(*args, session=session)

    assert result == {"total": 7}
    assert session.calls == 1, "second call must not hit the network"


def test_different_params_are_cached_separately(tmp_path):
    session = FakeSession({"total": 7})
    http_cache.get_json("https://example.test/api", {"q": "lamp"}, tmp_path, session=session)
    http_cache.get_json("https://example.test/api", {"q": "coin"}, tmp_path, session=session)
    assert session.calls == 2
    assert len(list(tmp_path.glob("*.json"))) == 2
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_http_cache.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'pipeline.http_cache'`

- [ ] **Step 3: Write the implementation**

`pipeline/src/pipeline/http_cache.py`:

```python
import hashlib
import json
import time
from pathlib import Path

import requests

_DEFAULT_SESSION: requests.Session | None = None
_POLITE_DELAY_SECONDS = 0.2


def _session() -> requests.Session:
    global _DEFAULT_SESSION
    if _DEFAULT_SESSION is None:
        _DEFAULT_SESSION = requests.Session()
        _DEFAULT_SESSION.headers["User-Agent"] = (
            "SefariaMuseums/0.1 (personal research project)"
        )
    return _DEFAULT_SESSION


def _cache_path(url: str, params: dict, cache_dir: Path) -> Path:
    payload = json.dumps({"url": url, "params": params}, sort_keys=True)
    digest = hashlib.sha256(payload.encode()).hexdigest()[:24]
    return cache_dir / f"{digest}.json"


def get_json(url: str, params: dict, cache_dir: Path, session=None) -> dict:
    """Fetch JSON, caching the response on disk forever.

    The cache never expires; delete data/cache/ to force a refresh.
    """
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = _cache_path(url, params, cache_dir)

    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    response = (session or _session()).get(url, params=params, timeout=30)
    response.raise_for_status()
    payload = response.json()
    path.write_text(json.dumps(payload), encoding="utf-8")
    if session is None:
        time.sleep(_POLITE_DELAY_SECONDS)
    return payload
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_http_cache.py -v`
Expected: PASS — 3 passed

- [ ] **Step 5: Commit**

```bash
git add pipeline/src/pipeline/http_cache.py pipeline/tests/test_http_cache.py
git commit -m "feat(pipeline): on-disk HTTP JSON cache"
```

---

### Task 4: Met CSV adapter

**Files:**
- Create: `pipeline/src/pipeline/sources/__init__.py`
- Create: `pipeline/src/pipeline/sources/met.py`
- Create: `pipeline/tests/fixtures/met_sample.csv`
- Test: `pipeline/tests/test_met.py`

**Interfaces:**
- Consumes: `MuseumObject` (Task 1), `rights.is_open` (Task 2)
- Produces:
  - `met.MET_CSV_URL: str`
  - `met.parse_csv(handle: TextIO) -> Iterator[MuseumObject]` — yields only public-domain objects in wanted departments
  - `met.WANTED_DEPARTMENTS: frozenset[str]`
  - `met.fetch_image(object_id: str, cache_dir: Path, fetch=http_cache.get_json) -> str` — live-API image URL, `""` if unavailable or no longer public domain

The dump has **no image column**, so `parse_csv` leaves `image_url` empty and `fetch_image` fills it in later. This doubles as the re-verification the spec requires against a two-year-stale dump: if an object lost public-domain status since 2024, `fetch_image` returns `""` and it never ships.

The Met dump is 317 MB, so it is streamed row by row and never loaded into memory. The CSV carries `Tags AAT URL` and `Object Wikidata URL` columns, which give us a semantic join on the museum side even though Sefaria has none.

- [ ] **Step 1: Create the fixture**

`pipeline/tests/fixtures/met_sample.csv` — real column names from the live dump, five rows covering each branch:

```csv
Object Number,Is Highlight,Is Timeline Work,Is Public Domain,Object ID,Gallery Number,Department,AccessionYear,Object Name,Title,Culture,Period,Dynasty,Reign,Portfolio,Constituent ID,Artist Role,Artist Prefix,Artist Display Name,Artist Display Bio,Artist Suffix,Artist Alpha Sort,Artist Nationality,Artist Begin Date,Artist End Date,Artist Gender,Artist ULAN URL,Artist Wikidata URL,Object Date,Object Begin Date,Object End Date,Medium,Dimensions,Credit Line,Geography Type,City,State,County,Country,Region,Subregion,Locale,Locus,Excavation,River,Classification,Rights and Reproduction,Link Resource,Object Wikidata URL,Metadata Date,Repository,Tags,Tags AAT URL,Tags Wikidata URL
18.70.1,False,False,True,239512,,European Sculpture and Decorative Arts,1918,Torah crown,Torah crown (keter),,,,,,,,,,,,,,,,,,,ca. 1740–50,1740,1750,"Silver, parcel gilt",H. 12 in.,"Gift of Mrs. X, 1918",,,,,,,,,,,,Judaica,,http://www.metmuseum.org/art/collection/search/239512,https://www.wikidata.org/wiki/Q999001,,Metropolitan Museum of Art,Crowns,http://vocab.getty.edu/page/aat/300046020,https://www.wikidata.org/wiki/Q170984
74.51.1,False,False,True,241000,,Greek and Roman Art,1874,Lamp,Terracotta oil lamp,Roman,,,,,,,,,,,,,,,,,,1st century A.D.,1,99,Terracotta,L. 4 in.,"Purchase, 1874",,,,,,,,,,,,Vases,,http://www.metmuseum.org/art/collection/search/241000,,,Metropolitan Museum of Art,Lamps,http://vocab.getty.edu/page/aat/300037588,
99.99.9,False,False,False,999999,,European Sculpture and Decorative Arts,1999,Lamp,Copyrighted Modern Lamp,,,,,,,,,,,,,,,,,,2001,2001,2001,Glass,,"Gift, 1999",,,,,,,,,,,,Judaica,,http://www.metmuseum.org/art/collection/search/999999,,,Metropolitan Museum of Art,,,
11.22.3,False,False,True,242000,,Drawings and Prints,1911,Print,Skeleton Print,,,,,,,,,,,,,,,,,,1890,1890,1896,Engraving,,"Gift, 1911",,,,,,,,,,,,Prints,,http://www.metmuseum.org/art/collection/search/242000,,,Metropolitan Museum of Art,,,
55.66.7,False,False,True,243000,,Ancient Near Eastern Art,1955,Relief,Assyrian relief fragment,Assyrian,,,,,,,,,,,,,,,,,,ca. 883–859 B.C.,-883,-859,Gypsum alabaster,,"Purchase, 1955",,,,,,,,,,,,Sculpture,,http://www.metmuseum.org/art/collection/search/243000,,,Metropolitan Museum of Art,,,
```

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_met.py`:

```python
from pathlib import Path

from pipeline.sources import met

FIXTURE = Path(__file__).parent / "fixtures" / "met_sample.csv"


def parse_fixture():
    with FIXTURE.open(encoding="utf-8-sig", newline="") as handle:
        return list(met.parse_csv(handle))


def test_keeps_public_domain_objects_in_wanted_departments():
    titles = {o.title for o in parse_fixture()}
    assert "Torah crown (keter)" in titles
    assert "Terracotta oil lamp" in titles
    assert "Assyrian relief fragment" in titles


def test_rejects_non_public_domain_even_when_judaica():
    titles = {o.title for o in parse_fixture()}
    assert "Copyrighted Modern Lamp" not in titles


def test_rejects_departments_we_do_not_want():
    titles = {o.title for o in parse_fixture()}
    assert "Skeleton Print" not in titles


def test_maps_fields_onto_the_normalized_shape():
    crown = next(o for o in parse_fixture() if o.source_id == "239512")
    assert crown.source == "met"
    assert crown.classification == "Judaica"
    assert crown.medium == "Silver, parcel gilt"
    assert crown.date_display == "ca. 1740–50"
    assert crown.page_url.endswith("/239512")
    assert crown.rights == "https://creativecommons.org/publicdomain/zero/1.0/"


def test_collects_aat_and_wikidata_urls():
    crown = next(o for o in parse_fixture() if o.source_id == "239512")
    assert crown.aat_urls == ("http://vocab.getty.edu/page/aat/300046020",)
    assert crown.wikidata_urls == (
        "https://www.wikidata.org/wiki/Q999001",
        "https://www.wikidata.org/wiki/Q170984",
    )


def test_culture_is_carried_through():
    lamp = next(o for o in parse_fixture() if o.source_id == "241000")
    assert lamp.culture == "Roman"


def test_parse_leaves_image_empty_because_the_dump_has_no_image_column():
    assert all(o.image_url == "" for o in parse_fixture())


def test_fetch_image_returns_url_for_public_domain_object():
    payload = {
        "isPublicDomain": True,
        "primaryImageSmall": "https://images.metmuseum.org/small.jpg",
        "primaryImage": "https://images.metmuseum.org/large.jpg",
    }
    url = met.fetch_image(
        "239512", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: payload,
    )
    assert url == "https://images.metmuseum.org/small.jpg"


def test_fetch_image_rejects_object_no_longer_public_domain():
    """The dump is from 2024-07-31; rights can have changed since."""
    payload = {"isPublicDomain": False,
               "primaryImageSmall": "https://images.metmuseum.org/small.jpg"}
    url = met.fetch_image(
        "239512", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: payload,
    )
    assert url == ""


def test_fetch_image_returns_empty_when_no_image_exists():
    url = met.fetch_image(
        "239512", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {
            "isPublicDomain": True, "primaryImageSmall": "", "primaryImage": ""},
    )
    assert url == ""
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_met.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'pipeline.sources'`

- [ ] **Step 4: Write the implementation**

`pipeline/src/pipeline/sources/__init__.py`: empty file.

`pipeline/src/pipeline/sources/met.py`:

```python
"""Met Museum adapter, reading the published Open Access CSV dump.

The dump is a Git LFS object; the raw.githubusercontent URL returns a 134-byte
pointer, so we fetch it from media.githubusercontent.com instead. It is ~317 MB
and last refreshed 2024-07-31, so approved objects are re-verified against the
live API at build time.

The Met's search API is not used: q=menorah and q=Judaica both return exactly
129 results, with an Egyptian Book of the Dead among the top hits.
"""

import csv
from collections.abc import Iterator
from pathlib import Path
from typing import TextIO

from pipeline import http_cache
from pipeline.models import MuseumObject
from pipeline.rights import CC0

MET_CSV_URL = (
    "https://media.githubusercontent.com/media/metmuseum/openaccess/master/MetObjects.csv"
)
OBJECT_API_URL = "https://collectionapi.metmuseum.org/public/collection/v1/objects/{}"

WANTED_DEPARTMENTS = frozenset({
    "Ancient Near Eastern Art",
    "Egyptian Art",
    "Greek and Roman Art",
    "Medieval Art",
    "European Sculpture and Decorative Arts",
    "The Cloisters",
    "Islamic Art",
})

_OBJECT_PAGE = "https://www.metmuseum.org/art/collection/search/{}"


def _split_urls(*values: str) -> tuple[str, ...]:
    urls: list[str] = []
    for value in values:
        for part in (value or "").split("|"):
            part = part.strip()
            if part and part not in urls:
                urls.append(part)
    return tuple(urls)


def parse_csv(handle: TextIO) -> Iterator[MuseumObject]:
    """Stream the Met dump, yielding only usable objects.

    Filters: public domain only, and only departments that serve one of our
    historical layers. Everything else is dropped at parse time so the 317 MB
    dump never becomes a 317 MB database.
    """
    for row in csv.DictReader(handle):
        if row.get("Is Public Domain", "").strip().lower() != "true":
            continue
        if row.get("Department", "").strip() not in WANTED_DEPARTMENTS:
            continue

        object_id = row.get("Object ID", "").strip()
        if not object_id:
            continue

        yield MuseumObject(
            source="met",
            source_id=object_id,
            title=row.get("Title", "").strip() or row.get("Object Name", "").strip(),
            date_display=row.get("Object Date", "").strip(),
            culture=row.get("Culture", "").strip(),
            classification=row.get("Classification", "").strip(),
            medium=row.get("Medium", "").strip(),
            rights=CC0,
            image_url="",  # resolved from the live API at build time
            page_url=_OBJECT_PAGE.format(object_id),
            aat_urls=_split_urls(row.get("Tags AAT URL", "")),
            wikidata_urls=_split_urls(
                row.get("Object Wikidata URL", ""),
                row.get("Tags Wikidata URL", ""),
            ),
        )


def fetch_image(
    object_id: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> str:
    """Resolve an image URL from the live API, re-verifying rights.

    The CSV has no image column, and the dump is from 2024-07-31 — an object
    may have lost public-domain status since. Returns '' in that case, which
    drops the object rather than shipping it.
    """
    payload = fetch(OBJECT_API_URL.format(object_id), {}, cache_dir)
    if not payload.get("isPublicDomain"):
        return ""
    return (
        (payload.get("primaryImageSmall") or "").strip()
        or (payload.get("primaryImage") or "").strip()
    )
```

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_met.py -v`
Expected: PASS — 10 passed

- [ ] **Step 6: Commit**

```bash
git add pipeline/src/pipeline/sources/ pipeline/tests/test_met.py pipeline/tests/fixtures/met_sample.csv
git commit -m "feat(pipeline): Met CSV adapter with department and rights filtering"
```

---

### Task 5: Cleveland adapter

**Files:**
- Create: `pipeline/src/pipeline/sources/cleveland.py`
- Create: `pipeline/tests/fixtures/cleveland_page.json`
- Test: `pipeline/tests/test_cleveland.py`

**Interfaces:**
- Consumes: `MuseumObject` (Task 1), `rights.is_open` (Task 2), `http_cache.get_json` (Task 3)
- Produces: `cleveland.parse_page(payload: dict) -> list[MuseumObject]`, `cleveland.fetch_all(cache_dir: Path, limit: int, fetch=http_cache.get_json) -> Iterator[MuseumObject]`

Cleveland has **zero** Judaica but strong biblical-world holdings — it serves the ancient material-culture layer. Its API reports 41,476 CC0 objects with images.

- [ ] **Step 1: Create the fixture**

`pipeline/tests/fixtures/cleveland_page.json` — real field shape from the live API:

```json
{
  "info": {"total": 2},
  "data": [
    {
      "id": 1335,
      "accession_number": "1915.501",
      "share_license_status": "CC0",
      "title": "Roman Oil Lamp",
      "creation_date": "100-200",
      "culture": ["Roman"],
      "type": "Ceramic",
      "technique": "earthenware",
      "department": "Greek and Roman Art",
      "url": "https://www.clevelandart.org/art/1915.501",
      "images": {"web": {"url": "https://openaccess-cdn.clevelandart.org/1915.501/web.jpg"}}
    },
    {
      "id": 9999,
      "accession_number": "1990.1",
      "share_license_status": "Copyrighted",
      "title": "Modern Sculpture",
      "creation_date": "1990",
      "culture": ["America"],
      "type": "Sculpture",
      "technique": "bronze",
      "department": "Contemporary Art",
      "url": "https://www.clevelandart.org/art/1990.1",
      "images": {"web": {"url": "https://openaccess-cdn.clevelandart.org/1990.1/web.jpg"}}
    }
  ]
}
```

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_cleveland.py`:

```python
import json
from pathlib import Path

from pipeline.sources import cleveland

FIXTURE = Path(__file__).parent / "fixtures" / "cleveland_page.json"


def load():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_parses_cc0_object():
    objects = cleveland.parse_page(load())
    assert len(objects) == 1
    lamp = objects[0]
    assert lamp.source == "cleveland"
    assert lamp.source_id == "1335"
    assert lamp.title == "Roman Oil Lamp"
    assert lamp.culture == "Roman"
    assert lamp.classification == "Ceramic"
    assert lamp.date_display == "100-200"
    assert lamp.image_url.endswith("web.jpg")
    assert lamp.page_url == "https://www.clevelandart.org/art/1915.501"
    assert lamp.rights == "https://creativecommons.org/publicdomain/zero/1.0/"


def test_rejects_copyrighted_object():
    titles = {o.title for o in cleveland.parse_page(load())}
    assert "Modern Sculpture" not in titles


def test_skips_records_without_an_image():
    payload = load()
    payload["data"][0]["images"] = {}
    assert cleveland.parse_page(payload) == []


def test_fetch_all_paginates_until_exhausted():
    pages = [
        {"info": {"total": 3}, "data": load()["data"][:1]},
        {"info": {"total": 3}, "data": []},
    ]
    calls = []

    def fake_fetch(url, params, cache_dir, session=None):
        calls.append(params["skip"])
        return pages[len(calls) - 1]

    objects = list(cleveland.fetch_all(Path("/tmp/unused"), limit=1, fetch=fake_fetch))
    assert len(objects) == 1
    assert calls == [0, 1]
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_cleveland.py -v`
Expected: FAIL — `ImportError: cannot import name 'cleveland'`

- [ ] **Step 4: Write the implementation**

`pipeline/src/pipeline/sources/cleveland.py`:

```python
"""Cleveland Museum of Art adapter.

Cleveland has no Judaica (q=judaica returns 0) but excellent biblical-world
material: Roman lamps, ancient glass, Near Eastern objects. It serves the
ancient material-culture layer, not the ritual-object layer.
"""

from collections.abc import Iterator
from pathlib import Path

from pipeline import http_cache
from pipeline.models import MuseumObject
from pipeline.rights import is_open, normalize

API_URL = "https://openaccess-api.clevelandart.org/api/artworks/"


def _image_url(record: dict) -> str:
    images = record.get("images") or {}
    web = images.get("web") or {}
    return (web.get("url") or "").strip()


def parse_page(payload: dict) -> list[MuseumObject]:
    objects: list[MuseumObject] = []
    for record in payload.get("data", []):
        license_value = record.get("share_license_status", "")
        if not is_open(license_value):
            continue

        image_url = _image_url(record)
        if not image_url:
            continue

        culture = record.get("culture") or []
        objects.append(MuseumObject(
            source="cleveland",
            source_id=str(record.get("id", "")).strip(),
            title=(record.get("title") or "").strip(),
            date_display=(record.get("creation_date") or "").strip(),
            culture=culture[0].strip() if culture else "",
            classification=(record.get("type") or "").strip(),
            medium=(record.get("technique") or "").strip(),
            rights=normalize(license_value),
            image_url=image_url,
            page_url=(record.get("url") or "").strip(),
        ))
    return objects


def fetch_all(
    cache_dir: Path,
    limit: int = 100,
    fetch=http_cache.get_json,
) -> Iterator[MuseumObject]:
    """Page through Cleveland's CC0 objects that have images."""
    skip = 0
    while True:
        payload = fetch(
            API_URL,
            {"limit": limit, "skip": skip, "has_image": 1, "cc0": 1},
            cache_dir,
        )
        objects = parse_page(payload)
        records = payload.get("data", [])
        yield from objects
        if not records:
            return
        skip += limit
```

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_cleveland.py -v`
Expected: PASS — 4 passed

- [ ] **Step 6: Commit**

```bash
git add pipeline/src/pipeline/sources/cleveland.py pipeline/tests/test_cleveland.py pipeline/tests/fixtures/cleveland_page.json
git commit -m "feat(pipeline): Cleveland Museum adapter"
```

---

### Task 6: Art Institute of Chicago adapter

**Files:**
- Create: `pipeline/src/pipeline/sources/aic.py`
- Create: `pipeline/tests/fixtures/aic_page.json`
- Test: `pipeline/tests/test_aic.py`

**Interfaces:**
- Consumes: `MuseumObject` (Task 1), `http_cache.get_json` (Task 3)
- Produces: `aic.parse_page(payload: dict) -> list[MuseumObject]`, `aic.fetch_all(cache_dir: Path, limit: int, max_pages: int, fetch=http_cache.get_json) -> Iterator[MuseumObject]`, `aic.IIIF_BASE: str`

AIC serves the Jewish-subject fine art layer (its top hit for "torah" is Chagall's *White Crucifixion*). Its API relevance-ranks the whole 132,018-object corpus on every query, so we page the full collection and match locally rather than trusting its search.

- [ ] **Step 1: Create the fixture**

`pipeline/tests/fixtures/aic_page.json`:

```json
{
  "pagination": {"total": 3, "limit": 2, "current_page": 1, "total_pages": 2},
  "data": [
    {
      "id": 24552,
      "title": "Pair of Candelabra",
      "date_display": "c. 1789",
      "artist_display": "In the manner of Pierre Gouthière",
      "medium_display": "Bronze and gilding",
      "classification_title": "candleholder - candelabra",
      "is_public_domain": true,
      "image_id": "c5e599d7-bc66-1111-2222-333344445555"
    },
    {
      "id": 59426,
      "title": "White Crucifixion",
      "date_display": "1938",
      "artist_display": "Marc Chagall",
      "medium_display": "Oil on canvas",
      "classification_title": "painting",
      "is_public_domain": false,
      "image_id": "cefba431-1241-6240-3a92-ffa787e5fa49"
    },
    {
      "id": 70001,
      "title": "Object Without Image",
      "date_display": "1900",
      "artist_display": "Unknown",
      "medium_display": "Wood",
      "classification_title": "sculpture",
      "is_public_domain": true,
      "image_id": null
    }
  ],
  "config": {"iiif_url": "https://www.artic.edu/iiif/2"}
}
```

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_aic.py`:

```python
import json
from pathlib import Path

from pipeline.sources import aic

FIXTURE = Path(__file__).parent / "fixtures" / "aic_page.json"


def load():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_keeps_only_public_domain_objects_with_images():
    objects = aic.parse_page(load())
    assert len(objects) == 1
    assert objects[0].title == "Pair of Candelabra"


def test_builds_iiif_image_url():
    obj = aic.parse_page(load())[0]
    assert obj.image_url == (
        "https://www.artic.edu/iiif/2/c5e599d7-bc66-1111-2222-333344445555"
        "/full/843,/0/default.jpg"
    )


def test_maps_fields_onto_normalized_shape():
    obj = aic.parse_page(load())[0]
    assert obj.source == "aic"
    assert obj.source_id == "24552"
    assert obj.classification == "candleholder - candelabra"
    assert obj.medium == "Bronze and gilding"
    assert obj.date_display == "c. 1789"
    assert obj.culture == "In the manner of Pierre Gouthière"
    assert obj.page_url == "https://www.artic.edu/artworks/24552"
    assert obj.rights == "https://creativecommons.org/publicdomain/zero/1.0/"


def test_fetch_all_stops_at_max_pages():
    calls = []

    def fake_fetch(url, params, cache_dir, session=None):
        calls.append(params["page"])
        return load()

    list(aic.fetch_all(Path("/tmp/unused"), limit=2, max_pages=3, fetch=fake_fetch))
    assert calls == [1, 2, 3]
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_aic.py -v`
Expected: FAIL — `ImportError: cannot import name 'aic'`

- [ ] **Step 4: Write the implementation**

`pipeline/src/pipeline/sources/aic.py`:

```python
"""Art Institute of Chicago adapter.

AIC serves the Jewish-subject fine art layer. Its search endpoint
relevance-ranks the entire 132,018-object corpus on every query and reports
that full count as `pagination.total`, so its search is not used: we page the
whole collection and match locally instead.
"""

from collections.abc import Iterator
from pathlib import Path

from pipeline import http_cache
from pipeline.models import MuseumObject
from pipeline.rights import CC0

API_URL = "https://api.artic.edu/api/v1/artworks"
IIIF_BASE = "https://www.artic.edu/iiif/2"
FIELDS = (
    "id,title,date_display,artist_display,classification_title,"
    "medium_display,is_public_domain,image_id"
)

_OBJECT_PAGE = "https://www.artic.edu/artworks/{}"


def _iiif_url(image_id: str) -> str:
    return f"{IIIF_BASE}/{image_id}/full/843,/0/default.jpg"


def parse_page(payload: dict) -> list[MuseumObject]:
    objects: list[MuseumObject] = []
    for record in payload.get("data", []):
        if not record.get("is_public_domain"):
            continue

        image_id = (record.get("image_id") or "").strip()
        if not image_id:
            continue

        object_id = str(record.get("id", "")).strip()
        objects.append(MuseumObject(
            source="aic",
            source_id=object_id,
            title=(record.get("title") or "").strip(),
            date_display=(record.get("date_display") or "").strip(),
            culture=(record.get("artist_display") or "").strip().replace("\n", ", "),
            classification=(record.get("classification_title") or "").strip(),
            medium=(record.get("medium_display") or "").strip(),
            rights=CC0,
            image_url=_iiif_url(image_id),
            page_url=_OBJECT_PAGE.format(object_id),
        ))
    return objects


def fetch_all(
    cache_dir: Path,
    limit: int = 100,
    max_pages: int = 200,
    fetch=http_cache.get_json,
) -> Iterator[MuseumObject]:
    """Page the collection. max_pages bounds a full crawl of ~132k objects."""
    for page in range(1, max_pages + 1):
        payload = fetch(
            API_URL,
            {"limit": limit, "page": page, "fields": FIELDS},
            cache_dir,
        )
        if not payload.get("data"):
            return
        yield from parse_page(payload)
```

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_aic.py -v`
Expected: PASS — 4 passed

- [ ] **Step 6: Commit**

```bash
git add pipeline/src/pipeline/sources/aic.py pipeline/tests/test_aic.py pipeline/tests/fixtures/aic_page.json
git commit -m "feat(pipeline): Art Institute of Chicago adapter"
```

---

### Task 7: Europeana adapter

**Files:**
- Create: `pipeline/src/pipeline/sources/europeana.py`
- Create: `pipeline/tests/fixtures/europeana_page.json`
- Test: `pipeline/tests/test_europeana.py`

**Interfaces:**
- Consumes: `MuseumObject` (Task 1), `rights.is_open`/`normalize` (Task 2), `http_cache.get_json` (Task 3)
- Produces: `europeana.parse_page(payload: dict) -> list[MuseumObject]`, `europeana.search(terms: Sequence[str], cache_dir: Path, rows: int, fetch=http_cache.get_json) -> list[MuseumObject]`, `europeana.api_key() -> str`

Unlike the other three, Europeana is **query-driven, not crawled** — it aggregates far too much to page wholesale, and its value is concentrated in Judaica that only specific terms reach. This is the source that supplies the ritual-object layer: 1,073 records survive `reusability=open&qf=TYPE:IMAGE&media=true`.

- [ ] **Step 1: Create the fixture**

`pipeline/tests/fixtures/europeana_page.json`:

```json
{
  "success": true,
  "totalResults": 2,
  "items": [
    {
      "id": "/90402/BK_1970_116",
      "title": ["Hanukkah Lamp"],
      "dcDescription": ["Silver Hanukkah lamp, Amsterdam"],
      "edmIsShownAt": ["https://www.rijksmuseum.nl/en/collection/BK-1970-116"],
      "edmPreview": ["https://api.europeana.eu/thumbnail/v2/url.json?uri=example"],
      "rights": ["http://creativecommons.org/publicdomain/mark/1.0/"],
      "dataProvider": ["Rijksmuseum"],
      "year": ["1750"],
      "edmConceptLabel": [{"def": "lamp"}]
    },
    {
      "id": "/111/restricted_item",
      "title": ["Restricted Menorah"],
      "edmIsShownAt": ["https://example.test/restricted"],
      "edmPreview": ["https://example.test/thumb.jpg"],
      "rights": ["http://rightsstatements.org/vocab/InC/1.0/"],
      "dataProvider": ["Some Archive"],
      "year": ["1800"]
    }
  ]
}
```

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_europeana.py`:

```python
import json
from pathlib import Path

from pipeline.sources import europeana

FIXTURE = Path(__file__).parent / "fixtures" / "europeana_page.json"


def load():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_parses_public_domain_mark_record():
    objects = europeana.parse_page(load())
    assert len(objects) == 1
    lamp = objects[0]
    assert lamp.source == "europeana"
    assert lamp.source_id == "/90402/BK_1970_116"
    assert lamp.title == "Hanukkah Lamp"
    assert lamp.date_display == "1750"
    assert lamp.culture == "Rijksmuseum"
    assert lamp.page_url == "https://www.rijksmuseum.nl/en/collection/BK-1970-116"
    assert lamp.rights == "https://creativecommons.org/publicdomain/mark/1.0/"


def test_rejects_rights_reserved_record():
    titles = {o.title for o in europeana.parse_page(load())}
    assert "Restricted Menorah" not in titles


def test_search_sends_multilingual_terms_and_open_filters():
    captured = {}

    def fake_fetch(url, params, cache_dir, session=None):
        captured.update(params)
        return load()

    europeana.search(
        ["hanukkah lamp", "Chanukkaleuchter", "lampka chanukowa"],
        Path("/tmp/unused"),
        rows=20,
        fetch=fake_fetch,
    )

    assert captured["reusability"] == "open"
    assert captured["media"] == "true"
    assert captured["qf"] == "TYPE:IMAGE"
    assert captured["rows"] == 20
    assert "Chanukkaleuchter" in captured["query"]
    assert "lampka chanukowa" in captured["query"]


def test_search_returns_parsed_objects():
    objects = europeana.search(
        ["hanukkah lamp"],
        Path("/tmp/unused"),
        rows=20,
        fetch=lambda url, params, cache_dir, session=None: load(),
    )
    assert [o.title for o in objects] == ["Hanukkah Lamp"]


def test_api_key_defaults_to_demo(monkeypatch):
    monkeypatch.delenv("EUROPEANA_KEY", raising=False)
    assert europeana.api_key() == "api2demo"
    monkeypatch.setenv("EUROPEANA_KEY", "personal-key")
    assert europeana.api_key() == "personal-key"
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_europeana.py -v`
Expected: FAIL — `ImportError: cannot import name 'europeana'`

- [ ] **Step 4: Write the implementation**

`pipeline/src/pipeline/sources/europeana.py`:

```python
"""Europeana adapter — the ritual-object layer.

Europeana is query-driven rather than crawled: it aggregates far too much to
page wholesale, and its Judaica value is reached only by specific terms.
1,073 records survive reusability=open + TYPE:IMAGE + media=true.

Europeana indexes multilingually and English-only queries undercount it badly
("seder plate" returns 1 result, titled "Seder-Teller"), so callers must pass
continental-European terms alongside English ones.
"""

import os
from collections.abc import Sequence
from pathlib import Path

from pipeline import http_cache
from pipeline.models import MuseumObject
from pipeline.rights import is_open, normalize

API_URL = "https://api.europeana.eu/record/v2/search.json"
DEMO_KEY = "api2demo"


def api_key() -> str:
    """The shared demo key is development-only; set EUROPEANA_KEY before launch."""
    return os.environ.get("EUROPEANA_KEY") or DEMO_KEY


def _first(record: dict, key: str) -> str:
    value = record.get(key)
    if isinstance(value, list):
        return str(value[0]).strip() if value else ""
    return str(value).strip() if value else ""


def parse_page(payload: dict) -> list[MuseumObject]:
    objects: list[MuseumObject] = []
    for record in payload.get("items", []):
        rights_value = _first(record, "rights")
        if not is_open(rights_value):
            continue

        image_url = _first(record, "edmPreview")
        page_url = _first(record, "edmIsShownAt")
        if not image_url or not page_url:
            continue

        objects.append(MuseumObject(
            source="europeana",
            source_id=_first(record, "id"),
            title=_first(record, "title"),
            date_display=_first(record, "year"),
            culture=_first(record, "dataProvider"),
            classification=_first(record, "edmDatasetName"),
            medium=_first(record, "dcDescription"),
            rights=normalize(rights_value),
            image_url=image_url,
            page_url=page_url,
        ))
    return objects


def search(
    terms: Sequence[str],
    cache_dir: Path,
    rows: int = 50,
    fetch=http_cache.get_json,
) -> list[MuseumObject]:
    """Search openly-licensed images for any of `terms`.

    Pass multilingual terms — English alone will undercount badly.
    """
    cleaned = [t.strip() for t in terms if t.strip()]
    if not cleaned:
        return []

    query = " OR ".join(f'"{t}"' for t in cleaned)
    payload = fetch(
        API_URL,
        {
            "wskey": api_key(),
            "query": query,
            "reusability": "open",
            "qf": "TYPE:IMAGE",
            "media": "true",
            "rows": rows,
        },
        cache_dir,
    )
    return parse_page(payload)
```

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_europeana.py -v`
Expected: PASS — 5 passed

- [ ] **Step 6: Commit**

```bash
git add pipeline/src/pipeline/sources/europeana.py pipeline/tests/test_europeana.py pipeline/tests/fixtures/europeana_page.json
git commit -m "feat(pipeline): Europeana adapter with multilingual open-rights search"
```

---

### Task 8: Sefaria client

**Files:**
- Create: `pipeline/src/pipeline/sefaria.py`
- Create: `pipeline/tests/fixtures/sefaria_text.json`
- Create: `pipeline/tests/fixtures/sefaria_topic.json`
- Create: `pipeline/tests/fixtures/sefaria_calendar.json`
- Test: `pipeline/tests/test_sefaria.py`

**Interfaces:**
- Consumes: `http_cache.get_json` (Task 3)
- Produces:
  - `sefaria.Passage` frozen dataclass: `ref: str`, `he_ref: str`, `hebrew: str`, `english: str`, `hebrew_version: str`, `english_version: str`, `hebrew_license: str`, `english_license: str`
  - `sefaria.fetch_passage(ref: str, cache_dir: Path, fetch=http_cache.get_json) -> Passage`
  - `sefaria.fetch_topic_labels(slug: str, cache_dir: Path, fetch=http_cache.get_json) -> dict[str, list[str]]` — `{"en": [...], "he": [...]}`
  - `sefaria.current_parashah(cache_dir: Path, fetch=http_cache.get_json) -> tuple[str, str]` — `(name, ref)`
  - `sefaria.strip_html(value: str) -> str`

Sefaria requires no API key. Its text responses embed HTML footnote markup that must be stripped, and each version carries its own license which the site is required to display.

- [ ] **Step 1: Create the fixtures**

`pipeline/tests/fixtures/sefaria_text.json` (trimmed from the live v3 response for `Exodus.25.31`):

```json
{
  "ref": "Exodus 25:31",
  "heRef": "שמות כ״ה:ל״א",
  "versions": [
    {
      "language": "en",
      "actualLanguage": "en",
      "versionTitle": "THE JPS TANAKH: Gender-Sensitive Edition",
      "license": "CC-BY-NC",
      "text": "You shall make a lampstand of pure gold; the lampstand shall be made of hammered work."
    },
    {
      "language": "he",
      "actualLanguage": "he",
      "versionTitle": "Miqra according to the Masorah",
      "license": "CC-BY-SA",
      "text": "וְעָשִׂ֥יתָ מְנֹרַ֖ת זָהָ֣ב טָה֑וֹר<sup class=\"footnote-marker\">*</sup><i class=\"footnote\">note</i> מִקְשָׁ֞ה"
    }
  ]
}
```

`pipeline/tests/fixtures/sefaria_topic.json`:

```json
{
  "slug": "menorah",
  "titles": [
    {"text": "Chanukkiah", "lang": "en", "primary": true},
    {"text": "חנוכיה", "lang": "he", "primary": true},
    {"text": "Chanukkah Menorah", "lang": "en"},
    {"text": "Candelabras", "lang": "en"},
    {"text": "#Menorah", "lang": "en"}
  ]
}
```

`pipeline/tests/fixtures/sefaria_calendar.json`:

```json
{
  "calendar_items": [
    {
      "title": {"en": "Parashat Hashavua", "he": "פרשת השבוע"},
      "displayValue": {"en": "Eikev", "he": "עקב"},
      "ref": "Deuteronomy 7:12-11:25"
    },
    {
      "title": {"en": "Haftarah", "he": "הפטרה"},
      "displayValue": {"en": "Isaiah 49:14-51:3", "he": ""},
      "ref": "Isaiah 49:14-51:3"
    }
  ]
}
```

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_sefaria.py`:

```python
import json
from pathlib import Path

from pipeline import sefaria

FIXTURES = Path(__file__).parent / "fixtures"


def loader(name):
    payload = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
    return lambda url, params, cache_dir, session=None: payload


def test_strip_html_removes_footnote_markup():
    raw = 'וְעָשִׂ֥יתָ<sup class="footnote-marker">*</sup><i class="footnote">note</i> מִקְשָׁ֞ה'
    assert sefaria.strip_html(raw) == "וְעָשִׂ֥יתָ מִקְשָׁ֞ה"


def test_strip_html_collapses_whitespace():
    assert sefaria.strip_html("a  <b>b</b>   c") == "a b c"


def test_fetch_passage_returns_both_languages():
    passage = sefaria.fetch_passage(
        "Exodus 25:31", Path("/tmp/unused"), fetch=loader("sefaria_text.json")
    )
    assert passage.ref == "Exodus 25:31"
    assert passage.he_ref == "שמות כ״ה:ל״א"
    assert passage.english.startswith("You shall make a lampstand")
    assert passage.hebrew.startswith("וְעָשִׂ֥יתָ")
    assert "<sup" not in passage.hebrew


def test_fetch_passage_captures_licenses_for_attribution():
    passage = sefaria.fetch_passage(
        "Exodus 25:31", Path("/tmp/unused"), fetch=loader("sefaria_text.json")
    )
    assert passage.english_version == "THE JPS TANAKH: Gender-Sensitive Edition"
    assert passage.english_license == "CC-BY-NC"
    assert passage.hebrew_version == "Miqra according to the Masorah"
    assert passage.hebrew_license == "CC-BY-SA"


def test_fetch_topic_labels_splits_by_language_and_cleans_markers():
    labels = sefaria.fetch_topic_labels(
        "menorah", Path("/tmp/unused"), fetch=loader("sefaria_topic.json")
    )
    assert "Chanukkiah" in labels["en"]
    assert "Candelabras" in labels["en"]
    assert "Menorah" in labels["en"], "leading # must be stripped"
    assert labels["he"] == ["חנוכיה"]


def test_current_parashah_extracts_name_and_ref():
    name, ref = sefaria.current_parashah(
        Path("/tmp/unused"), fetch=loader("sefaria_calendar.json")
    )
    assert name == "Eikev"
    assert ref == "Deuteronomy 7:12-11:25"
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_sefaria.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'pipeline.sefaria'`

- [ ] **Step 4: Write the implementation**

`pipeline/src/pipeline/sefaria.py`:

```python
"""Sefaria client. No API key required for any documented endpoint.

Text versions carry their own licenses (CC-BY-NC for the JPS English,
CC-BY-SA for the Masoretic Hebrew) which are NOT CC0 — the site must display
versionTitle and license for every passage it renders.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from pipeline import http_cache

TEXTS_URL = "https://www.sefaria.org/api/v3/texts/{ref}"
TOPIC_URL = "https://www.sefaria.org/api/v2/topics/{slug}"
CALENDAR_URL = "https://www.sefaria.org/api/calendars"

_TAG = re.compile(r"<[^>]+>")
_WHITESPACE = re.compile(r"\s+")


@dataclass(frozen=True)
class Passage:
    ref: str
    he_ref: str
    hebrew: str
    english: str
    hebrew_version: str
    english_version: str
    hebrew_license: str
    english_license: str


def strip_html(value: str) -> str:
    """Remove Sefaria's footnote markup and collapse whitespace."""
    return _WHITESPACE.sub(" ", _TAG.sub(" ", value or "")).strip()


def _flatten(text) -> str:
    if isinstance(text, list):
        return " ".join(_flatten(part) for part in text)
    return str(text or "")


def fetch_passage(
    ref: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> Passage:
    payload = fetch(
        TEXTS_URL.format(ref=ref.replace(" ", ".")),
        {"version": ["english", "hebrew"]},
        cache_dir,
    )
    by_language = {}
    for version in payload.get("versions", []):
        by_language.setdefault(version.get("actualLanguage"), version)

    hebrew = by_language.get("he", {})
    english = by_language.get("en", {})

    return Passage(
        ref=payload.get("ref", ref),
        he_ref=payload.get("heRef", ""),
        hebrew=strip_html(_flatten(hebrew.get("text"))),
        english=strip_html(_flatten(english.get("text"))),
        hebrew_version=hebrew.get("versionTitle", ""),
        english_version=english.get("versionTitle", ""),
        hebrew_license=hebrew.get("license", ""),
        english_license=english.get("license", ""),
    )


def fetch_topic_labels(
    slug: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> dict[str, list[str]]:
    """Every title variant Sefaria knows for a topic, split by language.

    This is the seed for a concept's query set — Sefaria supplies variants
    (Chanukkiah / Menora / Candelabras) that no single label would reach.
    """
    payload = fetch(TOPIC_URL.format(slug=slug), {}, cache_dir)
    labels: dict[str, list[str]] = {"en": [], "he": []}
    for title in payload.get("titles", []):
        language = title.get("lang")
        text = (title.get("text") or "").lstrip("#").strip()
        if language in labels and text and text not in labels[language]:
            labels[language].append(text)
    return labels


def current_parashah(
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> tuple[str, str]:
    """(name, ref) for this week's Torah portion."""
    payload = fetch(CALENDAR_URL, {}, cache_dir)
    for item in payload.get("calendar_items", []):
        if item.get("title", {}).get("en") == "Parashat Hashavua":
            return item.get("displayValue", {}).get("en", ""), item.get("ref", "")
    return "", ""
```

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_sefaria.py -v`
Expected: PASS — 6 passed

- [ ] **Step 6: Commit**

```bash
git add pipeline/src/pipeline/sefaria.py pipeline/tests/test_sefaria.py pipeline/tests/fixtures/sefaria_*.json
git commit -m "feat(pipeline): Sefaria client for passages, topic labels, and calendar"
```

---

### Task 9: The concept spine

**Files:**
- Create: `pipeline/src/pipeline/concepts.py`
- Create: `data/concepts.json`
- Test: `pipeline/tests/test_concepts.py`

**Interfaces:**
- Consumes: nothing at runtime
- Produces:
  - `concepts.Concept` frozen dataclass: `slug: str`, `display_en: str`, `display_he: str`, `labels_en: tuple[str, ...]`, `labels_he: tuple[str, ...]`, `labels_eu: tuple[str, ...]`, `sefaria_topics: tuple[str, ...]`, `refs: tuple[str, ...]`, `aat: str`, `layers: tuple[str, ...]`, `portions: tuple[str, ...]`
  - `concepts.load(path: Path) -> list[Concept]`
  - `concepts.validate(concepts: list[Concept]) -> list[str]` — returns human-readable problems, empty when valid
  - `Concept.all_labels() -> tuple[str, ...]`

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_concepts.py`:

```python
import json
from pathlib import Path

from pipeline import concepts

REPO_CONCEPTS = Path(__file__).parents[2] / "data" / "concepts.json"


def write(tmp_path, payload):
    path = tmp_path / "concepts.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def minimal(**overrides):
    base = {
        "slug": "oil-lamp",
        "display_en": "Oil lamp",
        "display_he": "נר",
        "labels_en": ["oil lamp", "lamp"],
        "labels_he": ["נר"],
        "labels_eu": ["Öllampe", "lampka oliwna"],
        "sefaria_topics": ["oil-lamp"],
        "refs": ["Exodus 25:31"],
        "aat": "300037588",
        "layers": ["biblical-world"],
        "portions": ["Terumah"],
    }
    base.update(overrides)
    return base


def test_loads_concepts(tmp_path):
    loaded = concepts.load(write(tmp_path, [minimal()]))
    assert len(loaded) == 1
    assert loaded[0].slug == "oil-lamp"
    assert loaded[0].labels_eu == ("Öllampe", "lampka oliwna")


def test_all_labels_merges_every_language(tmp_path):
    concept = concepts.load(write(tmp_path, [minimal()]))[0]
    labels = concept.all_labels()
    assert "oil lamp" in labels
    assert "נר" in labels
    assert "Öllampe" in labels


def test_validate_accepts_a_good_concept(tmp_path):
    assert concepts.validate(concepts.load(write(tmp_path, [minimal()]))) == []


def test_validate_rejects_duplicate_slugs(tmp_path):
    loaded = concepts.load(write(tmp_path, [minimal(), minimal()]))
    problems = concepts.validate(loaded)
    assert any("duplicate slug" in p for p in problems)


def test_validate_requires_refs_and_labels(tmp_path):
    loaded = concepts.load(write(tmp_path, [minimal(refs=[], labels_en=[])]))
    problems = concepts.validate(loaded)
    assert any("no refs" in p for p in problems)
    assert any("no English labels" in p for p in problems)


def test_validate_requires_european_labels(tmp_path):
    """Europeana is undercounted badly by English-only queries."""
    loaded = concepts.load(write(tmp_path, [minimal(labels_eu=[])]))
    assert any("no labels_eu" in p for p in concepts.validate(loaded))


def test_repo_spine_is_valid_and_in_scope():
    loaded = concepts.load(REPO_CONCEPTS)
    assert concepts.validate(loaded) == []
    assert 12 <= len(loaded) <= 15, "v1 scope is 12-15 concepts"
    portions = {p for c in loaded for p in c.portions}
    assert len(portions) == 3, "v1 scope is 3 portions"


def test_every_portion_has_at_least_three_concepts():
    loaded = concepts.load(REPO_CONCEPTS)
    for portion in {p for c in loaded for p in c.portions}:
        covering = [c for c in loaded if portion in c.portions]
        assert len(covering) >= 3, f"{portion} has only {len(covering)} concepts"
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_concepts.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'pipeline.concepts'`

- [ ] **Step 3: Write the implementation**

`pipeline/src/pipeline/concepts.py`:

```python
"""The concept spine: the hand-written list of things this project is about.

labels_* are query sets, not display names. The Met's search returns an
Egyptian Book of the Dead for "menorah", and Europeana files a seder plate
under "Seder-Teller" — one label per concept finds neither.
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
```

- [ ] **Step 4: Write the spine**

`data/concepts.json` — 12 concepts across Bereshit, Terumah, and Emor. Terumah is the Tabernacle-furnishing portion and carries the most object-dense text in the Torah; Emor covers the festival calendar; Bereshit anchors the beginning. Every concept needs at least one `ref` that genuinely discusses it and European-language labels for Europeana.

```json
[
  {
    "slug": "menorah",
    "display_en": "Menorah",
    "display_he": "מנורה",
    "labels_en": ["menorah", "lampstand", "candelabrum", "seven-branched lamp"],
    "labels_he": ["מנורה"],
    "labels_eu": ["Menora", "Leuchter", "kandelaber", "chandelier à sept branches"],
    "sefaria_topics": ["menorah1"],
    "refs": ["Exodus 25:31", "Numbers 8:2"],
    "aat": "300264322",
    "layers": ["biblical-world", "ritual-object"],
    "portions": ["Terumah"]
  },
  {
    "slug": "oil-lamp",
    "display_en": "Oil lamp",
    "display_he": "נר",
    "labels_en": ["oil lamp", "lamp", "terracotta lamp"],
    "labels_he": ["נר"],
    "labels_eu": ["Öllampe", "olielamp", "lampka oliwna", "lampe à huile", "λυχνάρι"],
    "sefaria_topics": ["oil-lamp"],
    "refs": ["Exodus 27:20", "Mishnah Shabbat 2:1"],
    "aat": "300037588",
    "layers": ["biblical-world", "ritual-object"],
    "portions": ["Terumah", "Emor"]
  },
  {
    "slug": "ark",
    "display_en": "Ark of the Covenant",
    "display_he": "ארון הברית",
    "labels_en": ["ark of the covenant", "torah ark", "aron kodesh"],
    "labels_he": ["ארון הברית", "ארון קודש"],
    "labels_eu": ["Bundeslade", "Ark van het Verbond", "Arka Przymierza", "Arche d'alliance"],
    "sefaria_topics": ["ark-of-the-covenant"],
    "refs": ["Exodus 25:10"],
    "aat": "300234115",
    "layers": ["biblical-world", "ritual-object"],
    "portions": ["Terumah"]
  },
  {
    "slug": "incense-altar",
    "display_en": "Incense altar",
    "display_he": "מזבח הקטורת",
    "labels_en": ["incense altar", "altar", "censer", "thymiaterion"],
    "labels_he": ["מזבח", "מחתה"],
    "labels_eu": ["Räucheraltar", "wierookaltaar", "ołtarz kadzenia", "brûle-parfum"],
    "sefaria_topics": ["incense"],
    "refs": ["Exodus 30:1"],
    "aat": "300198841",
    "layers": ["biblical-world"],
    "portions": ["Terumah"]
  },
  {
    "slug": "priestly-vestments",
    "display_en": "Priestly vestments",
    "display_he": "בגדי כהונה",
    "labels_en": ["vestment", "ephod", "breastplate", "priestly garment"],
    "labels_he": ["אפוד", "חושן", "בגדי כהונה"],
    "labels_eu": ["Priestergewand", "priestergewaad", "szaty kapłańskie", "vêtement sacerdotal"],
    "sefaria_topics": ["priestly-garments"],
    "refs": ["Exodus 28:4", "Leviticus 21:10"],
    "aat": "300209285",
    "layers": ["biblical-world", "ritual-object"],
    "portions": ["Terumah", "Emor"]
  },
  {
    "slug": "shofar",
    "display_en": "Shofar",
    "display_he": "שופר",
    "labels_en": ["shofar", "ram's horn", "horn trumpet"],
    "labels_he": ["שופר"],
    "labels_eu": ["Schofar", "sjofar", "szofar", "chofar"],
    "sefaria_topics": ["shofar"],
    "refs": ["Leviticus 23:24", "Mishnah Rosh Hashanah 3:2"],
    "aat": "300041955",
    "layers": ["ritual-object", "jewish-life"],
    "portions": ["Emor"]
  },
  {
    "slug": "lulav-etrog",
    "display_en": "Lulav and etrog",
    "display_he": "לולב ואתרוג",
    "labels_en": ["etrog", "citron", "lulav", "palm frond"],
    "labels_he": ["אתרוג", "לולב"],
    "labels_eu": ["Etrog", "Zitronatzitrone", "cedro", "cédrat"],
    "sefaria_topics": ["lulav"],
    "refs": ["Leviticus 23:40", "Mishnah Sukkah 3:1"],
    "aat": "300379516",
    "layers": ["ritual-object", "jewish-life"],
    "portions": ["Emor"]
  },
  {
    "slug": "showbread-table",
    "display_en": "Table of showbread",
    "display_he": "שולחן לחם הפנים",
    "labels_en": ["showbread table", "offering table", "bread offering"],
    "labels_he": ["שולחן", "לחם הפנים"],
    "labels_eu": ["Schaubrottisch", "toonbroodtafel", "stół chlebów pokładnych"],
    "sefaria_topics": ["showbread"],
    "refs": ["Exodus 25:23", "Leviticus 24:5"],
    "aat": "300038336",
    "layers": ["biblical-world"],
    "portions": ["Terumah", "Emor"]
  },
  {
    "slug": "cherubim",
    "display_en": "Cherubim",
    "display_he": "כרובים",
    "labels_en": ["cherub", "cherubim", "winged figure", "winged genius"],
    "labels_he": ["כרוב", "כרובים"],
    "labels_eu": ["Cherub", "cherubijn", "cherubin", "chérubin"],
    "sefaria_topics": ["cherubim"],
    "refs": ["Genesis 3:24", "Exodus 25:18"],
    "aat": "300250147",
    "layers": ["biblical-world", "fine-art"],
    "portions": ["Bereshit", "Terumah"]
  },
  {
    "slug": "tree-of-life",
    "display_en": "Tree of life",
    "display_he": "עץ החיים",
    "labels_en": ["tree of life", "sacred tree", "garden of eden"],
    "labels_he": ["עץ החיים", "גן עדן"],
    "labels_eu": ["Lebensbaum", "levensboom", "drzewo życia", "arbre de vie"],
    "sefaria_topics": ["tree-of-life"],
    "refs": ["Genesis 2:9"],
    "aat": "300386292",
    "layers": ["biblical-world", "fine-art"],
    "portions": ["Bereshit"]
  },
  {
    "slug": "serpent",
    "display_en": "Serpent",
    "display_he": "נחש",
    "labels_en": ["serpent", "snake", "adam and eve"],
    "labels_he": ["נחש"],
    "labels_eu": ["Schlange", "slang", "wąż", "serpent"],
    "sefaria_topics": ["snakes"],
    "refs": ["Genesis 3:1"],
    "aat": "300250148",
    "layers": ["biblical-world", "fine-art"],
    "portions": ["Bereshit"]
  },
  {
    "slug": "creation",
    "display_en": "Creation",
    "display_he": "בריאת העולם",
    "labels_en": ["creation", "genesis", "creation of the world"],
    "labels_he": ["בריאה", "בראשית"],
    "labels_eu": ["Schöpfung", "schepping", "stworzenie świata", "création du monde"],
    "sefaria_topics": ["creation"],
    "refs": ["Genesis 1:1"],
    "aat": "300380246",
    "layers": ["fine-art"],
    "portions": ["Bereshit"]
  }
]
```

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_concepts.py -v`
Expected: PASS — 8 passed

- [ ] **Step 6: Commit**

```bash
git add pipeline/src/pipeline/concepts.py pipeline/tests/test_concepts.py data/concepts.json
git commit -m "feat(pipeline): concept spine with 12 concepts across 3 portions"
```

---

### Task 10: Candidate generation and scoring

**Files:**
- Create: `pipeline/src/pipeline/candidates.py`
- Test: `pipeline/tests/test_candidates.py`

**Interfaces:**
- Consumes: `Concept` (Task 9), `MuseumObject` (Task 1), `db.search` (Task 1)
- Produces:
  - `candidates.Candidate` frozen dataclass: `concept_slug: str`, `object: MuseumObject`, `score: int`, `reasons: tuple[str, ...]`
  - `candidates.score_object(concept: Concept, obj: MuseumObject) -> tuple[int, tuple[str, ...]]`
  - `candidates.generate(conn, concept: Concept, extra_objects: list[MuseumObject], limit: int = 20) -> list[Candidate]`
  - `candidates.MIN_SCORE: int`

Scoring exists because the Met returned an Egyptian Book of the Dead as the second hit for "menorah". An AAT match is worth more than any keyword match, because it is an assertion by the museum rather than a coincidence of words.

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_candidates.py`:

```python
from pathlib import Path

from pipeline import candidates, concepts, db
from pipeline.models import MuseumObject


def concept():
    return concepts.Concept(
        slug="oil-lamp",
        display_en="Oil lamp",
        display_he="נר",
        labels_en=("oil lamp", "lamp"),
        labels_he=("נר",),
        labels_eu=("Öllampe",),
        sefaria_topics=("oil-lamp",),
        refs=("Exodus 27:20",),
        aat="300037588",
        layers=("biblical-world",),
        portions=("Terumah",),
    )


def obj(**overrides):
    defaults = dict(
        source="met",
        source_id="1",
        title="Terracotta oil lamp",
        classification="Vases",
        culture="Roman",
        medium="Terracotta",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://example.test/a.jpg",
        page_url="https://example.test/a",
    )
    defaults.update(overrides)
    return MuseumObject(**defaults)


def test_aat_match_scores_highest():
    score, reasons = candidates.score_object(
        concept(), obj(aat_urls=("http://vocab.getty.edu/page/aat/300037588",))
    )
    assert score >= 10
    assert any("AAT" in r for r in reasons)


def test_title_label_match_scores():
    score, reasons = candidates.score_object(concept(), obj())
    assert score >= 3
    assert any("title" in r for r in reasons)


def test_unrelated_object_scores_below_threshold():
    score, _ = candidates.score_object(
        concept(), obj(title="Book of the Dead of the Priest of Horus",
                       classification="", culture="Egyptian", medium="Papyrus")
    )
    assert score < candidates.MIN_SCORE


def test_object_without_image_is_rejected_outright():
    score, reasons = candidates.score_object(
        concept(), obj(source="cleveland", image_url="")
    )
    assert score == 0
    assert any("no image" in r for r in reasons)


def test_met_object_without_image_still_scores():
    """The Met CSV carries no image column; images are hydrated later."""
    score, _ = candidates.score_object(concept(), obj(source="met", image_url=""))
    assert score >= candidates.MIN_SCORE


def test_closed_rights_rejected_outright():
    score, reasons = candidates.score_object(
        concept(), obj(rights="https://creativecommons.org/licenses/by/4.0/")
    )
    assert score == 0
    assert any("rights" in r for r in reasons)


def test_generate_returns_sorted_candidates_above_threshold():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        obj(source_id="1", title="Terracotta oil lamp"),
        obj(source_id="2", title="Bronze lamp",
            aat_urls=("http://vocab.getty.edu/page/aat/300037588",)),
        obj(source_id="3", title="Marble portrait bust", classification="Sculpture"),
    ])

    results = candidates.generate(conn, concept(), extra_objects=[])
    assert [c.object.source_id for c in results] == ["2", "1"]
    assert results[0].score > results[1].score
    assert all(c.concept_slug == "oil-lamp" for c in results)


def test_generate_includes_extra_objects_from_query_driven_sources():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    extra = obj(source="europeana", source_id="/1/x", title="Öllampe")

    results = candidates.generate(conn, concept(), extra_objects=[extra])
    assert any(c.object.source == "europeana" for c in results)


def test_generate_deduplicates_by_object_key():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    duplicate = obj(source_id="1", title="Terracotta oil lamp")
    db.upsert_objects(conn, [duplicate])

    results = candidates.generate(conn, concept(), extra_objects=[duplicate])
    assert len(results) == 1
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_candidates.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'pipeline.candidates'`

- [ ] **Step 3: Write the implementation**

`pipeline/src/pipeline/candidates.py`:

```python
"""Candidate generation: propose pairings, never publish them.

Every candidate goes to the review page. This module's job is to put good
matches near the top, not to be right — the Met's search ranked an Egyptian
Book of the Dead second for "menorah", and no scoring function fixes that.
"""

import sqlite3
from dataclasses import dataclass

from pipeline import db
from pipeline.concepts import Concept
from pipeline.models import MuseumObject
from pipeline.rights import is_open

MIN_SCORE = 3

#: Sources whose objects arrive without an image URL and get one later.
#: The Met's CSV dump has no image column, so its images are hydrated from
#: the live API in cli.cmd_candidates — after scoring, so we only spend
#: requests on objects that actually matched something.
HYDRATABLE_SOURCES = frozenset({"met"})

_AAT_POINTS = 10
_TITLE_POINTS = 3
_CLASSIFICATION_POINTS = 2
_BLOB_POINTS = 1


@dataclass(frozen=True)
class Candidate:
    concept_slug: str
    object: MuseumObject
    score: int
    reasons: tuple[str, ...]


def score_object(concept: Concept, obj: MuseumObject) -> tuple[int, tuple[str, ...]]:
    """Score one object against one concept, with the reasoning kept.

    Reasons are shown on the review page so a human can see why something was
    proposed before accepting it.
    """
    if not obj.image_url and obj.source not in HYDRATABLE_SOURCES:
        return 0, ("rejected: no image",)
    if not is_open(obj.rights):
        return 0, ("rejected: rights not open",)

    score = 0
    reasons: list[str] = []

    if concept.aat and any(concept.aat in url for url in obj.aat_urls):
        score += _AAT_POINTS
        reasons.append(f"AAT {concept.aat} asserted by the museum")

    title = obj.title.lower()
    classification = obj.classification.lower()
    blob = obj.search_blob.lower()

    for label in concept.all_labels():
        needle = label.lower()
        if needle in title:
            score += _TITLE_POINTS
            reasons.append(f"title contains '{label}'")
        elif needle in classification:
            score += _CLASSIFICATION_POINTS
            reasons.append(f"classification contains '{label}'")
        elif needle in blob:
            score += _BLOB_POINTS
            reasons.append(f"metadata mentions '{label}'")

    return score, tuple(reasons)


def generate(
    conn: sqlite3.Connection,
    concept: Concept,
    extra_objects: list[MuseumObject],
    limit: int = 20,
) -> list[Candidate]:
    """Candidates for one concept, best first.

    `extra_objects` carries results from query-driven sources (Europeana),
    which are searched per-concept rather than crawled into the database.
    """
    pool: dict[str, MuseumObject] = {}
    for obj in db.search(conn, list(concept.all_labels()), limit=limit * 5):
        pool[obj.key] = obj
    for obj in extra_objects:
        pool.setdefault(obj.key, obj)

    scored: list[Candidate] = []
    for obj in pool.values():
        score, reasons = score_object(concept, obj)
        if score >= MIN_SCORE:
            scored.append(Candidate(concept.slug, obj, score, reasons))

    scored.sort(key=lambda c: (-c.score, c.object.key))
    return scored[:limit]
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_candidates.py -v`
Expected: PASS — 9 passed

- [ ] **Step 5: Commit**

```bash
git add pipeline/src/pipeline/candidates.py pipeline/tests/test_candidates.py
git commit -m "feat(pipeline): candidate scoring with AAT-weighted matching"
```

---

### Task 11: Ingest and candidate CLI

**Files:**
- Create: `pipeline/src/pipeline/cli.py`
- Create: `.gitignore`
- Test: `pipeline/tests/test_cli.py`

**Interfaces:**
- Consumes: every module from Tasks 1–10
- Produces:
  - `cli.cmd_ingest(args) -> int`
  - `cli.cmd_candidates(args) -> int` — writes `data/candidates.json`
  - `cli.candidates_payload(items: list[Candidate], concepts_by_slug: dict) -> list[dict]`
  - `cli.hydrate(items: list[Candidate], cache_dir: Path, fetch_image=met.fetch_image) -> list[Candidate]` — fills in Met image URLs, dropping objects that fail
  - `python -m pipeline.cli ingest --source {met,cleveland,aic}` and `python -m pipeline.cli candidates`

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_cli.py`:

```python
import json

from pipeline import candidates, cli, concepts
from pipeline.models import MuseumObject


def make_concept():
    return concepts.Concept(
        slug="oil-lamp", display_en="Oil lamp", display_he="נר",
        labels_en=("oil lamp",), labels_he=("נר",), labels_eu=("Öllampe",),
        sefaria_topics=("oil-lamp",), refs=("Exodus 27:20",),
        aat="300037588", layers=("biblical-world",), portions=("Terumah",),
    )


def make_candidate():
    obj = MuseumObject(
        source="met", source_id="241000", title="Terracotta oil lamp",
        date_display="1st century A.D.", culture="Roman",
        classification="Vases", medium="Terracotta",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://example.test/a.jpg", page_url="https://example.test/a",
    )
    return candidates.Candidate("oil-lamp", obj, 5, ("title contains 'oil lamp'",))


def test_candidates_payload_is_review_page_shaped():
    payload = cli.candidates_payload(
        [make_candidate()], {"oil-lamp": make_concept()}
    )
    assert len(payload) == 1
    entry = payload[0]
    assert entry["id"] == "oil-lamp::met:241000"
    assert entry["concept"]["slug"] == "oil-lamp"
    assert entry["concept"]["display_en"] == "Oil lamp"
    assert entry["object"]["title"] == "Terracotta oil lamp"
    assert entry["object"]["image_url"] == "https://example.test/a.jpg"
    assert entry["score"] == 5
    assert entry["reasons"] == ["title contains 'oil lamp'"]


def test_candidates_payload_is_json_serializable():
    payload = cli.candidates_payload([make_candidate()], {"oil-lamp": make_concept()})
    assert json.loads(json.dumps(payload)) == payload


def test_hydrate_fills_in_met_image_urls():
    met_candidate = candidates.Candidate(
        "oil-lamp",
        MuseumObject(
            source="met", source_id="241000", title="Terracotta oil lamp",
            rights="https://creativecommons.org/publicdomain/zero/1.0/",
            image_url="", page_url="https://example.test/a",
        ),
        5, ("title contains 'oil lamp'",),
    )
    hydrated = cli.hydrate(
        [met_candidate], Path("/tmp/unused"),
        fetch_image=lambda oid, cache, **kw: "https://images.metmuseum.org/x.jpg",
    )
    assert len(hydrated) == 1
    assert hydrated[0].object.image_url == "https://images.metmuseum.org/x.jpg"
    assert hydrated[0].score == 5


def test_hydrate_drops_met_objects_with_no_usable_image():
    met_candidate = candidates.Candidate(
        "oil-lamp",
        MuseumObject(
            source="met", source_id="241000", title="Terracotta oil lamp",
            rights="https://creativecommons.org/publicdomain/zero/1.0/",
            image_url="", page_url="https://example.test/a",
        ),
        5, (),
    )
    assert cli.hydrate(
        [met_candidate], Path("/tmp/unused"),
        fetch_image=lambda oid, cache, **kw: "",
    ) == []


def test_hydrate_skips_objects_that_already_have_an_image():
    """make_candidate() is a Met object whose image_url is already set."""
    calls = []

    def spy(object_id, cache_dir, **kwargs):
        calls.append(object_id)
        return "https://should-not-be-called.test/x.jpg"

    hydrated = cli.hydrate([make_candidate()], Path("/tmp/unused"), fetch_image=spy)

    assert calls == [], "no request should be made when an image is present"
    assert len(hydrated) == 1
    assert hydrated[0].object.image_url == "https://example.test/a.jpg"
```

The test module needs two more imports at the top:

```python
from pathlib import Path

from pipeline.models import MuseumObject
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_cli.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'pipeline.cli'`

- [ ] **Step 3: Write the implementation**

`pipeline/src/pipeline/cli.py`:

```python
"""Pipeline entry points.

    python -m pipeline.cli ingest --source met
    python -m pipeline.cli candidates
"""

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

from pipeline import candidates as candidates_mod
from pipeline import concepts as concepts_mod
from pipeline import db, http_cache
from pipeline.candidates import Candidate
from pipeline.sources import aic, cleveland, europeana, met

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
DB_PATH = DATA_DIR / "objects.db"
CONCEPTS_PATH = DATA_DIR / "concepts.json"
CANDIDATES_PATH = DATA_DIR / "candidates.json"


def _ingest_met(conn) -> int:
    """Stream the 317 MB dump straight into SQLite without buffering it."""
    import csv
    import io
    import urllib.request

    with urllib.request.urlopen(met.MET_CSV_URL) as response:
        handle = io.TextIOWrapper(response, encoding="utf-8-sig", newline="")
        return db.upsert_objects(conn, met.parse_csv(handle))


def cmd_ingest(args) -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = db.connect(DB_PATH)
    db.create_schema(conn)

    if args.source == "met":
        count = _ingest_met(conn)
    elif args.source == "cleveland":
        count = db.upsert_objects(conn, cleveland.fetch_all(CACHE_DIR))
    elif args.source == "aic":
        count = db.upsert_objects(conn, aic.fetch_all(CACHE_DIR))
    else:
        print(f"unknown source: {args.source}", file=sys.stderr)
        return 1

    print(f"ingested {count} objects from {args.source}")
    return 0


def candidates_payload(
    items: list[Candidate],
    concepts_by_slug: dict[str, concepts_mod.Concept],
) -> list[dict]:
    """Shape candidates for the review page."""
    payload = []
    for item in items:
        concept = concepts_by_slug[item.concept_slug]
        payload.append({
            "id": f"{item.concept_slug}::{item.object.key}",
            "score": item.score,
            "reasons": list(item.reasons),
            "concept": {
                "slug": concept.slug,
                "display_en": concept.display_en,
                "display_he": concept.display_he,
                "refs": list(concept.refs),
            },
            "object": {
                "source": item.object.source,
                "source_id": item.object.source_id,
                "title": item.object.title,
                "date_display": item.object.date_display,
                "culture": item.object.culture,
                "classification": item.object.classification,
                "medium": item.object.medium,
                "rights": item.object.rights,
                "image_url": item.object.image_url,
                "page_url": item.object.page_url,
            },
        })
    return payload


def hydrate(
    items: list[Candidate],
    cache_dir: Path,
    fetch_image=met.fetch_image,
) -> list[Candidate]:
    """Fill in Met image URLs, dropping objects that no longer qualify.

    Runs after scoring so we only spend requests on objects that matched. This
    is also the spec's re-verification against the two-year-stale dump: an
    object that lost public-domain status gets no URL and is dropped here.
    """
    hydrated: list[Candidate] = []
    for item in items:
        obj = item.object
        if obj.source not in candidates_mod.HYDRATABLE_SOURCES or obj.image_url:
            hydrated.append(item)
            continue

        image_url = fetch_image(obj.source_id, cache_dir)
        if not image_url:
            continue

        hydrated.append(Candidate(
            item.concept_slug,
            replace(obj, image_url=image_url),
            item.score,
            item.reasons,
        ))
    return hydrated


def cmd_candidates(args) -> int:
    spine = concepts_mod.load(CONCEPTS_PATH)
    problems = concepts_mod.validate(spine)
    if problems:
        for problem in problems:
            print(f"concepts.json: {problem}", file=sys.stderr)
        return 1

    conn = db.connect(DB_PATH)
    db.create_schema(conn)

    all_candidates: list[Candidate] = []
    for concept in spine:
        extra = europeana.search(
            list(concept.labels_en) + list(concept.labels_eu),
            CACHE_DIR,
        )
        all_candidates.extend(
            candidates_mod.generate(conn, concept, extra_objects=extra)
        )

    all_candidates = hydrate(all_candidates, CACHE_DIR)
    payload = candidates_payload(all_candidates, {c.slug: c for c in spine})
    CANDIDATES_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"wrote {len(payload)} candidates to {CANDIDATES_PATH}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest", help="load a museum source into SQLite")
    ingest.add_argument("--source", required=True, choices=["met", "cleveland", "aic"])
    ingest.set_defaults(func=cmd_ingest)

    cand = sub.add_parser("candidates", help="generate candidate pairings for review")
    cand.set_defaults(func=cmd_candidates)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
```

`.gitignore` at the repo root:

```
data/cache/
data/objects.db
data/candidates.json
__pycache__/
*.pyc
.pytest_cache/
node_modules/
site/dist/
site/.astro/
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_cli.py -v`
Expected: PASS — 5 passed

- [ ] **Step 5: Run the whole suite**

Run: `cd pipeline && python -m pytest -v`
Expected: PASS — all tests from Tasks 1–11

- [ ] **Step 6: Ingest for real and generate candidates**

These hit the network and take time — the Met dump is 317 MB.

```bash
cd pipeline && python -m pipeline.cli ingest --source cleveland
```

```bash
cd pipeline && python -m pipeline.cli ingest --source met
```

```bash
cd pipeline && python -m pipeline.cli candidates
```

Expected: `data/candidates.json` exists and is non-empty. If a concept produced zero candidates, its `labels_*` are too narrow — widen them in `data/concepts.json` and rerun. **Do not lower `MIN_SCORE` to manufacture candidates.**

- [ ] **Step 7: Commit**

```bash
git add pipeline/src/pipeline/cli.py pipeline/tests/test_cli.py .gitignore
git commit -m "feat(pipeline): ingest and candidate-generation CLI"
```

---

### Task 12: The review page

**Files:**
- Create: `review/index.html`
- Create: `review/README.md`

**Interfaces:**
- Consumes: `data/candidates.json` (Task 11)
- Produces: `data/approvals.json` —
  `{"approved": [{"id": "oil-lamp::met:241000", "link_type": "parallel"}, ...], "rejected": ["..."]}`

A single local file, opened from disk, never deployed. It exists because hand-editing approval flags across hundreds of noisy candidates is where this project would quietly die.

Approving now records **what kind of link this is**, not just that it passed. The keys are `1` parallel, `2` contextual, `3` direct — approving with a number instead of `y` sets the type. Plain `y` means `parallel`, which is the honest default for a match found by label similarity.

- [ ] **Step 1: Write the review page**

`review/index.html`:

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Sefaria × Museums — Review</title>
<style>
  :root { color-scheme: light dark; }
  body { font: 16px/1.5 system-ui, sans-serif; margin: 0; padding: 2rem;
         max-width: 60rem; margin-inline: auto; }
  #drop { border: 2px dashed currentColor; padding: 3rem; text-align: center;
          border-radius: 8px; opacity: .7; }
  figure { margin: 0; }
  img { max-width: 100%; max-height: 55vh; object-fit: contain;
        background: #0002; border-radius: 4px; }
  .meta { display: flex; gap: 2rem; flex-wrap: wrap; margin-block: 1rem; }
  .concept { font-size: 1.6rem; font-weight: 600; }
  .reasons { font-size: .85rem; opacity: .75; }
  .progress { position: sticky; top: 0; padding: .5rem 0;
              background: Canvas; font-variant-numeric: tabular-nums; }
  kbd { border: 1px solid currentColor; border-radius: 3px; padding: 0 .3rem; }
  button { font: inherit; padding: .5rem 1rem; margin-right: .5rem; }
</style>
</head>
<body>
<div class="progress" id="progress">Load <code>data/candidates.json</code> to begin.</div>
<div id="drop">Drag <code>data/candidates.json</code> here, or
  <input type="file" id="file" accept="application/json"></div>
<main id="card" hidden>
  <div class="concept" id="concept"></div>
  <div class="reasons" id="reasons"></div>
  <figure><img id="image" alt=""></figure>
  <div class="meta">
    <div><strong id="title"></strong><br><span id="details"></span></div>
    <div><a id="page" target="_blank" rel="noopener">View at museum ↗</a><br>
         <span id="rights"></span></div>
  </div>
  <button data-verdict="parallel">Parallel <kbd>1</kbd></button>
  <button data-verdict="contextual">Contextual <kbd>2</kbd></button>
  <button data-verdict="direct">Direct <kbd>3</kbd></button>
  <button data-verdict="reject">Reject <kbd>n</kbd></button>
  <button data-verdict="skip">Skip <kbd>?</kbd></button>
  <button id="download">Download approvals.json</button>
  <p class="reasons">
    <strong>parallel</strong> — looks alike, nobody claimed a link ·
    <strong>contextual</strong> — a scholar connects this text to this kind of object ·
    <strong>direct</strong> — a scholar discusses this text and this object.
    Contextual and direct need a citation added to <code>data/claims.json</code>,
    or the build will refuse them.
  </p>
</main>
<script>
let items = [], index = 0;
const approved = [], rejected = [];
const $ = id => document.getElementById(id);

function render() {
  if (index >= items.length) {
    $('card').hidden = true;
    $('progress').textContent =
      `Done — ${approved.length} approved, ${rejected.length} rejected. Download below.`;
    $('download').hidden = false;
    return;
  }
  const it = items[index];
  $('card').hidden = false;
  $('progress').textContent =
    `${index + 1} / ${items.length} — ${approved.length} approved`;
  $('concept').textContent = `${it.concept.display_en} · ${it.concept.display_he}`;
  $('reasons').textContent = `score ${it.score} — ${it.reasons.join('; ')}`;
  $('image').src = it.object.image_url;
  $('image').alt = it.object.title;
  $('title').textContent = it.object.title;
  $('details').textContent =
    [it.object.date_display, it.object.culture, it.object.medium,
     it.object.source].filter(Boolean).join(' · ');
  $('page').href = it.object.page_url;
  $('rights').textContent = it.object.rights;
}

const LINK_TYPES = ['parallel', 'contextual', 'direct'];

function verdict(kind) {
  if (index >= items.length) return;
  const id = items[index].id;
  if (LINK_TYPES.includes(kind)) approved.push({ id, link_type: kind });
  if (kind === 'reject') rejected.push(id);
  index++;
  render();
}

function load(text) {
  items = JSON.parse(text);
  index = 0;
  $('drop').hidden = true;
  render();
}

$('file').addEventListener('change', e => e.target.files[0].text().then(load));
document.addEventListener('dragover', e => e.preventDefault());
document.addEventListener('drop', e => {
  e.preventDefault();
  e.dataTransfer.files[0].text().then(load);
});
document.addEventListener('keydown', e => {
  if (e.key === '1' || e.key === 'y') verdict('parallel');
  if (e.key === '2') verdict('contextual');
  if (e.key === '3') verdict('direct');
  if (e.key === 'n') verdict('reject');
  if (e.key === '?' || e.key === 's') verdict('skip');
});
document.querySelectorAll('[data-verdict]').forEach(b =>
  b.addEventListener('click', () => verdict(b.dataset.verdict)));
$('download').addEventListener('click', () => {
  const blob = new Blob(
    [JSON.stringify({ approved, rejected }, null, 2)],
    { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'approvals.json';
  a.click();
});
</script>
</body>
</html>
```

`review/README.md`:

```markdown
# Review page

Local curation UI. Never deployed.

1. Generate candidates: `cd pipeline && python -m pipeline.cli candidates`
2. Open `review/index.html` in a browser
3. Drag `data/candidates.json` onto the page
4. Judge with `1` parallel, `2` contextual, `3` direct, `n` reject, `?` skip
5. Click **Download approvals.json** and save it over `data/approvals.json`

Approving is a publishing decision: the image goes on a public site under the
rights shown on the card. When unsure, skip.

Choosing `2` or `3` is a scholarly claim, not a vibe. It means you can name the
scholar and the work — add them to `data/claims.json` keyed by the pairing id, or
the build will refuse to render the pairing. `1` (parallel) is the honest label for
anything found by label matching, which is most of what the pipeline proposes.
```

- [ ] **Step 2: Review candidates for real**

Open `review/index.html`, load `data/candidates.json`, and judge every candidate. Save the download to `data/approvals.json`.

Expected: `data/approvals.json` exists with a non-empty `approved` array covering at least 3 concepts per portion.

- [ ] **Step 3: Commit**

```bash
git add review/index.html review/README.md data/approvals.json
git commit -m "feat(review): local curation page and first approvals"
```

---

### Task 13: Build step — approvals to site JSON

**Files:**
- Create: `pipeline/src/pipeline/build.py`
- Modify: `pipeline/src/pipeline/cli.py` (add the `build` subcommand)
- Test: `pipeline/tests/test_build.py`

**Interfaces:**
- Consumes: `data/approvals.json` (Task 12), `data/candidates.json` (Task 11), `sefaria.fetch_passage` (Task 8), `concepts.load` (Task 9)
- Produces:
  - `build.build_payload(candidate_entries, approvals, spine, passages, claims=None) -> dict` — the exact shape `site/src/data/pairings.json` takes
  - `build.UnsupportedClaimError` — raised when a `direct` or `contextual` pairing has no citation
  - `cli.cmd_build(args) -> int`
  - `data/claims.json` — the Bridge layer's output contract

The site reads only this file. Anything absent from `approvals["approved"]` never reaches it.

**`data/claims.json`** is keyed by pairing id and is where scholarship lives. It is written by hand in v1 and by the Bridge layer later — the Atlas does not care which:

```json
{
  "oil-lamp::met:241000": {
    "assertion": "The wick the Mishnah forbids, in the clay it was actually burned in.",
    "citation_display": "",
    "citation_url": ""
  }
}
```

`assertion` doubles as the card's hook. A `parallel` pairing may have an assertion with no citation, or nothing at all — it falls back to the object's title and date. A `direct` or `contextual` pairing **must** have a `citation_display`, and the build raises `UnsupportedClaimError` if it doesn't, because rendering an unattributed scholarly claim is the one failure mode that would make this project dishonest rather than merely incomplete.

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_build.py`:

```python
from pipeline import build, concepts
from pipeline.sefaria import Passage


def spine():
    return [concepts.Concept(
        slug="oil-lamp", display_en="Oil lamp", display_he="נר",
        labels_en=("oil lamp",), labels_he=("נר",), labels_eu=("Öllampe",),
        sefaria_topics=("oil-lamp",), refs=("Exodus 27:20",),
        aat="300037588", layers=("biblical-world", "ritual-object"),
        portions=("Terumah",),
    )]


def candidate_entries():
    return [
        {
            "id": "oil-lamp::met:241000",
            "score": 5,
            "reasons": ["title contains 'oil lamp'"],
            "concept": {"slug": "oil-lamp", "display_en": "Oil lamp",
                        "display_he": "נר", "refs": ["Exodus 27:20"]},
            "object": {"source": "met", "source_id": "241000",
                       "title": "Terracotta oil lamp", "date_display": "1st c.",
                       "culture": "Roman", "classification": "Vases",
                       "medium": "Terracotta",
                       "rights": "https://creativecommons.org/publicdomain/zero/1.0/",
                       "image_url": "https://example.test/a.jpg",
                       "page_url": "https://example.test/a"},
        },
        {
            "id": "oil-lamp::met:999999",
            "score": 3,
            "reasons": ["metadata mentions 'lamp'"],
            "concept": {"slug": "oil-lamp", "display_en": "Oil lamp",
                        "display_he": "נר", "refs": ["Exodus 27:20"]},
            "object": {"source": "met", "source_id": "999999",
                       "title": "Rejected lamp", "date_display": "",
                       "culture": "", "classification": "", "medium": "",
                       "rights": "https://creativecommons.org/publicdomain/zero/1.0/",
                       "image_url": "https://example.test/b.jpg",
                       "page_url": "https://example.test/b"},
        },
    ]


def passages():
    return {"Exodus 27:20": Passage(
        ref="Exodus 27:20", he_ref="שמות כ״ז:כ׳",
        hebrew="וְאַתָּה תְּצַוֶּה", english="You shall further instruct",
        hebrew_version="Miqra according to the Masorah",
        english_version="THE JPS TANAKH: Gender-Sensitive Edition",
        hebrew_license="CC-BY-SA", english_license="CC-BY-NC",
    )}


def approve(link_type="parallel", pairing_id="oil-lamp::met:241000"):
    return {"approved": [{"id": pairing_id, "link_type": link_type}], "rejected": []}


def test_only_approved_pairings_appear():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    objects = payload["concepts"][0]["objects"]
    assert len(objects) == 1
    assert objects[0]["title"] == "Terracotta oil lamp"


def test_concept_with_no_approvals_is_dropped():
    payload = build.build_payload(
        candidate_entries(), {"approved": [], "rejected": []}, spine(), passages(),
    )
    assert payload["concepts"] == []


def test_passages_carry_versions_and_licenses_for_attribution():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    passage = payload["concepts"][0]["passages"][0]
    assert passage["hebrew"] == "וְאַתָּה תְּצַוֶּה"
    assert passage["english_version"] == "THE JPS TANAKH: Gender-Sensitive Edition"
    assert passage["english_license"] == "CC-BY-NC"
    assert passage["hebrew_license"] == "CC-BY-SA"


def test_portions_index_maps_portion_to_concept_slugs():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    assert payload["portions"]["Terumah"] == ["oil-lamp"]


def test_layers_are_carried_for_card_grouping():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    assert payload["concepts"][0]["layers"] == ["biblical-world", "ritual-object"]


def test_link_type_is_carried_onto_the_object():
    payload = build.build_payload(
        candidate_entries(), approve("parallel"), spine(), passages(),
    )
    assert payload["concepts"][0]["objects"][0]["link_type"] == "parallel"


def test_assertion_is_attached_from_claims():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
        claims={"oil-lamp::met:241000": {
            "assertion": "The wick the Mishnah forbids, in clay.",
            "citation_display": "", "citation_url": "",
        }},
    )
    obj = payload["concepts"][0]["objects"][0]
    assert obj["assertion"] == "The wick the Mishnah forbids, in clay."
    assert obj["citation_display"] == ""


def test_missing_claim_yields_empty_strings_not_absent_keys():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    obj = payload["concepts"][0]["objects"][0]
    assert obj["assertion"] == ""
    assert obj["citation_display"] == ""
    assert obj["citation_url"] == ""


def test_contextual_pairing_without_citation_is_refused():
    """Rendering an unattributed scholarly claim is the one unacceptable failure."""
    with pytest.raises(build.UnsupportedClaimError) as excinfo:
        build.build_payload(
            candidate_entries(), approve("contextual"), spine(), passages(),
        )
    assert "oil-lamp::met:241000" in str(excinfo.value)


def test_direct_pairing_without_citation_is_refused():
    with pytest.raises(build.UnsupportedClaimError):
        build.build_payload(
            candidate_entries(), approve("direct"), spine(), passages(),
        )


def test_contextual_pairing_with_citation_is_allowed():
    payload = build.build_payload(
        candidate_entries(), approve("contextual"), spine(), passages(),
        claims={"oil-lamp::met:241000": {
            "assertion": "Sasanian silver marked status.",
            "citation_display": "Daniel Sperber, Persica 5 (1970-71): 103-105.",
            "citation_url": "",
        }},
    )
    obj = payload["concepts"][0]["objects"][0]
    assert obj["link_type"] == "contextual"
    assert obj["citation_display"].startswith("Daniel Sperber")


def test_parallel_pairing_needs_no_citation():
    payload = build.build_payload(
        candidate_entries(), approve("parallel"), spine(), passages(),
    )
    assert payload["concepts"][0]["objects"][0]["link_type"] == "parallel"
```

The test module needs `import pytest` at the top.

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_build.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'pipeline.build'`

- [ ] **Step 3: Write the implementation**

`pipeline/src/pipeline/build.py`:

```python
"""Compile approved pairings into the single JSON file the site reads.

Nothing absent from approvals["approved"] reaches this output, and nothing
claiming scholarly support reaches it without a citation.
"""

from pipeline.concepts import Concept
from pipeline.sefaria import Passage

#: Link types that assert a scholar said something, and therefore need a citation.
SCHOLARLY_LINK_TYPES = frozenset({"direct", "contextual"})


class UnsupportedClaimError(Exception):
    """A pairing claims scholarly support but carries no citation."""


def _passage_dict(passage: Passage) -> dict:
    return {
        "ref": passage.ref,
        "he_ref": passage.he_ref,
        "hebrew": passage.hebrew,
        "english": passage.english,
        "hebrew_version": passage.hebrew_version,
        "english_version": passage.english_version,
        "hebrew_license": passage.hebrew_license,
        "english_license": passage.english_license,
    }


def build_payload(
    candidate_entries: list[dict],
    approvals: dict,
    spine: list[Concept],
    passages: dict[str, Passage],
    claims: dict[str, dict] | None = None,
) -> dict:
    claims = claims or {}
    link_types = {
        entry["id"]: entry.get("link_type", "parallel")
        for entry in approvals.get("approved", [])
    }
    by_concept: dict[str, list[dict]] = {}

    for entry in candidate_entries:
        pairing_id = entry["id"]
        if pairing_id not in link_types:
            continue

        link_type = link_types[pairing_id]
        claim = claims.get(pairing_id, {})
        citation = claim.get("citation_display", "")

        if link_type in SCHOLARLY_LINK_TYPES and not citation:
            raise UnsupportedClaimError(
                f"{pairing_id} is marked '{link_type}' but has no citation_display "
                f"in claims.json. Add the citation or downgrade it to 'parallel'."
            )

        obj = dict(entry["object"])
        obj["link_type"] = link_type
        obj["assertion"] = claim.get("assertion", "")
        obj["citation_display"] = citation
        obj["citation_url"] = claim.get("citation_url", "")
        by_concept.setdefault(entry["concept"]["slug"], []).append(obj)

    concepts_payload = []
    for concept in spine:
        objects = by_concept.get(concept.slug, [])
        if not objects:
            continue
        concepts_payload.append({
            "slug": concept.slug,
            "display_en": concept.display_en,
            "display_he": concept.display_he,
            "layers": list(concept.layers),
            "portions": list(concept.portions),
            "objects": objects,
            "passages": [
                _passage_dict(passages[ref]) for ref in concept.refs
                if ref in passages
            ],
        })

    portions: dict[str, list[str]] = {}
    for concept in concepts_payload:
        for portion in concept["portions"]:
            portions.setdefault(portion, []).append(concept["slug"])

    return {"concepts": concepts_payload, "portions": portions}
```

- [ ] **Step 4: Add the build subcommand**

In `pipeline/src/pipeline/cli.py`, add after the `CANDIDATES_PATH` definition:

```python
APPROVALS_PATH = DATA_DIR / "approvals.json"
CLAIMS_PATH = DATA_DIR / "claims.json"
SITE_DATA_PATH = REPO_ROOT / "site" / "src" / "data" / "pairings.json"
```

Create `data/claims.json` with an empty object so the first build works:

```json
{}
```

Add this function above `main`:

```python
def cmd_build(args) -> int:
    from pipeline import build as build_mod
    from pipeline import sefaria

    spine = concepts_mod.load(CONCEPTS_PATH)
    candidate_entries = json.loads(CANDIDATES_PATH.read_text(encoding="utf-8"))
    approvals = json.loads(APPROVALS_PATH.read_text(encoding="utf-8"))
    claims = json.loads(CLAIMS_PATH.read_text(encoding="utf-8"))

    passages = {}
    for concept in spine:
        for ref in concept.refs:
            if ref not in passages:
                passages[ref] = sefaria.fetch_passage(ref, CACHE_DIR)

    payload = build_mod.build_payload(
        candidate_entries, approvals, spine, passages, claims=claims
    )
    SITE_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    SITE_DATA_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(
        f"wrote {len(payload['concepts'])} concepts "
        f"across {len(payload['portions'])} portions to {SITE_DATA_PATH}"
    )
    return 0
```

And register it inside `main`, after the `candidates` subparser:

```python
    build_cmd = sub.add_parser("build", help="compile approvals into site JSON")
    build_cmd.set_defaults(func=cmd_build)
```

- [ ] **Step 5: Run the tests to verify they pass**

Run: `cd pipeline && python -m pytest -v`
Expected: PASS — every test from Tasks 1–13

- [ ] **Step 6: Build for real**

```bash
cd pipeline && python -m pipeline.cli build
```

Expected: `site/src/data/pairings.json` exists, reporting 3 portions.

- [ ] **Step 7: Write the assertions**

For each approved pairing, add an entry to `data/claims.json` keyed by its pairing id.
The `assertion` is one concrete sentence saying what this object has to do with this
passage — not a caption of the object.

Good: `"The wick the Mishnah forbids, in the clay it was actually burned in."`
Bad: `"A Roman terracotta oil lamp from the 1st century."`

Any pairing approved as `contextual` or `direct` also needs `citation_display`, naming
the scholar and work. The build refuses it otherwise — that refusal is the feature.

Then rerun `python -m pipeline.cli build` to fold them in.

- [ ] **Step 8: Commit**

```bash
git add pipeline/src/pipeline/build.py pipeline/src/pipeline/cli.py pipeline/tests/test_build.py data/claims.json site/src/data/pairings.json
git commit -m "feat(pipeline): compile approved pairings and claims into site JSON"
```

---

### Task 14: Astro site — card component and Atlas

**Files:**
- Create: `site/package.json`
- Create: `site/astro.config.mjs`
- Create: `site/src/styles/global.css`
- Create: `site/src/components/PairingCard.astro`
- Create: `site/src/pages/index.astro`
- Create: `site/src/pages/atlas/[slug].astro`

**Interfaces:**
- Consumes: `site/src/data/pairings.json` (Task 13)
- Produces: a static build in `site/dist/`

The multi-layer card is the point of the project: one concept, its text, and objects from different centuries stacked on one screen. Hebrew gets a real serif — default sans-serif Hebrew would undercut the museum feel the whole project depends on.

- [ ] **Step 1: Scaffold Astro**

`site/package.json`:

```json
{
  "name": "sefaria-museums-site",
  "type": "module",
  "version": "0.1.0",
  "scripts": {
    "dev": "astro dev",
    "build": "astro build",
    "preview": "astro preview"
  },
  "dependencies": {
    "astro": "^4.16.0"
  }
}
```

`site/astro.config.mjs`:

```js
import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://example.invalid',
  build: { format: 'directory' },
});
```

Run: `cd site && npm install`
Expected: `node_modules/` created, no errors.

- [ ] **Step 2: Write the styles**

`site/src/styles/global.css`:

```css
@import url('https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@400;600&family=Spectral:ital,wght@0,400;0,600;1,400&display=swap');

:root {
  --ink: #f4f1ea;
  --ground: #14110f;
  --muted: #9a938a;
  --rule: #2e2926;
  --accent: #c9a227;
  color-scheme: dark;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  background: var(--ground);
  color: var(--ink);
  font-family: Spectral, Georgia, serif;
  line-height: 1.6;
}

main { max-width: 68rem; margin-inline: auto; padding: 3rem 1.5rem 6rem; }

h1, h2 { font-weight: 600; line-height: 1.15; letter-spacing: -0.01em; }
h1 { font-size: clamp(2rem, 5vw, 3.25rem); margin-bottom: .25rem; }

a { color: inherit; }

.he {
  font-family: 'Frank Ruhl Libre', serif;
  direction: rtl;
  text-align: right;
  font-size: 1.25em;
  line-height: 1.9;
}

.lede { color: var(--muted); max-width: 42rem; }

.grid {
  display: grid;
  gap: 2.5rem;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 22rem), 1fr));
  margin-top: 3rem;
}

.card {
  border: 1px solid var(--rule);
  border-radius: 2px;
  overflow: hidden;
  background: #191512;
}

.card figure { margin: 0; aspect-ratio: 4 / 3; background: #0c0a09; }
.card img { width: 100%; height: 100%; object-fit: cover; display: block; }
.card .body { padding: 1.25rem 1.4rem 1.6rem; }
.card h2 { font-size: 1.4rem; margin: 0; }
.card .hook { color: var(--muted); font-size: .95rem; margin-top: .4rem; }

.layers { display: flex; gap: .4rem; flex-wrap: wrap; margin-top: .9rem; }
.layer {
  font-family: system-ui, sans-serif;
  font-size: .68rem; letter-spacing: .08em; text-transform: uppercase;
  border: 1px solid var(--rule); color: var(--muted);
  padding: .15rem .5rem; border-radius: 999px;
}

details { margin-top: 1.2rem; border-top: 1px solid var(--rule); padding-top: 1rem; }
summary { cursor: pointer; font-family: system-ui, sans-serif; font-size: .85rem;
          color: var(--accent); }

.passage { margin-block: 1.5rem; }
.passage .ref { font-family: system-ui, sans-serif; font-size: .8rem;
                color: var(--muted); letter-spacing: .04em; }
.attribution { font-family: system-ui, sans-serif; font-size: .72rem;
               color: var(--muted); margin-top: .5rem; }

.object-meta { font-family: system-ui, sans-serif; font-size: .82rem;
               color: var(--muted); }

.link-type {
  font-family: system-ui, sans-serif;
  font-size: .7rem; letter-spacing: .06em; text-transform: uppercase;
  margin-top: .9rem; color: var(--muted);
}
.link-type::before { content: '— '; }
.link-direct, .link-contextual { color: var(--accent); }

.citation {
  font-family: system-ui, sans-serif; font-size: .78rem;
  color: var(--muted); border-left: 2px solid var(--accent);
  padding-left: .8rem; margin-top: 1.2rem;
}
```

- [ ] **Step 3: Write the card component**

`site/src/components/PairingCard.astro`:

```astro
---
const { concept } = Astro.props;
const lead = concept.objects[0];
const rest = concept.objects.slice(1);

// What the reader is being told about the strength of the connection.
// Stated plainly, because "these two look alike" and "a scholar argued this"
// are very different claims and the site should never blur them.
const LINK_LABELS = {
  direct: 'A scholar discusses this text and this object',
  contextual: 'A scholar connects this text to this kind of object',
  parallel: 'Visual parallel — no scholarly claim',
};
---
<article class="card">
  <figure>
    <img src={lead.image_url} alt={lead.title} loading="lazy" />
  </figure>
  <div class="body">
    <h2>{concept.display_en} <span class="he">{concept.display_he}</span></h2>
    <p class="hook">
      {lead.assertion
        ? lead.assertion
        : `${lead.title}${lead.date_display ? `, ${lead.date_display}` : ''}`}
      {concept.objects.length > 1 ? ` · ${concept.objects.length} objects` : ''}
    </p>

    <p class={`link-type link-${lead.link_type}`}>
      {LINK_LABELS[lead.link_type]}
    </p>

    <div class="layers">
      {concept.layers.map((layer) => <span class="layer">{layer.replace('-', ' ')}</span>)}
    </div>

    <details>
      <summary>Read the source and see every object</summary>

      {concept.passages.map((passage) => (
        <div class="passage">
          <div class="ref">{passage.ref} · {passage.he_ref}</div>
          <p class="he">{passage.hebrew}</p>
          <p>{passage.english}</p>
          <p class="attribution">
            Hebrew: {passage.hebrew_version} ({passage.hebrew_license}).
            English: {passage.english_version} ({passage.english_license}).
            Courtesy of <a href="https://www.sefaria.org">Sefaria</a>.
          </p>
        </div>
      ))}

      {rest.map((obj) => (
        <div class="passage">
          <img src={obj.image_url} alt={obj.title} loading="lazy" />
          <div class="object-meta">
            <strong>{obj.title}</strong><br />
            {obj.assertion ? <><em>{obj.assertion}</em><br /></> : null}
            <span class={`link-type link-${obj.link_type}`}>
              {LINK_LABELS[obj.link_type]}
            </span><br />
            {obj.citation_display ? <>{obj.citation_display}<br /></> : null}
            {[obj.date_display, obj.culture, obj.medium].filter(Boolean).join(' · ')}<br />
            <a href={obj.page_url} target="_blank" rel="noopener">
              {obj.source} ↗
            </a> · {obj.rights}
          </div>
        </div>
      ))}

      <p class="object-meta">
        <a href={lead.page_url} target="_blank" rel="noopener">
          {lead.title} at {lead.source} ↗
        </a> · {lead.rights}
      </p>

      {lead.citation_display ? (
        <p class="citation">
          {lead.citation_url ? (
            <a href={lead.citation_url} target="_blank" rel="noopener">
              {lead.citation_display}
            </a>
          ) : lead.citation_display}
        </p>
      ) : null}
    </details>
  </div>
</article>
```

- [ ] **Step 4: Write the Atlas pages**

`site/src/pages/index.astro`:

```astro
---
import '../styles/global.css';
import PairingCard from '../components/PairingCard.astro';
import data from '../data/pairings.json';
---
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Sefaria × Museums — an atlas of texts and objects</title>
</head>
<body>
  <main>
    <h1>An atlas of texts and objects</h1>
    <p class="lede">
      Jewish texts beside the things they argue about — excavated lamps, ritual
      silver, and the paintings that reinterpret them. Every object is openly
      licensed; every passage is credited to its edition.
    </p>
    <p class="lede"><a href="/parashah/">This week's portion →</a></p>

    <div class="grid">
      {data.concepts.map((concept) => <PairingCard concept={concept} />)}
    </div>
  </main>
</body>
</html>
```

`site/src/pages/atlas/[slug].astro`:

```astro
---
import '../../styles/global.css';
import PairingCard from '../../components/PairingCard.astro';
import data from '../../data/pairings.json';

export function getStaticPaths() {
  return data.concepts.map((concept) => ({
    params: { slug: concept.slug },
    props: { concept },
  }));
}

const { concept } = Astro.props;
---
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{concept.display_en} — Sefaria × Museums</title>
</head>
<body>
  <main>
    <p class="lede"><a href="/">← Atlas</a></p>
    <h1>{concept.display_en} <span class="he">{concept.display_he}</span></h1>
    <div class="grid">
      <PairingCard concept={concept} />
    </div>
  </main>
</body>
</html>
```

- [ ] **Step 5: Build and verify**

Run: `cd site && npm run build`
Expected: build succeeds; `site/dist/index.html` exists and contains at least one concept title from `data/concepts.json`.

Run: `cd site && npx astro preview`
Expected: the Atlas renders, images load, Hebrew is right-aligned in a serif, and expanding a card shows the source text with its licenses.

- [ ] **Step 6: Commit**

```bash
git add site/package.json site/package-lock.json site/astro.config.mjs site/src/
git commit -m "feat(site): Astro atlas with multi-layer pairing cards"
```

---

### Task 15: Parashah Gallery and the weekly rebuild

**Files:**
- Create: `site/src/pages/parashah.astro`
- Modify: `pipeline/src/pipeline/build.py` (add `current_portion` to the payload)
- Modify: `pipeline/src/pipeline/cli.py` (`cmd_build` resolves the current portion)
- Create: `.github/workflows/weekly.yml`
- Test: `pipeline/tests/test_build.py` (extend)

**Interfaces:**
- Consumes: `sefaria.current_parashah` (Task 8), `build.build_payload` (Task 13)
- Produces: `payload["current_portion"]: str`, a `/parashah/` route, and a Sunday rebuild

- [ ] **Step 1: Write the failing test**

Append to `pipeline/tests/test_build.py`:

```python
def test_current_portion_is_recorded_when_known():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
        current_portion="Terumah",
    )
    assert payload["current_portion"] == "Terumah"


def test_current_portion_defaults_to_empty():
    payload = build.build_payload(
        candidate_entries(), approve(), spine(), passages(),
    )
    assert payload["current_portion"] == ""
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_build.py -v`
Expected: FAIL — `TypeError: build_payload() got an unexpected keyword argument 'current_portion'`

- [ ] **Step 3: Add the parameter**

In `pipeline/src/pipeline/build.py`, change the signature and return statement:

```python
def build_payload(
    candidate_entries: list[dict],
    approvals: dict,
    spine: list[Concept],
    passages: dict[str, Passage],
    claims: dict[str, dict] | None = None,
    current_portion: str = "",
) -> dict:
```

```python
    return {
        "concepts": concepts_payload,
        "portions": portions,
        "current_portion": current_portion,
    }
```

- [ ] **Step 4: Resolve the portion in the CLI**

In `cmd_build` in `pipeline/src/pipeline/cli.py`, replace this call:

```python
    payload = build_mod.build_payload(
        candidate_entries, approvals, spine, passages, claims=claims
    )
```

with:

```python
    portion_name, _portion_ref = sefaria.current_parashah(CACHE_DIR)
    payload = build_mod.build_payload(
        candidate_entries, approvals, spine, passages,
        claims=claims, current_portion=portion_name,
    )
```

- [ ] **Step 5: Run the tests to verify they pass**

Run: `cd pipeline && python -m pytest -v`
Expected: PASS — all tests

- [ ] **Step 6: Write the Gallery page**

`site/src/pages/parashah.astro`:

```astro
---
import '../styles/global.css';
import PairingCard from '../components/PairingCard.astro';
import data from '../data/pairings.json';

const portion = data.current_portion;
const slugs = data.portions[portion] ?? [];
const concepts = data.concepts.filter((c) => slugs.includes(c.slug));
---
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{portion ? `Parashat ${portion}` : 'This week'} — Sefaria × Museums</title>
</head>
<body>
  <main>
    <p class="lede"><a href="/">← Atlas</a></p>
    {portion ? <h1>Parashat {portion}</h1> : <h1>This week</h1>}

    {concepts.length > 0 ? (
      <>
        <p class="lede">
          The objects this week's portion argues about, as they survive in
          museum collections.
        </p>
        <div class="grid">
          {concepts.map((concept) => <PairingCard concept={concept} />)}
        </div>
      </>
    ) : (
      <p class="lede">
        No concepts in the atlas cover {portion || 'this portion'} yet.
        <a href="/">Browse the whole atlas →</a>
      </p>
    )}
  </main>
</body>
</html>
```

The empty state is real: v1 covers 3 of 54 portions, so most weeks it is what visitors see. It must be a deliberate sentence, not a blank page.

- [ ] **Step 7: Write the weekly rebuild**

`.github/workflows/weekly.yml`:

```yaml
name: Weekly rebuild

on:
  schedule:
    - cron: '0 6 * * 0'   # Sundays 06:00 UTC
  workflow_dispatch:

jobs:
  rebuild:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install pipeline
        run: pip install -e ./pipeline

      - name: Rebuild site data
        env:
          EUROPEANA_KEY: ${{ secrets.EUROPEANA_KEY }}
        run: python -m pipeline.cli build

      - uses: actions/setup-node@v4
        with:
          node-version: '20'

      - name: Build site
        run: cd site && npm ci && npm run build

      - name: Commit refreshed portion
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add site/src/data/pairings.json
          git diff --staged --quiet || git commit -m "chore: refresh weekly portion"
          git push
```

Only `build` runs weekly — not `ingest`, not `candidates`. The weekly job re-resolves which portion is current; it never publishes an unreviewed pairing.

- [ ] **Step 8: Verify the build end to end**

```bash
cd pipeline && python -m pipeline.cli build && cd ../site && npm run build
```

Expected: build succeeds and `site/dist/parashah/index.html` exists.

- [ ] **Step 9: Commit**

```bash
git add site/src/pages/parashah.astro pipeline/src/pipeline/build.py pipeline/src/pipeline/cli.py pipeline/tests/test_build.py .github/workflows/weekly.yml
git commit -m "feat: parashah gallery view and weekly rebuild workflow"
```

---

## Deployment

Not a task — a one-time manual step for Sam, since it requires his accounts:

1. Push the repo to GitHub.
2. Connect it to Netlify or Cloudflare Pages: build command `cd site && npm run build`, publish directory `site/dist`.
3. Add `EUROPEANA_KEY` as a repository secret once a personal key is registered. The workflow reads it; `api2demo` remains the fallback.

## Definition of done for v1

- `cd pipeline && python -m pytest` passes.
- `data/concepts.json` holds 12–15 concepts across exactly 3 portions, at least 3 per portion.
- Every rendered object carries an open license and links back to its museum.
- Every rendered passage displays its version title and license.
- Every rendered pairing states its link type in words a reader understands.
- No pairing marked `direct` or `contextual` renders without a citation — verified by
  `test_contextual_pairing_without_citation_is_refused`.
- `/parashah/` shows either the current portion's concepts or a deliberate empty state.
- The site builds with no console errors and no horizontal scroll at 375 px wide.
