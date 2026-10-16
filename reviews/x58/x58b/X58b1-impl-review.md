# X58b1 implementation review (cross-fitted per-arm OAT stack, repeats)

Reviewer: adversarial implementation review, cloud session, 2026-10-16. This review resumes a
first reviewer that a container restart stopped. Its probes are in `impl-review/`, and this
review reused them without rerunning finished work.

| item | value |
| --- | --- |
| code | branch `claude/project-thread-qm2csl`, source and unit tests at `2cc45b90` against `origin/main` (`bcc0ef02`). The WIP study commit `e8f42b57` is out of scope |
| spec | `X58-plan.md` section 13 (rev 3.1), mainly 13.3 (part (c)) and 13.5 |
| prior review | `reviews/x58/x58b/X58b-plan-review.md` |
| probes | `impl-review/fd_check.py`, `mc_check.py`, `mutate.py` (first reviewer); `mutate2.py`, `mutate3.py`, `mutate4.py`, `nonadmitted_probe.py`, `nonadmitted_probe2.py` (this review) |
| logs | `fd_check.log`, `mc_check_r1.log`, `mc_check_r3.log`, `mutations.log` (items 0 to 3), `mutations-resumed.log` (items 4 to 29) |

Every probe ran on a `git archive` copy of `2cc45b90` in the scratchpad. Each mutation ran on a
separate copy, and the copy was restored and compared with `2cc45b90` after the sweep. No
worktree file changed.

## Verdict

**Merge after fixes. No blocker.** The exact V-fold stack is correct. Each row's score reads the
correct coefficients. The analytic Jacobian matches an independent finite difference to 4.6e-8.
The Monte Carlo SE ratio is 0.997 at `repeats=1` and 0.994 at `repeats=3`, with coverage 0.955.
The shipped curve gives 0.846 and 0.895. The two major findings are one witness that does not
reach its guard and reader-facing text that still says "in sample only".

| grade | count |
| --- | --- |
| BLOCKER | 0 |
| MAJOR | 2 |
| MINOR | 5 |
| NIT | 7 |

Mutation sweep: **30 mutations, 27 killed, 2 survived, 1 void.** The void item is a no-op
mutation of the first reviewer ([13]). Mutation [28] replaces it, and the tests kill [28].
Section 3 has the table.

## 1. What I verified and found correct

