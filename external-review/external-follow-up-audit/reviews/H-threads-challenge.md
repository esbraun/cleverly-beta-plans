# H threads · Independent challenge of R-133

**Retain one S3, confirmed, scale / LEARN, as an incomplete remedy for X146-F4.** The guide leaves out a second setting needed to budget CatBoost classifier prediction. The narrower claim survives review. No violation of the documented scope of `threads_per_fit`, concurrent oversubscription, numerical error or major scale defect was established.

Static review of [the readout](../H-threads-results.md), [design](../briefs/H-threads.md), [probe](../probes/H1/threads.py) and deposited records through `3e9db8175ba`. [Environment](../runs/wave-scale-threads.txt) pins plans `7c80c675205b22181127bc3906c55bc72f07fcdb`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and CatBoost 1.2.10. No rerun or external source retrieval.

## Claim and counterevidence

- The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L184-L190) explicitly excludes the learner's pool and says “unless you set CatBoost's `thread_count`”. [Runtime](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/methods.py#L1182-L1190) promises to preserve the learner's own argument. That worked. The guide discusses fits, recommends one job for such learners and makes no explicit guarantee that one constructor argument limits every future operation. This rules out treating an independently configured two-thread worker as a failure. It also makes the defect one of missing guidance.
- The same [fold job](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_nuisance.py#L1586-L1608) predicts after fitting. The analyst following the guide configures the learner, while the library calls its prediction method. In this binary case [the 0/1 branch](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_fitting.py#L803-L805) delegates to [predict_mean](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_fitting.py#L741-L743), which calls `estimator.predict_proba(matrix)`. Lines 817–818 cover the separate multiclass path. Cite the binary branch for this witness.
- [X146-F4](../../library-audit-2026-12-06/findings/X146-F4.md) measured learner fits using independent pools at default settings. The new witness follows the remedy by supplying one constructor thread. Prediction still needs its own argument. Count this once as the incomplete guidance allowed by [the earlier-audit rule](../../external-follow-up-audit.md#L224-L229). [X150-F8](../../library-audit-2026-12-06/findings/X150-F8.md) and [X163-F9](../../library-audit-2026-12-06/findings/X163-F9.md) measured memory. The [earlier H ladder](../probes/H1/ladder.py#L77-L90) passed prediction threads explicitly.
- Under [§7](../../external-follow-up-audit.md#L373-L380) thread control and the stated resource envelope are in scope. [§9](../../external-follow-up-audit.md#L431-L439) supports S3 because a reader needs a different configuration to obtain the expected prediction budget. S4 would fit a purely editorial change. No demonstrated training cap failure, uncontrolled long-running default, failed guard or wrong analysis supports S2. Explain both settings and show a clone-compatible wrapper. The evidence does not warrant silently changing caller choices.

## Serial comparison

Both serial estimates used the public classifier type with one constructor thread, one job and a library limit of one. The [tracer](../probes/H1/threads.py#L115-L156) asserts no positional options or prediction thread keyword arrived. The stored −1 is the tracer's marker for omission. It does not measure the number of threads or show that the library explicitly passed −1. Only the explicit control injects one. The separate 256-call block uses the original method on the last fitted model and last 8,000 × 25 matrix in each process, under the same library limit.

| Record | Training CPUs | Original prediction wall s / CPUs | Replay process CPU s / wall s | Replay CPUs / caller CPUs |
|---|---:|---:|---:|---:|
| [Default prediction](../runs/H-threads/default.jsonl) | 1.023 | 0.05123 / 5.711 | 4.44919 / 0.78934 | 5.637 / 0.620 |
| [Explicit prediction](../runs/H-threads/explicit.jsonl) | 1.023 | 0.04855 / 1.001 | 0.62841 / 0.62736 | 1.002 / 0.618 |

Both replay durations clear 0.20 s, with default above 1.25 and explicit at most 1.20. The 16 original predictions in each estimate total less than 0.20 s and remain descriptive. The design's expected ceiling of eight in the default cell permits this signal. It is not evidence that eight threads ran.

[Process CPU divided by callback wall](../probes/H1/threads.py#L33-L50) charges native workers, spinning and other process activity. Similar caller rates, matched training rates, one-thread visible pools and the intervention on one prediction keyword favor a backend explanation. Separate processes, fixed order, one replicate per setting and possible background work preclude exact attribution. The calls within a replay reuse one model and input. They cannot estimate typical prediction duration, speedup or overlap in an estimate.

## Parallel controls and missing evidence

The six successful records have zero status, empty stderr, no captured callback or parent warnings, eight fits and 16 predictions per estimate. The two widths and train/test sizes agree with four folds. Each parallel worker had four fits and eight predictions. Same-process operations were unnested and each parent restored its recorded pools. The [summary](../probes/H1/threads.py#L161-L203) uses the union of callback intervals. The common windows use distinct PIDs in the same operation, intersections of at least 150 ms and enclosed samples spanning at least 120 ms, deducting two 100 Hz ticks per PID. Synthetic controls cover wrong operations, short windows and idle CPU. Raw supervisor samples were temporary, so the reported windows can be inspected but not independently reconstructed from the deposit.

| Fit case | CPUs per worker | Aggregate CPUs | First common lower total |
|---|---:|---:|---:|
| [blas2](../runs/H-threads/blas2.jsonl) | 1.993, 1.994 | 3.792 | 3.931 |
| [blas1](../runs/H-threads/blas1.jsonl) | 1.000, 1.000 | 1.807 | 1.933 |
| [cat2](../runs/H-threads/cat2.jsonl) | 1.948, 1.945 | 3.774 | 3.376 |
| [cat1](../runs/H-threads/cat1.jsonl) | 1.009, 1.011 | 1.940 | 1.781 |

Each fit case totaled over 0.20 s per worker. Four common fit windows per case met the 0.50 individual and 1.30 total tests. Both positive controls cleared 1.25 per worker and 2.25 in a common window. Neither capped fit triggered the 1.20 individual or 2.40 aggregate screen. Both BLAS environments requested two, with both loaded pools reading one in the capped workers and two in uncapped workers. The CatBoost controls set both fit and prediction counts explicitly.

**Parallel prediction remains inconclusive.** All four `common_predict` lists were empty. BLAS met per-worker duration, but separate overlaps cannot be joined. CatBoost also missed duration at 0.020–0.025 s per PID. Neither parallel CatBoost cell omitted the prediction keyword. The serial replay cannot supply any of these missing controls.

[Light2](../runs/H-threads/light2.stderr#L48) failed on missing `libgomp.so.1` during native loading. [Recovery](H-threads-resume.md) preserved the failure and excluded light1. A distribution version and an empty event array give no LightGBM CPU evidence. No general clearance follows for other estimators, worker counts, backend versions or defaults.
