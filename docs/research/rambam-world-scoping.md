# Rambam world scoping dossier

**Date:** 2026-08-23 · **Author:** ox-alpha (research-only session; this file is the only artifact created)
**Status:** Scoping prospectus for the project's second textual world. Nothing here is configured, ingested, or approved.

**Verification legend used throughout:**
- **VERIFIED** — checked by opening a live page, downloading real data, or running the pipeline's own query method during this session (2026-08-23).
- **MEASURED** — a count produced by an actual API/DB query this session; the underlying data is real but interpretation is mine.
- **ASSUMED** — reasoned from prior knowledge or secondary sources, not independently verified. Every assumption is flagged.

---

## 0. Why this world is different

The Bavli review's ceiling was `contextual`: 5 leads in 438 candidates reached it and **zero reached `direct`**, because no source read this session discusses a Bavli passage alongside a specific excavated object. The Rambam world has what Sasanian Babylonia never offered: the **Cairo Geniza** — hundreds of thousands of documentary fragments (letters, court records, shop accounts, orders, inventories) from Fustat/Old Cairo, the city where Maimonides lived and worked c. 1165–1204. Documentary evidence is not another parallel collection to harvest; it is a categorically stronger bridge class that could plausibly produce the project's first `direct`-grade connections — a 12th-century order for a brass inkwell sitting beside Hilkhot Tefillin's discussion of writing implements is evidence of a different order than a Sasanian lamp "paralleling" a sugya.

That superpower comes with one immediate constraint discovered on day one of research: **the largest Geniza image collection (Cambridge) is research-only**, while a smaller one (JTS via Princeton) is CC0. The rights map below determines everything.

---

## 1. Geniza landscape — VERIFIED unless noted

### 1.1 The Princeton Geniza Project (PGP) metadata — the spine

- **VERIFIED:** Open CSV datasets on GitHub (`github.com/princetongenizalab/pgp-metadata`), downloaded and analyzed this session:
  - `documents.csv`: **36,191 documents** (42,835 lines incl. multi-fragment rows)
  - `fragments.csv`: **36,670 fragments**
  - Fields include type, tags, description, dates, languages, library/collection, people/places mentioned, scholarship records — plus per-fragment **IIIF manifest URLs**.
- **MEASURED:** coverage by holding library (documents): CUL 18,766 · JTS 7,075 · John Rylands Manchester 2,389 · Mosseri 1,328 · AIU 932 · NLR 906 · Bodleian 857 · BL 755 · ENL/Dār al-Kutub 261.
- **MEASURED:** 30,683 documents / 31,233 fragments carry IIIF links. 7,531 documents have transcriptions (`has_transcription = Y`).
- **MEASURED:** dated documents span 835–1965 CE; the core documentary mass sits in **1000–1300 CE** (915 + 1,429 + 516 dated docs by century bucket).
- **MEASURED — the Maimonides test passes:** searching the CSVs for Maimonides/Maymun returns **900 documents**, 843 with him in the description. Named anchors found directly in the data:
  - PGPID 458 — legal query with **Maimonides' autograph responsum** (ca. 1168–1204)
  - PGPID 900 — his circular on ransoming captives (Tammuz 1169), **with his signature**
  - PGPID 635 — the only known document referring to his **majlis** (ca. 1185 draft tiqrār)
  - PGPID 461 — letter about the birth of David, his grandson
  - Plus ~400 documents of son Abraham Maimonides' nagidate and the family archive after him.
- **No formal public search API was found** for geniza.princeton.edu itself; the GitHub CSVs + IIIF manifests are the machine-access path. (The Django site may expose internal JSON endpoints — ASSUMED untested, not needed given the CSVs.)

### 1.2 Image rights by holder — the decisive table

