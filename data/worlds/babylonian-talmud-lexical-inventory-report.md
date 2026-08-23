# Corpus-side lexical inventory — The Physical World of the Babylonian Talmud

**Status:** measured and classified. Not wired into the pipeline, not approved for publication.
Companion to the object-side [`babylonian-talmud-inventory.json`](babylonian-talmud-inventory.json),
built independently and in parallel.

Generated `2026-08-02` by Claude Opus 5.
Machine-readable: [`babylonian-talmud-lexical-inventory.json`](babylonian-talmud-lexical-inventory.json).

| | |
|---|---|
| Candidate terms measured | **122** across 11 families |
| Method | Sefaria search-wrapper, `field: exact`, Bavli corpus filters, Hebrew/Aramaic only, deduped by ref — identical to `pipeline.sefaria.search_corpus` |
| **strong** (recommended) | 37 |
| **usable** (pair with a per-ref check) | 31 |
| **review-only** (homograph, needs disambiguation) | 8 |
| **relocate** (strong, wrong family) | 3 |
| **weak** / needs variants | 12 |
| **reject-homograph** | 15 |
| **zero hits** | 16 |

Every verdict was reached by reading the matched forms in context, not from the counts.

---

## 1. Why this exists

The object side is now inventory-first: 716 catalog groups, 14 material families, 10 of them
missed or only partly covered by the six-family pilot. That harvest can surface an object family,
but it cannot tell you whether the Babylonian Talmud has anything to *say* about it.

The pilot review already showed what happens when it doesn't: three of the finest Sasanian dishes
in the collection produced zero candidates, not because the objects were wrong but because `צלחת`
is Modern Hebrew and returns nothing in the Bavli. One dead lexeme stranded three excellent
objects silently.

So this file measures the other side. For every object family that now exists, how much Bavli text
is actually there?

---

## 2. The headline: the binding constraint is a different side in different families

This is the finding that neither inventory could produce alone, and the two extremes are near-mirror
images of each other.

> **Seals: 254 objects — 248 of them stamp seals — against roughly three usable terms and about
> three distinct research questions.** Harvesting more seals cannot help. The constraint is text.
>
> **Lighting: 5 objects — against the richest and best-reviewed corpus material in the project,
> which produced four of the seventeen shortlisted leads and the single strongest object in the
> pilot.** More lexemes cannot help. The constraint is objects.

Judging the discovery method by one overall yield number hides this completely. The right question
is per-family, and the right action is different in each case.

---

## 3. Every object family, joined to its corpus supply

| Object family | Objects | Strong terms | Balance |
|---|---:|---:|---|
| Seals, writing, documents | 254 | 3 | **object-rich, text-poor** |
| Food, drink, storage vessels | 186 | 10 | **well balanced — best for immediate work** |
| Jewelry and personal adornment | 85 | 1 | object-rich, thin, blocked by a homograph |
| Architecture and built environment | 36 | 8 | **strongest new opportunity** |
| Tools, work, household equipment | 35 | 4 | good, with one sharp hole |
| Images, sculpture, decoration | 32 | 0 | **no coverage — needs a different frame** |
| Dress and textiles | 23 | 3 | text-rich, object-poor |
| Weapons and armor | 16 | 2 | one passage worth the whole family |
| Amulets and ritual objects | 14 | 1 | high value, well matched |
| Money and measurement | 14 | 10 | adequate, already reviewed |
| Medicine and grooming | 8 | 1 | small both sides, obvious missing term |
| Games and play | 5 | 0 | **do not invest** |
| Lamps and lighting | 5 | 0* | **text-rich, object-poor** |
| Transport and equestrian | 3 | 0 | untested, low priority |

\* Lighting's terms (`שרגא`, `נר`, `מנורה`) sit in the existing config and the pilot review rather
than in this file's new families; the corpus side is strong and confirmed.

### The cases that change what to do next

**Food and storage vessels — act here first.** 186 objects, and the join directly unlocks material
the pilot could not touch: the 12 `dish or plate` records now have **תמחוי** (the daily charity
dish of Bava Batra 8b), and the 22 `jug or pitcher` records now have **כוזא**, **קיתון** and
**לגין**. That is roughly 34 objects freed by six words.

**Architecture — the strongest new opportunity.** 36 objects against the richest lexical family
measured, and unusually quantitative: a beam strong enough to hold a brick (Eruvin 14a), a doorframe
strong enough to hold *a door of straw* (Eruvin 11b), a roof opening of one handbreadth (Sukkah 18a).
Note **`ציר`**, the door pivot — door sockets are a real excavated object class, making this a rare
exact match between a Bavli term and a thing museums actually catalogue.

