# Corpus-side lexical scoping — The Physical World of the Rambam

**Date:** 2026-08-23 · **Author:** ox-alpha
**Status:** measured and classified to the Bavli lexical-inventory standard. **Nothing is wired into `rambam.json`; no discovery has run.** This file is the only artifact created by this session.

Companion to [`docs/research/rambam-world-scoping.md`](rambam-world-scoping.md) (the proposals), [`data/worlds/rambam.json`](../../data/worlds/rambam.json) (the UNMEASURED config), and the methodological gold standard [`babylonian-talmud-lexical-inventory-report.md`](../../data/worlds/babylonian-talmud-lexical-inventory-report.md).

| | |
|---|---|
| Forms searched | **62** (31 proposed/base terms + inflections, plene/defective and Aramaic variants) |
| Method | `pipeline.sefaria.search_corpus`, `field: exact`, Hebrew/Aramaic only, deduped by ref — identical to what the world pipeline itself runs |
| Corpus filters | the **15 clean filters already in `rambam.json`**: fourteen `Halakhah/Mishneh Torah/Sefer …` paths + `Responsa/Rishonim/Rambam/Iggerot HaRambam`. No commentary contamination anywhere in these numbers — every count below is strictly cleaner than the scoping dossier's first pass |
| **strong** | 21 |
| **usable** | 17 |
| **weak** (real sense, unit-of-account or single-passage yield) | 3 |
| **review-only** (real object sense buried under a homograph) | 2 |
| **reject-homograph** | 6 |
| **zero-with-variants-tried** | 8 |

Every verdict was reached by reading the top 3–5 matched Hebrew passages **in context**, never from the counts.

---

## 1. Method

Each term was run through the pipeline's own search function against exactly the corpus filters wired into `rambam.json`, with `limit=25` so up to 150 indexed versions were fetched and deduplicated before sampling. For each form this file records: raw hit total (**version-counted**, not unique-passage-counted, per the standing gotcha), the number of deduped refs returned (capped at the sample), and a verdict from reading matched forms in context.

Spelling discipline followed the Bavli lessons: before accepting any suspicious low count, inflected plurals (`משקלות`, `כוסות`, `קערות`, `מיטות`, `כורים`), singulars (`מאזן`, `פתיל`, `קנקן`), Aramaic forms (`קערא`, `דיותא`, `פילכא`), and plene/defective alternates (`מיטה`/`מטה`) were tested. 62 forms were searched in three batches with ≥1.2 s between requests; all responses are in Sefaria's standard disk cache (`data/cache`).

One retrieval anomaly is recorded because it costs real recall: **`קסת` returns 0 while `בקסתּוֹ` demonstrably exists in the corpus** (Iggerot HaRambam, *Khiddushei HaRambam* 170: "היה בקסת כדי אות" — surfaced as a *matched context* of the `דיו` search, never by its own headword). Exact search does not reliably reach prefixed rare forms. Any future "zero" verdict on a rare noun should be cross-checked through a co-occurring term's results before it is believed.

---

## 2. The headline

> **The Rambam world is text-rich almost everywhere the Bavli was, and its one genuinely empty corpus zone — furniture and house fittings as *surviving objects* — is empty on BOTH sides.** Unlike the Bavli, whose biggest imbalance was object-rich/text-poor seals, the Rambam world's imbalances nearly all point the same direction: **more lexemes cannot help lighting, medicine, ritual objects, or house fittings — only more (or better-harvested) objects can.**

And one structural finding up front: **the census's largest single family, 132 Cleveland bone spindle whorls (29% of all 449 catalog groups), has essentially no corpus side.** Measured: `פילכא` 0, `פלך` reject-homograph (= district, exactly the Bavli trap), `אורג` weaver usable at 10 hits. Spinning as such is legislated through weaving outcomes, not the tool. Do not build a spindle-whorl pairing family on this evidence; treat the whorls as an honest gap.

