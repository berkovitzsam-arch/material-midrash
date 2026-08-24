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

## Start here (next agent)

Read Gotchas before touching anything — several were paid for in wasted runs. Then:

1. **The editorial decision has been made** (2026-08-23, by Claude under Sam's explicit
   delegation of that session): **13 of the 20 shortlisted leads are APPROVED** (5
   `contextual`, 8 `parallel`), 7 retained as research questions, 2 holds unchanged. The
   decision record is `docs/decisions/2026-08-23-bavli-editorial-decisions.md`; the machine
   record is the `editorial_decision` field on each decision in
   `data/worlds/babylonian-talmud-review.json`. Do not re-litigate it without new evidence;
   do not duplicate the approval list anywhere else.
2. **Approved world pairings now have a publication path**: `pipeline world-build` compiles
   them (rights gate first, citation gate for contextual) into
   `site/src/data/world-pairings.json`, rendered as an "Approved pairings" section on the
   Bavli world page. Six approved Geniza documentary pairings also compile into
   `site/src/data/documentary-pairings.json` and lead the Rambam page. **Nothing is public
   until deployment**, which is currently blocked only on reauthenticating GitHub and
   creating the intended repository.
3. **The binding constraint remains the object side.** §7 of
   `data/worlds/babylonian-talmud-review-report.md` lists ten acquisition targets. New
   discovery runs against the same collection cannot produce better results.
4. **Archive before overwriting anything in `data/worlds/`; none of it is in git.**
   A previous agent destroyed the v1 review JSON this way.

Run tests with `.venv/bin/python -m pytest pipeline` from the repo root (414 passing).
The CLI additionally needs the package installed (`pip install -e ./pipeline` — done in
`.venv`). The system Python on this machine has neither `pytest` nor `requests` — use the
venv.

## Current state

| Component | Status |
|---|---|
| Atlas spec | Written and approved |
| Atlas plan | Written: `docs/superpowers/plans/2026-07-24-sefaria-museums-v1.md`, 15 tasks |
| Bridge spec | Written, pending Sam's review |
| Bridge plan | Written: `docs/superpowers/plans/2026-07-24-bridge-layer.md`, 9 tasks |
| Atlas pipeline | **Built and tested**, 414 repository-wide pipeline tests passing |
| Museum ingest | Local DB currently **156,074 objects** — Met 104,545 · Cleveland 40,565 · AIC 10,964. This differs from the 156,941 recorded after the original ingest; cause uninvestigated. A British Museum CSV-export adapter is built but no real British Museum export has been ingested yet. |
| Concept spine | 12 concepts, all AAT ids verified against live Getty |
| Candidates | 215 generated across all 12 concepts |
| Review page | Built, **not used** — the provisional pass was scripted, not reviewed |
| Material Midrash site | **World-led research museum, 67 static routes.** The Bavli page leads with 13 approved pairings (5 contextual, 8 parallel) and keeps the remaining notebook questions explicitly unapproved. The Rambam page leads with **6 approved documentary pairings**, then clearly separates its unapproved research notebook. Meiri remains a prospectus. The earlier six object studies remain secondary; approved Bavli pairings also have first-class Object and Text records. |
| World-first discovery | **v8 closed, 2026-08-24.** Current Bavli queue: **430/430 adjudicated — 21 shortlisted · 2 held · 407 rejected**. All 22 prior non-reject decisions survived the carry-forward with identical ids, and all 13 approvals were byte-identical. Do not rerun discovery until genuinely new dated objects land; the carry-forward proof is load-bearing. |
| World inventory | **1050 records → 1042 catalog groups** (was 724 → 716) after the Met date repair. 225 Bavli-region, 477 Iranian plateau, 172 ambiguous, 160 unknown. Includes the **four Met incantation bowls** the date bug had hidden. Archived: `-inventory-v1-archived.json`, `-inventory-report-v1-archived.md`. **2026-08-23: sub-family refinement added** (`world_inventory.classify_subfamily`, table-driven) — 253 of 1042 groups now carry a `sub_family` (jewelry→ring/earring/bracelet/…, architecture→brick/window/pipe/stucco-relief/…); parent families and all place data byte-identical to before (verified by full diff against `-inventory-v2-pre-subfamily-archived.*`). Offline regen caveat below. |
| Rambam world | **Census, discovery, and review complete for the current collection.** Inventory: 473 records → 449 catalog groups, 445 image-ready, all public-domain; 99 groups gained the conservative `culture_derived_place` tier. Discovery produced **321 candidates, all adjudicated — 5 shortlisted · 1 held · 315 rejected**. No object–passage pairing is approved yet, but **6 separately approved documentary pairings** are live in the build and lead the page. |
| Image-rights policy | **Tiered and build-enforced.** Public-domain, attribution, noncommercial, and research-only are distinct. The default site build is explicitly noncommercial; attributed images require a credit line and museum record URL; stricter commercial or public-domain-only builds reject incompatible approved images. British Museum image records use CC BY-NC-SA 4.0 + `© The Trustees of the British Museum`. |
| Bavli review | **COMPLETE for v8: 430/430 adjudicated — 21 shortlisted · 2 held · 407 rejected.** The 2026-08-23 editorial decision approves 13 (5 contextual, 8 parallel); the defense pass recommended zero revocations and corrected two citations. Decisions live per-entry in the review JSON and are narrated in `docs/decisions/2026-08-23-bavli-editorial-decisions.md`. |
| Corpus-side lexical inventory | **Built and measured.** 122 candidate Bavli terms searched across 11 families with the pipeline's own exact-search method, then classified by reading matched forms in context: 37 strong · 31 usable · 8 review-only · 3 relocate · 12 weak · 15 homograph rejects · 16 zero. A second run added 32 more terms (145 total) and **corrected two published findings** — games and images-sculpture were both reported empty and both have terms. Joined per-family to the object inventory. Outputs: `data/worlds/babylonian-talmud-lexical-inventory.json` and `-lexical-inventory-report.md`. **The measured lexemes are now wired into the world config and the discovery run.** |
| Social preview | Bespoke `site/public/og.png` generated and wired into metadata; set `SITE_URL` during deployment for absolute canonical/social URLs. |
| Concept curation | **Reviewed 2026-08-23.** All 10 earlier concept pairings were rechecked and retained as honest `parallel` object studies; see `docs/decisions/2026-08-23-concept-pairing-review.md`. |
| Bridge layer | Vocabulary, normalization, facet search, claim store, Path A CLI built |
| Bridge Path B | **Built and tested 2026-08-23**: OpenAlex client, OpenAlex→Unpaywall OA resolution (returns `None` for pre-DOI works by design), gazetteer-vs-text entity prospecting (always emits `promoted: False` — promotion is human-only), append-only JSONL coverage log with an honest `verdict()` that recommends deleting Path B at ≥50 runs with <2% promotion rate. CLI: `bridge prospect --ref` / `bridge report`. First real smoke run: 5 candidates for Bava Kamma 117a, all irrelevant — **0% promotion recorded honestly**. Gazetteer is a module constant in `prospect.py`, not `data/gazetteer.json`. |
| Deployment | **LIVE on GitHub Pages:** `https://berkovitzsam-arch.github.io/material-midrash/` from public repo `berkovitzsam-arch/material-midrash`. First production run succeeded after Pages was explicitly enabled through the GitHub API. Live verification: HTTPS 200, correct canonical/base path and navigation, six Rambam documentary cards ahead of the explicitly unapproved notebook. Pre-launch verification remains: 414 tests; npm audit 0; root/subpath builds 67 pages; 1,123 internal references with 0 broken/unprefixed targets. Official Actions majors were updated after GitHub flagged their old embedded Node 20 runtimes; the follow-up build and Pages deploy both passed cleanly. |

**Known-stale items: both fixed 2026-08-02 (Claude).** The review ledger now labels its 108 as the
*first* queue, states the current queue's size/families/objects/Bavli-region count beside it as
explicitly unreviewed, and renders `review.revisionNote`. All of it is derived from the artifacts at
build time via `bavli-research.js` (`research.currentQueue`) — no count is typed into a component.

