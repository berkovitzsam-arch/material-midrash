# AI Handoff — Sefaria × Museums

## Read this first

This project builds a public, visual website pairing Jewish texts (via Sefaria's API) with
museum objects (via open-access collections). It has **two subsystems**, each with its own
spec — read the relevant one before proposing anything:

1. **The Atlas** — concepts and a weekly Parashah Gallery, joined by label matching plus
   human curation.
   [`docs/superpowers/specs/2026-07-24-sefaria-museums-design.md`](docs/superpowers/specs/2026-07-24-sefaria-museums-design.md)
   · plan: [`docs/superpowers/plans/2026-07-24-sefaria-museums-v1.md`](docs/superpowers/plans/2026-07-24-sefaria-museums-v1.md)
2. **The Bridge** — evidence chains linking passages to objects *through scholarship*, so
   non-obvious connections (a Sasanian silver vessel beside Bava Kamma 117a) can exist and
   carry their attribution.
   [`docs/superpowers/specs/2026-07-24-bridge-layer-design.md`](docs/superpowers/specs/2026-07-24-bridge-layer-design.md)

They meet at one data contract: the Bridge emits `link_type` + citation per pairing, and the
Atlas renders it.

**Working agreement:** Sam works with multiple AI agents. Any agent touching this project
reads Current state and Gotchas before acting, updates both *in place* when they change,
and appends a dated, author-tagged Session log entry describing what changed, what was
verified versus assumed, and what the next agent should not redo. Durable knowledge goes
here, not into any single agent's private memory.

## Current state

| Component | Status |
|---|---|
| Atlas spec | Written and approved |
| Atlas plan | Written: `docs/superpowers/plans/2026-07-24-sefaria-museums-v1.md`, 15 tasks |
| Bridge spec | Written, pending Sam's review |
| Bridge plan | Written: `docs/superpowers/plans/2026-07-24-bridge-layer.md`, 9 tasks |
| Atlas pipeline | **Built and tested**, 143 tests passing |
| Museum ingest | **156,941 objects** — Met 104,545 · Cleveland 41,432 · AIC 10,964 |
| Concept spine | 12 concepts, all AAT ids verified against live Getty |
| Candidates | 215 generated across all 12 concepts |
| Review page | Built, **not used** — the provisional pass was scripted, not reviewed |
| Astro site | **Builds and renders**, verified in a browser at desktop and 375px |
| Curation | **Provisional only — 10 pairings picked by Claude. Redo this.** |
| Bridge layer | Vocabulary, normalization, facet search, claim store, Path A CLI built |
| Bridge Path B | Not started (prospecting + coverage reporting) |
| Ingest pipeline | Not started |
| Concept spine (`concepts.json`) | Not started |
| Review page | Not started |
| Site (Astro) | Not started |

**Nothing is built yet.** The repo contains the spec and this file.

**Pending Sam actions:**
- Review the spec.
- Register a personal Europeana API key before launch (development is unblocked by the
  shared `api2demo` key, but don't ship depending on it).
- **Request an NLI API key** — this is now the highest-leverage pending action in the
  project. It unlocks RAMBI, the only index curated for pre-DOI Jewish studies, which is
  where the open scholarly graph fails worst.
- Request a free Semantic Scholar key (raises the anonymous 429 limit).
- Not needed for v1, but eventually: request a DPLA key
  (`curl -XPOST "https://api.dp.la/v2/api_key/<email>"`), a Smithsonian api.data.gov key,
  and an NLI key. All are tied to his identity; **agents must not request them.**

**Open decisions:** none blocking. See "Open questions" at the end of the spec.

## Gotchas & invariants

Verified by direct API probe on 2026-07-24. Do not re-derive these.

- **Sefaria topics have no Wikidata IDs.** `alt_ids` contains only `_temp_id` and
  `_old_slug`. Any design premised on a Wikidata join is wrong — this already killed one.
- **Sefaria needs no API key.** Nothing in its documented API requires auth.
- **The Met's search API is unreliable.** `q=menorah` and `q=Judaica` both return exactly
  129 results, and the top hits for "menorah" include an Egyptian Book of the Dead. Use
  keyword search only to generate candidates; filter on the per-object `classification`
  facet, and never trust `total`.
- **Cleveland has zero Judaica** but strong biblical-world holdings. It serves the ancient
  material-culture layer. Don't query it for ritual objects and conclude it's broken.
- **AIC ranks its whole corpus on every query** (`total` was 132,018 for `q=torah`).
  Score-threshold the results or you will render noise.
- **`MetObjects.csv` is a Git LFS pointer**, not a file — 134 bytes over raw
  githubusercontent, 317 MB actual. Fetch it via LFS or media.githubusercontent.com.
- **The Met's dump is stale** (last pushed 2024-07-31). Cleveland's is current, AIC's is
  from Aug 2025. Approved objects must be re-verified against the live API at build time.
- **Europeana works without registration** via the shared `api2demo` key and is the richest
  Judaica source in v1: 3,221 records for `judaica`, **1,073** after
  `reusability=open&qf=TYPE:IMAGE&media=true`. Treat the demo key as development-only —
  unknown rate limit, could be withdrawn — and cache aggressively.
- **Europeana is multilingual; English-only queries make it look empty.** "seder plate" → 1
  hit, titled *Seder-Teller*. "oil lamp" → *Λυχνάρι*. Concept label sets must carry German,
  Dutch, Polish, and French terms. If a Europeana query returns near-zero, suspect the
  labels before concluding the holdings are thin.
- **NLI returns 403 without a registered key** — and so does the public RAMBI web page. NLI
  matters twice over: as a Judaica image source, and as the host of RAMBI, which is the
  highest-value unlock in the whole project (see Bridge spec).
- **The open scholarly graph does not cover this corpus.** Measured against Sperber on Rav
  Kahana: neither target work findable by title in OpenAlex or Crossref; OpenAlex's record
  for *Nautica Talmudica* is a book review with `referenced_works: 0`, `cited_by_count: 0`,
  `topics: []`. **There is no citation graph to traverse for pre-DOI Jewish studies.** Do
  not design anything that assumes one, and do not re-derive this — it is written up as
  findings 1–11 in the Bridge spec.
- **Keyless and working:** OpenAlex (email param), Crossref, Unpaywall (email param),
  OpenCitations, Getty SPARQL, Pleiades. **Key required:** Semantic Scholar (429 without),
  CORE (also timed out), NLI/RAMBI.
- **Getty SPARQL: use `luc:term`, never a FILTER over labels.** A `FILTER(LCASE(STR(?label))
  = "...")` across all of AAT returns Getty's own 499 timeout on common words like
  "candelabrum". `luc:term` hits their Lucene index and is fast. `getty.lookup` swallows
  transport errors and returns `[]` so one slow term cannot abort a spine check.
- **Every hand-written AAT id was wrong.** All eleven. Menorah pointed at a non-menorah,
  shofar at "horn weights", creation at "creation date description". They are now verified —
  do not hand-write an AAT id again; run `bridge/verify_spine.py`.
- **SQLite allows one writer.** Never run two `cli ingest` commands at once; the second
  dies with "database is locked". Ingest sources sequentially.
- **Contentless FTS5 tables (`content=''`) reject DELETE**, which breaks re-ingest. The
  `objects_fts` table is deliberately a regular FTS5 table. Don't "optimize" it back.
- **`python -m pipeline.cli` needs the package installed** (`pip install -e ./pipeline`).
  pytest works without it via `pythonpath` in pyproject.toml, so tests passing does not
  mean the CLI will run.
- **Rights are default-deny at ingest.** CC0 and Public Domain Mark only. Ambiguous rights
  are rejected, never flagged-and-shipped — this site republishes images publicly.
- **`open-museum-mcp` is a curation aid, never a build dependency.** It's a query-time
  agent tool; making the build depend on it puts a third party's uptime in the critical path.
- **Scope discipline:** this is a pet project optimized for delight, not completeness. v1 is
  12–15 concepts across 3 portions, highly polished. Resist expanding the spine.

## Session log

### 2026-07-24 — Design brainstorm and spec (Claude)

Brainstormed the concept from scratch in an empty directory; initialized the git repo.

**What happened:** Explored the idea space, then probed both APIs directly rather than
designing on assumptions. The first proposed architecture — joining Sefaria topics to museum
records via Wikidata IDs — was disproven by probe and discarded. The replacement joins
Sefaria's bilingual title variants to museum records filtered on facets, with human review.
Also established the "historical layers" framing: heterogeneous museum sources are a feature,
because one concept can hold an excavated artifact, a ritual object, and a photograph at once.

**Decisions:** public static site (Astro + Python/SQLite ingest, static JSON output);
curated spine with automated candidate expansion; depth-layer cards serving both museum-goers
and learners; bulk dumps for ingest with live-API verification at build; v1 scoped to 12–15
concepts across 3 portions.

**Verification status:** all eight findings in the spec were confirmed by live API calls
this session. **Nothing has been built or tested** — no pipeline, no site, no code at all.
Source-layer assignments in the spec (which museum serves which layer) are reasoned from
probe results for Met/Cleveland/AIC only; Europeana, NLI, DPLA, and Smithsonian coverage is
*assumed, not verified*.

**Do not redo:** the API probes listed under Gotchas, or the Wikidata join investigation.

**Next:** Sam reviews the spec, then write the implementation plan.

### 2026-07-24 — Europeana added to v1 (Claude)

Sam challenged the decision to defer NLI and Europeana past v1. That decision had rested on
an assumption rather than a measurement, so it got measured.

**Outcome:** Europeana moved into v1, NLI stayed in v2. Europeana needs no registration and
yields 1,073 openly-licensed Judaica images — more than the Met's whole Judaica
classification — and its native `reusability=open` filter maps onto the rights gate at
essentially no integration cost. NLI needs a registered key and serves the manuscript layer
v1 doesn't include.

**Landmine found:** Europeana is multilingual, and English-only queries undercount it
severely (see Gotchas). The concept schema gained a `labels_eu` field for continental terms.

**Verification status:** counts are from live API calls this session. The 1,073 records were
**counted, not inspected** — relevance and image quality are unverified. Per-concept English
queries returned thin numbers (hanukkah lamp 7, seder plate 1), which is believed to be the
multilingual undercount rather than genuine scarcity, but that belief is **untested**.

**Do not redo:** the Europeana filter-count probes or the NLI 403 check.

### 2026-07-24 — Implementation plan written (Claude)

Wrote `docs/superpowers/plans/2026-07-24-sefaria-museums-v1.md`: 15 TDD tasks from empty
repo to deployed site. Verified every endpoint the plan depends on before writing it, so
the URLs, field names, and CSV columns in it are real rather than remembered.

**New findings, now in Gotchas:** the Met CSV carries `Tags AAT URL` and
`Object Wikidata URL` columns — the semantic join exists on the *museum* side even though
Sefaria has none, so AAT matches are scored higher than any keyword match. Sefaria text
versions are CC-BY-NC (JPS English) and CC-BY-SA (Masoretic Hebrew), not CC0, which
constrains the site to non-commercial use and requires per-passage attribution.

**Defect caught in self-review, worth knowing about:** the Met dump has no image column,
so Met objects would have been rejected by the "no image" rule and the Judaica layer would
have silently produced zero candidates. The plan now hydrates Met images from the live API
*after* scoring, which doubles as the spec's required re-verification against the stale
dump.

**Deliberate deviation from the spec:** Cleveland and AIC are read through paginated APIs
rather than bulk dumps. Only the Met's dump path was verified; theirs were not, and the
HTTP cache makes crawling cheap enough that guessing at dump filenames wasn't worth it.

**Verification status:** the plan is **entirely unexecuted**. No code has been written and
no test has been run. Test counts stated in the plan's expected output are derived by
counting test functions, not by running pytest.

**Next:** execute the plan task by task.

### 2026-07-24 — Bridge layer spec (Claude)

Sam identified a real gap: the Atlas can only surface connections that are *visible*. A
connection that exists because a scholar argued it — his example: Sperber on Rav Kahana and
silver in Sasanian Persia — had no mechanism at all. He asked for the full academic
discovery pipeline. Claude recommended against building it as v1, Sam chose it anyway, and
it is being built.

**What was measured first** (against Sam's own example, so the test was fair): the open
scholarly graph does not cover this corpus. Details are findings 1–11 in the Bridge spec;
the headline is that neither Sperber work is findable by title, and there is no citation
graph for pre-DOI Jewish studies.

**How the design responds:** the human-seeded path (Path A) is load-bearing and always
works — it needs Sam to *know* a paper exists, not for an API to find it. Automated
prospecting (Path B) is opportunistic and instrumented with coverage reporting, so its
value is measured rather than assumed. The spec explicitly says to delete Path B if the
promotion rate is near zero.

**The genuinely valuable component turned out to be the one nobody asked for:** concept
normalization via Getty AAT/TGN, Pleiades, and Wikidata — all keyless and working. It turns
a prose assertion into museum-queryable facets (culture, date range, medium, place), which
upgrades museum querying from label matching to faceted search *whether or not any
scholarship is ever auto-discovered*. Build it first.

**Consequence for the Atlas:** `link_type` and citation must be captured during review, so
the Atlas plan needs updating before execution — retrofitting means re-curating every
approved pairing. Not yet done.

**Verification status:** all eleven findings are from live API calls this session. **No
Bridge code exists and no Bridge plan is written.** The claim schema, the link-type
taxonomy, and the coverage-reporting design are all **untested proposals**.

**Do not redo:** the OpenAlex/Crossref/Semantic Scholar/CORE/Unpaywall/OpenCitations/Getty/
Pleiades probes, or the Sperber coverage test.

### 2026-07-26 — Atlas built and ingested (Claude, unattended)

Sam asked for the Atlas plan updated with provenance, the Bridge plan written, and then to
keep going on judgment while he was out.

**Plans:** the Atlas plan now captures `link_type` and citation during review (three keys
on the review page instead of a yes/no), and the build raises `UnsupportedClaimError` rather
than rendering a `direct`/`contextual` pairing with no citation. `bridges.json` was replaced
by the Bridge's `claims.json` contract, so the two subsystems now meet at one file. The
Bridge plan is nine TDD tasks, normalization layer first.

**Built and tested (137 tests passing):** the whole Atlas pipeline — object model, SQLite
with FTS5, rights gate, adapters for Met/Cleveland/AIC/Europeana, Sefaria client, concept
spine, candidate scoring, build step — plus the review page, the Astro site, and the
Bridge's vocabulary, normalization, facet-search, and claim-store modules.

**Ingested for real:** Met 104,545 objects (317 MB dump), Cleveland 41,432, AIC running.

**Landmines found while building, all now in Gotchas:** contentless FTS5 rejects DELETE
(caught by a test on the second commit); concurrent ingests deadlock SQLite; Getty's
FILTER query 499s and needs `luc:term`; and **every one of the eleven hand-written AAT ids
was wrong**, which is exactly why the verifier was worth writing.

**Deviation from the plans:** `start_year`/`end_year` were added to the object model up
front rather than in Bridge Task 5, to avoid a schema migration mid-build. Cleveland and
AIC get date parsing the Atlas plan didn't specify, because faceted search needs it.

**Verification status:** 137 tests pass — real, run, and green. The **curation pass has not
been done**, so the site currently builds with zero approved pairings. Nothing about the
quality of the actual pairings has been verified by anyone, because that is Sam's call, not
Claude's: approving a pairing is a decision to publish someone's image on a public site.

**Not done, deliberately:** no deployment anywhere, no API keys requested.

### 2026-07-26 — Ingest, curation, and a working site (Claude, unattended)

Ran the pipeline for real and got the site rendering end to end.

**Ingested:** 156,941 objects. Met 104,545 (317 MB dump), Cleveland 41,432, AIC 10,964.
215 candidates generated across all 12 concepts.

**Two bugs only a real run could expose, both fixed with tests:**
- **Sefaria refs need underscores, not dots.** `"Mishnah Shabbat 2:1"` was being sent as
  `Mishnah.Shabbat.2:1`, which 404s. Dots separate depth levels; underscores separate
  words. `sefaria._url_ref` handles it now.
- **`strip_html` unwrapped footnotes instead of removing them**, splicing the editor's note
  into the middle of the verse — the rendered Hebrew read
  `מִקְשָׁ֞ה תֵּעָשֶׂ֤ה * (בספרי ספרד…`. Footnotes are now removed with their contents.

**A scoring flaw worth remembering:** generic labels stack and drown specific ones. `shofar`
carried the label "horn", so Baroque urns with "ram's horn handles" scored 6 while an
inscribed shofar from the Rijksmuseum scored 3. Dropping "horn" cut shofar's candidates from
20 to 7 and put four actual shofars on top. **Prefer specific labels; a generic one is worse
than none.**

**On candidate quality, honestly:** roughly a third of what the pipeline proposes is good,
and the failures are funny rather than subtle. `lulav-etrog` matched a Danish cargo ship
named *Etrog*, three times. This is the review gate working as designed, not a defect.

**Verified by looking, not asserting:** the site renders at desktop and 375px with no
horizontal overflow and no console errors; Hebrew is RTL in Frank Ruhl Libre; each passage
shows its version and license; `/parashah/` correctly shows its empty state, because the
current portion is Eikev and the atlas covers three portions out of fifty-four.

**⚠️ The curation is provisional and Claude's, not Sam's.** Ten pairings were selected by
script — the review page was built but never actually used. Every one is marked `parallel`,
which claims nothing scholarly, and the assertions are Claude's prose. **Redo this pass**
via `review/index.html`; `data/candidates.json` has all 215.

**Also unverified:** `data/claim_store.json` contains the Sperber claim entered from Sam's
recollection in conversation, not from the article. Its `notes` field says so. Do not
publish it until Sam checks the citation and the assertion against the actual text.
