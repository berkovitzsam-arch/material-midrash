# Material Midrash

A research museum reconstructing the physical worlds of Jewish texts from
Sefaria and open-access museum collections.

The public site is **world-led**. Its primary unit is a corpus in historical
context—the physical world of the Babylonian Talmud, the Meiri, or the Rambam.
The discovery direction is museum field → normalized objects → textual corpus →
reviewed connections. Focused concept exhibitions remain as secondary object
studies, while the Atlas remains the underlying data model and Explore layer.

Public routes are built in both directions:

- `/worlds/` — the primary collection, organized by corpus, time, and place
- `/exhibitions/` — authored journeys from text to object to evidence
- `/objects/` — museum records with every connected passage and exhibition
- `/texts/` — Sefaria passages with every connected object and exhibition
- `/explore/` — client-side search across the reviewed public collection

Two subsystems, each with its own spec and plan in `docs/superpowers/`:

- **The Atlas** — concepts (menorah, oil lamp, shofar) joined to museum objects by
  label matching plus human curation, rendered as Material Midrash exhibitions
  and a searchable Explore collection.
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

The British Museum collection site currently blocks ordinary machine access to
the private endpoints used by its own interface. Download a collection-results
CSV in the browser, preserve any exported image/object URL columns, then ingest
that reproducible artifact:

```bash
cd pipeline && .venv/bin/python -m pipeline.cli ingest \
  --source british-museum --input /path/to/british-museum-export.csv
```

```bash
cd pipeline && .venv/bin/python -m pipeline.cli candidates
```

Build the inventory-first census before searching the corpus:

```bash
cd pipeline && .venv/bin/python -m pipeline.cli world-inventory
```

This harvests every date-and-culture-qualified museum record, refreshes its
object and place metadata, collapses structural museum child records, and then
derives material families from the object-side metadata. It writes
`data/worlds/babylonian-talmud-inventory.json` and
`data/worlds/babylonian-talmud-inventory-report.md`; it does not call Sefaria or
imply any object–text connection. Use `--offline` for a database-only rerun.

Run the bounded Sasanian Babylonia × Bavli object-first pairing pilot:

```bash
cd pipeline && .venv/bin/python -m pipeline.cli world-discover
```

This writes the complete unreviewed queue to
`data/worlds/babylonian-talmud-pilot.json`, a readable research report to
`data/worlds/babylonian-talmud-report.md`, and a public-safe progress summary to
the site. It never publishes candidate pairings automatically.

Then curate: open `review/index.html`, drag in `data/candidates.json`, judge each
pairing, and save the download over `data/approvals.json`. Write assertions and
citations into `data/claims.json`, then:

```bash
cd pipeline && .venv/bin/python -m pipeline.cli build
```

```bash
cd site && npm install && npm run build
```

Set `SITE_URL` during a deployed build to emit canonical and absolute social
metadata. For a build served under a subpath, set `BASE_PATH` too, for example:

```bash
SITE_URL=https://USER.github.io/material-midrash \
BASE_PATH=/material-midrash npm run build
```

## Deploying to GitHub Pages

`.github/workflows/deploy.yml` builds and publishes the site automatically on
every push to `main`. It computes `SITE_URL` and `BASE_PATH` from the repository
name (empty base for a `<owner>.github.io` repository), enables Pages via the
Actions token on first run, and deploys the built `site/dist`.

One-time setup:

```bash
# create an empty repository named material-midrash on github.com, then:
git remote add origin git@github.com:YOURUSERNAME/material-midrash.git
git push -u origin main
```

Pages is enabled automatically by the first run of the deploy workflow; the site
appears at `https://YOURUSERNAME.github.io/material-midrash/`. The weekly
rebuild workflow (`weekly.yml`) refreshes the parashah data and its push re-triggers
deployment.

## Licensing

Object-image rights are build-gated, not flattened into one “open” flag. CC0 and
Public Domain Mark work in every mode; CC BY and CC BY-SA require attribution;
CC BY-NC and CC BY-NC-SA additionally require a `noncommercial` build. Unknown
statements remain research-only. The build rejects an attributed image without
a credit line and museum-record URL, and rejects a noncommercial image in a
commercial or public-domain-only build. British Museum images use CC BY-NC-SA
4.0 with the credit `© The Trustees of the British Museum`.

`pipeline.cli build` defaults to the project’s noncommercial policy. Use
`--publication-mode commercial` or `--publication-mode public-domain-only` to
produce a stricter output; incompatible approved objects make the build fail.

Sefaria texts carry their own licenses (`CC-BY-NC` for the JPS English, `CC-BY-SA`
for the Masoretic Hebrew), displayed per passage. **The NC term means this site must
stay non-commercial.**
