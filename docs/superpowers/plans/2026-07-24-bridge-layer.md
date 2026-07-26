# Bridge Layer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce evidence chains — Sefaria passage → scholarly claim → normalized concepts → museum objects — where every link is typed and attributable, so the Atlas can show non-obvious connections without inventing them.

**Architecture:** A concept-normalization layer (Getty AAT, Pleiades, a local period table) turns a prose assertion into museum-queryable facets. Two paths feed it: **Path A**, where a human supplies a citation and assertion and the machine does resolution and retrieval; and **Path B**, which prospects for scholarship automatically and is instrumented to prove whether it earns its complexity. Output is `data/claims.json`, the contract the Atlas already reads.

**Tech Stack:** Python 3.11+, SQLite, `requests`, `pytest` — the Atlas pipeline's stack, extended. No new runtime dependencies.

## Global Constraints

- **Everything the Atlas plan's Global Constraints say still applies** — Python 3.11+, `requests` and `pytest` only, no network in tests, default-deny image rights.
- **Never generate an `assertion` from the model's own knowledge.** An assertion is either typed by a human or quoted from a located source text. A plausible-sounding sentence about what a scholar probably argued is the specific failure this whole layer exists to prevent.
- **Never auto-publish.** Path B output is a proposal queue. Promotion to a claim is a human act.
- **`direct` and `contextual` claims require a citation.** The Atlas build already raises `UnsupportedClaimError`; nothing here may write such a claim without `citation_display`.
- **Keyless sources only in v1.** OpenAlex (email param), Crossref, Unpaywall (email param), OpenCitations, Getty SPARQL, Pleiades. Semantic Scholar, CORE, and RAMBI/NLI need keys Sam must request himself — code for them is out of scope until the keys exist.
- **Identify yourself politely.** OpenAlex and Unpaywall take a `mailto`/`email` parameter; read it from `CONTACT_EMAIL` and send it on every request. Unattributed scraping of scholarly APIs is how a project gets blocked.
- **Cache every external response permanently.** Reuse the Atlas's `http_cache.get_json`.

## What was measured before writing this

From the Bridge spec's findings 1–11, plus two discovered while planning:

12. **Getty SPARQL works with Getty's default prefixes** — `?s a skos:Concept ; skos:inScheme aat: ; xl:prefLabel [ xl:literalForm ?label ]`. "oil lamps" resolves to `aat:300037630`.
13. **The AAT IDs hand-written into the Atlas's `data/concepts.json` are guesses** and at least one is wrong: `oil-lamp` carries `300037588`, but the term "oil lamps" is `300037630`. Task 3 verifies the whole spine against the live vocabulary.
14. **`/api/related/{ref}` is the endpoint for a passage's topics** — `ref-topic-links` errors. Exodus 25:31 returns `menorah1, temple-vessels, mishkan, candles`.
15. **Sefaria's topic tagging is thematic, not prosopographic or geographic.** Bava Kamma 117a — the Rav Kahana passage — returns `laws-of-property-damage`, `laws-of-theft`, `rabbi-yochanan-b-napacha`, `nations-of-the-world`. No "Rav Kahana", no "Babylonia", no "Persia". **Entity extraction cannot rely on Sefaria topics alone**; it must also match a gazetteer against the passage text.

## File Structure

```
pipeline/src/bridge/
  vocab/getty.py          # AAT term -> concept id, via SPARQL
  vocab/pleiades.py       # ancient place name -> place record
  vocab/periods.py        # local period table: Sasanian = 224-651
  normalize.py            # assertion text -> facets (the load-bearing module)
  facets.py               # facet dataclass + museum query translation
  claims.py               # Claim model, load/validate/write claims.json
  scholarship/openalex.py # work search + author resolution
  scholarship/resolve.py  # OpenAlex -> Crossref -> Unpaywall citation chain
  prospect.py             # Path B: passage -> entities -> candidate works
  coverage.py             # append-only coverage log
  cli.py                  # seed, prospect, report
data/
  periods.json            # hand-written period table
  claims.json             # output contract, read by the Atlas
  proposals.json          # Path B queue, awaiting human promotion
  coverage.jsonl          # append-only instrumentation
```

`normalize.py` is deliberately separate from `claims.py`: normalization is useful on its own — it upgrades the Atlas's museum querying from label matching to faceted search whether or not a single piece of scholarship is ever found.

---

### Task 1: Getty AAT vocabulary client

**Files:**
- Create: `pipeline/src/bridge/__init__.py`
- Create: `pipeline/src/bridge/vocab/__init__.py`
- Create: `pipeline/src/bridge/vocab/getty.py`
- Create: `pipeline/tests/fixtures/getty_oil_lamps.json`
- Test: `pipeline/tests/test_getty.py`

**Interfaces:**
- Consumes: `pipeline.http_cache.get_json`
- Produces:
  - `getty.AATConcept` frozen dataclass: `aat_id: str`, `label: str`, `uri: str`
  - `getty.lookup(term: str, cache_dir: Path, fetch=http_cache.get_json) -> list[AATConcept]`
  - `getty.SPARQL_URL: str`

- [ ] **Step 1: Create the fixture**

`pipeline/tests/fixtures/getty_oil_lamps.json` — the real response shape from `vocab.getty.edu/sparql.json`:

```json
{
  "head": {"vars": ["s", "label"]},
  "results": {
    "bindings": [
      {
        "s": {"type": "uri", "value": "http://vocab.getty.edu/aat/300037630"},
        "label": {"type": "literal", "value": "oil lamps"}
      },
      {
        "s": {"type": "uri", "value": "http://vocab.getty.edu/aat/300037588"},
        "label": {"type": "literal", "value": "lamps"}
      }
    ]
  }
}
```

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_getty.py`:

```python
import json
from pathlib import Path

from bridge.vocab import getty

FIXTURE = Path(__file__).parent / "fixtures" / "getty_oil_lamps.json"


def loader():
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return lambda url, params, cache_dir, session=None: payload


def test_lookup_returns_concepts():
    concepts = getty.lookup("oil lamps", Path("/tmp/unused"), fetch=loader())
    assert len(concepts) == 2
    assert concepts[0].aat_id == "300037630"
    assert concepts[0].label == "oil lamps"
    assert concepts[0].uri == "http://vocab.getty.edu/aat/300037630"


def test_lookup_sends_a_sparql_query_naming_the_term():
    captured = {}

    def fake_fetch(url, params, cache_dir, session=None):
        captured["url"] = url
        captured["query"] = params["query"]
        return json.loads(FIXTURE.read_text(encoding="utf-8"))

    getty.lookup("oil lamps", Path("/tmp/unused"), fetch=fake_fetch)

    assert captured["url"] == getty.SPARQL_URL
    assert "oil lamps" in captured["query"].lower()
    assert "skos:inScheme aat:" in captured["query"]


def test_lookup_escapes_quotes_to_prevent_query_injection():
    captured = {}

    def fake_fetch(url, params, cache_dir, session=None):
        captured["query"] = params["query"]
        return {"head": {}, "results": {"bindings": []}}

    getty.lookup('lamp" } UNION { ?s ?p ?o . #', Path("/tmp/unused"), fetch=fake_fetch)
    assert '" }' not in captured["query"]


def test_empty_result_is_empty_list():
    concepts = getty.lookup(
        "notathing", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {"head": {}, "results": {"bindings": []}},
    )
    assert concepts == []


def test_blank_term_makes_no_request():
    def explode(url, params, cache_dir, session=None):
        raise AssertionError("should not fetch for a blank term")

    assert getty.lookup("  ", Path("/tmp/unused"), fetch=explode) == []
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_getty.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'bridge'`

- [ ] **Step 4: Register the package**

In `pipeline/pyproject.toml`, the `pythonpath = ["src"]` setting already covers `src/bridge`. Create `pipeline/src/bridge/__init__.py` and `pipeline/src/bridge/vocab/__init__.py` as empty files.

- [ ] **Step 5: Write the implementation**

`pipeline/src/bridge/vocab/getty.py`:

```python
"""Getty AAT lookup over the public SPARQL endpoint.

AAT is the closest thing available to a controlled vocabulary shared between
museums and this project. It matters more here than usual because Sefaria
topics carry no Wikidata IDs, so AAT is the only stable identifier a concept
and a museum record can both point at.

The endpoint needs no key and ships Getty's default prefixes (skos, aat, xl).
"""

from dataclasses import dataclass
from pathlib import Path

from pipeline import http_cache

SPARQL_URL = "https://vocab.getty.edu/sparql.json"

_QUERY = """SELECT ?s ?label WHERE {{
  ?s a skos:Concept ;
     skos:inScheme aat: ;
     xl:prefLabel [ xl:literalForm ?label ] .
  FILTER(LCASE(STR(?label)) = "{term}")
}} LIMIT 10"""


@dataclass(frozen=True)
class AATConcept:
    aat_id: str
    label: str
    uri: str


