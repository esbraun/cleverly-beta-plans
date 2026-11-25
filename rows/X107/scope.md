# X107 Front door pages: getting started and workflow

Pages: `docs/getting-started/` (index, installation, quickstart), `docs/workflow.md`, and the
`README.md` lines they share. Reviews: `reviews/getting-started.md` (11 findings),
`reviews/workflow.md` (18 findings). Reader: a data scientist new to causal inference.

## Parts

- **(a) Accuracy.** GS-S1 (the quickstart interval is the skew-widened t, not a Wald interval, and
  the printed note is never explained), GS-S2 (the "no study covers this unbounded law" cell
  contradicts the fit's `supported` label; read row `T01.continuous` first, and send any
  regeneration question to X124), GS-S3 (assumption names differ from the printed ones), GS-S4 (core
  install cannot run the quickstart; pyarrow input needs pyarrow, which no user extra installs),
  GS-S5 (contributor setup on a reader page has drifted), W-01 (the workflow narrates a dataset it
  never defines), W-02 (copied few-cluster numbers: link the owner), W-03, W-04 (`mechanism_law`
  condition), W-05 (provenance records no commit; name `run_id`). Also `README.md:119`
  `Targeting(q_bounds=...)` spelling (GS-U1).
- **(b) The real-data path and routing.** GS-U1 ("On your own data": one cross-fitted call, the
  default learner library and its cost, one `q_bounds` spelling), GS-U2 (benchmark and E-value
  reading, links to checks and plots), GS-U3 (the methods list the summary prints;
  `available_methods()`), GS-U4 (link `reading-output.md` instead of re-explaining tables), GS-U5,
  GS-P1 (the front door routes each other analysis family to its guide and example).
- **(c) Workflow coverage.** W-06 (a plotting step), W-07 (the support label in the report), W-08
  (refutation and per-check sensitivity calls), W-09 (other design roles: missing outcomes, strata,
  vector treatments, weights' meaning), W-10 (`study.summary()` before identify), W-11 (all target
  families), W-12 (the five designs), W-13 (other methods and when to switch), W-14 (learners, fold
  defaults and `planned_fits`), W-15 (accessors, the band default, `replayability`), W-16 (optional
  variable-importance aside), W-17 ("Where next"), W-18 (a short over-time and survival subsection:
  steps 3 to 7 are shared).

Parts (b) and (c) rewrite whole data-scientist pages, so each runs the reader review. Do (a) first;
it can merge on its own.
## How to work this row

- Source: the documentation review of 2026-11-25, run against cleverly-tmle main `d30703e` (0.2.8),
  one review thread per page group or notebook. The review files sit in the `reviews/` folder named
  below. Each finding has an id, the page and line, the evidence and a proposed fix.
- Re-check every finding against current main before editing: code has moved since `d30703e`, and a
  reviewer's "guess" is not a finding until it is confirmed.
- One PR per part unless the part says otherwise. Plan, review, implement, review, then merge on
  green CI (guide/process.md). Docs-only parts need no study.
- Follow cleverly-tmle `CLAUDE.md` "Documentation writing" and the documentation procedure:
  `python -m tests.prose`, judge each finding, `--update` the ledger, `nox -s docs`, and the reader
  review for a rewritten data-scientist page. Borrow refusal, interval, label and study facts from
  their owner pages by link (writing-for-readers.md, "Facts a reader page borrows").
- Describe methods generally, keep TMLE first, and write no "alpha" or "beta".
- A finding that turns out to need a code change goes to X124 (a message, docstring or record that
  misstates the code) or X123 (an option or call the public API does not reach), not into a docs PR.
