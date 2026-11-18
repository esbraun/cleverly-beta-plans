# X106 part I evidence, 2026-11-18

Section 7 of [`../../comparison-plan.md`](../../comparison-plan.md): preview cost (7.1) and the
estimate nonregression of the shared preflight I2 (7.2), plus a bitwise check of the X70 (b2)
hazard routes that the merge of main brought into the preflight.

## Arms and environment

| arm | revision | worktree | sentinel |
| --- | --- | --- | --- |
| baseline | cleverly-tmle main `5d34744c` (merge base after merging main) | `/tmp/claude-0/x106i/wt-base` | `cleverly._planned_fits` absent |
| candidate | branch `claude/project-thread-ld3koj` `427833fa` | `/tmp/claude-0/x106i/wt-cand` | present |

Each stage is a fresh subprocess with `PYTHONPATH=<worktree>/src`; `stage.py` refuses a run whose
imported `cleverly` is not under the arm's worktree and records the HEAD and sentinel (all 114
stage records agree, `verdicts.json` `arms`). Cloud container, 4 cores (Intel Xeon @ 2.10GHz),
15 GiB; `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`; Python 3.13.14, numpy 2.5.4,
pandas 3.1.1, scikit-learn 1.9.1, scipy 1.18.1 (same venv for both arms). Budget 120 s per stage;
no stage failed or was censored.

## Files

- `probe.py`: the assessment's probe, copied unchanged. `stage.py` builds the same fixtures (seed
  20261114, law, columns, learners; `point_default` the unmodified default library, 10 folds;
  `point_tmle` GLM binomial and logistic, 3 folds; `long_tmle` LTMLE, T = 2, regimens always and
  never, no censoring, `simultaneous=False`) through `CausalStudy`, the path preview and estimate
  share.
- `stage.py`: one stage. `preview` times `planned_fits`; `reference` times `estimate` until the
  first entry into `fit` of SuperLearner, GLM, LogisticRegression or LinearRegression (then
  exits); `estimate` times the whole fit. Stage memory is VmHWM after `clear_refs` minus the RSS
  at reset (incremental peak); whole-process peak is ru_maxrss.
- `run.py`: the driver (`7.1`, `7.2`, and `7.2-floor <case>`). `analyze.py` writes
  `verdicts.json` from `results.jsonl` (raw stage records).
- `bitwise_b2.py`, `bitwise_b2.txt`: the multi-node hazard route with and without covariates
  after baseline, cross-fitted and in sample, on both arms; result frames hashed at 17 digits.

Commands, from this directory:

```
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY run.py $PY /tmp/claude-0/x106i/wt-base /tmp/claude-0/x106i/wt-cand
$PY run.py $PY /tmp/claude-0/x106i/wt-base /tmp/claude-0/x106i/wt-cand 7.2-floor long_tmle
$PY analyze.py
```

## Results

**7.1 preview cost** (worst of 5 previews against the median of 5 references, alternating):

| case | n | planned fits | preview worst s | reference median s | limit s | preview worst MiB | reference median MiB | limit MiB | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| point_tmle | 10k | 6 | 0.008 | 0.021 | 0.52 | 0.4 | 1.9 | 34.1 | PASS |
| point_tmle | 100k | 6 | 0.107 | 0.069 | 0.58 | 2.5 | 5.8 | 38.4 | PASS |
| point_tmle | 1m | 6 | 0.901 | 0.836 | 1.42 | 15.7 | 42.4 | 78.7 | PASS |
| point_default | 10k | 20 | 0.018 | 0.024 | 0.53 | 0.6 | 2.5 | 34.7 | PASS |
| point_default | 100k | 20 | 0.143 | 0.113 | 0.62 | 8.6 | 12.7 | 46.0 | PASS |
| point_default | 1m | 20 | 1.745 | 1.296 | 1.93 | 75.9 | 103.3 | 145.6 | PASS |
| long_tmle | 100k | 18 | 0.090 | 0.082 | 0.59 | 3.6 | 14.5 | 48.0 | PASS |

The 20 for `point_default` is one Super Learner per outer fold for each of the treatment and
outcome models (10 + 10); their 360 candidate fits are reported beside it. At 1m the default-library preview costs about 0.45 s more than the
estimate spends before its first fit, from realizing the 10 outer folds and the Super Learner
inner folds that the estimate draws later; it stays inside the limit.

**7.2 estimate nonregression at 10k** (upper 95% bounds over the acceptance pairs; pilots only
size the count):

| case | pairs | median s base / cand | wall ratio mean, upper | wall difference upper | stage memory ratio upper | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| point TMLE | 7 | 0.063 / 0.062 | 0.955, 1.059 | 0.004 s | 1.016 | PASS |
| LTMLE | 7 | 0.116 / 0.119 | 1.066, 1.193 | 0.020 s | 1.004 | PASS (0.05 s floor) |

Deviation, LTMLE. The ratio-form count rule on the 5-pair pilot (mean ratio 1.02, s_80 of the
log ratio about 0.12 on 4 df) asked for more than 30 pairs, which the plan calls REVISE. The
stage lasts about 0.11 s, so the plan's 0.05 s absolute floor governs: the same count formula
on paired differences against 0.05 s gave 7 pairs, run as a fresh set (reps 200 to 206). Their
upper bound of the difference is 0.020 s; the ratio bound alone (1.19) would not pass. The
point estimate of about 7 ms (6%) is below the floor and below the pilot's noise; a longer
LTMLE fixture would be needed to resolve it, and the plan does not ask for one.

**Bitwise, X70 (b2) routes**: all four result frames hash identically on both arms
(`bitwise_b2.txt`). The branch also passes the multi-node hazard test modules (162 tests) and
counts both routes exactly in `test_planned_fits_longitudinal.py`.
