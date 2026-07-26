# Review page

Local curation UI. Never deployed.

1. Generate candidates: `cd pipeline && .venv/bin/python -m pipeline.cli candidates`
2. Open `review/index.html` in a browser
3. Drag `data/candidates.json` onto the page
4. Judge with `1` parallel, `2` contextual, `3` direct, `n` reject, `?` skip
5. Click **Download approvals.json** and save it over `data/approvals.json`

Approving is a publishing decision: the image goes on a public site under the
rights shown on the card. When unsure, skip.

Choosing `2` or `3` is a scholarly claim, not a vibe. It means you can name the
scholar and the work — add them to `data/claims.json` keyed by the pairing id, or
the build will refuse to render the pairing. `1` (parallel) is the honest label for
anything found by label matching, which is most of what the pipeline proposes.
