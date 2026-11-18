# X106 part J3 implementation review 1

Stage: **implementation review, before paired performance runs** (procedure "Review the
implementation"). Reviewed against `rows/X106/J3/comparison-plan.md` rev 2 and
`design-review.md` (review 1). Baseline `70ccd44` (`/tmp/claude-0/wt3/base`). Candidates:
J3a `cd0818e` (`claude/x106-part-j3a`), J3b `73ad128` (`claude/x106-part-j3b`), J3d `9d28c9f`
(`claude/x106-part-j3d`), each in its own worktree under `/tmp/claude-0/wt3/`. Reviewer:
independent Opus subagent, 2026-11-18. No worktree was edited. This review accepts no
performance claim.

## Verdicts

| subpart | verdict | gating findings | semantic (E/D) claim |
| --- | --- | --- | --- |
| J3a `SurvivalDRTMLE` (E) | **REVISE** (small; fix before runs because the fixes touch sentinel-hashed code or the declared fast-suite witnesses) | 2, 3 | holds: bitwise on every probed path |
| J3b `weights` plot (D + E helper) | **READY** | none (minor 6, nit 10) | holds: SVG, PNG and `notes()` byte-equal on 24 plot calls |
| J3d learned rules (E) | **REVISE** (small; fix before runs, the mypy fix edits `learned_regimen_record`, a J3d sentinel) | 1, 5 | holds: bitwise on every probed path, study-law path included |

Counts: **major 1, minor 6, nit 4.**

## What I ran

Threads at 1, each arm imported via `PYTHONPATH=<worktree>/src`, run from its worktree. Probes
and their outputs are in `/tmp/claude-0/j3/review/` (`impl_*`).

- **Branch tests.** J3a `test_drift_retention.py` + `test_kernel_smoother.py`: 27 passed.
  J3b `test_weight_summaries.py` + `test_plotting_weights.py`: 104 passed. J3d
  `test_learned_retention.py` + `test_longitudinal_learned_regimen.py`: 55 passed.
- **ruff check / ruff format --check** on every changed file: clean on all three branches.
- **mypy** (project config) on the six changed source modules, per arm: base, J3a, J3b clean;
  **J3d has one new error** (finding 1).
- **End-to-end bitwise, base against candidate** (sha256 over every estimate dataclass,
  `covariance()`, influence curves, `fit_warnings`, and for J3a every `DriftRecord` field
  including reductions, epsilon path, scores, `n_iter`):
  - J3a `impl_sdr_digest.py`: public `SurvivalDRTMLE` fits plain T = 5 (three horizons), T = 8,
    sparse covariate, n = 60 (35 of 82 reductions degenerate), 3 folds with two horizons; and
    `target_drift` directly with `drift=False`, the `regress` device, and held censoring nodes
    `(0, 2)`. All 9 digests identical (`impl_sdr_base.txt`, `impl_sdr_j3a.txt`).
  - J3b `impl_plot_bytes.py`: `plotting.weights` on 11 routes (bounded `g_bounds=(0.3, 1)` with
    three regimens, cross-fitted repeats incl. `repeat=2`, iterated mean, hazard, hazard
    multinode, IPSI, SDR with MTP and censoring, known sample weights, competing incl. second
    `cause=`, repeated outcome, learned), one regimen and all regimens: 24 calls, SVG
    (`svg.hashsalt` fixed, `Date` None), PNG and `notes(fig)` all byte-identical
    (`impl_plot_base.txt`, `impl_plot_j3b.txt`).
  - J3d `impl_learned_digest.py`: learned LTMLE default (V = 3), `n_folds=5`, `n_jobs=2`,
    n = 150 (fit emits warnings), `n_folds=10`; plus `impl_learned_law.py` under the registered
    study law's `validation_rows()` swap (float codes). Estimates, covariance, influence curves,
    `fit_warnings`, the set of emitted warnings, the full record (`fold_rules` int8 in both), and
    the stitched assignment identical in all six.
- **Mutation runs** (`impl_mutate.py` applies one textual mutation to a copy of the branch's
  `src`+`tests` in `impl_mut/<arm>/`, runs the branch's tests, restores):

  | id | mutation | result |
  | --- | --- | --- |
  | J3a M1 | carried `B` product started at `m = k` (plan's named control) | killed |
  | J3a M2 | carried product not stored, so a released factor is refitted (plan's "release before multiplied in") | killed (record order) |
  | J3a M3 | `finite.any()` in place of `finite.all()` in `_loo_error` | killed |
  | J3a M4 | `release("u", m, t)` (wrong key, cache leak) | killed |
  | J3a M5 | `reductions.release_all()` removed from `target_drift` | **survived** (finding 3) |
  | J3a M6 | `e_A` term fits `B_0` before `D_0` | killed |
  | J3a M7 | `bincount` over right entries before left | killed |
  | J3b B1 | share read from column `node.time` | killed |
  | J3b B2 / B3 | `used` / Kish size without `obs_weights` | killed (weighted route) |
  | J3b B4 | followers = `rows.size` | killed |
  | J3b B5 | empty-follower share 0.0 instead of NaN | **survived** (nit 10) |
  | J3b B6 | `used` rounded through float32 | killed |
  | J3d D1 | fold codes left float | killed |
  | J3d D2 | `codes_only()` dropped (recursion holds blips) | killed |
  | J3d D3 | `.astype(np.int8, copy=False)` removed from `learned_regimen_record` | **survived** (finding 5) |
  | J3d D4 | record not built early | killed |
  | J3d D5 | int16 codes | killed |

- Verbatim copies compared by eye with the base source: `_baseline_fit_coefficients` (drift-on
  body; one reflowed line and a `floor` alias, same operations), `_baseline_bin`,
  `_baseline_loo_error`, `_baseline_node_weights` (body after the refusals), `_baseline_record`
  (one reflowed tuple). All faithful.
- J3a guard margins printed from the branch's own guard: cache entries left 18 (bound 18,
  baseline 146); most held 33 (bound 34); net peak 73.2 arrays (bound 80); baseline net 172.7
  (2.36x the candidate, bound 2x).

## Design-review findings: fixed in code?

| DR finding | status in code |
| --- | --- |
| 2 (J3a guard) | fixed: cache count, most-held count, net-peak bound and baseline ratio in `test_regressions_are_released_after_the_products`; margins thin (finding 4) |
| 3 (J3a weights refusal) | fixed: `test_observation_weights_are_still_refused` |
| 4a (non-finite LOO reach) | fixed at kernel level: gapped input asserted partly finite |
| 4b (`e_R(0) = 0`, `e_A != 0`) | fixture `held_censoring=(0, 3)` with estimated treatment is present; I confirmed `c != 0` and the `d(0,·)` before `b(0,·)` record order on it, but the test does not assert that reach (nit 9) |
| 4c (early-exit control) | fixed: M3 is killed by `test_the_loo_shortcut_is_seen` |
| 6 (J3b nonzero, differing shares) | fixed: `test_the_bounded_fixture_moves_different_shares_by_node`; the zero-weight and `effective_n != followers` premises are not asserted (finding 6) |
| 7 (J3b guard) | fixed: `node_weights` patched to raise on three routes; the baseline would fail it (its plot imports `node_weights` at call time) |
| 9 (J3d guard) | fixed: spies assert the int8 code tuple is carried by identity, empty blips, and `["record", "recursion"]` order |
| 10 (J3d cast kept) | kept in code and docstring updated, but no test pins it (finding 5) |
| 12 (J3d degenerate folds) | fixed: both fixtures, compared with the verbatim record |
| 17 (J3b private) | fixed: `_NodeSummary`, `_WeightSummary`, `_node_summaries`, `_weight_summary`, `_resolve`; `__all__` unchanged |
| 1, 5, 8, 11, 13, 14 | plan/evidence items, not code; not checked here |

## Findings

### 1. Major (J3d). New mypy error fails the `typecheck` CI job

Locator: `src/cleverly/longitudinal/learned.py:1189` (in `learned_regimen_record`).
`assignments` is now int8 (`np.stack(...).astype(np.int8, copy=False)`), and it is passed to
`_disagreement(columns: FloatArray, rows: BoolArray)`:

```
learned.py:1189: error: Argument 1 to "_disagreement" has incompatible type
"ndarray[tuple[Any, ...], dtype[signedinteger[_8Bit]]]"; expected "ndarray[tuple[Any, ...], dtype[float64]]"  [arg-type]
```

Base is clean. `nox -s typecheck` and the CI `mypy` step run on `src/cleverly`, so the PR goes
red. Remediation: widen `_disagreement`'s annotation (for example `columns : numpy.ndarray`,
`NDArray[np.integer[Any] | np.floating[Any]]`); its body compares values, so this changes no
result. The edit is inside `learned.py`, which the J3d sentinel hashes, so make it before
recording `sentinels.json`.

### 2. Minor (J3a). The plan's end-to-end bitwise witness is not in the fast suite

Locator: plan J3a "Witnesses", first bullet; `tests/unit/test_drift_retention.py`. The plan
commits to digests of psi, variance, influence curve and every `DriftRecord` (epsilon path,
reductions, scores, iterations), recorded at the baseline, on fixtures that reach degenerate
branches, held nodes, `drift=False` and `regress`, with reach asserted. The branch compares only
`fit_coefficients`, `_bin` and `_loo_error` against verbatim copies. So nothing in the suite pins
`target_drift` with `release_all()` or `smooth`'s shared `right` index through a public fit. My
probe found these bitwise on all nine cases, so this is a gap in what the suite pins, not a defect
in the code. Failure scenario: a later edit to the targeting loop that reads a released
regression would refit it and append a duplicate `ReductionFit`, and no J3a test would catch it.
Remediation: add one fast test with a few public-fit digests recorded from `70ccd44` (n ≈ 60 and
800, T = 5; `target_drift` with `drift=False` and `regress`), or make the plan's bullet say that
the component comparisons plus this review's probe stand in for it. The plan's two named mutation
controls (start at `m = k`; release before multiplied in) are killed by the existing comparison
(M1, M2 above), but they are not encoded as tests. Record that here or add them.

### 3. Minor (J3a). `release_all()` in `target_drift` has no guard

Locator: `src/cleverly/longitudinal/drift.py:1098`; mutation M5 survives the J3a tests and
`test_survival_drtmle.py`. The memory guard (a) counts entries at the end of `fit_coefficients`
only. Dropping `release_all()` leaves `2τ + 2` arrays (`e_L`, `e_R`, `e_A`, `q`) alive through the
whole targeting loop, which is part of the secondary memory cell's statistic, and no test
notices. Remediation: in the guard, or in a small `target_drift` test, spy on `fit_coefficients`'
return or on the loop's first `clever_covariates` call and assert `reductions._cache == {}`.

### 4. Minor (J3a). The memory guard's tracemalloc margins are thin under floating library versions

Locator: `test_regressions_are_released_after_the_products`. Measured: net peak 73.2 arrays
against the bound 80 (9% headroom), and the baseline ratio 2.36 against the bound 2 (18%). Both
come from NumPy temporaries. CLAUDE.md asks tests to tolerate library version changes, and one
extra `(n,)` temporary per horizon step in a future NumPy would push the net peak past 80 at
τ = 8. The two count bounds are deterministic and fine. Remediation: keep the counts and relax the
traced bound to about `12τ`, or make the traced check purely relative (baseline net over candidate
net more than 1.8). Either still fails the baseline.

### 5. Minor (J3d). The kept int8 cast in `learned_regimen_record` is unpinned

Locator: `learned.py:1163`; mutation D3 survives `test_learned_retention.py` and
`test_longitudinal_learned_regimen.py`. The plan keeps `.astype(np.int8, copy=False)` because the
registered study law (`tests/studies/_learned_regimen_law.py:307`) and two unit stubs supply float
codes (R1-10). Without it, `LearnedRegimenRecord.fold_rules` on those paths becomes float64 at 8x
the bytes. That changes a public record's dtype on a study path, and nothing fails. All record
comparisons in the new tests pass int8 codes. Remediation: in `test_degenerate_folds_match_the_baseline`
or a sibling, call `learned_regimen_record` with `_as_float(rules)` and assert
`fold_rules.dtype == np.int8` and `_same_record` against the baseline copy.

### 6. Minor (J3b). The zero-weight and Kish premises of R1-6 are not reached by any unpatched route

Locator: `tests/unit/test_weight_summaries.py::test_the_routes_reach_what_the_plot_branches_on`.
I counted `used == 0` across every route and selection: zero on all 11 routes. So the zero-weight
note is exercised only by tests that patch `_weight_summary`'s output, which sits downstream of
the changed code. `effective_n != followers` holds on every route (2 to 20 nodes each), but the
test does not assert it. The design review asked for both assertions. The code path is the same
expression for zero and nonzero weights, so this is low risk. Remediation: add an MTP route whose
shift gives some followers a zero ratio (or a route with a zero observation weight), and assert
`any(np.any(node.used == 0))` and `any(node.effective_n != node.followers)`. Add the same fixture to
the evidence's byte-equality list, which names "a modified treatment policy with zero weights".

### 7. Minor (J3a). The carried `e_A` products silently depend on `_a_term_index` returning 0

Locator: `drift.py:575-576` (`d_full = d_product(index, t)`, `b_full = b_product(index, t)`).
The baseline's `e_A` term multiplies `d(index, m)` for `m = 0..t-1` and `b(index, m)` for
`m = 1..t-1` whatever `index` is. `d_product(index, t)` starts at `m = index` and `b_product` at
`m = index + 1`. The two agree only because `_a_term_index` returns 0. Its docstring discusses the
alternative transcription `D_t(t) B_t(t-1)`. If someone changes the seam, the candidate computes a
different product with no error, and the end-of-`t` release no longer covers the factors.
Remediation: `assert index == 0` (or a comment that names the coupling) next to the call. This
edits `fit_coefficients`, a J3a sentinel, so do it before the runs.

### 8. Nit (J3d). Redundant conditional

Locator: `estimator.py:7478`, `learned_regimen=None if rules is None else learned_record`.
`learned_record` is `None` exactly when `rules` is `None`. `learned_regimen=learned_record` reads
more simply.

### 9. Nit (J3a). Reach of the order-sensitive skip is not asserted

Locator: `test_held_factors_skip_the_same_branches`, case `(False, (0, 3))`. Assert `np.any(new.c)`
(so `e_A != 0`) and that the first `k = 0` records are `d` before `b`. I confirmed both on the
fixture.

### 10. Nit (J3b). Docstring form and an unreached branch

`_NodeSummary` documents its fields in prose, while `_WeightSummary` uses a `Parameters` section.
CLAUDE.md asks for `Parameters` on frozen dataclasses. Both are private, so this is consistency
only. The empty-follower branch of `_node_summaries` (share NaN) is reached by no route (B5
survives). The baseline property has the same branch, and the plot test injects NaN downstream,
so a one-line unit test on a fit with a node that has no followers would close it.

### 11. Nit (J3d). Array alias

`LearnedRules.assignments: tuple[np.ndarray, ...]` and `run_fold`'s return use bare `np.ndarray`.
An `NDArray[np.int8]` would let mypy catch finding-1-style mismatches at the source.

## Correctness, lifetime and aliasing (no defects found)

- J3a: no factor is read after its release (each `B_k(m)`, `D_k(m)` is read once into its carried
  product; `U_t`, `V_t` only within their `t`). Carried values are never mutated in place
  (`value = value * ...`), so sharing the `np.ones(n)` start or returning the same object to two
  callers at one `t` is safe. Nothing outside `fit_coefficients` reads `_cache` (only `.records`
  at `drift.py:1149`). `_kernel.smooth` has no other caller. The all-finite shortcut and
  `take` give the same elements in the same contiguous layout.
- J3b: `trained_on` is a boolean mask on every `ScoredNode` constructor. `used`, `share`, the
  Kish size and the follower count read the same values in the same row order and dtype (float64)
  as `NodeWeights`. `_resolve` keeps the refusals and their order. `scored_nodes` is called twice
  (in `_resolve` and `_node_summaries`) and is deterministic.
- J3d: the codes are 0/1 by construction (`_rule`), so int8 is lossless. Every consumer casts to
  float (`stitch_fold_assignments`, `Plan.with_assignment`, the fold-assignment check) or compares
  and averages exactly (`np.mean` of int8 accumulates in float64). The early record reads inputs
  that nothing rebinds later in a learned fit (`attach_policy_numerators` returns the learned plan
  unchanged). It emits no warnings and draws no RNG. `codes_only()` shares the code tuple by
  identity, and nothing mutates those arrays.

## Remediation (implementer, 2026-11-18)

| finding | action | commit |
| --- | --- | --- |
| 1 (major, J3d mypy) | `_disagreement(columns: np.ndarray, ...)`; mypy clean on `learned.py` and `estimator.py` | J3d `811fa17` |
| 2 (J3a end-to-end) | `target_drift` (plain, held censoring 0 and 3, held treatment, `drift=False`, `regress` device) and the public fit (psi, variance, influence curve, every drift record) compared byte for byte with the same calls run on the verbatim baseline `fit_coefficients`, `_bin` and `_loo_error`. Checked to fail with a carried `D` product started at `k + 1` (5 of 6 cases; `drift=False` fits nothing) | J3a `51635a3` |
| 3 (J3a `release_all`) | a spy asserts the cache is empty at every `clever_covariates` call; checked to fail with `release_all` removed | J3a `51635a3` |
| 4 (J3a traced margins) | traced net bound 16τ arrays and baseline ratio above 1.5; the entry counts stay the exact guard | J3a `51635a3` |
| 5 (J3d int8 cast) | record from float codes compared with the baseline record, which asserts int8 | J3d `811fa17` |
| 6 (J3b zero weight) | route "zero data weights" (every seventh unit weight 0); reach asserts a zero follower weight and `effective_n != followers` | J3b `e737bd8` |
| 7 (J3a `e_A` index) | taken further than asked: an index other than 0 now reads the baseline's own ranges through `_forward` (the check-5 mutation in `test_survival_drtmle.py` sets index `t`, which the prototype would have read from the wrong runs); a test compares that path with the baseline | J3a `51635a3` |
| 8 (nit) | `learned_regimen=learned_record` | J3d `811fa17` |
| 9 (nit) | premise test: `c != 0` and `d` fitted before `b` at index 0 | J3a `51635a3` |
| 10 (nit) | `_NodeSummary` gains `Parameters`; the empty-follower NaN branch stays covered by the plot tests' patched summaries only | J3b `e737bd8` |
| 11 (nit) | not taken: the study law and two stubs pass float codes, so `NDArray[np.int8]` would misstate the field | none |

Sentinels were recorded after these commits; every counted run is at those heads.
