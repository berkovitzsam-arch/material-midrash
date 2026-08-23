# Meiri world scoping note

**Date:** 2026-08-23 · **Author:** ox-alpha (research-only session; this file is the only artifact created)
**Status:** Quick feasibility scan for the third prospectus world. Nothing configured, ingested, or approved. Deliberately shorter than the Rambam dossier — the conclusion is negative-leaning.

**Verification legend:** **VERIFIED** = live API/DB query this session · **MEASURED** = real count, my interpretation · **ASSUMED** = prior knowledge / secondary sources, flagged inline.

---

## 1. Corpus shape on Sefaria — VERIFIED by live probe

- Sefaria hosts the *Beit HaBechirah* under the title pattern **"Meiri on \<tractate\>"**, covering **31 tractates**: Berakhot; eleven of twelve Moed (all but Shekalim); all seven Nashim; all ten Nezikin; Chullin and Tamid from Kodashim; Niddah from Tahorot. Kodashim beyond Chullin/Tamid and Zeraim beyond Berakhot are absent.
- Also present: **Magen Avot on Avot** (`Mishnah,Rishonim on Mishnah`) and **Meiri on Psalms** (`Tanakh,Rishonim on Tanakh`).
- **Language:** Hebrew only. Probed Bava Kamma (whole-book fetch): Hebrew segments present, **zero English segments**. Same for Psalms. Any pairing surface renders Hebrew-only text — a first for the project (the Bavli and MT both had English).
- ⚠️ **License finding that matters most:** the *Beit HaBechirah* version ("Meiri on Shas") carries **license `'unknown'`** — which under our tiered rights policy means **research-only tier, not publishable**. By contrast *Magen Avot* (Leipzig 1855 edition) and *Meiri on Psalms* (Jerusalem 1936) are both marked **Public Domain**. A Meiri-on-Bavli world therefore cannot ship publicly at all until the Shas-version rights question is resolved; the non-Talmud works could.
- Config implication (if ever built): filters must enumerate the 31 `"Meiri on …"` book titles — same lesson as the Mishneh Torah bare-path contamination gotcha.

## 2. Historical perimeter — ASSUMED background (high-confidence prior knowledge, not API-verified)

One correction to the brief's framing: **Perpignan was not under Angevin rule.** Roussillon passed to the Crown of Aragon (Treaty of Corbeil, 1258), and from 1276 Perpignan was capital of the **Kingdom of Majorca** under James II of Majorca. Provence proper was Angevin (Charles of Anjou from 1246); eastern Languedoc was Capetian from 1271. So Meiri's orbit is **Aragonese-Majorcan**, with Angevin Provence as neighbor. This matters for any future place-based perimeter: "medieval France" museum attributions are a proxy, not a political match. Meiri's lifetime (1249–c. 1316) spans the Talmud burnings in Paris (1242) and the French expulsions of 1306 — the community he wrote for was destroyed or dispersed within his lifetime.

### Object side — MEASURED against the local 156k-object DB (2026-08-23)

| Class | Met | Cleveland | AIC |
|---|---|---|---|
| France-attributed, dated 1200–1400 (any class) | **~1,047** (all CC0) | **~2** | **6** |
| Stained glass (that window) | 168 | — | — |
| Architectural sculpture | 159+56 | — | — |
| **Lead objects** (= pilgrim badges etc.) | 150 | — | — |
| Ivories | ~120 | — | — |
| Champlevé enamel (Limoges-type) | 80 | — | — |
| Manuscripts & illuminations | 29 | — | — |
| Ceramics | 33 | — | — |
| Coins 1200–1400 (all geographies) | 36 | 18 | — |

- The Met is effectively the **only** trusted source with depth here, and its trove is overwhelmingly **Christian ecclesiastical** material: cathedral glass, portal sculpture, Limoges reliquary enamels, pilgrim badges.
- **Jewish-specific sweep found essentially nothing:** a title FTS pass over 1100–1500 turned up three Met records — a German relief pair (no image) and one "Hebrew Bible," which turns out to be **Spanish**, ca. 1300–1350, **no image**. No medieval French/Languedocien Judaica in any trusted collection.
- V&A: API reachable keyless, but my filtered probes returned `parameters: {}` in the response envelope — the filters were evidently **not applied**, so V&A medieval-France coverage stays **unmeasured**. Do not quote a count from this session.

## 3. The honest problem — no distinctive material anchor

The Bavli world has Sasanian archaeology (Ctesiphon excavations, incantation bowls); the Rambam world has the Geniza (a categorically stronger documentary bridge class). The Meiri world has **neither**:

- **Surviving Languedoc Jewish material culture is almost nil outside manuscript libraries.** Expulsion and confiscation removed ritual objects; what remains sits in the BnF, BL, and Vatican Hebrew manuscripts — none served by our open museum APIs (NLI, the best Hebrew-manuscript image source, needs a key — existing Gotcha). Europeana might carry scattered digitized Hebrew leaves but with weak rights posture (**ASSUMED, unprobed**).
- **What IS openly abundant (Met Gothic) is Christian-context**, and pairing a Christian reliquary enamel with a rabbinic commentary would fail the project's own geography-and-meaning standards more badly than the Qasr-i Abu Nasr trap did.
- **Corpus-wise, Beit HaBechirah is a lens, not a world.** It comments on the exact sugyas whose object families are already harvested (1,050 records, 438 reviewed candidates). A fresh discovery run would re-select the same **Sasanian** objects against a 13th-century author — an anachronism doubled: wrong century for the objects, redundant against the existing inventory.
- The one genuinely distinct angle: Meiri frequently glosses talmudic realia into **his own era's terms** — so a "commentator's horizon" design could honestly pair *his glosses* with Gothic-era objects as evidence of how a medieval reader understood the sugya. But the object side of that frame is still generic Gothic, and the corpus side is exactly the part carrying the `'unknown'` license.

## 4. Recommendation — DEFER (as a world); revisit only as a Bavli lens

**Defer.** Three independent blockers stack up: (a) the *Beit HaBechirah* corpus itself is research-only-tier on Sefaria right now, so no pairing can ship; (b) there is no distinctive open-access material anchor — every strong object class in-window is either Christian liturgical (wrong meaning) or already in the Bavli inventory (redundant); (c) the Rambam world dominates it on every axis — open corpus (PGP CSVs, CC0 JTS fragments), distinctive anchor (Geniza documents), and unused machinery value. If Meiri ever earns revisiting, the right form is a **commentary-lens feature over the existing Bavli world** (e.g., a new link_type surfacing Meiri's gloss beside an already-approved Bavli pairing), which requires zero new harvesting and could use the Public-Domain *Magen Avot*/*Psalms* texts as its rights-safe pilot. That is a site-feature idea, not a textual world.

---

## Probe log (what was actually run, 2026-08-23)

- Downloaded full Sefaria index JSON; enumerated all Meiri/Beit HaBechirah/Magen Avot titles (34 hits incl. false positives).
- Live `api/texts` fetches: Meiri_on_Bava_Kamma (chapter + whole-book: versions/license, Hebrew-only confirmed), Magen_Avot_on_Avot (PD), Meiri_on_Psalms (PD).
- SQLite census on `data/objects.db`: France×1200–1400 by source/classification/medium/rights; lead-badge count; coin counts; title sweep for Hebrew/Jewish/Torah/menorah 1100–1500; spot-read met:773026 and met:467967.
- Two V&A API calls — response envelope showed filters not applied; results discarded rather than misreported. (~12 pages/API calls total.)
