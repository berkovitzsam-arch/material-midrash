# The Physical World of the Rambam — curatorial review of the pilot discovery queue

**Reviewed:** `data/worlds/rambam-pilot.json` — **all 321 candidates**, generated 2026-08-24 against `rambam.json` (11 families, 26 catalog groups, 162 distinct refs).
**Reviewer:** ox-alpha, to the standard of `babylonian-talmud-review.json` and its prompt (`docs/prompts/2026-08-01-bavli-pilot-reviewer.md`), adapted per the Rambam lexical-scoping and world-scoping files.
**Machine record:** `data/worlds/rambam-review.json` (one decision per candidate id; mechanically validated).

## Headline ledger

| Decision | Count | Link types |
|---|---:|---|
| **Shortlisted** | **5** | 2 contextual · 3 parallel · 0 direct |
| Held | 1 | — |
| Rejected | 315 | — |
| **Total** | **321** | |

Yield: **1.9% shortlisted** (Bavli v7 yield was ~4.8%). The low rate is structural, not a failure of execution: this queue is dominated by duplicated ref-groups across twin objects (the two Met coin weights absorb 86 candidates between two families), and by five families whose every object sits outside the perimeter. Where an in-perimeter object met a measured strong lexeme, the pairing was excellent.

## 1. Executive conclusion: did the reversed method work?

Yes — and it worked exactly where the lexical scoping said it would. The flagship prediction of `rambam-lexical-scoping.md` ("Theft 8:4 is the exact legal hook for Fatimid glass coin weights") survived full passage reading and live object verification, and gained a scholarly citation read this session that upgrades both leads to `contextual`. Everything else the scoping predicted also held: Temple vocabulary flooded three families and was rejected on boundary_of_claims #1; unit-of-account terms produced zero pairings; and the binding constraint is now demonstrably the OBJECT side in lighting, scribal culture, medicine, ritual objects, house fittings — plus one surprise: money, whose only real coin never reached the queue at all (§8, finding 1).

What the review adds that no prior artifact had: **every one of the 162 matched passages has been read in Hebrew from Sefaria this session**, and every object behind a non-reject verdict has been re-verified live against museum APIs (Met API healthy on 2026-08-24; AIC and Cleveland open APIs; all images HTTP 200).

## 2. Shortlist

| # | Candidate | Object | Passage | Type |
|---|---|---|---|---|
| 1 | weights-scales-measures × Theft 8:4 × משקלות | met:442875 Coin Weight (glass, Egypt, 11th c.) | Mishneh Torah, Theft 8:4 | contextual |
| 2 | weights-scales-measures × Theft 8:4 × משקלות | met:443177 Coin Weight (stamped glass, Egypt, 13th–14th c.) | Theft 8:4 | contextual |
| 3 | kitchen-ceramics × Forbidden Foods 6:21 × קערה | aic:15879 Bowl Fragment with Hare Decoration (Old Cairo, Fatimid) | Forbidden Foods 6:21 | parallel |
| 4 | lighting × Esther 4:12 × נר | met:327478 Lamp (Central Asia — OUT of perimeter) | Scroll of Esther and Hanukkah 4:12 | parallel (gap question only) |
| 5 | scribal-book-culture × Tefillin 1:16 × ספר תורה | met:448546 Inkwell (probably Syria — OUT of perimeter) | Tefillin, Mezuzah and Torah Scroll 1:16 | parallel (gap question only) |

### The strongest leads

