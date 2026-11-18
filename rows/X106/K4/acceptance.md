# X106 part K4 acceptance packet

Format: the review procedure's acceptance packet. The harness, raw records (`results.jsonl`) and
`environment.json` are in [`evidence/2026-11-18/`](evidence/2026-11-18/).

```text
Component / public entry point / owner:
  K4, training-support preflight unit counts (estimators/tmle.py: _units_up_to_two, used by
  TMLE._check_training_support), reached by every TMLE-family point fit (TMLE, DR-TMLE,
  AdaptiveIPTW, C-TMLE). Owner: cloud thread "Profile AdaptiveIPTW, importance and Cox at scale".

Baseline revision / candidate revision / evidence directory:
  baseline cleverly-tmle b2cc2573. Candidate claude/x106-part-k4 9d563739 for every pilot and
  acceptance record. Evidence: rows/X106/K4/evidence/2026-11-18/.

Claim: optimization acceptance. Mode: E, equivalent (every refusal decision and message equal).

Scope: the probe's AdaptiveIPTW and point TMLE at 1m and 10k; C-TMLE (greedy) and three-arm
  AdaptiveIPTW at 1m, descriptive; the captured _check_training_support call at 1m and 100k,
  unclustered and with 10,000 clusters of 100. Seed 20261114, threads 1.

Plan/design review: K4/comparison-plan.md rev 2.1; K4/design-review.md, READY after two
  rounds. Implementation review: K4/implementation-review.md, READY; both findings fixed in
  9d563739 before any pilot.

Measurement: fresh subprocess per run, stage wall times, 20 ms process-tree RSS polling, 12 GiB
  guard, arms isolated by worktree PYTHONPATH with an import-path check and a code-hash sentinel
  that differs between arms (true in every record). Seeded arm order per pair. 5-pair pilot per
  acceptance and nonregression cell; acceptance pairs fresh, counts from the plan 2.2 rule.
  No run failed, timed out or hit the guard.
```

## Results

Every pair's output digest is equal between arms.

| cell | n | baseline s | candidate s | ratio, base over candidate | 95% bounds | rule | verdict |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| kernel, unclustered | 1m | 0.609 | 0.059 | 10.30 | 9.70 to 10.92 | lower bound at least 5 | pass |
| public AdaptiveIPTW | 1m | 5.376 | 5.030 | 1.07 | 0.993 to 1.155 | candidate over baseline upper bound at most 1.02 (here 1.007) | pass |
| public point TMLE | 1m | 3.202 | 2.741 | 1.17 | 1.099 to 1.247 | as above (0.910) | pass |
| small-data AdaptiveIPTW | 10k | 0.151 | 0.151 | 1.00 | 0.949 to 1.051 | 1.10 time limit or 0.05 s floor; RSS 1.05 or 20 MiB floor | pass (mean difference 0.3 ms, under the floor; incremental RSS 10 / 10 MiB) |

Pilots set 7 pairs for every 1m cell. The 10k pilot asked for 15; that cell passes on the plan
2.2 absolute floor (mean difference 0.3 ms against 50 ms), so the pair count does not bind.

Descriptive (3 pairs each):

| cell | n | baseline s | candidate s | ratio |
| --- | ---: | ---: | ---: | ---: |
| kernel, 10,000 clusters of 100 | 1m | 0.132 | 0.080 | 1.64 |
| kernel, unclustered | 100k | 0.045 | 0.005 | 8.29 |
| C-TMLE greedy fit | 1m | 110.2 | 106.2 | 1.04 |
| three-arm AdaptiveIPTW fit | 1m | 8.43 | 7.90 | 1.07 |

Memory is unchanged: incremental fit RSS 529 / 529 MiB (AdaptiveIPTW 1m) and 442 / 439 MiB
(TMLE 1m).

## Verdict

K4 READY. The preflight count is 10x faster at 1m, the public fits gain 7% (AdaptiveIPTW) and
17% (point TMLE) and regress nowhere, and refusals are unchanged (fast-suite witnesses in
`tests/unit/test_training_support_counts.py`; the implementation review's 20,000-case fuzz found
no disagreement with the full count). The plan row's invariant cache stays closed at stage 0
(below the practical threshold).

Post-merge check: one `AdaptiveIPTW` probe fit at 1m on main, digest equal to the acceptance
records.

Post-merge check, done (11-18): K4 merged as cleverly-tmle #705 (main 1a56a2bf). Under the
acceptance environment (BLAS and OpenMP threads 1, children pinned to cores 0-1), the
AdaptiveIPTW probe fit at 1m on main gives digest `817ca765…`, equal to every acceptance and
pilot record. Without the thread settings, any revision, b2cc2573 included, gives `614c3bf6…`:
the threaded reductions round differently, and the code is not the cause.
