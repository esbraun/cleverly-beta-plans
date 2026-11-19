# X106 part K1 acceptance packet

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`, "Acceptance
packet and reviewer verdict"). Comparison plan: [rev 3](comparison-plan.md); design reviews
[1](design-review.md) and [2](design-review-2.md) (both components READY at rev 2.1; rev 3
re-declared the K1c limits before any K1c run). K1a [implementation review](implementation-review.md):
READY; its minors fixed in cleverly-tmle `114a818a` (test routing counts, an unreachable branch
removed, the roadmap line), witnesses re-run (57 passed).

## K1a: per-fold counterfactual rows

```text
Component / public entry point / owner:
  K1a CausalData.counterfactual_rows (RowDesign) read by _nuisance.fit_nuisances,
  _mechanism_designs, fit_inner_designs and the cross-fit companions, via TMLE(...).fit(...)
  Owner: cloud thread "Trim point TMLE copies and share nuisances"; reviews: Opus medium subagents.
Baseline revision / candidate revision / evidence directory:
  b2cc2573 (main at plan time) / claude/project-thread-bhbvsj 10b4e9e0, code identical to the PR
  head 114a818a except test, docs and one unreachable branch removed (checked by sentinel at run
  time) / rows/X106/K1/evidence/2026-11-15/ (labels M1-M4, T1-T3, S and their pilots)
Claim: optimization acceptance (memory); timing nonregression.
Mode: equivalent implementation, bitwise.
Scope: point TMLE binary-treatment fits with explicit GLM learners, the cells of the comparison
  plan (p = 4, 20, 50; n = 10k, 100k, 300k, 1m; four arms; binary intermediate; cross_fit=False).
  Vector (policy) treatments keep whole designs, as the plan declares. No default learner, fold,
  draw or grid changed. The dose-response preflight memory guard is unchanged (part D owns it).
Plan/design review: review 1 K1a REVISE (majors fixed in rev 2); review 2 READY.
Measurement: fresh subprocess per arm, PYTHONPATH per worktree, imported path, HEAD and a code
  sentinel checked on every run (130 K1a runs, all isolation_ok, all completed). Seeded per-pair
  arm order. Paired log ratios, t intervals. tracemalloc peaks for M cells in separate runs;
  parent-side psutil RSS polling for incremental RSS.
Acceptance limits: comparison plan table, fixed before runs; unchanged.
Results: below.
Semantics: every pair bitwise identical in the whole-fit digest. Unit witnesses
  tests/unit/test_counterfactual_row_designs.py: row equality with memory layout, refusals,
  covariates held by reference, 14 whole-fit paths bitwise against a monkeypatched materialized
  route with RowDesign.rows call counts, secondary-reader routing counts, the process-pool route,
  a mutation control and a same-process memory guard. Study impact: none (bitwise).
Library/native decision: NumPy only.
Verdict: READY (implementation review READY; every acceptance cell passes).
Rollback / follow-up owner: revert the K1a PR; counterfactual_design is unchanged for its callers.
  Post-merge check (done 2026-11-18, main before K1a b2cc2573 against main after #698 96b09c65,
  `run_postmerge.sh`, `postmerge.log`, 3 pairs each, all isolation_ok and bitwise): 300k, p = 50
  tracemalloc peak of fit 899.1 MiB to 670.3 MiB; 100k fit time unchanged (0.35 to 0.43 s both
  arms). Consistent with acceptance.
