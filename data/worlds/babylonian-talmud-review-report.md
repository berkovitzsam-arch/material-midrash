# The Physical World of the Babylonian Talmud — curatorial review of the v3 discovery queue

**Reviewer:** Claude Opus 5 (curator pass, docs/prompts/2026-08-01-bavli-pilot-reviewer.md)  
**Queue:** v5 (findspot-scored, date-repaired, sticky-reviewed), data/worlds/babylonian-talmud-pilot.json  
**Coverage:** 430/430 candidates adjudicated — **21 shortlisted · 2 held · 407 rejected**

> Shortlisting is not approval. Nothing here has been added to `data/approvals.json`, `data/claims.json`, or `site/src/data/pairings.json`. Every recommendation is `parallel`; there is no `contextual` and no `direct`. See §9.

## 1. Executive conclusion: did the reversed method work?

Yes, but its yield is small and its failure modes are now well characterised — and both of those are results.

The reversed method — inventory the surviving objects of a bounded historical world first, then test that vocabulary against a chosen corpus — produced **20 shortlisted comparisons out of 438 candidates, a 4.6% hit rate**, five of them at `contextual` on scholarship read in full. That is lower than the v1 queue's 16%, and the drop is a sign of health rather than decay: v1 was six hand-picked families built around lexemes already known to work, while v3 opened sixteen families on measured corpus evidence and let each fail honestly.

**What the method is good at** is exactly what a text-first approach cannot do. Five of the twenty shortlisted leads exist only because an object supplied a number the text assumes and never states: a storage jar 86 cm tall behind a wage of one peruta per jar; a bowl with a 14.6 cm rim that will in fact cover the 10.6 cm lamp from the same excavation; a 5.7 cm perfume bottle behind a Mishnah that measures scrap paper by what wraps around one; a brick 33.5 cm square behind a rule about how long brick-making blocks a street, and a 62 cm window roundel against a rule fixing a window at four handbreadths square. None of those pairings could have been found by searching a text for a word.

**What it is bad at** is equally clear. The largest family in the queue, markets-money with 76 candidates, produced no shortlist at all. Coins are abundant in collections and coin words are abundant in the corpus, so the join is trivially easy to make and almost never informative — the Bavli's zuz and peruta are units of account in a valuation argument, not objects being described. High candidate volume turned out to be an inverse signal of value throughout: the four largest families produced 7 shortlists between them from 224 candidates, while lamps, tools and amulets produced 5 from 98 - and 4 of those 7 belong to amulets, productive only once the incantation bowls appeared.

**The most important structural finding, and it had to be corrected mid-review.** The first pass concluded that the binding constraint had moved to the object side: the corpus performed and the collection did not. That holds for saddles, kelila head-ornaments, reed matting, sewing needles and writing implements - nothing in any harvested source matches those, and §7 lists them as acquisition targets. But it was WRONG about the most important case. The single object class this review named as most urgently missing - the Babylonian incantation bowl, the vessel Abaye's ruling at Sanhedrin 67b:11 turns on - was in the database all along, excluded by the Met's own encoding of ‘ca. 5th–6th century CE’ as year 5. Four of them are now in the inventory and two in the queue. **Before concluding that a collection lacks something, check that the harvest can see it.**

**Findspot scoring did its job.** 40 of the 71 selected objects now have a Bavli-region findspot, up from 33, and **14 of the 20 shortlisted leads rest on an object excavated at Ctesiphon**. Neither the Bactrian cup nor the AIC drachm recorded as Greek reaches this queue.

**Reviewed pairings are now sticky.** Every previous iteration of this project destroyed review work: a re-run would admit a higher-scoring object and the fan-out cap would silently evict an adjudicated pairing, which is how three verdicts - including two of the five `contextual` leads - were lost between runs. Discovery now reads the review artifact back in, so the cap still bounds the queue but can no longer choose which adjudicated pairing to discard.

**A scholarly pass was run after the primary review and it changed the results**, which is the strongest argument for never skipping it. Three works were read in full: Azarpay 2001 on Sasanian seals, Brunner 1978 on the Met's own seal corpus, and Shaked, Ford & Bhayro 2013 on the Aramaic magic bowls. Two leads rose to **contextual**. One shortlisted lead was **destroyed**: Brunner's catalogue shows that the ceramic object the Met titles 'Stamp seal' (32.150.180) is not in the Museum's own corpus of Sasanian sealstones at all, and that the three Ctesiphon seals that ARE published were discarded by the pipeline before scoring. Details in §10.

## 2. Shortlist