**Jewelry — blocked by a homograph, not by scarcity.** 85 objects, second-largest family, but 70 are
typed only as generic "jewelry" and **`קטלא`**, the Bavli's necklace word, is unusable: in Babylonian
Aramaic *qatla* means **killing** (בר קטלא, "liable to death"). 153 hits and not one top result is an
ornament. Two actions: sub-type the 70 generic records, and treat `קטלא` as a passage-scoped
allowlist case seeded at Shabbat 57a.

**Images and sculpture — the frame hypothesis was tested and confirmed.** 32 objects and zero coverage
at first, because the Bavli does not discuss sculpture as craft; it discusses images as **idolatry**.
The second run bore that out: **`אנדרטא`**, a loanword for a statue, returns 21 hits, and both
Sanhedrin 62a and Keritot 3a turn on someone who *"saw an andarta and bowed to it"*. `צלם` adds 15.
(`פרצוף` does not work — its 81 hits are *facial features for identifying a corpse*.) This family now
has a term, and a Sasanian relief beside the rabbinic law of images is a real pairing to build.

**Games — ~~a useful negative~~ CORRECTED: this verdict was wrong.** The first run searched `קוביא`,
got 3 hits, and this report told you not to invest. A second run tested the inflected form: **`בקוביא`
returns 34** and `קוביוסטוס` returns 15. Shevuot 31a and Yoma 74a disqualify the dice-player as a
witness; Ketubot 58a treats a *kubiyustus* as a defect in a purchased slave. The five gaming pieces
in the object inventory **do** have text to pair against.

The error is worth more than the correction. It came from exactly the cause this file already warned
about — one spelling tested and generalised — and it was caught only because the term had been flagged
`weak-needs-variants` rather than closed. **A zero or near-zero count is a hypothesis about spelling
before it is a fact about the corpus.**

**Tools — one sharp, specific hole.** Good overall, but textile production has no usable term at all.
The inventory holds a loom weight, a whorl and two whetstones; on the corpus side `נול` and `משחזת`
return zero while `כוש` returns **Cush/Ethiopia** and `פלך` returns **"district"**. Try the Aramaic
`פילכא` before concluding the Bavli is silent on spinning.

---

## 4. Raw frequency is anti-correlated with usefulness at the top

The four highest counts measured are all unusable:

| Term | Hits | What it actually returns |
|---|---:|---|
| `חרש` | 547 | a deaf-mute (שור חרש שוטה וקטן) — and **כלי חרש**, an earthenware vessel. Never sorcery. |
| `אלה` | 432 | אֵלֶּה, "these". Never a club. |
| `מטה` | 415 | מַטֶּה, a tribe or staff (מטה האם, מטה האב). Rarely a bed. |
| `כסא` | 362 | the throne of glory, a seat — and, in Aramaic, **a drinking cup**. |

Meanwhile `גושפנקא` (3 hits) and `קסדא` (3 hits) are among the most valuable terms in the file.

**Other traps worth naming:** `קטלא` = killing · `שירים` = sacrificial remnants · `לבינה` = "between
him and her" · `כדור` = "like the generation" · `מספרים` = "the heavens *declare*" · `קשת` = the
rainbow · `חץ` = metaphorical arrows · `בולמוס` = ravenous hunger · `חלוק` = "divided" · `סייף` =
execution by sword rather than a sword.

---

## 5. The best individual finds

**`כלילא` — the single best new term.** Shabbat 59b:4 and 59b:10: *"a kelila — Rav forbids, Shmuel
permits"*; then *"Levi taught in **Nehardea** that the kelila is permitted, and twenty-four kelilas
came out of all Nehardea; Rabba bar Avuh taught in **Mehoza** that the kelila is permitted, and…"*
A named ornament, in two named Babylonian cities, with a **count of how many existed** — and it sits
in the same sugya as the belt terms already carrying two shortlisted leads.

**`שריון` → Shabbat 62a:6 — one verse that carries a whole family.** *"shiryon — **zarda**. kasda —
Rav said: **sanvarta**. magafayim — Rav said: **puzmekei**."* The Bavli glossing Hebrew arms and
armour into Babylonian Aramaic and Iranian equivalents. Configure *those* words, not the Hebrew
headwords.

**`גושפנקא` — the missing signet.** The Middle Persian word the seals review found absent. Gittin 57b:
the emperor throws down his *gushpanka* so that picking it up will signify submission to royal
authority. A seal as an instrument of politics.

**`קמיע` — the bridge to incantation bowls.** Shabbat 61a-b distinguishes *an amulet of writing* from
*an amulet of roots*, and defines an expert amulet as one that has healed three times. That is
precisely the object class of the Babylonian Aramaic incantation bowls — the largest body of securely
Jewish Babylonian artefacts in existence, held by none of these three museums. **The corpus is ready
for a collection that has not been acquired.**