| Holder | Fragments in PGP | Access | License | Status |
|---|---|---|---|---|
| **Cambridge UL (Taylor-Schechter)** | 21,491 | CUDL IIIF manifests | **"© Cambridge University Library... fair use/fair dealing incl. teaching and research. To reproduce within publications or on the public web, contact genizah@lib.cam.ac.uk"** | **Research-only tier** under our policy. VERIFIED from live manifest attribution + CUDL terms page |
| **JTS (ENA collection)** via Princeton Figgy | 7,731 | IIIF manifests on figgy.princeton.edu | **CC0** (`creativecommons.org/publicdomain/zero/1.0`) | **Fully open. VERIFIED on 3 sampled manifests** (ENA NS 85.411, ENA NS 21.5, ENA 1055.27). Note the Lab's courtesy line "Courtesy of the Jewish Theological Seminary Library" should still be carried as credit |
| **Bodleian** | 1,099 | PGL-generated IIIF | **CC BY-NC 4.0**, © Bodleian Libraries | Usable in the default noncommercial build with credit. VERIFIED on 2 manifests |
| **Princeton PUL** | (in Figgy pool) | IIIF | rightsstatements **NKC** ("no known copyright") | Open-with-attribution posture. VERIFIED on 2 manifests |
| **Penn (Katz Center/Colenda)** | 157 | Colenda IIIF | No license field; "Provided by the University of Pennsylvania Libraries" | Unverified rights posture — treat as research-only until checked per item |
| **John Rylands Manchester** | 2,461 | PGL-hosted IIIF | Not probed this session | ASSUMED similar to Bodleian (PGL generates the manifests); verify before use |
| **BL, NLR, AIU, NLI, ENL** | ~2,900 | Mixed (some plain image URLs, not IIIF) | Not probed | Unknown |

**Consequence, stated plainly:** roughly 7,700 fragments are publishable under the current tiered-rights build today (CC0/BY-NC/NKC); the 21,491 Cambridge fragments can be *read and cited* but their images cannot ship to the public site without contacting CUL. Since CUL holds most of the famous Maimonides autographs, **the anchor documents will mostly be research-only** while the JTS corpus supplies the openly-publishable documentary mass.

### 1.3 Other platforms

- **Friedberg Genizah Project (FGP/e-Lijah):** login required (free registration). VERIFIED via Princeton LibGuide + PGP resources page. It aggregates identifications/bibliography across all collections — a *research aid*, not an ingest source.
- **Scribes of the Cairo Geniza (Zooniverse):** crowdsourcing project, not a source of settled metadata. Not pursued.
- **NLI geniza material:** exists in PGP fragment list (194 items) but NLI API needs a key (existing Gotcha). Minor for this world.

---

## 2. Museum side — MEASURED against the local 156k-object DB (unless noted)

The local DB's `country` field proved nearly empty for Met rows (the dump carries place in `region`, sparsely) — consistent with why the Bavli inventory harvests place live at runtime. Culture strings carry the Fatimid/Ayyubid signal, especially Cleveland's. Counts below are catalog-record hits in `data/objects.db`, 2026-08-23:

| Class | Met | Cleveland | AIC | Notes |
|---|---|---|---|---|
| Glass coin weights, glass medium, 900–1250 | **84** titled "Coin Weight" | — | — | The famous Fatimid glass weights. ⚠️ Also 124+30 records titled "Glass weight" which are **Roman** (culture field confirms) — exact same generic-term trap as the Bavli's `weight`→loom-weight gotcha |
| Tiraz textiles | 34 | **91** | — | Cleveland's culture strings name individual caliphs (al-Mustansir, al-Amir, al-Zahir, al-Hafiz) — datable to specific Fatimid reigns |
| Textiles (Egypt/tiraz/linen) 950–1250 | 123 | 84 | 2 | |
| Lamps 950–1250 | 33 | 2 | — | Thin vs. the Bavli's lighting strength — worth noting early |
| Scales/balances | 46 | 11 | 13 | Includes "Large Scale Roundel"-type title traps (existing Gotcha applies) |
| Inkwell / pen box / writing set | 57 | 25 | 1 | Scribal implements — strong class |
| Brass/metal vessels 950–1250 | 35 | 15 | — | Lustre ceramics exist too (not counted here) |
| Egypt/Fatimid/Ayyubid culture-or-place, all classes | ~687 title/culture/medium mentions | 76 Fatimid + 18 Ayyubid culture hits | ~1,133 Egypt mentions | AIC ranks everything (existing Gotcha) — its counts need scoring before trusting |

**Other museums (web-verified):**

- **V&A** — keyless API works (`api.vam.ac.uk/v2/objects/search`): `tiraz` 38 records w/ images; `Fatimid` 222; `inkwell` 167; `glass weight` 296 (mixed periods; must be filtered). License: V&A images of out-of-copyright objects are generally usable; per-record check required (**rights posture ASSUMED, API access VERIFIED**).
- **Benaki Museum of Islamic Art (Athens)** — ~10–12k objects, explicitly strong in Fatimid tiraz, lustreware, metalwork, architectural woodwork (12th-c. Cairo panels). **No open API.** Images circulate via Museum With No Frontiers (`islamicart.museumwnf.org`) and Google Arts & Culture with varying/non-open terms. Treat as a **manual-curated acquisition target** (like the Humboldt brick pattern), not an ingest source. VERIFIED holdings descriptions; rights ASSUMED restrictive.
- **Met search API**: behaved exactly per Gotcha during probes (502s; `q=inkwell` → 3,094 noise; geoLocation+date combos returning 0). All reliable numbers above come from the local DB, not Met keyword search.

