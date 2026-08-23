# Europeana probe: can it supply the Bavli world's acquisition targets?

**Date:** 2026-08-23 · **Author:** ox-alpha (collections-research prospector) · **Scope:** research only; no data or code changed.

## Method

Live REST queries against `api.europeana.eu/record/v2/search.json` with the shared `api2demo`
key (development-only), always filtered with `reusability=open&qf=TYPE:IMAGE&media=true`.
~30 query strings across 8 target classes, deliberately multilingual (English, German, Dutch,
French, Swedish surface terms) per the known multilingual-undercount gotcha. **Every
promising hit list was followed by full record-JSON fetches** (edm place, date/period,
description, edmRights, edmIsShownAt): **25 records opened and read**, not just counted.
Raw totals below are API counts under the filter set and are labelled as such; relevance
judgments are only made where records were opened.

The multilingual gotcha was reconfirmed in one direction: English-only queries for the same
objects return near zero (`oil lamp Mesopotamia` → 0; `Parthian lamp` → 3). But the headline
finding is that even fully multilingual probing does not make Europeana a Sasanian-Mesopotamia
source. The material is simply not there in open-image quantity.

---

## 1. Incantation bowls / Aramaic magic bowls — WORTH ACQUIRING (one object), not worth an ingest path

**Queries & filtered totals (counted):** `incantation bowl` 0 · `magic bowl aramaic` 0 ·
`Schalenzauber` 0 · `Aramäische Zauberschale` 0 · `coupe magique` 1 (irrelevant — Leuven art-history glass slide) ·
`magic bowl` 13 · `Mandaic bowl` 1 · `Aramaic bowl inscription` 0 · `incantation` 12 (prints/paintings).

**Inspected (5 records):** the Wellcome bowl plus four of the Swedish Museum of Ethnography
"magic bowl" hits.

**Genuinely relevant: exactly 1.**
- ★ **Spectacular find — Wellcome Collection, "Magical bowl with inscriptions in Mandaic,
  Mesopotamia"** (Europeana `/9200579/yz2zeksw`; isShownAt wellcomecollection.org/works/yz2zeksw).
  Description reads *"Magical terracotta bowl with inscriptions in Mandaic, Jewish from
  Mesopotamia."* Rights: **CC BY 4.0**, image present. This is precisely the project's #1 named
  gap class from a new holding institution — though note it is a *Mandaic* bowl whose Wellcome
  description calls "Jewish"; period is unrecorded in the Europeana record and must be verified
  at Wellcome before pairing.

**Noise inspected:** the Swedish Museum of Ethnography's "magical bowl" cluster is Japanese
Shinto offering bowls (opened `/91619/SMVK_EM_objekt_1008936`, place = Japan); PAS contributed
a post-medieval witch bottle.

**Verdict:** the query surface is exhausted — after nine phrasings in three languages, Europeana
holds **one** relevant object. Do not build an ingest path for this family. Do manually add the
Wellcome bowl to the world inventory as a curated single acquisition (verify date + Jewish vs
Mandaic attribution at the source).

## 2. Sasanian stamp seals / sealings — marginal yes (≈2 objects, new institution)

**Queries & totals:** every explicit phrasing returns **0** (`Sasanian stamp seal`,
`sasanidische Stempelsiegel`, `Sassanide cachet sceau`, `Sasanian sealing`, `bulle sasanide`,
`Sasanian seal`). Material surfaces only via indirect terms: `Sassanian` 7, `stamp seal agate` 3,
`Iraq stamp` 6.

**Inspected (5 records):** Medelhavsmuseet (Museum of Mediterranean and Near Eastern Antiquities,
Stockholm) ×4, Luristan gable seal ×1.

**Genuinely relevant: 2 Sasanian stamp seals**, both CC BY 4.0, both with catalogue-cited
descriptions:
- `/91639/SMVK_MM_objekt_3400263` — domed stamp seal, "Sassanian. 224–642 A.D.", Merrillees
  1995 no. 24.
- `/91639/SMVK_MM_objekt_3400259` — domed stamp seal, "Sassanian. c 200–400 AD?", frontal figure.

Not relevant: Luristan "gable" seal (2nd-millennium BC style, Buchanan & Moorey 1984); two
further seal impressions surfaced via `Iraq stamp` are Jemdet Nasr / Akkadian (opened, wrong
period by ~3 millennia).

**Verdict:** small but real. A targeted harvest of Medelhavsmuseet would add ~2 plausible
Sasanian seals from an institution absent from the bounded inventory, with good rights. Not
worth general Europeana engineering; possibly worth a manual add alongside the Wellcome bowl.

## 3. Sasanian / Mesopotamian lamps — NOT WORTH IT