**`כוזא` — the most Babylonian vessel word measured.** Taanit 20b: he *"would fill a kuza and hang it
at the doorway of his house, saying: whoever needs, let him come and take."* Shabbat 66b: *"take a
**new** kuza, go to the river, and say — river, river, lend me a kuza of water for the guest who has
come to me."* Domestic charity and folk ritual, in Babylonian Aramaic.

**`סודר` — an unexpected one.** Bava Metzia 46a is *qinyan sudar*: acquisition by handing over a
cloth. A garment functioning as a legal instrument, in a passage that turns on someone *not* having
one.

---

## 6. Eight terms that surfaced as by-products of failed searches

The most valuable thing in this file was found in the wreckage of the worst homograph.

| Term | Emerged from | Why it matters |
|---|---|---|
| **`כלי חרש`** earthenware vessel | the `חרש` collapse (Chullin 24b) | The Bavli's **generic word for pottery**, and the category a whole body of purity law turns on. For a collection that is overwhelmingly ceramic this may be the most useful vessel term in the corpus — and no proposed lexeme would have found it. |
| `שידה תיבה ומגדל` chest, box, cupboard | `שידה` (Bava Kamma 98b) | A ready-made furniture taxonomy. `שידה` is not a demon. |
| `צמיד פתיל` a sealed lid | `צמיד` (Chullin 25a) | The cover that makes an earthen vessel impervious. Connects vessels to the sealing material already shortlisted at Avodah Zarah 31a:10. |
| `כסא` (Aramaic sense) a cup | `כסא` (Berakhot 48a) | A second, more Babylonian word for the object the table-vessels family is built on. |
| `דיותא` inkwell | `דיו` (Niddah 20a) | `קסת` returned zero; the object is present under this Aramaic form. |
| `דולבקי` side table | `לגין` (Avodah Zarah 69b) | A loanword for a serving table, in a dining scene with the flagon. |
| `זרדא / סנוארתא / פוזמקי` | `שריון` (Shabbat 62a:6) | The words a Sasanian arms collection should actually be tested against. |
| `אינדרונא` inner chamber | `אכסדרה` (Menachot 33b) | The standard against which a portico is measured. Useful for any room typology. |

**Method note worth keeping:** a homograph search is not simply a failure. Three of the eight
by-products above came from terms classified `reject-homograph`. Reading the wreckage is cheap and
it pays.

---

## 7. Recommended next lexemes, in order

1. **`כלי חרש`** — applies across a 186-object, overwhelmingly ceramic family.
2. **`גושפנקא`** — the largest object family's constraint is text supply.
3. **`מנורה`** (93 hits, confirmed) — unlocks the bronze lamp stand the review had to reject ten times.
4. **`תמחוי · צלוחית · כוזא · קיתון · לגין · גרבא`** — frees ~34 stranded dish and jug records.
5. **`קורה · דלת · כותל · ציר · אכסדרה · תקרה · טיט · חלון`** — the architecture opportunity.
6. **`קמיע`** — the bridge to incantation bowls.
7. **`זרדא · סנוארתא · פוזמקי`** — configure the Aramaic glosses, not the Hebrew headwords.
8. **`כלילא`** — Nehardea and Mehoza, named and counted.
9. *Untested proposal:* `צלם · פרצוף · אנדרטא` + Avodah Zarah ch. 3, for images-sculpture.
10. *Untested:* `מראה` (mirror) — three of eight grooming objects are mirrors; expect a homograph.
11. *Untested:* `פילכא` and Aramaic spinning terms, for the textile-tools hole.

Items 9–11 are **proposals, not measurements.** They were reasoned from the object inventory and have
not been searched. Everything in items 1–8 was measured this session.

---

## 8. What this file does not establish

- **No pairing, no approval, nothing published.** This is a vocabulary measurement. A strong verdict
  means the word denotes a real object in context — not that any passage is worth pairing with any
  artefact. That judgment is per-candidate and belongs to the review process.
- **Verdicts rest on the top 3–5 hits per term,** not on every occurrence. A term marked `strong`
  may still have unusable individual refs, and a term marked `weak` may have one excellent passage
  buried below the cut. `קוביא` is explicitly flagged `weak-needs-variants` for this reason.
- **Spelling and inflection were not systematically varied.** `זוזא` returns 173 against `זוז`'s 361
  for the same coin, which shows how much recall a single spelling choice costs. Several `zero`
  verdicts — `מרצופין`, `קסת`, `פוזמק` — are probably spelling artefacts rather than genuine absences.
- **Raw totals count indexed versions, not unique passages**, per the standing project gotcha. They
  are used here only to rank, never as evidence of frequency.
- **No scholarship was consulted for this file.** Senses were determined from Jastrow, Klein and BDB
  via Sefaria's lexicon endpoint in the preceding review, and from reading the passages. Where a term
  matters historically, that work is still to be done.
