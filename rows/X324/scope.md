# X324 Measure the longitudinal placebo test on hazard LTMLE and held-treatment fits

A feature row, opened on 2026-12-23 when X320 closed. It waits for the audit rows (Eric, 2026-12-23). No plan exists.

## Why

X320 (cleverly-tmle PR 1285) limits a placebo verdict to the kind of fit its study measured. The longitudinal study,
`refuter-calibration-longitudinal`, ran no cell on two common kinds of fit:

- an `LTMLE` with `survival_model="hazard"`;
- a fit with one starting treatment held over every visit, under any longitudinal method.

These fits now print the placebo `t` as descriptive, with `passed=None`. The Markov placebo's null holds on them. What nobody
measured is the test's size at 0.05 and its power against a defect.

## What the study covers

New placebo size and power cells, on the pattern of the study's cells L1 (iterated-mean `LTMLE`) and S1 (`SDR`):

1. a hazard `LTMLE` with two treatment decisions;
2. a hazard `LTMLE` with one held treatment, the fit that a `TimeToEvent` design makes;
3. an iterated-mean `LTMLE` with one held treatment;
4. an end-of-study fit with one held treatment, for the methods that the plan selects.

The plan settles the targeting scheme (`iterative` or `one_step`), the number of visits, the time that the contrast reads, and
the laws. A verdict row covers only what its passing cells ran, so choose the values that users meet by default.

## First step

- Read the study module `tests/studies/refuter_calibration_longitudinal.py` and its evidence page. Reuse its driver, trial counts
  and pass limits (200 size trials with at most 17 rejections, 50 power trials with at least 38 detections), or give a reason to
  change them.
- Check that its power defect, stale rows in the Markov placebo, still has power when one treatment is held.
- Time one trial of each cell. A trial needs 20 refits.

## Acceptance criteria

- Each verdict row restricts every axis that `check_scope_containment` requires, and has a passing size cell and a passing power
  cell. A red cell keeps its kind of fit descriptive.
- The existing 13 rows and their artifacts do not change.
- The tests in `tests/unit/test_longitudinal_verdict_scope.py` that hold these fits to no verdict change only for the kinds that
  passed.
- The study page, `validation-methods.md` and `docs/user-guide/refutation.md` name the new coverage.

## Out of scope

- Weighted fits and the policies of the point and band rows (X322).
- The subset test, which is descriptive on every longitudinal fit.
- The E-value limit, which has its own study.