---

## 3. Per-family tables

Raw totals are version-counted. "Refs" = deduped refs sampled (ceiling 25).

### Weights, scales, and measures — the best-balanced family in the world

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| מאזנים | scales/balance | 49 | 25 | **strong** | Theft 8:10 fixes the *dimensions* of a shopkeeper's balance (cord a tefach, pans a tefach off the ground); Rest on a Holiday 4:20 bans weighing on yom tov because one watches the pans. Noise: מזל מאזניים = Libra (Kiddush HaChodesh 19:3). |
| משקל | weight | 76 | 25 | usable | Mostly unit-of-account ("משקל שבעה עשר דינרין", Eruvin 1:12); the physical-object hits live in the plural below. |
| **משקלות** | scale weights | 6 | 3 | **strong** | Theft 8:4: "**one may not make weights of iron or of lead or of other metals… because they rust and diminish**." Vessels 9:9: broken weights stay pure. Six hits; among the most valuable in the file — the exact legal hook for Fatimid **glass** coin weights. |
| מדה | measure | 45 | 23 | usable | Sabbath 23:13 forbids measuring on Shabbat; Theft 7:10 lists מדה/משקל/מנין together; Sales 28 rope-measuring. Real metrology, some abstract usage. |
| מאזן | (singular probe) | 10 | 6 | **reject-homograph** | All sampled hits are אֹזֶן "ear" (מֵאֹזֶן לְאֹזֶן, "from ear to ear"). Do not configure. |

### Money and valuation

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| **מטבע** | minted coin *(new — not in the original proposal)* | 35 | 19 | **strong** | The physical-coin win condition the dossier asked for, found: Robbery & Lost Property 2:11 (stolen silver melted into a coin can be re-melted back — the coin as an *object* with form-value); 14:8 (finding a coin); Appraisals 2:9 defines מטבע כסף/נחשת minimums; Sheqel Dues 1:5 contrasts "the coinage of that time" with the sacred shekel. Configure this, not just דינר. |
| דינר | dinar | 155 | 25 | usable | Unit-of-account dominant, as warned; Sales 12:9 (remelting gold dinars) and the Eruvin 1:12 metrology chapter are the physical exceptions. |
| שקל | shekel | 51 | 25 | usable | Hilkhot Sheqel Dues ch. 3 is genuine coin-handling law (the שלחני weighs the half-shekel; the קלבון surcharge). Temple-era subject matter, but the weighing practice is physical. |
| פרוטה | prutah | 191 | 25 | weak | Confirmed unit-of-account: nearly every hit is שוה פרוטה valuation thresholds. Biggest raw number in the run and among the least useful — the Bavli markets-money lesson transfers verbatim. |
| זוז | zuz | 122 | 25 | weak | Same: ketubot and sales sums. Keep out of pairing configuration. |
| דרהם | dirham | **1** | 1 | **weak — but OVERTURNS the published zero** | The dossier/config record דרהם as a measured 0. With clean filters it returns exactly **one** hit — Iggerot HaRambam, *Khiddushei HaRambam* 37, where Maimonides cites his father Maimon on the **dirham as an Egyptian weight-measure** for challah and korban Pesach dough. One passage, and it is precisely a contemporary-Egyptian-metrology passage. Upgrade from `pairable: false` to a single-passage lead. |

