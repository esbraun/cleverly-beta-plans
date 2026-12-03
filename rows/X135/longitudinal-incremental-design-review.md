# X135 (3): design review of the `npcausal` comparator run of `longitudinal-incremental`

Reviewer: Opus, medium effort, 2026-12-03. Reviewed: design note
`rows/X135/longitudinal-incremental-design.md`; cleverly-tmle `claude/project-thread-nybilo` @
bcd8598d (diff from f5d8def76), with the unchanged runner, adapter, harness and the X59
reference-only machinery. R is not installed here, so nothing on the R side ran. The Python-side
probes listed below did run.

## Probes run for this review

- **Exact `moved_folds` probe.** The note's probe used "a different partition". This one used the roll
  itself: `random_partition` was patched to return `np.roll(assignment, 1)`, and the probe also ran
  `swapped_history`. It covered replicates 1 and 2 of both scenarios, at n = 96,000
  (scratch script `probe_roll.py`).

  | scenario, rep | tilted `estimate` moves (x0.5, x2; the contrasts equal these) | natural course | largest SE move |
  | --- | --- | --- | --- |
  | folds_2 r1 | 3.25e-5, 1.32e-4 | 4e-15 | 9.9e-7 |
  | folds_2 r2 | 9.48e-5, 7.70e-5 | 2e-15 | 2.5e-7 |
  | folds_5 r1 | 5.24e-5, 8.08e-5 | 2e-15 | 4.2e-7 |
  | folds_5 r2 | 3.78e-5, 3.00e-5 | 2e-15 | 4.5e-7 |

  `swapped_history` moved every tilted estimate by 0.080 to 0.094. The roll changes the fold of
  49.9% of rows at 2 folds and 80.0% at 5 folds.
- **Fold source.** In each fit, `IPSI` calls `random_partition(96000, k, seed=0)` exactly once,
  without clusters (`longitudinal_incremental_common.py:239`, `"random_state": 0`). Replicates 0
  and 1 get identical assignments. The partition does not depend on the data, so it is the same
  for every replicate.
- **Python worker cost.** One `reference_sample` takes 7.2 s at 2 folds. A probe process doing
  three fits had a peak RSS of 836 MB at 2 folds (7.0 s per fit) and 1,000 MB at 5 folds (17.7 to
  18.2 s per fit). No warnings were emitted. Input dtypes are `fold` int8, `W..A3` float64
  (written as `0.0`/`1.0`), `Y` float64 and `design__mutation` int8.

## (a) Will the driver run it end to end? Checked and fine

- **Columns.** The archive holds `scenario, replicate, row` (from `_reference_input`) plus `fold,
  W, A1, L2, A2, L3, A3, Y, design__mutation`. `run_study.R` reads `replicate`, `row`, `scenario`
  and `fold` (`fit_scenario`), and `ipsi_long` reads `W, A1..A3, L2, L3, Y`. Nothing is missing.
  `design__mutation` is unused on the R side, but it puts the mutation into the archive bytes and
  the cache key.
- **int8.** pandas writes int8 as `0`, `1`, ... . `frame$fold + 1L` works on the integer that
  fread returns. The float nodes come back as doubles, and `cell_keys` gives the same strings as
  for integers because `as.character(1) == "1"`.
- **One scenario per archive.** `split(frame, frame$scenario)` gives one piece. The checkpoint leaf
  is `run_study__reference-results__<scenario>` (`regenerate.py:808`), so the `r%09d` group ids of
  the two scenarios do not collide. `expected` counts the truth file's replicates, which is 1,000
  per scenario file. A smoke prefix of 2 or 3 reads in one chunk and carries the last replicate,
  which works.
- **Truth rows.** `reference_sample` returns all five `ESTIMANDS`. `parse_estimand` handles both
  `ey_regimen[...]` and `ate_regimen[A vs B]`. The truth file is per scenario.
- **Mutation plumbing.** `reference_environment` reads `CLEVERLY_X19_MUTATION` in the driver. The
  spawned input workers inherit it, and it enters the run key and the input stamp, so a mutated
  smoke can never reuse unmutated inputs.

Nothing here blocks the run. The findings below are about cost, memory and declarations.

## Findings

### 1. Major: `run_study.R` hard-codes its read chunk, so the calibration and the worker plan misread memory

Evidence:
- `npcausal_longitudinal_incremental/run_study.R:89` sets `chunk_lines = 3072000L`. The comment
  at :87-88 sizes this as 16 two-scenario replicates. With one scenario per archive, a read now
  holds 32 replicates, of which 31 are fitted and 1 is carried.
