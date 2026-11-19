# X106 part J2 acceptance packet (J2a, J2c)

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`,
"Acceptance packet and reviewer verdict"). Comparison plan: [rev 2 with rev 3 and rev 4
declarations](comparison-plan.md); [design review](design-review.md); implementation reviews
[J2a](implementation-review-j2a.md) and [J2c](implementation-review-j2c.md);
[acceptance review 1](acceptance-review.md): a1, a3, c2 READY; a2, a4 REVISE (T1 below its
declared limit); c1 REVISE on missing bitwise cells and the 10k wall cell. This packet is rev 2,
after the rev 4 declarations (`436f9dc`) and re-runs. J2d (retention guard), J2e (`hazard_clever`
views) and a re-plan of a2 and a4 are not in it.

```text
Component / public entry point / owner:
  J2a: longitudinal fit-scoped weak cache, a1 (per-plan and per-node arrays shared across
  horizons while held, read-only) and a3 (fluctuation reuse of the observed arm), reached by
  LTMLE, SDR, IPSI, longitudinal MTP and learned-regimen fits through _fit_draw. a2 and a4 are
  withdrawn from this change (reverted on the branch).
  J2c: hazard LTMLE per-horizon state release (c1) and LTMLE(max_memory_bytes=) under the
  existing-guard rule R2 (c2), reached by LTMLE(survival_model="hazard").
  Owner: cloud thread "Cache longitudinal designs and release training state"; reviews: Opus
  medium subagents.
Baseline revision / candidate revision / evidence directory:
  main 70ccd44 / J2a e96e173 (shipping head 30fabef adds a module-docstring rewording only),
  J2c f87e193 / rows/X106/J2/evidence/2026-11-18/
  Main has since moved to 543c874 (C2c, continuous-time survival only); no file of either part
  overlaps it.
Claim: J2a memory acceptance (S8 retained 1.74x, incremental RSS 1.66x), wall no worse, no
  memory regression elsewhere; no wall-time gain claimed. J2c memory acceptance (hazard_t8 traced
  peak 1.94x, RSS 1.98x), wall no worse; c2 keeps every constant, so no default outcome changes.
Mode: equivalent implementation, bitwise (E); c2 is a guard under R2 (G).
Scope: acceptance cells at 100k (S8, E8, D8, I8, I32, hazard_t8), small data at 10k (long_tmle,
  hazard) and S8 at 50k (rev 3 declaration 3); untimed bitwise configurations at 10k; descriptive
  cells at 100k, 300k and 1m (round 1, J2a with a2 and a4; listed as such). Explicit GLM/logistic
  learners, 3 folds, seeds as declared.