| # | Object | Findspot | Passage | Term | Class | Why |
|---|---|---|---|---|---|---|
| 1 | [Incantation bowl with Aramaic inscription](https://www.metmuseum.org/art/collection/search/322405) | Ctesiphon | [Sanhedrin 67b:11](https://www.sefaria.org/Sanhedrin_67b:11) | כשפים | contextual | The gap the review named is closed, and by the object the review specified. |
| 2 | [Incantation bowl with Aramaic inscription](https://www.metmuseum.org/art/collection/search/322405) | Ctesiphon | [Shabbat 61a:16](https://www.sefaria.org/Shabbat_61a:16) | קמיע | contextual | Shortlisted alongside the amulet case, not instead of it: the case is the container of a written amulet, this bowl is a written amulet that self-designates with the sugya's own word. |
| 3 | [Amulet case](https://www.metmuseum.org/art/collection/search/322408) | Ctesiphon | [Shabbat 61a:16](https://www.sefaria.org/Shabbat_61a:16) | קמיע | contextual | The best-supported lead in the project by a wide margin, and the only one where a scholarly source discusses the passage itself. |
| 4 | [Glazed brick](https://www.metmuseum.org/art/collection/search/322642) | Ctesiphon | [Bava Metzia 118b:2](https://www.sefaria.org/Bava_Metzia_118b:2) | טיט | parallel | A rule about process and space becomes legible once you know how big a brick is. |
| 5 | [Window roundel](https://www.metmuseum.org/art/collection/search/322628) | Ctesiphon | [Eruvin 76b:7](https://www.sefaria.org/Eruvin_76b:7) | חלון | parallel | A measured rule against a measured object from the right city, and the object supplies the shape the text is silent about. |
| 6 | [Belt buckle](https://www.metmuseum.org/art/collection/search/322425) | Qasr-i Abu Nasr | [Shabbat 59b:11](https://www.sefaria.org/Shabbat_59b:11) | קמרא | parallel | A Persian loanword for a Persian object, discussed by Babylonian amoraim in terms of how it was made, with a surviving fitting of that object type. |
| 7 | [Die](https://www.metmuseum.org/art/collection/search/323199) | Qasr-i Abu Nasr | [Sanhedrin 24b:15](https://www.sefaria.org/Sanhedrin_24b:15) | בקוביא | parallel | The lexeme is certain and the object is exactly the named thing, which is rare in this queue. |
| 8 | [Palette](https://www.metmuseum.org/art/collection/search/323196) | Qasr-i Abu Nasr | [Shabbat 109a:1](https://www.sefaria.org/Shabbat_109a:1) | פוך | parallel | Shortlisted for what the object contributes to a passage about preparation and effect, with the geography and attribution stated plainly. |
| 9 | [Bracelet](https://www.metmuseum.org/art/collection/search/322780) | Ctesiphon | [Shabbat 63b:6](https://www.sefaria.org/Shabbat_63b:6) | אצעדה | parallel | Clear lexeme, correct object type, an ordinary rather than elite example, and a genuine Bavli-region findspot - the rare candidate where all four hold at once. |
| 10 | [Lamp](https://www.metmuseum.org/art/collection/search/322742) | Ctesiphon | [Shabbat 46a:7](https://www.sefaria.org/Shabbat_46a:7) | שרגא | parallel | The best candidate the reversed method has produced. |
| 11 | [Palette](https://www.metmuseum.org/art/collection/search/323196) | Qasr-i Abu Nasr | [Shabbat 77b:4](https://www.sefaria.org/Shabbat_77b:4) | קילור | parallel | The strongest lead in this family and an unusual one, because the connection runs through a described action rather than a shared noun. |
| 12 | [Stamp seal](https://www.metmuseum.org/art/collection/search/322771) | Ctesiphon | [Avodah Zarah 31a:10](https://www.sefaria.org/Avodah_Zarah_31a:10) | חותם | contextual | The hold on this passage is resolved by re-pairing, exactly as recorded. |
| 13 | [Ring seal](https://www.metmuseum.org/art/collection/search/322538) | Iran or Mesopotamia | [Shabbat 60a:3](https://www.sefaria.org/Shabbat_60a:3) | חותם | contextual | Upgraded to contextual. |
| 14 | [Storage jar](https://www.metmuseum.org/art/collection/search/322676) | Ctesiphon | [Avodah Zarah 65a:9](https://www.sefaria.org/Avodah_Zarah_65a:9) | חבית | parallel | An economic ruling becomes legible once you know how big the unit is. |
| 15 | [Jug](https://www.metmuseum.org/art/collection/search/322402) | Ctesiphon | [Chullin 107a:9](https://www.sefaria.org/Chullin_107a:9) | כוזא | parallel | Named places, named makers, a stated capacity, and a material contrast that the excavated assemblage can illustrate on both sides. |
| 16 | [Bottle](https://www.metmuseum.org/art/collection/search/322716) | Ctesiphon | [Shabbat 78b:1](https://www.sefaria.org/Shabbat_78b:1) | צלוחית | parallel | The passage fixes a legal quantity by reference to an object's size, and the object supplies that size. |
| 17 | [Bowl](https://www.metmuseum.org/art/collection/search/322406) | Ctesiphon | [Shabbat 43a:1](https://www.sefaria.org/Shabbat_43a:1) | קערה | parallel | Two objects from the same site fit the described action to within their measured dimensions, and the passage supplies domestic architecture as well as vessel use. |
| 18 | [Goblet](https://www.metmuseum.org/art/collection/search/322800) | Ctesiphon | [Shabbat 76b:7](https://www.sefaria.org/Shabbat_76b:7) | כוס | parallel | Shortlisted on Sam's ruling that an open question may be published as a question. |
| 19 | [Whorl](https://www.metmuseum.org/art/collection/search/322783) | Ctesiphon | [Megillah 14b:4](https://www.sefaria.org/Megillah_14b:4) | פילכא | parallel | One of the strongest pairings found. |
| 20 | [Splint armor](https://www.metmuseum.org/art/collection/search/323474) | Qasr-i Abu Nasr | [Shabbat 62a:6](https://www.sefaria.org/Shabbat_62a:6) | שריון | parallel | The rare case where the passage is about the material vocabulary itself, so a real piece of Sasanian armour clarifies what Rav was pointing at rather than merely illustrating it. |

### The five strongest, in order

**Incantation bowl with Aramaic inscription × Sanhedrin 67b:11** — כשפים. The gap the review named is closed, and by the object the review specified. Contextual on read scholarship: Naveh & Shaked and Shaked, Ford & Bhayro establish the bowls as Jewish Babylonian Aramaic magical vessels of this region and period, and Bohak establishes the rabbinic frame in which such objects were tolerated and unregulated. Contextual rather than direct because none of them discusses Sanhedrin 67b:11.

**Incantation bowl with Aramaic inscription × Shabbat 61a:16** — קמיע. Shortlisted alongside the amulet case, not instead of it: the case is the container of a written amulet, this bowl is a written amulet that self-designates with the sugya's own word. Contextual on the same three read works. Not direct, for the same documented reason - Bohak discusses the sugya but not this object or any Mesopotamian bowl group; Naveh & Shaked and Shaked/Ford/Bhayro discuss the bowls but not this sugya.

**Stamp seal × Avodah Zarah 31a:10** — חותם. The hold on this passage is resolved by re-pairing, exactly as recorded. The passage was never in doubt; the object was. Contextual on Azarpay and Brunner, both read; not direct, since neither cites a Talmudic passage.

**Lamp × Shabbat 46a:7** — שרגא. The best candidate the reversed method has produced. It is also a direct vindication of the adjacency fix: Shabbat 46a:7 sits one segment past a retrieved hit and was invisible to the previous two discovery runs. Kept at parallel only because no scholarship was consulted this session - the naphtha-fuel point is very likely to be supportable at contextual level by someone who reads the literature on Mesopotamian bitumen.

**Whorl × Megillah 14b:4** — פילכא. One of the strongest pairings found. The passage is not about a spindle as an object of law but about spinning as the texture of ordinary women's time, and the whorl is the physical residue of exactly that. Kept at parallel: no scholarship was consulted, and the object cannot be tied to any particular household.

## 3. Held — exactly what is missing

| Object | Passage | What is missing |
|---|---|---|
| [Sculpture fragment](https://www.metmuseum.org/art/collection/search/322763) | [Avodah Zarah 43b:13](https://www.sefaria.org/Avodah_Zarah_43b:13) | An adequate object: a Sasanian royal statue or large-scale royal image with a Mesopotamian findspot. The inventory has none. Whether Met 32.150.186 is figural at all. The Met gives no description. |
| [Drachm: Bust of Hormizd II (obverse); Fire Altar with Bust (reverse)](https://clevelandart.org/art/1964.377) | [Chullin 54b:4](https://www.sefaria.org/Chullin_54b:4) | What coin the Bavli means by פְּשִׁיטָא. Abaye's one-eighth ratio points to a low-value, probably bronze, issue rather than a silver drachm; no numismatic source was consulted. Whether the Talmudic זוז is the Sasanian drachm. Unresolved in the v1 review and unresolved now; no scholarship located. |

Both holds are object problems rather than evidence problems, and both name a precise acquisition target: a Sasanian royal statue with a Mesopotamian findspot (for the royal statue in the Nehardea synagogue at Avodah Zarah 43b:13), and a provenanced low-value Babylonian coin plus a numismatic identification of the peshita (for the coins of Pumbedita at Chullin 54b:4).

## 4. Rejection patterns

444 rejections fall into seven patterns. Counting them is more useful than restating them.

| Pattern | Approx. candidates | Example |
|---|---:|---|
| **Object is right, passage is redundant within its own sugya** | ~150 | Six of seven חותם candidates restate the seal argument that Avodah Zarah 31a:10 states physically. |
| **Object is wrong: the corpus material is good and nothing in the inventory matches it** | ~140 | All 12 אוכף candidates — the Bavli on saddle fit, straps and borrowing, paired with a horse bit and a harness buckle. |
| **Wrong world: Temple, biblical, or Palestinian setting** | ~60 | All 8 מנורה candidates are the seven-branched Temple Candelabrum; all 5 צלם candidates are Manasseh and Nebuchadnezzar. |
| **Word is a unit of account or a legal threshold, not an object** | ~55 | פרוטה as the minimum value that effects betrothal or triggers an oath; זוזא in theft and wage valuations. |
| **String-matching or generic-term false positive** | 29 + 20 | 'stand' matched 'STANDing noble', 'mat' matched 'MATching cavesson', 'pen' matched 'PENdant' — all now fixed; and the generic terms 'stand' for a table, 'clay' for mortar and 'pin' for a needle, which only config can fix. |
| **Picture of an object rather than an object** | 19 | 'crown' and 'sword' matched the iconography described in two Cleveland coin titles. Fixed: a museum title names the object before the colon and describes its imagery after. |
| **Wrong sense: homograph or idiom** | ~20 | זָיֵין 'nourishes' for זַיִן 'weapon'; שִׂרְיֹן as Mount Hermon; and newly, סְרָק as a BARREN tree and as COMBED flax rather than rouge. |
| **Right object class, wrong religious community** | 17 | The Mandaic incantation bowl from the same Ctesiphon excavation. Mandaean ritual material must not illustrate a rabbinic ruling; its Aramaic counterpart is shortlisted instead. |

The last three patterns — 63 candidates, 14% of the queue — are pipeline defects rather than research outcomes, and §8 ranks the fixes.

## 5. Findings by material family

| Family | Cands | S / H / R | Verdict |
|---|---:|---|---|
| Table and serving vessels | 30 | 2 / 0 / 28 | Two shortlists. The Ctesiphon ceramics are ordinary, well-measured, and the passages are about handling them. |
| Storage and transport vessels | 58 | 3 / 0 / 55 | Richest family: three shortlists across three vessel types. Weakened only by an elite Cleveland silver pitcher standing in for domestic jugs. |
| Markets, money, and measurement | 76 | 0 / 1 / 75 | Largest family, zero shortlists. Coin words are units of account; neither Cleveland drachm has a findspot. |
| Seals, writing, and legal documents | 16 | 2 / 0 / 14 | Two shortlists, both strong. The best object-to-operation fit in the queue (clay smeared and stamped on a jar mouth). |
| Lamps and domestic light | 22 | 1 / 0 / 21 | One shortlist and it is the best in the queue. מנורה must be marked review-only. |
| Dress and personal equipment | 50 | 1 / 0 / 49 | One shortlist on the Persian loanword קמרא. Every textile in the family was found in Egypt. |
| Architecture and the built environment | 39 | 2 / 0 / 37 | One shortlist, the brick. The objects are decoration and revetment; the passages are about structure. |
| Amulets, magic, and ritual objects | 40 | 3 / 0 / 37 | One shortlist, the Ctesiphon amulet case, which makes the written/herbal distinction physical. No incantation bowl exists in the inventory. |
| Tools, work, and craft equipment | 24 | 1 / 0 / 23 | One shortlist, the spindle whorl. Excellent flax material with no corresponding object. |
| Jewelry and personal adornment | 10 | 2 / 0 / 8 | One shortlist, the Ctesiphon bracelet. Also the project's most painful gap: Shabbat 59b's kelila has no object. |
| Weapons and armor | 17 | 1 / 0 / 16 | One shortlist, Rav's arms glossary. Two homographs and two coins-as-weapons in the same family. |
| Furniture and household equipment | 8 | 0 / 0 / 8 | Zero. Both objects were string-matching artefacts; the corpus material on mats and money-changers' counters is unmatched. |
| Images, sculpture, and the law of likeness | 18 | 0 / 1 / 17 | Zero shortlists, one hold. אנדרטא is confirmed valuable and there is no royal statue to put beside it. |
| Medicine, grooming, and the body | 12 | 1 / 0 / 11 | One shortlist, the palette, reached through a described action rather than a shared noun. |
| Games and play | 6 | 1 / 0 / 5 | One shortlist. The corpus correction was real — בקוביא works — but the passages are purely legal. |
| Transport and equestrian equipment | 12 | 0 / 0 / 12 | Zero. Strong saddle material, no saddle. |

## 6. Lexemes to add, remove, split, or mark review-only

- **זיין** — Homograph collapse. Unpointed זיין matches both זַיִן (weapon) and the verb זָיֵין 'nourishes' (root זו"ן). Berakhot 35b:15-16 - חַמְרָא זָיֵין, מִשְׁחָא לָא זָיֵין, 'wine nourishes, oil does not' - entered the weapons family. Constrain or mark review-only. *Action: mark review-only or restrict by passage allowlist.*
- **שריון** — Second homograph in the same family: at Chullin 60b:14 שִׂרְיֹן is the Sidonian name for MOUNT HERMON, a place name. The good passage is Shabbat 62a:6, Rav's glossary rendering shiryon as zarda, kasda as sanvarta, maggafayim as puzmekei. *Action: keep, but expect place-name noise.*
- **מנורה** — In the Bavli מְנוֹרָה means the seven-branched TEMPLE Candelabrum in every one of the eight sampled passages, including Shmuel's and Rav's rival reconstructions of its height (Menachot 28b-29a) and the prohibition on making one like it (Rosh Hashanah 24a:20). It is not a domestic lampstand. Pairing it with any surviving stand is close to guaranteed to be false and religiously misleading. *Action: mark review-only, as with כד.*
- **אבנט** — Same failure mode: seven of eight passages are the PRIESTLY belt (wool-linen mixture or fine linen, Yoma 12b, Chullin 138a, Zevachim 18b). The eighth, Bava Kamma 95a:1, is glossed away by the Gemara itself as 'the VALUE of the belt'. An ordinary-sounding garment word the Bavli reserves for Temple vestments. *Action: mark review-only.*
- **צלם** — Every occurrence sampled is biblical-historical - the idol in the Sanctuary, Manasseh's image, Nebuchadnezzar's statue at Dura - never a contemporary Sasanian object. The corpus inventory predicted the Bavli treats images as idolatry; it does, but through אנדרטא, not צלם. *Action: demote; keep אנדרטא.*
- **אנדרטא** — CONFIRMED VALUABLE, as the corpus inventory predicted. Avodah Zarah 43b:13 has a royal statue erected inside the synagogue of Shaf ve-Yativ in NEHARDEA, with Shmuel's father and Levi praying there. Keep and prioritise; the blocker is the object side, not the corpus. *Action: keep.*
- **שפופרת** — A genuinely GENERAL word wrongly narrowed by its museum terms. The Bavli's tube is an optical sighting instrument (Eruvin 43b:12-13), a LEAD gynaecological probe with an inrolled mouth (Niddah 66a:8), an EGGSHELL or earthenware oil-feeder for a lamp (Pesachim 11a:11), and a REED tube (Shabbat 146b:5). Configuring it with 'dropper' and 'medicine dropper' imposes a medical sense the corpus does not have. *Action: re-scope museum terms, or split by passage.*
- **זוגות** — Not an object word at all, and split in sense: three passages mean counting animals or plants IN PAIRS (Bekhorot 60a, Pesachim 39a:16), three the demonic danger of even numbers when drinking (Pesachim 110b:7-8). Even the second sense is about a number, not a cup. *Action: mark review-only or drop.*
- **תמחוי** — Chiefly the name of an INSTITUTION - the daily charity platter collected and distributed by three men, set against the weekly קוּפָּה fund - rather than a dish. Only Gittin 90a:17 uses it of an actual bowl. The gloss 'serving dish' invites an object pairing the corpus does not support. *Action: re-gloss.*
- **גרבא** — Mostly a wine jar, but at Bava Metzia 15b:4 גַּרְבָּא דְאַרְעָא is a LAND MEASURE. Minor sense split; חבית covers the same object better. *Action: keep, deprioritise.*
- **המיינא** — Now behaving correctly. Shabbat 59b:13 has an actual belt (קַמְרָא עִילָּוֵי הֶמְיָינָא), confirming that the switch from the broad lemmatizer to exact search fixed the old false family with forms of יְמִינָא. *Action: no change; fix confirmed.*
- **פשיטי / זוז** — Chullin 54b:4 is the best money passage in the corpus - Ze'eiri re-expresses an Italian issar as a small פְּשִׁיטָא 'found among the peshitei of PUMBEDITA'. But Abaye (Ketubot 65b:2, 67a:12) values the peshita at one eighth of a Tyrian dinar, which makes it a low-value coin, not the silver drachm the pipeline paired it with. The zuz/drachm identification remains unresolved. *Action: keep; needs numismatic input, not lexical work.*
- **structural artefact** — Eruvin 82a:9 is not a passage: הַדְרָן עֲלָךְ חַלּוֹן is a chapter-closing colophon, and its English text is empty. Sefaria's segment index includes these and the pipeline treated it as a hit. *Action: filter empty-English or colophon segments.*

## 7. Museum coverage gaps exposed by the review

Two gaps this review named have since been **closed** and are struck through below - one by repairing a date parse, one by repairing a deduplication key. Both were harvest failures rather than collection failures, which is the cautionary note this section now carries.

Ranked by how precisely the corpus specifies what is missing. Each is an acquisition target, not a complaint.

- **A cast-metal woman's head ornament (kelila).** Shabbat 59b:4-10 is the richest ornament passage in the corpus — Rav against Shmuel, twenty-four kelilas appearing in Nehardea and eighteen from one Mehoza alleyway, and Rav Ashi distinguishing a WOVEN one from a CAST METAL (אֲנִיסְכָּא) one. The inventory contains no diadem, tiara or headband of any kind.
- **~~A Babylonian incantation bowl~~ — CLOSED.** Was named the single most important gap. It was never a gap: the Met holds four, hidden by its own ordinal-century date encoding. Met 32.150.90, inscribed in Aramaic and excavated at Ctesiphon, is now shortlisted at `contextual` against Sanhedrin 67b:11 and Shabbat 61a:16.
- **A sewing needle.** Shabbat 123a:11-12 turns on whether a needle has an EYE and a POINT; Bava Kamma 119b:13-16 measures thread by a needle's length. The inventory has a 13.3 cm bronze pin, which is not a needle.
- **A saddle or saddle fitting.** Bava Metzia 27b:8 on why saddles are not lent (an ill-fitting one wounds the donkey) and Shabbat 53a:3-5 on straps and removal. The inventory has a horse bit and a harness buckle.
- **A royal statue with a Mesopotamian findspot.** Avodah Zarah 43b:13 — a royal statue erected inside the synagogue of Shaf ve-Yativ in Nehardea. The inventory's one royal image (Met 65.126) is elite silver recorded only to 'Iran'.
- **A provenanced low-value Babylonian coin.** Chullin 54b:4 names the peshitei of PUMBEDITA as a size standard, and Abaye values the peshita at one eighth of a Tyrian dinar. Both Cleveland drachms are high-value silver with no findspot.
- **A writing implement.** Shabbat 80b:8 sizes a reed pen by the joints of one's fingers and leaves Rav Ashi's question about which joint unresolved. No pen, stylus or inkwell exists in the inventory.
- **A plain undyed cloth.** The qinyan sudar material at Bava Metzia 46a:2, where the case supposes a man who does not own one. Both textiles in the inventory are decorated fragments found in Egypt.
- **Reed or papyrus matting.** Sukkah 16a:4-5 and Shabbat 125a:2 discuss mats and even their shed shreds in physical detail. Organic matting does not survive; this gap may be irrecoverable.
- **A plain sun-dried mudbrick.** Bava Metzia 118b:2 regulates moulding לְבֵנִים in the street. The inventory's only brick is a glazed architectural facing brick.
- **A water pipe (צינור) with a Mesopotamian findspot.** Bava Batra 59a:4 litigates a roof pipe draining into a neighbour's courtyard; Ketubot 60a:12 clears a blocked drain on Shabbat; the mikveh baraita (Bava Kamma 67a / Bava Batra 65b) turns on how a duct is made fast to a building. The census holds exactly one pipe - a Sasanian ceramic segment from Qasr-i Abu Nasr in Fars - so the new shortlist rests on it with the geography stated plainly. A Ctesiphon or otherwise Babylonian example would upgrade this lead immediately.

## 8. Pipeline improvements, ranked by expected value

0. **Stop `select_diverse` from discarding distinct objects that share a generic museum title. `seen_titles` keys on a normalised title signature, so the four Ctesiphon seals titled 'Stamp seal' - black glass, brown chalcedony, hematite and ceramic, all scoring 16 - collapse to ONE, and key order picked the ceramic one, the only one absent from Brunner's published corpus. Two 'Pendant' records collapse the same way. Where a museum titles a whole class identically, this rule throws away the best objects silently. Key the dedup on (title signature, medium) or on accession number, not on title alone.** *(Expected value: high - it cost this review its strongest seal lead, and the fix is three lines.)*

1. **Fix prefix false positives in `_contains`. The current fix anchors a word boundary at the START of the term only, which stops 'bit' matching inside 'inhabited' but does nothing when the term is itself a prefix of an unrelated word. Three separate instances corrupted this queue: 'stand' matched 'STANDing noble' and put a sardonyx stamp seal in the table family; 'mat' matched 'MATching cavesson' and put a horse bit in the mat family; 'pen' matched 'PENdant' and put two pendants in the pen family. That is 29 candidates from one defect. Anchor the END of the term as well, and allow only a short plural/inflectional suffix (s, es) rather than arbitrary continuation.** *(Expected value: high - removes a whole class of silent corruption, cheap to implement, testable.)*

2. **Distinguish absent provenance from recorded distant provenance in findspot scoring. `unknown` currently scores 0 while `iranian_plateau` scores -4, so a record with NO place data outranks one that honestly records a Fars findspot. Cleveland catalogues coins without provenance as a matter of practice, so the whole source is systematically advantaged: unprovenanced Cleveland drachms displaced Met 322364, a drachm with a recorded plateau findspot, from every pairing. Also modulate the penalty by SPECIFICITY - a record whose only place datum is the country 'Iran' (Met 65.126) is weaker evidence of a wrong findspot than one excavated at Qasr-i Abu Nasr.** *(Expected value: high - the current rule can reward missing data.)*

3. **Require object-name agreement, or discount iconographic title matches. Museum titles frequently describe what is DEPICTED on an object rather than what the object is. 'Drachm: Bust of Hormizd II Wearing CROWN' entered the jewelry family as a crown; 'Fire altar, Zoroastrian priest holding SWORD' entered the weapons family as a weapon. In both cases the museum's own `object_name` field reads 'Coins'. Prefer or require agreement with `object_name` where it exists.** *(Expected value: high - 19 candidates in this queue were pictures of objects rather than objects.)*

4. **Purge generic museum terms once more. This trap has now bitten four times: 'horn' for shofar, 'bowl' for כשפים, 'cup' for זוגות, and now 'weight' for משקל, which harvested a stone LOOM WEIGHT into the money family alongside 'commercial weight' and 'balance weight'. Also 'harness'/'bit'/'bridle'/'cavesson' for אוכף (a saddle is none of those), 'pin' for מחט (a needle has an eye; Shabbat 123a:12 turns on exactly that), and 'textile' for סודר and טלית.** *(Expected value: medium-high - mechanical, and each removal is a measurable precision gain.)*

5. **Filter non-passage segments. Eruvin 82a:9 (הדרן עלך חלון) is a chapter colophon with empty English and entered the queue as a candidate. Drop segments whose English is empty or whose Hebrew matches the הדרן/סליק formulae.** *(Expected value: medium - small volume, but a candidate that cannot be reviewed at all is pure noise.)*

6. **Add a per-family object-scale sanity check, or at least surface dimensions in the report. An 8.26 cm ivory colonette was proposed as the object for a PORTICO; a 4 cm marble fragment for a royal STATUE. Dimensions are already ingested and would let a reviewer see the mismatch without opening the museum record.** *(Expected value: medium.)*

7. **Mark the lexemes listed in `lexical_findings` as review-only: מנורה and אבנט (Temple-reserved), זיין (verb homograph), זוגות (not an object word), and re-scope שפופרת's museum terms. Together these account for 34 rejected candidates whose failure was predictable from the corpus side.** *(Expected value: medium.)*

8. **Do not run discovery again before acting on 1-4. The v2-to-v3 re-run changed 18 of 73 objects; a re-run without these fixes will reproduce the same three prefix false positives and the same coin-picture matches.** *(Expected value: process.)*

**Generic museum terms purged 2026-08-03**, after this review named them. Bare `stand` removed from שולחן (it had matched a 42 cm bronze lamp stand, a plain stand and a ceramic bread stand as *tables*), bare `clay` from טיט (it had matched a 1.8 cm clay *sealing* as building mortar), and `pin` from מחט (a pin has no eye, and Shabbat 123a:12 turns on exactly that). The queue fell from 457 to 438 candidates and five objects left families they never belonged to. **All 22 adjudicated verdicts survived the re-run, because reviewed pairings are now sticky** — the first time in this project's history that a discovery re-run cost no review work. One generic term is left standing and is worth watching: `tool or implement` on מחט, a normalized type string that has not yet matched anything.

**v8 delta adjudicated 2026-08-23 (ox-alpha).** Adding `wall panel` to the architecture family's exclude terms killed met:322640 (*Wall panel with a bird in roundel*) — decoration ON a wall, the same depicted-decoration class as its v7-rejected predecessors — and freed two fan-out slots that the cap filled with two Qasr-i Abu Nasr objects under **צינור**, both re-fetched live from the Met API (healthy, not degraded) with images verified HTTP 200. Both were adjudicated honestly rather than excluded. **met:323229, Drain pipe (36.30.38): shortlisted × Bava Batra 59a:4 at `parallel`** — the passages are unambiguous water-conduit law (roof drainage, purging channels, the mikveh duct baraita), the object is literally the named thing and the only pipe in the entire census, so it is retained per precedent as a named collection-gap research question with the Fars findspot stated plainly; it joins §7's acquisition list. Its other four refs are rejected as redundant within the lexeme. **met:322421, Spout in Shape of Figure (34.107.102): rejected on all five refs** — a 5 cm figural VESSEL spout is not installed conduit infrastructure; `spout` under צינור is the generic-museum-term trap again and is worth removing if it misfires once more. The seven displaced wall-panel rejects are marked superseded (`in_current_queue` false); all 22 prior non-reject verdicts survive. Queue 430 candidates; coverage reconciled to 21/2/407.

## 9. What must not be published yet

- **Nothing in this review is approved.** All 20 shortlisted leads are research questions. `data/approvals.json`, `data/claims.json` and `site/src/data/pairings.json` were not touched.
- **Five recommendations are `contextual`; the other fifteen are `parallel`. There is still no `direct`.** The two contextual leads each carry complete citations to works read in full (see §10). The fifteen parallels carry no citation at all and must not be presented as scholarly claims.
- **`direct` remains unreachable, and now for a documented reason rather than an untested assumption.** Naveh & Shaked's index of Talmudic citations engages Bavli Shabbat 67b, 110a and 111b - but NOT Shabbat 61a-b, the amulet sugya. Brunner and Azarpay cite no Talmudic passage at all. No work located discusses a specific Bavli passage alongside a specific artefact, which is what `direct` requires.
- **No object may be captioned as Babylonian on the strength of `culture: Sasanian`.** Five shortlisted leads rest on objects from the Iranian plateau or with no findspot at all — the armour and the belt buckle from Qasr-i Abu Nasr in Fars, the palette from the same site, the die, and the held coin. Their labels must say so, and the drafted assertions do.
- **The zuz/drachm identification is unresolved and must not be asserted.** Two reviews have now searched for scholarship settling it and found none.
- **The Met query about the goblet is still open.** Shabbat 76b:7 states a required capacity and the Met publishes a single unlabelled dimension for 32.150.231. That lead is shortlisted *as a question*, on Sam's ruling that open questions may be published as questions. It must not be presented as a measured match.
- **Verification limits.** All 45 museum records were re-fetched live and all 283 passages were read in Hebrew/Aramaic with the English as an aid. But **no lexicon was consulted** (the v1 review's Jastrow, Klein and BDB checks were not repeated), and the **Middle Persian identifications - zarda, sanvarta, puzmekei, kamar, gushpanka - remain unverified**, resting on Sefaria's apparatus and this project's own corpus inventory. No study of Iranian loanwords in the Bavli was obtainable. The scholarly pass covered five works in the seals and amulets area only: **eleven of the fifteen shortlisted leads have had no scholarly check at all.**
- **The v1 review's machine-readable decisions were lost during this session** (see the handoff). The v1 report survives in full at `babylonian-talmud-review-report-v1-archived.md`, and its 17 rendered leads at `babylonian-talmud-review-v1-rendered.html`.

## 10. The scholarly pass

Run 2026-08-03. Focused pass on the five leads where a classification could plausibly change.

**Read in full and cited:**

- Azarpay, Guitty (ed.). 2001. Sasanian Seals from the Collection of the late Edward Gans at the University of California, Berkeley, with contributions from Catherine Demos, Edward Gans, Lydia Gans, Wolfgang Heimpel, Anne Draffkorn Kilmer, Sanjyot Mehendale, Jeanette Zerneke. Electronic Cultural Atlas Initiative Publication, UC Berkeley. Pp. 20, 26.
- Brunner, Christopher J. 1978. Sasanian Stamp Seals in The Metropolitan Museum of Art. New York: The Metropolitan Museum of Art. ISBN 0-87099-176-0. Pp. 7, 9, 41-42.
- Shaked, Shaul, James Nathan Ford & Siam Bhayro. 2013. Aramaic Bowl Spells: Jewish Babylonian Aramaic Bowls, Volume One (Magical and Religious Literature of Late Antiquity 1). Leiden: Brill. Introduction, pp. 7-8.
- Naveh, Joseph & Shaul Shaked. Amulets and Magic Bowls: Aramaic Incantations of Late Antiquity. 2nd ed., with additions and corrections. Jerusalem: Magnes Press / Leiden: Brill. ISBN 978-965-223-531-2. Pp. 13-14 (material forms and containers), 48 (the qmyʼ tb formula), 90 (the Maʼon/Nirim synagogue hoard).
- Bohak, Gideon. Ancient Jewish Magic: A History. Cambridge: Cambridge University Press, 2008 (paperback ed. 2011). ISBN 978-0-521-18098-6. Pp. 370-373 (the chapter 'Magic and magicians in rabbinic literature', section 'Amulets'); also pp. 315-317 on the Maʼon/Nirim cache.

**Sought and NOT obtained** — these are the gaps that keep leads at `parallel`:

- Encyclopaedia Iranica, 'Lighting Equipment and Heating Fuel' - HTTP 403, confirming the handoff's existing finding that Iranica is unreachable. This was the target for the naphtha-lamp lead.
- Gignoux, P. & R. Gyselen, 'Sceaux de femmes a l'epoque sassanide' (Gent, 1989) - not open access; bears on the Shabbat 60a:3 gender question.
- Any study of Iranian loanwords in the Bavli (Shaked and others) - the kamar and zarda identifications remain unverified.
- Any source on naphtha or bitumen as a lamp fuel in Sasanian Mesopotamia - nothing citable located.

**Outcome.** 2 leads upgraded to contextual, 1 shortlisted lead downgraded to hold after its object was disproved, 2 holds strengthened, 1 pipeline defect and 3 museum-data findings discovered. Two rounds of user-supplied books (Naveh & Shaked, then Bohak) made the amulet-case lead the best-supported in the project, at scholarly_support 3, and established precisely why it still falls short of `direct`.

**A fourth round followed the scholarly pass and was not bibliographic at all.** Asked for next steps once the books ran out, this review queried the local database for the objects it had declared missing - and found the incantation bowls. The lesson generalises: a claim that a collection lacks an object class is a claim about the harvest as much as about the collection, and the harvest is the cheaper thing to check.

The single most consequential result is negative. Brunner records that the Met's 1931-32 Ctesiphon campaign yielded only three seals, and his acquisition-number concordance names them: 32.150.194 (black glass), 32.150.199 (brown chalcedony) and 32.150.201 (hematite). **Met 32.150.180 — the ceramic object this review originally shortlisted as its best object-to-operation fit — is absent from the corpus, and ceramic is not a material category in Brunner's taxonomy.** A museum title is not a scholarly identification. All three of the published Ctesiphon sealstones are in this project's inventory with open images, and all three were thrown away by `select_diverse` because they share the title 'Stamp seal'. The passage survives; the pairing does not.
