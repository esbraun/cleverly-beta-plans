# X106 part C2: runner briefs

- Written: 2026-11-18 by the C2 implementation thread.
- For: run-only runner threads (Sonnet medium) under the study-runner rules in `guide/`.
- Code: cleverly-tmle branch `claude/project-thread-jlc6ss` at the commit named in each brief's
  setup (the C2 PR's head when the brief is sent). Baseline: main at `5d34744`, the commit C2
  branched from.
- Harness: `rows/X106/C2/evidence/2026-11-18/` (`bench.py`, `drive.py`, `replay.py`). Each run
  writes one JSON row to that folder's `results.jsonl` (bench) or the named `.jsonl` (replay).
- Commit every file a run writes to the plans repo on the runner's own branch and open a plans PR
  when the cell is done. Never push to cleverly-tmle. Never change the harness to make a cell
  pass; a cell that misses its limit is reported as it is (plan section 6 last paragraph).

## Common setup

```sh
git -C /home/user/cleverly-tmle fetch origin claude/project-thread-jlc6ss main
git -C /home/user/cleverly-tmle worktree add /tmp/wt/cand <C2 head>
git -C /home/user/cleverly-tmle worktree add /tmp/wt/base 5d34744
E=/home/user/cleverly-beta-plans/rows/X106/C2/evidence/2026-11-18
PY=/home/user/cleverly-tmle/.venv/bin/python   # or a fresh venv with `pip install -e .[all]`
cd $E
```

Run nothing else on the machine during a timed cell. `drive.py` sets the thread variables to 1
and refuses a run whose `cleverly` is not imported from the arm's worktree. Record `nproc --all`,
`free -b` and `available_memory()` (`$PY -c "from cleverly.utils.memory import available_memory as
a; print(a())"`) at the start of the log.

## R1: 16k and 32k (one runner)

```sh
$PY drive.py candidate /tmp/wt/cand 16000 plain 1 14400 accept-16k
$PY drive.py candidate /tmp/wt/cand 32000 plain 1 43200 accept-32k
$PY drive.py baseline  /tmp/wt/base 16000 plain 1 120  refusal-16k   # C1 refusal recorded
```

Pass: each candidate run has `status == "completed"`, `ru_maxrss` at most `available_memory()`,
and each phase within its prediction. `bench.py` prints the guard's prediction (`check`, no block
kept, full grid) and the prediction at the blocks the walk keeps and its grid
(`walk_prediction`). A phase's reading is the largest `peak_since_last` among the markers inside
its window minus the `vmrss` at the window's start, against `walk_prediction`'s phase: nuisance
(`fit_start` to `nuisance_end`), initial (`nuisance_end` to `walk_prediction`), walk (the `pass`
markers), and the fit's total against the largest phase. Record every `pass` marker: kind, seconds, blocks kept. Then
fit the per-pass cost model `seconds = a + b * n * (blocks rebuilt) / 1000` from the two sizes
and report the predicted 100k total; if it exceeds 10 h, stop and report before R2 runs.

## R2: 100k (one runner, after R1)

Revised 2026-11-18 after R1 (plan R-2.2g, R-2.2h): run at cleverly-tmle `4a8427d` (worktree
`cand2`), not `0a312ae`. The walk and final-pass readings and the fit total are held to the
prediction times 1.15 (`ALLOCATOR_MARGIN`); every other limit is unchanged. Post the pass 0 time
and the first step pass's time to the C2 thread as they arrive; a first step pass over about
3,000 s makes a timeout likely past about 10 step passes, which is reported, not acted on.
R3 (300k) also runs at `4a8427d`, under the same reading rule.

```sh
$PY drive.py candidate /tmp/wt/cand 100000 plain 1 36000 accept-100k
```

Pass (primary claim): completes within 10 h, `ru_maxrss` at most 13 GiB and each phase within
its prediction, `converged` true in the record, every estimate finite; report steps, halvings,
`grid_size` and every pass marker. No runtime ratio is claimed. A timeout is a failed cell.
Checkpointing: the fit itself cannot resume; if the session stops, rerun the cell from the
start and say so.

## R3: 300k (one runner, after R2)

```sh
$PY drive.py candidate /tmp/wt/cand 300000 plain 1 21600 measure-300k
```

A measurement with no pass or fail limit (DR20): the nuisance time (fit start to the
`nuisance_end` marker), pass 0 and the first step pass, and peak RSS per phase. A 6 h stop is a
censored observation: report it with the total extrapolated from the passes seen.

## R4: 1m memory feasibility (one runner)

```sh
$PY drive.py candidate /tmp/wt/cand 1000000 feasibility=200 1 21600 feasibility-1m
```

The run records the guard's per-phase prediction (`check` marker), allocates and touches the
walk's full arrays and the off-grid array after `nuisance_end` (`arrays_start` to `arrays_end`),
and stops after 200 blocks of the initial pass (`pass0_stop`; one unit per block at 1m). Pass:
the nuisance window (`fit_start` to `nuisance_end`), the array window and the pass-0 window each
read at most that phase's predicted increment, where a reading is the window's
`peak_since_last` minus the `vmrss` at its start. Report the pass-0 throughput (blocks per
second) as the compute record.

