# Withhold two-node placebo verdicts from hazard LTMLE fits

Fix row, found by the second plan review of X276 on 2026-12-23 at cleverly-tmle `8777b639`
(`rows/X276/plan-review-2.md`, new finding 1).

## Evidence

`refute(tests=("placebo",), n_replicates=20)` on a two-visit survival panel, n = 2,000, five folds, GLM
learners: a hazard `LTMLE` fit of one held baseline treatment reads rung `L2` and `passed=True`. The
cell behind it, `L1` of the longitudinal refuter calibration study
(`tests/studies/refuter_calibration_longitudinal.py:512`), fitted the iterated-mean `LTMLE` with a
treatment at each of two nodes. `fit_configuration` (`validation/_interpretation.py:578`) names the method
by class only, so the scope at about line 1433 cannot tell the two apart. `path_method` (line 812) does
separate them. No statement is made about the refuter's real error rate on hazard fits.

## First step

Reproduce the verdict, then compare every scope with `methods={"LTMLE"}` against the survival model and the
treatment nodes its study fitted.

## Acceptance criteria

- A verdict is given only for the survival model and treatment design its cell measured. Other fits
  keep their numbers, with `passed=None` and the unmet condition named.
- Measured controls keep their verdicts: the iterated-mean two-node placebo, and the hazard E-value limit
  near line 2420.
- Check the other refuters and rules that read `fit_configuration`. Coordinate with X264.