- The driver passes `CLEVERLY_R_CHUNK_LINES` twice. The calibration gets 2 x 96,000 lines
  (`regenerate.py:677`) and the run gets the planned chunk (`:720`, `:2010`). This runner reads
  neither.
- `stream_plan` (`regenerate.py:772-791`) assumes the calibration read held
  `CALIBRATION_REPLICATES = 2` replicates, and scales the measured `parent_private_mb` by
  `(c + 1) / 2`.

Consequences:
- The calibration measures a 32-replicate parent: about 3M text lines, the fread frame and 31
  split groups, all still live while the workers fork. The plan then scales that parent up a
  second time, so `CLEVERLY_R_WORKER_MB` is inflated and the run gets fewer workers.
- Every forked worker carries the 32-replicate parent heap in addition to its own `ipsi` fit,
  which is unmeasured at n = 96,000 since the bootstrap fix.
- The smoke at prefix 2 or 3 calibrates on a 2- or 3-replicate parent. Its memory reading, and
  the note's `docker stats` peak, will not represent the full run.

Results are unaffected, and the kill-and-halve retry (`regenerate.py:885-893`) prevents a hard
failure. The cost is wall time. With an `ipsi` fit of 1 to 2 GB, the plan can land at 2 to 4
workers instead of about 8 to 14, which turns 4 to 8 h into 12 to 30 h (see 2).

Fix:
- Have `run_study.R` read the chunk from the environment, as `long_horizon_lmtp_adapter.R:262`
  does:
  `as.integer(study_env("CLEVERLY_R_CHUNK_LINES", "3072000"))`, refusing a non-positive value.
- Correct the stale comments at :81 and :87-88.
- Update the pending `comparator` block's runner digest in the manifest, and state in the
  `provenance-revisions.md` entry that the runner changed before any run.
- The calibration then measures what the run holds. Read the plan from the smoke log lines
  `calibration: ...` and `fitting N samples on W cores`; `docker stats` is not needed.

### 2. Major: the budget undercounts, and the 24 h cap cannot be enforced for this study

Evidence:
- **R cost.** The note's 85 s per call is `timing.csv`'s `npcausal,all` = 1,018.8 s divided by
  12. That total timed one Rscript over 14 calls: per replicate, 2 primary calls and 2 two-node
  Ax calls, plus 2 forced calls at n = 120 (`gates.py:52`, `:88-113`). It also includes the
  `read.csv` of the archive. It gives no per-scenario cost, and it is serial, with no contention
  from 14 concurrent workers. `ipsi(fit = "sl")` trains on about (k - 1) n rows across the
  splits, so `ipsi_folds_5` should cost well over `ipsi_folds_2`. Python shows the same ratio:
  7 s against 18 s.
- **Python cost.** The 2,000 Python refits (about 6.7 CPU-h by the timings above) run locally, in
  the same `--reference-only` command (`_reference_only_phase` → `write_reference_inputs`). They
  do not run in the cloud.
- **Total.** Local cost is about 7 + 47 x (1.2 to 1.5 contention) = 63 to 78 CPU-h, against the
  80 CPU-h stop rule.
- **No cap.** The driver's only cap is `--reference-deadline`, and it refuses this study:
  `reference_costs` needs an `x59_smoke.STUDIES` entry (`regenerate.py:1849-1851`). So "under
  Eric's 24 h laptop cap" is enforced by nothing. A run that hits 80 CPU-h or 24 h stops partway
  through the second scenario.

Fix:
- Have the plain smoke report seconds per replicate for each scenario (from `completed i/n`
  timestamps or the leaf logs) and the planned worker count.
- Declare a rule now, in the note and the brief, that reads timing only. Prediction =
  `(Python CPU-h) + sum over scenarios of 1,000 x s_scenario x 1.3 / 3600`, with wall = R CPU-h /
  planned workers. If the prediction exceeds 75 CPU-h, or the wall exceeds 20 h, stage 2 does not
  start. The row thread then either fixes finding 1 or reduces cost (finding 4), or declares a
  smaller `reference_replicates` together with its margins pass probability (see Q2).
- The brief must not pass `--reference-deadline`. It should order the cheaper scenario first.

### 3. Major: the reading of a G1 maximum between `PAIRING_GATE` and the G1 tolerance is undeclared