1. **Theft 8:4 × the glass coin weights (contextual).** MT forbids making scale weights of iron, lead "or other metals like these… because they rust and diminish," and prescribes stone **and glass (זְכוּכִית)** instead. The objects are stamped Fatimid/Ayyubid Egyptian glass coin weights — the class scholarship identifies as coin-weighing equipment (Khamis 2014, *'Atiqot* 77, read in full this session: caliphal-name stamps, dinar/dirham denominations, ~2,000 known). The halakha's anti-drift material logic and the archaeological class's function are the same fact from law and from earth. Drafted assertion is in the JSON entry. Honest ceiling: `contextual`, scholarly_support 2 — Khamis establishes the class and its function but never discusses the passage.
2. **Forbidden Foods 6:21 × AIC 15879 (parallel).** A bowl in which meat was salted is permanently disqualified "for the blood has been absorbed in its pottery (חֲרָסֶיהָ)" — beside an actual luster bowl fragment excavated at **Old Cairo itself**, Maimonides' own city. The pairing publishes its own open question: luster implies glaze, and whether glazed ware still absorbs (and remains כלי חרס for this law) is not settled by the passage.
3. **Esther 4:12 gap question (met:327478).** The pauper who sells his cloak to buy oil and lamps makes the lamp a market commodity; the only lamps in the census are Central Asian and Fars pieces outside the perimeter. Published as a named acquisition-gap research question stating geography plainly — the drain-pipe precedent, never an implicit fit.
4. **Tefillin 1:16 gap question (met:448546).** The ruling turns on a scribe **dipping his kolmus in ink** before God's Name — the instant an inkwell exists for. The best functional match in the queue, attached to a "probably Syria" inkwell explicitly labeled out-of-perimeter in its own assertion, because the census holds zero in-perimeter inkwells.

## 3. Held — exactly what is missing

- **cleveland:123967 (Luster Bowl with Antelope) × Forbidden Foods 6:21.** Identical logic to the shortlisted AIC bowl, blocked on one thing: the Egypt/Fustat attribution lives only in Cleveland's culture string (weak `culture_derived_place` tier; no recorded findspot). One provenance query to Cleveland promotes it; the glazing question applies equally. This mirrors the Bavli holds blocked on museum queries.

## 4. Rejection patterns (ranked by how many candidates each explains)

1. **Object-type mismatch (≈62 money candidates + 44 dress + 8 seals):** coins-passages paired to a glass *weight*, tallit-law paired to tiraz *fragments*, signet-ring law paired to an Iranian *stamp seal*. The lexeme was right; the object was the neighboring kind of thing.
2. **Unit-of-account / hypothetical casuistics (18 משקל, most דינר/שקל hits):** sums, thresholds, body-weight pledges, estate arithmetic. Does the ruling describe practice or merely define liability? Mostly define liability.
3. **Temple-vocabulary trap (≈35):** Vessels of the Sanctuary incense weights, Daily Offerings menorah lamps, Sheqel Dues tax machinery, Chosen Temple goblets and table replication, Trespass 7:3 heqdesh lamps. Boundary_of_claims #1 transfers verbatim from the Bavli מנורה/אבנט gotcha and did its job.
4. **Out-of-perimeter geography (59 lighting + 70 scribal + 8 seals):** Fars/Central Asia/Nishapur/Amalfi/Syria/Iran objects cannot carry implicit in-world pairings; two were converted into explicit gap questions, the rest rejected.
5. **Homograph noise (≈10):** דיו = "enough" (Maaser Sheni, pruzbol, Iggeret Kana'ut colophon); חותם = blessing-closing formula (Prayer 12:15, 2:18). Caught by reading; none configured.
6. **Redundancy suppression (deliberate):** where one object already carries a family's lead, near-duplicate rulings on the same object were rejected as double-listing (Vessels chs. 13–14 purity mechanics against a bowl that already has FF 6:21).

## 5. Findings by material family

| Family | Candidates | Shortlist | Verdict |
|---|---:|---:|---|
| weights-scales-measures | 24 | 2 | **Flagship.** Balanced on both sides; Theft 8:4 is the best passage-to-object fit in the world. |
| money-coinage | 62 | 0 | Object mismatch throughout; the real dinar was cap-displaced (§8). Text side rich, object side absent-by-artifact. |
| kitchen-ceramics | 48 | 1 (+1 hold) | Purity casuistry dominates the corpus side; the usable leads are the kashrut-in-use ones. Glazing question surfaced. |
| lighting | 59 | 1 (gap) | Corpus-rich / object-poor exactly as scoped; every queue object out-of-perimeter. Top acquisition target. |
| scribal-book-culture | 70 | 1 (gap) | Five-for-five genuine scribal-tool passages (קולמוס) meet ZERO in-perimeter objects. Retag before concluding scarcity. |
| dress-tiraz | 44 | 0 | In-perimeter objects fail Fringes 3:1's own definition of the obligated garment. Join needs an economy frame, not lexeme identity. |
| rings-seals | 8 | 0 | His own seal attested (Iggeret Kana'ut 109) vs zero in-perimeter seals. Gap noted. |
| furniture-household | 6 | 0 | Dead-family verdict stands; the one tray is Syrian on weak evidence. |
| house-fittings, medicine-vessels, ritual-objects | 0 | 0 | No objects → no candidates. Pure acquisition upside. |

## 6. Lexemes

No configuration change is recommended; the queue confirmed the measured verdicts in `rambam-lexical-scoping.md` rather than overturning them. Three notes for the file:

- **משקל behaved exactly as measured** — all 18 queue hits were unit-of-account, body-weight pledges, metrology tables or Temple incense. Never promote it; משקלות carries the family.
- **Two homographs reached the queue despite exact search** (דיו-"enough", חותם-blessing formula): the per-ref check discipline is load-bearing even for "clean" terms.
- **New find worth wiring eventually:** Esther 4:4 — a *bowl filled with oil and ringed with wicks* counts as multiple Chanukah lamps if covered — a bowl-as-lamp passage nobody proposed, surfaced only because a קערה candidate landed there.

## 7. Collection gaps exposed by the review

Families with strong text and zero (or out-of-perimeter) objects, ranked by text strength:

1. **Ritual objects (known, confirmed):** shofar/lulav/etrog legislation — all strong — against nothing. Ethrog containers survive in Islamic-world collections.
2. **Lighting:** the corpus's richest domestic-lighting legislation (Chanukah ch. 4, Sabbath ch. 5 wick/oil physics) against zero in-perimeter lamps. Fatimid/Ayyubid Egyptian lamps are common at auction tier.
3. **Scribal/book culture:** קולמוס 5-for-5, ink chemistry (Sabbath 11:15–16), tik/mantle law, geniza-in-a-clay-vessel burial (Tefillin 10:3) — against zero in-perimeter implements. **Retag first** (57 Met + 25 Cleveland records counted in the dossier; ~11 classified).
4. **Medicine:** the working physician's vocabulary (רופאים' container, מרקחת collyrium) against one dropper.
5. **Money — newly named:** MT's physical-coin passages (Robbery 14:10 mint-marks; Sales 12:11 money-changers; Marriage 16:6 regional coinages) want an actual Fatimid/Ayyubid coin, which exists in the DB but not in the queue (§8).
6. **House fittings** (windows/doors/keys — Benaki-pattern manual acquisition) and **seals/signets** (his own seal attested, none in census).

## 8. Pipeline improvements, ranked by expected value

1. **Fix cap displacement in money-coinage.** The census's only actual coin (met:323475, gold dinar ca. 1177–94, Qasr-i Abu Nasr) received **zero** money candidates while the two glass weights absorbed all 62 as mismatches — the fan-out cap let the weights take every slot on their cross-family strength. Cheapest fix: exclude "coin weight" objects from money-coinage's museum terms entirely (they belong to weights-scales-measures alone).
2. **Acquire before re-running discovery.** Five families bind on objects; a re-run against this census reproduces the same out-of-perimeter stand-ins. This is the Rambam-world version of the Bavli finding that more lexemes stop helping.
3. **Retag scribal records** (inkwell/pen-box sub-family pass over Met+Cleveland holdings) before any conclusion about scribal scarcity.
4. **Cleveland provenance query** upgrades 87 weak-tier Egypt groups; resolves the hold directly.
5. **Title-proxy leakage guard:** "Coin Weight" proxies harvested correctly but scored credit in money contexts they cannot serve; scope title-proxy matches to their own family.

## 9. What must not be published yet

- **Nothing in this review is approved.** Shortlisting is a reading list for Sam, not curation; there is no editorial-decision layer for this world yet (the Bavli's `editorial_decision` pattern should be replicated before anything ships).
- **The two gap-question leads (lighting, scribal) may be published only AS questions** with the out-of-perimeter geography visible in the sentence, never as pairings. Their assertions say so; do not trim it.
- **met:443177's dating** ("13th–14th century") overlaps the band only partially; do not caption it "Ayyubid" without resolving which side of 1250 it falls on (Bates 1982's JESHO article is the likely resolver — paywalled, unread).
- **Mikhtav HaMeyokhas la-Rambam 13** (silver pen, saffron ink) must always be cited as the pseudo-epigraphic appendix inside Iggerot HaRambam, never as Maimonides' halakhic voice.
- **Khamis 2014 does not discuss Mishneh Torah.** Cite it for the object class and function only; it cannot upgrade either Theft 8:4 lead past `contextual`.

## 10. Sources consulted

- **Read in full (open access, this session):** Khamis, Elias. 2014. "A Fatimid-Period Glass Weight from Bet She'an (Youth Hostel)." *'Atiqot* 77, Article 3 (Hebrew pp. 147–148; English summary p. 131\*). DOI 10.70967/2948-040X.1665. PDF downloaded from publications.iaa.org.il and read. Cited on both Theft 8:4 leads.
- **Corpus:** all 162 matched passages fetched live from Sefaria (v3 texts API, Hebrew versions; English used only as an aid), read in full, including the Khiddushei HaRambam and Mikhtav HaMeyokhas items inside Iggerot HaRambam.
- **Objects verified live (2026-08-24):** met:442875, met:443177, met:323475, met:327478, met:448546 (Met collection API — healthy today, fields populated); aic:15879 (AIC v1 API, CC0, Old Cairo origin field confirmed); cleveland:123967 (Cleveland open access API, CC0, culture string confirmed). All primary images HEAD-checked HTTP 200.
- **Identified, paywalled, NOT read (top scholarly asks for this world):** Balog, "The Fatimid Glass Jeton" (*Annali Ist. Ital. Numismatica* 18–20, 1971–73); Bates, "The Function of the Fatimid and Ayyubid Glass Weights" (*JESHO* 24, 1981); Morton, "Glass Coin Weights," in Contadini (ed.), *Fatimid Art at the Victoria and Albert Museum* (1998).
- **Not consulted:** Goitein's *A Mediterranean Society* (unobtainable-open, per the scoping dossier); Encyclopaedia Iranica (standing 403); the Guide (excluded from corpus pending its Hebrew-path resolution).
