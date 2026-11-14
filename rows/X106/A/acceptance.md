# X106 part A acceptance packet

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`, "Acceptance
packet and reviewer verdict"). Comparison plan: [rev 2.2](comparison-plan.md); design reviews
[1](design-review.md) and [2](design-review-2.md) (all components READY at plan review);
[implementation review](implementation-review.md) (merge; its two minors fixed in `1285f5f6`, test-only). The A4 digest changed after that review
(`33e34354`, blake2b to the built-in bytes hash); the acceptance review covers that diff.

```text
Component / public entry point / owner:
  A1 _coefficients_on_constant_cells via ConditionalContrast(...).estimate(...).effect_curve()
  A2 Breslow counts in survival.cox._risk_sets via CoxHazard.fit
  A3a _weighted_auc via result.diagnostics.nuisance_models()
  A4 duplicate-covariate detection in check_covariates via CausalData.from_arrays
  Owner: cloud thread "Implement plans PR 646 next"; reviews: Opus medium subagents.
Baseline revision / candidate revision / evidence directory:
  ace8199645707126bdefa0cac817493bb903ad3c / 33e34354 (A1, A2, A3a code identical to 802a65cd,
  checked by sentinel) / rows/X106/A/evidence/2026-11-14/
Claim: optimization acceptance (A1, A3a, A4); assessed, below practical threshold at 30k with a
  bitwise simplification (A2); withdrawn, below practical threshold (A3b).
Mode: equivalent implementation, bitwise, for all four.
Scope: fixtures of the comparison plan; n ladder 10k, 100k, 300k, 1m (A1); 10k, 300k (A2);
  10k, 100k, 1m (A3a); 10k, 100k, 1m, p in {20, 100} (A4). Explicit logistic/GLM learners,
  folds and seeds as declared. No default learner, fold, draw or grid changed.
Plan/design review: design review 1 REVISE x4, READY x1 (7 majors fixed); design review 2 READY x4.
Measurement: fresh subprocess per arm, PYTHONPATH per worktree, imported path, HEAD and a
  per-component code sentinel checked on every run (320 runs, all isolation_ok, all completed;
  no timeout, guard or failure). Seeded per-pair arm order. Paired log ratios, t intervals.
  Parent-side psutil RSS polling at 20 ms over the process tree; tracemalloc in separate runs.
Acceptance limits: see the comparison plan; fixed before runs. One revision (A4, rev 2.2),
  recorded before its run, with both earlier results kept.
Results: below.
Semantics: every pair bitwise identical in every digest (estimates, variances, influence curves,
  inference and support labels for A1; risk sets, coefficients and fitted state for A2; the AUC
  float and the whole nuisance report for A3a; stored covariate bytes and names for A4). The A1
  nonzero public witness sets constant_arm_cell_plugin on cate_projection[W1[2.0]] in both arms.
  Unit witnesses: tests/unit/test_exact_hot_paths.py (26 tests, mutation controls included).
  Study impact: none (bitwise).
Library/native decision: NumPy and the standard library only.
Verdict per component: A1 READY; A2 READY (simplification, no speed claim at the declared cell);
  A3a READY (acceptance review: READY for all three). A4: REVISE at acceptance review (its rev 2.2
  cell was chosen after the 1m miss); split to branch claude/x106-part-a4; re-measured under
  rev 2.3 at the declared 1m cell with a fresh pilot and fresh pairs: passes, READY on that
  evidence. The part A PR carries A1, A2, A3a; A4 is its own PR.
Rollback / follow-up owner: each component is one function; revert that function alone.
  Post-merge check (done 2026-11-14, main after #684/#685, `drive_main.py`, `postmerge.log`, 3 pairs
  each, all isolation_ok and bitwise): A1 100k estimate 3.24 s to 0.26 s; A3a 1m nuisance_models
  2.76 s to 1.61 s. Consistent with acceptance.