def _escape(term: str) -> str:
    """Neutralize quotes and braces so a term cannot rewrite the query."""
    return (
        term.replace("\\", "")
        .replace('"', "")
        .replace("{", "")
        .replace("}", "")
        .replace("#", "")
        .strip()
    )


def lookup(
    term: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> list[AATConcept]:
    """AAT concepts whose preferred label exactly matches `term`."""
    cleaned = _escape(term).lower()
    if not cleaned:
        return []

    payload = fetch(SPARQL_URL, {"query": _QUERY.format(term=cleaned)}, cache_dir)
    bindings = (payload.get("results") or {}).get("bindings") or []

    concepts: list[AATConcept] = []
    for row in bindings:
        uri = (row.get("s") or {}).get("value", "")
        label = (row.get("label") or {}).get("value", "")
        if not uri:
            continue
        concepts.append(AATConcept(
            aat_id=uri.rsplit("/", 1)[-1],
            label=label,
            uri=uri,
        ))
    return concepts
```

- [ ] **Step 6: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_getty.py -v`
Expected: PASS — 5 passed

- [ ] **Step 7: Commit**

```bash
git add pipeline/src/bridge/ pipeline/tests/test_getty.py pipeline/tests/fixtures/getty_oil_lamps.json
git commit -m "feat(bridge): Getty AAT vocabulary lookup"
```

---

### Task 2: Pleiades ancient-place client

**Files:**
- Create: `pipeline/src/bridge/vocab/pleiades.py`
- Create: `pipeline/tests/fixtures/pleiades_dura.json`
- Test: `pipeline/tests/test_pleiades.py`

**Interfaces:**
- Consumes: `pipeline.http_cache.get_json`
- Produces:
  - `pleiades.Place` frozen dataclass: `pleiades_id: str`, `title: str`, `place_types: tuple[str, ...]`, `names: tuple[str, ...]`, `uri: str`
  - `pleiades.fetch_place(place_id: str, cache_dir: Path, fetch=http_cache.get_json) -> Place | None`

Pleiades matters because ancient and modern place names disagree, and museum records use both. Ctesiphon, Babylonia, Mesopotamia, and Iran overlap in ways a string match cannot resolve.

- [ ] **Step 1: Create the fixture**

`pipeline/tests/fixtures/pleiades_dura.json`:

```json
{
  "id": "893990",
  "title": "D(o)ura/Europos",
  "placeTypes": ["settlement", "archaeological-site"],
  "names": [
    {"attested": "Δοῦρα", "romanized": "Doura"},
    {"attested": "Europos", "romanized": "Europos"}
  ],
  "uri": "https://pleiades.stoa.org/places/893990"
}
```

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_pleiades.py`:

```python
import json
from pathlib import Path

from bridge.vocab import pleiades

FIXTURE = Path(__file__).parent / "fixtures" / "pleiades_dura.json"


def loader():
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return lambda url, params, cache_dir, session=None: payload


def test_fetch_place_maps_fields():
    place = pleiades.fetch_place("893990", Path("/tmp/unused"), fetch=loader())
    assert place.pleiades_id == "893990"
    assert place.title == "D(o)ura/Europos"
    assert place.place_types == ("settlement", "archaeological-site")
    assert place.uri == "https://pleiades.stoa.org/places/893990"


def test_names_include_romanized_and_attested_forms():
    place = pleiades.fetch_place("893990", Path("/tmp/unused"), fetch=loader())
    assert "Doura" in place.names
    assert "Δοῦρα" in place.names
    assert "Europos" in place.names


def test_missing_place_returns_none():
    place = pleiades.fetch_place(
        "000", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {},
    )
    assert place is None


def test_blank_id_makes_no_request():
    def explode(url, params, cache_dir, session=None):
        raise AssertionError("should not fetch for a blank id")

    assert pleiades.fetch_place("", Path("/tmp/unused"), fetch=explode) is None
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_pleiades.py -v`
Expected: FAIL — `ImportError: cannot import name 'pleiades'`

- [ ] **Step 4: Write the implementation**

`pipeline/src/bridge/vocab/pleiades.py`:

```python
"""Pleiades gazetteer of ancient places. No API key.

Ancient and modern place names overlap badly — Ctesiphon, Babylonia,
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
```

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_pleiades.py -v`
Expected: PASS — 4 passed

- [ ] **Step 6: Commit**

```bash
git add pipeline/src/bridge/vocab/pleiades.py pipeline/tests/test_pleiades.py pipeline/tests/fixtures/pleiades_dura.json
git commit -m "feat(bridge): Pleiades ancient-place client"
```

---

### Task 3: Period table and AAT spine verification

**Files:**
- Create: `pipeline/src/bridge/vocab/periods.py`
- Create: `data/periods.json`
- Create: `pipeline/src/bridge/verify_spine.py`
- Test: `pipeline/tests/test_periods.py`

**Interfaces:**
- Consumes: `getty.lookup` (Task 1), `pipeline.concepts.load`
- Produces:
  - `periods.Period` frozen dataclass: `slug: str`, `label: str`, `start_year: int`, `end_year: int`, `aliases: tuple[str, ...]`
  - `periods.load(path: Path) -> list[Period]`
  - `periods.match(text: str, table: list[Period]) -> list[Period]`
  - `verify_spine.check(concepts, cache_dir, lookup=getty.lookup) -> list[str]`

Periods are a local hand-written table because no free API gives clean start/end years for the periods this project cares about, and inventing them from a model's memory is exactly the thing this layer forbids. Years are editorial and stated as such.

- [ ] **Step 1: Write the period table**

`data/periods.json`. Dates are conventional regnal or historical spans, chosen for museum date-range filtering rather than historiographical precision:

```json
[
  {"slug": "sasanian", "label": "Sasanian", "start_year": 224, "end_year": 651,
   "aliases": ["Sassanian", "Sassanid", "Sasanid", "Sasanian Persia", "Sasanian Empire"]},
  {"slug": "parthian", "label": "Parthian", "start_year": -247, "end_year": 224,
   "aliases": ["Arsacid"]},
  {"slug": "achaemenid", "label": "Achaemenid", "start_year": -550, "end_year": -330,
   "aliases": ["Persian Empire"]},
  {"slug": "hellenistic", "label": "Hellenistic", "start_year": -323, "end_year": -31,
   "aliases": ["Seleucid", "Ptolemaic"]},
  {"slug": "roman", "label": "Roman", "start_year": -27, "end_year": 476,
   "aliases": ["Roman Imperial", "Imperial Roman"]},
  {"slug": "byzantine", "label": "Byzantine", "start_year": 330, "end_year": 1453,
   "aliases": ["Late Antique", "Eastern Roman"]},
  {"slug": "second-temple", "label": "Second Temple", "start_year": -516, "end_year": 70,
   "aliases": ["Herodian", "Hasmonean"]},
  {"slug": "iron-age", "label": "Iron Age", "start_year": -1200, "end_year": -586,
   "aliases": ["Israelite", "First Temple"]},
  {"slug": "neo-assyrian", "label": "Neo-Assyrian", "start_year": -911, "end_year": -609,
   "aliases": ["Assyrian"]},
  {"slug": "neo-babylonian", "label": "Neo-Babylonian", "start_year": -626, "end_year": -539,
   "aliases": ["Babylonian", "Chaldean"]}
]
```

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_periods.py`:

```python
import json
from pathlib import Path

from bridge.vocab import periods

REPO_PERIODS = Path(__file__).parents[2] / "data" / "periods.json"


def test_loads_the_repo_table():
    table = periods.load(REPO_PERIODS)
    assert len(table) >= 10
    sasanian = next(p for p in table if p.slug == "sasanian")
    assert sasanian.start_year == 224
    assert sasanian.end_year == 651


def test_match_finds_period_by_label():
    table = periods.load(REPO_PERIODS)
    found = periods.match("silver vessels in Sasanian Persia", table)
    assert [p.slug for p in found] == ["sasanian"]


def test_match_finds_period_by_alias():
    table = periods.load(REPO_PERIODS)
    found = periods.match("a Sassanid silver plate", table)
    assert [p.slug for p in found] == ["sasanian"]


def test_match_is_case_insensitive():
    table = periods.load(REPO_PERIODS)
    assert [p.slug for p in periods.match("SASANIAN", table)] == ["sasanian"]


def test_match_returns_multiple_periods_when_text_mentions_them():
    table = periods.load(REPO_PERIODS)
    found = periods.match("from Parthian through Sasanian rule", table)
    assert {p.slug for p in found} == {"parthian", "sasanian"}


def test_match_does_not_match_substrings_of_other_words():
    table = periods.load(REPO_PERIODS)
    assert periods.match("romantic literature", table) == []


def test_bce_years_are_negative():
    table = periods.load(REPO_PERIODS)
    iron_age = next(p for p in table if p.slug == "iron-age")
    assert iron_age.start_year < 0
    assert iron_age.end_year < 0
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_periods.py -v`
Expected: FAIL — `ImportError: cannot import name 'periods'`

- [ ] **Step 4: Write the implementation**

`pipeline/src/bridge/vocab/periods.py`:

```python
"""Historical periods, as a hand-written local table.

No free API supplies clean start/end years for these periods, and deriving
them from a model's memory is precisely what this layer forbids. The years
are conventional and editorial — chosen so museum date-range filters return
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
```

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_periods.py -v`
Expected: PASS — 7 passed

- [ ] **Step 6: Write the spine verifier**

`pipeline/src/bridge/verify_spine.py`:

```python
"""Check the Atlas concept spine's AAT ids against the live vocabulary.

The ids in data/concepts.json were written by hand and at least one is wrong:
'oil-lamp' carries 300037588, but the AAT term 'oil lamps' is 300037630.
This reports mismatches rather than fixing them, because picking the right
concept from several candidates is an editorial call.
"""

from pathlib import Path

from bridge.vocab import getty
from pipeline.concepts import Concept


def check(
    concepts: list[Concept],
    cache_dir: Path,
    lookup=getty.lookup,
) -> list[str]:
    """Human-readable problems; empty list means every AAT id checks out."""
    problems: list[str] = []

    for concept in concepts:
        if not concept.aat:
            problems.append(f"{concept.slug}: no AAT id")
            continue

        candidates: list[getty.AATConcept] = []
        for label in concept.labels_en:
            candidates.extend(lookup(label, cache_dir))
            candidates.extend(lookup(f"{label}s", cache_dir))

        ids = {c.aat_id for c in candidates}
        if not ids:
            problems.append(
                f"{concept.slug}: no AAT concept matches any of {concept.labels_en}"
            )
        elif concept.aat not in ids:
            suggestion = ", ".join(
                f"{c.aat_id} ({c.label})" for c in candidates[:4]
            )
            problems.append(
                f"{concept.slug}: AAT {concept.aat} not among matches — try {suggestion}"
            )

    return problems
```

- [ ] **Step 7: Run the verifier against the real spine**

This hits the network.

```bash
cd pipeline && python -c "
from pathlib import Path
from bridge import verify_spine
from pipeline import concepts
root = Path('..').resolve()
problems = verify_spine.check(
    concepts.load(root / 'data' / 'concepts.json'), root / 'data' / 'cache'
)
print('\n'.join(problems) if problems else 'every AAT id checks out')
"
```

Expected: a list of mismatches. Fix each in `data/concepts.json` by choosing the suggested id that actually names the object, then rerun until clean. **Do not blindly accept the first suggestion** — AAT distinguishes "lamps" from "oil lamps" from "lamp bases", and the right choice is editorial.

- [ ] **Step 8: Commit**

```bash
git add pipeline/src/bridge/vocab/periods.py pipeline/src/bridge/verify_spine.py pipeline/tests/test_periods.py data/periods.json data/concepts.json
git commit -m "feat(bridge): period table and AAT spine verification"
```

---

### Task 4: Facets and normalization

**Files:**
- Create: `pipeline/src/bridge/facets.py`
- Create: `pipeline/src/bridge/normalize.py`
- Test: `pipeline/tests/test_normalize.py`

**Interfaces:**
- Consumes: `getty.lookup` (Task 1), `periods.match`/`periods.load` (Task 3)
- Produces:
  - `facets.Facets` frozen dataclass: `materials: tuple[str, ...]`, `object_types: tuple[str, ...]`, `aat_ids: tuple[str, ...]`, `cultures: tuple[str, ...]`, `start_year: int | None`, `end_year: int | None`, `places: tuple[str, ...]`
  - `facets.Facets.is_empty() -> bool`
  - `normalize.MATERIALS: tuple[str, ...]`
  - `normalize.from_assertion(text, cache_dir, period_table, lookup=getty.lookup) -> Facets`

**This is the load-bearing module of the entire Bridge.** It converts "silver vessels marked status in Sasanian court culture" into `materials=('silver',), cultures=('Sasanian',), start_year=224, end_year=651` — which is what lets a claim about Rav Kahana reach a bowl whose catalogue record has never heard of him.

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_normalize.py`:

```python
from pathlib import Path

from bridge import facets, normalize
from bridge.vocab import periods
from bridge.vocab.getty import AATConcept

REPO_PERIODS = Path(__file__).parents[2] / "data" / "periods.json"

ASSERTION = "Silver vessels marked status in Sasanian court culture."


def fake_lookup(term, cache_dir, **kwargs):
    table = {
        "silver": [AATConcept("300011029", "silver",
                              "http://vocab.getty.edu/aat/300011029")],
        "vessels": [AATConcept("300193015", "vessels",
                               "http://vocab.getty.edu/aat/300193015")],
    }
    return table.get(term.lower(), [])


def table():
    return periods.load(REPO_PERIODS)


def test_extracts_material():
    result = normalize.from_assertion(
        ASSERTION, Path("/tmp/unused"), table(), lookup=fake_lookup
    )
    assert "silver" in result.materials


def test_extracts_period_as_year_range():
    result = normalize.from_assertion(
        ASSERTION, Path("/tmp/unused"), table(), lookup=fake_lookup
    )
    assert result.start_year == 224
    assert result.end_year == 651
    assert "Sasanian" in result.cultures


def test_collects_aat_ids_for_matched_terms():
    result = normalize.from_assertion(
        ASSERTION, Path("/tmp/unused"), table(), lookup=fake_lookup
    )
    assert "300011029" in result.aat_ids


def test_multiple_periods_widen_the_range():
    result = normalize.from_assertion(
        "Parthian and Sasanian silver", Path("/tmp/unused"), table(),
        lookup=fake_lookup,
    )
    assert result.start_year == -247
    assert result.end_year == 651


def test_assertion_with_nothing_recognizable_is_empty():
    result = normalize.from_assertion(
        "A general remark about interpretation.", Path("/tmp/unused"), table(),
        lookup=fake_lookup,
    )
    assert result.is_empty()


def test_materials_match_on_word_boundaries():
    """'silverware' should not register as the material 'silver'."""
    result = normalize.from_assertion(
        "silverware retailing", Path("/tmp/unused"), table(), lookup=fake_lookup
    )
    assert "silver" not in result.materials


def test_empty_assertion_makes_no_lookups():
    def explode(term, cache_dir, **kwargs):
        raise AssertionError("should not look anything up")

    result = normalize.from_assertion(
        "", Path("/tmp/unused"), table(), lookup=explode
    )
    assert result.is_empty()
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_normalize.py -v`
Expected: FAIL — `ImportError: cannot import name 'facets'`

- [ ] **Step 3: Write the facets model**

`pipeline/src/bridge/facets.py`:

```python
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
```

- [ ] **Step 4: Write the normalizer**

`pipeline/src/bridge/normalize.py`:

```python
"""Turn a prose assertion into museum-queryable facets.

This is the component that makes a non-obvious pairing reachable. A museum
record for a Sasanian bowl says nothing about Rav Kahana, and never will.
But it does say 'Sasanian' and 'silver', and so does the claim — once the
claim has been reduced to facets.

Extraction is dictionary-based on purpose. A model asked to 'find the
materials' will confidently invent one; a word list cannot.
"""

import re
from pathlib import Path

from bridge.facets import Facets
from bridge.vocab import getty, periods
from bridge.vocab.periods import Period

#: Materials worth filtering museum collections by. Extend as needed — a
#: missing word makes a claim less findable, never wrong.
MATERIALS = (
    "silver", "gold", "bronze", "copper", "iron", "glass", "ivory",
    "terracotta", "ceramic", "clay", "stone", "marble", "alabaster",
    "wood", "silk", "wool", "linen", "parchment", "papyrus",
)

#: Object types worth filtering by.
OBJECT_TYPES = (
    "vessel", "vessels", "bowl", "bowls", "plate", "plates", "cup", "cups",
    "lamp", "lamps", "coin", "coins", "seal", "seals", "textile", "textiles",
    "jar", "jars", "relief", "reliefs", "statue", "statues", "amulet",
    "amulets", "ring", "rings", "crown", "crowns", "scroll", "scrolls",
)


def _find_words(text: str, vocabulary: tuple[str, ...]) -> list[str]:
    """Whole-word matches, so 'silverware' does not yield 'silver'."""
    haystack = (text or "").lower()
    found: list[str] = []
    for word in vocabulary:
        if re.search(rf"\b{re.escape(word)}\b", haystack) and word not in found:
            found.append(word)
    return found


def from_assertion(
    text: str,
    cache_dir: Path,
    period_table: list[Period],
    lookup=getty.lookup,
) -> Facets:
    """Reduce an assertion to facets. Never invents; only recognizes."""
    if not (text or "").strip():
        return Facets()

    materials = _find_words(text, MATERIALS)
    object_types = _find_words(text, OBJECT_TYPES)
    matched_periods = periods.match(text, period_table)

    aat_ids: list[str] = []
    for term in (*materials, *object_types):
        for concept in lookup(term, cache_dir):
            if concept.aat_id not in aat_ids:
                aat_ids.append(concept.aat_id)

    start_year = min((p.start_year for p in matched_periods), default=None)
    end_year = max((p.end_year for p in matched_periods), default=None)

    return Facets(
        materials=tuple(materials),
        object_types=tuple(object_types),
        aat_ids=tuple(aat_ids),
        cultures=tuple(p.label for p in matched_periods),
        start_year=start_year,
        end_year=end_year,
    )
```

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_normalize.py -v`
Expected: PASS — 7 passed

- [ ] **Step 6: Commit**

```bash
git add pipeline/src/bridge/facets.py pipeline/src/bridge/normalize.py pipeline/tests/test_normalize.py
git commit -m "feat(bridge): normalize assertions into museum-queryable facets"
```

---

### Task 5: Faceted museum query

**Files:**
- Modify: `pipeline/src/pipeline/db.py` (add `search_facets`)
- Test: `pipeline/tests/test_db_facets.py`

**Interfaces:**
- Consumes: `Facets` (Task 4), `db.connect`/`db.create_schema` (Atlas Task 1)
- Produces: `db.search_facets(conn, facets, limit=50) -> list[MuseumObject]`

The Atlas searches by label. This searches by culture, material, and date range — the only way an object whose title never mentions a concept can still be the right object for it.

Requires date columns the Atlas's schema lacks, so the schema gains `start_year` and `end_year`.

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_db_facets.py`:

```python
from bridge.facets import Facets
from pipeline import db
from pipeline.models import MuseumObject


def obj(**overrides):
    defaults = dict(
        source="met", source_id="1", title="Bowl",
        culture="Sasanian", medium="Silver", classification="Vessels",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://example.test/a.jpg", page_url="https://example.test/a",
        start_year=300, end_year=400,
    )
    defaults.update(overrides)
    return MuseumObject(**defaults)


def seeded():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        obj(source_id="1", title="Silver bowl", culture="Sasanian",
            medium="Silver", start_year=300, end_year=400),
        obj(source_id="2", title="Bronze lamp", culture="Roman",
            medium="Bronze", start_year=100, end_year=200),
        obj(source_id="3", title="Silver plate", culture="Sasanian",
            medium="Silver", start_year=500, end_year=600),
        obj(source_id="4", title="Silver cup", culture="Byzantine",
            medium="Silver", start_year=900, end_year=1000),
    ])
    return conn


