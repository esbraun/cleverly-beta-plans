# X112 User guide: analyses over time and survival

Pages: `docs/user-guide/longitudinal.md`, `survival.md`. Review: `reviews/ug-time.md` (17 findings,
groups A to G).

## Parts

- **(a) False or misleading sentences.** S-1 (refutation, truncation curve and simulated
  confounding do run on continuous-time fits), S-2 (the study route draws a simultaneous band on a
  continuous-time fit), S-3 (`eliminate=` is refused by C-TMLE and DR-TMLE), L-1.
- **(b) Continuous-time survival surface.** S-4 (`curve`, `contrast`, `to_frame`, `plot` measures,
  the survival-view refusal), S-5 (curve, restricted-mean and refute examples), X-3 (one table of
  the label rules), plus UG-P4 from `rows/X109/reviews/ug-inventory.md`: choosing hazard learners
  (`CoxHazard`, `StratifiedNelsonAalen`, `select_hazard`, the Cox separation warning). The
  study-route reach of `hazard_library=` is X123.
- **(c) Dose shifts over time.** L-2: declaring a continuous node, the cap, the two ratio routes and
  where the evidence sits, the `q_bounds` rule, `variance="policy_weighted"` refusals, vector
  nodes, tuned caps, `RiskRatioTilt`; link the six MTP studies and `sequential-pricing`. Wait for
  the Fix-9 PR (it changes the MTP ratio default and reading) and write against its merged state.
- **(d) Working-model summaries over time.** L-3: MSM projection of a risk curve or longitudinal
  mean, its coefficients and refusals, on both pages.
- **(e) Other estimators of a risk curve.** S-6: SDR, sequential g-computation and IPW, the
  parametric g-formula and IPSI on survival and competing-risk outcomes, with what each refuses.
- **(f) Clustered, weighted and known-mechanism designs over time.** L-4 (clusters, floors,
  `cluster_variance="jackknife"`, weights), L-5 (known node mechanisms, with the study), L-8
  (`LearnedRegimen` example and its refusals). X54's PR D may move floors: re-read before writing.
- **(g) Plots, diagnostics and links.** S-7, L-6 (balance over time, refute cost controls), L-7
  (curve, repeats, bootstrap, influence plots), X-1 (link the existing tutorials).

X-2's continuous-time tutorial is X122 (a).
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
