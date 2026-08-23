# Editorial decisions on the Bavli shortlist — 2026-08-23

**Decision-maker:** Claude (ox-alpha), acting as project owner under Sam's explicit
delegation in this session ("you own it… just go and don't ask me questions").
**Scope:** all 20 shortlisted + 2 held candidates of the v7 queue (438 candidates).
**Recorded in:** `data/worlds/babylonian-talmud-review.json` (`editorial_decision`,
`editorial_decision_by` per decision; `editorial` block at top level).
**Effect:** the 13 approvals are compiled by `pipeline world-build` into
`site/src/data/world-pairings.json` and render as "Approved pairings" on the Bavli world
page. Nothing is public until deployment, which remains blocked on a target.

## Criteria applied

- **Contextual approval** requires page-level verified citations from works actually read.
- **Parallel approval** requires object_type_fit = 3, historical_fit = 3,
  functional_fit ≥ 2, no unresolved question that could change the pairing, and a findspot
  in the Bavli's region (or an argument that survives the distance).
- Anything resting solely on a Qasr-i Abu Nasr (Fars) object, on an unestablished object
  function, or blocked on a museum query stays a **research question**.
- Holds stay holds.

## Approved (13)

### Contextual (5)

1. **met:322405 Incantation bowl (Aramaic, Ctesiphon) × Shabbat 61a:16** — ss=3. The bowls
   self-designate *qmyʼ*, the Bavli's own word (Shaked/Ford/Bhayro p. 8); spells executed by
   a professional (p. 7). Strongest lead in the project.
2. **met:322408 Bronze amulet case (Ctesiphon) × Shabbat 61a:16** — ss=3. Bohak pp. 370–373:
   the tube is why the test could only be an outcome test; Naveh & Shaked p. 14: the case is
   the container the rolled amulet goes into.
3. **met:322405 × Sanhedrin 67b:11** — ss=2→ supported. Abaye's מָנָא division; the vessel
   class the v3 review declared missing and the date repair found.
4. **met:322771 Glass stamp seal, Brunner cat. 204 (Ctesiphon) × Avodah Zarah 31a:10** —
   ss=2. Azarpay confirms the clay-and-seal practice almost verbatim; the object is in the
   Met's own published corpus (the re-pairing the earlier hold specified).
5. **met:322538 Ring seal × Shabbat 60a:3** — ss=2. Brunner's "omnipresence" claim;
   **newly strengthened**: Ehsani-Chombeli 2025 (read in full) verifies גּוּשְׁפַּנְקָא =
   Middle Persian signet ring at scholarly level. The gendered-split counterpoint stands,
   now with Bivar's open-access datum that women owned seals in their own names.

### Parallel (8) — every one a Ctesiphon object

6. **met:322742 Ceramic lamp × Shabbat 46a:7** (naphtha lamp). Fuel question remains open —
   approved on object/passage fit, not fuel evidence; assertion says so.
7. **met:322406 Ceramic bowl × Shabbat 43a:1** (inverted over the lamp; rim covers it).
8. **met:322783 Spindle whorl × Megillah 14b:4** ("a woman spins even while she talks");
   Kossowska-Janik 2016 added as object-class support (Turkmenistan, noted as such).
9. **met:322676 Storage jar, 86 cm × Avodah Zarah 65a:9** (the hundred-jar wage unit).
10. **met:322402 Jug × Chullin 107a:9** (Huzal's earthenware quarter-log vessel).
11. **met:322628 Stucco window roundel × Eruvin 76b:7** (62 cm vs four handbreadths; shows
    the round screen the square rule omits).
12. **met:322780 Bronze bracelet × Shabbat 63b:6** (ornament ⇒ utensil ⇒ impurity).
13. **met:322716 Glass flask × Shabbat 78b:1** (the perfume-flask measure).

## Retained as research questions (7)

- met:322425 belt buckle × Shabbat 59b:11 — Fars findspot; אֲרוּקְתָּא sense unverified.
- met:323199 die × Sanhedrin 24b:15 — Fars; no OA study links kubbiya rulings to finds.
- met:323196 palette × Shabbat 109a:1 and × 77b:4 — Fars; Met records no function.
- met:322800 goblet × Shabbat 76b:7 — **blocked on the open Met dimension query** (which
  axis is 3.48 cm?).
- met:323474 armour × Shabbat 62a:6 — Fars; splint-vs-scale unresolved against זרדא.
- met:322642 glazed brick × Bava Metzia 118b:2 — glazed architectural brick vs the
  sun-dried mudbrick the Mishnah means.

## Holds unchanged (2)

- images-sculpture hold (needs a Sasanian royal image with Mesopotamian findspot).
- פְּשִׁיטָא hold (needs numismatic identification of the coin).

## New scholarship integrated this session (all read in full unless noted)

Ehsani-Chombeli 2025 (*Language Studies* 15(2)) — gushpanka entry; Minov 2021 (*Entangled
Religions* 12) — corroborates from the Mesopotamian side that worn metal amulets there are
literarily attested but archaeologically near-absent (added to all three amulet leads;
explicitly does NOT discuss the sugya, so no upgrade); Kossowska-Janik 2016 (*Ethnobiology
Letters* 7); Bivar, "A Sassanian Iconography of the Dēn."

Still unfound after genuine effort: any OA source connecting Shabbat 46a:7 to naphtha as a
distinctively Babylonian fuel; OA full texts of Gignoux & Gyselen 1989 and Shaked 1994
(*Irano-Judaica III*, the likely home of kamar/zarda/sanvarta/puzmekei verifications —
highest-value PDF request remaining).