### Kitchen and ceramics

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| כלי חרס | earthenware vessel | 153 | 25 | **strong** | The generic pottery word of Keilim chs. 13–15 (air of a clay vessel, tzamid patil rescue, shard sharpness at 18:15). Unambiguous object sense throughout. |
| חר׸ | pottery (bare) | 263 | 25 | **strong** (redundant) | Same corpus; bare form adds nothing over the phrase. Configure the phrase. |
| תנור | oven | 133 | 25 | usable | Construction law is physical (Vessels 16; Neighbors 9:11: no oven in an upper room without four cubits of flooring — a real building-code detail), but much sits inside purity casuistry. |
| **כירה** | stove/brazier | 35 | 18 | **strong** | Vessels 15:13–19 (stoves of stone, metal, clay joined with mud), Sabbath 3:10 (gerufa u-ksuma). **This corrects the config:** the proposed `כירים` (raw 2) is effectively absent — MT writes the singular כירה. Replace the term. |
| כוס / כוסות | cup | 73/49 | 25 | **strong** | Four cups of Passover, kiddush cups, cups of the Yom Kippur service, mourners' cups (Mourning 13:6 washes קערות וכוסות וקיתונות וצלוחיות). Khiddushei HaRambam 194 defines כוס as "a vessel made for holding drink". |
| קערה / קערות | bowl | 20/16 | 10 | usable | Salting bowls (Forbidden Foods 6:21 "נבלע הדם בחרסיה"), the Chanukah oil bowl (Esther 4:4), temple candelabrum calyx simile. Real object, smaller yield. |
| כור / כורים | furnace (as proposed) | 79/2 | 25 | **reject-homograph** | In MT כור is overwhelmingly the **kor dry-measure** (Plaintiff 3:11, Sales 28, Creditor 7:9). By-product worth keeping: *Khiddushei HaRambam* 173 glosses **פי כור** as the smelter's bellows-nozzle (Arabic *fūr*) — a craft word that survived into his Arabic environment. |
| קערא | bowl (Aramaic) | 0 | — | zero-with-variants | Expected: MT is Hebrew. |

### Lighting — text-rich, object-poor (the mirror image of the Bavli)

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| נר | lamp | 102 | 25 | **strong** | Homograph audit performed: **no ploughing sense found in any sampled hit** — the Bavli's נִיר trap does not occur here. Ner chanukah legislation (Esther 4:1–14) is domestic and concrete. Some Temple-lamp noise (Daily Offerings 3:13). |
| נרות | lamps (pl.) | 32 | 16 | **strong** | Esther 4:2 counts eighty lamps by night eight; Rest on a Holiday 4:7 a wick strung between two lamps. |
| פתילה | wick | 10 | 5 | **strong** | Sabbath 5:5 legislates **wick materials** (wool, hair, cedar-flax…) — a materials list for a consumable object class. |
| פתיל | wick (sing.) | 76 | 25 | **reject-homograph** | Dominated by **צמיד פתיל**, the sealed lid-binding of purity law (a different פתיל: cord). Configure פתילה, never bare פתיל. |

The object side holds **2 lamps**. The corpus side is rich. Only acquisition moves this family.

