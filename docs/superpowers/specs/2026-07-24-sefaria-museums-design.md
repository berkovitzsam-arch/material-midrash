# Sefaria × Museums — Design

**Date:** 2026-07-24
**Status:** Approved design, pending implementation plan

## What this is

A public, visual website that pairs Jewish texts with museum objects. Two views onto
one dataset:

- **The Atlas** — browse concepts (oil lamp, shofar, Torah crown, mikveh). Each concept
  gathers its source texts and the real objects that embody it, drawn from several
  historical layers at once.
- **The Parashah Gallery** — the same index filtered to the current Torah portion,
  rebuilt weekly.

The Atlas is the linkage layer; the Gallery is a query against it. There is one pipeline,
not two.

**Goal is delight, not completeness.** This is a personal project optimized for being
worth showing someone. A polished vertical slice beats a comprehensive database dump.

## The core insight

A single concept holds objects from *different layers of history*: the excavated
artifact, the ritual object, the photograph of it in use, the painting that interprets it.
"Oil lamp" is a Roman-era lamp from Cleveland, the Mishnah arguing about Shabbat wicks,
and a 19th-century synagogue lamp from Europeana — on one screen.

That stacking is the reason to use heterogeneous museum sources rather than a federated
search across interchangeable ones.

## Findings that shaped this design

These were verified by direct API probes on 2026-07-24, not assumed.

1. **Sefaria topics carry no Wikidata IDs.** `alt_ids` holds only internal `_temp_id` and
   `_old_slug` values. A clean semantic-web join between Sefaria and museum records does
   not exist. This invalidated the first proposed architecture.
2. **Sefaria topics do carry rich bilingual title variants.** `menorah` yields Chanukkiah /
   חנוכיה / Menora / Chanukah Menorah / Candelabras. This is the query-expansion source
   that replaces the missing Wikidata join.
3. **The Met's search API is too noisy to build on.** `q=menorah` and `q=Judaica` both
   return exactly 129 results; the top hits for "menorah" include an Egyptian Book of the
   Dead and a Mexican skeleton print. Only 1 of the first 6 "Judaica" results is actually
   classified Judaica.
4. **Met objects do carry reliable facets** — `classification: "Judaica"`, `culture`,
   `department`, `medium`, `isPublicDomain`. Facets are the join; keywords are only a
   candidate generator.
5. **Cleveland has zero Judaica** (`q=judaica` → 0 results) but excellent biblical-world
   material. It serves a different layer, not the same one.
6. **AIC relevance-ranks its entire corpus** on every query — `pagination.total` was
   132,018 for `q=torah`. Results must be score-thresholded. Its top hit was Chagall's
   *White Crucifixion*, which is exactly the kind of pairing this project wants.
7. **Sefaria topics link to the National Library of Israel** via `properties.heNliLink` /
   `enNliLink` — a lead toward the richest Hebrew-source holdings.
8. **Bulk dumps exist and are the right ingestion path.** `MetObjects.csv` is a Git LFS
   pointer to a 317 MB file; Cleveland and AIC both publish maintained dumps.
9. **Europeana needs no registration and is the strongest Judaica source available.** The
   `api2demo` key works; `query=judaica` returns 3,221 records, and **1,073** survive
   `reusability=open` + `TYPE:IMAGE` + `media=true` — more openly-reusable Judaica imagery
   than the Met's entire Judaica classification. Its native `reusability=open` parameter
   maps directly onto the rights gate.
10. **Europeana is multilingual and English-only queries badly undercount it.** "seder
    plate" returned 1 result, titled *Seder-Teller*; "oil lamp" surfaced *Λυχνάρι*. Label
    sets need German, Dutch, Polish, and French terms alongside English and Hebrew.
11. **NLI requires a registered key** — `api.nli.org.il` returns 403 without one.

## Architecture

### Ingest bulk dumps, not live APIs

Museum APIs are rate-limited, slow, and (at the Met) too noisy for reliable querying. The
pipeline ingests published open-access dumps into local SQLite, normalized to a common
object schema:

```
id · museum · title · date · culture · classification · medium
license · image_url · object_page_url
```

Live APIs are used for exactly one thing: re-verifying approved objects and resolving
current IIIF image URLs at build time.

### Four stages

1. **Ingest** — museum dumps → SQLite. Sefaria data pulled per-concept via its API
   (no key required) and cached alongside.
2. **Candidate generation** — for each concept, expand its label set into queries, match
   against the object table *with facet filters applied*, score, and emit `candidates.json`.
3. **Review** — a human approves or rejects each candidate. Nothing renders unapproved.
4. **Build** — approved pairings compile to static JSON that the site reads.

### The concept spine

`concepts.json`, version-controlled, one row per concept:

```
slug            oil-lamp
labels_en       oil lamp, lamp, ner
labels_he       נר, מנורה
labels_eu       Öllampe, olielamp, lampka oliwna, lampe à huile, λυχνάρι
sefaria_topics  [oil-lamp, shabbat-candles]
aat             300037588
layers          [biblical-world, ritual-object]
portions        [Terumah, Tetzaveh, Emor]
```