Measurement: fresh subprocess per arm, PYTHONPATH per worktree; imported path, HEAD and the
  component sentinel checked on every run against sentinels-<component>.json (J2a regenerated
  for e96e173; round 1's kept as sentinels-J2a-round1.json). Seeded per-pair arm order. Paired
  log ratios, t intervals. psutil RSS polling at 20 ms (rev 4: a psutil error skips one sample).
  Traced cells under tracemalloc in separate runs, two runs per arm, equal.
Acceptance limits: plan rev 2 plus rev 3 and rev 4 declarations, each committed before the runs
  it governs (rev 4's J2c-N1 count note, c1ec453, was committed with the first line of the
  acceptance file; its count comes from the pilot alone and it changes no limit).
Results: below.
Semantics: every timed pair bitwise and isolation true. Untimed cells: below. Mutation controls:
  implementation reviews (the a1 and a3 controls stand; a2 and a4's left with their tests).
Study impact: none (bitwise; c2 keeps the constants). No study or canonical file writes into a
  longitudinal result array (searched, below).
Library/native decision: NumPy only.
Verdict per component: acceptance re-review READY for a1, a3, c1, c2; a2 and a4 withdrawn.
  Its minor and nit findings are addressed below.
Rollback: J2a and J2c are separate PRs; each reverts alone.
Post-merge: J2a merged as #721 (main a7a045c). S8 100k, 3 pairs (`postmerge-j2a.jsonl`): RSS
  1.66x against 70ccd44 (per pair 1.658, 1.654, 1.666; digests differ from 70ccd44 because main
  gained other merged changes since) and bitwise against main's pre-merge parent 1231ef9.
  J2c merged as #720 (main 51e1f9a). hazard_t8 100k, 3 pairs (`postmerge-j2c.jsonl`) against
  the pre-merge parent a7a045c: RSS 1.977x (per pair 1.976, 1.979, 1.975), bitwise.
```

## Results (rev 4, the shipping heads)

Ratios baseline over candidate unless marked c/b; 95% t intervals of the mean paired log ratio.

| cell | pairs | baseline | candidate | ratio [95% CI] | limit | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| J2a-M1 S8 100k retained traced | 2 per arm, equal | 658.5 MiB | 379.3 MiB | 1.736 | at least 1.5 | pass |
| J2a-M2 S8 100k incremental RSS | 7 (seed 93) | 685.8 MiB | 413.8 MiB | 1.657 [1.655, 1.659] | lower at least 1.2 | pass |
| J2a-M3 S8 100k wall, c/b | 7 | 7.85 s | 7.10 s | 0.904 [0.880, 0.928] | upper at most 1.15 | pass |
| J2a-P1 traced peak S8 / E8 / D8 / I8 / I32, c/b | 2 per arm, equal | 670.8 / 195.0 / 405.1 / 446.3 / 1753.7 MiB | 391.6 / 182.8 / 399.1 / 440.3 / 1729.4 MiB | 0.584 / 0.937 / 0.985 / 0.987 / 0.986 | at most 1.05 each (E8 to I32) | pass |
| J2a-P2 E8 incremental RSS, c/b | 7 (seed 95) | 217.0 MiB | 208.6 MiB | 0.961 [0.952, 0.970] | upper at most 1.05 | pass |
| J2a-P2 D8, c/b | 7 | 422.6 MiB | 423.0 MiB | 1.001 [0.996, 1.006] | upper at most 1.05 | pass |
| J2a-P2 I8, c/b | 7 | 478.2 MiB | 481.4 MiB | 1.007 [0.998, 1.015] | upper at most 1.05 | pass |
| J2a-P2 I32, c/b | 7 | 1843.4 MiB | 1841.3 MiB | 0.999 [0.994, 1.004] | upper at most 1.05 | pass |
| J2a-N1 long_tmle 10k wall, c/b | 14 (seed 97) | 0.129 s | 0.119 s | 0.926 [0.882, 0.973] | upper at most 1.10 | pass |
| J2a-N1 long_tmle 10k RSS, c/b | 14 | 5.2 MiB | 5.1 MiB | 0.980 [0.966, 0.994] | 1.05 or 20 MiB floor | pass |
| J2a-N2 S8 50k wall, c/b | 7 (seed 99) | 3.97 s | 3.67 s | 0.924 [0.901, 0.948] | upper at most 1.10 | pass |
| J2a-N2 S8 50k RSS, c/b | 7 | 349.6 MiB | 213.4 MiB | 0.610 [0.608, 0.612] | upper at most 1.05 | pass |
| J2c-M1 hazard_t8 100k traced peak | 2 per arm, equal | 860.7 MiB | 443.4 MiB | 1.941 | at least 1.4 | pass |
| J2c-M1 retained traced (reported) | 2 per arm, equal | 328.9 MiB | 243.5 MiB | 1.351 | none | |
| J2c-M2 hazard_t8 100k incremental RSS | 6 of 7 (round 1) | 887.6 MiB | 448.4 MiB | 1.980 [1.978, 1.981] | lower at least 1.2 | pass |
| J2c-M3 hazard_t8 100k wall, c/b | 7 (round 1) | 17.42 s | 17.10 s | 0.981 [0.955, 1.009] | upper at most 1.15 | pass |
| J2c-N1 hazard 10k wall, median of 5 fits, c/b | 25 (seed 103) | 0.188 s | 0.192 s | 1.023, upper 1.066; difference upper 0.013 s | 1.10 or 0.05 s floor | pass |
| J2c-N1 hazard 10k RSS, c/b | 25 | 18.0 MiB | 16.7 MiB | 0.927, upper 0.933 | 1.05 or 20 MiB floor | pass |

J2c's head did not change between rounds, so its round 1 memory and wall cells stand; only its
10k wall cell was re-measured (rev 4 declaration 3). S8 at 10k, 20k and 30k refuses on the
baseline with a singular GLM, and at 10k on the J2a candidate with the same error
(`s8-refusals.log`).

The J2a candidate is slower than round 1's (S8 100k wall ratio 0.90 against 0.75), consistent with
T2: round 1's wall gain came partly from a2. The cache's docstring states that only the sources of
kept values outlive their readers; P1 shows every traced peak at or below the baseline's.

## Untimed bitwise cells

`bitcells.py`, one process per configuration, n = 10,000; each record stores the arm's HEAD and
import path. Rev 4: `bit-r4-base.jsonl` against `bit-r4-j2a.jsonl` (`e96e173`), and
`bit-r4-base-j2c.jsonl` against `bit-r4-j2c.jsonl` (`f87e193`). Round 1's files (J2a `9fd2f83`)
are kept.

All 31 configurations are bitwise base against J2a: LTMLE end of study and survival at 1 and 3
folds, two competing causes, repeated outcome, rule, known stochastic policy, MTP shift with 10
density bins, incremental odds through IPSI, learned regimen, weights, clusters,
`markov_order=1`, MSM, `repeats=2`, SDR, IPSI, hazard held and multi-node coin policy (iterative
and one-step), `SurvivalCTMLE`, `SurvivalDRTMLE`, `SequentialGComputation`
(`simultaneous=False`), `SequentialIPW`, `ParametricGFormula`, `StructuralNestedMean`, LTMLE
survival at `n_jobs=2`, and after a fit `truncation_curve()`, `diagnostics.run_all()` and a
placebo refuter. LTMLE with incremental odds refuses with the same `CapabilityError` on both arms
(IPSI covers it).

Base against J2c, 10 configurations, all bitwise: hazard held and multi-node coin (iterative and
one-step), LTMLE survival, and the five rev 4 cells the review asked for: hazard MSM
(`targeting="one_step"`, which hazard MSM requires), hazard MTP (continuous baseline dose,
`Shift(0.0)` and `Shift(0.5)`, 10 bins; the generator's discrete dose asks for `dose_atoms=`),
hazard with two competing causes, hazard with `step_bound=0.5`, and a hazard fit followed by
`truncation_curve`, `diagnostics.run_all()` and the placebo refuter. After the re-review, an
eleventh: a multi-node coin-policy hazard fit followed by the same three calls, which replays
through `_path_inputs(capped=False)` (`bit-r4b-*.jsonl`), bitwise.

## Read-only search

`tests/studies/`, `tests/canonical/`, `docs/` and `src/` were searched for in-place writes
(`x[...] =`, augmented assignment, `fill`, `sort`, `out=`, `np.copyto`, `np.put`, `np.place`) into
`cumulative`, `cumulative_unbounded`, `clever`, `targeted`, `at_risk`, `following` and
`counterfactual`. No hit there. CI on the J2a PR then found one writer in `tests/unit/test_boundary_node_variance.py` (`_loading` narrowed `step.trained_on` in place, which on main also mutated the fit's record); the test now copies first (`faaa8a1`). The broad targeted run of the J2a implementation review (4,007 passed)
and the fast suite in CI cover the remaining readers.

## H17 cells

`h17cells.py` records every `path_peak` call while it fits each registered fit label of
`canonical_hazard_multinode` at its study sizes (`PRIMARY_N = 2_000`, and the root-n ladder's
`RATE_SIZES = (1_600, 2_000, 8_000)` for the base label); `hazard_multinode_pilot` (`PILOT_N =
2_000`) and `hazard_multinode_properties` fit the same labels through `study.fit`. Largest
prediction per fit (`h17cells.log`), at `STUDY_JOBS = 2`, against the 2,048 MiB limit:

| label | n | T | U | J | p | predicted peak per worker |
| --- | --- | --- | --- | --- | --- | --- |
| base | 1,600 | 3 | 13 | 1 | 5 | 19.5 MiB |
| base | 2,000 | 3 | 13 | 1 | 5 | 24.4 MiB |
| base | 8,000 | 3 | 13 | 1 | 5 | 97.7 MiB |
| four | 2,000 | 4 | 18 | 1 | 6 | 44.9 MiB |
| onestep | 2,000 | 3 | 10 | 1 | 5 | 18.8 MiB |
| msm | 2,000 | | | | | not reached (static paths only) |

Each is under 5 per cent of the limit; c2 changes neither the prediction nor the limit at the
default. The known-policy multi-node fixtures under `tests/unit/` are the 24 `PEAKS` rows of
`test_hazard_multinode.py` (eight fixtures, prediction over measured peak 1.18 to 1.46 on the
committed code, comparison plan "c2 measurements").

## Descriptive cells (round 1)

Run on round 1's J2a head `9fd2f83`, which included a2 and a4, so the J2a wall ratios
below overstate the shipping head's (compare M3: 0.75 in round 1, 0.90 in rev 4); the memory
ratios are a1's and a3's plus a2's. Three pairs each, seed 89, no limit (`desc-j2a.jsonl`, `desc-j2c.jsonl`). Every pair completed,
bitwise, isolation true. Ratios baseline over candidate of the arm means.

| cell | wall s | ratio | incremental RSS MiB | ratio |
| --- | --- | --- | --- | --- |
| long_tmle 100k | 0.87 to 0.77 | 1.13 | 52 to 50 | 1.04 |
| long_sdr 100k | 1.13 to 1.01 | 1.11 | 101 to 102 | 0.99 |
| long_ipsi 100k | 1.66 to 1.42 | 1.16 | 128 to 128 | 1.00 |
| mtp 100k | 4.12 to 4.14 | 1.00 | 160 to 162 | 0.99 |
| learned 100k | 1.13 to 0.86 | 1.32 | 55 to 55 | 1.00 |
| msm 100k | 0.98 to 0.80 | 1.23 | 72 to 69 | 1.05 |
| E8 300k | 11.82 to 9.36 | 1.26 | 625 to 599 | 1.04 |
| D8 300k | 20.10 to 16.54 | 1.22 | 1,251 to 1,270 | 0.99 |
| I8 300k | 29.66 to 25.77 | 1.15 | 1,397 to 1,421 | 0.98 |
| S8 300k | 23.64 to 17.33 | 1.36 | 2,051 to 1,241 | 1.65 |
| S8 1m | 82.46 to 62.74 | 1.31 | 6,758 to 4,051 | 1.67 |
| J2c hazard 100k | 1.85 to 1.94 | 0.95 | 119 to 109 | 1.10 |
| J2c hazard_t8 300k | 62.57 to 60.53 | 1.03 | 2,526 to 1,278 | 1.98 |

S8 at 1m: whole-process peak 7,195 to 4,488 MiB. The `SurvivalCTMLE` traced-peak cell at the J1
fixture was not run; `SurvivalCTMLE` and `SurvivalDRTMLE` are bitwise in the untimed cells, and
the cache's entries die with their values (fast-suite guard), so J1's release is not undone by a
held reference.

## Round 1 record (J2a superseded; J2c memory cells carried into rev 4)

Kept as the failed run that rev 4 declaration 1 reports. Round 1 ran J2a at `9fd2f83` (a1 to a4).

Ratios are baseline over candidate (above 1 means the candidate is smaller or faster) unless
marked c/b. Intervals are 95% t intervals of the mean paired log ratio over the acceptance pairs
only. Means are arm means of the stage `fit`.

| cell | pairs | baseline | candidate | ratio [95% CI] | limit | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| J2a-M1 S8 100k retained traced | 1 per arm, repeated | 658.5 MiB | 379.3 MiB | 1.736 | at least 1.5 | pass |
| J2a-M2 S8 100k incremental RSS | 7 | 686.8 MiB | 414.0 MiB | 1.659 [1.654, 1.663] | lower at least 1.2 | pass |
| J2a-M3 S8 100k wall, c/b | 7 | 8.19 s | 6.16 s | 0.753 [0.735, 0.771] | upper at most 1.15 | pass |
| J2a-P1 E8 / D8 / I8 / I32 traced peak, c/b | 1 per arm | 195.0 / 405.1 / 446.3 / 1753.7 MiB | 186.5 / 406.0 / 447.2 / 1754.5 MiB | 0.956 / 1.002 / 1.002 / 1.000 | at most 1.05 each | pass |
| J2a-P2 E8 incremental RSS, c/b | 7 | 217.4 MiB | 206.9 MiB | 0.952 [0.943, 0.960] | upper at most 1.05 | pass |
| J2a-P2 D8, c/b | 7 | 421.7 MiB | 429.2 MiB | 1.018 [1.015, 1.021] | upper at most 1.05 | pass |
| J2a-P2 I8, c/b | 7 | 481.1 MiB | 490.6 MiB | 1.020 [1.013, 1.027] | upper at most 1.05 | pass |
| J2a-P2 I32, c/b | 7 | 1844.1 MiB | 1867.1 MiB | 1.012 [1.007, 1.017] | upper at most 1.05 | pass |
| J2a-T1 I8 wall | 9 | 10.34 s | 9.32 s | 1.109 [1.079, 1.140] | lower at least 1.09 (declaration 1; plan rev 2: 1.05) | **not met at 1.09**; met at 1.05 |
| J2a-T2 I8 wall, candidate over candidate without a2 | 3 | 8.63 s (cand) | 9.16 s (no a2) | 0.943 [0.854, 1.041] | descriptive | a2 about half of T1 |
| J2a-N1 long_tmle 10k wall, c/b | 7 | 0.132 s | 0.113 s | 0.853 [0.737, 0.987]; difference upper 0.0002 s | 1.10 or 0.05 s floor | pass |
| J2a-N1 long_tmle 10k RSS, c/b | 7 | 5.3 MiB | 5.1 MiB | 0.966 [0.936, 0.997] | 1.05 or 20 MiB floor | pass |
| J2a-N2 S8 50k wall, c/b | 7 | 4.05 s | 3.10 s | 0.765 [0.734, 0.798] | upper at most 1.10 | pass |
| J2a-N2 S8 50k RSS, c/b | 7 | 350.2 MiB | 214.1 MiB | 0.611 [0.609, 0.614] | upper at most 1.05 | pass |
| J2c-M1 hazard_t8 100k traced peak | 2 per arm, equal | 860.7 MiB | 443.4 MiB | 1.941 | at least 1.4 | pass |
| J2c-M1 retained traced (reported) | 2 per arm, equal | 328.9 MiB | 243.5 MiB | 1.351 | none | |
| J2c-M2 hazard_t8 100k incremental RSS | 6 of 7 (sampler, below) | 887.6 MiB | 448.4 MiB | 1.980 [1.978, 1.981] | lower at least 1.2 | pass |
| J2c-M3 hazard_t8 100k wall, c/b | 7 | 17.42 s | 17.10 s | 0.981 [0.955, 1.009] | upper at most 1.15 | pass |
| J2c-N1 hazard 10k wall, c/b | 9 | 0.200 s | 0.200 s | 1.001 [0.910, 1.102]; difference upper 0.022 s | 1.10 or 0.05 s floor | pass on the floor |
| J2c-N1 hazard 10k RSS, c/b | 8 of 9 | 12.3 MiB | 11.3 MiB | 0.917 [0.883, 0.952] | 1.05 or 20 MiB floor | pass |

J2a-M1 and P1 are the traced runs of `traced-j2a.jsonl` on candidate `bfa58c5`; the later
`9fd2f83` changes only the `_fit_cache.py` module docstring, which the timed runs' sentinel
records. The traced runs are deterministic (re-run equal).

### T1 against its declared limit (ruled by acceptance review 1: not met; a2 and a4 REVISE)

Declaration 1 fixed T1's limit at 1.09, the pilot's lower bound, because the plan's rule says the
pilot "fixes T1 at the measured lower bound if that is higher" than 1.05. The 9 acceptance pairs
give geomean 1.109 and lower bound 1.079: above the plan's 1.05 and below the declared 1.09. The
packet does not re-read the declaration. The P2 runs of the same fixture (7 pairs, seed 83) give a
wall ratio of 1.19 (10.57 s to 8.85 s), not counted for T1. T2 attributes about half of the gain to
a2 (candidate 6% faster than the candidate without a2). a2 and a4 also carry memory: N2 and M2
include a2's single cleaning of the covariate blocks. The reviewer is asked to rule on T1: either
a2 and a4 ship with the wall claim stated at its measured lower bound (1.079), or they are
REVISE and J2a ships a1 and a3 alone, as the plan's fallback says for a pilot below 1.05.

### Harness notes

- **Sampler drop-out.** Three of about 200 runs recorded no RSS sample inside the fit stage
  (`samples: 0`): one candidate run each in J2c-M2 and J2c-N1, one baseline pilot run. The poll
  thread stops on a `psutil` error from the child-process listing. Their walls are kept; the RSS
  cells use the remaining pairs (6 of 7, 8 of 9), and the limits pass by wide margins.
- **T2's isolation flag** is false on every run because both arms carry the same `_fit_cache.py`
  (a2 does not touch it), and the check requires the sentinels to differ. HEAD (`9fd2f83`,
  `1d8eb55`) and the imported path were checked and correct on every T2 run.
- **J2c digest.** Declaration 4: the new `max_memory_bytes` attribute is skipped at `None`. The
  per-path comparison found it as the only difference among 2,043 paths.
