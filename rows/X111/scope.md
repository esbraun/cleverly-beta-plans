# X111 User guide: designs and estimands

Pages: `docs/user-guide/data-design.md`, `estimands.md`. Review: `rows/X111/reviews/ug-analysis.md`
(groups G3, G4, G5; ids UG-08 to UG-12, UG-17 to UG-19, UG-22).

## Parts

- **(a) Design page.** UG-08 (fold evaluation with strata now runs and reads supported; fold
  targeting still refuses), UG-09 (`fold_evaluation`, not `cv_evaluation`, on reader pages), UG-17
  (`PointTreatment` fields not on the page: `treatment_adjustment`, `outcome_family`,
  `weights_estimated`, a vector or continuous treatment with `treatment_support`/`dose_atoms`, and
  the C-TMLE missing-treatment route).
- **(b) Estimands page.** UG-10 (dose-response labels, and that the study API is not wired: X123
  may change that), UG-11 (unsourced "25 times as long"), UG-12 (`Randomizer`, dose `Support`,
  policy and incremental means, `ModelSpec(ratio=...)`), UG-18 (controlled direct effect example),
  UG-19 (MSM example; dose-response assessment). Also the observation that the learned-rule
  stacked report is "supported" here while `study.py:2591` says experimental (send the code side to
  X124).
- **(c) Links to the tutorials.** UG-22 for all four analysis pages and X110's pages, after X110 and
  parts (a) and (b) settle the sections. Consider the link-check the review proposes.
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
