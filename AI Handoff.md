# AI Handoff — Sefaria × Museums

## Read this first

This project builds a public, visual website pairing Jewish texts (via Sefaria's API) with
museum objects (via open-access collections) — an **Atlas** of concepts and a weekly
**Parashah Gallery**, both views onto one dataset. The authoritative document is
[`docs/superpowers/specs/2026-07-24-sefaria-museums-design.md`](docs/superpowers/specs/2026-07-24-sefaria-museums-design.md);
read it before proposing anything.

**Working agreement:** Sam works with multiple AI agents. Any agent touching this project
reads Current state and Gotchas before acting, updates both *in place* when they change,
and appends a dated, author-tagged Session log entry describing what changed, what was
verified versus assumed, and what the next agent should not redo. Durable knowledge goes
here, not into any single agent's private memory.

## Current state

| Component | Status |
|---|---|
| Design spec | Written and approved in conversation, awaiting Sam's read-through |
| Implementation plan | Not started |
| Ingest pipeline | Not started |
| Concept spine (`concepts.json`) | Not started |
| Review page | Not started |
| Site (Astro) | Not started |

**Nothing is built yet.** The repo contains the spec and this file.

**Pending Sam actions:**
- Review the spec.
- Not needed for v1, but eventually: request a DPLA key
  (`curl -XPOST "https://api.dp.la/v2/api_key/<email>"`) and a Smithsonian
  api.data.gov key. Both are tied to his identity; agents must not request them.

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
