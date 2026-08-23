# The Physical World of the Babylonian Talmud — curatorial review of the discovery pilot

**Status:** research review. **Nothing here is approved for publication.** No approval, claim,
pairing or public page was created or modified by this review.

Reviewed `2026-08-02` by Claude Opus 5, against the prompt at
`docs/prompts/2026-08-01-bavli-pilot-reviewer.md`.

| | |
|---|---|
| Candidates reviewed | **108 of 108** |
| Shortlisted | **14** |
| Held | **5** |
| Rejected | **89** |
| Museum records re-verified live | 29 of 29 — all exist, all CC0/public-domain, all imaged |
| Passages read in full | 46 (36 candidate refs + 10 neighbouring segments) |

Machine-readable decisions, with per-candidate scores and citations:
[`babylonian-talmud-review.json`](babylonian-talmud-review.json).

---

## 1. Executive conclusion: did the reversed method work?

**Yes — but not in the way the queue suggests, and its real yield is about a tenth of what the
scores imply.**

The object-first direction did what it was designed to do. It surfaced passages nobody would have
chosen if they had started from famous texts: a mother-in-law sending her daughter-in-law to light
a lamp, a porter's rate of one *peruta* per jar, Ravina asking Rav Ashi about wearing one belt over
another. That is the fame bias being defeated, which was the point.

Three things about the result matter more than the count.

**First, the single most valuable finding came from the museum's metadata, not from the matching.**
Verified live this session: four of the Met objects in this queue were excavated at **Ctesiphon**,
in Mesopotamia — the Sasanian capital, in the Bavli's own landscape. Four others come from
**Qasr-i Abu Nasr** in Fars, a thousand kilometres away in the dynasty's homeland. The pipeline
ingests neither fact. It sees one undifferentiated field, `culture: Sasanian`, and so it cannot
distinguish an object from the Talmud's own region from an object from the far side of the empire.
Every strong lamp and storage pairing below rests on the Ctesiphon provenance; the belt pairing is
weakened by the Fars provenance and says so. **This is the highest-value fix available, and it is
cheap.**

**Second, the retrieval score is not merely uninformative — on the seals it was actively
inverted.** *Avodah Zarah* 31a:9, an abstract dispute about whether one seal or two suffices, with
no physical description of anything, scored 14 and drew all six seals. The very next segment,
31a:10 — Rava describing a basin set over a jar mouth, smeared with clay and stamped — scored 12.
An object-first method needs precisely the opposite ranking.

**Third, the method's best moment was a passage it never retrieved.** One segment after a
retrieved hit sits *Shabbat* 46a:7: Rav Yehuda ruling that an oil lamp may be moved on Shabbat but
a **naphtha** lamp may not. Naphtha is a distinctively Mesopotamian fuel. That one sentence is the
most materially informative lamp statement encountered anywhere in this review, and it is not in
the queue, because the sampler takes the top five hits and never looks at their neighbours.

Against that, the honest arithmetic. **60 of 108 candidates — 56% — are six coins against five
passages plus six seals against five passages.** Roughly a third of the sampled passages turn out
to be inherited tannaitic or Palestinian material rather than evidence for Sasanian Babylonia. Two
lexemes returned nothing at all because they are Modern Hebrew, and one lexeme, `נר`, is a
homograph that matched a passage about ploughing a field.

So: the direction is right, the instrument is coarse, and the yield after review is fourteen leads
worth real work — three of which reach `contextual`, none of which reach `direct`, and none of
which are ready to publish.

---

## 2. Shortlist (14)

Ordered by strength. `parallel` means a carefully labelled comparison that no scholar has made.
`contextual` means a named, verified source connects the passage to this kind of object, material
or practice — never to this specific artefact.

