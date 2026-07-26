# Sefaria × Museums

Jewish texts beside the objects they argue about, drawn from open-access museum
collections.

Two subsystems, each with its own spec and plan in `docs/superpowers/`:

- **The Atlas** — concepts (menorah, oil lamp, shofar) joined to museum objects by
  label matching plus human curation, with a weekly Parashah Gallery view.
- **The Bridge** — evidence chains that link a passage to an object *through
  scholarship*, so non-obvious connections can exist and carry their attribution.

## Why every pairing is labelled

A menorah beside a menorah is a resemblance. A Sasanian silver vessel beside Bava
Kamma 117a is a claim, and it belongs to whoever made it. The site never blurs the
two:

| Label | Means |
|---|---|
| **parallel** | Period, place, and material match. Nobody claimed a link. |
| **contextual** | A named scholar connects this text to this *kind* of object. |
| **direct** | A named scholar discusses this text and this object. |

`contextual` and `direct` require a citation. The build raises
`UnsupportedClaimError` rather than render one without.

## Running it

```bash
cd pipeline && python3 -m venv .venv && .venv/bin/pip install -e . pytest
```

```bash
cd pipeline && .venv/bin/python -m pytest
```

Ingest sources **one at a time** — SQLite allows a single writer:

```bash
cd pipeline && .venv/bin/python -m pipeline.cli ingest --source met
```

```bash
cd pipeline && .venv/bin/python -m pipeline.cli candidates
```

Then curate: open `review/index.html`, drag in `data/candidates.json`, judge each
pairing, and save the download over `data/approvals.json`. Write assertions and
citations into `data/claims.json`, then:

```bash
cd pipeline && .venv/bin/python -m pipeline.cli build
```

```bash
cd site && npm install && npm run build
```

## Licensing

Object images are CC0 or Public Domain Mark only — the rights gate in
`pipeline/src/pipeline/rights.py` is default-deny and rejects anything it does not
recognize.

Sefaria texts carry their own licenses (`CC-BY-NC` for the JPS English, `CC-BY-SA`
for the Masoretic Hebrew), displayed per passage. **The NC term means this site must
stay non-commercial.**