def test_filters_by_culture():
    results = db.search_facets(seeded(), Facets(cultures=("Sasanian",)))
    assert {o.source_id for o in results} == {"1", "3"}


def test_filters_by_material():
    results = db.search_facets(seeded(), Facets(materials=("bronze",)))
    assert {o.source_id for o in results} == {"2"}


def test_filters_by_date_range_with_overlap_semantics():
    """An object overlapping the range counts; it need not sit inside it."""
    results = db.search_facets(seeded(), Facets(start_year=224, end_year=651))
    assert {o.source_id for o in results} == {"1", "3"}


def test_combines_facets_conjunctively():
    results = db.search_facets(
        seeded(), Facets(cultures=("Sasanian",), materials=("silver",),
                         start_year=224, end_year=651)
    )
    assert {o.source_id for o in results} == {"1", "3"}


def test_empty_facets_return_nothing_rather_than_everything():
    """A claim that normalized to nothing must not match the whole collection."""
    assert db.search_facets(seeded(), Facets()) == []


def test_respects_limit():
    assert len(db.search_facets(
        seeded(), Facets(materials=("silver",)), limit=1
    )) == 1
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_db_facets.py -v`
Expected: FAIL — `TypeError: MuseumObject.__init__() got an unexpected keyword argument 'start_year'`

- [ ] **Step 3: Add date fields to the model**

In `pipeline/src/pipeline/models.py`, add two fields to `MuseumObject`, after `page_url`:

```python
    start_year: int | None = None
    end_year: int | None = None
