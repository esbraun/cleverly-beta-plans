# X113 User guide: conditional effects and trials with external data

Pages: `docs/user-guide/conditional-effects.md`, `trial-with-external-data.md`. Review:
`reviews/ug-effects.md` (19 findings, groups G-CE-labels to G-TR-options-example).

## Parts

- **(a) Conditional-effects status claims.** CE-S1 (strata, repeats, in-sample missing treatment
  and in-sample bootstrap read supported; strata must be adjustment covariates), CE-S2 (no status
  line in `fit.summary()`; read `to_frame()["support"]`), CE-S3 (the targeting-curve band is
  withheld when any fraction has no interval; `grid=`), CE-S4 (the continuous or vector treatment
  refusal and its way out).
- **(b) Conditional-effects surface.** CE-U1 (`curve.plot()`), CE-U2 (`interactions`,
  `UserBasis`, `Constant`), CE-U3 (links to the tutorial, treatment rules and the EP learned rule),
  CE-U4 (EP `final_learner=` and the supported fixed-size `model=` case), CE-U5 (diagnostics
  extras and the truncation advice). The worked tutorial CE-P1 is X122 (b).
- **(c) Trial page accuracy.** TR-S1 (few-valued covariates and the support screen), TR-S2 (repeats,
  weights, clusters and other refusals), TR-S3 (source the learner-misfit claim to the outside
  report and the study), TR-S4 (t interval with a df column), TR-S5 (required `population=`,
  `trial=`, `missingness_learner`, the external-treated warning), TR-S6 (all checks and `assess()`).
- **(d) Trial options in use.** TR-U1 (read the selected terms through `nuisance_models()`), TR-U2
  (known randomization probability: state the limit; the capability question goes to X123), TR-P1
  (run each option against the known truth, in the guide or the notebook's Go deeper; coordinate
  with X121's trial-with-external-data part so the run lives in one place).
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