| item | check | result |
| --- | --- | --- |
| which `beta` evaluates row `i`'s outcome score | `FoldStackProblem.blocks`, `_oat_stack.py:437-443`; mutations [1], [27] | row `i` enters `beta_k` for each `k != v(i)`, at `beta_k`, through `training[k]`. Both mutations are killed (CW0) |
| which `gamma` and `beta` evaluate row `i`'s mechanism score | `_oat_stack.py:455-459`, `_arm_state` `:339-367`; mutations [2], [27] | `gamma_{a,k}` reads `phi(q^k)` with `q^k = expit(x_a' beta_k)` on fold `k`'s training rows. Killed (CW0) |
| fluctuation and mean rows at the row's own fold | `_own` and `_assemble`, `:370-381`; mutation [0] | `eps_a` and `psi_a` read `beta_{v(i)}`, `gamma_{a,v(i)}` and the fold-`v(i)` clip state. Killed (CW0) |
| pooled `eps_a` | one `eps[j]` slice per arm, `:226`; mutation [25] (score on fold 0 only) | killed (CW0) |
| whole-sample `psi_a` | `pack(..., np.mean(targeted, axis=0))`, `:858-863`; mutation [9] | killed (CW0, CW3) |
| `m_v` fold weights | the `1 - pi_k` factor sits in `A_{beta_k,beta_k}`, `A_{gamma_k,*}` through `_fold_masses`; the `pi_k` factor in `A_{eps|psi,*}` through `own`. Mutations [3], [4], [5], [6]; CW2 at `pi = (0.30, ..., 0.10)` | all killed (CW1). CW2 matches `own + m_v N` to 1e-12 on two grids, `m_0 = 0.8709` |
| per-fold clip indicators | `inside_bounds`, `inside_alpha`, `inside_outer` per fold state; mutations [7], [8] | killed (CW1). CW1 asserts that every clip binds on more than 1% of rows, with `|eps_0| > 0.1` |
| analytic Jacobian, independent check | first reviewer's `fd_check.py`: per-row reweighting identity on `binary_active`, `V = 5` | worst relative gap 4.63e-8; FD Jacobian at steps 1e-4 to 1e-6, worst block gap 5.78e-8, exact structural zeros. Control: the shipped ATE curve differs by 0.855 |
| the shipped-curve change (m2) | `stack_from_fit` reads the fit's clever covariate and targeted predictions, `:864-875`; CW0 `test_the_shipped_curve_is_the_fits`; mutation [10] | equals `counterfactual_means` without corrections to 1e-14, in sample and cross-fitted. Killed |
| `V = 1` reduction | `StackProblem` is `FoldStackProblem(folds=None)`; CW3; mutation [20] | killed |
| `FoldCoefficients` keyed by fold, no `None` filter (m14, F10) | `ctmle.py` fold loop and `from_entries`, `_oat_stack.py:663-717`; mutation [11] | killed (CW5) |
| calibration | first reviewer's `mc_check.py`, R = 200, n = 1,500, V = 5, ATE | stacked SE / SD 0.997 (`repeats=1`) and 0.994 (`repeats=3`), coverage 0.955 for both. Shipped: 0.846 and 0.843, coverage 0.895. The MC s.e. of the ratio is 0.050 |
| per-draw record (m7) | `RepeatFit.inference`, `DrawInference`; RW1; mutations [26], [29] | each draw equals the `repeats=1` fit at its seed in psi, curve, SE and shipped SE, to 1e-12. Both mutations are killed (RW1 alone kills [29]) |
| save() round trip | `TestPersistence`, RW2 `test_the_record_round_trips` | the record, the per-draw statuses, the curves and the shipped SEs round-trip through `save()`/`load()` and pickle |
| X46 split-adjusted median | RW1 `test_the_median_is_the_singles` | the reported psi and SE equal `median_estimates` of the three single fits, to 1e-12 |
| restamp of parameter statuses (D2) | `restamp_parameter_statuses`, `influence.py:1139-1181`; RW2; mutations [14], [28] | a failed draw gives the median `stack_failure_plugin` on `ey1` and `ate`, and `ey0` keeps `influence_curve`. The stored draws keep their own statuses. Both mutations are killed |
| no crash after a failed draw | RW2 fixture; `test_a_failed_draw_warns_once` | the fit returns, with one `DataWarning` |
| fold-count cap and studied values | predicate `ctmle.py:863-889`; mutations [18], [19], [21], [22] | all killed |
| band preflight | `tmle.py:1622`; mutation [23] | killed |
| non-admitted fits do not regress | `nonadmitted_probe*.py`, main against `2cc45b90`: weights, missing outcomes, clusters, strata, three arms, `V = 2`, `V = 10` with repeats, `target_weights` | identical outcomes on main and on the branch, except that the admitted `repeats=3` fit with `simultaneous=True` now returns instead of raising (intended) |
| compatibility code | diff of `src/` | none: no migration, no alias, no `__setstate__` |
| lint and types | `ruff check .`, `ruff format --check .`, `mypy` (the configured target) at `2cc45b90` | clean |
| numpydoc | `numpydoc.validate` with the checks of `docs/conf.py` over every new or changed public object | no finding. Private methods are not rendered |
| extra targeting pass cost | `rev_time` probe, n = 1,500 | about 0.02 s per draw of a cross-fitted fit (0.08 s against 0.06 s) |

## 2. Implementer deviations

| deviation | judgement | reason |
| --- | --- | --- |
| the restamp runs inside `median_estimates` | **accept** | it runs before the median, so the per-draw records keep their pre-restamp statuses (RW2). It also covers the bootstrap replicate path (`tmle.py:5216`) and the sensitivity callers, which would otherwise raise on a failed draw. `PARAMETER_STATUSES` holds only `stack_failure_plugin`, so no other estimator changes. The docstring states the order before a support stamp, as m8 asks |
| the shipped SE comes from a rebuild of the draw's targeting without the stack | **accept** (see N5) | the rebuild gives the SE on each estimand's own scale through the shipped estimate builder. RW1 ties it to `stack_report`'s shipped SE (1e-9). The cost is about 0.02 s per draw |
| plan item n4 is moot | **accept for X58b1, carry to X58b2** (m4 below) | `_builds_default_band` returns `False` on an admitted fit, so no band is built and the repeat refusal never fires. n4 returns when X58b2 admits the band |
| `cv_evaluation` and fold targeting are refused at construction | **accept** | `CTMLE` raises `CapabilityError` first. The predicate entries keep the 13.5 texts, and `TestTheNamedRefusals` checks both layers |
| predicate restricted to `n_folds=5`, `repeats` in {1, 3}, binary outcome for cross-fit, until RM42b | **accept**. This is not a deviation | it is the 13.1 table "before RM42b" (M1 of the plan review) |
| `FoldCoefficients` holds tuples | **accept** | tuples give value equality for the round-trip assertion and keep the frozen record immutable |
| `estimands=None` is refused | **accept** | on binary data `None` resolves to a set with `att` and `atc`, which `CTMLE` refuses first (m5). The predicate reads the pure resolution in a `try` (N2 covers the text) |
| strata get no fold record | **accept** | the predicate refuses strata (X52 (b)). `nonadmitted_probe2.py` shows that stratified parametric fits still return at `generated_design_plugin` |
| the repeated-band preflight reads `_builds_default_band` | **accept** | the post-fit guard (`tmle.py:1971`) already reads the hook, so the two now agree. Mutation [23] is killed |
| a missing-fold raise reworded to avoid an allow-list entry | **accept with a nit** (N4) | the new text is accurate and matches its sibling. The change removes the documented reason, though |

## 3. Mutation sweep

`mutate*.py` applies one source edit to a scratch copy and runs the five X58b1 and X58a stack test
files with `-x`. A mutation is killed when a test fails.

| id | mutation | result | killing test |
| --- | --- | --- | --- |
| 0 | eps/psi rows read fold 0 for every row | killed | CW0 |
| 1 | `beta_k` score on held-out rows | killed | CW0 |
| 2 | `gamma_{a,k}` score over every row | killed | CW0 |
| 3 | `A_{beta_k,beta_k}` over every row | killed | CW1 |
| 4 | `A_{gamma_k,*}` over every row | killed | CW1 |
| 5 | `A_{eps,beta_k}` fold mask dropped | killed | CW1 |
| 6 | `A_{psi,beta_k}` over every row | killed | CW1 |
| 7 | fold 0's `g_bounds` indicator in every fold | killed | CW1 |
| 8 | outer re-shrink indicator dropped | killed | CW1 |
| 9 | `psi` from fold 0's mean | killed | CW0 |
| 10 | shipped curve scaled by 1.0001 | killed | CW0 (1e-14 check) |
| 11 | positional fold record with `None` filtered (F10) | killed | CW5 |
| **12** | **`fitted_stack` ignores `draw`** | **survived** | none (m3 below) |
| 13 | per-draw record "after restamp" (first reviewer) | **void** | the edit wrote the draw's own status back, so it changed nothing. Replaced by [28] |
| 14 | restamp removed | killed | RW2 |
| **15** | **fit-status guard of the restamp dropped** | **survived** | none (M1 below) |
| 16 | `shipped_se` from the stacked curve | killed | RW1 |
| 17 | every draw reuses the first stack report (process-wide cache) | killed | incidentally, by a shape error across fits. Replaced by [29] |
| 18 | fold cap removed | killed | `TestTheFoldCap` |
| 19 | cross-fit binary-outcome restriction removed | killed | `TestTheStudiedValues` |
| 20 | `V = 1` training mask `1 - held` | killed | CW3 |
| 21 | studied fold count dropped | killed | `TestTheStudiedValues` |
| 22 | any `repeats` admitted | killed | `TestTheStudiedValues` |
| 23 | band preflight ignores the hook | killed | `TestTheDefaultBand` |
| 24 | in-sample system built for a cross-fitted fit | killed | CW0 |
| 25 | `eps_a` score on fold 0 only | killed | CW0 |
| 26 | `DrawInference.curve` zeroed | killed | RW1 |
| 27 | `gamma_{a,k}` and the row state read `beta_{k+1}` | killed | CW0 |
| 28 | per-draw records restamped after the median | killed | RW2 `test_each_draw_keeps_its_own_status` |
| 29 | each draw of one fit reuses its first stack report | killed | RW1 alone kills it: draws 1 and 2 |

Four witness controls build their mutant in memory instead of at a seam: CW2 `averaged_form`,
CW5 `positional_record`, RW1 `every_draw_reads_draw_zero` and RW2 `restamped_record`. Each is a
power check, and seam mutations [11], [28] and [29] confirm that the tests catch the defect
itself. RW3's control is different: M1.

## 4. Major findings

### M1. The fit-status guard of the restamp has no witness (mutation [15] survives)

**Where.** `influence.py:1175` (`if not fit_level <= {"influence_curve"}: continue`); RW3,
`test_oat_repeated_stack.py:204-227`.

**Finding.** RW3 stamps `generated_design_plugin` on draw 2 and expects the median to raise. No
draw then holds a parameter status, so `restamp_parameter_statuses` returns at the earlier
`if not any(status in PARAMETER_STATUSES ...)` branch. The guard that m8 requires never runs.
Deleting it leaves all 171 tests green. RW3's mutation control replaces the whole function with a
hypothetical one, so it tests that function and not the shipped guard. CLAUDE.md requires a
mutation control that fails when the component is wrong. Today no fit reaches the guard, because
the predicate reads only the configuration and the data. That will change when RM42b stamps
support per draw, or when a status depends on the draw.

**Remedy.** Add a case that reaches the guard. Use the draw statuses `[influence_curve,
stack_failure_plugin, generated_design_plugin]`. Unit level: `restamp_parameter_statuses` leaves
every status unchanged, and `median_estimates` raises "different inference statuses". Fit level
in RW3: combine `_fail_second_draw` with `_second_draw_status(..., "generated_design_plugin")` on
draw 3, and expect `ValueError`. Check that the new test kills mutation [15].

### M2. Reader-facing text still says the stacked interval is in sample only

**Where.**

| file | text |
| --- | --- |
| `docs/technical-reference/collaborative-tmle.md:515` | the predicate "admits an in-sample per-arm fit" |
| `docs/technical-reference/collaborative-tmle.md:770` | allow-list row: `cross_fit`, `repeats` are `False`, 1, "owner X58 part (c)" |
| `src/cleverly/estimators/ctmle.py:144-146` (module docstring) and `:1736-1738` (`_inference_status`) | "The predicate admits only an in-sample per-arm fit" |
| `src/cleverly/methods.py:982` | "except on an in-sample per-arm fit" |
| `src/cleverly/_inference_status.py:257` | the `generated_design_plugin` alternative "fit the in-sample per-arm design" |
| `ctmle.py:649` (comment on `PER_ARM_PARAMETRIC_OPTIONS`) | "an option that the in-sample per-arm fit never reads" |

**Finding.** The code now admits `cross_fit=True` at `V = 5` and `repeats` in {1, 3}. Each line
above is now false, or names the wrong owner. CLAUDE.md requires the callers, tests and docs to
change in the same change. The plan's PR loop (13.8) puts docs before merge. Nothing in CI catches
this, because no test reads these tables.

**Remedy.** In this PR, before handoff: update the predicate paragraph and the allow-list table of
`collaborative-tmle.md`. Cover `cross_fit`, `n_folds=5`, `repeats` in {1, 3}, the binary-outcome
condition, the fold cap, and the per-draw record. Mark the RM42b widening as pending. Add the
behaviour from 13.3: the median with split-adjusted variance, and no band under repeats. Fix the
four source strings. Run `python -m tests.prose`, refresh the ledger with `--update`, and run
`nox -s docs`.

## 5. Minor findings

| id | where | finding | remedy |
| --- | --- | --- | --- |
| m3 | `fitted_stack(result, draw)`, `_oat_stack.py:995` | mutation [12] (`draw` ignored, always draw 0) survives. `test_mutation_every_draw_reads_draw_zero` only shows that draw 0 differs from single fit 1. No test reads `fitted_stack(repeated, draw=r)` for `r > 0`. The WIP study reads `RepeatFit.inference`, so its numbers are safe. A diagnostic or a later study that reads per-draw stacks would read draw 0 without notice | in RW1, assert `fitted_stack(repeated, draw=r).theta == fitted_stack(singles[r]).theta` (rtol 1e-12) for r = 0, 1, 2, and check that this kills [12] |
| m4 | 13.5 n4; `ctmle.py:2001-2021` | n4 is moot only while `_builds_default_band` returns `False` on admitted fits. When X58b2 admits the band (D3), a default `simultaneous=True` fit with `repeats=3` raises again. `test_a_hook_that_builds_the_band_hits_the_repeat_refusal` already pins that path | record in the plan (13.5 and 13.12) that n4 moves to X58b2 with its unit test and docs line, and that the `repeats` study group keeps `simultaneous=False` |
| m5 | `stack_report` / `DrawInference.shipped_se` | the per-arm shipped SE exists twice: `StackReport.shipped_std_error`, which only tests read, and the rebuild. They agree to 1e-9 on the arm means (RW1). For `rr` and `or`, only the rebuild gives the value | keep the rebuild. Either drop `shipped_std_error` from `StackReport`, or keep it and name it in the docstring as the cross-check of `DrawInference.shipped_se` |
| m6 | `per_arm_parametric_support`, `ctmle.py:897-903` | the estimands refusal says "X58 part (b) holds ey_obs, par and paf" for every unsupported set. For `estimands=None` on binary data the cause is `att` and `atc`, which no X58 part holds. The text does not name the estimand that failed | name the offending names (`sorted(set(resolved) - STACKED_ESTIMANDS)`), and give the owner for `ey_obs`, `par`, `paf` only when they are among them |
| m7 | `_stack_report`, `ctmle.py` | `except (KeyError, IndexError, ValueError, TypeError)` around `stack_from_fit` turns any coding error (for example a shape mismatch) into `stack_failure_plugin` with a warning. X58a had the same pattern, but the V-fold path adds new shape logic. Inside a fit, the `ValueError` of mutation [24] (wrong fold count, raised by `pack`) is caught and reported as a failure of every arm. Only the direct `fitted_stack` calls in the tests expose it | catch only the record errors that `stack_from_fit` documents. Make the record checks raise a dedicated error, so that an unexpected `ValueError` or `IndexError` propagates |

## 6. Nits

| id | where | finding | remedy |
| --- | --- | --- | --- |
| N1 | `stack_from_fit` docstring, `_oat_stack.py:823-829` | the code raises `TypeError` (`:833`), and the Raises section lists only `KeyError` and `ValueError` | add `TypeError` |
| N2 | `per_arm_parametric_support` admitted detail | "the cross-fitted over 5 folds with 3 repeats per-arm fit" reads badly | "the per-arm fit, cross-fitted over 5 folds with 3 repeats," |
| N3 | `FittedStack.shipped` docstring | "before the data weights", but the centring uses `np.average(..., weights=data.weights)` | say that the curve is centred at the weighted mean and is not multiplied by the weights |
| N4 | commit `2cc45b90` | the raise was reworded to avoid an entry in `REFUSAL_VOCABULARY`'s allow-list. The text is fine, but it removes the documented reason that the raise is an integrity check. A later edit back to "has no" fails CI with no context | keep the wording, and add a one-line comment at `_oat_stack.py:699` that the raise checks a record invariant and refuses no capability |
| N5 | `CTMLE._draw_inference`, `ctmle.py:1961-1966` | `warnings.catch_warnings()` is process-global and not thread-safe. Under `n_jobs` threads it can suppress another thread's warnings for the length of the rebuild | rebuild the uncorrected estimates from the same fluctuation, through a "no corrections" switch in `_estimates_for`, without a second solve. This also removes the warning suppression |
| N6 | WIP study, for its owner | under `repeats=3` the `shipped_curve` control is the median of per-draw shipped SEs, without the split adjustment that the reported SE carries. The difference is small (0.843 against 0.846 in `mc_check_r3.log`), but the two do not compare like with like | apply `median_r {se_r^2 + (psi_r - psi_med)^2}` to the shipped SEs as well, or state the difference in the study design |
| N7 | `ctmle.py:863-866` | `smallest = data.n // folds` is the smallest held-out fold only for balanced partitions. That holds today, because `stratify_folds="none"` is the only cross-fitted value | add a comment that names the assumption, or read the realized fold sizes when the folds exist |