Evidence:
- G1 is fixed at 1e-6 (`parity.py:54`).
- The record's own claim is `PAIRING_GATE = 1e-10` (`canonical_longitudinal_incremental.py`
  `PAIRING_GATE`). The gates read at most 6.7e-15 on estimates and 7e-16 on SEs.
- The note says the registration "compares" each parity maximum with 1e-10, but not what follows
  from a maximum in (1e-10, 1e-6]. G1 passes there. The red-cell route (docstring :61-66) only
  covers red rows. A post-hoc call on a 1e-8 difference would be a reading chosen after seeing
  the result.

Fix: before the run, add one sentence to the docstring's comparator paragraph and to the note.
For example: "A G1 maximum above `PAIRING_GATE` on any cell (estimate or SE) is a red paired row:
it blocks registration and gets a diagnosis, although G1 passes." The registration test can then
assert `parity.csv`'s `max_abs_difference <= PAIRING_GATE` mechanically.

### 4. Minor: the 2,000 subject refits only recover a constant

Evidence: the assignment is `random_partition(96000, k, seed=0)`, identical for every replicate
(see Probes). `reference_sample` refits anyway (`canonical_longitudinal_incremental.py:324`).
`_archive_columns` adds two more serial refits in the parent (`regenerate.py:1403`). The refits
cost about 6.7 CPU-h, about 30 min of wall at 14 jobs, and about 0.85 to 1.0 GB per spawned
worker on the laptop host.

Fix:
- Take the folds from a cached `random_partition(n, FOLDS[scenario], seed=0).assignment`, or cache
  one replicate-0 refit per process with `functools.lru_cache` keyed on `(scenario, n)`.
- In `test_the_refit_behind_the_folds_is_the_committed_fit`, which already fits replicate 0,
  assert `result.folds.assignment == random_partition(PRIMARY_N, 2, seed=0).assignment`. That ties
  the shortcut to the committed fit at no added cost.
- This is optional. The refit is correct, only slow.

### 5. Minor: state the mutation readings on what actually moves, with the exact-roll numbers

Evidence:
- **Exact-roll numbers.** In the probe table, every tilted `estimate` row moves by 3.0e-5 to
  1.3e-4. The largest move per scenario-replicate is at least 3.8e-5, which is 3.8 times the
  10τ = 1e-5 reading (`parity.py:70`, `mutation_detected`). The natural course moves by about
  2e-15, as the note says.
- **SE rows.** SE moves are at most 9.9e-7, which is always under 10τ. Under `moved_folds`, some
  SE G1 rows may pass and others may fail just over 1e-6. Neither result means anything.
- **Docstring.** The docstring (:55-59) quotes the note's partition probe, not the roll.

Fix:
- Restate the reading as: "some `estimate` row of each scenario moves by at least 1e-5 on the
  smoke prefix; SE rows are not read".
- Replace the probe figures with the exact-roll range (3e-5 to 1.3e-4 across replicates 0 to 2).
- `swapped_history` is fine as declared, at 0.080 to 0.094 against 1e-5.

### 6. Nit: the `reference_sample` docstring cites the wrong test

Evidence: `canonical_longitudinal_incremental.py:320-321` cites
`tests/unit/test_longitudinal_incremental_design.py`. The refit check is in
`tests/unit/test_longitudinal_incremental_reference.py`.

Fix: point the citation at `test_longitudinal_incremental_reference.py`.

### 7. Nit: binary nodes are written as `0.0`/`1.0`

Evidence: `reference_columns` (:304-314) keeps `W..A3` as float64. The old `paired_sample` cast
them to int8. The output is the same in R, but the archive grows by about 12 bytes per row.

Fix: cast `SAMPLE_COLUMNS[:-1]` to int8, as `paired_sample` does.

## (d) The note's open questions

1. **Is `moved_folds` strong enough at 1e-5?** Yes. Across five scenario-replicates (replicate 0
   from the note, plus the four probed here), the smallest per-scenario maximum is 3.8e-5 and the
   smallest per-row tilted move is 3.0e-5. A smoke prefix of at least 2 per scenario reads the
   largest of at least 4 tilted rows per scenario. Read it on estimates only (finding 5).
2. **Pair all 1,000, or a prefix?** Pair all 1,000. The record sizes the paired rows' `Margins()`
   bias rule for 1,000 replications at n = 96,000 (docstring "Size"), and the `npcausal` rows
   duplicate the subject's to 1e-12. At 1,000 the comparator's verdicts are the subject's
   verdicts. A prefix such as 500 has a wider 99% interval and a pass probability nobody has
   computed. It could turn a paired row red on sample size alone, which the red route sends to
   merge-blocking diagnosis. G1 also claims each published replicate, and it sees a rare
   fallback-cell replicate only if that replicate is paired. If finding 2's rule forces a cut,
   declare the prefix together with its margins pass probability, computed as in
   `test_longitudinal_incremental_design.py`, before stage 2.