```

## Results

Ratios are baseline over candidate (above 1 means faster) unless marked "c/b". Intervals are 95%
t intervals of the mean paired log ratio, acceptance pairs only (pilot pairs excluded).

| component | cell | pairs | baseline s | candidate s | ratio [95% CI] | limit | verdict |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| A1 | 100k estimate (acceptance) | 7 | 3.402 | 0.235 | 14.52 [13.40, 15.73] | lower ≥ 1.5 | pass |
| A1 | 100k saturated control, P = q = 3 | 7 | 0.245 | 0.229 | c/b upper 1.045 | ≤ 1.05 | pass |
| A1 | 10k control | 7 | 0.146 | 0.050 | c/b upper 0.370 | ≤ 1.10 | pass |
| A1 | 300k (descriptive) | 3 | 45.09 | 0.678 | 66.7 [55.7, 79.9] | none | |
| A1 | 1m (descriptive; baseline completed under the 600 s budget) | 3 | 508.1 | 2.450 | 207.4 [193.2, 222.6] | none | |
| A2 | 10k plain / tied / NaN (bitwise, one pair each) | 1 each | 0.065 / 0.031 / 0.056 | 0.042 / 0.031 / 0.030 | | none | bitwise |
| A2 | 300k (descriptive, one pair) | 1 | 46.43 | 21.52 | 2.16 | none | |
| A3a | kernel, 1m unique predictions with two NaNs (acceptance) | 8 | 0.769 | 0.180 | 4.29 [3.91, 4.71] | lower ≥ 2 | pass |
| A3a | kernel, 100k tied / all tied (bitwise, one pair each) | 1 each | | | 2.79 / 3.66 | none | bitwise |
| A3a | public nuisance_models, 1m (two AUC calls) | 7 | 2.643 | 1.339 | c/b upper 0.552 | ≤ 1.02 | pass |
| A3a | public nuisance_models, 10k control | 7 | 0.0233 | 0.0116 | c/b upper 0.510 | ≤ 1.10 | pass |
| A4 | tracemalloc peak of from_arrays, 1m, p = 20 (3 runs per arm, deterministic) | 3 | 325.2 MiB | 180.3 MiB | 145 MiB less | ≥ 100 MiB less | pass |
| A4 | whole-process peak RSS of the same runs | 3 | 838 to 853 MiB | 850 to 860 MiB | no reduction | reported | see note |
| A4 | time, 1m, p = 20 (rev 2 acceptance) | 7 | 0.721 | | c/b 1.017, upper 1.213 | ≤ 1.15 | REVISE: unresolved by noise (2.2 asks 75 pairs) |
| A4 | time, 10k control | 7 | 0.0035 | | c/b 0.815, upper 0.906 | ≤ 1.10 | pass |
| A4 | time, 100k, p = 100 (rev 2.2; chosen after the 1m miss, so a stress result only) | 26 | | | c/b 0.889, upper 0.987 | ≤ 1.15 | stress, not acceptance |
| A4 | time, 1m, p = 20, median of 5 calls per process (rev 2.3 pilot, seed 31) | 5 | | | sizes n = 15 | | pilot |
| A4 | time, 1m, p = 20, median of 5 calls per process (rev 2.3 acceptance, seed 32) | 15 | 0.844 | 0.736 | c/b 0.868, upper 1.003 | ≤ 1.15 | pass |
| A4 | rev 1 candidate (blake2b): 1m tracemalloc 3, 1m pilot 5, 10k pilot 5 (upper 1.86 on 3 to 4 ms, under the 0.05 s floor), 100k p = 100 one pair (0.615), 100k dup one pair | | | | | | replaced by rev 2 |

Notes.

- **A1** removes a quadratic path: the baseline's estimate stage grows about 3.4 s, 45 s, 508 s
  over 100k, 300k, 1m, the candidate's 0.23 s, 0.68 s, 2.45 s. This explains the assessment's 1m
  conditional-TMLE timeout (180 s combined budget) as a source-supported cause; that timeout ran
  with the band on, which is part K6's concern.
- **A2** makes no claim at its declared 30k cell (the review measured about 1% of the fit there).
  The descriptive 300k pair shows the scan grows to about half of the fit, so the bitwise
  simplification also removes a material cost at larger n; this is one pair and carries no
  interval.
- **A4** saves 145 MiB of traced allocation inside the call at 1m, p = 20, as designed. Whole-process
  peak RSS does not fall in these runs: the fixture's own arrays and the retained copy set the
  process high-water mark before or after the stage, so the saving shows up as lower transient
  allocation, not a lower whole-process peak at p = 20. At larger p the key payload (8np bytes)
  grows with the input and can set the peak; that is not measured here.
- Concurrency: one implementation-review subagent ran small checks during part of the pilot
  phase; no acceptance run overlapped other benchmark work. Environment: the session venv
  (Python 3.13.14, NumPy 2.5.4, SciPy 1.18.1, scikit-learn 1.9.1), the same for both arms; not a
  `uv sync --locked` environment (`environment.json`).
- Raw records: `results.jsonl` (every run), `pilot.log`, `accept*.log`, scripts `child.py`,
  `drive.py`, `stats.py`, `pilot.sh`, `accept.sh`, `sentinels.json`.
- Pair counts. Three cells ran 7 acceptance pairs where the 2.2 rule against the bare ratio asks
  more: the A1 saturated control (35), A4 rev 2 at 1m (9) and A4 rev 2 at 10k (22). Each is a
  nonregression cell whose stage is far under the plan's 0.05 s absolute floor (0.25 s stage, 5%
  is 0.012 s; 3 to 4 ms at 10k), so the floor, not the ratio, decides them and no verdict changes.
  The 10k incremental-RSS limit of plan 2.2 is not read: the 10k stages of A3a and A4 have fewer
  than 3 RSS samples and report as under-sampled.
- Fixture note: the A4 `dup` variant holds 3 duplicated columns plus a signed-zero pair (columns
  0 and 1 are overwritten before the copy), not 5.
- Acceptance review: [acceptance-review.md](acceptance-review.md) (A1, A2, A3a READY; A4 REVISE,
  addressed by rev 2.3 above). Commands of the ad hoc runs are recorded in `accept23.sh`;
  `a4rev23.sh` holds rev 2.3.