| # | Object | Passage | Term | Class | Why |
|---|---|---|---|---|---|
| 1 | [Lamp, ceramic — Met 32.150.163, **Ctesiphon**](https://www.metmuseum.org/art/collection/search/322742) | [Sanhedrin 77a:7](https://www.sefaria.org/Sanhedrin_77a:7) | שרגא | **contextual** | R. Zeira's ruling depends on a physical fact — an open lamp burning in a sealed room can kill the person shut inside — and Jastrow independently glosses *sheraga* as an **earthen** lamp with an open reservoir. |
| 2 | [Inscribed stamp seal, garnet — Met 81.6.278](https://www.metmuseum.org/art/collection/search/321574) | [Avodah Zarah 31a:10](https://www.sefaria.org/Avodah_Zarah_31a:10) | חותם | **contextual** | Rava describes clay smeared over a jar mouth and **stamped**; Sasanian sigillography describes the same technology from the archaeological side, and an inscribed seal is the instrument it requires. |
| 3 | [Belt buckle, bronze — Met 34.107.106](https://www.metmuseum.org/art/collection/search/322425) | [Shabbat 59b:13](https://www.sefaria.org/Shabbat_59b:13) | המיינא | **contextual** | Ravina asks Rav Ashi about a *qamra* — a Middle Persian loanword — worn over a *hemyana*, with a royal gold belt as the reference point. Jastrow cites **this passage** under *qamra*, and Horayot 13b for the belt as a mark of office. |
| 4 | [Lamp, ceramic — Met 32.150.163, **Ctesiphon**](https://www.metmuseum.org/art/collection/search/322742) | [Shabbat 23b:3](https://www.sefaria.org/Shabbat_23b:3) | נר | parallel | Rava on a household too poor to buy oil for both the house lamp and the Hanukkah lamp. A cheap fired-clay lamp is the object at the centre of that calculation. |
| 5 | [Storage jar, ceramic, 86 cm — Met 32.150.49, **Ctesiphon**](https://www.metmuseum.org/art/collection/search/322676) | [Avodah Zarah 65a:9](https://www.sefaria.org/Avodah_Zarah_65a:9) | חבית | parallel | A hundred jars carried at one *peruta* each: a jar is by definition a single-porter load with a market price for its carriage. The object makes that testable — and may refute it. |
| 6 | [Fire Altar Intaglio, pierced — CMA 1954.593](https://clevelandart.org/art/1954.593) | [Shabbat 60a:2](https://www.sefaria.org/Shabbat_60a:2) | חותם | parallel | Rava genders the seal-**ring**; the surviving Sasanian seal is pierced to hang "on a cord around a neck or wrist." The object complicates the passage rather than illustrating it. |
| 7 | [Bowl, earthenware — CMA 1935.242](https://clevelandart.org/art/1935.242) | [Shabbat 43a:1](https://www.sefaria.org/Shabbat_43a:1) | קערה | parallel | A bowl inverted over a burning lamp so the flame will not catch the beam — with Rabba's gloss, "in low-ceilinged houses, where fires are common," describing his own built environment. |
| 8 | [Lamp, ceramic — Met 32.150.163, **Ctesiphon**](https://www.metmuseum.org/art/collection/search/322742) | [Shabbat 26a:2](https://www.sefaria.org/Shabbat_26a:2) | שרגא | parallel | A daughter-in-law sent to light the lamp catches fire from the balsam oil on her skin. The story only works if lighting an open lamp by hand at close range is routine household labour. |
| 9 | [Jar, earthenware, 51 cm, two lifting handles — CMA 1944.459](https://clevelandart.org/art/1944.459) | [Bava Kamma 32a:2](https://www.sefaria.org/Bava_Kamma_32a:2) | חבית | parallel | A jar carried through a public street collides with a carried beam. Cleveland's record supplies exactly the feature the scene needs: two small handles for lifting. |
| 10 | [Drachm of Hormizd II, silver — CMA 1964.377](https://clevelandart.org/art/1964.377) | [Ketubot 65b:2](https://www.sefaria.org/Ketubot_65b:2) | זוז | parallel | The only money passage about a currency **system** rather than arithmetic: Abaye's *zuzei peshitei*, a weak local coinage at roughly 1:8 to the reckoning standard. |
| 11 | [Goblet, glass — Met 32.150.231, **Ctesiphon**](https://www.metmuseum.org/art/collection/search/322800) | [Shabbat 76b:7](https://www.sefaria.org/Shabbat_76b:7) | כוס | parallel | The passage states a required capacity — a *revi'it* after dilution. Shortlisted **because it may fail**: the Met's single recorded dimension suggests a vessel too small to hold it. |
| 12 | [Lamp, ceramic — Met 32.150.163, **Ctesiphon**](https://www.metmuseum.org/art/collection/search/322742) | [Shabbat 122b:2](https://www.sefaria.org/Shabbat_122b:2) | שרגא | parallel | Shmuel infers a gentile lit the lamp for himself because he then reads a **document** by it. Attests working lamplight and links this family to seals-and-documents. |
| 13 | [Bowl, earthenware — CMA 1935.242](https://clevelandart.org/art/1935.242) | [Shabbat 44a:8](https://www.sefaria.org/Shabbat_44a:8) | קערה | parallel | "A bowl resembling a lamp" versus "a bowl resembling a cup" — the Bavli grades bowls by capacity against two other vessel types, and assumes a bowl can hold burning oil. |
| 14 | [Ellipsoid stamp seal — Met 81.6.268](https://www.metmuseum.org/art/collection/search/321564) | [Avodah Zarah 29b:14](https://www.sefaria.org/Avodah_Zarah_29b:14) | חותם | parallel | Rav Ashi: one seal deters substitution because forging it is not worth the effort. The inscribed legend is what made a seal costly to counterfeit. |

**Strongest five, in one line each:** the Ctesiphon lamp beside R. Zeira's lethal sealed room (1);
the inscribed seal beside Rava's stamped clay jar closure (2); the bronze buckle beside Ravina's
Persian-named belt (3); the Ctesiphon lamp beside Rava's poor man's oil budget (4); the Ctesiphon
storage jar beside the porter's rate of one *peruta* per jar (5).

**Verified sources used for the three `contextual` recommendations**

- Azarpay, Guitty (ed.), *Sasanian Seals from the Collection of the late Edward Gans at the
  University of California, Berkeley*. Electronic Cultural Atlas Initiative Publication, UC
  Berkeley, 2001. <https://escholarship.org/uc/item/8ns6650c> — for Sasanian sealing practice
  (stamp → wet clay → bulla tied to the cords securing a document or parcel), for private seals
  inscribed with owners' names, and for the ring-bezel/stamp shape distinction. *Read and quoted
  this session.*
- Shaked, Shaul, "Jewish Sasanian Sigillography," in R. Gyselen (ed.), *Au carrefour des religions:
  Mélanges offerts à Philippe Gignoux* (Res Orientales VII), Bures-sur-Yvette, 1995, 239–256. —
  for the existence of a catalogued corpus of Jewish-owned Sasanian seals. **Bibliography verified;
  the article was not read.** No claim is drawn from it beyond what its title asserts.
- Jastrow, Marcus, *A Dictionary of the Targumim, the Talmud Babli and Yerushalmi, and the Midrashic
  Literature*, 1903 — s.v. **שרגא** (an *earthen* lamp; Beitzah 22a on righting a lamp so the oil
  runs back to the wick), s.v. **קמרא** (glosses the belt and cites *this* Shabbat 59b passage, plus
  Horayot 13b on the official belt), s.v. **חותם**, **חבית**, **קערה**, **פשיטא**.
- Primary catalogue records at the Met, Cleveland and AIC, each retrieved and verified live on
  2026-08-02.
- Mokhtarian, Jason Sion, *Rabbis, Sorcerers, Kings, and Priests: The Culture of the Talmud in
  Ancient Iran*, University of California Press, 2015 — cited **only** for the general legitimacy of
  reading the Bavli against its Sasanian setting. Bibliography verified; contents not read; not used
  to connect any passage to any artefact.

---

## 3. Held (5) — exactly what is missing

| Object | Passage | What is missing |
|---|---|---|
| [Goblet — Met 32.150.231](https://www.metmuseum.org/art/collection/search/322800) | [Berakhot 51b:8](https://www.sefaria.org/Berakhot_51b:8) | The Met records one dimension, 3.48 cm, without saying which axis. Until height vs. rim diameter is resolved, we cannot say this is a serving-size drinking cup. Also unresolved: whether any scholarship connects Sasanian glass drinking shapes to the Bavli's *zugot* material. None was found. |
| [Drachm of Bahram IV — Met 99.35.2965](https://www.metmuseum.org/art/collection/search/322363) | [Ketubot 65b:2](https://www.sefaria.org/Ketubot_65b:2) | Which coin belongs beside Abaye — the one he could have held (Hormizd II, 302–309) or the one the redactors could have held (Bahram IV, 388–399)? A numismatic and text-historical judgment this reviewer cannot make. |
| [Stamp seal, sardonyx — Met 22.139.41](https://www.metmuseum.org/art/collection/search/322513) | [Shabbat 59b:16](https://www.sefaria.org/Shabbat_59b:16) | The passage is about a seal set in a **finger ring**. Every seal in the pilot is a stamp, and this one is 3.3 cm long — far too large for a bezel. Missing: an openly licensed Sasanian **ring-bezel** seal in the ingested collections. |
| [Lamp — Met 32.150.163](https://www.metmuseum.org/art/collection/search/322742) | [Shabbat 46a:6](https://www.sefaria.org/Shabbat_46a:6) | Every named actor in the retrieved segment is Palestinian. The Babylonian material is at **46a:7** — Rav Yehuda's oil lamp vs. **naphtha** lamp — which is not in the queue. Hold until the family is re-run with adjacency expansion. |
| [Buckle, shell and iron — Met 36.30.64](https://www.metmuseum.org/art/collection/search/323245) | [Shabbat 59b:13](https://www.sefaria.org/Shabbat_59b:13) | The Met itself will not commit past "Parthian or Sasanian," and shell-with-iron is an unusual combination whose significance — cheap substitute, regional type, or non-dress function — needs a specialist. |

---

## 4. Rejection patterns (89)

Six patterns account for all but a handful.

**A. Object fan-out — 51 rejections.** Six near-identical drachms against five refs, and six
near-identical stamp seals against five refs. Ten real research questions inflated into sixty queue
items. Rejecting the redundant copies is not a judgment on the passages; one representative from
each cluster was shortlisted or held.

**B. Unit of account, not object — 20 rejections.** Every *zuz* passage except *Ketubot* 65b:2 uses
the word inside a damages or sale calculation. Nothing is weighed, handled, examined for wear or
described. A photograph of a coin beside these passages would illustrate a word and add nothing.

**C. Wrong object subtype — 12 rejections.** Ten belong to the bronze **lamp stand** (Met 34.107.1),
which is not a lamp. The Bavli's own word for it is *menorah*, and *Shabbat* 46a:5 — one segment
before a retrieved hit — explicitly contrasts a ruling about a *menorah* with one about a *ner*. The
text keeps the objects apart; the pipeline does not, because it has no *menorah* lexeme. The other
two: a Temple blood-collection vessel treated as a drinking cup, and a horse-harness fitting treated
as a belt buckle.

**D. Wrong world — 6 rejections.** Five belong to Met 2000.503, a Kushano-Sasanian silver-gilt cup
from **Bactria** — a different polity in Central Asia, admitted only because "Sasanian" is a
substring of "Kushano-Sasanian" — and an elite luxury object standing in for an ordinary cup. The
sixth is a *Temurah* passage set in the Jerusalem Temple.

**E. Duplicate passages — 8 rejections**, across four distinct patterns: the same mishnah in two
tractates (*Berakhot* 51b:15 ≡ *Pesachim* 103a:6), the same anecdote in two tractates (*Shabbat*
46a:6 ≡ *Yevamot* 14a:12), a sugya re-quoting the mishnah it is discussing (*Bava Kamma* 32a:2 ≡
32a:14), and adjacent restatements within one sugya (*Chullin* 16a:7 ≡ 16a:11).

**F. Wrong lexical sense — 2 rejections, both instructive.** At *Menachot* 85b:3 the matched form
`נָר` is not "lamp" but the verb for ploughing fallow ground; BDB lists `נִיר` as a separate entry
and Sefaria's own English reads "one plows the entire field." At *Bava Batra* 16a:11, "Job sought to
turn the bowl upside down" is an idiom — and Jastrow cites that exact phrase and glosses it "to
challenge Providence." Both failures were catchable from the same lexicon endpoint the pipeline can
already call.

The remainder are inherited tannaitic material carrying no physical detail (*Chullin* 16a, *Berakhot*
51b:15), or passages where the object adds nothing beyond "this kind of thing existed" (*Sukkah*
47b:3, *Pesachim* 105b:5, *Beitzah* 37b:8, *Zevachim* 25b:6).

---

## 5. Findings by material family

**Lamps and domestic light — the best family, 4 shortlisted.** One object carries all four: the
Ctesiphon ceramic lamp. It is cheap, ordinary, from Mesopotamia, and the passages ask hard physical
questions of it — will it kill a man in a sealed room, can a poor household afford its oil, can you
read a deed by it, who lights it and how close do they stand. The family's failures are just as
clean: half the *ner* hits are unusable, and the lamp stand is the wrong object type throughout.
Two-thirds of this family's value is currently locked behind two missing lexemes (`מנורה`) and one
missing retrieval behaviour (adjacency, which would surface the naphtha lamp).

**Seals, writing and legal documents — 3 shortlisted, and the only `contextual` with real
archaeological scholarship behind it.** Seals work because the Bavli describes the *apparatus* —
clay smeared and stamped, sacks tied, forgery not worth the effort — and because Sasanian
sigillography is a well-published field. The friction is productive: Rava assumes a seal on a finger
ring, while the surviving Sasanian personal seal is often a pierced stone on a cord. `שטר` (607 raw
hits) produced nothing, because no museum here holds a Sasanian-context written document.

**Storage and transport vessels — 2 shortlisted, and the most *measurable*.** Both passages make
quantitative claims: a jar is a single-porter load priced at one *peruta*; a jar is carried through
a street and can break against a beam. An 86 cm Ctesiphon jar and a 51 cm handled Cleveland jar let
those claims be tested, and the answer may be that the Bavli's *ḥavit* is a smaller thing than what
survives. That would be a result.

**Table and serving vessels — 3 shortlisted, one of which may refute itself.** `קערה` is the
surprise: the bowl turns out to belong to the *lighting* system, inverted over lamps and graded
against them by size. `כוס` is dominated by the cup of blessing, which is valuable precisely because
it states a capacity. Meanwhile the three finest Sasanian dishes in the harvest produced nothing at
all, because `צלחת` is Modern Hebrew.

**Markets, money and measurement — 1 shortlisted from 30 candidates, the worst yield in the
pilot.** Not because coins are uninteresting but because the Bavli overwhelmingly uses coin-words as
arithmetic. The one exception, Abaye's *zuzei peshitei*, is genuinely valuable — and note carefully
that the drachm is the *large* silver denomination, so if anything it corresponds to the standard
*zuz* and **not** to the "simple" coin Abaye names. That tension is the research question. It is not
an identification, and nobody located scholarship resolving it. `מאזנים`, `משקל` and `דינר` produced
zero candidates for lack of objects, not for lack of text.

**Dress and personal equipment — 1 shortlisted from 3, and the highest precision per candidate.**
Only three candidates existed and one is among the strongest in the pilot, because `קמרא` /
`המיינא` is a *Persian loanword* in a late-Sasanian conversation about belts and rank. Loanwords are
the sharpest lexical instrument this world has. Nothing survives for `גלימא` (132 hits) or `מנעל`
(97 hits) — no garments, no shoes, no textiles anywhere in the harvest.

---

## 6. Lexemes to add, remove, split, or mark review-only

**Remove — return zero Bavli hits (Modern Hebrew):** `צלחת`, `בקבוק`.

**Mark review-only (`pairable: false`) — homograph, exactly like `כד`:** `נר`. At *Menachot* 85b:3
it matched the verb for ploughing. Restrict to vocalised `נֵר`, or add per-hit sense checking.

**Add — high value:**

| Lexeme | Gloss | Why |
|---|---|---|
| `מנורה` | lamp stand, candelabrum | Unlocks Met 34.107.1, currently unusable. *Shabbat* 46a:5 distinguishes it from `נר`. |
| `קמרא` | belt (Middle Persian *kamar*) | Occurs in the very passage the pilot retrieved; Jastrow cites Shabbat 59b under it. A loanword is near-proof of Sasanian-environment vocabulary. |
| `פשיטי` | a small local coin | The one money term denoting a denomination rather than a sum. Jastrow and Klein both record it as a coin name. |
| `תמחוי` | serving dish | The Bavli's actual word for what `צלחת` was meant to catch. |
| `צלוחית`, `כוזא`, `קיתון`, `לגין`, `גרבא` | flask, jug, pitcher | Replace `בקבוק`; `כוזא` is characteristically Babylonian Aramaic. |

**Split by sense:** `כוס` — exclude Temple-service (blood-collection) contexts in Seder Kodashim, or
tag them so the sense split is visible before an object is chosen.

**Widen:** `קערה`'s `museum_terms` should include *dish* and *plate* — Jastrow glosses it "dish,
charger," and this alone would give the three orphaned Sasanian dishes a passage.

**Add spelling and plural variants** for Aramaic lexemes generally. `המיינא` returned 3 raw hits;
Jastrow cites Erubin 94a, Megillah 27b and Zevachim 19a, none of which the search found, and lists
`הימיינא` and the plurals `הִמְיָינִין` / `הִמְיָינֵי`.

**On `כד`, specifically:** the existing boundary is correct and should stand — the top hits are
overwhelmingly the conjunction "when." But specific lexical evidence for the object sense does exist
in a named passage: **Jastrow s.v. `חָבִית` records that `חבית` is used interchangeably with `כד` at
Bava Kamma 3:1 (27a).** The right response is not to restore `כד` globally but to add a
**passage-scoped allowlist** for blocked homographs, each entry requiring a cited lexical warrant.
Seed it with Bava Kamma 3:1 / 27a.

---

## 7. Museum coverage gaps exposed by the pilot

**The absence that matters most: incantation bowls.** They are the largest single class of securely
*Jewish* *Babylonian* artefacts from exactly this world — inscribed in the same Aramaic dialect as
the Bavli, excavated in Mesopotamia, often naming the same kinds of people. Not one appeared,
because the Met, Cleveland and AIC are not where they are. This is the highest-value acquisition
target for this world's catalogue, and it would connect to the seals family, the storage-vessel
family and the demons material at *Berakhot* 51b at once.

**Four lexemes produced zero candidates for want of objects, not want of text:** `שטר` (607 raw
hits), `דינר` (330), `משקל` (136), `מאזנים` (36). These three museums hold no Sasanian-context
written document, balance, or commercial weight. The relevant material — Middle Persian parchments
and ostraca, Sasanian weights — sits in other collections.

**No textiles, garments or footwear at all**, against `גלימא` (132 hits) and `מנעל` (97 hits).
Organic survival is genuinely poor, but Europeana and NLI were never tested for this world, and the
handoff already records that English-only queries badly undercount Europeana.

**Three fine Sasanian dishes and plates are stranded** — Cleveland 1945.12, Cleveland 1962.150, Met
34.33 — by a lexeme problem rather than a collection problem. They are the cheapest coverage win
available: a word, not an acquisition.

**Provenance depth is thin.** Of 22 candidate-bearing objects, exactly eight have any findspot at
all, and all eight are Met excavation material. Not one Sasanian **seal** has an excavated
Mesopotamian provenance, which is the ceiling on how strong the seals family can get.

---

## 8. Pipeline improvements, ranked by expected value

Full detail in the JSON. In order:

1. **Ingest and score findspot, not just culture** — add the Met's `subregion` / `excavation` /
   `locale` and the Cleveland/AIC equivalents, and weight "excavated in Mesopotamia" far above
   "culture: Sasanian." *Very high value, low cost, fields already in the APIs being called.*
2. **Expand each hit to its neighbours (±2 segments) before scoring.** Demonstrated: *Shabbat* 46a:7
   (the naphtha lamp), 46a:5 (the *menorah*/*ner* distinction) and 59b:12 (the royal gold belt) all
   sit adjacent to hits and all change how the retrieved segment reads. *Very high value, low cost.*
3. **Rank by object-informativeness, not search score** — presence of material nouns, measurements,
   verbs of handling, prices. Would have inverted the *Avodah Zarah* 31a:9/31a:10 error.
4. **Cap object fan-out per (lexeme, ref)**; cluster near-identical objects behind one
   representative. Would remove 56% of reviewer load at a stroke.
5. **Deduplicate passages** across the four patterns in §4E. Sefaria's links API can do most of it.
6. **Record a textual-layer facet per ref** — tannaitic quotation / Palestinian amora / Babylonian
   amora / stam — and surface the named tradents. A third of the queue turned on this and the
   reviewer had to establish it by hand for every candidate.
7. **Build an Iranian-loanword tier** and score it above ordinary Hebrew vocabulary. Highest
   precision instrument available for this world.
8. **Gate on object subtype within a family.** Eleven rejections turn on subtype alone; museum
   `objectName` and `classification` already carry the distinction.
9. **Carry dimensions into the queue** and flag passages stating a capacity, weight or carrying
   constraint. This is where the method stops illustrating and starts testing.
10. **Demote lexicon-flagged figurative uses**; add a homograph guard for every lexeme, not just `כד`.
11. **Fix the lexeme list** per §6.
12. **Add a passage-scoped allowlist for blocked homographs**, seeded with `כד` at Bava Kamma 3:1.

---

## 9. What must not be published yet

**Nothing in this review is publishable. All fourteen shortlisted candidates are research leads
awaiting Sam's editorial judgment.** Specifically:

- **No candidate may be described as `direct`.** Not one reached it. No source located this session
  discusses a specific Bavli passage alongside a specific Sasanian artefact or a defined
  archaeological group.
- **The three `contextual` recommendations are recommendations, not classifications.** Each rests on
  a source that connects the passage to a *kind* of object, material or practice. If Sam does not
  accept that reading, they become `parallel`. None connects a passage to *this artefact*.
- **The Shaked and Mokhtarian citations were verified bibliographically but not read.** Their
  bibliographic records are confirmed; their internal arguments are not. Neither may be quoted, and
  neither may carry a claim beyond what is stated in the JSON's `supports` field.
- **Do not publish the money pairing as an identification.** Whether the Talmudic *zuz* — or Abaye's
  *zuza peshita* — is the Sasanian drachm is **unresolved**, and the drachm being the large
  denomination cuts against the simplest reading. It is a research question, and must be presented
  as one.
- **Do not publish the Goblet × *Shabbat* 76b:7 pairing until the Met resolves the dimension axis.**
  On the recorded figure the vessel may be too small to hold a *revi'it*, which would make the
  pairing a *negative* finding — publishable as such, but not as an illustration.
- **Do not publish Cleveland 1954.593 until its date is resolved.** Its culture string says "reign of
  Hormizd II (303–309)"; its date fields say c. 400 CE. Both cannot be right.
- **Do not publish anything from AIC 1940.30.** Its own record says the coin was made in *Greece*,
  files it under Greek and Roman art, and dates it outside Bahram II's reign.
- **Never let a Fars or Bactrian object be captioned as Babylonian.** Met 34.107.106 (belt buckle)
  and Met 34.107.1 (lamp stand) come from Qasr-i Abu Nasr in Fars; Met 2000.503 comes from Bactria.
  The Ctesiphon objects are the only ones from the Bavli's own region.
- **Do not describe any tannaitic passage as evidence for Sasanian Babylonia.** Four shortlisted
  candidates (5, 7, 9, and the *Bava Kamma* street scene) rest partly or wholly on tannaitic
  material, and each entry says so in its `historical_analysis`.
- **`data/approvals.json`, `data/claims.json` and `site/src/data/pairings.json` were not touched**,
  and no public page was modified. Verified against `git status` before and after this review.

The correct next step is not to publish any of these fourteen. It is to fix findspot ingestion and
adjacency expansion — improvements 1 and 2 — and re-run the pilot. Both are cheap, and both would
change which candidates the queue produces.
