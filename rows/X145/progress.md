# X145 progress

## Current state

- State: scale harness, wrapper check and the one-step ladder (scope: binary ATE, in-sample)
  merged (plans #1387, 12-06); coordinator told. Review-2 fixes to the fuzzer and cross-check
  and re-review fixes committed on the branch; follow-up plans PR open; full fuzz run running.
- Branches: `claude/project-thread-mhrviu` (plans), restarted from main after #1387.
- Open PRs: the fuzzer and cross-check follow-up (this branch).
- Running jobs: full fuzz run in the X145 cloud session into `$S/fuzz2` (log `$S/fuzz2.log`);
  if lost, rerun `python -m harness fuzz --out <scratch> --timeout 120` (resumes by case).
- Scratch: `$S` = `/tmp/claude-0/-home-user/8fc1e143-9331-501e-a465-14f2780e7933/scratchpad`
  in the X145 cloud session.
- Open decisions: none.
- Next step: fix re-review findings, open and merge the follow-up plans PR, run the cross-check
  with `--fuzz`, send the fuzz listing to the coordinator for the owning rows, delete scratch.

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
