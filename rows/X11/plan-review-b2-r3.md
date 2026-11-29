# X11 (b2)(1) plan review, repeat 2: learned rules at more than two nodes

**Verdict: amend then implement.**

Plan read: `rows/X11/plan-b2.md` rev 3 at plans commit `3b32e78b`. Previous review:
`rows/X11/plan-review-b2-r2.md` (rev 2 at `8a119564`) and its remediation table. Diff read:
`git diff 8a119564 3b32e78b -- rows/X11/plan-b2.md`. Code read: `_memory_guard.py` and
`estimator.py:7328-7346` at cleverly-tmle `0950da67`, and `_learn_in_fold` and `learn_fold_rules`
at branch head `eac1abc2` (`src/cleverly/longitudinal/learned.py:741-951`). This is a narrow
repeat review. It checks each fix and the text the fixes touched.

Counts: blocker 1, major 1, minor 1, nit 1.

## Prior findings

| finding | fix holds | note |
| --- | --- | --- |
| B1 (guard count) | **holds at one worker only** | At `n_jobs` 1 the procedure is sound and implementable. The term is positive, so the smallest `c_L` meeting the floor exists and is found by a scan. The term's shape matches the code (below). At `n_jobs` 4 the traced cells cannot see the per-job term, so they cannot fail (new B1). W-K11 can still be read as checking its own committed ratios (new M1) |
| B1, "drop W-K2's at-most clause" | holds as amended | The K = 2 fallback keeps the shipped count whenever the derived one would over-predict more, so W-K2's clause stays true. W-K11 now gives the K = 2 floor that W-K2 lacked |
| B1, "re-measure the learned variants cells and FACTOR" | partly | "the guard's `FACTOR` justification state the new count" is in the plan. Raising `FACTOR` when it is exceeded is not (new m1) |
| m1 (limit bias) | holds | The quantity is now the Q-learning plug-in at the limit learners, the same reading the two-node study pinned (`_learned_regimen_law.py:571`, `node1_limit`). The unit is `sqrt(V_eff / n)` at the declared n from the integrator. It is fixed before the pilot. The plug-in mean over the 100,000-row evaluation sample carries Monte Carlo error. That error is at most about `sqrt(3200 / 100000)`, or 0.18 of the unit, and is deterministic under the recorded seed. That is acceptable against a gate of 2 |
| N1 (budget) | holds | 1,200 + 9,200 + 2,400 + 2,400 + 1,200 = 16,400 draws, plus 1,200 control fits makes 17,600 fits. At 3 to 4 s per fit that is 14.7 to 19.6 CPU-hours, so "15 to 20" is right |
| N2 (citation) | holds | `_memory_guard.py:517` is `FITTED["ltmle"]["plans"] = (1, 4)` |
| N3 (quad tolerances) | holds | |

**Per-job working set against `_learn_in_fold`.** `rules` and `blips` keep one `(n, 2^(k-1))`
float64 array each for every node, until forward assignment, which is `2(2^K - 1)` arrays in all.
At node `k` the transient set is `carried` (`2^k` arrays, from node `k+1`) plus `below`
(`2^(k-1)` arrays). So the peak falls at node `K-1`. There the retained set is
`2(2^K - 2^(K-2))` arrays and the transient set is `2^(K-1) + 2^(K-2)` arrays, which is about
`2.25 * 2^K`. Each fold then returns `(n, K)` float blips and `(n, K)` int8 codes, about
`1.125 V K` arrays in all. The plan's `c_L * min(n_jobs, V) * 2^K + 2 V K` has the right shape,
and its fixed `2 V K` over-counts the held results, which is safe. The plan's own arithmetic is off
(nit N1), but `c_L` is fitted, so it does not move the count.

## New findings

### Blocker

**B1. At `n_jobs` 4 the traced cells cannot test the per-job factor, so a wrong count there
passes.**

The per-job working set lives in the loky fold workers. `learn_fold_rules` runs
`map_parallel(run_fold, ..., n_jobs=n_jobs)` (`learned.py:938`), and the parent receives only each
fold's pickled `(n, K)` results. `tracemalloc` in the parent does not see worker allocations. Also,
`predict` adds `jobs * WORKER_BYTES + HELPER_BYTES` (1,088 MiB at four jobs) to the worker part
whatever the draw (`_memory_guard.py:1295-1300`). So at four jobs the floor "margined prediction at
least 1.35 times the traced peak" holds with `c_L = 0`, and with `min(n_jobs, V)` dropped or
wrong.

Evidence (`review3/jobs.py`, run on the clean `0950da67` export, two-node unit panel, n = 20,000,
V = 10):

```text
jobs=1: parent traced 16.4 MiB; predicted 125 MiB (workers part 0 MiB)
jobs=4: parent traced 18.7 MiB; predicted 1590 MiB (workers part 1085 MiB);
        with the draw left out, MARGIN * workers / peak = 78.3
```

The structure is also wrong. Every `TERMS` entry is part of `draw`, and at `j > 1` workers
`predict` multiplies `draw` again by `(m - 1) + min(j, V) * w` (`ltmle`: `w = 0.39`, `m = 1.54`,
fitted on fits without Q-learning). With the learned term inside `draw`, the parent's
`repeats * draw` carries `min(j, V)` per-job sets that the parent never holds. Each worker's actual
set of about `2.25 * 2^K` arrays is then covered only by the `w` share of a draw that the learned
term no longer resembles. The `n_jobs` 4 cells are the only ones where the plan's `min(n_jobs, V)`
factor differs from 1, so the factor is never measured.