`labels_*` is a query set, not a display name — finding 4 is why. `labels_eu` carries the
continental-European terms Europeana actually indexes under, per finding 10; without it
Europeana looks empty when it isn't. `portions` is what makes the Gallery a filter rather
than a second pipeline.

Concepts are seeded from Sefaria's topic list (filtered to concrete topics with meaningful
`numSources`), proposed in batches, and accepted or cut by hand. The spine is built
**portion by portion**, not alphabetically, so the Gallery ships for one portion before the
Atlas is near complete.

### The review page

A single local HTML file, opened from the filesystem, never deployed. Reads
`candidates.json`, shows the object image beside the concept and matched source text,
takes `y` / `n` / `?` on the keyboard, writes `approvals.json`.

This exists because the matching is noisy (finding 3) and hand-editing flags across
hundreds of candidate pairs is the step where the project would quietly die.

### Rights handling

**Strict default-deny at ingest.** Only CC0 and Public Domain Mark pass; ambiguous or
missing rights are rejected, not flagged. Pattern borrowed from `open-museum-mcp`.

The Met's dump was last pushed 2024-07-31 and is two years stale, so approved objects are
**re-verified against the live API at build time**. If an object vanished or its rights
changed, the build drops it and reports it rather than shipping a bad image.

## Sources

Chosen by which layer they serve, not by API quality.

| Layer | Sources |
|---|---|
| Biblical-world material culture | Cleveland, Met (ANE / Egyptian / Greek & Roman), Getty |
| Jewish ritual objects | Met (`classification: Judaica`), Europeana, NLI |
| Jewish life & history | DPLA, Smithsonian |
| Manuscripts | NLI, Europeana, IIIF libraries; joins to Sefaria's own manuscripts endpoint |
| Jewish-subject fine art | AIC, NGA, Rijksmuseum, Harvard |

**Build order:** Met + Cleveland + AIC + **Europeana** in v1. The first three need no keys
and ship as bulk dumps; Europeana needs no registration (`api2demo`) and is queried live
with caching rather than dumped. Together they cover the biblical-world, ritual-object, and
fine-art layers.

Then Smithsonian and DPLA once keys are obtained. **NLI last** — it requires a registered
key (finding 11) and its depth is in manuscripts and printed books, a layer v1 does not
include: real cost, deferred payoff.

**Europeana caveats.** `api2demo` is a shared demo key of unknown rate limit that could be
throttled or withdrawn; Sam should register a free key of his own before the site depends on
it, and the pipeline must cache aggressively so a rebuild is not hundreds of live calls.
Query construction must be multilingual per finding 10.

**Deferred:** Rijksmuseum, Harvard, NGA, Walters. Modest volume against real integration
cost. Walters returned HTTP 301 and needs a health check before anyone relies on it.

**Getty** earns inclusion for **AAT** — a controlled vocabulary giving concepts stable term
IDs — not for its objects. It is the nearest available substitute for the Wikidata join
that finding 1 ruled out.

**`open-museum-mcp` is a curation aid, not a build dependency.** It is a query-time agent
tool; this is a build-time pipeline, and depending on it would put a third party's uptime
between us and every rebuild. Used interactively to hunt candidates while filling the spine.

## The site

**The card is the unit.** Image-forward, one-line hook visible by default, expanding into
Hebrew + English source text and full object provenance with a link back to the museum.
Depth layers serve both audiences: a museum-goer reads the hook, a learner opens the source.

**Stack:** Astro + a Python ingest step writing SQLite, compiled to static JSON at build.
Deployed free to Netlify or GitHub Pages. The Gallery rebuilds weekly via a scheduled
GitHub Action.

**Typography is not a detail.** Hebrew gets a real serif (Frank Ruhl Libre or similar),
properly set RTL. Default sans-serif Hebrew would undercut the museum-quality feel the
whole project depends on.

## Scope for v1

**12–15 concepts across 3 portions, finished to high polish.** Every pairing curated, every
bridge line written, the design actually good.

Explicitly *not* in v1: the full 150-concept spine, full-text search, filtering across the
whole atlas, user accounts, any museum source beyond Met / Cleveland / AIC / Europeana.

The spine scales later if the project still holds interest. If it doesn't, v1 is still worth
having on its own.

## Bridge text

Drafted per approved pairing, edited by hand. Stored on the **pairing**, not the concept —
the same object says something different beside a different passage.

## Open questions

- DPLA, Smithsonian, and NLI API keys must be requested by Sam directly (tied to his
  identity); none is needed for v1. A personal Europeana key is wanted before launch but
  `api2demo` unblocks development now.
- Walters API health unverified (HTTP 301).
- The 1,073 openly-licensed Europeana Judaica records were counted, not inspected. Relevance
  and image quality are unverified; the review page is what catches this.
