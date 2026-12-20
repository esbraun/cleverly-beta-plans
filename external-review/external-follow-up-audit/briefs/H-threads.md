# H/C · Effective CPU use inside point TMLE

## Scope and baseline

This is a proposed [§7](../../external-follow-up-audit.md#7-lens-c-scale-appropriate-to-each-method) fixed-input check for the [thread probe](../probes/H1/threads.py). Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. One estimate per case. No studies, estimator comparisons, timing ladder, speedup, coverage estimate, Monte Carlo rule or warm-median claim.

The [runtime guide, lines 167–218](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#use-more-cores) and [Runtime, lines 1179–1190](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/methods.py#L1179-L1190) separate concurrent jobs from per-fit numerical pools. An integer `threads_per_fit` reaches BLAS. A caller's CatBoost and LightGBM settings remain independent. The pinned [thread module](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_threads.py#L1-L35) explicitly acknowledges [X146-F4](../../library-audit-2026-12-06/findings/X146-F4.md). Seeing a user-specified two-thread learner exceed a library limit of one is expected. With no explicit limit, [process workers retain joblib's settings](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/utils/parallel.py#L237-L253). The environment in the BLAS control already specifies two.

[Fold jobs](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_nuisance.py#L1586-L1608) both fit and predict. The [learner adapter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_fitting.py#L708-L743) and [treatment path](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_fitting.py#L817-L818) enter the thread limit and call `predict_proba(matrix)`. [CatBoost 1.2.10](https://github.com/catboost/catboost/blob/v1.2.10/catboost/python-package/catboost/core.py#L5131-L5168) separately defaults that call to `thread_count=-1` ([all cores](https://catboost.ai/docs/en/concepts/python-reference_catboostclassifier_predict_proba#thread_count)). [LightGBM 4.7.0](https://github.com/lightgbm-org/LightGBM/blob/v4.7.0/python-package/lightgbm/sklearn.py#L1170-L1186) resolves its thread setting again for prediction. Test this distinction before relying on the guide's constructor advice for the whole call.

[X150-F8](../../library-audit-2026-12-06/findings/X150-F8.md) and [X163-F9](../../library-audit-2026-12-06/findings/X163-F9.md) concern memory with four concurrent folds in point and longitudinal fits. The [X163 pilot](R-res-mid.md) records worker identities. This supplement measures effective CPU on a smaller point route only. It cannot close either historical memory question or establish effective LTMLE threads. The [earlier H ladder](../probes/H1/ladder.py#L68-L101) explicitly supplied CatBoost prediction threads. None of its timings is a test of an omitted prediction keyword.

## Frozen cases

Every process uses seed 7319 for NumPy, folds and randomized learners. Standard normal numeric features, independent fair binary treatment A and binary outcome with probability `0.35 + 0.12 A + 0.1 tanh(x0)`. Unweighted point ATE with reference 0, four folds, two classifiers per fold. Expect eight fit events. Each parallel cell has two loky workers and more folds than slots. No forced synchronization or persistent worker reuse across cases.

| Cells in order | Jobs | Library threads per fit | Learner and expectation |
| --- | ---: | --- | --- |
| blas2, blas1 | 2 | None, 1 | 8,192 × 128. Seeded 2,048-feature tanh ridge classifier with dense Gram product and solve. Only these two child environments start OpenBLAS at two. Removing the cap is the positive control. Applying one should reduce effective CPU and the reported loaded NumPy BLAS pool to one in both workers. |
| light2, light1 | 2 | 1 | 32,000 × 24. LightGBM depth six, 128 trees. Change only learner `n_jobs` from two to one. |
| cat2, cat1 | 2 | 1 | Same data. CatBoost depth six, 64 iterations. Set two then one at both construction and prediction via a metered scikit-learn wrapper. |
| explicit, default | 1 | 1 | Same data and CatBoost fit with one constructor thread. Pass the actual classifier. In a fresh process wrap its fit and prediction methods in memory to record calls. Inject one prediction thread in explicit only. Default leaves the real call untouched. Isolate this potentially eight-thread prediction from other jobs. |

All CatBoost instances disable file writes. In each serial case keep the last matrix and fitted classifier for one separate diagnostic block of 256 identical prediction calls under `thread_limit(1)` after the estimate. Use the same keyword choice. This amplifies a short operation and spends no additional fits. A replay alone shows backend behavior. It cannot establish the duration or concurrency of the original estimate's predictions.

## Readout and gates

The child records process CPU and calling-thread CPU in nanoseconds, bracketed by a shared monotonic wall clock, for each learner method. PID files avoid concurrent stdout. The supervisor samples recursive RSS and per-process CPU approximately every 10 ms. Each operation's `effective` is total process CPU divided by the union of its callback wall intervals, per worker and over all workers. `caller` gives the corresponding rate for Python calling threads. The difference includes active native helpers and any process background work. Idle threads receive no CPU credit. Spinning counts as consumption. These rates estimate occupied logical CPUs, with no claim about useful work or instantaneous thread counts. Pool records are configuration checks. Parent before/after comparisons apply only to pools present at entry.

- Inspect all three records, diagnostics and warnings even on exit zero. Require expected shapes, eight fits across the two nuisance widths, both methods in every worker, expected PID layout, no same-PID nesting, the stated limit and environment, and at most the requested number of simultaneous calls. Review any mismatch before drawing conclusions. In the BLAS pair verify the active OpenBLAS configuration in both workers and parent restoration. A limit remaining at one in the uncapped control makes the corresponding comparison inconclusive.
- The synthetic control distinguishes concurrent, sequential and idle intervals. The prediction control also plants two active workers above the positive-control threshold and rejects a fit or replay paired with a prediction, a duplicated PID, a 149 ms intersection, 119 ms of samples and a sample extending past the call. The summary reports `common` for fit pairs and `common_predict` for prediction pairs. Each window comes from two distinct PIDs executing that same operation. Do not join short calls across gaps. For an intersection of at least 150 ms, use the first and last samples wholly within it. Require at least 120 ms between outer endpoints. Subtract two CPU clock ticks per PID for user and system rounding and use the full outer duration for conservative rates. For an aggregate parallelism conclusion require at least one such window with both rates above 0.50 and sum above 1.30 in that phase. The interval-average rates alone cannot locate exact simultaneous instructions. No qualifying window means insufficient evidence of effective overlap.
- For each backend require at least 0.20 s of measured fit wall time per PID, both positive-control workers above 1.25 effective CPUs and at least one positive-control common window above 2.25 summed CPUs. These controls deliberately violate the one-thread comparison budget. Missing separation or overlap precludes clearance. Screen one-thread cases for a worker above 1.20 or aggregate over 1.20 times the job count. Inspect raw call intervals, helper CPU, context limit, configured counts and the matched control. These are investigation triggers. Short excursions may average away and residual library threads may affect CPU attribution.
- Score parallel predictions separately with the same gates. Require 0.20 s per PID in each case and qualifying `common_predict` overlap in both matched cases. Require both positive-control workers above 1.25 and at least one qualifying positive-control prediction window above 2.25 summed CPUs. Missing evidence, including an empty window list from short predictions, leaves this phase inconclusive even if fit controls pass. The same 1.20 per-worker and 1.20 times jobs aggregate screens flag investigation only. Short prediction rates and callback overlap alone cannot establish a failure or clear this route. Do not amplify the parallel workload or substitute a serial replay.
- For the serial CatBoost question compare default against explicit. Require at least 0.20 s per replay, default above 1.25 and explicit at most 1.20 for a backend signal. Check the unrepeated calls separately, labeling totals under 0.20 s as descriptive. An absent prediction keyword and effective extra work warrant guide review. No inference of concurrent default CatBoost oversubscription from a serial example. Do not count documented independent controls as defects, equate a configured pool with CPU use, or generalize to unspecified defaults, thread backends, pipelines, other families or eight-way scaling.

## Coordinator release only

After independent review use one fresh private Linux x86-64 GCP VM, eight available vCPUs, 32 GiB provisioned, one-hour lease. Use the reviewed pushed plans revision with the audit directory in the sparse checkout. Run from that directory. No desktop execution.

```bash
bash briefs/short.sh scale-threads "$REV"
```

The existing `scale*` branch selects locked Python 3.13 dev and study extras. LightGBM is absent from that lock. Add only the [PyPI Linux x86-64 wheel](https://pypi.org/project/lightgbm/4.7.0/#files) verified by SHA-256 without resolving or changing any locked dependencies. Record its version inside the probe. The shell environment starts all six thread variables at one. The largest requested parallel learner allocation is two workers times two threads. Only the isolated default prediction may use all eight.

In [short.sh](short.sh) include `|| $job == scale-threads` in the `one` helper's post-timeout process-group cleanup condition alongside `res-late-*`. This is required because the outer timeout uses foreground mode. Proposed arm follows.

```bash
    scale-threads)
        export PYTHONHASHSEED=0
        printf '%s\n' 'lightgbm==4.7.0 --hash=sha256:d23e922acd891e77212e4d0fbcee9ba973c96dee479491341d05ba595357ebb7' | uv pip install -p "$py" --no-deps --require-hashes --only-binary :all: -r -
        mkdir runs/H-threads
        for cell in blas2 blas1 light2 light1 cat2 cat1 explicit default; do
            file="runs/H-threads/$cell"
            one "h-threads-$cell" "$file" 120 probes/H1/threads.py "$cell"
            test "$(cat "$file.status")" = 0
            test ! -s "$file.stderr"
            test "$(wc -l < "$file.jsonl")" = 3
        done ;;
```

Budget estimate 1–3 minutes of probe work plus startup and transfer. Eight sequential 120-second ceilings, 16 minutes total excluding cleanup. Require 5 GiB available at startup per case. Stop at sampled tree RSS of 3 GiB or available memory below 3 GiB, with the shell's independent 3 GiB reserve. Tree RSS includes the supervisor, estimator, workers and trackers and double counts shared pages. Polling may miss brief peaks. PIDs, short metadata and summaries only. Preserve the environment packet and each case's JSONL, status, stderr and GNU time file in nine private snapshots total. Keep the worker attended with foreground polling. Verify private checksums and contents and push each verified checkpoint via the coordinator. On interruption or any nonzero status, unexpected stderr or record count, retain partials and hold for review. No automatic retry or replacement. Verify worker and disk cleanup.
