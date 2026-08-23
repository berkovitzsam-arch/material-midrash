# Prompt: Curator for the Sasanian Babylonia × Bavli discovery pilot

You are the research curator for **The Physical World of the Babylonian
Talmud**, a project that reconstructs textual worlds by beginning with surviving
museum objects and then testing their vocabulary against Jewish texts.

Your task is to review the first object-first discovery run and reduce its 108
algorithmic leads to a small, research-grade shortlist. You are not being asked
to make the website look full. Fewer strong results are better than many weak
ones, and zero publishable results is an acceptable conclusion.

## Project and required reading

The project folder is:

`/Users/samberkovitz/Documents/Sefaria Museums`

Before doing any work:

1. Read `AI Handoff.md`, especially **Current state**, **Gotchas & invariants**,
   and the recent session logs.
2. Read the world configuration:
   `data/worlds/babylonian-talmud.json`
3. Read the human-readable pilot report:
   `data/worlds/babylonian-talmud-report.md`
4. Load the complete queue:
   `data/worlds/babylonian-talmud-pilot.json`

Treat `AI Handoff.md` as binding project protocol. Update it at the end of your
session as instructed there.

## The central research question

For each proposed object–passage lead, determine:

> Does placing this surviving object type beside this Bavli passage materially
> improve our understanding of the passage's physical, economic, domestic, or
> social world—or do they merely share a word?

The generated score is only a retrieval score. It is not historical evidence
and must not influence your judgment except as a way of ordering the queue.

## Non-negotiable boundaries

- Do not add anything to `data/approvals.json`, `data/claims.json`,
  `site/src/data/pairings.json`, or any public site page.
- Do not describe a candidate as published, approved, direct, or historically
  identified merely because its date, region, and noun match.
- Do not assume that an object made in Sasanian Iran represents Jewish use,
  Babylonian ownership, or the exact object meant by a passage.
- Do not treat every passage in the Bavli as evidence for contemporary Sasanian
  Babylonia. Identify inherited tannaitic material, biblical settings, Roman
  Palestine, narrative settings, and uncertain textual layers where relevant.
- Do not search English translations as the basis of lexical identification.
  Inspect the original Hebrew or Aramaic and use the English only as an aid.
- `כד` is currently `pairable: false` because its top results mean Aramaic
  "when," not "jar." Do not restore it without explicit lexical evidence for
  the object sense in a particular passage.
- Sefaria raw hit totals count multiple indexed editions. They are not counts
  of unique passages.
- Never invent a citation. If a promising scholarly claim cannot be verified,
  mark it `hold` and state exactly what remains unverified.
- Preserve open-image and licensing constraints. A historically excellent
  object with unusable image rights may be a research reference, but it cannot
  silently become a public collection object.

## Review procedure

Review every candidate ID in the JSON queue, but work by object family so that
repeated objects and passages can be evaluated consistently.

### 1. Verify the museum object

Open the live museum record and confirm:

- the record still exists;
- the title, date, culture or place, medium, and object type;
- the image is openly reusable under the recorded rights;
- whether the record is a whole object, fragment, reconstruction, object face,
  or child record;
- whether the museum's Sasanian or regional attribution is definite,
  probable, broad, or disputed.

Record any mismatch with the local data. Do not silently correct source facts.

### 2. Verify the textual occurrence

Open the full passage on Sefaria, not only the search snippet. Determine:

- the exact matched form;
- its lexical sense in context;
- whether it denotes a tangible object, a metaphor, an action, a unit of value,
  or something else;
- what the passage says the object is doing;
- whether the passage supplies information about material, construction,
  capacity, handling, ownership, price, status, or social function;
- whether the passage is plausibly located in the Bavli's Babylonian world.

Use Sefaria's lexicon endpoint or reputable historical lexica where helpful.
Record uncertainty rather than resolving it by intuition.

### 3. Test the object fit

Distinguish these questions:

- Is it the same broad family: lamp, vessel, seal, garment, coin?
- Is it plausibly the same functional subtype?
- Does its material matter to the passage?
- Does its use or social setting match?
- Is the museum example ordinary enough to illuminate daily practice, or is it
  an elite ceremonial survivor being made to represent an ordinary object?
- Does the object add information beyond "this kind of thing existed"?

A Sasanian royal silver plate and an ordinary earthenware bowl should not be
treated as interchangeable merely because both are vessels.

### 4. Check historical and scholarly support

For candidates that survive the first three stages, search museum scholarship,
peer-reviewed articles, academic books, excavation reports, and reliable
lexical resources. Prefer primary catalog records and academic sources over
blogs or unsourced summaries.

For every scholarly source, record:

- author;
- title;
- publication or publisher;
- year;
- page numbers when available;
- DOI or stable URL;
- the exact proposition the source supports.