**Remediation.**
- Put the per-job set where it lives. In `draw` (the parent), count `c_L * 2^K + 2 V K`. Count
  `min(j, V) * c_L * 2^K` in `predict`'s worker part, beside `min(j, F) * w * draw`.
- Measure the four-job cells the way J2d measured workers: each child's resident rise above its
  idle resident set, plus the parent's traced peak (`coldworkers.py` and `coldterm.py`, plans
  `5eadeb0f:rows/X106/J2/evidence/2026-11-19-j2d/rev9/`). Do not use the parent's `tracemalloc`.
- State the four-job floor against that footprint with `WORKER_BYTES` and `HELPER_BYTES`
  subtracted, as `coldterm.py` does. Otherwise the baselines meet the floor by themselves.
- Add a deliberate-mutation control on a scratch copy. With `min(n_jobs, V)` replaced by 1, W-K11
  must fail on a four-job cell.

### Major

**M1. W-K11's committed table must hold counts and peaks, and the test must recompute the
prediction. Otherwise it reads its own ratios.**

"A committed table of the traced cells, each with prediction over peak at least 1.35" can be built
with a stored ratio column, which a test can only read back. The guard's existing practice is
stricter. The calibration records are copied beside `generate.py`, the literals are generated from
them, and `test_longitudinal_memory_guard.py` checks that the module equals what `generate.py`
reads. The plan does not place `c_L` or the cells in that chain. The term also needs inputs that
`FitCounts` lacks. There is no learned flag (`_memory_guard.py:141-226`). "Its own range entry
(`K` 2 to 4 traced)" needs a new `RANGE_FIELDS` field with `FITTED` and `EXTENSIONS` bounds for
every family, which `extbox.py` and `generate.py` write today.

**Remediation.** Commit each traced cell's full `FitCounts`, its peak and how the peak was measured
(traced, or resident with workers) under `tests/diagnostics/x106_j2d_memory/`. W-K11 calls
`predict(FitCounts(**row))` on the shipped module and checks the floor. Generate `c_L` and the new
range field with `generate.py`, and pin them with the existing literal-match test. Add
`learned: bool` (or the learned `K`, 0 otherwise) to `FitCounts`, set in `fit_counts` from the
call site at `estimator.py:7328`.

### Minor

**m1. The K = 2 fallback compares across cells, and `FACTOR` may be exceeded unstated.**

"Report the largest over-prediction; if it exceeds the shipped four-plan count's at K = 2" compares
one maximum over every K and job count against the shipped count's K = 2 reading. The four-job
cells are dominated by worker baselines and would decide it. Also, the refusal states `FACTOR`
(3.5) as the one-worker over-prediction bound (`_memory_guard.py:79-82`, `_factor`). A derived
count fitted to its worst cell can read above 3.5 in another one-worker cell, and the plan only
says the justification is restated.

**Remediation.** Compare cell by cell at K = 2 and one worker. Recompute `FACTOR` from the
one-worker readings and raise it, rounded up to a quarter, if any exceeds 3.5. Do this before
regenerating `generate.py:653` and the `test_longitudinal_memory_guard.py:106` anchor
(`high["est"] == "learned"`), which will move.

### Nit

- **N1. Working-set arithmetic (3.2).** "`2(2^K - 2)` ... plus ... up to `2^K + 2^(K-1)` at the
  last node: about `2.5 * 2^K`" adds up to `3.5 * 2^K`. At the last node `carried` is empty, and
  the `2^K` there is node K's own rules and blips, which are already in the retained set. The code
  peaks at node `K-1` at about `2.25 * 2^K` (derivation above). Say "about `2.25 * 2^K`", or drop
  the number, since `c_L` is fitted.

## Checks run

- `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/review3/jobs.py`
  measures the parent's `tracemalloc` peak of a two-node learned fit at `n_jobs` 1 and 4 against
  `predict()`. It ran on the clean export
  `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/review2/clean/`.
- Read `_learn_in_fold` and `learn_fold_rules` at `eac1abc2` for the per-job working set.
  `predict`, `draw_bytes`, `TERMS`, `FitCounts`, `outside_range` and `fit_counts` were read at
  `0950da67`. J2d's worker method was read from plans `5eadeb0f`, `rev9/coldterm.py`.

## Remediation (plan rev 4)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| B1 | resolved another way | 1, 3.2 (Memory guard), 4 (W-K11), 9.1 | the fitted learned term is dropped. The guard keeps the shipped 2^K-plan count, a measured upper bound (review 2: 2.4 to 3.1 of the traced peak at K = 2; per plan the recursion's arrays exceed the per-prefix Q-learning arrays, which grow at the same 2^K rate). The guard only refuses, so over-prediction cannot pass a fit it should refuse; from three nodes `outside_range` names the extrapolation. W-K11 measures the bound at K = 3 and 4 against tracemalloc peaks at one worker. No four-job derivation is needed because no coefficient is fitted |
| M1 | resolved by B1 | 4 (W-K11) | no committed ratio table; the test traces the fit and calls the shipped guard |
| m1, N1 | moot | | both concern the fitted coefficient and the K = 2 fallback, which rev 4 drops |
