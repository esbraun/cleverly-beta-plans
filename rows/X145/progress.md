# X145 progress

## Current state

- State: scale harness built (`external-review/library-audit-2026-12-06/harness/`), wrapper
  check clean on 16 compositions, pilot running (R1 point TMLE). Fuzzer, support cross-check and
  the TMLE vs one-step ladder are next, in a second plans PR.
- Branches: `claude/project-thread-mhrviu` (plans).
- Open PRs: none yet.
- Running jobs: pilot R1 cell in the X145 cloud session (scratch below); rerun with
  `python -m harness ladder --route point_tmle --data '{"family":"point","outcome":"binary"}'
  --groups R1 --extra '{"repeats":1}' --out <scratch>` if lost.
- Scratch: `/tmp/claude-0/-home-user/8fc1e143-9331-501e-a465-14f2780e7933/scratchpad/pilot`
  and `.../scratchpad/cells` in the X145 cloud session.
- Open decisions: none.
- Next step: record the pilot below, open the harness plans PR, tell the coordinator; then the
  fuzzer.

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