3. **Does anything in the reference-only path break?**
   - Memory per worker and `chunk_lines`: yes, see finding 1. It is a cost problem, not a crash.
   - int8: no.
   - The one-scenario grouping: works.
   - The subject refit in workers: works, at about 1 GB per spawned process, and is avoidable
     (finding 4).
   - `--reference-deadline`: unavailable for this study (finding 2).

## Verdict

Fix first: findings 1 to 3. The run would complete and the results are sound. But the worker plan
is mis-sized by the hard-coded chunk, the budget has no enforceable cap, and the reading at the
record's 1e-10 claim is undeclared. All three need small edits, not a redesign.

## Re-review (569cd1dc2)

Reviewer: Opus, medium effort. Reviewed `git show 569cd1dc2`, which is HEAD~1 of
`claude/project-thread-nybilo`; HEAD 01efdac5c touches only `mtp-pricing-censored` files. I
checked it out in a scratch worktree, which is now removed. With `wt/src` pinned on `PYTHONPATH`,
four test modules pass, 633 tests in all: `test_comparator_pending.py`,
`test_canonical_runner_parity.py`, `test_longitudinal_incremental_reference.py` and
`test_study_provenance.py`. The new runner digest matches the file's sha256 (`c97f3ead...`).

| finding | status | evidence |
| --- | --- | --- |
| 1 hard-coded chunk | fixed | `run_study.R` adds `chunk_lines()`, which reads `CLEVERLY_R_CHUNK_LINES`, refuses a non-positive value and defaults to 1,536,000 (16 one-scenario replicates). The driver passes `{**base, **memory}`, so the calibration read of 2 replicates and the calibrated run chunk now reach the runner. `_CALIBRATES` still matches `study_stream(`. |
| 2 budget and cap | handled in the brief (accepted) | The smokes measure seconds per scenario and peak memory. The run stops when the projection exceeds 80 local CPU-h, and `--reference-deadline` is not used. The Python refit cost is gone (finding 4), so the projection is R only. The brief should take the planned worker count from the run log's `calibration:` and `fitting N samples on W cores` lines rather than only from `docker stats`. A stop leaves the declared 1,000 untouched, so no undeclared prefix enters the record. |
| 3 the 1e-10 reading | fixed | The docstring declares, before the run, that a G1 maximum above `PAIRING_GATE` on any estimand is a red paired row, diagnosed before registration. |
| 4 refit | fixed | `fold_assignment` returns a cached `random_partition(n, V, seed=0)`, whose signature matches the call in `estimator.py:10632`. The fast test holds it equal to the replicate-0 refit on `ipsi_folds_2`. I also checked `ipsi_folds_5` replicate 4 by hand: the refit's assignment equals `fold_assignment` exactly, with fold sizes of 19,200 each. The cached array is int64, so `np.asarray(..., dtype=np.int8)` copies it and the cache cannot be mutated. |
| 5 mutation readings | fixed | Both mutations are read on estimates only, and the docstring quotes the exact-roll range (3.0e-5 to 1.3e-4) and the swap range (0.080 to 0.094). |
| 6 docstring citation | fixed | `reference_sample` now cites `test_longitudinal_incremental_reference.py`. |
| 7 int8 | fixed | `W..A3` are now int8 and written as `0`/`1`; `Y` stays float64. The test asserts the dtypes and that the values equal the source frame's. |

New findings:

8. Nit: a stale comment. `run_study.R:81` still says "One replicate holds both scenarios'
   samples, contiguous in the archive." Each archive now holds one scenario, and the split yields
   one piece. Fix: reword it as "A group is one replicate of one scenario; the split keeps the
   runner valid for a mixed archive", or similar. This does not block the run, but editing the
   runner later moves the declared digest again, so make the change before the run or not at all.
9. Nit: the fast test pins the fold equality on `ipsi_folds_2` only. The 5-fold path is the same
   call with a different V, and I checked it by hand above. The test may stay as it is. An
   optional, cheap addition is to also assert that the refit's `folds.origin` (or seed) is 0.

Verdict: **run**. Findings 1 and 3 to 7 are fixed. Finding 2 is carried by the brief as described.
Findings 8 and 9 are nits that need nothing before the run.