## 7. CI

| check | result |
| --- | --- |
| `ruff check .`, `ruff format --check .` | clean at `2cc45b90` |
| `mypy` (configured target) | clean, 124 source files |
| the five stack test files | 171 passed (each mutation run's baseline count) |
| related fast-tier files at `2cc45b90`, `-n 4 --dist loadgroup`, in three groups | 1,732 passed, 0 failed. Group 1 (732): the five stack files, `test_refusal_codes.py`, `test_refusal_paths.py`, `test_refusal_round_trips.py`, `test_inference_status_reach.py`, `test_inference_status_registry.py`, `test_documentation_api.py`, `test_study_provenance.py`, `test_serialization.py`. Group 2 (417): `test_outcome_adaptive_per_arm.py`, `test_outcome_adaptive_status.py`, `test_repeated_crossfit.py`, `test_estimated_weight_status.py`, the two per-arm study-design tests, `test_inference.py`. Group 3 (583): `test_ctmle.py`, `test_outcome_adaptive_per_arm_extensions.py`, `test_simultaneous_cells.py`, `test_capability_row_predicates.py` |
| whole fast suite | not run. One combined run that also held `test_capability_row_sweep.py` passed the 15-minute limit. The implementer's handoff must still run the whole fast suite |
| `nox -s docs` | not run. No rendered docstring and no docs page changed at `2cc45b90`. M2's fix will need it |

The fast suite can fail at `e8f42b57` because of the WIP study module (for example
`test_study_provenance.py` and the registry). Its owner must finish or drop it before handoff.
This review does not judge that commit.