```

- [ ] **Step 4: Add the columns and the query**

In `pipeline/src/pipeline/db.py`, add `"start_year", "end_year"` to the end of `_COLUMNS`, and these two lines to the `objects` table definition in `SCHEMA`, before the `PRIMARY KEY` line:

```sql
    start_year    INTEGER,
    end_year      INTEGER,
```

Add to `_row_to_object`, inside the `MuseumObject(...)` call:

```python
        start_year=row["start_year"],
        end_year=row["end_year"],
```

Add to the values tuple in `upsert_objects`, after `"|".join(obj.wikidata_urls)`:

```python
                obj.start_year, obj.end_year,
```

Then append this function:

```python
def search_facets(conn, facets, limit: int = 50):
    """Objects matching every non-empty facet.

    Date matching is overlap, not containment: an object dated 500-600 matches
    a 224-651 claim. Museum date ranges are approximate and a containment test
    would discard most of the collection.

    Empty facets return nothing. A claim that normalized to nothing must not
    silently match the entire collection.
    """
    from pipeline.models import MuseumObject  # noqa: F401  (documents the return type)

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
```

- [ ] **Step 5: Populate the date columns in the Met adapter**

In `pipeline/src/pipeline/sources/met.py`, add this helper above `parse_csv`:

```python
def _year(value: str) -> int | None:
    try:
        return int((value or "").strip())
    except ValueError:
        return None
```

and these two arguments to the `MuseumObject(...)` call inside `parse_csv`:

```python
            start_year=_year(row.get("Object Begin Date", "")),
            end_year=_year(row.get("Object End Date", "")),
```

- [ ] **Step 6: Run the full suite**

Run: `cd pipeline && python -m pytest -v`
Expected: PASS — every Atlas and Bridge test so far

- [ ] **Step 7: Commit**

```bash
git add pipeline/src/pipeline/db.py pipeline/src/pipeline/models.py pipeline/src/pipeline/sources/met.py pipeline/tests/test_db_facets.py
git commit -m "feat(bridge): faceted museum search by culture, material, and date"
```

---

### Task 6: The claim store

**Files:**
- Create: `pipeline/src/bridge/claims.py`
- Create: `data/claims.json` (if Atlas Task 13 has not already created it)
- Test: `pipeline/tests/test_claims.py`

**Interfaces:**
- Consumes: `Facets` (Task 4)
- Produces:
  - `claims.Claim` frozen dataclass: `claim_id: str`, `passage_refs: tuple[str, ...]`, `assertion: str`, `citation_display: str`, `citation_url: str`, `link_type: str`, `provenance: str`, `notes: str`
  - `claims.load(path: Path) -> list[Claim]`
  - `claims.validate(items: list[Claim]) -> list[str]`
  - `claims.to_atlas_contract(items: list[Claim], pairings: dict[str, str]) -> dict`
  - `claims.LINK_TYPES: frozenset[str]`

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_claims.py`:

```python
import json
from pathlib import Path

from bridge import claims


def minimal(**overrides):
    base = {
        "claim_id": "sperber-rav-kahana-silver",
        "passage_refs": ["Bava Kamma 117a"],
        "assertion": "Silver vessels marked status in Sasanian court culture.",
        "citation_display": "Daniel Sperber, \"Silver as a Status-Symbol in "
                            "Sasanian Persia,\" Persica 5 (1970-71): 103-105.",
        "citation_url": "",
        "link_type": "contextual",
        "provenance": "manual",
        "notes": "",
    }
    base.update(overrides)
    return base


def write(tmp_path, payload):
    path = tmp_path / "claims_store.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_loads_claims(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal()]))
    assert len(loaded) == 1
    assert loaded[0].claim_id == "sperber-rav-kahana-silver"
    assert loaded[0].passage_refs == ("Bava Kamma 117a",)


def test_validate_accepts_a_good_claim(tmp_path):
    assert claims.validate(claims.load(write(tmp_path, [minimal()]))) == []


def test_scholarly_claim_without_citation_is_invalid(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal(citation_display="")]))
    problems = claims.validate(loaded)
    assert any("citation" in p for p in problems)


def test_parallel_claim_needs_no_citation(tmp_path):
    loaded = claims.load(
        write(tmp_path, [minimal(link_type="parallel", citation_display="")])
    )
    assert claims.validate(loaded) == []


def test_unknown_link_type_is_invalid(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal(link_type="probably")]))
    assert any("link_type" in p for p in claims.validate(loaded))


def test_claim_without_assertion_is_invalid(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal(assertion="  ")]))
    assert any("assertion" in p for p in claims.validate(loaded))


def test_duplicate_claim_ids_are_invalid(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal(), minimal()]))
    assert any("duplicate" in p for p in claims.validate(loaded))


def test_to_atlas_contract_keys_by_pairing_id(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal()]))
    contract = claims.to_atlas_contract(
        loaded, {"sperber-rav-kahana-silver": "menorah::met:1234"}
    )
    assert "menorah::met:1234" in contract
    entry = contract["menorah::met:1234"]
    assert entry["assertion"].startswith("Silver vessels")
    assert entry["citation_display"].startswith("Daniel Sperber")
    assert entry["citation_url"] == ""


def test_to_atlas_contract_skips_claims_with_no_pairing(tmp_path):
    loaded = claims.load(write(tmp_path, [minimal()]))
    assert claims.to_atlas_contract(loaded, {}) == {}
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_claims.py -v`
Expected: FAIL — `ImportError: cannot import name 'claims'`

