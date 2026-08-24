# Defense pass findings — 2026-08-24 (ox-alpha, scholarship defender)

Working notes for the adversarial review of the 13 approved Bavli pairings. Machine record:
`defense_review` fields in `data/worlds/babylonian-talmud-review.json`. Dated summary appended
to §10 of `data/worlds/babylonian-talmud-review-report.md`.

## Verdicts

| # | Lead | Class | Found | Recommend |
|---|------|-------|-------|-----------|
| 1 | met:322405 × Sanhedrin 67b:11 | contextual | supporting | none |
| 2 | met:322405 × Shabbat 61a:16 | contextual | supporting | none |
| 3 | met:322408 (amulet case) × Shabbat 61a:16 | contextual | supporting | none |
| 4 | met:322628 (window roundel) × Eruvin 76b:7 | parallel | supporting (new support found) | none |
| 5 | met:322780 (bracelet) × Shabbat 63b:6 | parallel | supporting | none |
| 6 | met:322742 (lamp) × Shabbat 46a:7 | parallel | supporting (one nuance recorded) | none |
| 7 | met:322771 (glass seal) × Avodah Zarah 31a:10 | contextual | supporting | none |
| 8 | met:322538 (ring seal) × Shabbat 60a:3 | contextual | supporting (after citation fix) | none |
| 9 | met:322676 (jar) × Avodah Zarah 65a:9 | parallel | supporting | none |
| 10 | met:322402 (jug) × Chullin 107a:9 | parallel | supporting | none |
| 11 | met:322716 (flask) × Shabbat 78b:1 | parallel | supporting | none |
| 12 | met:322406 (bowl) × Shabbat 43a:1 | parallel | supporting | none |
| 13 | met:322783 (whorl) × Megillah 14b:4 | parallel | supporting | none |

**Zero revocation recommendations. Zero real counter-evidence.**

## What was actually verified live this pass

- **Shaked/Ford/Bhayro 2013** — both load-bearing quotes re-verified VERBATIM against the
  archive.org full text ("written individually according to need … normally executed by a
  professional"; "It is sometimes called qmyʼ 'amulet' … a root that denotes the practice of
  binding an amulet to the arm"). The URL in the JSON still resolves to the full text.
- **Minov** — article page fetched. **Citation was wrong**: it is *Entangled Religions*
  13(3), Article 9873, DOI 10.46586/er.13.2022.9873, published 2022-09-23 — NOT vol. 12
  (2021). Corrected on all three decisions that carry it.
- **Kossowska-Janik 2016** — page fetched; abstract matches every claim we cite (102 whorls,
  Late Sasanian Gurukly Depe, cotton-spinning proposal, Turkmenistan limit correctly stated).
- **Ehsani-Chombeli 2025** — journal page fetched; גּוּשְׁפַּנְקָא is among the 24 examined
  words; volume/pages/DOI match our citation exactly.
- **CAIS "A Sassanian Iconography of the Dēn"** — fetched in full. **Mis-attributed in our
  JSON to Bivar as author.** The essay is by GHERARDO GNOLI (1993); it QUOTES Bivar's BM
  catalogue p. 25 ("on at least two seals with this subject … the accompanying names show
  that the owners were women"). Citation corrected; the datum survives and still counters
  Rava's gendered split at Shabbat 60a:3.
- **Met API, all 12 objects, live** — all eleven Ctesiphon objects return subregion
  "Ctesiphon" + Rogers Fund 1932 + Sasanian culture; ring seal 25.80 remains "Iran or
  Mesopotamia", exactly as its lead states. Bowl 32.150.90's title confirms "Aramaic
  inscription". No record withdrawn or re-attributed.
- **Brunner 1978** — NOT re-checkable this pass: resources.metmuseum.org serves an Incapsula
  bot-challenge (212-byte HTML) to curl AND webfetch, and the scan has no text layer anyway.
  Cat. 204 = 32.150.194 and cat. 224 = 25.80 stand as previously verified against rendered
  scan pages. Flagged honestly in both defense_review entries rather than silently trusted.

## Counter-evidence hunted, what came back

- **Naphtha (Shabbat 46a:7)** — no OA source connects Rav Yehuda's statement to Babylonia-
  specific fuel; the honest null from 2026-08-23 stands. One genuine nuance: naphtha seeps
  are attested in PERSIA too (Herodotus 6.119, Ardericca wells), so the assertion's
  "distinctively Mesopotamian fuel / not the Sasanian world at large" framing mildly
  overstates. This does not touch object/passage fit (the approval's actual basis). Recorded
  in the lead's defense_review note; decision unchanged.
- **Ctesiphon provenance chain** — confirmed via Met's own Heilbrunn essay (Chaves Yates
  2018): Second Expedition Nov 1931–Feb 1932, joint with Berlin, partage division via
  Berlin's half, Dimand selected 466 objects. NUANCE FOUND: "the divided finds are from both
  expeditions," so a Rogers-Fund-1932 Ctesiphon object may have been excavated in the German
  1928–29 season rather than by the joint campaign. Findspot (Ctesiphon) is unaffected;
  several leads' prose saying "the museum's own 1931–32 expedition" should be read as the
  joint campaign's division of finds. Recorded per-lead where relevant.
- **Wrong-date/provenance disputes for the specific objects** — none located. No scholar was
  found disputing any pairing or identification.
- **Paywalled-only claims encountered** (not used): Gignoux & Gyselen 1989 remains
  unobtainable open-access; nothing else rested on uncheckable sources.

## Missed support found (added)

1. **Chaves Yates 2018** (Met Heilbrunn essay) — provenance/partage documentation for all
   Ctesiphon leads; also states stucco wheels served as windows. Added to 11 leads.
2. **Met object record 32.150.1** — the roundel is identified BY THE MET as a wheel-shaped
   WINDOW from Ma'aridh II, fallen from height (exc. O.1404). Direct support for Eruvin 76b:7.
3. **Met object record 32.150.163** — lamp excavated in a house at Ma'aridh II (O.1528).
4. **Connan et al. 1999** (Phil Trans B, OA via PMC) — antiquity of Mesopotamian petroleum
   exploitation; explicit LIMIT recorded (no lamps, no Talmud).

Count of genuinely new verified sources added: **4**. Citations corrected: **2 kinds**
(Minov ×3 entries; Bivar→Gnoli ×1 entry).

## Process lessons (also filed in AI Handoff)

- **Citation drift is real even in hand-curated files**: one wrong year/volume (Minov) and
  one authorship error (Bivar→Gnoli) survived two earlier read-in-full passes. Re-fetching
  the landing page of every cited URL is cheap and catches these.
- A museum PDF endpoint returning HTTP 200 does not mean you got the PDF — check bytes
  (Incapsula challenges are 212-byte HTML pages).