---

## 3. Corpus side — Sefaria structure and measured lexemes

### 3.1 What exists on Sefaria (VERIFIED by probe)

- Search paths (needed because Sefaria filters take full path prefixes):
  - Mishneh Torah: `Halakhah/Mishneh Torah/Sefer <name>/<book>` — e.g. `Halakhah/Mishneh Torah/Sefer Zemanim/Mishneh Torah, Shabbat`
  - Letters: `Responsa/Rishonim/Rambam/Iggerot HaRambam`
  - Guide: `Jewish Thought/Guide for the Perplexed` (English Friedländer translation confirmed present)
- ⚠️ **Measured defect to design around:** filtering on bare `Halakhah/Mishneh Torah` pulls in the entire commentary apparatus (Kessef Mishneh, Lechem Mishneh, Even Ha'azel, Steinsaltz…) because commentary paths nest under it — a כוס probe returned commentary refs first. Config must enumerate the ten Sefer paths or exclude `/Commentary/`.
- ⚠️ **Guide Hebrew unresolved:** exact-search for אונייה and כיכר inside the Guide path returned **0** — the Ibn Tibbon Hebrew version either sits under a path my probes missed or is indexed as a translation the Hebrew-only filter excludes. **Unverified; must be resolved before any Guide lexeme is configured.** (Iggerot HaRambam Hebrew search VERIFIED working: צדקה 12, שלחן 3.)

### 3.2 Measured candidate lexemes (exact field, Hebrew-only, `Halakhah/Mishneh Torah` filter, 2026-08-23)

All numbers are raw totals including commentary contamination where noted — **they are hypotheses about spelling and sense, exactly like the Bavli's first pass, and must be re-measured with clean filters and classified by reading matched forms in context before configuration.**

| Term | Gloss | Hits | First-pass flag |
|---|---|---|---|
| פרוטה | prutah (smallest coin) | 796 | Money-as-unit-of-account risk (Bavli lesson: markets-money was the biggest family, zero shortlists) |
| דינר | dinar | 516 | Same caveat; but MT Sheqel Dues genuinely defines coins — promising |
| כלי חרס | earthenware vessel | 474 | Strong candidate |
| תנור | oven | 484 | Strong; everyday kitchen law |
| נר | lamp | 466 | Homograph audit required (Bavli's נר = "he plowed") |
| מטה | bed | 465 | **Same tribe/staff homograph trap as the Bavli (415 there)** — expect heavy split |
| כוס | cup | 353 | Strong |
| דיו | ink | 296 | Scribal family anchor |
| טלית | tallit | 285 | Everyday ritual garment — genuinely 12th-century object |
| משקל | weight | 239 | Generic-term trap on museum side (`weight`→loom weight already bit once) |
| מנורה | menorah | 180 | **TRAP — Temple vocabulary, exactly like the Bavli's מנורה Gotcha. Sefer Avodah context ≠ household lamp. Review-only at best** |
| חותם | seal/signet | 203 | Good |
| טבעת | ring | 141 | Good |
| כסא | chair/throne | 174 | Split throne/seat expected |
| קערה | bowl | 90 | Good |
| מאזנים | scales | 80 | Weights-and-measures family |
| תיק | scroll case | 40 | Scribal/bag family |
| כירים | stove/brazier | 3 | Thin — spelling variants needed (כורים?) before concluding absence (זוז/זוזא lesson) |
| דרהם | dirham | **0** | Notable: Maimonides legislates in Talmudic coinage, not contemporary dirhams. A zero that is itself a finding about the corpus |
| קנקנת | inkwell | **0** | Probably spelling artefact — vary forms before concluding |

### 3.3 Ten proposed families — **PROPOSALS ONLY, none measured to the lexical-inventory standard**

1. **Weights and measures** — מאזנים, משקל, הגהת מדה ↔ *Fatimid glass coin weights (Met 84!), bronze weights, balances*. The single best object↔text fit on paper: MT legislates scales honestly (Hilkhot Geneivah/Mekhirah), and the Met's glass-weight drawer is bottomless.
2. **Money and valuation** — דינר, פרוטה, שקל, זוז ↔ *Fatimid/Ayyubid coinage, glass weights*. Enter knowing the Bavli warning: coin words are units of account; the win condition is passages about physical coins (Hilkhot Sheqel Dues ch. 1–3).
3. **Kitchen and ceramics** — תנור, כירים, קדרה, כלי חרס, קערה ↔ *Egyptian ceramic cooking vessels, tabuns*. Everyday kashrut/purity chapters discuss real objects.
4. **Lighting** — נר, פתילה, שמן זית ↔ *mosque/industry lamps*. Flag now: only 33 lamps in-window locally — thin object side, opposite of the Bavli.
5. **Scribal and book culture** — דיו, תיק, מגילה, ספר תורה, תפילין, מזוזה ↔ *reed pens, inkwells, pen boxes (Met 57 + Cleveland 25)*. Hilkhot Tefillin u-Mezuzah ve-Sefer Torah is full of physical description; Geniza scribes' actual tools survive.
6. **Garments and tzitzit** — טלית, ציצית, אטבע/חלוק? ↔ *tiraz textiles (Cleveland 91), everyday dress fragments*. ⚠️ אבנט stays a priestly word here too.
7. **Rings and seals** — טבעת, חותם ↔ *signet rings, bezel seals*. Carried-over method from the Bavli seals family.
8. **House and fittings** — חלון, מפתח, דלת ↔ *Fatimid architectural woodwork, keys, window grilles* — the Benaki Cairo panels are the dream objects if ever acquired manually.
9. **Furniture** — כסא, מטה, שלחן ↔ *wooden furniture (rare survivals — honest gap likely)*.
10. **Real-time ritual objects** — לולב, אתרוג, שופר, סוכה ↔ *ethrog containers, shofars*. Unique to this world: these mitzvah objects were legislated by someone performing them contemporaneously in Egypt — the closest any world gets to `direct`.

**Deliberately excluded:** Temple-vessel vocabulary (מנורה, שלחן במקדש, כיור) as a *pairing* family — the Bavli's מנורה/אבנט Gotcha transfers verbatim. Sefer Avodah's Temple chapters may serve later as a *separate* study frame, like the idolatry reframing of images-sculpture.

---

## 4. Method fit

**What fits as-is:**
- Bounded perimeter model: propose **core years 1135–1204** (his lifetime) with a material band of **969–1250** (Fatimid conquest of Egypt → end of Ayyubid rule) mirroring how the Bavli's 224–651 band exceeded the redaction window. Places: Córdoba (1138–1148), Fez (1148–1165), Fustat/Old Cairo + Egypt (1165–1204), with the Land of Israel passage and the Fatimid/Ayyubid state orbit. The Indian-Ocean trade horizon (India Book letters, 512 tagged docs) is a deliberate **phase-2 extension**, not the perimeter.
- World config → world-inventory harvest → exact corpus search → review: the museum half runs unchanged off the existing DB; the corpus half runs unchanged once the config enumerates correct Sefaria paths (§3.1 defects).
- Tiered rights gate: handles CC0/BY-NC/NKC/research-only exactly as built. No policy change needed — the Geniza just makes all four tiers load-bearing at once for the first time.

**What needs building:**
1. **A Geniza document adapter — new ingest source type.** Current adapters ingest *museum objects* (classification, medium, image). PGP records are *documents*: shelfmark, type (letter/legal/list), date range, IIIF manifest URL, transcription flag, license-by-holder. Schema-wise this maps cleanly onto `MuseumObject` with `classification=document_type`, but semantically it is a new record class. Recommend a distinct `documents` table or a `record_kind` discriminator rather than forcing objects to masquerade.
2. **A pairing semantics decision (Sam's call, editorial not technical):** does a contemporaneous document pairing earn a new link_type (e.g. `documentary`)? Under the Bridge taxonomy a Geniza letter is not "scholarship discussing the passage," so it cannot be `direct` as currently defined — yet it is stronger than any `parallel`. Inventing an honest fourth tier is better than inflating `direct`.
3. Corpus-filter enumeration for MT (exclude Commentary subpaths) and resolution of the Guide-Hebrew question.
4. Sticky-review and findspot-style scoring equivalents will be wanted sooner than later: for documents, the analog of findspot is *dated-and-placed in Fustat within the perimeter* vs undated — score it from day one so the queue doesn't reward missing data (the `unknown`-findspot Gotcha generalizes).

---

## 5. Honest gaps

- **Goitein's *A Mediterranean Society*** (UC Press, 6 vols.) and his *Palestinian Jewry in Early Islamic Period* are copyrighted; no OA full text assumed. Volume-level library copies exist but nothing greppable was located this session. **Not verified beyond catalog knowledge — treat as unobtainable-open.** The Geniza's interpretive literature is largely paywalled Brill/CUP; expect Path-A human-seeded reading to matter even more than for the Bavli (where the open scholarly graph already failed — existing Gotcha).
- **Cambridge images are research-only.** The single most famous Maimonides documents (autograph responsum, captive-ransom circular) are CUL shelfmarks. Reading them costs nothing; publishing them needs CUL permission (genizah@lib.cam.ac.uk) — a real correspondence, not an API call.
- **Transcriptions cover only ~20%** (7,531 of 36,191) and are scholarly work products whose reuse terms live on the PGP site, not in the CSVs — unverified licensing for transcription text specifically.
- **No search API** at geniza.princeton.edu was found/probed; ingest would run off periodic CSV snapshots (which is fine — the Met-dump pattern already exists).
- **John Rylands license posture unprobed**; Penn manifests carry no license field.
- **Museum-side thinness in places:** lamps (33), furniture (near-zero survivals), and anything wooden pre-1250 outside Benaki. Honest gaps, like the Bavli's saddles/kelila.
- **Benaki/V&A/MWNF images**: no open-API guarantee; manual acquisition only.
- **The Guide corpus gap** (§3.1) means the world's philosophical text may be English-only at pairing time — a language mismatch the pipeline has never had to handle.

---

## 6. Recommendation

### Build now vs. later

**Build now — but sequence it behind the Bavli's outstanding gates, not instead of them.** The Rambam world's museum layer is already 80% harvested (the local DB holds the Fatimid material; only the perimeter query differs), and its unique evidence class is open at the metadata level today. The blocking dependency is not technical but editorial: the discovery-queue invariant (new Gotcha, 2026-08-23) forbids re-running discovery until new sources are deliberately integrated — starting a second world *is* such a deliberate integration, so it can proceed without touching the Bavli v7 queue. Do not start until Sam has made the deployment push and decided the `documentary` link-type question.

### Single highest-value first move

**Write the PGP-documents ingest adapter and land one end-to-end prototype family — scribal/book culture (דיו, תיק, תפילין) — pairing JTS CC0 fragments against Hilkhot Tefillin u-Mezuzah ve-Sefer Torah and Met inkwells/pen boxes.** One family exercises every new component (document schema, IIIF hydration, license-by-holder, document-vs-object pairing semantics) at CC0-zero rights risk, and produces the project's first-ever *contemporaneous-document* pairings. If that prototype reads well in review, every other family inherits the machinery.

### What Sam personally needs to do

- **Nothing is API-key-gated** — PGP CSVs, CUDL/Figgy/Bodleian IIIF, V&A, and Sefaria are all keyless. (Confirmed this session.)
- **One optional email, high value:** write to **genizah@lib.cam.ac.uk** asking about noncommercial-web publication terms for a small bounded set of T-S Maimonides-family images. Their answer decides whether the anchor documents can ever appear publicly or remain cited-but-dark.
- **One editorial decision:** approve/define the `documentary` evidence tier before any Geniza pairing enters review (prevents the link-type-inflation failure mode by construction).
- Optional manual acquisitions, Benaki-pattern: 2–3 MWNF Fatimid objects (the Tinnis tiraz of 985/86 names al-Aziz's royal workshop — a museum label that is practically a citation).
- No NLI/Semantic Scholar/Europeana actions needed for phase 1.

---

## Appendix: probe log (what was actually run, 2026-08-23)

- Downloaded + parsed `pgp-metadata` `documents.csv` (36,191 docs) and `fragments.csv` (36,670 frags); Maimonides regex sweep; library/type/date/tag aggregations.
- Fetched live IIIF manifests and read `license`/`attribution`: CUDL MS-TS-00008-00096 (research-only text); Figgy ×3 JTS (CC0 ×3) + ×2 PUL (NKC); PGL-hosted Bodleian ×2 (CC BY-NC 4.0); Penn Colenda ×2 (no license field).
- Web-fetched CUDL item page and Terms & Conditions; Bodleian Genizah Fragments terms (non-commercial only).
- Local SQLite census over `data/objects.db` for Fatimid/Ayyubid/Egypt classes (counts above).
- Live V&A API probes (keyless, HTTP 200).
- Sefaria search-wrapper probes: path discovery for Mishneh Torah/Iggerot/Guide; 23-term exact-search measurement against MT; commentary-contamination defect observed directly; Guide-Hebrew zero-result anomaly reproduced twice.