- [ ] **Step 3: Write the implementation**

`pipeline/src/bridge/claims.py`:

```python
"""The claim store: what a scholar said, about which passage, with what backing.

A claim is the unit of this layer. It is not a paper and not an object —
those are attributes. `assertion` is always written by a human or quoted from
a located source, never generated.
"""

import json
from dataclasses import dataclass
from pathlib import Path

LINK_TYPES = frozenset({"direct", "contextual", "parallel"})
SCHOLARLY_LINK_TYPES = frozenset({"direct", "contextual"})
PROVENANCE = frozenset({"manual", "resolved", "prospected"})


@dataclass(frozen=True)
class Claim:
    claim_id: str
    passage_refs: tuple[str, ...]
    assertion: str
    citation_display: str = ""
    citation_url: str = ""
    link_type: str = "parallel"
    provenance: str = "manual"
    notes: str = ""


def load(path: Path) -> list[Claim]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        Claim(
            claim_id=entry["claim_id"],
            passage_refs=tuple(entry.get("passage_refs", [])),
            assertion=entry.get("assertion", ""),
            citation_display=entry.get("citation_display", ""),
            citation_url=entry.get("citation_url", ""),
            link_type=entry.get("link_type", "parallel"),
            provenance=entry.get("provenance", "manual"),
            notes=entry.get("notes", ""),
        )
        for entry in payload
    ]


def validate(items: list[Claim]) -> list[str]:
    """Human-readable problems; empty list means the store is sound."""
    problems: list[str] = []
    seen: set[str] = set()

    for claim in items:
        if claim.claim_id in seen:
            problems.append(f"duplicate claim_id: {claim.claim_id}")
        seen.add(claim.claim_id)

        if claim.link_type not in LINK_TYPES:
            problems.append(
                f"{claim.claim_id}: unknown link_type '{claim.link_type}'"
            )
        if not claim.assertion.strip():
            problems.append(f"{claim.claim_id}: empty assertion")
        if not claim.passage_refs:
            problems.append(f"{claim.claim_id}: no passage_refs")
        if claim.provenance not in PROVENANCE:
            problems.append(
                f"{claim.claim_id}: unknown provenance '{claim.provenance}'"
            )
        if (
            claim.link_type in SCHOLARLY_LINK_TYPES
            and not claim.citation_display.strip()
        ):
            problems.append(
                f"{claim.claim_id}: link_type '{claim.link_type}' requires a citation"
            )

    return problems


def to_atlas_contract(
    items: list[Claim],
    pairings: dict[str, str],
) -> dict[str, dict]:
    """Render claims into the shape the Atlas build reads.

    `pairings` maps claim_id -> pairing_id. A claim not yet attached to a
    pairing is skipped rather than guessed at.
    """
    contract: dict[str, dict] = {}
    for claim in items:
        pairing_id = pairings.get(claim.claim_id)
        if not pairing_id:
            continue
        contract[pairing_id] = {
            "assertion": claim.assertion,
            "citation_display": claim.citation_display,
            "citation_url": claim.citation_url,
        }
    return contract
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_claims.py -v`
Expected: PASS — 9 passed

- [ ] **Step 5: Commit**

```bash
git add pipeline/src/bridge/claims.py pipeline/tests/test_claims.py
git commit -m "feat(bridge): claim store with citation enforcement"
```

---

### Task 7: Citation resolution

**Files:**
- Create: `pipeline/src/bridge/scholarship/__init__.py`
- Create: `pipeline/src/bridge/scholarship/openalex.py`
- Create: `pipeline/src/bridge/scholarship/resolve.py`
- Create: `pipeline/tests/fixtures/openalex_search.json`
- Create: `pipeline/tests/fixtures/unpaywall_oa.json`
- Test: `pipeline/tests/test_resolve.py`

**Interfaces:**
- Consumes: `pipeline.http_cache.get_json`
- Produces:
  - `openalex.Work` frozen dataclass: `openalex_id: str`, `title: str`, `year: int | None`, `doi: str`, `authors: tuple[str, ...]`, `is_oa: bool`, `oa_url: str`
  - `openalex.search(query: str, cache_dir: Path, rows: int = 5, fetch=...) -> list[Work]`
  - `openalex.contact_email() -> str`
  - `resolve.Resolution` frozen dataclass: `doi: str`, `oa_url: str`, `matched_title: str`, `source: str`
  - `resolve.citation(query: str, cache_dir: Path, ...) -> Resolution | None`

**Expect this to fail on the material that motivated the project.** Measured: neither Sperber work is findable by title. It succeeds for modern DOI-bearing scholarship and returns `None` otherwise, which renders as a plain-text footnote. That is the correct behavior, not a bug.

- [ ] **Step 1: Create the fixtures**

`pipeline/tests/fixtures/openalex_search.json`:

```json
{
  "meta": {"count": 1},
  "results": [
    {
      "id": "https://openalex.org/W123456789",
      "title": "Imperial Matter: Ancient Persia and the Archaeology of Empires",
      "publication_year": 2016,
      "doi": "https://doi.org/10.1525/luminos.13",
      "authorships": [
        {"author": {"display_name": "Matthew P. Canepa"}}
      ],
      "open_access": {"is_oa": true, "oa_url": "https://example.test/luminos13.pdf"}
    }
  ]
}
```

`pipeline/tests/fixtures/unpaywall_oa.json`:

```json
{
  "doi": "10.1525/luminos.13",
  "is_oa": true,
  "title": "Imperial Matter: Ancient Persia and the Archaeology of Empires",
  "best_oa_location": {"url_for_pdf": "https://example.test/best.pdf"}
}
```

- [ ] **Step 2: Write the failing test**

`pipeline/tests/test_resolve.py`:

```python
import json
from pathlib import Path

from bridge.scholarship import openalex, resolve

FIXTURES = Path(__file__).parent / "fixtures"


def openalex_payload():
    return json.loads((FIXTURES / "openalex_search.json").read_text(encoding="utf-8"))


def unpaywall_payload():
    return json.loads((FIXTURES / "unpaywall_oa.json").read_text(encoding="utf-8"))


def test_search_maps_work_fields():
    works = openalex.search(
        "Imperial Matter", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: openalex_payload(),
    )
    assert len(works) == 1
    work = works[0]
    assert work.openalex_id == "W123456789"
    assert work.year == 2016
    assert work.doi == "10.1525/luminos.13"
    assert work.authors == ("Matthew P. Canepa",)
    assert work.is_oa is True


def test_search_sends_contact_email(monkeypatch):
    monkeypatch.setenv("CONTACT_EMAIL", "someone@example.test")
    captured = {}

    def fake_fetch(url, params, cache_dir, session=None):
        captured.update(params)
        return openalex_payload()

    openalex.search("anything", Path("/tmp/unused"), fetch=fake_fetch)
    assert captured["mailto"] == "someone@example.test"


def test_search_with_no_results_returns_empty():
    works = openalex.search(
        "nothing", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {"meta": {"count": 0}, "results": []},
    )
    assert works == []


def test_resolve_returns_doi_and_oa_url():
    def fake_fetch(url, params, cache_dir, session=None):
        if "openalex" in url:
            return openalex_payload()
        return unpaywall_payload()

    result = resolve.citation(
        "Imperial Matter", Path("/tmp/unused"), fetch=fake_fetch
    )
    assert result.doi == "10.1525/luminos.13"
    assert result.oa_url == "https://example.test/best.pdf"
    assert result.source == "openalex+unpaywall"


def test_resolve_falls_back_to_openalex_oa_url_when_unpaywall_has_none():
    def fake_fetch(url, params, cache_dir, session=None):
        if "openalex" in url:
            return openalex_payload()
        return {"is_oa": False, "best_oa_location": None}

    result = resolve.citation(
        "Imperial Matter", Path("/tmp/unused"), fetch=fake_fetch
    )
    assert result.oa_url == "https://example.test/luminos13.pdf"


def test_unresolvable_citation_returns_none():
    """The expected outcome for pre-DOI Jewish studies. Not an error."""
    result = resolve.citation(
        "Sperber Silver as a Status-Symbol in Sasanian Persia",
        Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {"meta": {"count": 0}, "results": []},
    )
    assert result is None


def test_work_without_doi_resolves_without_calling_unpaywall():
    payload = openalex_payload()
    payload["results"][0]["doi"] = None
    calls = []

    def fake_fetch(url, params, cache_dir, session=None):
        calls.append(url)
        return payload

    result = resolve.citation("anything", Path("/tmp/unused"), fetch=fake_fetch)
    assert result.doi == ""
    assert not any("unpaywall" in c for c in calls)
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_resolve.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'bridge.scholarship'`

- [ ] **Step 4: Write the OpenAlex client**

`pipeline/src/bridge/scholarship/__init__.py`: empty file.

`pipeline/src/bridge/scholarship/openalex.py`:

