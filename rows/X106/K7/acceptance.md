# X106 part K7 acceptance packet (K7a)

Format: the review procedure's acceptance packet. The harness, raw records (`results.jsonl`) and
`environment.json` are in [`evidence/2026-11-18/`](evidence/2026-11-18/).

```text
Component / public entry point / owner:
  K7a, variable_importance(..., keep_fits=True) (variable_importance.py, _warnings.muted).
  K7b (planned-fit count) is deferred until part I merges. Owner: cloud thread "Profile
  AdaptiveIPTW, importance and Cox at scale".

Baseline revision / candidate revision / evidence directory:
  baseline cleverly-tmle b2cc2573. Candidate claude/x106-part-k7 ba41c1e7 for every acceptance
  record (half the pilots ran on 76da5ac3; ba41c1e7 changes only the keep_fits=False summary
  note, facts and tests). Evidence: rows/X106/K7/evidence/2026-11-18/.

Claim: optimization acceptance (memory), with the default unchanged. Mode: E for the default
  (outputs bitwise); A for keep_fits=False (same entries, frame and warnings; the summary writes
  the fits' warnings out instead of pointing at result.fits).

Scope: TMLE template with GLM binomial outcome and logistic treatment learners, 3 folds, binary
  candidates, p = 4 covariates, C in {5, 10, 20}, n in {10k, 100k, 1m}, seed 20261114, threads 1.

Plan/design review: K7/comparison-plan.md rev 2.1; K7/design-review.md, K7a READY after two
  rounds. Implementation review: K7/implementation-review.md, merge after fixes; all eight
  findings fixed in ba41c1e7 before the acceptance runs.

Measurement: as part K8's packet (fresh subprocess, 20 ms process-tree RSS, 12 GiB guard,
  worktree isolation with a sentinel that differs between arms, seeded arm order, 5-pair
  pilots). tracemalloc runs are separate from timed runs. The default and option cells share the
  baseline's case, so their records carry the cell's seed.
```

## Results

Every timed pair's digest (entries, influence curves, frame, both summaries and repr) is equal
between the baseline default and the candidate default. The option arm's digest differs only
where its summary differs (none of these fixtures warns).

| cell | arms | metric | baseline | candidate | rule | verdict |
| --- | --- | --- | ---: | ---: | --- | --- |
| retention, 100k, C = 20 | default vs `keep_fits=False` | bytes kept alive after the call (tracemalloc) | 584.9 MiB | 18.3 MiB | at most 1/10 | pass (1/32) |
| peak, 100k, C = 20 | same | incremental call RSS, 5 timed pairs | 730 MiB | 177 MiB | at most 1/2 | pass |
| peak, 100k, C = 20 | same | tracemalloc peak, 3 runs | 703.8 MiB | 165.6 MiB | at most 1/2 | pass |
| one at a time, 100k, `adjust_for_other_candidates=False` | candidate option | tracemalloc peak C = 20 over C = 5 | 321.9 / 102.8 (default) | 59.2 / 47.7 = 1.24 | at most 1.5 | pass |
| default unchanged, 100k, C = 10, 25 pairs | default vs default | call wall, candidate over baseline upper bound | 6.098 s | 6.157 s | at most 1.05 | pass (1.019) |
| default unchanged, 100k, C = 10 | same | retained bytes | 217.45 MiB | 217.74 MiB | within 1 MiB plus facts | pass (0.29 MiB) |
| option cost, 100k, C = 10, 7 pairs | default vs option | call wall upper bound | 6.081 s | 6.466 s | at most 1.15 | pass (1.089) |
| small data, 10k, C = 5, default | default vs default | wall; incremental RSS | 0.297 s; 19 MiB | 0.305 s; 19 MiB | 1.10 or 0.05 s floor; 1.05 or 20 MiB floor | pass (upper bound 1.080) |
| small data, 10k, C = 5, option | default vs option | wall; incremental RSS | 0.310 s; 19 MiB | 0.336 s; 13 MiB | 1.15 or 0.05 s floor | pass on the floor (upper bound 1.18, mean difference 26 ms) |
| capacity, 1m, C = 20 | default vs option, 1 run each | completion, peak RSS | completed, 7,643 MiB, 298 s | completed, 2,228 MiB, 281 s | descriptive | 3.4x lower peak |

Pilot counts: 25 pairs for the default-unchanged cell (run at C = 10, within the 30-pair limit),
7 for the option-cost cell. The 10k cells' pilots asked for 12 and 70 pairs; both pass on the
plan 2.2 absolute floor, which does not depend on the pair count.

## Verdict

K7a READY. `keep_fits=False` keeps 1/32 of the memory after the call and a quarter of the peak at
100k with 20 candidates, holds the peak nearly flat in the number of candidates, and costs about
6% wall time. The default is bitwise unchanged and costs nothing measurable. K7b stays open until
part I merges.

Post-merge check: one `k7:4:20` call per setting at 100k on main; retained bytes as above.

Post-merge check, done (11-18): K7a merged as cleverly-tmle #706 (main c4653315). One traced
`k7:4:20` call per setting at 100k on main, in the acceptance environment: the default retains
585.2 MiB (acceptance 584.9) and `keep_fits=False` retains 18.3 MiB (acceptance 18.3). The traced
peaks are 704.1 and 165.6 MiB. The 0.3 MiB on the default is within the cell's 1 MiB tolerance.