### Scribal and book culture

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| **קולמוס** | reed pen *(new)* | 5 | 5 | **strong — best find of the run** | Sabbath 18:4 (carrying a reed to make a pen reaching to his fingertips); Divorce 3:4 (a get rewritten with a passed quill); *Mikhtav HaMeyokhas la-Rambam* 13 — "take a **kolmus of refined silver**… make ink of rose-water and saffron"; Khiddushei 170 (pen, ink, and inkwell measured against each other). Five hits, every one about the scribe's physical tool. Pairs directly with the census's 7 inkwell/pen-box groups and the Geniza-scribe frame. |
| דיו | ink | 66 | 25 | usable | Sabbath 11:16 (carrying ink over sikra — writing as physical chemistry); Khiddushei 170 again. Split sense: דיו = "enough" appears (Iggeret Kana'ut 126 colophon). Per-ref check applies. |
| תיק | scroll case/satchel | 10 | 5 | **strong** | Prayer 11:14 (a tik for a Sefer Torah bought with its sale-price); Sabbath 23:28 (rescuing a tik tefillin with its contents on Shabbat); Vessels 4:1 the barber's tik. Exactly the object the config hoped for. |
| תפילין | tefillin | 79 | 25 | **strong** | Current mitzvah object, legislated by a daily wearer in Fustat (Tefillin chs. 1–4). |
| ספר תורה | Torah scroll | 158 | 25 | **strong** | Production law is physical: skins, sewn seams, rollers, the tik and mantle (Tefillin 1:14, 10:2–4). |
| מזוזה | mezuzah | 41 | 21 | **strong** | Doorpost placement law (Slaves 3:9 discusses the mezuzah relative to the door) — current domestic ritual object. |
| קנקנת / קנקן / קסת | jug / inkwell | 0 / 0 / 0 | — | zero-with-variants-tried | Genuine zeros across base, singular, and Biblical forms — **except** the prefixed-form anomaly in §1: `בקסתו` exists inside Khiddushei HaRambam 170. Treat "MT has no inkwell word" as unproven-but-likely; the inkwell enters the config through `דיו` and `קולמוס` contexts instead. |
| דיותא | inkwell (Aramaic) | 0 | — | zero-with-variants | The Bavli's Aramaic form is absent from MT, as expected. |

### Dress and tiraz textiles

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| טלית | tallit/mantle | 59 | 25 | **strong** | Fringes 2:7: "**one who buys a tzitzit-ed tallit in the market — from an Israelite it retains its presumption; from a gentile merchant it is kosher**" — a retail purchase scene in a mixed medieval economy. Also ordinary property in theft/appraisal law. |
| ציצית | fringes | 60 | 25 | **strong** | Fringes chs. 1–3: attachment, materials, purchase. Current garment. |
| חלוק | robe | 45 | 25 | **review-only** | Three senses interleaved: חילוק "division" (Rest on a Holiday 1:3); חָלוּק **garment** in mourning-tearing law (Mourning 8:6: "who has no chaluk to tear…"); and a sieve-like drinking strainer called chaluk (Vessels 22:9). Needs disambiguation before pairing. |
| אבנט | belt | 10 | 5 | **reject-homograph** | Confirmed priestly/Temple-dominant (Vessels of the Sanctuary 8:9, 10:4), plus a mattress-strap sense (Vessels 21:8). The Bavli gotcha transfers intact; keep it out of dress-tiraz. |

### Rings and seals

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| טבעת | ring | 34 | 18 | usable | Mixed but salvageable: Temple rings (slaughter-ring posts) and vessel rings pollute; **Sabbath 19:3 is the gem** — "a ring bearing a seal is a man's ornament, not a woman's; without a seal, a woman's" — gendered signet law in one halakha. Per-ref check required, as pre-flagged. |
| חותם | seal/signet | 77 | 25 | usable | Split: sealing barrels (Forbidden Foods 13:8 "חותם בתוך חותם"), signet rings (Sabbath 19:3), the blessing-closing verb. Highlight: **Iggeret Kana'ut 109 ends "בכאן חותם הנשיא ותחת החותם כתב זה" — the Nagid's own seal attested in Maimonides' letter corpus.** A seal-word whose author used seals. |

### House and fittings

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| חלון | window | 43 | 22 | **strong** | Neighbors 5:6–7:5 is a whole architecture-of-privacy code (opening a window into a neighbour's courtyard, window opposite window); Defilement by a Corpse 14:5 sizes a window "made only for light". |
| דלת | door | 46 | 24 | **strong** | Sabbath 16:19 (a door-frame must hold "even a straw door"); Sabbath 10:14 (returning a cellar door); Neighbors 5:2 (courtmates compelled to contribute door, bolt, and lock — דלת ונגר ומנעול). |
| מפתח | key | 62 | 25 | usable | Key sense present and physical (Vessels 11:18 a bent key; Those Who Defile Bed 12:3 handing one's house key to a gentile), but the search also pulls מִפֶּתַח "from the entrance" (Temple gates). Per-ref check. |

**Family verdict: corpus-strong, object-zero.** No architectural woodwork, grilles, keys, or doors exist in the census. This is the Rambam world's Benaki-pattern acquisition target; do not configure for discovery yet.

### Medicine and the physician

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| רופא | physician | 35 | 21 | usable | Injurer 2:18 (the injured party gets a paid professional physician — professionalization in law); Tithes 10:13 (a doctor feeding a patient demai); bloodletting blessings. |
| רופאים | physicians | 10 | 5 | usable | By-product gem: **Vessels 10:8 — "that of the physicians" receives impurity "because they place in it the sponge and hang on it the tweezers"** — a named physicians' *container*, plus 11:12 the barbers'/physicians'/glassworkers' kalbia. The closest MT comes to naming medical apparatus. |
| מרקחת | remedy/confection | 2 | 2 | usable (tiny, high value) | Both hits are Iggerot: *Ma'amar Kiddush HaShem* 5 — **Maimonides himself gathering drugs to compound a collyrium for eye disease**; and a responsum poem "רוקח מרקחת". Two hits, both in the physician's own voice. |
| סם | drug/poison | 22 | 11 | usable | Murderer 12:10 (may ask a gentile physician which poison antidote applies); poisons layered in drinks (11:14). |

### Furniture and household equipment — empty on both sides, recorded honestly

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| כסא | chair/seat | 45 | 25 | usable | Seat sense dominant and physical: the iron toilet chair (Vessels 25:3), the bride's chair (26:3), visiting-the-sick seating ban listing מטה, כסא, ספסל (Mourning 14:6). Throne noise far lighter than the Bavli's. Object side: ~zero survivals. |
| שלחן | table | 41 | 25 | usable | Mostly domestic (Eruvin 4 shared-table eruv law; "עולה על שלחן מלכים" idiom), some Temple Table. Object side ~zero wooden survivals. |
| **מיטה** | bed (plene) | **0** | — | **zero — and this overturns the config's assumption** | `rambam.json` instructs "full-spelling searches only" fearing the מטה homograph. Measured: the plene spelling **does not exist in the corpus at all** (nor does מיטות). MT writes the bed exclusively defective מטה. The instruction as written would silently produce a zero-yield term. |
| מטה | bed (defective) | 105 | 25 | **review-only** | The homograph is real but manageable: bed (Vessels 26:10, 26:14 — dismembered-bed impurity law describing legs and frame; Gifts to the Poor 7:4 "they rent him a room and lay out a מטה and all its furnishings"), staff (Robbery 16:7 "מטה מטה" in buried treasure), vine trellis (Diverse Species 8:1). Configure defective-only, review-only, seeded at Gifts to the Poor 7:4 and Vessels 26. |
| כסאות | chairs (pl.) | 1 | 1 | ignore | Divine Throne only. |

### Ritual objects current in his Egypt (dossier family 10 — **not configured in rambam.json**)

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| שופר | shofar | 54 | 25 | **strong** | Shofar ch. 1 legislates the object itself: a shofar owned by a gentile, a stolen shofar, a shofar of an idolatrous-city, blowing into a pit or large barrel. Current mitzvah object of his community. |
| לולב | palm branch | 55 | 25 | **strong** | Including market law: buying a lulav from an am ha-aretz in the sabbatical year, etrog given as a gift (Sabbatical Year 8:11); binding the species (Shofar 7:6). |
| אתרוג | citron | 47 | 24 | **strong** | Trespass 7:4 prices an etrog at **two prutot** — a market quotation for the very fruit. Disqualification law by species and grafting (8:2). |

All three are strong — and the census contains **zero** shofars, lulav rings, or etrog containers. This family is pure acquisition upside (ethrog containers survive in Islamic-world collections).

### Tools / spinning (measured because of the 132-whorl census block)

| Term | Gloss | Raw | Refs | Verdict | Evidence read |
|---|---|---:|---:|---|---|
| פלך | spindle/district | 10 | 5 | **reject-homograph** | Every hit is פלך = district (Sanhedrin 1:2, Kings 9:14) — the Bavli's exact trap, now measured for MT too. By-product worth keeping: **Theft 8:20 — courts appoint market inspectors who circulate among the shops "fixing the scales and the measures and setting prices"** — the enforcement arm of the weights family. |
| פילכא | spindle (Aramaic) | 0 | — | zero-with-variants | The Aramaic form the Bavli report recommended testing is absent from MT. |
| אורג | weaver | 10 | 5 | usable | Sabbath 9:17–19 weaving as melacha with technical vocabulary (sheti, erev, gomei-fixing); Sabbath 26:1 the loom's beams vs "the rest of the weaver's tools". Supports textiles generally, never names the whorl. |

---

## 4. Corrected and overturned proposals (do-not-redo list)

1. **`דרהם` is not a measured zero.** Clean filters return 1 hit — *Khiddushei HaRambam* 37, the dirham as Egyptian weight-measure in Maimonides' father's teaching. The dossier's 0 was a contaminated-filter artifact plus bad luck. Remove `pairable: false`, keep as a flagged single-passage lead.
2. **`מיטה` full-spelling-only is self-defeating.** Plene מיטה/מיטות = 0/0; MT writes beds defective מטה exclusively. Change the config note: search מטה, classify review-only.
3. **`כירים` (raw 2) should be replaced by `כירה` (raw 35, strong).** The plural-as-headword guess failed; the singular carries the family.
4. **`מאזן` is an ear-homograph** (מֵאֹזֶן לְאֹזֶן). Never add it as a singular variant of מאזנים.
5. **`פתיל` must never be configured bare** (צמיד פתיל dominates); use פתילה.
6. **`נר` needs no homograph guard in this corpus** — the Bavli ploughing sense did not appear once. It can graduate from `pairable: false` to strong.
7. **`קסת`'s zero is not trustworthy** — the prefixed form בקסתו exists (§1 anomaly). The honest statement is "no unprefixed attestation found," not absence.
8. **`כור` is a dry measure, not a furnace**, in MT — the kitchen family's brazier term is כירה alone.

## 5. New terms this measurement adds (recommended wiring order)

1. **`מטבע`** (35, strong) — the physical-coin term money-coinage was missing.
2. **`משקלות`** (6, strong) — Theft 8:4's anti-rust weight-material law is the single best passage-to-glass-coin-weight hook in the corpus.
3. **`קולמוס`** (5, strong) — the reed pen, incl. a silver pen and saffron-ink recipe; anchors the Geniza-scribe prototype family.
4. **`כירה`** replacing `כירים`.
5. **`שופר` · `לולב` · `אתרוג`** — a new ritual-objects family, contingent on acquiring objects (see join).
6. **`מדה`** supporting weights-and-measures.
7. **`רופאים`** for the physicians'-container by-product (Vessels 10:8).
8. Optional, review-scoped: `מטה` (defective), `חלוק`.

## 6. The join — corpus × museum census

Census: `data/worlds/rambam-inventory.json` (449 groups; place data per its own report — 140 scored in-perimeter, 270 unknown-place, largely Cleveland culture-string geography).

| Config family | Census groups (where they landed) | Strong / usable | Which side binds | Action |
|---|---:|---|---|---|
| weights-scales-measures | 108 (money-measurement: 107 Met glass "Coin Weight" + 1 dinar) | 2 / 2 | **balanced — the flagship** | Act here first: Theft 8:4 + 8:10 + 8:20 against the glass-weight drawer. Nothing further needed on either side to start. |
| money-coinage | same 108 | 1 / 2 (+2 weak) | balanced | Wire מטבע alongside דינר; leave פרוטה/זוז out of discovery. |
| kitchen-ceramics | 29 food-storage-vessels (+ceramic fragments in uncatalogued-fragments) | 4 / 2 | roughly balanced | Modest object-side growth (lustreware, fritware) helps; text supply is not the constraint. |
| scribal-book-culture | ~11 groups scattered across uncatalogued-fragments (7) and food-storage-vessels (3–4) | 4 / 1 | **text-rich, object-thin — but partly a HARVEST artifact** | The dossier counted Met 57 + Cleveland 25 scribal records by title/culture strings; the census classified only ~11 into visible scribal buckets. Before concluding scarcity, retag via sub-family classification (an `inkwell/pen box` sub-family pass), then reassess. |
| dress-tiraz | 125 dress-textiles (120 textile + 5 tiraz fragment) | 2 / 0 | balanced | Strong terms (טלית, ציצית) meet a deep drawer; tiraz-specific Hebrew vocabulary does not exist — the tiraz join runs through Cleveland's caliph-named culture strings, not lexemes. |
| rings-seals | 7 personal-adornment (3 rings) + 1 stamp seal | 0 / 2 | small both sides | Usable terms exist; neither side justifies investment beyond opportunistic pairing. |
| lighting | 2 | 3 / 0 | **objects bind** | Acquisition target (Islamic Egypt lamps are common at auction-tier museums; none harvested locally beyond 2). |
| medicine-vessels | 1 (Met dropper) | 0 / 4 | **objects bind** | One dropper against a working physician's vocabulary. Acquisition target. |
| house-fittings | 0 | 2 / 1 | **dead family until acquisition** | Honest gap; Benaki-pattern manual acquisition is the only path. |
| furniture-household | 0 | 0 / 2 | **dead family — both sides** | Near-zero survivals AND abstract legal treatment. Record and move on; do not curate. |
| ritual-objects (proposed, unconfigured) | 0 | 3 / 0 | **objects bind entirely** | The strongest unused text in the world (shofar/lulav/etrog legislation) waits on zero objects. Ethrog containers are a realistic acquisition. |
| tools-work (spindle whorls) | 139 (132 whorls) | 0 / 1 | **corpus binds — family reframed or shelved** | No MT vocabulary reaches the whorl itself (פילכא 0, פלך homograph, אורג generic). Pair whorls, if ever, through dress-textiles (weaving → טלית/ציצית production), not as their own textual family. |

**Net finding:** unlike the Bavli (where text scarcity sealed several families), the Rambam world's binding constraint after this measurement is **object acquisition and harvest retagging in five families (lighting, medicine, house-fittings, ritual objects, scribal-retag)** — while its two richest drawers (glass weights, tiraz textiles) are already fully served by measured, classified lexemes.

## 7. Explicit limits — what was NOT done

- **Verdicts rest on the top 3–5 deduped refs per term**, sampled within a ≤150-version fetch. For high-total terms (פרוטה 191, חרס 263, דינר 155, ספר תורה 158, תנור 133, מטה 105) most occurrences were never read; a `strong`/`usable` verdict means the sampled sense profile is clean, not that every ref is pairable.
- **Distinct unique-passage counts were not exhaustively computed** — raw totals are version-counted (standing gotcha), and dedup counts are lower bounds capped at the 25-ref sample.
- **No Guide lexemes** were touched (Guide remains excluded pending its Hebrew-path resolution).
- **No scholarship consulted**; senses determined from the passages themselves and standard reference knowledge. Where a term matters historically (e.g., whether MT's משקלות law reflects Fatimid weight practice), that work is still to do.
- **Igrot coverage is asymmetric:** the filter includes the whole Iggerot corpus (including Khiddushei HaRambam and pseudo-epigraphic appendices like Mikhtav HaMeyokhas), so several of the run's gems (silver kolmus, marakachat, dirham, the Nagid's seal) come from non-MT texts. That is by design — the config filters include them — but anyone citing these passages should attribute the specific work inside Iggerot HaRambam, not "Mishneh Torah."
- **Nothing in `data/worlds/` was modified.** All measurements live in this file and in Sefaria's HTTP cache; the 62-term result set was computed in session temp storage and is reproducible from §1's method description in minutes.
