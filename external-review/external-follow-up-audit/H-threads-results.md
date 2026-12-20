# H · CPU use inside point TMLE, worker 67

**Six cases completed.** The BLAS cap and the explicit CatBoost training setting separated their matched controls. Parallel prediction remains inconclusive for both. The serial CatBoost comparison identifies an omission in the guide, detailed below. LightGBM remains unmeasured.

## Evidence and recovery

Static review of deposit `3e9db8175ba` under the [frozen brief](briefs/H-threads.md) and [probe](probes/H1/threads.py). The [environment](runs/wave-scale-threads.txt) pins plans `7c80c675205b22181127bc3906c55bc72f07fcdb` and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Debian 12, eight CPUs, 31 GiB reported, no swap, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, scikit-learn 1.9.1, psutil 7.2.2, CatBoost 1.2.10, joblib 1.6.0, threadpoolctl 3.8.0. The coordinator verified eight transfers including the environment and the failure.

The original command from the audit directory was `bash briefs/short.sh scale-threads 7c80c675205b22181127bc3906c55bc72f07fcdb`. After both BLAS cases, [light2](runs/H-threads/light2.jsonl) exited 1 with 788 samples and no completed events. The [traceback](runs/H-threads/light2.stderr) shows LightGBM 4.7.0 could not load libgomp.so.1 at import. No estimate of its CPU use follows. The [review](reviews/H-threads-resume.md) excluded light1 and any retry. The coordinator reports the first recovery shell had an erroneous else in setup before any further case. Correcting line 40 allowed the four untouched CatBoost cases to run in order on the same worker with the same environment and gates. No case was repeated.

Each completed packet has design, events and summary. Each estimate made eight fits and sixteen predictions. BLAS used 6,144 training and 2,048 held-out rows with widths 128 and 129. CatBoost used 24,000 and 8,000 with widths 24 and 25. Each parallel PID had four fits and eight predictions, no nesting and at most two simultaneous calls across workers. Serial calls stayed in the parent. The recorded limits and environment matched the design. Parent pool configurations were restored and captured callback and parent warning lists were empty. All completed tree peaks were below 1.41 billion bytes.

## Parallel controls

CPU rates are process CPU seconds per second of callback wall time, using the interval union for aggregates. They include helper and background work. They do not identify instantaneous thread counts. The probe's synthetic checks cover parallel and sequential intervals, idle samples, distinct PIDs, operation matching and window lengths. For a same-operation intersection of at least 150 ms, the conservative rate uses samples spanning at least 120 ms within it and deducts two CPU ticks per PID. A qualifying window needs both rates above 0.50 and total above 1.30. The table gives the first such fit window in PID order as recorded there.

| Case | Fit PIDs | Fit wall s by PID | Effective CPUs by PID | Aggregate | First window lower rates / total |
|---|---|---|---|---:|---|
| [blas2](runs/H-threads/blas2.jsonl) | 2144, 2145 | 2.301, 2.335 | 1.993, 1.994 | 3.792 | 1.974, 1.958 / 3.931 |
| [blas1](runs/H-threads/blas1.jsonl) | 2409, 2408 | 3.478, 3.462 | 1.000, 1.000 | 1.807 | 0.974, 0.959 / 1.933 |
| [cat2](runs/H-threads/cat2.jsonl) | 3314, 3315 | 1.543, 1.579 | 1.948, 1.945 | 3.774 | 1.700, 1.676 / 3.376 |
| [cat1](runs/H-threads/cat1.jsonl) | 3685, 3684 | 2.523, 2.522 | 1.011, 1.009 | 1.940 | 0.899, 0.882 / 1.781 |

Each fit case totaled over 0.20 s per worker and four common windows. Both positive controls exceeded 1.25 per worker and 2.25 in a common window. Both capped cases stayed below the 1.20 per-worker and 2.40 aggregate investigation thresholds. Calling-thread rates were about one per worker. With OpenBLAS environment two, both loaded BLAS pools read two in blas2 and one under the explicit cap in blas1. Parent pools read two before and after. CatBoost's independent constructor setting changed from two to one while the library limit and reported native pools stayed at one. The positive control's extra CPU is expected.

