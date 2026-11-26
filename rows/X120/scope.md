# X120 Survival example notebooks, one notebook per part

One part per notebook, one thread and one PR each, with X108 (e) and (f) applied.

## Parts

- **(a) `longitudinal-survival`** (`reviews/ex-longitudinal-survival.md`, 18). Outline and stale
  statements (LS-P1 to P4, S1, S3 to S6); the headline on the supported route and the missing checks
  (LS-U1 to U3, U7); then, if the budget allows, a dynamic rule (LS-U4) and a cross-fitted fit
  (LS-U6). The `SparseInfluenceWarning` advice it prints (`bootstrap_interval='bca'`, not reachable
  from `TMLEMethod`) is X123.
- **(b) `discharge-to-readmission`** (`reviews/ex-discharge-to-readmission.md`, 16). The
  few-cluster sentence is wrong (team interval reported from 3 clusters, supported from 4); weight,
  overlap, balance, calibration and influence plots with printed values and the truncation curve
  (D2R-B, EC-20); restricted mean and risk ratio at day 90 (EC-30); a curve that cannot dip
  (EC-31); refutation on the main path; main path 3,136 words. Moved here from X119 (b) on 2026-11-26:
  the end-of-study SDR fit beside LTMLE (EC-47, `rows/X122/reviews/ex-coverage.md`), since
  `sequential-offers` dropped it as a repeat of LTMLE on that law; check first that SDR's reading
  differs on this law, under "Go deeper", or record why no page fits it. Optional comparisons (exact-time fit,
  survival DR-TMLE, survival C-TMLE: EC-33, EC-34) only if they teach a distinction; a learned
  two-decision rule (EC-42) needs the direct `LTMLE` class.
- **(c) `separable-effects`** (`reviews/ex-separable-effects.md`, 16). The headline table uses
  `result.contrast` (experimental) while the page prints "supported" (use the typed
  `RegimeContrast`, SE-S5); the identify summary lists five methods that refuse a separable plan
  (SE-S2, code side in X124; land it first); day-30 and day-60 curves, calibration checks, a
  cross-fitted fit; a covariate measured after baseline (EC-32).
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

**X124 handoff (2026-11-25):** cleverly-tmle #755 changed the separable records and `available_methods()` text; part (c) must re-execute `docs/examples/separable-effects.ipynb` so its stored outputs match (the identify cell now prints six conditions).
