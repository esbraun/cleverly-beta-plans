# X106 part K8 acceptance packet

Format: the review procedure's acceptance packet. The harness, raw records (`results.jsonl`),
logs and `environment.json` are in [`evidence/2026-11-18/`](evidence/2026-11-18/).

```text
Component / public entry point / owner:
  K8a, log likelihood alone in the Cox step-halving trials; K8b, the Cox information built in
  column blocks (survival/cox.py: _loglik_terms, _loglik, _loglik_parts, CoxHazard.fit,
  partial_log_likelihood), reached by CoxHazard.fit and every ContinuousSurvivalTMLE fit that
  selects over the default hazard library. Owner: cloud thread "Profile AdaptiveIPTW,
  importance and Cox at scale".

Baseline revision / candidate revision / evidence directory:
  baseline cleverly-tmle b2cc2573. K8a arm 2f919cff. Candidate claude/x106-part-k8 ea6aaa2e for
  the pilots and most acceptance records, e6ada608 for the rest; e6ada608 changes a comment and
  tests only. Evidence: rows/X106/K8/evidence/2026-11-18/.

Claim: optimization acceptance. Mode: E, bitwise (every float of the fit, and the package's
  warnings, identical; NumPy RuntimeWarnings drawn from the same messages, count not fixed).

Scope: CoxHazard(terms) defaults on the plan's fixture (seed 20261114): p = 4 main, p = 20 main
  is profiled only, p = 20 interaction (q = 39); n in {10k, 100k, 300k, 1m}; threads 1.

Plan/design review: K8/comparison-plan.md rev 3; K8/design-review.md, READY after three
  rounds. Implementation review: K8/implementation-review.md, merge after fixes; all findings
  fixed in e6ada608 (the RuntimeWarning claim restated, the fit witnesses also run through
  one-row blocks).

Measurement: fresh subprocess per run, stage wall times, 20 ms process-tree RSS polling, 12 GiB
  guard, worktree isolation with an import-path check and a code-hash sentinel per component
  that differs between the two arms (true in every record), seeded arm order, 5-pair pilots,
  tracemalloc runs separate from timed runs. The K8a vs K8 cell's first acceptance run was
  skipped by a resume bug in drive.py (it matched other cells' records); it ran afterwards as
  label accept-k8b with its own seed, and the bug is fixed.
```

## Results

Every timed pair's output digest (coefficients, baseline times and jumps, convergence flag,
shift) is equal between arms.

| cell | arms | baseline s | candidate s | ratio | 95% bounds | rule | verdict |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| K8, 100k, p = 20 interaction | baseline vs candidate | 32.0 | 15.2 | 2.02 | 2.00 to 2.05 | lower bound at least 1.5 | pass |
| K8a, 100k, p = 20 interaction, 9 pairs | baseline vs K8a | 32.0 | 18.2 | 1.80 | 1.73 to 1.88 | lower bound at least 1.5 | pass |
| K8b time, 100k, p = 20 interaction | K8a vs candidate | 18.7 | 14.3 | 1.31 | 1.28 to 1.35 | candidate over K8a upper bound at most 1.15 (here 0.78) | pass |
| nonregression, 100k, p = 4 main | baseline vs candidate | 0.393 | 0.255 | 1.54 | 1.49 to 1.59 | upper bound of candidate over baseline at most 1.10 | pass (faster) |
| small data, 10k, p = 4 main | baseline vs candidate | 0.040 | 0.025 | 1.55 | 1.42 to 1.69 | plan 2.2 limits | pass (faster; incremental RSS 1 / 0 MiB) |
| small data, several blocks, 10k, p = 20 interaction | baseline vs candidate | 2.52 | 1.05 | 2.41 | 2.31 to 2.51 | plan 2.2 time limit | pass (faster) |

Memory:

| cell | metric | K8a or baseline | candidate | rule | verdict |
| --- | --- | ---: | ---: | --- | --- |
| K8b memory, 100k, p = 20 interaction | fit tracemalloc peak, 3 runs each | 3,611 MiB (K8a) | 237.5 MiB | at most 1/5 | pass (1/15) |
| same, timed pairs | incremental fit RSS; whole-process peak | 3,640; 3,880 MiB (K8a) | 264; 495 MiB | reported | |
| small data, 10k, p = 20 interaction | incremental fit RSS | 362 MiB (baseline) | 130 MiB | plan 2.2 RSS limit | pass |

Descriptive:

| cell | baseline | candidate |
| --- | --- | --- |
| ladder, 300k, p = 20 interaction, 3 pairs | timed out at the 600 s budget in all three, peak 11.05 GB (censored) | completed in 340 to 413 s, peak 987 MiB |
| capacity, 1m, p = 20 interaction, 1 run each | stopped by the 12 GiB guard after 10 s (censored) | completed in 245 s, peak 2,793 MiB |

The 300k candidate fit takes longer than the 1m one. Both run one-row blocks, so the difference
comes from the fit path, the Newton and halving steps each fixture needs. No timing claim is made
for either; both are descriptive.

## Verdict

K8 READY. At 100k with 39 design columns the Cox fit is 2.0x faster and its fit memory is 15x
smaller. K8a alone gives 1.8x, and K8b adds 1.3x while cutting the fit's traced peak from
3.6 GB to 238 MiB. Fits the baseline cannot finish within 12 GiB (1m rows) now finish under
3 GB. Outputs are bitwise.

Post-merge check: `CoxHazard("interaction").fit` at 100k, p = 20 once on main, digest equal to
the acceptance records. After merge, the C1 thread gets the post-K8 Cox peak model
(about 4.5 block budgets plus four `8 n q` arrays per call) as a candidate nuisance-phase term.

Merge note (11-18): Fix-17 (cleverly-tmle #699) merged first and bounds the linear predictor's
spread before a halving trial is evaluated. K8 merges it at 7fea5c53, where the trial calls
`_loglik` after the bound check. The fit witnesses pass on the merge (bitwise against the
one-array construction, production and one-row blocks). The acceptance timings were measured
before the bound and are not rerun: on main and on K8 alike, the bound adds one `Zs @ trial`
product and `ptp` per trial, which is small next to the information K8 builds. The post-merge
check below runs on main with the bound in place.

Post-merge check, done (11-18): K8 merged as cleverly-tmle #704 (main 966041c1, after Fix-17).
`CoxHazard("interaction").fit` at 100k, p = 20, on main, in the acceptance environment, gives
digest `c8d8cc6c3946…`, equal to all 82 acceptance and pilot records of that cell (baseline, K8a
and K8 alike).