**Pending Sam actions:**
- **Request PDFs of Shaked 1994 ("Items of Dress… Iranian Loanwords in Jewish Babylonian
  Aramaic," *Irano-Judaica* III, pp. 106–115) and Gignoux & Gyselen 1989** — these are now
  the top scholarly asks: five leads rest on Middle Persian words (kamar, zarda, sanvarta,
  puzmekei verified nowhere open-access; gushpanka IS now verified by Ehsani-Chombeli 2025),
  and the ring-seal lead's gendered-split counterpoint wants its proper source.
- **Ask the Met which axis the single dimension on 32.150.231 (Goblet) refers to**, and ask
  Cleveland to resolve the date contradiction on 1954.593. Two research questions stay
  unpublished partly on these.
- **Ask the Met about 32.150.15 (Glazed brick):** its old primary image 404s, the object API
  currently returns null fields (degraded, verified 2026-08-23), and a candidate replacement
  (`DP-45647-001.jpg`) returns 200 but its provenance as this record's primary image is
  unconfirmed. Do not hand-patch the inventory until confirmed.
- Verify the Sperber citation and assertion against the article before attaching or
  publishing that Bridge claim.
- Register a personal Europeana API key before launch (development is unblocked by the
  shared `api2demo` key, but don't ship depending on it).
- Download a bounded British Museum collection-results CSV for the Sasanian term and preserve
  exported object/image URL columns before running `ingest --source british-museum --input ...`.
- **Request an NLI API key** — unlocks RAMBI, the only index curated for pre-DOI Jewish studies.
- Request a free Semantic Scholar key (raises the anonymous 429 limit).
- Not needed for v1, but eventually: DPLA key and Smithsonian api.data.gov key. All are tied
  to his identity; **agents must not request them.**

**Open decisions:** choose a deployment target while Sites remains disabled; decide when
Sam is ready to replace the provisional curation; decide which newly exposed inventory
families should receive corpus lexemes first. None blocks local development.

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
- **Rights are tiered and default-deny, not one boolean.** CC0/Public Domain Mark work in every
  build; CC BY/BY-SA require credit; CC BY-NC/BY-NC-SA require credit and a declared
  `noncommercial` build. Unknown statements are research-only. The Python build and the static
  site both reject incompatible approved images; do not bypass the credit or build-mode checks.
- **The British Museum collection endpoints are private implementation details, not a dependable
  public API.** Verified 2026-08-02: its site JavaScript calls `/api/_searchterm`, `/api/_object`,
  `/api/_image`, and `/api/_download`, but ordinary read-only requests return 403 at the edge.
  Use `pipeline.sources.british_museum` against a museum-generated CSV/normalized manifest; do
  not add HTML scraping, browser-session cookies, or those private endpoints as a build dependency.
- **The Material Midrash redesign is not a new curation pass.** It renders only the ten
  already-approved pairings, but those approvals and their assertions are still Claude's
  provisional work. A better interface does not make them publication-ready.
- **The generated social card is campaign art, not a museum record.** `site/public/og.png`
  contains an AI-generated lamp and atmospheric manuscript layer. Never present it as an
  artifact from the curated collection.
- **Deployed builds need `SITE_URL`.** Without it the static build intentionally omits
  canonical URLs and uses a root-relative social-image path rather than writing localhost
  into metadata.
- **The site build now requires Node 22.12 or newer.** Astro 7 dropped Node 20; both GitHub
  workflows are pinned to `22.12.0`. Do not downgrade Astro to 4.x: the 2026-08-24 launch
  audit found six published advisories in that dependency tree, including five high-severity.
- **GitHub Pages first-run enablement can fail from Actions.** The initial deploy token could
  not create the Pages site (`Resource not accessible by integration`); enabling Pages once
  through the authenticated GitHub API fixed it, and the rerun deployed successfully. `gh`
  authentication is now restored with `repo` + `workflow` scopes; HTTPS is the working Git
  transport on this network.
- **Public Explore is curated-only, not a live API search.** Its 25 records come entirely
  from approved content in `site/src/data/pairings.json`: 6 exhibitions, 10 objects, and
  9 texts. Never mix `data/candidates.json` into this surface without review.
- **Public record URLs are deterministically derived.** Object slugs use museum source +
  source id; text slugs use the Sefaria ref. A changed source id/ref changes the URL, so add
  redirects if an identifier ever needs correction after deployment.
- **`open-museum-mcp` is a curation aid, never a build dependency.** It's a query-time
  agent tool; making the build depend on it puts a third party's uptime in the critical path.
- **The world is now the primary public unit.** Do not add more concept exhibitions as the
  default growth strategy. New work should build bounded historical-world catalogs and then
  search their target corpora; concept-first exhibitions survive only as secondary studies.
- **Research notebook is not curation.** Meiri and Rambam remain prospectuses. The Bavli page is
  now populated with the complete bounded object inventory and 17 reviewed research questions,
  but those cards are deliberately labelled unapproved and are not pairings or collection records.
  Never describe them as approved or mix them into Explore, Objects, Texts, or `pairings.json`.
- **The Bavli notebook imports live research artifacts at site build time.**
  `site/src/data/bavli-research.js` derives its counts and cards from the inventory, lexical
  inventory, and review JSON. Do not manually duplicate those counts in `worlds.js`, and do not
  turn a review status into an approval merely by routing it to a public research surface.
- **Sefaria search results duplicate textual occurrences by edition.** The world pipeline
  requests extra hits, keeps Hebrew/Aramaic only, and deduplicates by passage ref. Raw totals
  still count indexed versions and must not be described as unique passages.
- **Use exact corpus search for discovery precision.** The broad Hebrew lemmatizer matched
  `המיינא` (belt) to forms of `ימינא` (right) and creates other false lexical families.
  Exact search is now the default; use the lemmatizer only deliberately.
- **Unpointed homographs still defeat exact search.** `כד` overwhelmingly means Aramaic
  "when" in the top Bavli results, not a jar. It remains visible as `pairable: false` for
  lexical research and cannot generate candidates until sense disambiguation exists.
- **`culture: Sasanian` is not a findspot. The pipeline can now tell the difference — keep it that way.**
  Verified live 2026-08-02: the Met's `subregion` field shows
  that four pilot objects were excavated at **Ctesiphon in Mesopotamia** (lamp 32.150.163, storage
  jar 32.150.49, goblet 32.150.231, jug 32.150.87; all Rogers Fund 1932, from the Met's own 1931–32
  expedition) while four others come from **Qasr-i Abu Nasr in Fars** (lamp stand 34.107.1, belt
  buckle 34.107.106, buckle 36.30.64, bottle 36.30.58) — a thousand km away in the dynastic
  homeland, not the Bavli's region. Those fields are ingested, and since 2026-08-02 findspot is
  *scored* above culture (`world_discovery.FINDSPOT_SCORES`, ±4 to ±8 against culture's +4).
  **Never caption a Fars or Bactrian object as Babylonian.**
- **Findspot scoring alone was not enough, and the second half of the fix is easy to undo by
  accident.** `select_diverse` promotes any object contributing an unrepresented museum term
  *before* it looks at score. That pass readmitted the Bactrian cup as its family's only 'cup' at
  score 2 — the exact object the curatorial review had rejected on geography — even after scoring
  had pushed it to the bottom. Objects with a negative findspot score are now barred from the
  vocabulary pass and can only arrive through the score-ordered fill. **Any future ranking or
  diversity heuristic must respect the same rule**, or geography quietly re-enters the queue.
- **A thin family is a finding, not a bug to be filled.** Weapons, medicine/grooming, games and
  furniture still select Qasr-i Abu Nasr (Fars) objects at score 6 because those families have no
  Bavli-region material at all. That is the honest output. Do not relax the findspot penalty to make
  a family look fuller — the penalty is what makes the gap visible.
- **Nothing in the scratchpad survives; put anything reusable in the repo.** The review report was produced by a
  generator living in the session temp directory, which a tmp cleaner deleted mid-session while the report it had
  produced stayed in `data/worlds/`. Earlier in the same session, re-running that generator had also silently reverted
  a hand edit. **Consequence, now enforced:** the report's narrative is hand-maintained, its derived numbers are
  recomputed from `babylonian-talmud-review.json`, and `pipeline/tests/test_review_report_consistency.py` fails if the
  report headline, the coverage totals, and the live queue ever disagree. Do not reintroduce a prose generator in /tmp.
- **Naveh & Shaked settle what a written amulet physically was — reuse this, do not re-derive it.** Sam supplied
  *Amulets and Magic Bowls*, 2nd ed. (Naveh & Shaked), and it was read 2026-08-03. p. 14: metal-sheet amulets of gold,
  silver, copper or lead were incised, rolled into a narrow strip, and inserted into a metal container "reminiscent of
  a mezuza in shape", worn on the body or hung in a house or synagogue. **That is what Met 32.150.95, the Ctesiphon
  bronze amulet case, is.** p. 48: the amulets open with the formula **qmyʼ tb, "a proper amulet"** — the objects use
  the Bavli's own word of themselves and assert their own validity in line 1, which is exactly what Shabbat 61a-b
  legislates. p. 90: nineteen rolled bronze amulets were excavated from the apse of the synagogue at Maʼon/Nirim.
  **Counter-fact from the same page:** metal-sheet amulets are mainly a Syria/Palestine/Asia Minor form and are only
  "not entirely absent" from Mesopotamia, where the characteristic form is the inscribed clay bowl. So the Ctesiphon
  case is the *less* typical local form — which is also the strongest argument for acquiring an incantation bowl.
- **⚠️ THE MET'S OWN NUMERIC DATES ARE WRONG FOR ORDINAL-CENTURY RECORDS, AND IT HAS BEEN SILENTLY SHRINKING THE
  PERIMETER.** Verified live 2026-08-03: for "ca. 5th–6th century CE" the Met API returns
  `objectBeginDate: 5, objectEndDate: 5` — the ordinal read as a literal year. For "ca. 3rd–7th century CE" it
  correctly returns 200–699, so the error is per-record, not universal. Our `met._year()` faithfully reads their
  numeric fields, so **this is the Met's data error, not ours** — but the consequence is ours: **2,298 Met records
  carry "century" in `date_display` with `|start_year| < 30`**, and re-deriving from the display text puts **579 of
  them inside the Bavli's 224–651 perimeter, 326 of those Sasanian and all CC0.**
- **The project's #1 named collection gap is not a collection gap — it is a harvest bug.** Among those 326 are
  **met:321885 "Incantation bowl with Aramaic inscription"** and **met:321886 "Incantation bowl with pseudo-Aramaic
  inscription"** — Sasanian, ca. 5th–6th century CE, `region: Mesopotamia`, CC0, both with live images. The v3 review
  named the Babylonian incantation bowl (Abaye's מָנָא, Sanhedrin 67b:11) as the single most important missing object
  class and reported that the bounded inventory contained none. **The Met has two and they were excluded by the date
  parse.** The fix is a date-display fallback in `met.py`: when the museum's numeric range is implausible against its
  own display string, derive the range from the text. The remaining ~324 are mostly stamp seals, which the inventory
  already over-supplies, so the bowls are the prize.
- **Therefore treat the v3 review's headline with one qualification.** "The binding constraint has moved to the object
  side" holds for saddles, the kelila, matting, needles and pens — nothing in any harvested source matches those. It
  does NOT hold for the incantation bowl, which was in the database all along.
- **Bohak is the only source in this project that discusses the amulet sugya itself — and it still is not `direct`.**
  Sam supplied *Ancient Jewish Magic: A History* (Bohak, CUP), read 2026-08-03. p. 370: the Mishnah permits carrying
  an amulet on Shabbat only if it is *min ha-mumḥe*, which "may be translated either as 'unless it is made by an
  approved person,' or as 'unless it is approved,' and both meanings are analyzed in the talmudic discussions of this
  ruling" — that ambiguity **is** Rav Pappa at Shabbat 61a:14 and 61b:4-5. p. 371: the criterion is that an approved
  amulet "healed three times", and the rabbis defer to professional physicians, so the question is "not a religious
  question but a medical one". p. 372, the key move: an approved amulet's contents "remained unknown, rolled up or
  folded and tucked neatly in a tube or a pouch", and rabbinic literature shows no practice of unrolling one to
  inspect it. **The tube is why the test could only ever be an outcome test.** p. 373: "amulets of roots", "amulets of
  herbs", "amulets of writing" are recognised rabbinic categories and the sources discuss "the different materials of
  their containers".
- **Why the amulet lead is `contextual` and not `direct`, precisely.** `direct` needs a source discussing the passage
  AND this specific object or a clearly defined archaeological group containing it. Bohak discusses the passage and
  the object *class* plus the **Palestinian** Nirim cache; he never mentions Ctesiphon or Mesopotamian amulet cases,
  and Naveh & Shaked place metal-sheet amulets mainly in Syria-Palestine and Asia Minor. **The gap-closer is a study
  of the Ctesiphon or Mesopotamian metal-amulet material read alongside Shabbat 61a-b.** Do not upgrade on strength
  of feeling — the evidence is strong and the criterion is still not met.
- **A museum title is not a scholarly identification, and Brunner's catalogue is the check for Met seals.**
  Verified 2026-08-03: the Met's 1931-32 Ctesiphon campaign produced only **three** seals, named in the
  acquisition concordance of Brunner, *Sasanian Stamp Seals in The Metropolitan Museum of Art* (1978), pp. 41-42 —
  **32.150.194** (black glass), **32.150.199** (brown chalcedony), **32.150.201** (hematite). **Met 32.150.180,
  which the Met titles "Stamp seal" and which the pipeline selected, is NOT in that corpus**, and ceramic is not a
  material category in Brunner's taxonomy. Before pairing any Met seal, check it against Brunner's concordance —
  the PDF is open access at metmuseum.org.
- **`select_diverse` throws away distinct objects that share a generic museum title.** `seen_titles` keys on a
  normalised title signature, so the four Ctesiphon seals all titled "Stamp seal" — different materials, all
  scoring 16 — collapse to ONE, and key order picked the ceramic outlier that Brunner excludes. Two "Pendant"
  records collapse the same way. This cost the review its strongest seal lead. Key the dedup on (title, medium) or
  on accession number.
- **Encyclopaedia Iranica still 403s** (`iranicaonline.org`, verified 2026-08-03). It was the target for the
  naphtha-lamp-fuel question and remains unreachable. Do not re-derive.
- **These three works are open access and have been read — reuse them rather than re-finding them:**
  Azarpay (ed.) 2001, *Sasanian Seals from the Collection of the late Edward Gans* (escholarship.org/uc/item/8ns6650c);
  Brunner 1978, *Sasanian Stamp Seals in The MMA* (resources.metmuseum.org PDF, scanned — no text layer, render
  pages to read); Shaked, Ford & Bhayro 2013, *Aramaic Bowl Spells* vol. 1 (archive.org full text, greppable).
  The bowls volume states that incantation bowls self-designate as **qmyʼ, "amulet"** — the Bavli's own word — and
  that spells were "normally executed by a professional", which is the מוּמְחֶה גַּבְרָא of Shabbat 61a-b.
- **The v1 review's Azarpay citation was mis-titled.** It gave "Sasanian Seals and Sealings, 2001"; the actual work
  is *Sasanian Seals from the Collection of the late Edward Gans at the University of California, Berkeley*. The work
  is real, is Azarpay 2001, and is open access — only the title was wrong.
- **Word-boundary anchoring at the START is not enough — a term that is a PREFIX of an unrelated word still
  matches.** Measured in the v3 review: `stand` matched "**stand**ing noble" and put a sardonyx stamp seal in the
  table family; `mat` matched "**mat**ching cavesson" and put a horse bit in the mat family; `pen` matched
  "**Pen**dant" and put two pendants in the pen family. 29 candidates from one defect. Anchor the END too and allow
  only a short plural suffix. Do not treat the 2026-08-02 `inhabited` fix as having closed this.
- **A museum title often describes what is DEPICTED, not what the object is.** Cleveland's "Drachm: Bust of Hormizd II
  Wearing **Crown**" was harvested as a crown, and "Fire altar, Zoroastrian priest holding **sword**" as a weapon. Both
  records' own `object_name` field reads "Coins". 19 candidates were pictures of objects. Prefer `object_name`
  agreement where the field exists.
- **`unknown` findspot currently outranks a recorded distant one, so missing data is rewarded.** `unknown` scores 0 and
  `iranian_plateau` scores −4, and Cleveland catalogues coins without provenance as a matter of practice — so
  unprovenanced Cleveland drachms displaced Met 322364, a drachm with a recorded findspot, from every money pairing.
  Also modulate by specificity: a record whose only place datum is the country "Iran" is weaker evidence of a wrong
  findspot than one excavated at Qasr-i Abu Nasr.
- **מנורה and אבנט are Temple words, not household words.** In every sampled passage מְנוֹרָה is the seven-branched
  Temple Candelabrum (Shmuel and Rav even argue about its reconstructed height) and אַבְנֵט is the priestly belt. Both
  sound like ordinary object words and neither is; pairing either with a surviving object is close to guaranteed to be
  false and, for the menorah, religiously misleading. Treat them like `כד`.
- **`זיין` is a verb homograph.** At Berakhot 35b:15 חַמְרָא **זָיֵין**, מִשְׁחָא לָא זָיֵין means "wine nourishes, oil
  does not" (root זו״ן), not "weapon". Same class as `כד`, `נר` and `חרש`.
- **Sasanian textiles in this inventory were all found in EGYPT.** Not an error — Sasanian-style textiles survive from
  dry Egyptian burial contexts, so "Sasanian" on those records is a style attribution and Egypt is the findspot. Never
  let the culture field imply a Mesopotamian origin for a textile.
- **The live Met object API returns an EMPTY `classification` for records whose CSV data has one.** Verified across all
  38 Met records in the v3 queue. It is a dump-versus-API field-availability difference, not a correction. Anything
  that treats the live empty value as authoritative will silently wipe good data.
- **Sefaria segment indexes include chapter colophons.** `Eruvin 82a:9` is הַדְרָן עֲלָךְ חַלּוֹן with empty English,
  and it entered the queue as a reviewable candidate. Filter empty-English segments.
- **Nothing in `data/worlds/` is in git.** The v1 review JSON was destroyed on 2026-08-02 by writing the v3 review to
  the same filename. Archive before overwriting, every time.
- **Museum term matching is word-boundary-anchored at the start, and it must stay that way.** It was a
  naive substring match until 2026-08-02, which harvested an "Oval bowl with grapevine scrolls
  **inha-bit-ed** by birds" into the equestrian family because the term `bit` appears inside
  `inhabited`. Short object words are common — bit, pin, pan, awl, urn — so substring matching quietly
  corrupts a queue. `_contains` now anchors `\b` at the start only, so plurals still match ('lamp' in
  'Two lamps'). Do not "simplify" it back.
- **A generic museum term is worse than none — this trap has now bitten twice.** First with
  `shofar`/`horn` (Baroque urns outscoring an actual shofar), then on 2026-08-02 when `כשפים` was given
  the museum term `bowl` and `זוגות` was given `cup`: a plain Sasanian bowl and a Bactrian drinking cup
  crowded ten actual **Amulet case** records out of the amulets family. Prefer `incantation bowl` over
  `bowl`, `drinking vessel` over `cup`.
- **A zero or near-zero Bavli hit count is a hypothesis about spelling before it is a fact about the
  corpus.** Measured: `קוביא` returned 3 hits and the games family was written off as empty; the
  inflected `בקוביא` returns **34** and `קוביוסטוס` 15. Likewise `אנדרטא` (21) gave the images family a
  term after `צלם` alone looked thin. Two published findings had to be corrected for this reason. Test
  inflected and Aramaic forms before concluding a family has no text.
- **Never rank Bavli lexemes by raw hit count — frequency is anti-correlated with usefulness at the
  top of the range.** Measured 2026-08-02 across 122 terms: the four highest counts are all unusable
  homographs (`חרש` 547 = a deaf-mute *and* `כלי חרש` earthenware; `אלה` 432 = "these"; `מטה` 415 =
  tribe/staff; `כסא` 362 = throne/seat *and* an Aramaic cup), while `גושפנקא` and `קסדא` at 3 hits
  each are among the most valuable terms in the corpus. Other traps already identified, do not
  re-derive: `קטלא` = killing (not necklace), `שירים` = sacrificial remnants (not bracelets),
  `לבינה` = "between him and her" (not brick), `כדור` = "like the generation" (not ball),
  `מספרים` = "declare" (not shears), `כוש` = Cush, `פלך` = district, `קשת` = rainbow,
  `סייף` = execution by sword.
- **Read the wreckage of a failed lexeme search — it is where the best terms were found.** Three of
  the eight by-product terms in the lexical inventory came from lexemes classified
  `reject-homograph`. The most useful vessel word in the corpus, **`כלי חרש`** (an earthenware
  vessel, the category a whole body of purity law turns on), surfaced *only* from the collapse of
  the `חרש` search, and no proposed lexeme would have found it.
- **Aramaic spelling variance costs real recall.** `זוזא` returns 173 where `זוז` returns 361 for
  the same coin. Several apparent zero-hit terms (`מרצופין`, `קסת`, `פוזמק`) are probably spelling
  artefacts, not genuine absences — vary spelling and inflection before concluding the Bavli is
  silent on an object.
- **The Bavli's `נר` is a homograph and must be treated like `כד`.** At Menachot 85b:3 the matched
  form `נָר` means "ploughs (a fallow field)", not "lamp" — BDB lists `נִיר` as a separate entry and
  Sefaria's own English reads "one plows the entire field." `צלחת` and `בקבוק` return zero Bavli
  hits because they are Modern Hebrew. Do not re-derive these; see the review report §6.
- **The retrieval score can rank the wrong sibling segment higher.** Avodah Zarah 31a:9 (an abstract
  dispute with no physical description) scored 14 and drew all six seals; 31a:10 (Rava describing a
  jar mouth smeared with clay and stamped) scored 12. Search score is not object-informativeness.
- **The sampler never looks at a hit's neighbours, and that is where the best material was.**
  Shabbat 46a:7 — Rav Yehuda on the **naphtha** lamp vs the oil lamp, a distinctively Mesopotamian
  fuel — sits one segment after a retrieved hit and never entered the queue. Same for Shabbat 46a:5
  (the `מנורה`/`נר` distinction) and 59b:12 (the royal gold belt).
- **AIC 1940.30 is unusable as recorded.** AIC gives its place of origin as **Greece** and files it
  under Greek/Roman/Byzantine art, while its own description identifies the Sasanian king Varahran
  II; its recorded date (238–275) does not overlap his reign (276–293). Do not silently correct it.
- **Museum metadata has semantic and structural traps.** "Large Scale Roundel" is not a
  weighing scale, and Cleveland catalogs coin parents and faces as separate records. The
  config now uses specific material terms and the selector collapses Cleveland accession
  suffixes; continue inspecting snippets and catalog records rather than trusting strings.
- **The complete bounded inventory is not the Bavli-region collection.** The live 2026-08-02
  census has 716 catalog groups: 176 with a recorded Bavli-region place, 362 on the Iranian
  plateau, 146 broadly attributed to "Iran or Mesopotamia," 8 elsewhere/other, and 24 with no
  recorded place. `culture: Sasanian` is only the harvest perimeter. Use the `place.scope` and
  `place.evidence` fields in `babylonian-talmud-inventory.json` before selecting an object.
- **The live inventory has two explicit source exceptions.** Met 322960 (Dish) now fails the
  public-domain/image rights gate and is excluded. Met 327528 (Jar) returns 404 from the live
  object API, remains in the research census with `refresh_failure_keys`, and is the only one
  of 716 catalog groups without a live open image. Do not silently treat either as verified.

- **The Met's object API can degrade to all-null fields while returning HTTP 200** (verified 2026-08-23:
  `objects/322642` returned nulls for every field). Do not read a null-field response as data withdrawal
  or as "no image"; re-probe later. Related: 32.150.15's old primary image 404s and a candidate
  replacement (`DP-45647-001.jpg`) 200s, but its provenance is unconfirmed — see Pending actions before
  touching that record.
- **The approval list lives in exactly one place: `editorial_decision` on each decision in
  `data/worlds/babylonian-talmud-review.json`.** The `world-build` compiler reads it from there; do not
  duplicate approvals into a second file, and do not "approve" anything by editing site data directly.
- **met:322405 (the Ctesiphon Aramaic incantation bowl) appears in TWO approved pairings** — Sanhedrin
  67b:11 and Shabbat 61a:16. That is intentional: one object can genuinely serve two passages. Do not
  dedupe it.
- **Gushpanka is verified; kamar/zarda/sanvarta/puzmekei are not.** Ehsani-Chombeli 2025 (*Language
  Studies* 15(2), open access, gushpanka entry read) verifies גושפנקא = Middle Persian *gushpanqā,
  signet ring. It covers Berakhot only — grep-confirmed absent for the other four words. Shaked 1994
  (*Irano-Judaica* III) remains unread and unobtainable; it is the likely home of the rest.
- **Minov (*Entangled Religions*, open access) corroborates the Mesopotamian-form counter-fact**
  — worn metal amulets in Babylonia are literarily attested but archaeologically near-absent — but never
  mentions Shabbat 61a-b. Cite it for the counter-fact only; it cannot upgrade any amulet lead past
  `contextual`. **Citation corrected 2026-08-24: it is vol. 13(3), 2022, DOI 10.46586/er.13.2022.9873
  (was mis-cited as vol. 12, 2021).**
- **Citation drift survived two read-in-full passes — re-fetch cited URLs before publishing.** The
  defense pass (2026-08-24) found two defects no reading had caught: Minov's wrong year/volume, and the
  CAIS "A Sassanian Iconography of the Dēn" essay being by **Gherardo Gnoli (1993), quoting Bivar** —
  previously mis-cited to Bivar as author (datum unchanged; both now fixed in the review JSON).
- **resources.metmuseum.org PDF endpoints serve an Incapsula bot-challenge to agents** (212-byte HTML
  page with HTTP 200) — verified 2026-08-24 for the Brunner PDF; webfetch gets nothing. A 200 is not a
  download; check bytes. Brunner concordance refs (cat. 204 = 32.150.194, cat. 224 = 25.80) stand from
  earlier rendered-page reads and were NOT re-checkable in the defense pass.
- **Met Ctesiphon pieces came via Berlin's partage half and may include German-first-season finds.**
  Chaves Yates 2018 (Met Heilbrunn essay): "the divided finds are from both expeditions." Findspot
  (Ctesiphon) unaffected, but "the Met's own 1931–32 expedition" phrasing should be read as the joint
  campaign's division of finds. The essay is open access and now a cited source on eleven leads.
- **Naphtha was not exclusively Babylonian** — Herodotus 6.119 attests naphtha wells in Persis. The
  Shabbat 46a:7 assertion's "distinctively Babylonian fuel" framing mildly overstates; recorded as a
  nuance in that lead's defense_review, approval untouched. Connan et al. 1999 (Phil Trans B, OA via
  PMC1692448) documents Mesopotamian petroleum-seep exploitation but does not treat lamps or the passage.
- **The v7-era review JSON carries an `editorial` block and per-decision `editorial_decision`
  fields added 2026-08-23.** The report-consistency tests were unaffected (they check decision-category
  counts), but any tooling that assumes every shortlisted lead is merely a research question is now
  wrong.
- **`world-inventory --offline` cannot re-run the live gates, so a plain offline regen yields 1043
  groups, not 1042** — the rights-excluded met:322960 stays in and met:327528's refresh-failure flag
  disappears. The 2026-08-23 sub-family regen carried both known exceptions forward explicitly
  (322960 excluded, 327528 flagged) to keep census parity; any future offline regen must do the same
  or accept the different perimeter knowingly.
- **Sub-family classification (`classify_subfamily`) never changes the parent family, place data, or
  any existing field** — it only adds `sub_family` (or null). Its matching uses the naming part of
  title (pre-colon), object_name, and classification, with medium consulted only where the table says
  (stucco). Dimensions were deliberately NOT used — the Met single-dimension ambiguity (32.150.231)
  makes size-based rules unsafe. Do not let a future edit match post-colon depicted imagery.
- **62 of the 253 sub-typed groups now join a configured lexeme by their own type; ~148 have NO
  matching museum term anywhere in the config** (beads 28, buttons 13, pins 12, arrowheads 12,
  stucco reliefs 28, reliefs 45…). That is the honest gap list for choosing the next lexemes — do not
  invent generic terms like "bead" for a lexeme just to close it; the generic-term trap applies.
- **The Met's Fatimid drawer has EMPTY culture fields — the Rambam config recovers it by title-proxy terms.** Measured 2026-08-23: Met records titled "Coin Weight" (107 in-band), its tiraz textiles (24), and its inkwells carry `culture: ''`. A pure culture-term perimeter silently excluded the dossier's single best object class. `search_historical_inventory` matches culture terms against LOWER(culture) **OR LOWER(title)**, so `rambam.json`'s culture_terms include specific object titles ("Coin Weight", "tiraz", "inkwell", "pen box", "pen case") as documented title proxies — noise-checked to add almost only uncultured Met records. Never widen this with generic words; the proxies work because they are exact titles.
- **Cleveland's Egypt evidence lives ONLY inside culture strings — now scored as an explicit WEAK tier, not as findspot.** `culture_derived_place` (confidence low) landed 2026-08-24: fires only when every place field is empty, requires an explicit country word AND a recognized post-antique Islamic dynasty, exactly one country word; never Sasanian/ancient dynasties; never any world's perimeter scope. In the Rambam census 99 groups moved unknown→culture_derived_place (87 weak-Egypt, 8 Syria, 2 Spain, 2 Iraq); ~10 Egypt-saying groups honestly stay unknown ("Egypt, 10th century" has no dynasty; "Egypt or Syria" attributes nothing; "Modern forgery (?)" is not evidence). The tier scores 0 in discovery until deliberately calibrated.
- **`assess_place` no longer hardcodes the in-perimeter label.** A world config may declare `in_perimeter_scope_label`; rambam.json declares `"in_perimeter"` (140 groups relabeled). Worlds declaring nothing keep `bavli_region`, and the Bavli inventory regenerated byte-identical after the refactor (test-pinned: `pipeline/tests/test_inventory_byte_stability.py`, which encodes the met:322960/met:327528 carry-forward). `world_discovery._scored_scope` maps a world's own label back onto the FINDSPOT_SCORES table so renamed perimeters don't silently score 0.
- **The inventory report preamble still says "a Babylonian findspot" for every world.** The culture term is parameterized (`culture: Fatimid` renders for the Rambam), but the "Babylonian findspot" wording and the interpretation-boundary's "search the Bavli" phrase remain template-fixed because no config key or payload field can produce the Bavli's exact bytes ("the Bavli", "Babylonian") — changing them breaks byte-stability. Needs a per-world report short-name decision before fixing.
- **Mishneh Torah corpus paths are verified — note `Sefer Nezikim`, not Nezikin.** All fourteen Sefer paths under `Halakhah/Mishneh Torah/Sefer …` plus `Responsa/Rishonim/Rambam/Iggerot HaRambam` were probed live through `pipeline.sefaria.search_corpus` on 2026-08-23 (bare-path filter pulls commentary apparatus; enumerate Sefarim instead). The Guide's Hebrew path remains unresolved (0-hit anomaly) and stays OUT of the filters and out of any Guide lexeme configuration.
- **Museum web pages bot-block plain curl** (metmuseum.org 429, artic.edu 403 to curl -A Mozilla). Verify records via their open APIs (collectionapi.metmuseum.org, openaccess-api.clevelandart.org, api.artic.edu), which answer fine.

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

### 2026-08-01 — Material Midrash product reimagination (Codex)

Rebuilt the public Astro experience around the new **Material Midrash** premise: a museum
of Jewish texts and their physical worlds, rather than a grid-first concept atlas.

**What changed:** added a shared museum layout and navigation; a cinematic homepage led by
“What kind of lamp did the Mishnah mean?”; `/exhibitions/` and six long-form exhibition
routes; a client-side searchable `/explore/`; an honest `/parashah/` fallback that refuses
to invent a match; an `/about/` method and evidence key; reusable passage, object, evidence,
and exhibition components; responsive exhibition-room styling; and a bespoke generated
social card at `site/public/og.png`. Old `/atlas/:slug` URLs still render the new exhibition
view. The obsolete expanding `PairingCard` component was removed. README now describes the
new product and documents `SITE_URL` for deployed metadata.

**Why:** Sam explicitly approved the full reimagination. The product now foregrounds the
journey `text → object → evidence`; the Atlas remains the underlying data and Explore layer.
The weekly feature gracefully shows a curated fallback when the current portion has no
coverage instead of leading to a dead end.

**Curation boundary:** no new object was approved and no link type was upgraded. The site
still renders the ten provisional Claude-selected `parallel` pairings and their provisional
assertions. The redesign must not be mistaken for human editorial review.

**Verification:** the final `npm run build` generated 17 static routes successfully; source
checks confirmed the flagship, evidence room, Explore, About, and social asset were present,
with no localhost metadata or obsolete expanding-card copy. All 143 pipeline tests passed.
Per the Sites workflow, no new browser visual QA was performed because Sam did not explicitly
request browser testing; the prior card-based version's desktop/mobile browser verification
does not validate this redesign. The social card's required English title and subtitle were
visually inspected and correct; its imagery is generated campaign art, not a collection
object.

**Deployment:** attempted private publishing through Sites, but the connector returned
“Sites is not yet enabled for this workspace.” No site project or deployment was created.

**Do not redo:** the information-architecture pivot, responsive exhibition CSS, social-card
generation, or Sites access check. Next work should be human curation and browser QA, then a
deployment through an enabled target. Preserve the evidence labels and never silently turn
a `parallel` into a scholarly claim.

### 2026-08-01 — Bidirectional objects and texts (Codex)

Built out the reverse-navigation promise so visitors can begin with an exhibition, a museum
object, or a Jewish text and move cleanly among all three.

**What changed:** added deterministic collection builders in `site/src/lib/collection.js`;
10 `/objects/:slug` records and an `/objects/` index; 9 `/texts/:slug` records and a
`/texts/` index; reusable object and text cards; exhibition-to-object and
exhibition-to-text links; object-to-text/exhibition backlinks; text-to-object/exhibition
backlinks; object/text entrances on the homepage; and a rebuilt Explore page that searches
and filters all 25 curated records across exhibitions, objects, and texts. Navigation now
exposes Objects and Texts as first-class collections.

**Curation boundary:** every record is derived exclusively from the already-built
`pairings.json`. No candidate, object, assertion, citation, or link type was added or
upgraded. The ten object approvals remain provisional until Sam reviews them.

**Verification:** the final Astro build generated 38 static pages. A generated-output link
check parsed every HTML page and confirmed that every root-relative internal link resolves.
All 143 pipeline tests passed and `git diff --check` was clean. No browser visual or
interaction QA was performed because Sam did not explicitly request it; the Explore script
compiled successfully but its clicking/filtering behavior still needs a browser pass before
launch.

**Deployment:** not retried. Sites-disabled status is already known from the preceding
session and the handoff explicitly says not to repeat that check.

**Do not redo:** object/text record generation or the cross-link architecture. Next work
should prioritize human curation, browser QA, and then deployment—not more unreviewed public
content.

### 2026-08-01 — Textual worlds become the primary product (Codex)

Sam clarified that the reverse-search idea is not merely a pipeline technique: the public
museum should be organized around **The Physical World of the Babylonian Talmud**, **The
Physical World of the Meiri**, **The Physical World of the Rambam**, and future coherent
textual worlds.

**What changed:** replaced the object-led homepage with a world-first entrance; made Worlds
the first navigation item; added a `/worlds/` collection and dedicated Bavli, Meiri, and
Rambam pages; defined each world by corpus, geography, period, object families, research
questions, and a boundary-of-claim warning; rewrote the Method page around the sequence
world → museum field → corpus → judgment; and demoted the six existing exhibitions to
explicitly secondary, provisional object studies. README now describes the world-first
product and discovery direction.

**Why:** this reverses the old fame bias. Rather than choosing a known passage or religious
object and hunting for an illustration, the research inventories a historical environment,
normalizes its object vocabulary, and only then tests those objects against a selected
Jewish corpus.

**Curation boundary:** no museum candidate, passage, assertion, citation, or evidence label
was added. The three world pages are honest research prospectuses, not populated
collections. The ten old pairings remain provisional and are visibly labeled as an earlier
secondary collection.

**Verification:** `npm run build` completed successfully and generated 42 static pages;
`git diff --check` passed; generated HTML contains the new world-first navigation and copy.
No browser visual or interaction QA was performed, following the site workflow unless Sam
explicitly requests it. Deployment was not retried because Sites is known to be disabled
for this workspace.

**Do not redo:** the front-end information-architecture decision or create pretend matches
to make the prospectus pages look full. The next substantive build is the bounded Sasanian
Babylonia × Bavli museum harvest, object taxonomy, lexical mapping, and review queue.

### 2026-08-01 — Sasanian Babylonia × Bavli discovery pilot (Codex)

Built and ran the first repeatable historical-world discovery pipeline.

**What changed:** added a validated historical-world configuration model; a six-family
Bavli pilot config with curated museum terms and Hebrew/Aramaic lexemes; bounded date and
culture harvesting from the local museum database; diverse object selection and Met image
hydration; cached POST support for Sefaria's search API; original-language, corpus-filtered,
edition-deduplicated text search; scored object-type leads; public-safe pilot summaries; a
machine-readable queue and Markdown report; and the `world-discover` CLI command. The Bavli
world page now displays only aggregate research progress, never unreviewed candidates.

**Live result:** 29 distinct museum objects, 71 distinct sampled Bavli refs, and 108
unreviewed leads across table vessels, storage vessels, money, seals, lamps, and personal
equipment. Promising clusters include Sasanian lamps × `שרגא`, buckles × `המיינא`,
seals × `חותם`, jars × `חבית`, and drachms × `זוז`. These are object-type leads,
not historical identifications.

**Failures found and fixed:** broad lemmatization confused belt forms with "right"; the
homograph `כד` returned "when" rather than jar; "large-scale" matched weighing scales; generic
"coin" allowed dinar passages to pair with drachms; and separately cataloged coin faces
crowded the sample. Exact search is now the default, `כד` is review-only, museum terms are
more specific, drachms map only to the closer `זוז` lead, and Cleveland parent/face records
are grouped by accession.

**Verification:** all 153 pipeline tests pass. The final live run completed from cached and
live museum/Sefaria data, generated valid JSON and Markdown outputs, the Astro build
generated all 42 pages successfully, and `git diff --check` passed.
No browser visual QA was performed because Sam did not request it. No candidate was added
to the public collection.

**Do not redo:** the initial live API shape probe, the lemmatizer-vs-exact failure test, or
the first six-family harvest. Next work is review: inspect the 108 leads, promote a very
small number to deeper historical research, and expand lexical senses or object families
only in response to measured gaps.

### 2026-08-01 — Bavli pilot curator prompt (Codex)

Created `docs/prompts/2026-08-01-bavli-pilot-reviewer.md` as the complete handoff prompt
for a separate research-curator AI. It requires full coverage of all 108 candidate IDs,
live museum and passage verification, independent lexical/material/historical scoring,
verified scholarship for any claim stronger than a parallel, and separate JSON and
Markdown review outputs. It explicitly forbids modifying public approvals or pairings.

**Verification:** prompt paths, current candidate totals, evidence taxonomy, known lexical
failures, required output schema, completion checks, and AI Handoff obligations were all
included. No code, candidate, approval, or public content changed.

**Do not redo:** reconstruct review criteria from chat. Give the next curator the saved
prompt verbatim and let its review artifacts become the durable record.

### 2026-08-02 — Bavli pilot curatorial review, all 108 leads (Claude)

Executed `docs/prompts/2026-08-01-bavli-pilot-reviewer.md` end to end. **14 shortlisted, 5 held,
89 rejected**, every one of the 108 candidate IDs adjudicated exactly once with five independent
scores, three separate analyses, citations, and named open questions.

**What was actually verified, not assumed:** all 29 museum records were re-fetched live from the
Met, Cleveland and AIC APIs — every record still exists, every one is CC0 or Met public-domain,
every one has an image, and none has been withdrawn or re-attributed since ingest. All 36
candidate passages plus 10 neighbouring segments were read in full from Sefaria's v3 API in
Hebrew/Aramaic with the English only as an aid, never as the basis of identification. Lexical
senses were checked against Jastrow, Klein and BDB through Sefaria's lexicon endpoint.

**The finding that matters most is metadata, not matching.** The Met's `subregion` field is not
ingested, and it separates Ctesiphon (Mesopotamia — the Bavli's own landscape) from Qasr-i Abu Nasr
(Fars, a thousand km away). See the new Gotcha. Three of the four shortlisted lamp leads and one
storage lead rest on the Ctesiphon provenance; the belt lead is *weakened* by the Fars provenance
and the review says so in its own entry.

**Outputs:** `data/worlds/babylonian-talmud-review.json` (schema per the prompt, mechanically
validated: 108 unique IDs matching the pilot exactly, coverage totals summing, every `contextual`
carrying a complete citation, all scores integers 0–3, every non-shortlist carrying a null link
type and empty assertion) and `data/worlds/babylonian-talmud-review-report.md` (all nine required
sections).

**Evidence classes:** 11 `parallel`, 3 `contextual`, **0 `direct`** — nothing reached direct,
because no source located this session discusses a specific Bavli passage alongside a specific
artefact. The three `contextual` recommendations rest on Azarpay (ed.) 2001 on Sasanian sealing
practice (open access, **read and quoted**), Shaked 1995 on Jewish Sasanian sigillography, and
Jastrow on `שרגא` as an *earthen* lamp and on `קמרא` citing Shabbat 59b directly.

**Honest verification limits — do not treat these as settled.** Shaked 1995 and Mokhtarian 2015
were verified *bibliographically only*; neither was read, and neither carries a claim beyond what
its title asserts. Encyclopaedia Iranica returned 403 to both WebFetch and curl and could not be
consulted at all. Whether the Talmudic `זוז` or Abaye's `זוזא פשיטא` is the Sasanian drachm is
**unresolved** and no scholarship resolving it was found — the money lead is a research question,
not an identification. Two shortlisted leads are blocked on museum queries (see Pending actions).

**Curation boundary — nothing was promoted.** `data/approvals.json`, `data/claims.json` and
`site/src/data/pairings.json` are untouched; no site page was modified; `git status` confirms only
the two new review files and this handoff changed. Shortlisting is not approval.

**Do not redo:** the live re-verification of all 29 museum records; the full reading of the 46
passages; the lexicon lookups; the `נר`/ploughing and `צלחת`/`בקבוק` failures; the Ctesiphon vs
Qasr-i Abu Nasr provenance split; the AIC 1940.30 contradiction; or the search for scholarship on
the zuz/drachm question (it was attempted and came up empty — the handoff's existing finding that
the open scholarly graph does not cover this corpus held again).

**Next work, in order:** fix findspot ingestion (recommendation 1) and adjacency expansion
(recommendation 2), then **re-run the pilot** — both are cheap and both would change which
candidates the queue produces. Do not publish any of the 14 before that, and do not treat the
review's shortlist as a curation pass; it is a reading list for Sam.

### 2026-08-02 — Complete inventory-first Sasanian census (Codex)

Reversed the pilot's starting point in code and ran the full bounded museum census before using
any Sefaria lexeme or object-family seed.

**What changed:** added additive SQLite columns and normalized model fields for accession number,
museum object name, dimensions, geography type, city, country, region, subregion, locale, locus
and excavation; updated Met CSV/live, Cleveland and AIC adapters to populate them; added the
`search_historical_inventory` culture/date-only query; built `world_inventory.py` with structural
record grouping, place assessment, collection-side family/type normalization, fragment flags,
pilot coverage comparison and JSON/Markdown reporting; added the `world-inventory` CLI; documented
it in README; and added the Bavli's explicit target-place terms to its config. Existing databases
migrate additively through `create_schema`; no destructive rebuild is required.

**Live result:** 724 date-and-culture-qualified source records were harvested. One stale Met dish
(322960) failed the current rights gate, leaving 723 research records; seven Cleveland coin
face/child records collapsed into their parent objects, leaving **716 catalog groups**. **715/716**
have a current open image. Place evidence divides them into 176 Bavli-region, 362 Iranian-plateau,
146 ambiguous "Iran or Mesopotamia," 4 elsewhere, 4 other recorded places and 24 unknown. The sole
live failure is Met 327528, a jar whose API endpoint returns 404; it remains explicitly flagged.

**The new object-side map:** 254 seals/writing groups and 186 vessel groups still dominate, but the
old six-family pilot missed or only partly covered jewelry/adornment (85), architecture (36),
tools/work (35), sculpture/decoration (32), textiles (23), weapons/armor (16), amulets/ritual (14),
medicine/grooming (8), games/play (5), and equestrian equipment (3). The report deliberately calls
these museum families, not textual matches. It also guards the known "large scale roundel" trap and
classifies loom weights as work equipment rather than generic commerce.

**Verification:** all **163 pipeline tests pass**. The final live/cached command completed with 722
records refreshed, one current rights exclusion and one 404 explicitly recorded. The JSON and
Markdown outputs were inspected, including source totals, place-scope totals, representative
objects, AIC 36673's automatic Greece-versus-Sasanian warning, and the 715-image count. No Sefaria
search ran, no review file was changed, and no object, candidate or approval was published. Site
routes were not changed and therefore were not rebuilt in this session.

**Do not redo:** do not repeat the 724-record live harvest merely to recover place metadata; the
responses are cached and the normalized fields are now in `data/objects.db`. Do not rebuild the
taxonomy from the six lexeme families — use the inventory report as the object-side starting point.
The next useful step is to choose high-value newly exposed families and construct reviewed corpus
lexemes for them, while retaining the inventory's place scope as a hard evidence facet.

### 2026-08-02 — Corpus-side lexical inventory, and the join to the object census (Claude)

Ran in parallel with Codex's inventory-first object census. **Deliberate division of labour: Codex
took the object/museum side, Claude took the corpus side, and no shared pipeline file was touched
by Claude** — `world_inventory.py`, `cli.py`, `db.py`, `models.py` and `worlds.py` were all being
actively edited, so this session produced data artifacts only, via a standalone script that
replicates `pipeline.sefaria.search_corpus` exactly rather than importing it.

**Why the corpus side needed doing:** an inventory-first harvest can surface an object family but
cannot tell you whether the Bavli has anything to say about it. The pilot review had already shown
the failure mode — three excellent Sasanian dishes produced zero candidates because `צלחת` is
Modern Hebrew. One dead lexeme stranded three objects silently.

**What was measured:** 122 candidate terms across 11 families, using the pipeline's own method
(exact field, Bavli corpus filters, Hebrew/Aramaic only, deduped by ref), then classified by
**reading the matched forms in context** — 37 strong, 31 usable, 8 review-only, 3 relocate,
12 weak, 15 homograph rejects, 16 zero.

**The finding that neither inventory could produce alone.** Joining the two per-family shows the
binding constraint is a *different side* in different families, with two near-mirror extremes:
**seals — 254 objects against ~3 usable terms and ~3 distinct research questions** (harvesting more
seals cannot help), versus **lighting — 5 objects against the strongest corpus material in the
project**, which produced four of the seventeen shortlisted leads (only more objects can help).
A single overall yield number hides this completely.

**Also worth knowing before more effort is spent:** games is effectively empty in the Bavli (every
proposed term zero or homograph) so the 5 game pieces cannot be paired; weapons is nearly empty
*except* Shabbat 62a:6, a compact glossary where Rav renders Hebrew arms into Aramaic/Iranian
(shiryon/zarda, kasda/sanvarta, magafayim/puzmekei) — configure those, not the Hebrew; and
images-sculpture (32 objects) has zero coverage because the Bavli treats images as **idolatry**,
not craft, so it needs Avodah Zarah ch. 3 and a different research frame, not another lexeme.

**Raw frequency is anti-correlated with usefulness at the top of the range.** The four highest
counts measured — `חרש` 547, `אלה` 432, `מטה` 415, `כסא` 362 — are all homographs or badly split,
while `גושפנקא` and `קסדא` (3 hits each) are among the most valuable terms in the file. Do not rank
lexemes by count.

**Best individual finds:** `כלילא` (Shabbat 59b — a named ornament in Nehardea and Mehoza, *with a
count* of how many existed); `גושפנקא` (the Middle Persian signet the seals review said was
missing); `קמיע` (Shabbat 61a-b, written vs. herbal amulets — the bridge to incantation bowls);
`כוזא` (a jug hung at a doorway for whoever needs it); `סודר` (qinyan sudar — a cloth as a legal
instrument).

**Method note worth keeping: read the wreckage of a failed search.** Three of eight by-product terms
came from lexemes classified `reject-homograph`. The most valuable single term in the file —
**`כלי חרש`, the Bavli's generic word for an earthenware vessel** — emerged only from the collapse
of the `חרש` homograph, and no proposed lexeme would have found it. For a collection that is
overwhelmingly ceramic it may be the most useful vessel word in the corpus.

**Review revision:** per Sam's ruling that `parallel` is a fine outcome and that open questions may
be published *as questions* ("we have not read X yet"), three candidates held only on an unanswered
question were promoted to shortlist with the question published in the assertion itself. Coverage
is now 17 / 2 / 89. No rejection was revisited and no link type was upgraded.

**Honest limits — do not treat these as settled.** Verdicts rest on the top 3–5 hits per term, not
every occurrence. Spelling and inflection were *not* systematically varied, and `זוזא` (173) vs
`זוז` (361) for the same coin shows how much recall one spelling choice costs — several `zero`
verdicts (`מרצופין`, `קסת`, `פוזמק`) are probably spelling artefacts, not real absences. Items 9–11
in the recommended-lexeme list (`צלם`/`פרצוף`/`אנדרטא`, `מראה`, `פילכא`) are **untested proposals
reasoned from the object inventory**, not measurements. No scholarship was consulted for this file.

**Do not redo:** the 122-term measurement, the homograph classifications, the by-product extraction,
or the per-family join to the object census. If you add lexemes to
`data/worlds/babylonian-talmud.json`, take them from the ranked list in the report rather than
inventing new ones, and **do not configure any term marked `reject-homograph` or `review-only`
without the passage-scoped allowlist** the pilot review recommended.

**Next:** wire the top ranked lexemes into the world config and re-run discovery; sub-type the 70
generic "jewelry" and 30 generic "architectural element" records so the join can actually be made;
and probe the three untested proposals before configuring them.

### 2026-08-02 — Bavli world becomes a public research notebook (Codex)

Turned the Bavli world page from a prospectus into the presentation layer for the parallel object-
and corpus-side investigations. This was deliberately a **site-only** change: no pipeline config,
review verdict, candidate, approval, or curated pairing was changed.

**What changed:** added `site/src/data/bavli-research.js`, which derives a build-time view model
directly from the object inventory, lexical inventory, and review JSON; added
`WorldResearchNotebook.astro`; and routed only the Bavli world through it. The page now presents
the 716-group census, geography and 14-family coverage ledger; the object-inventory × corpus-
inventory diagnosis for six priority families; the 17 / 2 / 89 review ledger; all 17 shortlisted
leads as explicitly unapproved research questions with their citations and unresolved issues; and
the two holds as collection gaps. Meiri and Rambam still use the existing prospectus treatment.

**Why:** Sam explicitly accepts parallel relationships and wants unanswered questions publishable
as questions, including honest statements that a source has not yet been read. The notebook makes
the project's evidence and uncertainty public without laundering shortlisting into curation.

**Verification:** `npm run build` completed all **42 static pages**. Generated-output checks found
exactly 17 research-question cards, the two-hold section, the expected 17 / 2 / 89 review coverage,
716 / 715 object and image totals, the 122-term lexical headline, and all six join diagnoses. A
generated-site link check examined 36 internal links across 42 HTML pages and found **0 missing**;
`git diff --check` is clean. Browser visual QA was not run because the Sites workflow forbids
browser automation unless requested. Deployment was not retried because Sites is known disabled
for this workspace.

**Do not redo:** do not manually copy research counts into site content; the notebook derives them
from the artifacts at build time. Do not create public object/text records for the 17 questions,
add them to `pairings.json`, or describe them as approved. The next pipeline-side step remains the
lexeme-configured discovery rerun and better subtyping of generic jewelry and architecture records.

### 2026-08-02 — Tiered image rights and British Museum import boundary (Codex)

Expanded the project beyond the previous CC0/Public Domain Mark-only gate without weakening the
default-deny invariant. `pipeline.rights` now distinguishes public-domain, attribution,
noncommercial, and research-only records and enforces three declared build modes. The normal
Material Midrash build is `noncommercial`; a CC BY/SA or BY-NC/NC-SA object must carry an exact
credit line and museum-record URL, and NC objects fail commercial or public-domain-only builds.
The approved-pairing compiler enforces the policy before writing site data, and the static site
independently validates the same contract before generating object routes. Object pages, plates,
and research cards now render linked license labels and credits when present.

Added `credit_line` to `MuseumObject` and SQLite via an additive migration, passed it through
candidate and inventory artifacts, and updated the current Bavli inventory without changing its
724 harvested / 723 eligible / 716 grouped census. Added `pipeline.sources.british_museum` plus
`pipeline.cli ingest --source british-museum --input PATH`. The adapter accepts the museum's
human-readable CSV headings or normalized equivalents, preserves findspot separately from culture,
labels image-bearing rows CC BY-NC-SA 4.0, and attaches the requested credit
`© The Trustees of the British Museum`. Rows without an image URL are retained as research-only
rather than assigned image permission they have not demonstrated.

**Access finding:** the British Museum web app exposes `/api/_searchterm`, `/api/_object`,
`/api/_image`, and `/api/_download` calls in its current public JavaScript, but the exact ordinary
read-only term request returned 403. The connector therefore treats a museum-generated CSV or
reviewed normalized manifest as the supported boundary. It does not scrape HTML or depend on a
browser/WAF session. This can be replaced later by a documented API without changing normalized
objects or rights policy.

**Verification:** all **173 pipeline tests pass**, including British Museum parsing, credit-line DB
round trips, rights tiers, attribution requirements, and NC rejection in a commercial build. The
cached live world-inventory refresh again produced 716 groups with one rights exclusion and one
explicit fetch failure. `npm run build` produced all **42 static pages** with the site-side rights
validator active, and `git diff --check` is clean. A real British Museum CSV was **not available and
has not been ingested**; the adapter is verified against representative export headings only. No
British Museum object has entered the curated collection, no pilot verdict or approval changed,
and browser visual QA was not run.

**Do not redo:** do not reverse-engineer the four private `/api/_*` routes into the production
pipeline, and do not mark a British Museum row publishable merely because the institution uses the
license generally. Preserve the specific image URL + license + exact credit per normalized record.
The next useful object-side action is to download the bounded Sasanian results export, inspect its
actual columns, add explicit image URLs if its download omits them, ingest it, and rerun the world
inventory before any new text matching.

### 2026-08-02 — The two inventories get wired in, and discovery is re-run (Claude)

Both inventories were complete and **neither was in the machinery**. The world config still carried
`צלחת` and `בקבוק` — both measured at zero Bavli hits — and `world_discovery.py` had none of the
curatorial review's ranked fixes. Re-running discovery would have reproduced the same 108 candidates
byte for byte, while **149 of the 716 inventory objects (21%) sat in families no configured lexeme
could reach**, plus 49 more stranded inside covered families by those two dead words.

**Sequencing mattered and is worth remembering.** The fan-out cap had to land *before* the lexemes.
With 90 lexemes against 716 objects and the old uncapped join, seals alone would have produced
254 objects × 5 refs = ~1,270 candidates for one term. Measured on the real run: **758 candidates
without the cap, 501 with it — 33% suppressed**, all of it redundancy.

**Three fixes, TDD, each test written failing first** (`pipeline/src/pipeline/world_discovery.py`):
- `pair_family(max_objects_per_hit=2)` — one passage beside six interchangeable drachms is one
  research question. Max objects on a single (lexeme, ref) went from **6 to 2**.
- `deduplicate_hits()` — containment rather than Jaccard, because the duplicate pattern is quotation
  with extra framing; strips Hebrew points so vocalized and unvocalized copies collapse. Catches all
  four duplication patterns the review documented.
- `expand_with_neighbors()` / `neighbor_refs()` — **Shabbat 46a:7, the naphtha lamp, is now in the
  queue** and paired against the Ctesiphon ceramic lamp. 53 of the new refs sit on a daf the pilot had
  already touched but never looked beside.
- Plus `_contains` was changed from naive substring to word-boundary-anchored (see the new Gotcha).

**Config:** 6 → **16 families**, 17 → **90 lexemes** (80 pairable, 10 review-only). Every lexeme
carries its measured hit count and verdict inline; every homograph is kept as `pairable:false` rather
than deleted, following the `כד` precedent. Backup at `babylonian-talmud.json.pre-lexeme-backup`.

**Result:** 73 objects, 558 refs, **501 candidates across 16 families**. New families producing real
matches: `אנדרטא` × *Head of a king* × Sanhedrin 62a (the idolatry frame); `בקוביא` × *Die* ×
Shevuot 31a; `צינור` × *Drain pipe* × Bava Kamma 67a; `קמיע` × *Amulet inscribed in Middle Persian*.

**Two published findings were WRONG and are corrected.** A second measurement run (32 more terms,
145 total) overturned them: games was reported empty with a "do not invest" recommendation, but
`בקוביא` returns 34 where `קוביא` returned 3; and images-sculpture was reported as having no corpus
coverage, but `אנדרטא` returns 21 in exactly the idolatry frame that had been predicted. Both errors
had one cause — a single spelling or framing tested and generalised — and both were caught only
because the term had been flagged `weak-needs-variants` instead of closed. The JSON and report say
the verdicts were wrong rather than quietly patching them.

**Two defects I introduced and then found in my own output**, both now fixed and both recorded as
Gotchas: giving `כשפים` the museum term `bowl` crowded ten actual Amulet-case records out of the
amulets family (the shofar/horn generic-label trap, repeated); and `_contains` substring matching
harvested an *"Oval bowl … inhabited by birds"* into the equestrian family because `bit` appears
inside `inhabited`. Verified afterwards: **zero substring false positives remain** across all 73
selected objects.

**Verification:** 186 pipeline tests pass (was 173; 13 added). `npm run build` produces 42 pages.
World config validates clean. `data/approvals.json`, `data/claims.json` and
`site/src/data/pairings.json` are untouched.

**⚠️ The v1 review verdicts do NOT carry over.** The 17 shortlisted / 2 held / 89 rejected decisions
were written against v1 candidate ids, which no longer exist. The review artifacts remain valid as
research and as the record of *why* these fixes were made, but **the 501-candidate v2 queue is
entirely unreviewed**, and 10 of its 16 families have never been looked at by anyone.

**Still not done — the review's recommendation #3.** Findspot is ingested and reported but still not
*scored*. The Bactrian Kushano-Sasanian cup that the curatorial review explicitly rejected on
geography was selected again by this run. Until place scope is a scoring input, discovery keeps
re-proposing objects the review already ruled out. That is the highest-value remaining pipeline fix.

**Do not redo:** the three TDD fixes, the config rewrite, the 145-term measurement, or the two
corrections. **Do not** re-run discovery expecting the v1 ids back — take a backup first if you need
them; the v1 queue is archived at `data/worlds/babylonian-talmud-pilot-v1-archived.json`, which is what
the review JSON's candidate ids resolve against.

**Next:** implement findspot scoring, then re-run and review the v2 queue family by family — starting
with the ten families nobody has looked at.

### 2026-08-02 — Findspot becomes a scoring input, and the site stops implying a stale verdict (Claude)

Closed the review's recommendation #3, the last outstanding pipeline fix, and the two known-stale
site items. **No candidate, approval, assertion, citation, or link type was created or upgraded.**

**The defect, measured rather than assumed.** Place metadata was ingested and reported but never
scored, so every object in a family scored identically on geography. Measured directly: a lamp the
Met excavated at Ctesiphon in Mesopotamia and a lamp from Qasr-i Abu Nasr in Fars both scored
exactly **10**, and so did a Bactrian one. The pipeline could not express the single most important
distinction in the whole inventory.

**Four TDD tests written failing first**, then `FINDSPOT_SCORES` in `world_discovery.py`:
`bavli_region` +6 high / +4 medium, `ambiguous` +1, `unknown` and `other_recorded_place` 0,
`iranian_plateau` −4, `elsewhere` −8. Deliberately larger than the +4 Sasanian culture bonus, so
place outranks culture as the review asked. `assess_place` is *imported from* `world_inventory`
rather than reimplemented — one definition of place scope across both stages.

**Scoring alone did not fix it, and that is the finding worth keeping.** After re-running, the
Bactrian Kushano-Sasanian cup — the review's worked example — was *still in the queue* at score 2.
`select_diverse` promotes any object contributing an unrepresented museum term before it consults
score, so the cup returned as its family's only 'cup'. A fifth test reproduced that exact mechanism
(the first attempt at it passed for the wrong reason — the limit was reached before the cup was
ever considered — and was rewritten until it failed correctly). Objects with a negative findspot
score are now barred from the vocabulary pass. New Gotcha; it is easy to reintroduce.

**Result, v2 → v3:** 501 → **462 candidates**, 73 → **71 objects**, Bavli-region objects 29 → **33**,
`elsewhere` objects **1 → 0**. Eighteen objects with no recorded findspot were displaced by fifteen
excavated at Ctesiphon. Table vessels went from a mix of unprovenanced Cleveland silver plus the
Bactrian cup to **six Ctesiphon objects, all at score 16**. AIC 36673 — the Varahran II drachm the
handoff flags as unusable, recorded by AIC as *Greece* — dropped out on its own.

**Also now visible to a reviewer:** the report carries a "Findspot of the selected objects" section
with the per-scope counts and their score effect, and every object line states its findspot inline
("bavli region — Mesopotamia Ctesiphon"). Reviewing 462 candidates from JSON alone was not
realistic.

**Site (both stale items closed).** The review ledger now reads "All 108 candidates of the **first**
discovery queue," followed by the current queue's size, families, objects and Bavli-region count,
marked *none of those has been reviewed by anyone*; and `review.revisionNote` finally renders. Both
derive from the artifacts at build time through a new `research.currentQueue` in `bavli-research.js`
— no count is typed into a component.

**Verification.** 194 pipeline tests pass (was 186; 8 added, each seen failing first). `npm run
build` produces 42 pages. Browser QA *was* run this time, at 1280px and 375px: the new caveats span
the ledger full-width below the counts, no horizontal overflow at either size, no console errors.
`git diff --check` clean; `data/approvals.json`, `data/claims.json` and `site/src/data/pairings.json`
unmodified.

**Do not redo:** the findspot weights, the `select_diverse` geography bar, or the v3 run. The v2
queue and report are archived at `data/worlds/babylonian-talmud-pilot-v2-archived.json` and
`-report-v2-archived.md` if you need to diff against them.

**Next — and there is no cheap pipeline fix left to hide behind.** Every recommendation the v1
review made has landed. The 462-candidate v3 queue is entirely unreviewed and ten of its sixteen
families have never been looked at; review it family by family, starting with the 33 Bavli-region
objects. Running discovery again before that only grows an unread queue.

### 2026-08-02 — The v3 queue is reviewed, all 462 (Claude)

Executed `docs/prompts/2026-08-01-bavli-pilot-reviewer.md` against the findspot-scored v3 queue.
**16 shortlisted · 2 held · 444 rejected**, every candidate id adjudicated exactly once with five
independent scores, three analyses, and named unresolved questions.

**What was actually verified rather than assumed.** All **45** museum records behind the queue were
re-fetched live from the Met, Cleveland and AIC APIs: every one still exists, every one is
public-domain, every one has an image, none has been re-attributed. All **283** distinct passages
were fetched from Sefaria and read in Hebrew/Aramaic with the English only as an aid.

**Every recommendation is `parallel`. There is no `contextual` and no `direct`, because no scholarly
source was read this session.** The v1 review had verified and quoted Azarpay (ed.) 2001 on Sasanian
sealing practice; that citation was deliberately NOT carried over onto the stamp-seal lead, because
reusing a citation this reviewer had not read would break the rule the citation requirement exists to
enforce. Reading it is the clearest upgrade path in the file.

**The finding that reframes the project: the binding constraint has moved to the object side.** In v1
the recurring failure was lexical. Here, with the measured lexicon wired in, the corpus performed and
the collection did not — roughly **150 of the 444 rejections are rejections of the OBJECT, not the
passage**. The Bavli's best material on saddles, head ornaments, matting, needles, pens, incantation
vessels and money has nothing adequate in the bounded inventory. §7 of the report lists ten
acquisition targets; the two most precisely specified are a cast-metal kelila (Shabbat 59b:6 names
אֲנִיסְכָּא as against a woven one) and a Babylonian incantation bowl (Abaye's מָנָא, Sanhedrin
67b:11). **Adding more lexemes will no longer help. Adding objects will.**

**Volume is an inverse signal of value.** markets-money is the largest family — 76 candidates, one in
six — and produced **zero** shortlists: coin words are units of account in valuation arguments, not
objects. The four largest families yielded 4 shortlists from 216 candidates; lamps, tools and amulets
yielded 3 from 92.

**Findspot scoring, added hours earlier, paid for itself.** 11 of the 16 shortlisted leads rest on an
object excavated at Ctesiphon, and the Bactrian cup never reached the queue.

**The strongest five:** the Ctesiphon ceramic lamp × Shabbat 46a:7 (Rav Yehuda on the naphtha lamp —
a distinctively Mesopotamian fuel, and a passage the adjacency fix put in the queue for the first
time); the Ctesiphon ceramic stamp seal × Avodah Zarah 31a:10 (Rava describing a jar mouth smeared
with clay and stamped — the best object-to-operation fit in the queue, and the segment the retrieval
score had previously ranked *below* its abstract neighbour); the Ctesiphon spindle whorl × Megillah
14b:4 (Rav Nahman's proverb that a woman spins while she talks); the Ctesiphon amulet case × Shabbat
61a:16 (a container that makes the written/herbal distinction physical); and the 86 cm Ctesiphon
storage jar × Avodah Zarah 65a:9 (a hundred jars for a hundred perutot — the object supplies the unit
the wage prices).

**Five new pipeline defects found by reading the output, all now in Gotchas and ranked in §8:** prefix
string matching (`stand`→"standing", `mat`→"matching", `pen`→"Pendant" — 29 candidates); museum titles
describing depicted iconography rather than the object (coin "crown" and "sword" — 19 candidates);
`unknown` findspot outranking a recorded distant one, which rewards missing provenance; the generic
term `weight` harvesting a loom weight into the money family (the fourth instance of that trap); and
a Sefaria chapter colophon entering the queue as a candidate.

**⚠️ I destroyed the v1 review JSON** by writing the v3 review to the same untracked filename without
archiving first. The complete v1 *report* survives at `-review-report-v1-archived.md` and its 17
rendered leads at `-review-v1-rendered.html`; the per-candidate JSON for the 89 v1 rejections is gone.
It was superseded work whose ids resolved against an archived queue, but the loss was avoidable and
is now a Gotcha: nothing in `data/worlds/` is in git.

**Site:** the notebook derives from the review JSON at build time, so it now renders the v3 review
automatically — 16 research-question cards, the 2 holds, and a rewritten ledger. Both stale items
fixed earlier in the session are superseded by this and were updated again.

**Verification:** 194 pipeline tests pass. `npm run build` produces 42 pages; generated-HTML checks
confirm 16 question cards, both holds, 462/16/2/444 coverage, and zero unresolved object placeholders.
Mechanical validation of the review JSON: 462 unique ids matching the pilot exactly, coverage totals
summing, all scores integers 0–3, every non-shortlist carrying a null link type and empty assertion,
no `contextual`/`direct` without a citation. `git diff --check` clean. `data/approvals.json`,
`data/claims.json` and `site/src/data/pairings.json` untouched.

**Do not redo:** the 45 live record re-verifications, the 283 passage readings, the per-family
adjudication, or the five defect discoveries. **Do not re-run discovery before applying fixes 1–4 in
§8** — it would reproduce every one of those 48 defective candidates.

**Next:** Sam decides on the 16. Then apply the §8 fixes and pursue the §7 acquisition targets — in
that order, because more discovery against the same collection cannot produce better results.

### 2026-08-03 — Scholarly pass on the shortlist, and it changed the answers (Claude)

Sam asked whether the review had checked scholarship. It had not — stage 4 of the curator prompt was skipped
entirely, 0 sources across 462 decisions. This session ran a focused pass on the five leads where a
classification could plausibly change, and the result argues hard against ever skipping it again.

**Three works read in full and now cited:**
- Azarpay, Guitty (ed.). 2001. *Sasanian Seals from the Collection of the late Edward Gans at the University of
  California, Berkeley*. ECAI Publication, UC Berkeley. Open access, escholarship.org/uc/item/8ns6650c.
- Brunner, Christopher J. 1978. *Sasanian Stamp Seals in The Metropolitan Museum of Art*. MMA. Open access PDF
  at resources.metmuseum.org — **scanned, no text layer**; render pages to read it.
- Shaked, Shaul, James Nathan Ford & Siam Bhayro. 2013. *Aramaic Bowl Spells: Jewish Babylonian Aramaic Bowls,
  Volume One*. Brill. Full text on archive.org, greppable.

**Two upgrades to `contextual`.** Ring seal (Met 25.80) × Shabbat 60a:3, on Azarpay's account of the seal as a
commercial and administrative guarantee and Brunner's "omnipresence in legal and commercial functions" — which is
why a sealed ring is working equipment rather than jewellery. And the Ctesiphon amulet case × Shabbat 61a:16, on
Shaked/Ford/Bhayro: the bowls **self-designate as qmyʼ, the Bavli's own word**, from a root meaning to bind an
amulet to the arm, and spells were "normally executed by a professional" — precisely the מוּמְחֶה גַּבְרָא whose
expertise Rav Pappa establishes across clients rather than the amulet's own record.

**One downgrade, and it is the important one.** The review's best-rated lead was the Ctesiphon ceramic stamp seal
(Met 32.150.180) × Avodah Zarah 31a:10, Rava on a jar mouth smeared with clay and stamped. Azarpay *confirms the
practice* almost verbatim — clay impressed with a seal, tied over covered goods, broken only at use. But Brunner's
concordance shows the Met's Ctesiphon campaign produced only three seals — 32.150.194, .199, .201 — and
**32.150.180 is not among them**; ceramic is not even a material category in his taxonomy. The passage survives;
the pairing does not. It is now a `hold` whose fix is a re-pairing to a Brunner-catalogued sealstone, and all three
of those are in our inventory with open images.

**Which exposed a pipeline defect worth more than the lead.** All four Ctesiphon seals are titled "Stamp seal" and
score 16; `select_diverse`'s `seen_titles` collapses them to one and key order picked the ceramic outlier. The three
published sealstones were discarded *before scoring*. New Gotcha and now recommendation #0.

**A scholarly counterpoint worth publishing as one.** Rava holds a sealed ring is a man's ornament, an unsealed one
a woman's. Brunner writes of "a man or a woman's seal", and Gignoux & Gyselen devoted a study to women's Sasanian
seals (1989, identified, *not* read). The material record does not obviously support the gendered split.

**Honest limits.** Encyclopaedia Iranica 403s again, so the naphtha-fuel question — the best upgrade path for the
strongest lead — is still open. Naveh & Shaked 1985, Bohak 2007, Gignoux & Gyselen 1989 and any study of Iranian
loanwords in the Bavli were all unobtainable. **Eleven of the fifteen shortlisted leads have had no scholarly check
at all**, and the Middle Persian identifications (zarda, sanvarta, puzmekei, kamar, gushpanka) remain unverified.
Sam has offered to supply PDFs; the request list is in the final response and in §10 of the report.

**Verification:** 194 tests pass; 42 pages build; site renders 15 question cards, 2 contextual badges with expanded
source citations and working links, 3 holds; no console errors; no horizontal overflow. `git diff --check` clean.
`approvals.json`, `claims.json`, `pairings.json` untouched.

**Do not redo:** the three source readings, the Brunner concordance check, or the Iranica 403.

### 2026-08-03 — Naveh & Shaked read; the amulet lead becomes the best-supported in the project (Claude)

Sam supplied *Amulets and Magic Bowls: Aramaic Incantations of Late Antiquity*, 2nd ed. (Naveh & Shaked) — the
top item on the request list. It was read and it resolved three separate questions at once.

**What it establishes for Shabbat 61a:16 × Met 32.150.95 (Ctesiphon bronze amulet case):**
- **The object class.** p. 14: metal-sheet amulets of gold, silver, copper or lead were incised, then folded and
  rolled into a narrow strip and inserted into a metal container "reminiscent of a mezuza in shape", which could be
  worn on the body as a phylactery or hung in a house or a synagogue. The Met's case is that container. Dimensions
  corroborate: their Amulet 2 is a copper sheet c. 6 × 6 cm, which rolls to a strip a 6.3 cm case would hold.
- **The self-designation.** p. 48: the amulets open **qmyʼ tb, "a proper amulet"**. The objects use the Bavli's own
  word of themselves and claim their own validity in the first line — which reframes the sugya. Rav Pappa is not
  inventing a category; he is legislating how to test a claim the artefacts were already making.
- **The synagogue use, archaeologically.** p. 90: nineteen rolled bronze amulets from the apse of the Maʼon/Nirim
  synagogue.

Scores moved to object_type_fit 3, scholarly_support 2. It stays **`contextual`, not `direct`**, for a checkable
reason now recorded as a Gotcha: their Talmud index engages Shabbat 67b, 110a and 111b but **not Shabbat 61a-b**.

**The counter-fact matters as much as the support.** From the same page: metal-sheet amulets are mainly typical of
Syria, Palestine and Asia Minor and only "not entirely absent" from Mesopotamia and Iran, where the characteristic
written form is the inscribed earthenware bowl. So the Ctesiphon case is the *less* typical local form. That is now
in the assertion, and it strengthens the incantation-bowl acquisition target rather than weakening the lead.

**Also strengthened:** every Sanhedrin 67b:11 candidate now carries this citation for the collection gap — the bowls
are the Mesopotamian form and this project's bounded inventory holds none.

**Verification:** 194 tests pass; 42 pages build; the site renders 15 cards, 2 contextual badges, 3 holds, and the
amulet card's expanded source block shows the Naveh & Shaked citation with page references. `git diff --check` clean.
`approvals.json`, `claims.json`, `pairings.json` untouched. Report §9 and §10 regenerated from the template, so the
counts derive rather than being typed (an earlier hand-edit had been silently reverted by re-running the generator —
edit `report`-generating templates, not their output).

**Still wanted, in priority order:** a study of Iranian loanwords in the Bavli (five leads rest on unverified Middle
Persian: kamar, zarda, sanvarta, puzmekei, gushpanka); Encyclopaedia Iranica "Lighting Equipment and Heating Fuel"
or any source on naphtha as a Mesopotamian lamp fuel (the strongest lead, Shabbat 46a:7, still has no support);
Bohak, *Ancient Jewish Magic* (2007); Gignoux & Gyselen, "Sceaux de femmes à l'époque sassanide" (1989).

### 2026-08-03 — Bohak read; the amulet lead reaches scholarly_support 3 and stops there (Claude)

Sam supplied Bohak, *Ancient Jewish Magic: A History* (CUP). It is the only work located in this whole project that
**discusses the sugya itself**, and reading it settled both how strong the amulet lead is and exactly why it cannot
be `direct`.

**What Bohak establishes (pp. 370-373, chapter "Magic and magicians in rabbinic literature"):**
- p. 370 — the Mishnah's *min ha-mumḥe* is ambiguous between "made by an approved person" and "itself approved", and
  "both meanings are analyzed in the talmudic discussions of this ruling". That ambiguity is precisely Rav Pappa's
  argument at Shabbat 61a:14 and 61b:4-5, which this review had identified from the Hebrew alone.
- p. 371 — the criterion is that an approved amulet "healed three times"; the rabbis neither monopolise nor regulate
  amulet production and defer to professional physicians, so the question is "not a religious question but a medical
  one".
- p. 372 — **the load-bearing point:** an approved amulet's contents "remained unknown, rolled up or folded and tucked
  neatly in a tube or a pouch", and there is no rabbinic practice of unrolling a suspect amulet to inspect it. The
  tube is why the halakhic test could only ever be an outcome test. That makes Met 32.150.95 the *precondition* of the
  argument, not an illustration of it.
- p. 373 — "amulets of roots", "amulets of herbs" and "amulets of writing" are recognised rabbinic categories, and the
  sources discuss "the different materials of their containers". This retires an open question from the earlier round.

**Score moved to scholarly_support 3** (scholarship explicitly connects the textual problem to this material
evidence). **Link type stays `contextual`.** `direct` requires the source to discuss the passage *and* this specific
object or an archaeological group containing it; Bohak discusses the passage and the object class plus the Palestinian
Nirim cache, and never touches Ctesiphon or Mesopotamian amulet cases. Recorded as a Gotcha so no future agent
upgrades it on the strength of how good the evidence feels.

**Five works have now been read across the two scholarly rounds** (Azarpay 2001, Brunner 1978, Shaked/Ford/Bhayro
2013, Naveh & Shaked 2nd ed., Bohak 2008/2011). All are cited with page numbers in the review JSON and §10 of the
report.

**Verification:** 194 tests pass; 42 pages build; the amulet card renders three source citations; 15 cards, 2
contextual badges, 3 holds; `git diff --check` clean; approvals/claims/pairings untouched.

**Still wanted, unchanged and now the whole remaining list:** a study of Iranian loanwords in the Bavli (five leads
rest on unverified Middle Persian — kamar, zarda, sanvarta, puzmekei, gushpanka); anything on naphtha as a
Mesopotamian lamp fuel (Shabbat 46a:7, the strongest lead, still has zero support — Iranica 403s); Gignoux & Gyselen
1989 on women's Sasanian seals. **Eleven of the fifteen shortlisted leads still have no scholarly check at all** —
the two rounds covered seals and amulets only.

### 2026-08-03 — Met date repair, six pipeline fixes, v4 queue; the #1 collection gap turns out to have been a bug (Claude)

Sam could not obtain the remaining books, so the scholarly pass closed at five works. Asked for next steps, I first
tested the v3 review's central claim — "the binding constraint has moved to the object side" — by querying the local
156k-object DB for the objects the review said were missing. **The most important one was there all along.**

**The finding.** The Met's own API returns `objectBeginDate: 5, objectEndDate: 5` for "ca. 5th–6th century CE" — the
ordinal encoded as a literal year. It gets "ca. 3rd–7th century CE" right (200–699), so the fault is per-record. Our
`met._year()` faithfully read their numbers, so the error is theirs; the consequence was ours. **2,298 Met records
were affected; 1,675 were repairable; 579 fall inside the Bavli's 224–651 window once corrected.** Among them: **four
Met incantation bowls** — the object class the v3 review named as the single most important missing one (Abaye's
מָנָא, Sanhedrin 67b:11), reported as "the bounded inventory contains none".

**Six fixes, all TDD, each test written failing first (206 tests, was 194):**
1. `met.resolve_years()` / `century_span()` — believe the display string when the museum's numerics are plainly the
   ordinal. Conservative: never overwrites a plausible numeric range, never touches BCE.
2. `_contains` now anchors BOTH ends with an optional plural suffix. Kills `stand`→"standing", `mat`→"matching",
   `pen`→"Pendant".
3. `_naming_part` — a museum title names the object before the first colon and describes its imagery after. Kills the
   coin "Wearing Crown" and "holding sword" matches.
4. `select_diverse` keys diversity on (title signature, **medium**) — recovers the three Brunner-catalogued Ctesiphon
   sealstones the title-only key had discarded.
5. `is_structural_segment` / `drop_structural_segments` — drops chapter colophons like הדרן עלך חלון.
6. Findspot specificity: `iranian_plateau` at country-level only → −2, at a named findspot → −4. **`elsewhere` is
   deliberately NOT softened** — doing so readmitted the AIC Varahran II drachm that AIC records as Greek. There is a
   regression test for exactly that.

**Database repaired in place.** 1,675 Met rows updated via `met.resolve_years`; backup at `data/objects.db.pre-date-repair`.
A fresh `ingest --source met` would now produce the same values, so the repair is equivalent, not a divergence.

**Result: inventory 716 → 1042 catalog groups; discovery v4 = 451 candidates, 39 Bavli-region objects, 0 `elsewhere`.**
Both reviewed gaps closed: the three published Ctesiphon sealstones are in the seals family, and **two incantation
bowls now pair with Sanhedrin 67b:11 and with the whole Shabbat 61a-b קמיע sugya at score 20 — the highest in the
queue.**

**⚠️ NEW PROBLEM, and the next decision.** Adding higher-scoring objects **evicted three already-reviewed pairings**
under the `max_objects_per_hit=2` cap, tie-broken arbitrarily by `object.key`. 15 of 18 reviewed verdicts still
resolve; three do not:
- `met:322406 × Shabbat 43a:1` (bowl inverted over a lamp) — displaced by the two incantation bowls at equal score. An
  incantation bowl is a *worse* fit for that ruling than a plain ceramic bowl, so this is a semantic loss, not a gain.
  Root cause is the generic-term trap again: `bowl` matches "Incantation **bowl**", pulling magical objects into
  table-vessels.
- `met:322538 Ring seal × Shabbat 60a:3` — a **`contextual`** lead; its object left the queue entirely, outscored 16–11
  by the Ctesiphon sealstones.
- `met:322408 Amulet case × Shabbat 61a:16` — the project's **best-supported lead** (scholarly_support 3, Bohak +
  Naveh & Shaked); displaced by the bowls at 20 vs 16.

**Recommended fix, not yet built:** make reviewed pairings sticky — `pair_family` should accept a set of
already-adjudicated candidate ids that bypass the fan-out cap. This project has now invalidated review work on every
re-run (v1→v2→v3→v4); that is the structural cause and it is worth fixing before the next run. Secondarily, stop
`bowl` claiming incantation bowls for table-vessels.

**Verification:** 206 tests pass; 42 pages build; `git diff --check` clean; `approvals.json`, `claims.json`,
`pairings.json` untouched. The review JSON still describes v3 and has NOT been re-pointed at v4 — do that only
after deciding the stickiness question, or the three displaced verdicts will silently become unresolvable.

**Do not redo:** the DB date diagnosis, the repair, the six fixes, or the v4 run.

### 2026-08-03 — Sticky reviews, the delta reviewed, and the bowls land (Claude)

Continuation of the same session at Sam's discretion. Three fixes, the v5/v6 re-runs, and adjudication of the
130 new candidates.

**Two more pipeline fixes, TDD (209 tests, was 206):**
7. **Sticky reviewed pairings.** `pair_family(reviewed=...)` and `select_diverse(reviewed_keys=...)` sort adjudicated
   pairings first, so the fan-out cap still bounds the queue but can no longer choose which reviewed pairing to throw
   away. `cli._load_reviewed()` reads the review artifact back in. This is the structural fix for the failure that has
   cost this project review work on **every** iteration — v4 alone silently evicted three verdicts including two of
   the `contextual` leads. After the fix: **18/18, then 21/21, reviewed verdicts resolve.**
8. **`ObjectFamily.exclude_terms`,** a config-level lever for the generic-term trap, which has now bitten six times.
   Two uses: `table-vessels` excludes "incantation bowl" (so `bowl` stops pulling magical vessels into tableware, which
   had displaced the plain Ctesiphon bowl from the ruling about inverting one over a lamp), and `amulets-ritual`
   excludes "Mandaic".

**The Mandaic exclusion is a curatorial decision, not a technical one.** Met 32.150.89 and 32.150.90 are both
Ctesiphon incantation bowls of the same date; one is inscribed in **Mandaic**, one in **Aramaic**. Mandaic bowls are
the product of the Mandaean religious community — a different religion with its own scripture and priesthood, treated
as a separate corpus by Naveh & Shaked and by Shaked/Ford/Bhayro. Tie-breaking by object key had put the Mandaean bowl
ahead of the Jewish Aramaic one for Shabbat 61a:16. **Never let Mandaean ritual material illustrate a rabbinic
ruling.** The Mandaic bowl remains in the inventory as comparative evidence and is worth publishing later as an
explicit comparison — but not as a pairing.

**Delta reviewed: 130 new candidates → 4 shortlists, 126 rejects** (then +1 shortlist after the Mandaic fix).

**The four new shortlists, and two of them close gaps this review itself had named:**
- **Incantation bowl (Aramaic, Ctesiphon) × Sanhedrin 67b:11**, `contextual`. Abaye divides magic by whether the
  practitioner insists on a particular מָנָא. The vessel the review said did not exist.
- **Incantation bowl × Shabbat 61a:16**, `contextual`, scholarly_support 3. Shortlisted *alongside* the amulet case:
  the case is the container of a written amulet, the bowl is a written amulet that calls itself qmyʼ.
- **Stamp seal, glass, Brunner cat. 204 × Avodah Zarah 31a:10**, `contextual`. The re-pairing the earlier hold
  specified; the ceramic 32.150.180 is now `reject`, superseded.
- **Window roundel × Eruvin 76b:7**, `parallel`. 62 cm stucco closure from Ctesiphon against a rule fixing a window at
  four handbreadths square — and it shows the shape the rule omits: a round screen, not a square one.
- **Palette × Shabbat 109a:1** (פוך), `parallel`. Rabbi Yohanan on what kohl actually did to the eye. Same palette as
  the kilor lead; the convergence is the point, though both speaker and object are non-Babylonian.

**New lexical finding: `סרק` is a three-way homograph** — rouge, but also *barren* of a tree (אִילַן סְרָק, Bava
Batra 27b:15, Bava Kamma 91b:20-21) and *combed* of flax (פִּשְׁתָּן סְרָק, Bekhorot 29b:11). Four of five sampled
refs were the wrong sense. Mark review-only.

**Generic terms still to remove from the config** (code cannot fix these — only config): bare `stand` from שולחן
(matched a 42 cm lamp stand as a table), bare `clay` from טיט (matched a 1.8 cm clay *sealing* as mortar), `pin` from
מחט (a needle has an eye; Shabbat 123a:12 turns on that).

**Refined gap:** the weapons family finally has two real swords, but both are prestige objects (gold over wood; silver
scabbard) recorded only to country-level "Iran". Rejected on register and provenance — the family still wants an
ordinary weapon with a Mesopotamian findspot.

**Coverage is now structurally honest.** `coverage` describes the **current queue only** and sums to 457. The 136
verdicts on archived candidate ids are retained under `superseded_decisions` and every decision carries
`in_current_queue`, so the count can never again silently mix work on a queue that no longer exists.

**Verification:** 209 tests pass. `npm run build` → 42 pages. Site renders 20 question cards, 5 contextual badges,
2 holds; **all 18 remote museum images return HTTP 200** (checked directly, since the browser pane reported one
mid-load); no console errors; no horizontal overflow. `git diff --check` clean. `approvals.json`, `claims.json`,
`pairings.json` untouched — nothing promoted.

**Do not redo:** the sticky-review mechanism, the two exclude_terms decisions, the delta adjudication, or the
`סרק` homograph measurement.

**Next:** Sam's editorial decision on the 20. Then remove the three generic terms above and re-run — that is a small,
well-specified change, and stickiness now means it will not cost the review work again.

### 2026-08-03 — Generic terms purged; first re-run in project history that cost no review work (Claude)

Sam asked for the three generic museum terms to be removed and discovery re-run.

**Removed from `data/worlds/babylonian-talmud.json`** (backup: `.pre-generic-term-purge`), each with an inline note
recording what it had matched:
- bare **`stand`** from `שולחן` — had matched a 42 cm bronze lamp stand, a plain stand, and a ceramic bread stand as
  *tables*;
- bare **`clay`** from `טיט` — had matched a 1.8 cm clay **sealing** as building mortar;
- **`pin`** from `מחט` — a pin has no eye, and Shabbat 123a:12 turns on exactly that.

**Result: 457 → 438 candidates.** Five objects left families they never belonged to (both Pins out of tools-crafts,
`Stand` and `Ceramic bread stand` out of furniture-household, `Sealing` out of architecture-building); one object,
`Wall decoration with geometric design`, returned to architecture as a slot opened. **Zero new unreviewed candidates** —
the seven re-appearing ids all already carried verdicts — so no re-adjudication was needed.

**All 22 adjudicated verdicts survived. That is the first discovery re-run in this project's history that destroyed no
review work**, and it is the sticky-review mechanism doing exactly what it was built for.

Coverage is now **438/438 — 20 shortlisted · 2 held · 416 rejected**, 5 `contextual` / 15 `parallel` / 0 `direct`.
Still one generic term standing, worth watching: `tool or implement` on `מחט`, a normalized type string that has not
yet matched anything.

**A process failure, and the guard built for it.** The session temp directory was cleared by a tmp cleaner partway
through, taking the review-report generator with it while the report itself stayed in the repo. Nothing durable was
lost — the review JSON, inventory, queue and archives are all in `data/worlds/` — but it exposed that the report's
derived numbers had no link to their source. Added
**`pipeline/tests/test_review_report_consistency.py`** (5 tests): every current candidate has exactly one verdict, the
review and queue agree on which candidates exist, coverage totals sum to the queue, the report's headline matches the
JSON, no `contextual`/`direct` lacks a citation, and only shortlisted candidates carry a link type. These would have
caught both this drift and the earlier silent revert of a hand edit.

**Verification:** 214 tests pass (was 209; 5 added). `npm run build` → 42 pages; site renders 20 cards, 5 contextual
badges, 2 holds, ledger reading 438/20/2/416. `git diff --check` clean. `approvals.json`, `claims.json`,
`pairings.json` untouched.

**Do not redo:** the generic-term purge or the v7 run. **Do not** rebuild a report generator under /tmp.

**Next:** Sam's editorial decision on the 20 shortlisted leads is the only thing outstanding. Everything the pipeline
side can usefully do without new objects or new scholarship has now been done.

### 2026-08-23 — Sam delegates ownership; CEO session: scholarship pass, editorial decisions, publication path, Bridge Path B (ox-alpha)

Sam instructed this agent to act as project owner ("you own it… don't ask me questions"), for fun on his
side but real on the agent's. Three hard lines were declared and held: no API keys in Sam's name, no
deployment attempts, no evidence-label inflation.

**Four parallel workstreams, file scopes partitioned to avoid conflicts:**

1. **Open-access scholarship prospector** (research-only subagent). Read in full: **Ehsani-Chombeli
   2025** (*Language Studies* 15(2)) — verifies גושפנקא = MP *gushpanqā*, signet ring; **Minov 2021**
   (*Entangled Religions* 12) — corroborates from the Mesopotamian side that worn metal amulets are
   literarily attested but archaeologically near-absent there; **Kossowska-Janik 2016** (*Ethnobiology
   Letters* 7) — first OA treatment of Sasanian spindle whorls as a class; **Bivar** on the Dēn
   iconography — women owned seals in their own names. Honest nulls: nothing OA connects Shabbat 46a:7
   to naphtha-as-Babylonian-fuel; no OA full text of Gignoux & Gyselen 1989 or Shaked 1994
   (*Irano-Judaica* III); kamar/zarda/sanvarta/puzmekei remain unverified. All six sources appended to
   the relevant decisions in the review JSON with explicit limits recorded.
2. **Editorial decisions** (made by this agent under delegation): **13 of 20 shortlisted leads APPROVED**
   (5 contextual incl. both amulet leads at ss=3 and both seal leads; 8 parallel, all Ctesiphon objects),
   7 retained as research questions (Fars-only objects, unestablished object functions, or blocked on
   museum queries), 2 holds unchanged. Criteria and per-lead rationale:
   `docs/decisions/2026-08-23-bavli-editorial-decisions.md`; machine record: `editorial_decision` fields
   + `editorial` block in `data/worlds/babylonian-talmud-review.json`. Applied via a one-shot script kept
   at `docs/decisions/2026-08-23_apply_editorial.py` for auditability.
3. **Publication path built by a code subagent**: new `pipeline world-build` command +
   `pipeline/src/pipeline/world_build.py`. Reads approvals ONLY from the review JSON's
   `editorial_decision` fields (no duplicated list), rights gate first (reuses
   `PublicationRightsError`), contextual-without-citation refuses (reuses `UnsupportedClaimError`),
   deterministic output, offline mode. Compiled: `site/src/data/world-pairings.json`, 13 pairings,
   byte-identical re-run. Site: new `ApprovedPairings.astro` section above the research questions;
   research-question cards untouched and still labelled unapproved. Objects/Texts collection surfaces
   deliberately NOT extended yet — that is a real IA decision, flagged not snuck in.
4. **Bridge Path B built by a second code subagent**: OpenAlex client, OpenAlex→Unpaywall resolution,
   gazetteer-vs-text prospecting (always emits `promoted: False`; promotion is human-only), JSONL
   coverage log whose `verdict()` honestly recommends deleting Path B at ≥50 runs with <2% promotion.
   First real smoke run: 0% promotion, recorded as such. Found that plan Task 7 had silently never
   landed (handoff said "Path A CLI built" but scholarship clients did not exist).

**Also:** site QA subagent fixed four accessibility defect classes (AA contrast on tiny text ×3,
aria-label-on-div → role="group", layer-list chips → role=list/listitem, EvidenceBadge tooltip meaning
now also sr-only text). Its one open find — Met 32.150.15's dead image URL — was investigated live this
session: the Met object API is currently degraded to all-null fields (HTTP 200), so the replacement
image could NOT be confirmed; documented in Pending actions rather than hand-patched.

**Verification:** 264 pipeline tests pass (214 → 245 after Path B → 264 after world-build), each new
test written failing first per the subagents' reports. `npm run build` produces 42 pages; generated HTML
verified: 1 approved section, 13 cards, badge split exactly 5 contextual / 8 parallel matching the review
JSON, 20 research-question cards unchanged. Inventory refresh re-ran clean (1042 groups). The editorial
script ran twice due to a substring-matching bug caught by its own assertion (sources dedup-guarded).
Browser visual QA NOT run (workflow requires explicit request). `approvals.json`, `claims.json`,
`pairings.json` untouched. Nothing deployed.

**Landmines:** Met API all-null degradation (new Gotcha); met:322405 intentionally appears in two
approved pairings — do not dedupe; the approval list must never be duplicated outside the review JSON.

**Do not redo:** the scholarship searches (nulls included), the editorial adjudication, the world-build
compiler, Bridge Path B, or the inventory refresh.

**Next:** deployment target choice (Sam); Objects/Texts collection integration for world pairings (IA
decision); pursue §7 acquisition targets; Shaked 1994 + Gignoux & Gyselen 1989 PDFs are the top
scholarly asks.

### 2026-08-23 — GitHub Pages deployment wired; site made base-path-aware (ox-alpha)

Continuation of the CEO session. Sam chose GitHub Pages as the deployment target and confirmed he
has a GitHub account. No `gh` CLI exists on this machine, so the repo itself cannot be created by an
agent — the workflow is fully built and Sam runs exactly two commands.

**What changed:**
- **Base-path awareness.** The site previously assumed root serving. Added `site/src/lib/base.js`
  (`withBase()`, driven by `import.meta.env.BASE_URL`); applied it to the header nav, wordmark,
  og-image fallback, all static hrefs on the homepage, all template-literal links in seven components/
  pages, and centrally in `collection.js` (`objectPath`, `textPath`). `astro.config.mjs` now reads
  `BASE_PATH` alongside `SITE_URL`.
- **`.github/workflows/deploy.yml`** — on push to `main`: compute `https://<owner>.github.io/<repo>`
  + `/repo` base from the event payload (empty base if the repo IS `<owner>.github.io`), build with
  those env vars, `configure-pages@v5` with `enablement: true` (so no manual Pages toggle is needed),
  upload + deploy artifacts. `weekly.yml`'s push of a refreshed pairings.json re-triggers it.

**Verification:** plain build → 42 pages, root-relative links unchanged (`href="/worlds/"`). Subpath
build with `SITE_URL=https://samtest.github.io/material-midrash BASE_PATH=/material-midrash` → canonical
and og:image carry the subpath, every internal link and asset is prefixed, and an anchor-level link
check across all 42 generated pages found 0 broken internal links. One real bug caught by the subpath
build: a TypeScript annotation in `base.js` that esbuild rejects (fixed), and `objectPath`/`textPath`
were initially missed until the dist grep exposed them — the check script is what proves coverage.
Pipeline tests untouched: still 264 passing.

**Do not redo:** the withBase refactor or the deploy workflow. If the deployed site shows unstyled
content, suspect a future component adding a raw root-relative href — the README documents the
convention.

**Next:** Sam creates the empty repo and pushes (commands in README "Deploying to GitHub Pages").

### 2026-08-23 — Inventory sub-family refinement (ox-alpha)

**What changed and why.** ~70 generic "jewelry" and ~30 generic "architecture" catalog groups (plus
smaller pockets in tools/weapons/medicine/games/images) could not be joined to the world config's
lexemes because nothing sub-typed them. Added `classify_subfamily` to
`pipeline/src/pipeline/world_inventory.py`: a deterministic, table-driven mapping
(`_SUBFAMILY_RULES`, keyed by parent family slug) that refines an object WITHIN its already-assigned
family using object_name + the pre-colon naming part of title + classification, with medium consulted
only where a rule declares it (stucco). Each object payload gains one new field, `sub_family` (null =
falls back to the parent family unchanged); family entries gain `sub_families` counts;
`stats.sub_typed_groups` added; the report's family table gained a "Most common sub-families" column.
Parent families, place assessment, findspot scoring, world_discovery.py, site/src, docs/, review JSON,
and the pilot queue were NOT touched.

**Delta:** 253 of 1042 groups gained a sub-family — personal-adornment 95 (bead 28, pendant 14,
button 13, pin 12, ring 8, bracelet 6, buckle 5, earring 4, necklace 3, inlay 2), images-sculpture 61
(relief 45, sculpture 4, figurine 3…), architecture 38 (stucco relief 28, moulding 2, window 2,
wall painting 2, brick/column/pipe/frieze 1 each), tools-work 30, weapons-armor 16, medicine-grooming 8,
games-play 5.

**Payoff (62 groups now join a configured lexeme BY THEIR OWN TYPE):** pendant×14→קמיע amulet terms
(pairable); bracelet×6→אצעדה; buckle×5→קמרא/המיינא dress-personal (cross-family join, previously
structurally invisible); statue/sculpture records→אנדרטא/צלם; dropper×3→שפופרת; glazed brick→טיט;
colonette→אכסדרה; drain pipe→צינור; grill/window screen→חלון; die→בקוביא; loom weight/whorl→כיתנא/פילכא.
Review-only joins: ring×8→טבעת, mirror×3→מראה, necklace→קטלא, head×2→פרצוף. **No matching lexeme
(honest gap): stucco relief 28, relief 45, bead 28, button 13, pin 12, arrowhead 12, handle 12,
earring 4, chessman 3, figurine 3, mosaic 2 and others (~148 groups).** Also surfaced pre-existing
matcher false positives worth knowing: כותל 'wall' matches "Wall decoration…" titles, and markets-money
'weight' matches "Loom weight" — not counted as payoff.

**Offline-regen caveat (important):** plain `--offline` regen gives **1043** groups because it cannot
re-run the live rights gate (met:322960 stays in) and drops met:327528's refresh-failure flag. The
regen script carried both documented exceptions forward explicitly (322960 excluded as rights_removed,
327528 passed as refresh_failures) to keep census parity with v2. Pre-change artifacts archived as
`babylonian-talmud-inventory-v2-pre-subfamily-archived.{json,md}`.

**Verification status: all verified by run, not assertion.** TDD followed: 7 new tests written and
confirmed failing before implementation. Full diff of new vs archived JSON proves group keys identical
(1042), every place triple byte-identical, every pre-existing field value identical, all stats equal,
and `sub_family` the only addition. Final suite: **271 passing** (was 264). Report regenerated and
inspected.

**Do not redo:** the offline-gate carry-forward above; the statue/sculpture rule split (a chess piece
whose museum object_name is "Sculpture" must stay `sculpture`, not `statue`); do not use dimensions in
classification rules (Met single-dimension ambiguity, 32.150.231).

**Next agent:** if you add lexemes, the no-match list above is the priority order — start from beads/
buttons/pins only with SPECIFIC terms after testing inflected forms, per the generic-term gotchas.

### 2026-08-23 — Collections integration, inventory sub-typing, Europeana probe, launch hygiene (ox-alpha)

CEO session continuation ("keep going"). Three parallel agents plus direct work; file scopes partitioned.

**1. Approved pairings became first-class public records (site agent).** The 13 approved world
pairings now compile through `collection.js` into real Objects and Texts records: 12 object pages
(met:322405 deduped to one record listing both its passages) + 12 text pages. Every new record renders
rights label, credit, museum URL, findspot, evidence badge, assertion, citations for contextual leads,
and bidirectional links to its paired record and the Bavli world page. Explore index grew to 49 records;
homepage gained an approved-objects entrance. **Pages: 42 → 66.** A `mergeRecords()` guard fails the
build loudly on any slug collision instead of overwriting. Verification: anchor-level link check across
all generated HTML — 1,117 references, 0 broken; both build modes verified.

**2. Inventory sub-typing (pipeline agent).** New deterministic table-driven `classify_subfamily` in
`world_inventory.py`: 253 of 1042 groups gained a sub-family (beads 28, pendants 14, buttons 13, pins 12,
rings 8, bracelets 6…). Payoff analysis: **62 groups are now reachable by configured lexemes by their own
type** (pendants→קמיע, bracelets→אצעדה, buckles→קמרא, die→בקוביא, whorl→פילכא, glazed brick→טיט…);
~148 remain lexeme-less — recorded as findings, not failures. Regenerated offline with byte-identical
group keys, place triples, and all pre-existing fields; `sub_family` is the only addition. Pre-change copy
archived (`-v2-pre-subfamily-archived.*`). Tests 264 → **271**.

**3. Europeana Sasanian probe (research agent).** ~30 multilingual filtered queries, 25 full records
opened. **Verdict: do NOT build a Europeana ingest path** — the big Near Eastern holders (BM, Louvre,
Vorderasiatisches, Penn) are thin-to-absent from its open-image pool; hits are dominated by European
material and metadata voids. Full report: `docs/research/europeana-sasanian-probe.md`. Two manual finds:
a Humboldt **stamped mudbrick from Iraq, CC BY-SA 4.0** (the exact class the glazed-brick lead lacks) and
a Wellcome **Mandaic bowl, CC BY 4.0** — comparative evidence ONLY (Mandaic invariant applies); verify
attribution at source before either is used anywhere.

**4. Canonical-URL bug fixed + launch hygiene (this agent).** In subpath builds, canonical URLs were
inconsistent — some pages dropped the base entirely because `new URL(rootRelativePath, Astro.site)`
discards `Astro.site`'s subpath, AND `Astro.url.pathname` includes base on some pages but not others
(homepage arrives trailing-slashless). BaseLayout now normalizes: strip any base prefix (exact or
slash-suffixed match), re-apply exactly one via `withBase`, resolve against the bare origin. Verified:
correct single-prefixed canonicals on index/about/world/object pages; plain mode still omits canonicals.
Also added `favicon.svg` (lamp motif, linked in head) and `robots.txt`. Final state: **66 pages, 0 broken
anchors, 271 tests passing**, both build modes green.

**⚠️ NEW INVARIANT — the discovery queue is now load-bearing for approvals.** The 13 approved pairings'
candidate ids live in the review JSON and resolve against the v7 queue. Re-running `world-discover`
would regenerate ids and silently orphan the approvals (sticky reviews protect *reviewed* verdicts in
the review file, but the editorial decisions reference specific candidate ids). Do not re-run discovery
until new objects are actually ingested, and then carry the editorial decisions forward deliberately.
Two known matcher false positives to fix in that future cycle: כותל 'wall' ↔ "Wall decoration…" and
'weight' ↔ "Loom weight" (both found by the sub-typing agent).

**Do not redo:** the Europeana probe (null result is final), the sub-family classification, the
collections integration, or the canonical fix.

**Next:** Sam pushes → site deploys itself. Then: ingest new objects (Humboldt brick via manual record?
Náprstek drachms?), fix the two matcher false positives as part of the next discovery cycle, extend the
world-build/collection pattern when Meiri/Rambam worlds mature.

### 2026-08-23 — Rambam world scoped; manual ingest built; the ten provisional pairings adjudicated (ox-alpha)

CEO session continuation. Three workstreams.

**1. Rambam world scoping dossier** (`docs/research/rambam-world-scoping.md`, research agent). The
decisive finding: **Princeton Geniza Project publishes open CSVs on GitHub — 36,191 documents with
IIIF manifest links, no key — and 900 documents mention Maimonides**, including his autograph
responsum (PGPID 458). Rights split: Cambridge T-S (the famous autographs) is research-only, but
**JTS via Princeton Figgy is CC0** (7,731 fragments, verified on live manifests); Bodleian BY-NC.
Museum side measured against our own DB: Met glass coin weights 84 in-window, tiraz Cleveland 91 +
Met 34, inkwells/pen boxes 57. Corpus side: two Sefaria defects measured (bare MT filter pulls
commentary apparatus; Guide Hebrew search returned 0). **Recommendation: build now, behind
deployment; first move is a PGP document-ingest adapter + one prototype family (scribal culture:
JTS CC0 fragments × Hilkhot Tefillin × Met inkwells). Needs one editorial decision from Sam: a
`documentary` evidence tier — a Geniza letter is not "scholarship" and cannot be `direct` under
current definitions, but it is stronger than any `contextual` citation we have.**

**2. Manual-records ingest path + the Humboldt brick** (pipeline agent, TDD). New
`ingest --source manual --input <jsonl>` (`pipeline/src/pipeline/sources/manual.py`,
`ManualManifestError` lists ALL problems with line numbers, rights-tier/license consistency checks,
idempotent upsert, `notes` column added additively). The Humboldt stamped mudbrick was verified LIVE
against Europeana + IIIF: identity ✓ (Lehmziegel m. Siegel, Inv. 076.82), place ✓ (country-level
Iraq only), image ✓ (200), license ✓ CC BY-SA 4.0 with verbatim attribution string — **but it
carries NO date and NO culture anywhere in its records. It was therefore NOT given Sasanian dates**
(no-fabrication rule) and so does not yet enter the Bavli census: 1042 → 1042 until an honest date
exists. The record sits ingested and correctly place-scoped (`bavli_region`, medium confidence,
verified against `assess_place`) waiting only for a date. Getting one is a new Sam action: ask
Humboldt's Mediathek or find a published parallel-dated comparison. Tests 271 → **288**.

**3. Editorial review of the ten provisional concept pairings** (this agent;
`docs/decisions/2026-08-23-concept-pairing-review.md`). Live verification: all three Cleveland
objects confirmed via API (titles/dates/CC0 match), both shofars confirmed at Europeana (PDM 1.0),
all five Met images return 200 despite the Met API being fully down today (whole endpoints 404 —
second distinct failure mode this week; do not confuse with data withdrawal). All ten assertions are
honest modest parallels. **KEEP all ten**, now marked `editorial_status: reviewed-keep` per entry.
Added `Rijksmuseum, Amsterdam` credit lines to the two shofar candidate records and rebuilt site
data. ⚠️ Recorded limitation: a future `candidates` regen will drop those credits unless
`europeana.py` defaults them from `dataProvider` — flagged before anyone re-runs candidates.

**Verification:** 288 tests pass; plain build 66 pages, anchor-level link check 0 broken.
Subpath mode unaffected by today's changes except BaseLayout (already verified both modes).
Nothing deployed; nothing pushed.

**Do not redo:** the Geniza landscape survey, the brick's license verification, or the ten-pairing
review.

**Next:** Sam decides on the proposed `documentary` evidence tier (unlocks the Rambam build) and
asks Humboldt for a brick date (unlocks its entry to the Bavli census). Pipeline next cycle:
europeana.py credit defaults, matcher false-positive fixes (כותל, weight), then the discovery re-run
with sub-families wired in once new objects land.

### 2026-08-23 — Rambam world stood up: config + live inventory census + audit (ox-alpha)

Second textual world configured and its museum-side census harvested. Configuration + harvest +
reporting only; **zero pipeline code changed**.

**What was done:**
1. **`data/worlds/rambam.json`** — validates clean: material band 969–1250 (biography 1138–1204
   noted in-file), 22 culture terms, 16 target-place terms (Andalusian cities named specifically,
   never bare "Spain"; Coptic and Palestine deliberately out of perimeter, both documented), 15
   corpus filters (14 MT Sefarim + Iggerot — every one probed live through
   `pipeline.sefaria.search_corpus` first), 10 families / 31 lexemes. Every lexeme note states its
   honest status: UNMEASURED PROPOSAL, dossier raw count with commentary-contamination caveat, or
   measured zero kept visible (דרהם = 0 is itself a finding). `boundary_of_claims` carries twelve
   explicit notes: Temple-vocabulary exclusion (the מנורה trap transfers verbatim), Guide-Hebrew
   unresolved, commentary contamination designed around, Geniza documents not yet ingestable,
   Cambridge research-only, Christian-Spain noise policy, tooling caveats.
2. **Live run** (`world-inventory`, no `--offline` needed despite Met degradation): 473 → 449
   catalog groups, 469 live-refreshed, 4 refresh failures (met:448635/467447/468062/698574), 0
   rights removals, 445 image-ready, all public-domain tier. Outputs:
   `data/worlds/rambam-inventory.json` + `rambam-inventory-report.md`.
3. **Audit appended to the report** as "## Editor's audit" (generated numbers untouched):
   in-perimeter 140 = all Egypt incl. 105 coin weights via title proxies; Cleveland's
   culture-string-only geography under-counts Egypt (~97 records at `unknown`);
   iranian_plateau exclusions verified correct; 5/5 spot-checks pass against live museum APIs;
   four tooling gaps listed (bavli_region label hardcoding, Bavli-shaped place constants, no
   dynastic-attribution evidence tier, Sasanian hardcoded in report preamble).

**Verified vs assumed:** spot-checks, corpus-path probes, DB term counts, proxy-noise check — all
run live this session. NOT verified: any lexeme against clean MT filters; whether Cleveland's
132 spindle whorls carry findspot data beyond culture (they may be from a named dig); Maghreb/
al-Andalus coverage (none exists locally to verify).

**Landmines:** the title-proxy mechanism in culture_terms (see Gotcha) must not be widened with
generic words; `bavli_region` scope label means Rambam-perimeter here; do not re-point site
components at `-inventory.json` yet — no site rendering for this world exists and counts are
research-only.

**Do not redo:** the Sefer-path probes, the DB per-term counts, the proxy noise-check, the five
API spot-checks.

**Next:** Sam decides on the `documentary` evidence tier (unlocks Geniza ingest); then measure
the Rambam lexemes to the lexical-inventory standard before any discovery run; the dynastic-
attribution place-evidence tier is the highest-value inventory-side fix if this world proceeds.

### 2026-08-23 — Long-run CEO session: Geniza store live, Rambam world measured and wired, discovery v8 closed clean, launch SEO (ox-alpha)

Extended autonomous run at Sam's instruction ("keep working"). Four waves; every phase boundary committed.

**Wave 1 — foundations (4 parallel agents):**
- **Geniza document store built** (`pipeline/src/pipeline/geniza.py`, `geniza-fetch`/`geniza-report` CLI): real fetch of Princeton's PGP CSV — **36,191 documents normalized, 851 mentioning Maimonides**, date coverage 19.1%, per-document evidence strings for the flag. Committed store = the Maimonides subset (1.2 MB) + honest whole-snapshot summary counts. `documentary` evidence tier SPEC'D but deliberately unwired into publication gating (`claims.validate()` rejects it — tests pin that). Tests 288 → 312.
- **Rambam world census LIVE**: config with band 969–1250, dynastic/geographic culture terms plus five title-proxy terms (the Met's Fatimid drawer has empty culture fields), 15 corpus filters probed live. Census: **449 catalog groups, 445 images, 100% public-domain, 140 in-perimeter** (105 coin weights via proxies). Audit findings honestly reported: Cleveland Egypt evidence lives only in culture strings (~97 groups under-counted as unknown — needs a dynastic-attribution evidence tier, the same class of decision as `documentary`); 132 genuine Fatimid spindle whorls have no corpus side. Tooling gaps named not hacked: assess_place hardcodes `bavli_region` label; report template hardcodes Sasanian.
- **Rambam lexemes measured to the Bavli standard**: 62 forms read in context — 21 strong · 17 usable · 6 reject-homograph · 8 zero-with-variants. Gems: `מטבע` (the money family's missing object-word), **`משקלות` × Theft 8:4 banning metal weights because they rust — the exact legal hook for the Met's glass coin weights**, `קולמוס` (5/5 perfect). Overturns: דרהם not zero under clean filters; מיטה must be defective-spelled or yields nothing. Retrieval anomaly recorded: exact search misses prefixed rare forms (קסת vs בקסתו) — never trust a rare-noun zero without a co-occurrence check.
- **Matcher fixes landed**: 'wall decoration'/'wall painting' excluded from architecture-building; 'loom weight' from markets-money (both genuine stone weights survive — test-pinned); Europeana credit-from-dataProvider behavior found already-built and locked with regression tests. Architecture joins 41→15, money 13→12, zero collateral. Tests → 320.
- **Meiri world: DEFER** (`docs/research/meiri-world-scoping.md`) — Beit HaBechirah on Sefaria carries license 'unknown' (research-only), no distinctive material anchor exists, and its value is a commentary lens over Bavli sugyas. Honest no.

**Wave 2/3 — discovery v8 closed safely:** new `pipeline/carryforward.py` (13 TDD tests) proves migration safety before any re-run. First run surfaced 7 new ids that were one object — met:322640 "Wall panel…" via bare `wall`, the same depicted-decoration artifact just excluded; CEO ruling: exclude `wall panel` rather than launder matcher artifacts through review. Second pass surfaced 2 genuinely new צינור candidates via slot displacement; both were mini-curated to reviewer standards after live verification (Met API healthy again): **drain pipe SHORTLISTED as a named collection-gap research question** (Bava Batra 59a:4 water-conduit law; only pipe in the census; Fars findspot stated plainly), figural spout rejected wrong-class. **Final v8 ledger: 430/430 adjudicated — 21 shortlisted · 2 held · 407 rejected. All 22 prior non-reject decisions survived with identical ids; all 13 approvals byte-identical (SHA-checked). 333 tests green.**

**Wave 4 — launch plumbing + Rambam wiring:** zero-dep sitemap generator reads canonical tags verbatim from built HTML (drift structurally impossible; fails build loudly if SITE_URL set but a canonical missing); robots.txt gets the Sitemap line with base path (bug caught: initially dropped it). Minimal honest JSON-LD (WebSite + WebPage — no fabricated Museum types) on all pages. Subpath verification: 66 canonicals ↔ 66 sitemap locs, exact set match. Rambam config fully wired: 31 lexemes re-noted with measurements, 9 added (incl. new ritual-objects family: שופר 54 / לולב 55 / אתרוג 47 all strong), pairable flags adjusted per measurement; stale boundary claims updated by CEO sign-off; config validates clean and offline census reproduces exactly.

**Verification:** 333 tests passing; plain + subpath builds green (66 pages each); anchor link checks 0 broken; world-build byte-check on approvals unchanged.

**Open for next cycle:** wire sub-family reachability into a FUTURE discovery run only when new dated objects exist (brick still awaits its Humboldt date); build PGP adapter→prototype family when Sam rules on `documentary`; dynastic-attribution place tier for Cleveland; richer JSON-LD if record pages earn it; deployment remains two commands away.

**Do not redo:** any of today's measurements, the carry-forward tooling, the wall-panel exclusion rationale, or the Meiri defer.

### 2026-08-24 — Scholarship defense pass on all 13 approvals (ox-alpha, scholarship defender)

Adversarial pre-deployment review of every approved pairing, both directions (counter-evidence AND
missed support), open-access only. Scope held to: review JSON (append-only `defense_review` fields +
source additions + 2 citation corrections), dated §10 paragraph in the review report,
`docs/research/defense-pass-findings.md`, and this handoff. No code, no site, no decision changes.

**Outcome: zero revocation recommendations; zero real counter-evidence.** All 13 leads' defense_review
fields say found=supporting. Two citation defects found and fixed in place: Minov is vol. 13(3) 2022
(was cited 12/2021); the CAIS Dēn essay is Gnoli 1993 quoting Bivar (was mis-cited to Bivar as author;
datum unchanged). Shaked/Ford/Bhayro quotes re-verified verbatim against live archive.org text;
Kossowska-Janik and Ehsani-Chombeli re-fetched live and match; all 12 Met objects re-verified live via
API (no withdrawal/re-attribution). Four genuinely new verified sources added (Chaves Yates 2018 Ctesiphon
essay ×11 leads; Met records for roundel O.1404 and lamp O.1528; Connan et al. 1999). Missed support for
Eruvin 76b:7 — the Met itself calls the roundel a wheel-shaped window. Two honest nuances recorded, not
revocations: naphtha attested in Persis too (Herodotus 6.119) vs "distinctively Babylonian fuel" framing;
partage means some Met Ctesiphon pieces may be German-first-season finds (findspot unaffected).

**Verification status:** everything above was fetched live this session except Bohak/Naveh & Shaked
(print-supplied, not re-checkable online) and Brunner's concordance pages (Met PDF endpoint bot-blocks
agents; refs stand from earlier rendered reads, flagged as such in the JSON). 333 pipeline tests pass
after edits; report-consistency tests unaffected (no derived numbers touched). Backup:
`babylonian-talmud-review-pre-defense-pass-archived.json`.

**Do not redo:** the searches in defense-pass-findings.md (including the honest nulls: no OA source ties
Shabbat 46a:7 to Babylonian-specific fuel; Gignoux & Gyselen 1989 still unobtainable), or the citation
re-fetches. **Next agent:** if Sam rules on the two nuances, they are wording-level, not approval-level.

### 2026-08-24 — Place-evidence tier, world-aware scope labels, report de-hardcoding (ox-alpha, data engineer)

Landed the three defects/next-steps from the Rambam census audit. TDD throughout: every new test written and seen failing first.

**1. World-aware scope labels.** `HistoricalWorld.place_scope_label` (new field, default `bavli_region`) loaded from an optional config key `in_perimeter_scope_label`. `assess_place`, `_representative`, and the payload sample-sort all use the world's label instead of the hardcoded string. `rambam.json` declares `"in_perimeter"` (also updated its boundary_of_claims tooling note, which described the old hardcode). `world_discovery._scored_scope` maps a world's own perimeter label back onto FINDSPOT_SCORES' canonical key, so a renamed perimeter can't silently score 0 in a future discovery run.

**2. Dynastic-attribution evidence tier.** New `culture_derived_place` scope (confidence low) in `world_inventory._culture_derived_place`: fires ONLY when every normalized place field is empty; requires exactly one explicit country word (small gazetteer) AND a recognized post-antique Islamic dynasty (11-entry table: Fatimid→Cairo, Ayyubid→Egypt+Syria noted, Almohad/Almoravid→Maghreb, Abbasid→Baghdad, Mamluk/Tulunid/Ikhshidid→Egypt, Umayyad→Iberia+Syria noted, Zangid/Zengid→N. Mesopotamia/Syria). An "or" between countries blocks ("Egypt or Syria"); an "or" between caliph names does NOT ("Caliphate of al-Musta'li or al-Amir" derives — refinement made after measuring against real Cleveland strings). Sasanian/ancient dynasties are absent from the table and can never derive; recorded findspots always win; the tier never equals any world's perimeter scope and scores 0 in discovery until calibrated.

**3. Report de-hardcoding.** `render_report` takes the culture term from `world['culture_terms'][0]`: Bavli renders "`culture: Sasanian`" (byte-identical), Rambam "`culture: Fatimid`". Known limit: the sentence's "Babylonian findspot" and interpretation-boundary's "the Bavli" remain template-fixed (no byte-preserving way to parameterize; see Gotcha).

**Small:** documented (docstring only) that `cmd_world_discover` rewrites `site/src/data/world-pilots.json`.

**Regeneration (both offline, exceptions carried forward):**
- **Bavli: delta ZERO — byte-identical JSON and report** (regenerated with met:322960 rights-exclusion + met:327528 refresh-failure carried forward, generated_at pinned; verified by `diff` against archived copy AND pinned permanently by `pipeline/tests/test_inventory_byte_stability.py`). Archived pre-change copies: `-inventory-v3-pre-placetier-archived.{json,md}`.
- **Rambam: 99 groups moved unknown→culture_derived_place** (87 weak-Egypt, 8 Syria, 2 Spain, 2 Iraq); unknown 270→171; all other scopes unchanged; 140 relabeled bavli_region→in_perimeter; group keys identical; the ONLY changed fields across all objects are place.scope/confidence/evidence (+ stats.place_scopes). The four refresh failures carried forward. Pre-change copies archived as `rambam-inventory-v1-pre-placetier-archived.{json,md}` — the archived report preserves the full 2026-08-23 Editor's audit verbatim (regen replaced the file); a dated addendum listing what closed was appended to the live report.
- Note on the audit's "~97": that figure counted ALL empty-place Cleveland groups whose culture mentions Egypt; 87 of them carry country+dynasty and derive, 10 honestly stay unknown (no dynasty / ambiguous / forgery / pharaonic). Exact numbers above supersede the estimate.

**Verification status:** 343 tests pass (was 333; 10 added, each failing first). Full suite green after every step. Bavli byte-stability verified twice (after initial impl and after the or-refinement). Rambam JSON diff audited field-by-field (only place.* + stats.place_scopes). NOT verified: any live API call (all regens offline by design); no site rebuild (site doesn't read these artifacts yet).

**Untouched by me (pre-existing uncommitted edits seen in git status):** review JSON/report, sitemap.mjs, about.astro, global.css — from earlier sessions; do not mistake them for this work.

**Do not redo:** the culture-string census that calibrated the rules (run before implementation), the or-refinement measurement, the archive/carry-forward dance. **Do not** add dynasties to the table casually — each entry must name where the dynasty ruled, and Sasanian stays out forever.

### 2026-08-24 — Org-chart session: four role-agents, defense pass, place tiers, Rambam pilot born (ox-alpha)

Sam asked for backwards org design → subagent roles. Assigned: Registrar (unlaunched — folded into
future cycles after the Scholarship Defender and Engineer absorbed the urgent work), **Scholarship
Defender**, **Data Engineer**, **Product Editor**, plus CEO-run discovery pilot.

- **Defense pass on all 13 approvals: CLEAN.** Zero counter-evidence, zero revocations. Two citation
  defects caught and corrected in place (Minov is *Entangled Religions* 13(3) 2022, not 12/2021; the
  CAIS Dēn essay is Gnoli 1993 quoting Bivar, not Bivar). Four genuinely new verified sources (Chaves
  Yates 2018 on Met Ctesiphon; Connan et al. 1999 via PMC; two Met object records). Nuances recorded
  without touching decisions: Persian naphtha seeps (Herodotus 6.119) — CEO softened the lamp lead's
  assertion accordingly — and partage history for Ctesiphon finds. Per-decision `defense_review` fields
  added; backup archived.
- **Data engineering:** world-aware place-scope labels (`in_perimeter_scope_label` config key; Bavli
  default byte-stable, pinned by `test_inventory_byte_stability.py`); new conservative
  `culture_derived_place` tier — **99 Cleveland groups rescued from `unknown`: 87 weak-Egypt, 8 Syria,
  2 Spain, 2 Iraq**; Sasanian culture can never derive place (invariant test-pinned); report template
  parameterized (`culture: Fatimid` renders correctly now). Tests 333 → 343.
- **Product completeness:** 404 page (noindex, both modes), About page rewritten to the world-first
  method with a five-row evidence-status table incl. documentary-planned-not-wired, docs/README.md
  index. Sitemap↔canonical equality held; 404 correctly excluded from sitemap.
- **Rambam discovery pilot v1 ran live: 321 unreviewed candidates across 11 families** — world #2 now
  has its own queue and report, explicitly unreviewed, same posture as Bavli v1. The ledger already
  teaches: scribal-book-culture is the richest family (70 candidates); ritual-objects has strong
  lexemes but ZERO objects in perimeter (the Bavli's lighting lesson, inverted); house-fittings and
  medicine are empty on the object side.

Final state: **343 tests · 67 pages · 0 broken anchors · clean tree.** Both worlds' notebooks derive
everything from artifacts at build time.

Next-cycle menu (CEO's): curate the Rambam 321 (needs its own reviewer prompt variant); Registrar
role still to stand up as standing link-health CI; Geniza prototype family once Sam rules on
`documentary`; deployment still two commands away.

### 2026-08-24 — Second org round: Registrar stands up, Rambam world fully reviewed, Geniza prototype verified (ox-alpha)

Four roles deployed; every deliverable verified.

- **REGISTRAR (new standing role).** `pipeline verify-links` audits every external URL the project
  publishes or depends on — first live run: **2,997 URLs, exactly 2 dead images** (met:322642/32.150.15,
  the known incident, and met:322640's DP-42021-001.jpg — a second Met file replacement we did not know
  about). Host-behavior table encodes bot-walls (Met HTML pages 429, Cleveland/artic 403, Incapsula
  200-challenges) so UNVERIFIABLE ≠ DEAD. Wired into weekly.yml as informational CI with report artifact.
  **Both dead objects are on no public surface; fixes wait on the Met API (degraded again today) — do not
  hand-patch unverifiable replacement URLs.** Tests → 369.
- **RAMBAM CURATOR.** All **321 candidates adjudicated — 5 shortlisted (2 contextual · 3 parallel) ·
  1 held · 315 rejected**; 162 passages read in Hebrew; all shortlisted/held objects re-verified live.
  Flagship: **Theft 8:4 × Fatimid glass coin weights, `contextual`** — MT prescribes glass weights because
  metal "rusts and diminishes"; Khamis 2014 (*'Atiqot* 77) read in full open-access. Collection gaps named:
  ritual-objects confirmed empty, plus money/seals/lighting/scribal-implements. Pipeline finding #1: cap
  displacement starved the money family's only real coin while mismatched glass weights absorbed its
  candidates. Artifacts: rambam-review.json + rambam-review-report.md.
- **DOCUMENTARY-MECHANISM ENGINEER.** `select_documents` + `validate_documentary_claim` built with named
  error contract; gate (`EVIDENCE_TIERS_ENABLED`) test-pinned shut — enabling later is one frozenset entry
  plus a deliberately-unwritten build consumer. Prototype scribal family in data/geniza/scribal-family.json:
  **six CC0 JTS documents live-verified, two in Maimonides' own hand** (PGPID 15830 autograph reply Blau 273;
  PGPID 11395 his autograph approval on a bill of attorney), each rights-verbatim from live manifests.
  Honest gap recorded: the committed 851-doc subset has no kolmus/ink documents — widening selection needs
  the full-store path. Tests → 389.
- **PRODUCT ENGINEER.** Rambam world now renders its own research notebook (parallel component; Bavli's left
  untouched): census headline, place-scope ledger incl. the culture_derived_place tier explained honestly,
  321/5/1/315 ledger derived at build time, five question cards with assertions and working DOI link for
  Khamis, hold reason verbatim, collection gaps from pilot families where objects=0. Script-checked HTML
  matches JSONs exactly; both build modes green.

Final state: **389 tests · 67 pages · 0 broken anchors · clean tree.**

Next-cycle menu: fix the 2 dead images when the Met API stabilizes; curate nothing further until new dated
objects land (both worlds' queues fully reviewed); Sam's three unlocks unchanged (push to deploy;
`documentary` tier ruling — machinery now literally one line + a consumer; Humboldt brick date).

### 2026-08-24 — THE DOCUMENTARY RULING: made, wired, live (ox-alpha)

Sam delegated the ruling ("go with what you think makes sense"). CEO decision, now implemented end to end:

**The ruling.** `documentary` is a real, publishable evidence class with TOP billing — above contextual —
defined as: a primary document contemporaneous with the text's world attests the object or practice.
Scope rule: a document attests a practice/craft/object generally; it NEVER claims to illustrate a specific
passage's ruling unless the document itself references it. Assertions state physically what the document is.
Documentary is never scholarship: it does not require or fabricate a citation (SCHOLARLY_LINK_TYPES
untouched).

**The first six pairings** (all CC0 JTS via Princeton Figgy, rights verbatim from live manifests):
- PGPID 900 — Maimonides' 1169 captive-ransom circular × Gifts to the Poor 8:10 ("the law being carried out by its author").
- PGPID 32286 — an autograph Mishneh Torah fragment × Sefer Torah 7:1 (every man must write a scroll).
- PGPID 40551 — decorated MT volume-2 title page × the sacred-writing laws.
- PGPID 11114 — private book list recording Sefer ha-Madaʿ in Fatimid Cairo × Foundations of the Torah.
- PGPID 11395 — bill of attorney approved in Maimonides' own hand × Testimony 3:12.
- PGPID 15830 — autograph responsum on a village circumciser (Blau 273) × Circumcision 2:1.

Assertions drafted by the CEO editorial layer and stored verbatim in data/geniza/scribal-family.json
(editorial block); the compiler fails loudly rather than invent one.

**Mechanics:** gate flipped in EVIDENCE_TIERS_ENABLED; claims.validate() accepts documentary only while
the gate reports enabled (defense-in-depth, test-pinned both directions); new `geniza-build` CLI mirrors
world-build's discipline (approved-only, rights-first, validate_documentary_claim contract, deterministic,
all-problems-together). Site: "Documentary evidence" section renders FIRST on the Rambam notebook with six
gold-badged cards, explainer line, manifest + PGP + Sefaria links. About page updated to five LIVE labels.

**Verification:** 414 tests pass (was 389). geniza-build output byte-identical across runs; plain +
subpath builds green; all six assertions verified verbatim in generated HTML; documentary section confirmed
byte-positionally first; Bavli page untouched. Passage refs trusted from artifact verified_live flags on
this compile (cache-miss fallback) — disclosed in payload AND on the page; an online pass can upgrade.

**Follow-ups flagged:** IIIF thumbnail derivation for document cards; documentary records into Explore;
passage re-fetch upgrade; Sam's remaining actions are now just TWO: push to deploy, Humboldt brick date.

### 2026-08-24 — Pre-deployment audit and launch hardening (Codex)

Audited the full post-`addd09b` change set (89 files, including Rambam discovery/review,
Geniza documentary publication, place tiers, registrar CI, and the 67-route site) before
the first public push. Publication boundaries remain intact: 13 approved Bavli pairings
and 6 approved documentary pairings are public-build inputs; Rambam object questions and
the remaining Bavli notebook questions stay explicitly unapproved. Browser QA confirmed
the world-led homepage and the Rambam page's six documentary cards above the unapproved
notebook. The stale Rambam world-card label was changed from "research notebook,
unapproved" to "documentary evidence on view" so it no longer contradicts the approved
documentary section.

The dependency audit found six advisories in Astro 4.16's tree (five high). Astro was
upgraded to 7.2.5, the transitive `js-yaml` fix was applied, and both workflows were moved
to Node 22.12. The weekly refresh workflow also lacked the `contents: write` permission
required by its own commit/push step; that permission is now explicit.

**Verification:** `.venv/bin/python -m pytest pipeline` → **414 passed**; `npm ci` and plain
build → **67 pages**; GitHub subpath build → **67 pages** and 66 sitemap URLs; custom static
check → **1,123 internal references, 0 broken or unprefixed**; 67 canonical tags with the
noindex 404 excluded from the sitemap; `npm audit --omit=dev` → **0 vulnerabilities**;
`git diff --check` clean. Local browser QA loaded page structure and navigation and verified
all six documentary cards. External museum images did not load in the sandboxed browser,
so this session did not repeat the registrar's live image audit; the committed registrar
report remains the relevant evidence and its two known dead images are not public.

**Not deployed:** the intended public repository `berkovitzsam-arch/material-midrash` does
not exist. The installed GitHub CLI's saved token is invalid; port 22 is blocked and the
SSH-over-443 endpoint has no authorized key. Next agent should reauthenticate `gh`, create
the repository, push this exact audited commit, watch both GitHub Actions jobs, verify the
live URL, then update this handoff. Do not retry SSH or repeat the dependency/anchor audit.

### 2026-08-24 — First public deployment complete (Codex)

Created the public GitHub repository `berkovitzsam-arch/material-midrash`, added it as
`origin`, and pushed the audited `main` branch. GitHub required a second device approval for
the `workflow` OAuth scope before it would accept `.github/workflows/*.yml`. The first Pages
run then failed at `configure-pages` because a repository Actions token could not create the
Pages site on first use (`Resource not accessible by integration`). Enabled Pages once with
the authenticated GitHub API (`build_type=workflow`) and reran the exact commit; build and
deploy both succeeded.

Live URL: `https://berkovitzsam-arch.github.io/material-midrash/`. Verified HTTPS 200,
canonical `https://berkovitzsam-arch.github.io/material-midrash/`, six main-nav links with no
unprefixed base-path links, and zero failed images above the homepage fold. On the live Rambam
page, verified all six documentary cards, documentary-before-notebook ordering, and the
explicit sentence that everything below remains unapproved. Lazy museum images below the
fold were not forced to load in this check; the committed registrar report remains their
live-link evidence.

GitHub's successful first run warned that older official action majors embedded retired
Node 20. Updated to the then-current official releases: checkout v7, setup-node v7,
setup-python v7, configure-pages v6, upload-pages-artifact v5, deploy-pages v5, and
upload-artifact v7. Follow-up Actions run `32767262690` passed cleanly: build 18s, deploy 11s,
no deprecation annotation. Repository source is now ready for normal push-to-deploy operation;
do not repeat Pages enablement or authentication setup.