**Parallel predictions.** Every `common_predict` list was empty. BLAS reached 0.220 and 0.225 s per PID uncapped and 0.312 and 0.322 s capped. Aggregate effective rates were 2.668 and 1.357. CatBoost reached only 0.025 and 0.020 s for cat2 and 0.025 and 0.024 s for cat1, with aggregates 2.177 and 1.534. Neither pair meets the frozen overlap gate. The CatBoost wrapper explicitly set prediction threads in both parallel cases. Neither the short calls nor the following serial replay establishes concurrent default prediction behavior.

---

### R-133: The CatBoost thread advice omits the separate prediction setting

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** LEARN
- **Component:** Point TMLE with a user-supplied CatBoostClassifier
- **Location:** [Use more cores](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L182-L190), [classifier adapter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_fitting.py#L740-L743) and [treatment prediction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_fitting.py#L803-L805)

**What is wrong.** The guide correctly excludes CatBoost's private pool from the library limit. It says these learners “use all cores (LightGBM all physical cores) unless you set CatBoost's `thread_count` or LightGBM's `n_jobs` yourself.” It leaves out the separate thread choice for prediction. A user who sets the classifier's constructor count to one still gets the default prediction setting.

**Why it is wrong.** The binary treatment path delegates to the classifier adapter, which calls `estimator.predict_proba(matrix)` under the numerical pool limit. [CatBoost 1.2.10](https://github.com/catboost/catboost/blob/v1.2.10/catboost/python-package/catboost/core.py#L5131-L5168) has a separate prediction argument defaulting to −1. The [instrumented serial path](probes/H1/threads.py#L111-L157) asserts that no count was passed and changes just that keyword in the control. The stored −1 marks omission. The library preserves the constructor setting as documented.

**Reproduction.** The exact single-case invocations inside the pinned worker environment were as follows, each under the original 120-second wrapper. These identify the recorded cases only.

```bash
"$py" -u -B probes/H1/threads.py explicit
"$py" -u -B probes/H1/threads.py default
```

Seed 7319, 32,000 independent rows with 24 standard normal columns, fair binary treatment A and binary outcome probability `0.35 + 0.12*A + 0.1*tanh(x0)`. Use [the frozen generator and classifier](probes/H1/threads.py#L59-L75), four folds, ATE reference zero, one job, one library thread and two CatBoost classifiers with 64 iterations, depth six and constructor `thread_count=1`. Each estimate is followed by 256 predictions on the last 8,000 × 25 matrix with the same fitted model under `thread_limit(1)`. No additional fits or Monte Carlo claim.

| Case | Training effective CPUs | Original predictions s / effective CPUs | Replay s / effective CPUs / caller CPUs |
|---|---:|---:|---:|
| [explicit](runs/H-threads/explicit.jsonl) | 1.023 | 0.04855 / 1.001 | 0.62736 / 1.002 / 0.618 |
| [default](runs/H-threads/default.jsonl) | 1.023 | 0.05123 / 5.711 | 0.78934 / 5.637 / 0.620 |

If the constructor controlled prediction, both replay rates should remain near one. Both replays exceed 0.20 s, with default above 1.25 and explicit below 1.20. Similar caller CPU rates locate the additional consumption outside the calling thread. The original predictions are descriptive only because both totals are under 0.20 s.

**Impact.** Users budgeting CPU across concurrent work can underestimate prediction demand even after configuring a single-thread learner. The demonstrated effect is serial backend CPU consumption. There is no measured concurrent oversubscription, estimator error or speedup claim.

**Suggested fix.** Explain the separate prediction default and show a clone-compatible classifier wrapper that passes the desired count to both construction and prediction.

**Related.** [X146-F4](../library-audit-2026-12-06/findings/X146-F4.md) established that the numerical cap misses private learner pools. This is a gap in the remedy for users who already set the recommended constructor value. The distinct prediction call and controlled keyword comparison establish the narrower issue. The memory findings X150-F8 and X163-F9 remain separate.