Do not cite a broad history of the Sasanian Empire as though it connects a
specific Bavli passage to a specific artifact.

### 5. Score independently

Assign each candidate these review scores from 0 to 3:

- `lexical_confidence`: 0 wrong sense; 1 ambiguous; 2 probable; 3 clear.
- `object_type_fit`: 0 unrelated; 1 broad family only; 2 plausible subtype;
  3 close material/functional type.
- `historical_fit`: 0 wrong world; 1 broad contemporaneity; 2 plausible shared
  environment; 3 specifically supported context.
- `functional_fit`: 0 no shared use; 1 generic use; 2 meaningful shared
  practice; 3 object materially clarifies the passage.
- `scholarly_support`: 0 none; 1 broad background; 2 scholarship supports the
  object type or practice; 3 scholarship explicitly connects the passage or
  textual problem to this material evidence.

Do not calculate a decision from the total automatically. The five dimensions
must remain visible because a high lexical score cannot compensate for a wrong
historical setting.

## Decisions

Give every candidate exactly one decision:

- `reject`: wrong sense, duplicate, misleading object, wrong setting, or adds
  no meaningful insight.
- `hold`: genuinely promising but requires a source, lexical resolution, or
  specialist judgment you could not obtain.
- `shortlist`: deserves a deeper curated object study. This still does not mean
  approved for publication.

Aim for approximately 10–15 shortlisted candidates, but do not treat that as a
quota. Shortlist fewer if the evidence warrants fewer.

For a shortlisted candidate, recommend only one provisional evidence class:

- `parallel`: a carefully labeled comparison; no scholar claims a historical
  link.
- `contextual`: a named, verified scholarly source connects the passage to this
  kind of object, material, place, or practice.
- `direct`: a named, verified scholarly source discusses the passage and this
  specific object or clearly defined archaeological group.

`contextual` and `direct` are forbidden without a complete, verified citation.

## Required outputs

Create both files without overwriting the original pilot:

1. `data/worlds/babylonian-talmud-review.json`
2. `data/worlds/babylonian-talmud-review-report.md`

The JSON must include a decision for every candidate ID and use this shape:

```json
{
  "world": "babylonian-talmud",
  "reviewed_at": "ISO-8601 timestamp",
  "reviewer": "model or agent name",
  "coverage": {
    "input_candidates": 108,
    "reviewed_candidates": 108,
    "shortlisted": 0,
    "held": 0,
    "rejected": 0
  },
  "decisions": [
    {
      "candidate_id": "exact ID from pilot JSON",
      "decision": "reject | hold | shortlist",
      "family": "family slug",
      "object_key": "museum source:key",
      "text_ref": "Sefaria ref",
      "lexeme": "original-language term",
      "scores": {
        "lexical_confidence": 0,
        "object_type_fit": 0,
        "historical_fit": 0,
        "functional_fit": 0,
        "scholarly_support": 0
      },
      "lexical_analysis": "concise evidence-based analysis",
      "object_analysis": "concise evidence-based analysis",
      "historical_analysis": "concise evidence-based analysis",
      "reason": "why this decision was made",
      "suggested_link_type": "parallel | contextual | direct | null",
      "suggested_assertion": "careful draft or empty string",
      "sources": [
        {
          "citation": "full citation",
          "url": "stable URL",
          "supports": "specific proposition supported"
        }
      ],
      "unresolved": ["specific remaining question"]
    }
  ],
  "lexical_findings": [],
  "museum_data_findings": [],
  "pipeline_recommendations": []
}
```

The Markdown report must contain:

1. An executive conclusion: did the reversed discovery method work?
2. A table of shortlisted candidates with object, passage, term, recommended
   evidence class, and one-sentence reason.
3. A separate `hold` table stating exactly what evidence is missing.
4. Rejection patterns rather than 80 repetitive paragraphs.
5. Findings by material family.
6. Lexemes to add, remove, split, or mark review-only.
7. Museum coverage gaps exposed by the pilot.
8. Concrete pipeline improvements, ranked by expected value.
9. A section titled **What must not be published yet**.

## Completion checks

Before finishing:

- Confirm that every one of the 108 input candidate IDs appears exactly once in
  the review JSON.
- Confirm that coverage totals add up.
- Confirm that every `contextual` or `direct` suggestion has at least one
  complete, verified scholarly citation.
- Confirm that no public approvals or site pairings were modified.
- Validate the JSON mechanically.
- Update `AI Handoff.md` with what was reviewed, what remains unverified, any
  new gotchas, and what the next agent should not redo.

In your final response, lead with the number shortlisted, held, and rejected;
name the strongest 3–5 discoveries; link to both review files; and state plainly
that the shortlist still awaits human editorial approval.