```python
"""OpenAlex client. No key; a contact email is sent for the polite pool.

Coverage warning, measured 2026-07-24: OpenAlex indexes this project's target
corpus unevenly. Sperber's monographs are present; his 1970 Persica article
and 1982 Irano-Judaica chapter are not findable by title. Records for older
humanities work often have no references, no citations, and useless topic
tags — one record for 'Nautica Talmudica' is a review of the book rather than
the book. Treat a miss as normal.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from pipeline import http_cache

API_URL = "https://api.openalex.org/works"
DEFAULT_EMAIL = "opensource@example.invalid"


@dataclass(frozen=True)
class Work:
    openalex_id: str
    title: str
    year: int | None
    doi: str
    authors: tuple[str, ...]
    is_oa: bool
    oa_url: str


def contact_email() -> str:
    return os.environ.get("CONTACT_EMAIL") or DEFAULT_EMAIL


def _strip_doi(value: str | None) -> str:
    if not value:
        return ""
    return value.replace("https://doi.org/", "").replace("http://doi.org/", "").strip()


def search(
    query: str,
    cache_dir: Path,
    rows: int = 5,
    fetch=http_cache.get_json,
) -> list[Work]:
    cleaned = (query or "").strip()
    if not cleaned:
        return []

    payload = fetch(
        API_URL,
        {"search": cleaned, "per-page": rows, "mailto": contact_email()},
        cache_dir,
    )

    works: list[Work] = []
    for record in payload.get("results", []):
        open_access = record.get("open_access") or {}
        works.append(Work(
            openalex_id=str(record.get("id", "")).rsplit("/", 1)[-1],
            title=record.get("title") or "",
            year=record.get("publication_year"),
            doi=_strip_doi(record.get("doi")),
            authors=tuple(
                (a.get("author") or {}).get("display_name", "")
                for a in record.get("authorships", [])
            ),
            is_oa=bool(open_access.get("is_oa")),
            oa_url=open_access.get("oa_url") or "",
        ))
    return works
```

- [ ] **Step 5: Write the resolver**

`pipeline/src/bridge/scholarship/resolve.py`:

```python
"""Resolve a free-text citation to a DOI and a legal open-access copy.

Chain: OpenAlex for the work, then Unpaywall for the best OA location.
Returns None when the work cannot be found, which for pre-DOI Jewish studies
is the common case and not an error — the citation then renders as plain
text, which is what a footnote is.
"""

from dataclasses import dataclass
from pathlib import Path

from bridge.scholarship import openalex
from pipeline import http_cache

UNPAYWALL_URL = "https://api.unpaywall.org/v2/{doi}"


@dataclass(frozen=True)
class Resolution:
    doi: str
    oa_url: str
    matched_title: str
    source: str


def citation(
    query: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> Resolution | None:
    works = openalex.search(query, cache_dir, rows=1, fetch=fetch)
    if not works:
        return None

    work = works[0]
    if not work.doi:
        return Resolution(
            doi="",
            oa_url=work.oa_url,
            matched_title=work.title,
            source="openalex",
        )

    payload = fetch(
        UNPAYWALL_URL.format(doi=work.doi),
        {"email": openalex.contact_email()},
        cache_dir,
    )
    best = payload.get("best_oa_location") or {}
    oa_url = (best.get("url_for_pdf") or best.get("url") or "").strip()

    return Resolution(
        doi=work.doi,
        oa_url=oa_url or work.oa_url,
        matched_title=work.title,
        source="openalex+unpaywall",
    )
```

- [ ] **Step 6: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_resolve.py -v`
Expected: PASS — 7 passed

- [ ] **Step 7: Commit**

```bash
git add pipeline/src/bridge/scholarship/ pipeline/tests/test_resolve.py pipeline/tests/fixtures/openalex_search.json pipeline/tests/fixtures/unpaywall_oa.json
git commit -m "feat(bridge): citation resolution via OpenAlex and Unpaywall"
```

---

### Task 8: Path A — seed a claim end to end

**Files:**
- Create: `pipeline/src/bridge/cli.py`
- Test: `pipeline/tests/test_bridge_cli.py`

**Interfaces:**
- Consumes: everything from Tasks 1–7
- Produces:
  - `cli.seed(claim, cache_dir, conn, period_table, ...) -> list[MuseumObject]`
  - `python -m bridge.cli seed --claim <claim_id>`
  - `python -m bridge.cli contract` — writes `data/claims.json` in Atlas contract shape

This is the path that carries the project: a human knows a paper exists, and the machine does resolution, normalization, and retrieval.

- [ ] **Step 1: Write the failing test**

`pipeline/tests/test_bridge_cli.py`:

```python
from pathlib import Path

from bridge import cli as bridge_cli
from bridge.claims import Claim
from bridge.vocab import periods
from pipeline import db
from pipeline.models import MuseumObject

REPO_PERIODS = Path(__file__).parents[2] / "data" / "periods.json"


def claim(**overrides):
    base = dict(
        claim_id="sperber-rav-kahana-silver",
        passage_refs=("Bava Kamma 117a",),
        assertion="Silver vessels marked status in Sasanian court culture.",
        citation_display="Daniel Sperber, Persica 5 (1970-71): 103-105.",
        citation_url="",
        link_type="contextual",
        provenance="manual",
        notes="",
    )
    base.update(overrides)
    return Claim(**base)


def seeded_db():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        MuseumObject(
            source="met", source_id="1", title="Silver bowl",
            culture="Sasanian", medium="Silver", classification="Vessels",
            rights="https://creativecommons.org/publicdomain/zero/1.0/",
            image_url="https://example.test/a.jpg",
            page_url="https://example.test/a",
            start_year=300, end_year=400,
        ),
        MuseumObject(
            source="met", source_id="2", title="Roman bronze lamp",
            culture="Roman", medium="Bronze", classification="Lamps",
            rights="https://creativecommons.org/publicdomain/zero/1.0/",
            image_url="https://example.test/b.jpg",
            page_url="https://example.test/b",
            start_year=100, end_year=200,
        ),
    ])
    return conn


def no_lookup(term, cache_dir, **kwargs):
    return []


def test_seed_finds_objects_matching_the_claims_facets():
    objects = bridge_cli.seed(
        claim(), Path("/tmp/unused"), seeded_db(),
        periods.load(REPO_PERIODS), lookup=no_lookup,
    )
    assert [o.source_id for o in objects] == ["1"]


def test_seed_returns_nothing_when_the_assertion_normalizes_to_nothing():
    objects = bridge_cli.seed(
        claim(assertion="A general remark about interpretation."),
        Path("/tmp/unused"), seeded_db(),
        periods.load(REPO_PERIODS), lookup=no_lookup,
    )
    assert objects == []


def test_pairing_id_is_claim_id_plus_object_key():
    assert bridge_cli.pairing_id(
        claim(),
        MuseumObject(source="met", source_id="1", title="Silver bowl"),
    ) == "sperber-rav-kahana-silver::met:1"
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd pipeline && python -m pytest tests/test_bridge_cli.py -v`
Expected: FAIL — `ImportError: cannot import name 'cli' from 'bridge'`

- [ ] **Step 3: Write the implementation**

`pipeline/src/bridge/cli.py`:

```python
"""Bridge entry points.

    python -m bridge.cli seed --claim <claim_id>
    python -m bridge.cli contract
"""

import argparse
import json
import sys
from pathlib import Path

from bridge import claims as claims_mod
from bridge import normalize
from bridge.claims import Claim
from bridge.vocab import getty, periods
from pipeline import db
from pipeline.models import MuseumObject

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
DB_PATH = DATA_DIR / "objects.db"
PERIODS_PATH = DATA_DIR / "periods.json"
CLAIM_STORE_PATH = DATA_DIR / "claim_store.json"
PAIRINGS_PATH = DATA_DIR / "claim_pairings.json"
ATLAS_CONTRACT_PATH = DATA_DIR / "claims.json"


def pairing_id(claim: Claim, obj: MuseumObject) -> str:
    return f"{claim.claim_id}::{obj.key}"


def seed(
    claim: Claim,
    cache_dir: Path,
    conn,
    period_table: list,
    lookup=getty.lookup,
    limit: int = 20,
) -> list[MuseumObject]:
    """Objects whose facets match the claim's assertion.

    Returns nothing when the assertion normalizes to nothing — a claim the
    machine cannot reduce to facets must not match the whole collection.
    """
    facets = normalize.from_assertion(
        claim.assertion, cache_dir, period_table, lookup=lookup
    )
    if facets.is_empty():
        return []
    return db.search_facets(conn, facets, limit=limit)


