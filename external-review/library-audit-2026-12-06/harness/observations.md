# X145 observations for other audit rows

Moved from `rows/X145/progress.md` when X145 closed (2026-12-07). Not findings: X145 judges nothing; the owning rows confirm and file them. Rows that start later (X153, X155, X156, X157, X158, X162, X166) read this file.


Seen while building the compositions on cleverly-tmle main 7fec4e78. The owning rows confirm
and file them.

- Longitudinal (`LongitudinalTreatment`) and discrete survival (`TimeToEvent`) fits fail with a
  raw pandas `ValueError: Cannot cast str dtype to float64` (from
  `cleverly/utils/frames.py:183` `column_array`) when a baseline covariate is a pandas
  `category` of strings; point routes one-hot encode the same column. Plan C3 lists categorical
  columns. The harness uses `categorical="codes"` for those routes meanwhile.
- `LTMLE` (the default longitudinal method, `cross_fit=False`) with a classifier as
  `outcome_learner` on a binary outcome fails inside scikit-learn (`Unknown label type:
  continuous`, `learners/_fitting.py:554`): the iterated regressions have fractional targets.
  Raw exception, no refusal naming the fix (a regressor, or a quasi-binomial learner).
- `ModifiedTreatmentPolicyEffect([Shift(0.5, cap=None)])` on a continuous point treatment
  returns a result with no estimates (`to_frame()` empty, `estimates == {}`), and its
  `summary()` raises `IndexError` (`_summary/_estimates.py:245`). A one-policy effect with no
  reference should refuse or contrast against the natural course.

## Full fuzz run, 12-06 (n = 600, L0, main 7fec4e78; X145 judges nothing)

Totals: 7,200 attempted fits: 856 fit, 6,236 refused, 95 crashed, 1 timeout, 12 skipped after
a MemoryError. Rerun with `python -m harness fuzz --out <scratch>` for the lines.

- X153: C-TMLE with RR, OR or a counterfactual mean raises a raw `ValueError`
  (`ctmle.py:4375`, `selection_estimand='ate' is not among the requested estimands`) in both
  `planned_fits` and `estimate` (93 attempts; already X147-F2).
- X155: `riesz_tmle` never fits anywhere in the grid. At p = 10 the default dictionary has
  327,681 columns (1.3M for a dose), refused cleanly at fit time, but `planned_fits` does not
  refuse (114 plan/fit disagreements). On the longitudinal design it does not reach that guard:
  `bases.py:1271 terms` enumerates the dictionary and raises `MemoryError` (13.5 GB RSS before
  the OOM killer ended the first run).
- X157 and X156: `IncrementalEffect([Incremental(2.0)])` on a point design and
  `ModifiedTreatmentPolicyEffect` with one shift return results with no estimates; `summary()`
  raises `IndexError` (`_summary/_estimates.py:245`) and `plot()` `ValueError`
  (`plotting/_core.py:364`), 14 each. A shift on a binary treatment refuses only after learner
  work (7), with `planned_fits` not refusing.
- X158: `DoseResponseCurve` with TMLE returns a result with no estimates in `to_frame()` and
  writes no support classification record (5 option sets).
- X150: a cross-fitted continuous outcome refuses for a missing `q_bounds` while
  `available_methods()` says available (28); same for mediation (X162, 5).
- X149 or X150: `simultaneous=True` with `repeats=2` refuses only after learner work (7).
- X162: mediation `to_frame()` names its columns `name`, `estimate`, `std_error` where point
  results use `estimand`, `psi`, `std_err` (also X148); interventional mediation reads
  `supported` with no support classification record behind it.
- X163 and X168: string categorical covariates crash longitudinal and survival study
  construction (`frames.py:183`; already X163-F1).
- X182: 44 in-sample fits classify onto a registered row (T01, T06, T08, T25, D07, D10,
  T-case-control.design-i) while every estimate reads experimental (L0 reads adaptive, so
  likely the in-sample downgrade, but the record lists no condition). 12 fits have no
  classification record (dose curve, atmle, mediation).
- X166: `ipw` and `parametric_gformula` never fit in the grid (each refuses the harness's
  extra learners: `outcome_learner=` and `pseudo_learner=` have nothing to fit).
- X153: C-TMLE with `n_bootstrap=20` on the three-arm design passed 120 s at n = 600.

## Pilot (noise and CatBoost cost)

Point TMLE, ATE, binary outcome, default cross-fitting (10 folds, 20 learner fits), n = 100,000,
p = 100 (355 encoded columns), cleverly main 7fec4e78, cloud session (4 cores, 15 GB):

| cell | wall s | learner s | overhead s | peak GB | peak above data, designs | fits / planned |
| --- | --- | --- | --- | --- | --- | --- |
| R0 (L0), 3 warm | 6.5 (IQR 0.05) | 0.9 | 5.7 (IQR 0.03) | 1.16 | 3.3 | 20 / 20 |
| R1 (L1), cold | 142.7 | 137.1 | 5.6 | 1.51 | 4.2 | 20 / 20 |
| R1 (L1), 1 warm | 163.9 | 158.2 | 5.6 | 1.52 | 4.3 | 20 / 20 |

- Noise: warm R0 repeats spread about 1% (IQR 0.05 s of 6.5 s); three repeats are enough for
  overhead figures. The R1 warm fit ran 15% slower than its cold fit because other work shared
  the 4 cores: run R1 verdict cells with nothing else on the machine.
- CatBoost cost: about 7 to 8 s per fit (500 iterations, depth 6, 4 threads) on 90,000 rows x
  356 columns, so an R1 cell costs about 8 s x (learner fits) per repeat; a 20-fit route takes
  about 11 minutes for cold plus 3 warm. Routes with hundreds of fits (longitudinal, C-TMLE,
  refutations) pass an hour and go to runners.
- Library overhead is the same with L0 and L1 (5.6 to 5.7 s), as the design intends.

