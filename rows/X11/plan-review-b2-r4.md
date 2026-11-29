**Verdict: amend then implement.**

# X11 (b2)(1) plan review 4 (narrow repeat)

Plan: `rows/X11/plan-b2.md` rev 4, plans commit `1e61a47a`. Diff read:
`git diff 3b32e78b 1e61a47a -- rows/X11/plan-b2.md`. Scope: the memory-guard change only (3.2 Memory
guard, W-K11, 1, 8, 9.1), measured on the branch `claude/project-thread-kw0z0u` working tree, whose
`learned.py` fits K nodes. The tree was not modified.

Counts: blocker 1, major 0, minor 3, nit 0.

## Prior findings

| finding (r3) | status | note |
| --- | --- | --- |
| B1 (four-job cells untraceable) | resolved | no coefficient is fitted. Measured below: the shipped count is an upper bound at K = 3 and 4, at one worker by `tracemalloc` (4.48 to 14.79) and at four workers by process-tree RSS (1.72 to 2.19) |
| M1 (W-K11 reads back its own table) | resolved | W-K11 now traces the fit and calls the guard |
| m1 (`FACTOR` may be exceeded unstated) | **not moot, now a blocker** | the shipped count exceeds `FACTOR` at every K = 3 and 4 cell traced (new B1) |
| N1 (working-set arithmetic) | resolved | the text now says about `2.25 * 2^K` |

## Is the shipped count an upper bound? Yes

`review4/kpeak.py` fits `LearnedRegimen()` on `panel(n, seed=3, four=K==4)` from
`tests/unit/test_longitudinal_learned_regimen_k.py`, with that file's `settings(n_folds=V)` and
`n_jobs=1`. It traces the `tracemalloc` peak and calls `predict()` on the counts that
`check_fit` received (`plans=len(checked)`, `estimator.py:7331`). It also calls `predict()` with
`plans` replaced by 1 and by 4.

```
$ .venv/bin/python review4/kpeak.py K n V jobs
K=3 n=2000  V=3  plans=8 : peak  4.1 MiB pred  18.8 ratio  4.53; plans=1 ratio 3.03; plans=4 3.67
K=4 n=2000  V=3  plans=16: peak  4.5 MiB pred  29.1 ratio  6.46; plans=1 ratio 2.87; plans=4 3.59
K=3 n=2000  V=10 plans=8 : peak  4.6 MiB pred  20.6 ratio  4.48; plans=1 ratio 2.78; plans=4 3.51
K=3 n=20000 V=3  plans=8 : peak 14.7 MiB pred 164.3 ratio 11.19; plans=1 ratio 6.93; plans=4 8.76
K=4 n=20000 V=3  plans=16: peak 18.1 MiB pred 266.9 ratio 14.78; plans=1 ratio 5.84; plans=4 7.63
K=4 n=20000 V=10 plans=16: peak 25.0 MiB pred 313.6 ratio 12.56; plans=1 ratio 4.34; plans=4 5.99
band off (MARGIN*draw/peak): K=3 n=2000 1.99; K=4 n=2000 4.12; K=3 n=20000 5.35;
                             K=4 n=20000 V=3 10.04; K=4 n=20000 V=10 9.13
```

So the bound holds with room: the smallest ratio is 4.48. For comparison, `review4/static.py`
fits LTMLE with the 2^K static regimens on the same panel. It reads 1.53 (K = 3) and 1.43 (K = 4)
at n = 20,000, so the guard is tight for the fit it was calibrated on. The learned fit's peak is
small: 14.7 to 25 MiB at n = 20,000, against 107 to 187 MiB for the static fit.

**`n_jobs > 1` is not worse for this count than for any other fit.** `tracemalloc` in the parent
cannot see the workers (K = 3, n = 2,000, four jobs: parent peak 4.3 MiB against a prediction of
1,415 MiB). So `review4/rss.py` samples the RSS of the whole process tree every 20 ms:

```
K=4 n=20000 V=3  jobs=4: tree RSS rise 985 MiB; pred 1959 MiB; ratio 1.99
K=4 n=20000 V=10 jobs=4: tree RSS rise 995 MiB; pred 2175 MiB; ratio 2.19
K=3 n=20000 V=3  jobs=4: tree RSS rise 978 MiB; pred 1681 MiB; ratio 1.72
```

The rise is mostly the four loky worker baselines. That holds for any parallel fit, and the guard
counts them the same way for every family (`started`, `_memory_guard.py:1296`). The per-job
Q-learning set (about `2.25 * 2^K` arrays of n, 5.5 MiB at K = 4 and n = 20,000) is small against
the worker term `min(j, V) * w * draw`, which grows with the same 2^K draw.

## New findings

### Blocker

**B1. From three nodes the refusal states an over-prediction bound that the shipped count breaks,
by a margin that grows with K.**

At one worker the refusal says the prediction "can exceed the true peak by up to 3.5 times, more on
fits under about 20 MiB with the simultaneous band on" (`_memory_guard.py:1517-1519`, `FACTOR` at
`:79-82`, "the largest margined ratio ... with the band off, was 3.31"). The measured ratios at
K = 3 and 4 above break both readings:

- **Band off**, the case `FACTOR` describes: `MARGIN*draw/peak` is 5.35, 9.13 and 10.04 at
  n = 20,000. At K = 2, plan review 2 read 2.40 to 3.12, inside 3.5.
- **Band on, peak over 20 MiB**: K = 4, n = 20,000, V = 10 has a 25.0 MiB peak and reads 12.56.