def cmd_seed(args) -> int:
    store = claims_mod.load(CLAIM_STORE_PATH)
    problems = claims_mod.validate(store)
    if problems:
        for problem in problems:
            print(f"claim_store.json: {problem}", file=sys.stderr)
        return 1

    matching = [c for c in store if c.claim_id == args.claim]
    if not matching:
        print(f"no claim with id {args.claim}", file=sys.stderr)
        return 1

    claim = matching[0]
    conn = db.connect(DB_PATH)
    db.create_schema(conn)
    period_table = periods.load(PERIODS_PATH)

    objects = seed(claim, CACHE_DIR, conn, period_table)
    if not objects:
        print(f"{claim.claim_id}: no objects matched. "
              "Widen the assertion's vocabulary or check the ingest.")
        return 0

    print(f"{claim.claim_id}: {len(objects)} candidate objects")
    for obj in objects:
        print(f"  {pairing_id(claim, obj)}  {obj.title} "
              f"({obj.culture}, {obj.date_display})")
    return 0


def cmd_contract(args) -> int:
    store = claims_mod.load(CLAIM_STORE_PATH)
    problems = claims_mod.validate(store)
    if problems:
        for problem in problems:
            print(f"claim_store.json: {problem}", file=sys.stderr)
        return 1

    pairings = json.loads(PAIRINGS_PATH.read_text(encoding="utf-8"))
    contract = claims_mod.to_atlas_contract(store, pairings)
    ATLAS_CONTRACT_PATH.write_text(
        json.dumps(contract, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"wrote {len(contract)} claims to {ATLAS_CONTRACT_PATH}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="bridge")
    sub = parser.add_subparsers(dest="command", required=True)

    seed_cmd = sub.add_parser("seed", help="find objects matching a claim")
    seed_cmd.add_argument("--claim", required=True)
    seed_cmd.set_defaults(func=cmd_seed)

    contract_cmd = sub.add_parser("contract", help="write the Atlas claims.json")
    contract_cmd.set_defaults(func=cmd_contract)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Create the seed files**

`data/claim_store.json` — the Rav Kahana claim, as the first real entry:

```json
[
  {
    "claim_id": "sperber-rav-kahana-silver",
    "passage_refs": ["Bava Kamma 117a"],
    "assertion": "Silver vessels marked status in Sasanian court culture, the world the Rav Kahana narrative moves through.",
    "citation_display": "Daniel Sperber, \"Silver as a Status-Symbol in Sasanian Persia,\" Persica 5 (1970-71): 103-105.",
    "citation_url": "",
    "link_type": "contextual",
    "provenance": "manual",
    "notes": "Sperber does not cite any specific museum object; the objects shown are our selection matching his criteria of material, period, and place."
  }
]
```

`data/claim_pairings.json`:

```json
{}
```

The `notes` field on that claim is the honest part — it says exactly what Sperber did *not* do, so nobody later mistakes our object selection for his.

- [ ] **Step 5: Run the test to verify it passes**

Run: `cd pipeline && python -m pytest tests/test_bridge_cli.py -v`
Expected: PASS — 3 passed

- [ ] **Step 6: Run it against the real database**

Requires the Atlas ingest to have run.

```bash
cd pipeline && python -m bridge.cli seed --claim sperber-rav-kahana-silver
```

Expected: a list of Sasanian silver objects, or a clear message that nothing matched. Record which, honestly — this is the project's motivating example and whether it works is worth knowing.

- [ ] **Step 7: Commit**

```bash
git add pipeline/src/bridge/cli.py pipeline/tests/test_bridge_cli.py data/claim_store.json data/claim_pairings.json
git commit -m "feat(bridge): Path A seeding from claim to museum objects"
```

---

### Task 9: Path B — prospecting, with instrumentation

**Files:**
- Create: `pipeline/src/bridge/prospect.py`
- Create: `pipeline/src/bridge/coverage.py`
- Modify: `pipeline/src/bridge/cli.py` (add `prospect` and `report` subcommands)
- Test: `pipeline/tests/test_prospect.py`
- Test: `pipeline/tests/test_coverage.py`

**Interfaces:**
- Consumes: `openalex.search` (Task 7), `pipeline.sefaria`, `periods` (Task 3)
- Produces:
  - `prospect.entities(passage_text, topics, period_table, gazetteer) -> list[str]`
  - `prospect.propose(refs, cache_dir, period_table, ...) -> list[dict]`
  - `coverage.record(path, entry) -> None`
  - `coverage.summarize(path) -> dict`

**This task is instrumented to prove its own worth, and the spec authorizes deleting it.** Measured: OpenAlex cannot find the motivating works, has no citation graph for this corpus, and Sefaria's topics for Bava Kamma 117a contain no place or person relevant to Sasanian Persia. Entity extraction therefore matches a gazetteer against the passage *text*, not just topics.

- [ ] **Step 1: Write the failing coverage test**

`pipeline/tests/test_coverage.py`:

```python
import json

from bridge import coverage


def test_record_appends_a_line(tmp_path):
    path = tmp_path / "coverage.jsonl"
    coverage.record(path, {"ref": "Bava Kamma 117a", "candidates": 3, "promoted": 0})
    coverage.record(path, {"ref": "Exodus 25:31", "candidates": 5, "promoted": 2})

    lines = path.read_text(encoding="utf-8").strip().split("\n")
    assert len(lines) == 2
    assert json.loads(lines[0])["ref"] == "Bava Kamma 117a"


def test_summarize_reports_promotion_rate(tmp_path):
    path = tmp_path / "coverage.jsonl"
    coverage.record(path, {"ref": "a", "candidates": 4, "promoted": 0})
    coverage.record(path, {"ref": "b", "candidates": 6, "promoted": 1})

    summary = coverage.summarize(path)
    assert summary["runs"] == 2
    assert summary["candidates"] == 10
    assert summary["promoted"] == 1
    assert summary["promotion_rate"] == 0.1


def test_summarize_of_missing_file_is_zeroed(tmp_path):
    summary = coverage.summarize(tmp_path / "nothing.jsonl")
    assert summary["runs"] == 0
    assert summary["promotion_rate"] == 0.0


def test_summarize_handles_zero_candidates_without_dividing_by_zero(tmp_path):
    path = tmp_path / "coverage.jsonl"
    coverage.record(path, {"ref": "a", "candidates": 0, "promoted": 0})
    assert coverage.summarize(path)["promotion_rate"] == 0.0
```

- [ ] **Step 2: Write the failing prospect test**

`pipeline/tests/test_prospect.py`:

```python
from pathlib import Path

from bridge import prospect
from bridge.scholarship.openalex import Work
from bridge.vocab import periods

REPO_PERIODS = Path(__file__).parents[2] / "data" / "periods.json"

GAZETTEER = ("Babylonia", "Persia", "Ctesiphon", "Nehardea", "Pumbedita")

PASSAGE = (
    "Rav Kahana fled from Babylonia to the land of Israel, "
    "and the matter was reported in Persia."
)


def table():
    return periods.load(REPO_PERIODS)


def test_entities_found_in_passage_text_not_just_topics():
    """Sefaria's topics for Bava Kamma 117a name no place; the text does."""
    found = prospect.entities(PASSAGE, [], table(), GAZETTEER)
    assert "Babylonia" in found
    assert "Persia" in found


def test_entities_include_sefaria_topics():
    found = prospect.entities(PASSAGE, ["laws-of-theft"], table(), GAZETTEER)
    assert "laws of theft" in found


def test_entities_include_matched_periods():
    found = prospect.entities("a Sasanian silver plate", [], table(), GAZETTEER)
    assert "Sasanian" in found


def test_entities_deduplicate():
    found = prospect.entities("Persia, Persia, Persia", [], table(), GAZETTEER)
    assert found.count("Persia") == 1


def test_propose_returns_scored_candidates():
    def fake_search(query, cache_dir, rows=5, fetch=None):
        return [Work(
            openalex_id="W1", title="Silver in Sasanian Persia",
            year=1971, doi="", authors=("Daniel Sperber",),
            is_oa=False, oa_url="",
        )]

    proposals = prospect.propose(
        "Bava Kamma 117a", PASSAGE, [], Path("/tmp/unused"), table(),
        GAZETTEER, search=fake_search,
    )
    assert proposals
    assert proposals[0]["title"] == "Silver in Sasanian Persia"
    assert proposals[0]["ref"] == "Bava Kamma 117a"
    assert proposals[0]["promoted"] is False


def test_propose_never_marks_anything_promoted():
    """Promotion is a human act. Nothing here may pre-approve itself."""
    def fake_search(query, cache_dir, rows=5, fetch=None):
        return [Work("W1", "Anything", 2000, "", (), False, "")]

    proposals = prospect.propose(
        "Bava Kamma 117a", PASSAGE, [], Path("/tmp/unused"), table(),
        GAZETTEER, search=fake_search,
    )
    assert all(p["promoted"] is False for p in proposals)


def test_propose_with_no_entities_searches_nothing():
    calls = []

    def spy_search(query, cache_dir, rows=5, fetch=None):
        calls.append(query)
        return []

    proposals = prospect.propose(
        "Genesis 1:1", "In the beginning.", [], Path("/tmp/unused"), table(),
        GAZETTEER, search=spy_search,
    )
    assert calls == []
    assert proposals == []
```

- [ ] **Step 3: Run both tests to verify they fail**

Run: `cd pipeline && python -m pytest tests/test_coverage.py tests/test_prospect.py -v`
Expected: FAIL — `ImportError: cannot import name 'coverage'`

- [ ] **Step 4: Write the coverage log**

`pipeline/src/bridge/coverage.py`:

```python
"""Append-only instrumentation for Path B.

This exists so the question 'does automated prospecting earn its complexity?'
is answered with data. If the promotion rate stays near zero across fifty
passages, delete prospect.py rather than defending it.
"""

import json
from pathlib import Path


def record(path: Path, entry: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def summarize(path: Path) -> dict:
    path = Path(path)
    if not path.exists():
        return {"runs": 0, "candidates": 0, "promoted": 0, "promotion_rate": 0.0}

    runs = candidates = promoted = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        runs += 1
        candidates += entry.get("candidates", 0)
        promoted += entry.get("promoted", 0)

    return {
        "runs": runs,
        "candidates": candidates,
        "promoted": promoted,
        "promotion_rate": round(promoted / candidates, 4) if candidates else 0.0,
    }
```

- [ ] **Step 5: Write the prospector**

`pipeline/src/bridge/prospect.py`:

```python
"""Path B: look for scholarship about a passage, automatically.

Measured expectations, so nobody is surprised: OpenAlex could not find either
Sperber work by title; records for older Jewish studies carry no references or
citations; and Sefaria's topics for Bava Kamma 117a are halakhic tags naming
no place or period. Entity extraction therefore reads the passage text with a
gazetteer rather than trusting topic tags.

Nothing here publishes. Every proposal waits for a human.
"""

import re
from pathlib import Path

from bridge.scholarship import openalex
from bridge.vocab import periods
from bridge.vocab.periods import Period


def entities(
    passage_text: str,
    topics: list[str],
    period_table: list[Period],
    gazetteer: tuple[str, ...],
) -> list[str]:
    """Searchable entities for a passage: places, periods, and topic tags."""
    found: list[str] = []

    haystack = (passage_text or "").lower()
    for name in gazetteer:
        if re.search(rf"\b{re.escape(name.lower())}\b", haystack):
            if name not in found:
                found.append(name)

    for period in periods.match(passage_text, period_table):
        if period.label not in found:
            found.append(period.label)

    for topic in topics:
        readable = topic.replace("-", " ").strip()
        if readable and readable not in found:
            found.append(readable)

    return found


def propose(
    ref: str,
    passage_text: str,
    topics: list[str],
    cache_dir: Path,
    period_table: list[Period],
    gazetteer: tuple[str, ...],
    search=openalex.search,
) -> list[dict]:
    """Candidate works for a passage. Always unpromoted."""
    found = entities(passage_text, topics, period_table, gazetteer)
    if not found:
        return []

    query = " ".join(found[:6])
    proposals: list[dict] = []
    for work in search(query, cache_dir, rows=5):
        proposals.append({
            "ref": ref,
            "entities": found,
            "query": query,
            "openalex_id": work.openalex_id,
            "title": work.title,
            "year": work.year,
            "doi": work.doi,
            "authors": list(work.authors),
            "oa_url": work.oa_url,
            "promoted": False,
        })
    return proposals
```

- [ ] **Step 6: Wire the subcommands**

In `pipeline/src/bridge/cli.py`, add these paths beside the others:

```python
PROPOSALS_PATH = DATA_DIR / "proposals.json"
COVERAGE_PATH = DATA_DIR / "coverage.jsonl"
GAZETTEER_PATH = DATA_DIR / "gazetteer.json"
```

Add these two commands above `main`:

```python
def cmd_prospect(args) -> int:
    from bridge import coverage, prospect
    from pipeline import sefaria

    gazetteer = tuple(json.loads(GAZETTEER_PATH.read_text(encoding="utf-8")))
    period_table = periods.load(PERIODS_PATH)

    passage = sefaria.fetch_passage(args.ref, CACHE_DIR)
    related = sefaria.fetch_related_topics(args.ref, CACHE_DIR)

    proposals = prospect.propose(
        args.ref, passage.english, related, CACHE_DIR, period_table, gazetteer
    )

    existing = []
    if PROPOSALS_PATH.exists():
        existing = json.loads(PROPOSALS_PATH.read_text(encoding="utf-8"))
    existing.extend(proposals)
    PROPOSALS_PATH.write_text(
        json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    coverage.record(COVERAGE_PATH, {
        "ref": args.ref,
        "entities": len(proposals[0]["entities"]) if proposals else 0,
        "candidates": len(proposals),
        "promoted": 0,
    })
    print(f"{args.ref}: {len(proposals)} proposals -> {PROPOSALS_PATH}")
    return 0


def cmd_report(args) -> int:
    from bridge import coverage

    summary = coverage.summarize(COVERAGE_PATH)
    print(f"runs: {summary['runs']}  candidates: {summary['candidates']}  "
          f"promoted: {summary['promoted']}  "
          f"promotion rate: {summary['promotion_rate']:.1%}")
    if summary["runs"] >= 50 and summary["promotion_rate"] < 0.02:
        print("\nPath B is not earning its complexity. The spec says delete it.")
    return 0
```

And register them inside `main`:

```python
    prospect_cmd = sub.add_parser("prospect", help="look for scholarship on a passage")
    prospect_cmd.add_argument("--ref", required=True)
    prospect_cmd.set_defaults(func=cmd_prospect)

    report_cmd = sub.add_parser("report", help="is Path B earning its keep?")
    report_cmd.set_defaults(func=cmd_report)
```

- [ ] **Step 7: Add the topic fetcher and the gazetteer**

In `pipeline/src/pipeline/sefaria.py`, add:

```python
RELATED_URL = "https://www.sefaria.org/api/related/{ref}"


def fetch_related_topics(
    ref: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> list[str]:
    """Topic slugs Sefaria links to a passage.

    Note the limits: these are thematic and halakhic tags. Bava Kamma 117a
    returns 'laws-of-theft' and 'nations-of-the-world', not 'Rav Kahana' or
    'Babylonia'. Useful, but never sufficient on its own.
    """
    payload = fetch(RELATED_URL.format(ref=ref.replace(" ", ".")), {}, cache_dir)
    topics: list[str] = []
    for entry in payload.get("topics", []):
        slug = entry.get("topic") if isinstance(entry, dict) else entry
        if slug and slug not in topics:
            topics.append(slug)
    return topics
```

`data/gazetteer.json` — places a rabbinic passage might name, in forms scholarship uses:

```json
[
  "Babylonia", "Babylon", "Persia", "Ctesiphon", "Nehardea", "Pumbedita",
  "Sura", "Mahoza", "Mesopotamia", "Assyria", "Nineveh", "Susa", "Shushan",
  "Jerusalem", "Judea", "Galilee", "Tiberias", "Sepphoris", "Caesarea",
  "Alexandria", "Egypt", "Rome", "Antioch", "Damascus", "Tyre", "Sidon"
]
```

- [ ] **Step 8: Run the tests to verify they pass**

Run: `cd pipeline && python -m pytest -v`
Expected: PASS — every Atlas and Bridge test

- [ ] **Step 9: Prospect the motivating passage for real**

```bash
cd pipeline && python -m bridge.cli prospect --ref "Bava Kamma 117a"
```

```bash
cd pipeline && python -m bridge.cli report
```

Expected: proposals written and a coverage line recorded. **Read the proposals and judge them honestly.** If they are irrelevant, that is the measurement working, not a failure to fix — record it and move on.

- [ ] **Step 10: Commit**

```bash
git add pipeline/src/bridge/prospect.py pipeline/src/bridge/coverage.py pipeline/src/bridge/cli.py pipeline/src/pipeline/sefaria.py pipeline/tests/test_prospect.py pipeline/tests/test_coverage.py data/gazetteer.json
git commit -m "feat(bridge): Path B prospecting with coverage instrumentation"
```

---

## Deferred to v2

Named here so nobody rediscovers them as gaps:

- **RAMBI / NLI integration.** The highest-value unlock in the project; blocked on Sam's key. When it exists, re-run the Sperber test before drawing any further conclusion about Path B.
- **Full-text claim extraction.** Fetch an OA PDF and locate the sentence making the bridge. Blocked on OA copies existing for this corpus, which is rare; also needs a stated LLM cost ceiling.
- **OpenCitations traversal.** Built only when a corpus with actual citation edges is in scope — measured at zero for pre-DOI Jewish studies.
- **Semantic Scholar and CORE.** Both need keys.
- **Wikidata crosswalk.** Useful, not load-bearing while AAT and Pleiades cover the facets we query.

## Definition of done

- `cd pipeline && python -m pytest` passes.
- `data/concepts.json` AAT ids verified against the live vocabulary.
- `bridge seed --claim sperber-rav-kahana-silver` runs and its result — objects found, or none — is recorded honestly in the handoff.
- A `contextual` claim reaches the Atlas with its citation intact, and the card renders the footnote.
- `bridge report` prints a promotion rate.