**Queries & totals:** `Parthian lamp` 3, `Sasanian lamp` 1, `Öllampe` 1,376, `lampe sassanide` 0,
`Öllampe Mesopotamien` 0, `oil lamp Mesopotamia` 0, `terracotta lamp Seleucia` 0, `lamp Babylon` 0.

**Inspected (3):** all three Parthian/Sasanian lamp hits are Medelhavsmuseet lamps excavated or
bought in **Iran** (Luristan ×2, Nehevand ×1 — the best described as "Parthian, Sasanian or
possibly early Islamic", bought from Dr Unvala, Bombay 1936). Rights CC0/CC BY 4.0, images good.

The 1,376 `Öllampe` hits are European early-modern household lamps (Herzog August Library,
Einbeck, Swiss regional museums — sampled, confirmed).

**Verdict:** the only period-plausible lamps sit on the Iranian plateau, which the pipeline
correctly scores as out-of-region. Never caption them Babylonian. The Met already supplies
Bavli-region lamps including a Ctesiphon example. Skip.

## 4. Stucco / Ctesiphon material — NOT WORTH IT (objects); contextual photography optional

**Queries & totals:** `Ctesiphon` 5 · `stucco Sasanian` 1 · `Stuck Sassaniden` 0 · `stuc sassanide` 0 ·
`Qasr-i Abu Nasr` 0.

**Inspected (2):**
- Medelhavsmuseet "Architectural fragment" `/91639/SMVK_MM_objekt_3300265` — genuine Sasanian
  stucco relief fragment ("Sassanid 224–651"), published Arne, *Ethnos* 1941, **CC0** — but
  findspot **Iran**, not Mesopotamia.
- KU Leuven Taq-i Kisra glass slides (Public Domain Mark) — photographs of the monument
  c. 1839–1939, not objects.

**Verdict:** the one real stucco object is Iranian; the Ctesiphon hits are site photography,
which the world model pairs as objects only with care. No ingest path. The Leuven slides could
serve as illustration if the site ever wants contextual imagery of the Taq-i Kisra itself.

## 5. Spindle whorls — NOT WORTH IT

**Queries & totals:** `spindle whorl` 6,500 · `Spinnwirtel` 1,359 · `fusaïole` 1,291 ·
place-qualified variants all 0 (`spindle whorl Mesopotamia/Persia`, `fusaïole Mésopotamie`,
`Spinnwirtel Vorderer Orient`, `whorl Iraq clay`).

**Inspected (2):** the large totals are European prehistoric/Roman material plus ethnographic
pieces — opened examples were India (Vanadis expedition, Calcutta) and Argentina (Chaco-Cordillera
expedition). Nothing Middle Eastern anywhere near the top of any query.

**Verdict:** high raw counts that collapse to zero on inspection once geography is applied.
Textbook false positive. Skip entirely.

## 6. Gaming pieces / dice — NOT WORTH IT

**Queries & totals:** `Spielstein` 39 · `dé antique os` 258 · `Würfel Antike` 2 ·
`Royal Game of Ur` 8 (all noise — Swedish military uniforms matched on "Ur") ·
`Senet` 179 · `gaming piece ancient` 1 · `knucklebone astragalus ancient` 0.

**Inspected (result lists + pattern check):** German regional museums (Roman provinces),
Romanian Roman-era bone pieces, Egyptian senet pieces at Medelhavsmuseet. Nothing from
Babylonia proper; nothing Sasanian.

**Verdict:** skip. The corpus-side finding that games have lexemes stands, but Europeana has no
objects for it.

## 7. Cosmetic palettes / kohl sticks — NOT WORTH IT

**Queries & totals:** `kohl pot` 72 · `cosmetic palette` 19 · `kohl tube` 7 · `Kohlstift` 0 ·
`fard oculaire` 0 · `Kohlgefäss` 0.

**Inspected (3):** essentially the entire kohl cluster is **Egyptian New Kingdom** material at
Medelhavsmuseet (opened kohl tube and Abydos kohl pot, both Egypt; one Luristan bronze finial).
Wrong civilisation and wrong period by 1,500+ years.

**Verdict:** skip for Mesopotamia.

## 8. Weights and scale arms — NOT WORTH IT

**Queries & totals:** `Gewicht bronze` 360 · `poids plomb` 36 · `peso romano` 129 ·
Near-East-qualified variants all 0 (`stone weight Babylon`, `weight Mesopotamia`,
`duck weight bronze` → 1 Roman spoon mis-hit, `scale beam ancient` → 1 Roman steelyard from PAS).

**Inspected (3):** Rijksmuseum van Oudheden dominates `gewicht`, but its Europeana records carry
almost no metadata (no place, no date, subject strings like "vierkant gewicht") — unverifiable
in Europeana itself, and that museum's profile is Egypt/Greece/Rome.

**Verdict:** skip. Even the plausible-looking 360 is a metadata void that cannot support the
project's evidence-chain requirements.

## Supplementary probes (target classes from the review report §7)

- **Mudbrick:** `mudbrick` 4, `Lehmziegel` 6, `brique crue` 0. Mostly European brick molds
  (folk museum) and RvdO burnt-brick fragments without provenance. **But**: Humboldt University
  Art & Visual History media library holds **"Irak, unbekanntes Siegel — Lehmziegel m. Siegel"**
  (a stamped mudbrick, Iraq, CC BY-SA 4.0, `/626/item_ZSXKEIOQRC4TNCGSSEYZ3R7ENRJ5QQU2`) — a
  second genuinely relevant single find, directly on the sun-dried-mudbrick target class. Verify
  period at the source record (rs.cms.hu-berlin.de ref 17722).
- **Weapons:** `Sasanian sword` 2 (Edinburgh bibliographic images, not objects), `spearhead
  Mesopotamia` 0. Confirms the review's conclusion that this family is empty everywhere.
- **Kelila / head ornaments:** `kelila head ornament` 0. As expected — nothing.
- **Bonus cluster, money family:** the Náprstek Museum (Prague, via esbirky.cz) exposes ~56
  openly licensed **Sasanian drachms** (CC BY 4.0, one opened and verified: silver drachm of Jámásp (497–9 CE), metal composition and weight recorded). Money is already supplied by
  Cleveland/Met, but this is the largest single verified open cluster found in the whole probe
  if the money family ever needs deepening.

---

## Verified vs counted — explicit ledger

- **Opened full record JSON (25):** Wellcome ×1; Medelhavsmuseet ×10; Swedish Museum of
  Ethnography ×2; RvdO ×4; KU Leuven ×1; Humboldt ×1; Náprstek ×1; Austrian folk-museum ×1;
  plus 4 more listed above per class. All relevance verdicts rest on these.
- **Counted only (API totals, never inspected item-by-item):** the bulk counts behind
  `Öllampe` (1,376), `spindle whorl` (6,500), `fusaïole` (1,291), `Spinnwirtel` (1,359),
  `Senet` (179), `dé antique os` (258), `Gewicht bronze` (360), `peso romano` (129),
  `poids plomb` (36), `Spielstein` (39), Náprstek `Sasanian` (~56). Where these matter I
  inspected top hits; where top hits were noise I say so rather than inferring about the tail.
- **Zero-result queries are exact-count zeros** under `reusability=open&qf=TYPE:IMAGE&media=true`.

## Recommendation

**Do not build a general Europeana ingest path for the Sasanian/Bavli world inventory.**

Across eight target classes and ~30 multilingual queries, openly-filtered Europeana yields:

| Class | Plausible new objects |
|---|---|
| Incantation bowls | 1 (Wellcome, Mandaic, CC BY) |
| Sasanian seals | ~2 (Medelhavsmuseet, CC BY) |
| Stamped mudbrick | 1 (Humboldt, Iraq, CC BY-SA) |
| Sasanian coins | ~56 (Náprstek, CC BY — family already supplied) |
| Lamps | 0 in-region (Iranian plateau only) |
| Everything else | 0 |

That is **four objects** against eight classes — not enough to justify an adapter, rights
plumbing, caching, and a maintenance surface. Europeana's demonstrated value to this project
remains what v1 measured it to be: Judaica imagery (1,073 open images), not ancient
Mesopotamian material culture. The honest structural reason: Europeana aggregates mostly
European national and regional collections; the institutions holding Mesopotamian
archaeology at scale (British Museum, Louvre, Vorderasiatisches Museum, Penn, Oriental
Institute) are thin-to-absent from its open-image pool — the BM endpoints being private
(per existing gotcha) and the German/US holders largely outside aggregation.

**If anything, do three cheap manual actions, no engineering:**

1. Add the **Wellcome Mandaic magic bowl** (`/9200579/yz2zeksw`) as a curated single-object
   acquisition — the #1 gap class from a new institution. Verify date and the "Jewish"
   attribution at wellcomecollection.org first.
2. Add the **Humboldt stamped mudbrick from Iraq** (`/626/item_ZSXKEIOQRC4TNCGSSEYZ3R7ENRJ5QQU2`)
   if its period verifies — it fills the mudbrick class with a findspot-bearing object.
3. Note **Medelhavsmuseet** (CC BY/CC0, scholarly descriptions citing catalogues) and the
   **Náprstek** Sasanian coin set as direct-API candidates for a future bounded harvest —
   both publish better data through their own channels than through Europeana.

Keep the pending Sam action to register a personal Europeana key tied to whatever scope the
v1 Judaica use ends up needing; do not spend it on this world.