## R5: C2b on and off at 8k and 32k (one runner)

Alternate pairs, grid on first:

```sh
for i in $(seq 1 $PAIRS); do
  $PY drive.py candidate /tmp/wt/cand 8000 plain    1 3600 c2b-8k
  $PY drive.py candidate /tmp/wt/cand 8000 grid-off 1 3600 c2b-8k
done
```

then the same at 32000 with a 43200 s timeout. Size `PAIRS` from a 5-pair pilot with plan 2.2's
formula (`size.py` in the C1 evidence folder, with the limit 1.25 and the direction reversed:
the claim is the lower 95% bound of off over on at least 1.25); REVISE above 30. Pass: every
pair's output hashes equal, and the lower bound at least 1.25 at each size.

## R6: study replays, section 7 (one runner, four processes)

Risks, 50 keys of `both_cf_1k`:

```sh
for arm in base cand; do
  PYTHONPATH=/tmp/wt/$arm/src $PY replay.py /tmp/wt/$arm continuous_survival 0 50 risk-$arm.jsonl
done
```

Pass: every key's `hash` equal across arms (bit for bit). A difference is a defect of C2: stop
and report it.

Restricted means, `functionals_cf_1k`: first the baseline with `--instrument` over every key
(14,780; split into four ranges, one process each, about 4 h on four cores), then 200 keys at
the candidate: replicates 0 to 199 plus every key whose smallest margin in any kind is below
`1e-9`.

```sh
for r in 0 1 2 3; do
  PYTHONPATH=/tmp/wt/base/src $PY replay.py /tmp/wt/base continuous_survival_functionals \
    $((r*3695)) 3695 restricted-base-$r.jsonl --instrument &
done; wait
```

Pass (plan section 3's tolerance): for each chosen key, steps, halvings, convergence, frozen and
bounded shares and status equal; every estimate and standard error within `1e-12` relative with a
`1e-14` times scale floor. A discrete outcome that moves on a key within `1e-9` of a threshold is
counted, not a failure (plan M1 (b)); one that moves elsewhere is a defect. Report the counts.

## R7: C2c threads at 32k (one runner, 4 vCPU)

Code: cleverly-tmle PR #713 at `4e6e0cf` or later (`claude/project-thread-jlc6ss`, or main once
it merges), one worktree `/tmp/wt/c2c`. Harness: `evidence/c2c/` (`bench.py` and `drive.py` from
`evidence/2026-11-18/` plus `--n-jobs` and the mode `n-jobs=K`); results append to
`evidence/c2c/results.jsonl`. A 32k fit takes about 10 min on one thread. Alternate pairs, one
thread first:

```sh
for i in $(seq 1 $PAIRS); do
  $PY drive.py candidate /tmp/wt/c2c 32000 plain    1 7200 $PHASE
  $PY drive.py candidate /tmp/wt/c2c 32000 n-jobs=4 1 7200 $PHASE
done
```

**Pilot 1 (`c3d8a8e`, phase `c2c-pilot-32k`, `evidence/c2c/r7-summary.md`).** Hashes equal;
ratio 1.51, pilot lower bound 1.49; four-thread final passes read 1.14 to 1.33 times the
prediction, which `evidence/c2c/arena-16k/` traced to malloc arenas and #713 `4e6e0cf` fixed.
This brief first stated a fixed 2.0 claim. That contradicted comparison plan section 6 (DR11:
the threshold "is fixed from a 5-pair pilot of a 32k pass before any acceptance pair, at no more
than the pilot's lower bound allows"), and the plan's own micro-pilot already measured the kernels
at 1.9 times on four threads (2.10). Pilot 1 ran on code the memory fix changed, so it does not
fix the threshold.

**Pilot 2 (phase `c2c-pilot2-32k`, 5 pairs, `4e6e0cf` or later).** It fixes the threshold `T`
before any acceptance pair: `T` is the pilot's lower 95% bound of one-thread over four-thread wall
rounded down to a multiple of 0.05, and at least 1.25, the plan's C2b on/off limit (plan section
6); below that, stop and report. Pilot 1 would have set `T = 1.45`: if pilot 2's `T` is lower, say
so in the report, since the memory fix would then have cost wall time. Record `T` in `evidence/c2c/r7-threshold.txt` and commit it before the
first acceptance pair. Then size `PAIRS` with plan 2.2's formula (`size_r7.py`, given `T` and the
pilot phase as arguments instead of its fixed 2.0); REVISE above 30 pairs.

**Acceptance (phase `c2c-32k`).** Pass: every pair's output hashes equal (a difference is a
defect: stop and report it), the lower 95% bound at least `T`, and each four-thread run's three
readings of plan 2.2 (`ALLOCATOR_MARGIN`) within 1.15 times `peak_bytes(..., n_jobs=4)`
(`walk_prediction` marker): every walk pass against the `walk` phase and the last pass against
`off_grid` (each pass's `peak_since_last` minus the marker's `vmrss`), and the fit total
(`incremental_rss`) against the larger of the two phases. Report the
median walls, the ratio and its bound, the incremental RSS of both arms, and the per-pass
readings against the prediction.
