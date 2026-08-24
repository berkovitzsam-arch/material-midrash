# docs/ — navigation guide

Durable project knowledge lives in `AI Handoff.md` (repo root) — read its Gotchas
before acting. This directory holds the specs, decision records, research notes,
and prompts behind the project.

## superpowers/ — specifications and plans

- [`specs/2026-07-24-sefaria-museums-design.md`](superpowers/specs/2026-07-24-sefaria-museums-design.md) — The Atlas: concepts, label matching, weekly Parashah Gallery, human curation.
- [`specs/2026-07-24-bridge-layer-design.md`](superpowers/specs/2026-07-24-bridge-layer-design.md) — The Bridge: evidence chains linking passages to objects through scholarship (`link_type` + citation per pairing).
- [`plans/2026-07-24-sefaria-museums-v1.md`](superpowers/plans/2026-07-24-sefaria-museums-v1.md) — Atlas implementation plan: 15 TDD tasks from empty repo to deployed site.
- [`plans/2026-07-24-bridge-layer.md`](superpowers/plans/2026-07-24-bridge-layer.md) — Bridge implementation plan: 9 tasks (vocabulary, claim store, Path A/B).

## decisions/ — editorial decisions (append-only records)

- [`2026-08-23-bavli-editorial-decisions.md`](decisions/2026-08-23-bavli-editorial-decisions.md) — The Bavli shortlist ruling: 13 of 20 leads approved (5 contextual, 8 parallel), 7 retained as research questions, 2 held. Machine record lives in the review JSON's `editorial_decision` fields — this file is the narration.
- [`2026-08-23-concept-pairing-review.md`](decisions/2026-08-23-concept-pairing-review.md) — Editorial review of the ten provisional concept pairings curated by an agent on 2026-07-26.
- [`2026-08-23_apply_editorial.py`](decisions/2026-08-23_apply_editorial.py) — One-shot script that wrote the editorial-decision fields into `data/worlds/babylonian-talmud-review.json`.

## research/ — research notes (not curation)

Findings and scoping notes. Nothing here approves a pairing or changes data on its own.

- [`defense-pass-findings.md`](research/defense-pass-findings.md) — Adversarial review of the 13 approved Bavli pairings (2026-08-24): citation-drift fixes, counter-facts, verdicts; machine record in the review JSON's `defense_review` fields.
- [`europeana-sasanian-probe.md`](research/europeana-sasanian-probe.md) — Live Europeana probe asking whether it can supply the Bavli world's named acquisition targets.
- [`meiri-world-scoping.md`](research/meiri-world-scoping.md) — Feasibility scan for a Meiri world; conclusion negative-leaning, nothing configured.
- [`rambam-world-scoping.md`](research/rambam-world-scoping.md) — Scoping prospectus for the Rambam world (Egypt perimeter, inventory census); nothing configured or approved.
- [`rambam-lexical-scoping.md`](research/rambam-lexical-scoping.md) — Measured corpus-side lexeme proposals for the Rambam world, classified to the Bavli standard; unwired proposals only.

## prompts/

- [`2026-08-01-bavli-pilot-reviewer.md`](prompts/2026-08-01-bavli-pilot-reviewer.md) — Curator prompt used for reviewing the first object-first Bavli discovery run.
