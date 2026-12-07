# X145 progress

## Current state

- State: all X145 tools merged (plans #1387, #1389) except the fuzzer hardening on this branch
  (one process per case, memory cap, MemoryError skip, mediation frame columns). Full fuzz run
  done on cleverly main 7fec4e78 (n = 600, L0, 17 cases, 7,213 records); cross-check run over it.
  Observations routed to the coordinator for the owning rows (below).
- Branches: `claude/project-thread-mhrviu` (plans).
- Open PRs: the fuzzer hardening PR (this branch).
- Running jobs: none.
- Open decisions: none.
- Next step: merge the hardening PR; X145 then closes (rows read the tools; scale cells run
  under each row's brief).

## Observations for other rows (not findings: X145 judges nothing)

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

### Full fuzz run, 12-06 (n = 600, L0, main 7fec4e78; X145 judges nothing)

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

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: harness built (data with truths, L0/L1/oracle, instrumentation, cell runner,
  ladders, HOWTO); wrapper check 0 mismatches on 16 compositions, with two mutation controls
  that it catches; R0 pilot point TMLE 100k x 100: warm wall 6.5 s, overhead 5.7 s, peak 1.16 GB.
- 12-06: scale harness review 1 (NOT READY) fixed: continuous-outcome oracle undoes the library's
  rescaling; exponent fits by exact group with local slopes; per-group budgets (5 h for R1, R2,
  threads, default) and `warm_limit_s`; worker saves after every stage; load and thread
  environment recorded; `rejected` and `killed` statuses; spec-hash resume; buffered learner log;
  wrappers keep exact-class nuisance readings.
- 12-06: review 2 of the ladder, fuzzer and cross-check: ladder READY in scope (margin, amplitude
  and resume fixes applied); fuzzer and cross-check NOT READY, marked so in HOWTO.
- 12-06: harness merged (plans #1387). Fuzzer and cross-check review-2 fixes on the branch:
  learner drops and one retry when a refusal blames the learner set, `BaseException` timeout,
  the library's support classification recorded per fit, new listings (available but refused,
  non-finite estimates, classifier failures, methods never fitted, refusal table), wider grid
  (CATE, optimal-rule contrast, dose curve, CDE, trial ATE, case-control; bootstrap, linear
  fluctuation, repeated splits, two jobs). Small run: in-sample case-control TMLE classifies
  `supported` on T-case-control.design-i while its estimates read experimental (for X182).
- 12-06: re-review: fuzzer READY, cross-check NOT READY on one join bug (it read the inner
  engine's classification of a case-control fit, not the outer one that sets the label). Fixed:
  outermost entry point, retry only on the library's exact misuse texts, first-attempt
  listings, SE check through `supplies_inference`, missing `--fuzz` raises, fits with no
  classification listed, tolerant line parsing, `plot` absent recorded as absent.
- 12-06: full fuzz run. The first attempt was OOM-killed in `riesz_tmle` on the longitudinal case,
  and a resumed run segfaulted after repeated MemoryErrors; the fuzzer now runs each case in
  its own process with an address-space cap and records a dead case process. Observations above.
