# The Bridge Layer — Design

**Date:** 2026-07-24
**Status:** Approved direction, spec pending Sam's review
**Relationship to the Atlas:** a separate subsystem. The Atlas
([2026-07-24-sefaria-museums-design.md](2026-07-24-sefaria-museums-design.md)) renders
pairings; the Bridge produces them with evidence attached. They meet at one data contract
(§ Output contract).

## The problem this solves

The Atlas joins texts to objects by label matching plus human taste. That works when the
connection is visible — a menorah looks like a menorah. It does nothing for the connections
that are worth having: the ones that exist because a scholar argued them.

Bava Kamma 117a beside a Sasanian silver vessel is not a resemblance. It is a claim, and it
belongs to Daniel Sperber. Without a way to carry that, the site can only ever show the
obvious.

**What this builds:** an evidence chain.

```
Sefaria passage → scholarly claim → normalized concepts → museum objects
```

Every link in that chain is typed and attributable, and the site shows the chain rather than
asserting the conclusion.

## What the research actually found

These were measured on 2026-07-24 against the live APIs, using Sam's own example — Sperber
on Rav Kahana and silver in Sasanian Persia. **The findings are unfavorable and the design
is built around them, not in spite of them.**

1. **Neither Sperber piece is findable by title.** OpenAlex returns 209 results for "Silver
   as a Status-Symbol in Sasanian Persia" and none are his. Crossref returns 872,350 for a
   bibliographic query, with unrelated modern works on top.
2. **OpenAlex does index Sperber** — 225 works by author-name filter, including *Nautica
   Talmudica*, *Social Legislation in Jerusalem*, *The Jewish Life Cycle*. Coverage is
   partial, not absent: monographs and journal articles yes, pre-DOI edited-volume chapters
   no.
3. **Author disambiguation is a real problem.** The same filter returns a 1966 gamma-ray
   physics paper by a different Sperber.
4. **There is no citation graph for this corpus.** OpenAlex's record for *Nautica Talmudica*
   has `referenced_works: 0` and `cited_by_count: 0` — and is a *review* of the book rather
   than the book. Citation-trail traversal has nothing to traverse here.
5. **OpenAlex topic classification is useless for this material.** `topics: []`, with
   concepts like "History", "Humanities", and "Rothschild".
6. **RAMBI is unreachable.** `api.nli.org.il` returns 403 without a key, and
   `nli.org.il/en/discover/rambi` returns 403 even as a public web page. The one index built
   for exactly this problem is the one we cannot currently use.
7. **Semantic Scholar rate-limits anonymous access** (HTTP 429); a free key raises it.
8. **CORE requires a key and timed out** on an anonymous request.
9. **Unpaywall works with no key** (email parameter only) and correctly resolved a DOI to an
   open-access location.
10. **OpenCitations works with no key** (HTTP 200) — but see finding 4 for how much it will
    have to say about this corpus.
11. **Getty SPARQL and Pleiades both work with no key.** Pleiades resolved Dura-Europos with
    structured place types.

**The conclusion that shapes everything below:** the open scholarly graph covers modern,
DOI-bearing, English-language work well, and covers pre-1990 edited volumes, festschrifts,
and Hebrew-language publication — a large share of interesting Jewish material-culture
scholarship — poorly or not at all. Automated discovery cannot be the load-bearing path. It
is built here as an opportunistic supplement whose real contribution is *measured*.

## Architecture

### The Claim is the unit

Everything is organized around a claim, not a paper and not an object:

```
claim_id        sperber-rav-kahana-silver
passage_refs    ["Bava Kamma 117a"]
assertion       "Rav Kahana's flight is read against Sasanian court culture,
                 where silver vessels marked status."
citation        {authors, title, container, year, doi, url, source}
concepts        [{scheme: "aat", id: "300010900", label: "silver"},
                 {scheme: "pleiades", id: "893951", label: "Ctesiphon"},
                 {scheme: "period", id: "sasanian", start: 224, end: 651}]
link_type       direct | contextual | parallel
provenance      manual | resolved | prospected
notes           free text, including what the scholar did NOT claim
```

`assertion` is deliberately free text written by a human. No API produces it, and
pretending otherwise is how this project would start manufacturing scholarship.

### Two paths in

**Path A — seeded (primary, always works).** A human supplies passage + citation +
assertion. The system then does the parts machines are good at: resolve the citation, find
an open-access copy, normalize the concepts, query the museums. **This path does not
require finding Sperber's paper at all** — it requires Sam knowing it exists. Given findings
1–6, this is the path that carries the project.

**Path B — prospected (opportunistic).** Given a passage, extract entities, query the
scholarly APIs, rank what comes back, and present it to a human for promotion into a claim.
Nothing from this path is ever published unreviewed. It will produce good results for
modern scholarship and little for the rest; § Coverage reporting exists to make that
visible rather than assumed.

### The concept normalization layer

This is where the bridge is actually crossed, and it is the most valuable component — it
turns a prose assertion into museum-queryable facets:

| Scheme | Use | Access |
|---|---|---|
| Getty AAT | object types, materials — "silver", "vessel", "plate" | SPARQL, keyless |
| Getty TGN | modern/historical place names | SPARQL, keyless |
| Pleiades | ancient places — Ctesiphon, Mesopotamia | JSON, keyless |
| Wikidata | crosswalk between all of the above | SPARQL, keyless |
| Period table | hand-written: Sasanian = 224–651 CE, etc. | local JSON |

"Silver vessels marked status in Sasanian Persia" becomes:

```
medium   ≈ AAT silver
culture  ≈ Sasanian
date     224–651 CE
place    ≈ Pleiades Ctesiphon / Mesopotamia
type     ≈ AAT vessel, plate, bowl
```

### Faceted museum query

The Atlas queries museums by *label*. The Bridge queries by *facet* — culture, date range,
medium, place — which is both more precise and the only way a claim like Sperber's can reach
objects whose titles never mention Rav Kahana. The Met's `culture` and `Object Begin/End
Date` columns and Europeana's structured fields both support this.

This is a genuine capability upgrade over v1, independent of whether any scholarship is ever
auto-discovered.

### Claim extraction from full text

Where Unpaywall finds an open-access PDF, the text is fetched and an LLM locates the
sentence that makes the bridge, returning it as a quotation with its location. Strictly
bounded: on demand only, cached permanently, never in a batch loop, and the extracted
sentence is presented as a *proposal* for a human to accept into `assertion`.

Given finding 9 and the general non-availability of this corpus, expect this to fire rarely.
It is built because when it does fire it is exactly the thing that was wanted.

## Link types

The distinction the whole design rests on. The system does not rate its own confidence; a
human asserts the link and the label states what backs it.

- **Direct** — a named scholar discusses this text *and* this object or object group.
- **Contextual** — a named scholar connects this text to this object *type*, material, or
  practice; the specific object is our selection, matching their criteria.
- **Parallel** — no scholarly claim. The object matches period, place, and material, offered
  as a visual parallel and labeled as such.

The Atlas's existing menorah-style pairings are **parallel**, and labeling them honestly is
part of the point.

## Coverage reporting

Every prospecting run appends to `data/coverage.jsonl`: passage, entities extracted, how
many candidates each API returned, how many a human promoted. After fifty passages this
answers empirically whether Path B earns its complexity. **If promotion rate is near zero,
Path B should be deleted rather than defended.** Findings 1–6 predict it will be low; this
is how we find out rather than argue.

## Output contract

The Bridge's only output to the Atlas, written to `data/claims.json`:

```json
{
  "pairing_id": "sperber-rav-kahana-silver::met:1234",
  "link_type": "contextual",
  "assertion": "Silver vessels marked status in Sasanian court culture.",
  "citation_display": "Daniel Sperber, \"Silver as a Status-Symbol in Sasanian Persia,\" Persica 5 (1970-71): 103-105.",
  "citation_url": "",
  "passage_refs": ["Bava Kamma 117a"]
}
```

The Atlas's `bridges.json` is superseded by this: `link_type` and `citation_display` become
card fields, rendered as a footnote beneath the pairing. **This is why the provenance fields
go into the Atlas now rather than later** — retrofitting them means re-curating every
approved pairing.

## Sources and their assigned roles

| Source | Role | Access |
|---|---|---|
| OpenAlex | primary scholarly search, author/work resolution | keyless (email param) |
| Crossref | DOI resolution, deduplication | keyless |
| Unpaywall | locate legal open-access full text | keyless (email param) |
| OpenCitations | citation traversal where edges exist | keyless |
| Semantic Scholar | secondary search | free key, 429 without |
| CORE | full-text search | key required |
| RAMBI / NLI | **the highest-value source, currently unreachable** | key required, 403 |
| Getty AAT/TGN | object and place vocabulary | SPARQL, keyless |
| Pleiades | ancient places | keyless |
| Wikidata | crosswalk | keyless |

**Build order:** normalization layer first (keyless, immediately useful, upgrades museum
querying on its own), then Path A, then Path B, then full-text extraction.

RAMBI is the single highest-leverage unlock in this project. If Sam obtains an NLI key and
RAMBI proves queryable, findings 1–6 should be re-tested before concluding anything about
Path B's value — RAMBI is curated by humans for exactly this corpus and may succeed where
the DOI-based graph fails.

## Explicitly not in scope

- Automatically publishing any pairing without human promotion.
- Generating an `assertion` from an LLM's own knowledge rather than from a located text.
- Reconstructing a scholar's argument from an abstract.
- Treating a period/place/material match as evidence of a scholarly claim — that is what the
  `parallel` label is for.

## Open questions

- Whether RAMBI is queryable with a key (Sam must request one).
- Whether Semantic Scholar's free key materially improves coverage over OpenAlex for this
  corpus — testable in an afternoon once a key exists.
- What the LLM cost ceiling per extraction run should be; this is a pet project and the
  budget should be stated, not discovered.
