# X6 part (e): reading of the E2 declared run

Run: `continuous-time-longitudinal` at cleverly-tmle `claude/x6-part-e2` 9a45ef35 (three cloud
shards per `runner-brief-e2-declared.md`, merged by shard 1's runner). Run log exit code 1.

## What passed

- All gated primary rows pass: every row of `performance-tests.csv` (48) and
  `mechanism-correct.csv` (16) reads passed. No exposed-row bias-only route was taken
  (`exposed-rows.csv` empty), so no owner entry is needed for X6-E2-rule-bias or
  X6-E2-day30-bias.
- Both gated calibration rows pass: `day_cf` coverage 0.9475, SE ratio 0.997; `cont_cf` (3,199
  fits) coverage 0.9534 [0.943, 0.962], SE ratio 1.027 [0.996, 1.060]. Both shrunk-SE controls
  fall below the band (0.848 and 0.873, upper 0.877 and 0.901 against 0.93).
- Every performance row of the failure accounting passes with worst-case imputation (rate
  0.0003 against the bound 0.01).

## The red

One fit of 3,200 was lost: `cont_cf` replicate 936, `ValueError: This solver needs samples of
at least 2 classes`. The study's hook accounting (`account_failures`, decision Q1 via
`evidence_failures.audits`) counts any lost fit as a failing row of the calibration rule and of
the shrunk-SE control, so those two hook legs read red ("worst case fails"). That red is the
whole verdict.

Two facts about it:

1. **Worst-case imputation passes.** Adding replicate 936 back with any of {estimate at min,
   mean, max} x {SE at min, max}: calibration coverage 0.9531 to 0.9534, SE ratio 1.0255 to
   1.0276, interval at most [0.9937, 1.0618]; shrunk control SE ratio upper at most 0.9025 (band
   0.93). Every reading keeps its verdict. Script: scratch `wc_shrunk.py`.
2. **The hook miscounts.** `account_failures` counts expanded rows of the lost replicate (18)
   rather than lost fits (1). It is red either way under Q1; fix the count at registration
   (artefact-only recompute, no refit).

## Cause: a small engine defect

Reproduced locally at 9a45ef35. The failure is in the default continuation learner's inner
cross-validation (`_DefaultContinuation.fit` -> `_SoftLogistic.fit`): the whole training set
holds events, so `ContinuationModel.fit`'s single-label guard passes, but one inner training
fold holds none, and scikit-learn refuses the single-class fit.

Fix (`claude/x6-part-e2` b5c25bec; replicate 936 now fits): `_SoftLogistic` predicts the label when
every positive weight carries one label, as the outer guard already does. It acts only where
the old code raised, so every fit that completed is unchanged bit for bit. Witness test
`test_continuation_inner_fold_without_events_predicts_the_constant` fails without the fix.

## Options (Eric's call)

- **A (recommended): accept by exception.** Ledger entry in `red_cells.ACCEPTED_BY_EXCEPTION`
  for the two accounting rows, no owner (accepted as valid), citing Eric's words, the
  worst-case imputation, the defect and its fix. Engine fix ships in the same PR. Record
  registers as run.
- **B: rerun.** Fix, then the full declared run again (~160 cloud CPU-h, 13-18 h on three
  shards). A clean record with no exception; nothing else about the run is expected to change.