```

| cell | pairs | baseline | candidate | result | limit | verdict |
| --- | ---: | ---: | ---: | --- | --- | --- |
| M1 300k, p = 50, tracemalloc peak of fit | 3 | 899.1 MiB | 670.2 MiB | 228.9 MiB less (25%) | ≥ 150 MiB and ≥ 15% | pass |
| M2 1m, p = 4 | 3 | 418.2 MiB | 357.2 MiB | 61.0 MiB less | ≥ 50 MiB | pass |
| M3 100k, p = 20, four arms | 3 | 180.6 MiB | 119.5 MiB | 61.0 MiB less | ≥ 48.8 MiB | pass |
| M4 100k, p = 20, binary intermediate | 3 | 191.4 MiB | 127.3 MiB | 64.1 MiB less | ≥ 51.3 MiB | pass |
| T1 100k, p = 4, fit wall (median s) | 11 | 0.373 | 0.358 | c/b 0.944, upper 1.008 | upper ≤ 1.10 | pass |
| T2 300k, p = 50, fit wall | 17 | 11.72 | 11.27 | c/b 0.975, upper 1.017 | upper ≤ 1.10 | pass |
| T3 100k, p = 20, cross_fit=False (descriptive) | 3 | 0.629 | 0.613 | | none | |
| S 10k, p = 4, fit wall | 7 | 0.079 | 0.085 | c/b 1.019, upper 1.149; mean difference under 0.05 s | upper ≤ 1.10 or 0.05 s floor | pass (floor) |
| S incremental RSS of fit (mean MiB) | 7 | 11.39 | 10.82 | candidate 0.57 MiB lower | ≤ 1.05 or 20 MiB floor | pass |

Pilots (5 pairs each, excluded from intervals) sized the acceptance runs: T1 11, S 7, T2 17.

## K1c: raw-word Mammen draws

```text
Component / public entry point / owner:
  K1c multiplier._uint32_words (PCG64 random_raw viewed as uint32, generator state synced) in
  the default Mammen band fill, via TMLE(...).fit(...) with simultaneous bands on.
  Owner: as K1a.
Baseline revision / candidate revision / evidence directory:
  5d34744c (main after K6 #692) / claude/x106-k1c-main 7148fc44 (sentinels main2, k1c) /
  rows/X106/K1/evidence/2026-11-15/ (labels K1c-A, K1c-S, K1c-L and their pilots)
Claim: optimization acceptance (band stage and whole fit at 100k).
Mode: equivalent implementation, bitwise (same draws, same full generator state afterwards).
Scope: the fast route applies to the exact PCG64 type, little-endian, no buffered uint32, even
  word count; every other generator keeps rng.integers. No draw, seed or band changed.
Plan/design review: review 1 K1c REVISE (kernel changed in rev 2); review 2 READY; rev 3 split
  part 2 to K6 and re-declared the limits before any K1c run.
Measurement: as K1a (50 K1c runs, all isolation_ok, all completed).
Acceptance limits: rev 3: K1c-A bands lower ≥ 1.15, K1c-F fit lower ≥ 1.08, K1c-S plan 2.2
  small-data limit; withdrawal if a pilot ratio sits at or below its limit or n > 30.
Semantics: every pair bitwise identical in the whole-fit digest. Unit witnesses
  tests/unit/test_multiplier_words.py: words and full state equal the integers route across
  shapes and seeds, fallback for other generators and odd counts, a fast-route spy, and a
  swapped-half mutation control. K6's tests/unit/test_exact_hot_paths.py passes unchanged.
  Study impact: none (bitwise).
Library/native decision: NumPy only.
Verdict: READY (implementation review READY; minors fixed in the K1c PR; every acceptance cell passes).
Rollback: revert _uint32_words to rng.integers(0, 2**32, dtype=np.uint32).
```

Ratios are baseline over candidate (above 1 is faster) except "c/b".

| cell | pairs | baseline s (median) | candidate s | result [95% CI] | limit | verdict |
| --- | ---: | ---: | ---: | --- | --- | --- |
| K1c-A 100k, seven targets, bands stage | 10 | 6.72 | 4.61 | 1.449 [1.391, 1.510] | lower ≥ 1.15 | pass |
| K1c-F 100k, the same fit, fit wall | 10 | 7.15 | 5.05 | 1.412 [1.354, 1.473] | lower ≥ 1.08 | pass |
| K1c-S 10k, fit wall | 7 | 0.724 | 0.510 | c/b 0.716, upper 0.768 | upper ≤ 1.10 | pass |
| K1c-L 1m, bands stage (descriptive) | 3 | 104.7 | 88.5 | 1.147 [1.011, 1.301] | none | |
| K1c-L 1m, fit wall (descriptive) | 3 | 109.6 | 93.0 | 1.143 [0.999, 1.308] | none | |

Pilots (5 pairs, seeds 401 and 402) sized K1c-A at 10 pairs (bands 10, fit 8) and K1c-S at 7.
The 100k gain is above the 1.28 the plan expected from stage-0 kernels; at 1m the band is
dominated by the matrix product and the gain falls to about 1.15.
