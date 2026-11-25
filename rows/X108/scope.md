# X108 Example notebooks: shared upkeep, word budget and freshness guards

What every example notebook shares, done once so the per-notebook rows (X118 to X121) do not each
invent an answer. Evidence: the 22 notebook reviews in `rows/X118` to `rows/X121` `reviews/`, and
`rows/X122/reviews/ex-coverage.md`.

## Parts

- **(a) Re-execute all 22 notebooks on current main.** Every notebook prints an old version
  (0.2.3 to 0.2.6). Stored outputs have drifted where a library commit changed them (point-treatment
  setup, sensitivity and odds-bound cells after `6fb0dd9`: PT-S1; the plots exact-curve output:
  PL-S1/S2). Notebooks stamped before 0.2.7 narrate a symmetric Wald interval where the fit now
  reports the skew-widened t or MOVER interval (TW-S1, RP-3, GS-S1 pattern): fix the sentence that
  names the interval in each, and explain the interval note once per page by link to
  `results-assessment.md`. Run `execute_notebook.py --check`, the slow refit cells, and the
  callbacks. This part changes no analysis.
- **(b) Install line.** `cleverly[plot]` omits pandas in 11 notebooks (MP-S1): use the extra that
  runs the page.
- **(c) Index and contributor tables.** EC-01 (examples index has no row for `conditional-effects`
  and `plots`), EC-02 (story counts), EC-03 (the "Worked examples by method family" table misses
  seven matrix rows).
- **(d) Freshness guards.** No CI job re-executes notebooks, so stored outputs drift silently
  (PT-S1); the narration check matches any stored number, so a quoted 0.090 passes against a
  printed 0.088 (PL-S3). Add a cheap fast-tier check that re-runs the non-refit cells and compares
  stored text (or a per-cell narration check), within the 1.5-hour CI limit, and a release-checklist
  line (TW-P3).
- **(e) Main-path word budget.** 16 of 22 notebooks exceed the 2,000-word main path (2,600 for four
  pages). Eric decided on 2026-11-25: keep the limit, trim each main path under it, and put new
  checks and analyses after the "Go deeper" heading. Record the decision in `writing-for-readers.md` and `example-notebooks.md`,
  and make the gate run in the fast tier if it does not.
- **(f) Shared "check the fit" block for longitudinal pages.** Balance over time, the weight and
  overlap figures, the weight-cap curve and the influence rows, one template used by
  `weekly-outcomes`, `sequential-offers`, `sequential-pricing`, `longitudinal-survival` and
  `discharge-to-readmission` (WO group 1). Add rows for the parametric g-formula and structural
  nested mean fits to the sensitivity table (MBT-15) and a controlled-direct-effect row (EPI group 5).
- **(g) Shared wording.** Pages that say a comparator is pending after it ran (randomized-pilot
  `drtmle`: TR-EV-04) or that copy a refusal's reason (WO-S2): one grep across all notebooks once
  X124 settles the records.

Part (a) and (b) come first and can be one PR; (e) must land before any X118 to X121 part adds
main-path text.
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