So from three nodes every refusal of a learned fit states a false bound. The plan does not handle
this. Rev 4 marks r3 m1 "moot", but m1 was about `FACTOR` being exceeded, and the shipped count
exceeds it. The gap grows with K. From K = 3 to 4 the prediction grows 1.6 times and the traced
peak grows 1.2 times. `review4/grow.py` extrapolates the guard at n = 100,000: 9.7 GiB at K = 7 and
21.2 GiB at K = 8. The real working set there is of order `2.25 * 2^K * 8n`, about 0.46 GB at
K = 8, plus the fixed parts. So a 16 GB machine refuses a K = 8 fit "predicted to need about
21 GiB" that needs well under 2. That is a cap on K, set by an over-prediction the message
understates. Plan 1 and 9.1 say the guard refuses "rather than on an unstated cap", and this
contradicts them.

**Remediation** (any one of these, stated in 3.2 and tested in W-K11):

- (a) Keep the count. Have `_factor` return a learned-regimen factor from K = 3: the measured
  maximum over the W-K11 cells, rounded up, with the clause "and more at more than four nodes". Say
  in `longitudinal-tmle.md` that this over-prediction grows with K. W-K11 then asserts
  prediction/peak at most the stated factor in each cell, which also gives the test an upper side
  that can fail.
- (b) Make the refusal and the preview say, for a learned regimen from three nodes, that the 2^K
  count is an upper bound with no stated factor. Drop the `FACTOR` sentence for these fits.
- (c) Count a smaller term, which is out of scope for this repeat review.

In every case, correct 1 and 9.1. A large K refuses on a bound known to over-predict by a factor
that grows with K, and the text should say so.

### Minor

**m1. The W-K11 bound cannot see the count, so the fallback the plan offers is the case that
applies.** With `plans=1`, the guard still reads 2.78 to 6.93 times the traced peak in every
one-worker cell, including 5.84 at K = 4, n = 20,000, V = 3. That is far above 1.35. The
"plans=1" mutation therefore passes the bound. The plan's alternative ("or the test states the
measured ratio that shows it would not, and then pins the count directly") is the one that
applies. **Remediation:** state it outright. W-K11 pins `plans == 2^K` directly, which a
one-plan mutation fails, and records the 5.84 reading. The bound part stays as a lower-side check,
with B1(a)'s upper side if (a) is chosen.

**m2. The W-K11 `outside_range` assertion can pass for the wrong reason.** The test panel has
censoring, which is outside the `ltmle` range on its own (`censored: (0, 0)`). The note reads
`'censoring with 4 regimens'` at K = 2 and n = 20,000, and `'8 regimens, censoring'` at K = 3.
A check that only finds an `outside_range` note passes even when the plan count is in range.
**Remediation:** assert that the note names "8 regimens" at K = 3 and "16 regimens" at K = 4.

**m3. Two pieces of the bound's evidence are mislabelled.**

- "Plan review 2 traced it at 2.4 to 3.1 times the peak" refers to `MARGIN*draw/peak`, without the
  band. The guard's full prediction at K = 2 reads 5.66 (n = 2,000) and 11.74 (n = 20,000) on this
  branch (`review4/static.py learned2`), and 5.6 and 11.1 on `0950da67`
  (`review3/jobs.py`).
- The Q-learning arrays "grow at the same 2^K rate": they do, but they are not what sets the peak
  at K = 3 and 4. The traced peak grows 1.2 times from K = 3 to 4, against 1.6 times for the
  prediction.

**Remediation:** cite the ratios measured here (one worker 4.48 to 14.79; four workers 1.72 to
2.19), and say what each ratio is a ratio of.

## Checks run

All scripts are in `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/review4/`:

- `kpeak.py K n V jobs` traces the parent `tracemalloc` peak against `predict()`, with the parts of
  the prediction and the mutated plan counts. It ran from the branch working tree (`src/` first on
  the path).
- `rss.py K n V jobs` samples the process-tree RSS rise at `n_jobs=4`.
- `static.py` holds the comparators: 2^K static regimens on the K-node panel, and the two-node
  learned fit on the branch.
- `grow.py` gives the guard prediction at K = 4 to 8, from the traced K = 4 counts with `n_times`,
  `plans` and `horizons` replaced. Its n = 20,000, K = 4 value (0.26 GiB) matches the traced fit's
  266.9 MiB.
- `review3/jobs.py` was rerun on the clean `0950da67` export for the K = 2 full-prediction ratios.
- Read on the branch: `_memory_guard.py` `predict`, `learner_bytes`, `share`/`WORKER_SHARE`,
  `outside_range`, `_range_clause`, `_factor`, `refusal`, `FACTOR`, `MARGIN`, and the `ltmle`
  `FITTED` range.

## Remediation (plan rev 5)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| B1 | (b) | 1, 3.2 (Memory guard), 4 (W-K11), 9.1 | `FitCounts.learned_nodes` marks a learned regimen. From three nodes the refusal drops the `FACTOR` sentence and says the 2^K count is an upper bound that over-predicts more as K grows, with no factor stated. (a) not adopted: a stated factor is true only up to the largest K measured, and an upper-side `tracemalloc` check moves with library versions. 1 and 9.1 now say the guard limits K earlier than memory does, and the refusal says so |
| m1 | yes | 3.2, 4 (W-K11) | W-K11 pins `plans == 2**K` and `learned_nodes == K` directly and records the 5.84 reading; the 1.35 bound stays as a lower-side check |
| m2 | yes | 4 (W-K11) | the `outside_range` note must name "8 regimens" / "16 regimens" |
| m3 | yes | 3.2 | cites review 4's full-prediction ratios (one worker 4.48 to 14.79; K = 2 5.66 and 11.74; four workers 1.72 to 2.19) and says what each is a ratio of; review 2's 2.4 to 3.1 relabelled as `MARGIN * draw / peak`; the Q-learning arrays no longer claimed to set the peak |
