# X58b2 implementation review

Branch `x58b2` in `/home/claude/wt-x58b2`, commits `6e7f2529..e9531435` on `a1a87015` (X58b1).
Spec: `X58-plan.md` section 13, rev 3.2. Reviewer probes and logs:
`/tmp/claude-0/-home-claude/3b7e4fbf-b558-5455-ae0a-48b44435beab/scratchpad/rv2/`.

## Verdict

| grade | count |
| --- | --- |
| BLOCKER | 1 |
| MAJOR | 2 |
| MINOR | 3 |
| NIT | 6 |

The K-arm stack, the weighted stack, `ey_obs`/`par`/`paf` and the band are correct against
13.2 and 13.4. The band change of deviation 2 has no effect outside admitted per-arm parametric
fits. Unweighted binary fits are bit-identical to `a1a87015`. One fast-suite test is red, the
`arm_columns` preflight misreads an all-categorical vector treatment, and one weighted seam has
no witness.

## What was run

| check | result |
| --- | --- |
| identity: replicate 0 of every group of `ctmle-oat-per-arm-parametric` (X58a, 13 groups) and `ctmle-oat-per-arm-parametric-crossfit` (X58b1, 7 groups), plus primary replicate 0 of each, under `a1a87015` and `x58b2` | 45 records (every fit's status, `repr(psi)`, `repr(plugin_std_error)`, SHA-256 of each influence curve, support; every study cell's measured values) **identical** (`identity2.py`, `old.pkl`, `new.pkl`, `cmp.py`) |
| band probe, 13 configurations on both trees (`band_probe.py`) | TMLE binary / 3-arm / cross-fitted / few-cluster / estimated weights / population targets, DRTMLE plain and estimated weights, CTMLE greedy, derivative, OAT shared, OAT per-arm sklearn: band, statuses and estimates identical. Only the X58a parametric per-arm fit changes (now builds a band, labelled experimental) |
| new and changed unit files (6 files) | 284 passed, 44 s |
| 37 related unit files (`sel2.txt`: all `test_ctmle*`, `test_oat*`, `test_outcome_adaptive*`, status, support, serialization, documentation API/examples, provenance, inference, bands) | 2 failed, 2130 passed. `test_estimated_weight_status` fails on x58b2 only (B1). `test_study_provenance[...crossfit]` fails on `a1a87015` too (the X58b1 manifest is not committed yet while its declared run is in progress) |
| `ruff check`, `ruff format --check` | clean |
| `mypy` (project config, 127 files) | clean |
| 15 code mutations on a scratch copy (`mutate.py`, `muts.json`, `mut.log`) | 13 killed, 2 survived (M2 below, m2 below) |
| support labels (`probe_support.py`) | K=3, weighted, binary with `ey_obs`/`par`/`paf`: every estimate and the band `experimental`. Binary studied fits keep `C11.binary` / `C11.stacked`; their new band is `experimental` |

## Findings

### BLOCKER

| id | where | finding | remedy |
| --- | --- | --- | --- |
| B1 | `tests/unit/test_estimated_weight_status.py:230-235` (`TestAPerArmCTMLEFitTakesTheGeneratedDesignStatus::test_the_status_text_names_each_row_for_its_estimator`) | The commit rewrote the `estimated_weight_plugin` reason in `_inference_status.py:299-306`, but this test still asserts `"generated_design_plugin status, because per_arm_parametric_support"` and `"F19 in docs/roadmap.md holds its interval"`. It fails on x58b2 and passes on `a1a87015` (18/18). The fast suite, the handoff gate, is red. The class docstring (`:211-217`, "refuses observation weights") is also false now | Rewrite the test to the new text: the reason names the sequential fits and an admitted per-arm C-TMLE fit with estimated weights. Rename the class (only a non-admitted per-arm fit takes `generated_design_plugin`; the first test, with sklearn learners, stays valid) and fix its docstring. Run the full fast suite before handoff, not only the new files |

### MAJOR

| id | where | finding | remedy |
| --- | --- | --- | --- |
| M1 | `tmle.py:889-894` (`_refuse_mismatched_arm_columns`) | The width branch keys on `data.is_vector_treatment`, which is `True` for an **all-categorical** vector. That vector has `treatment_kind == "discrete"`, and `treatment_design()` codes it with `treatment_block` over the joint levels (`causal_data.py:1159-1167`), so its block has `K_joint - 1` columns. The preflight computes `sum(len(levels) - 1)` instead. Probe `probe_vector.py` (2x2 categorical vector, design width 3): `TMLE(outcome_learner=ParametricOutcome(arm_columns=3))`, the correct declaration, is **refused** with `INVALID_DECLARATION`. `arm_columns=2`, which reads one arm indicator as a covariate, **fits silently**. The refusal text then tells the user to declare `arm_columns=2`. This is a regression of generic TMLE, and it re-opens the m4/F12 defect that Q8 closes | Read the width from the design the learner receives: `data.treatment_design().shape[1] - data.covariates.shape[1]` (or `component_design().shape[1]` only when `treatment_kind == "vector"`, else `treatment_block(data.treatment).shape[1]`). Add a unit test on a 2x2 categorical vector: `arm_columns=3` fits, `arm_columns=2` refuses. Add a test for a dose vector too |
| M2 | `_oat_stack.py:897-905` (`stack_from_fit`, the shipped column's mean) | X58b2 is the first PR that reaches this line with weights, and no test sees it. Mutation M3 (shipped column centered at the **unweighted** `np.mean(targeted[:, j])`) survived all 371 tests of the nine stack files. Under that defect the correction `shipped - stacked` carries the constant `psi_unw - psi_w`, so the reported curve becomes `w_i (u_i + c)`: it is no longer the stacked curve, and its variance moves through `cov(w u, w)`. The witnesses miss it for three reasons. DW0 and DW1 read the stack, not the reported curve. DW3 is a 3% SD check. DW4 compares two fits that share the defect. PW1's exact `par` check runs unweighted only | Add an exact witness on a weighted fit: for each arm, `result[ey a].influence_curve == w * scale * corrected_curves(...)[:, a]` to `1e-12`. Reuse `_stacked()` of `test_oat_population_weighted.py` on the `weighted` fixture, and add `par` and `ate`. Its control is this mutation by `monkeypatch` of `stack_from_fit`. This is the X58b1 m2 exactness check (CW0) extended to weights, as 13.4 row `_oat_stack.py:620-626` intends |

### MINOR

| id | where | finding | remedy |
| --- | --- | --- | --- |
| m1 | deviation 10; `docs/technical-reference/collaborative-tmle.md:515, 791, 829, 835-837`; `docs/technical-reference/inference.md:109`; `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-parametric.md:313-314` | The reference pages now contradict the code. They state a binary treatment, no weights, "the fit builds no band", estimands without `ey_obs`/`par`/`paf`, and `generated_design_plugin` for estimated weights. The n4 behaviour change is not documented: a cross-fitted fit with `repeats > 1` and the default `simultaneous=True` now raises `CapabilityError`, while the options table says "any value". `methods.py` changed its docstring in the same commit, so the code and the pages disagree inside one change. No CI job fails, because the docs test checks only the status row order. The 13.8 loop puts docs after the run, so this is a merge gate, not an implementation-stage defect | Before merge, update the listed rows, add the n4 docs line (13.5), and update the `inference.md:109` row as 13.4 lists it. Then run `python -m tests.prose`, `--update`, and `nox -s docs` |
| m2 | `_oat_stack.py:954-958` (`stack_report.shipped_std_error`) | Mutation M12 (drop the weight factor) survived. No test reads `StackReport.shipped_std_error` on a weighted fit. On an unweighted fit, `problem.mass * n` is not exactly 1 for some `n` (2,504 values of `n <= 20,000`, the first being 49), so the cross-check field moves in the last bit. No study `n` is affected, and the identity check is clean | Keep the raw weights: store `data.weights` (or `None`) on `FittedStack` and use ones when unweighted. Add one weighted assertion: `shipped_std_error * scale` equals the draw's `DrawInference.shipped_se` |
| m3 | 13.7 support rows (deviation 3) | No support rows exist, so every new fit is `experimental`. That is correct under RM42b (D6), and the probe confirms it. The plan's six X58b2 rows (13.7) and the `ctmle-oat-per-arm-parametric-extensions` study are not in the branch yet | Track them in the PR checklist. They land with the declared run (13.8). No code change now |

### NIT

| id | where | finding | remedy |
| --- | --- | --- | --- |
| n1 | KW0, DW0, DW4 "drops the weight", BW3, KW2/PW2/DW3 "shipped" controls | These controls recompute an alternative in the test. They do not mutate the code path. My code-level versions of each were killed (M1 psi packing, M2 `mass=None`, M4 unfiltered band, M17 unnormalized mass), so the witnesses are sound | Optionally convert BW3 to a `monkeypatch` of the `tmle.py` band filter, and DW0 to a patch of `stack_from_fit`'s packing. That way, each control fails when that seam regresses |
| n2 | `test_oat_multi_arm_stack.py:171-197` (KW1, deviation 5) | The Jacobian-only coupling is the right control for an FD check: a coupling made consistently in the rows and the Jacobian is invisible to KW1, and only KW0 (the fit solves the uncoupled score) catches it. The docstring does not say which witness owns the consistent coupling | Add one sentence that names KW0, or add a KW0 control with `R_0 + R_1` in arm 0's score row |
| n3 | 13.2 unit-test list | The round trip of a K=3 fit with `par` is missing (`test_a_three_arm_fit_round_trips` uses `("ey", "ate")`). The "golden text" of a band with an omitted estimate is a substring check | Add `par`/`paf` to one round-trip fixture. Pin the full band block of `summary()` in BW3 |
| n4 | PW1 `test_ey_obs_is_the_empirical_curve` | Only the unweighted curve is checked. The `w (Y - P_n^w Y)` form of 13.2 is not pinned on a weighted fit | Add the weighted case on the `weighted` fixture |
| n5 | `_oat_stack.py:783-786` (`StackReport` docstring) | Broken wrap: "on\n the fitted scale. The fit\n reports" | Reflow |
| n6 | `learners/parametric.py:480-497` (`parametric_outcomes`) | The walk covers SuperLearner lists and tuples, Pipeline, CalibratedClassifierCV, Bagging, Voting and OneVsRest (probe `probe_walker.py`). A wrapper without `get_params` is not searched, and the docstring does not say so | State that scope in the docstring |

## The implementer's deviations

| # | deviation | judgement |
| --- | --- | --- |
| 1 | DW2 control replaced | **Accept.** The plan's control (raw masses with `A_psi,psi = -1`) cannot fail on the reported rows. Every other block scales by `S`, so the forward substitution gives `A_p,b * u_b = (S A') (u'/S)`, and the `psi` rows do not move. The replacement, which normalizes no block, is a valid control. My code mutation M17 (normalization removed in `FoldStackProblem.__init__`) is killed by the composition FD and W0 tests |
| 2 | `_builds_default_band` deleted; generic filtered band | **Accept; no narrower alternative needed.** This is exactly 13.2 row `tmle.py:1777-1799` and D3. See "Deviation 2" below |
| 3 | no support rows; new fits experimental | **Accept** under RM42b (D6); see m3 |
| 4 | mismatched `arm_columns` raises `MethodConfigurationError(INVALID_DECLARATION)`, TMLE included | **Accept** (Q8, 13.2). It is not a `CapabilityError`, so it agrees with RM42b. The width computation is wrong for categorical vectors (M1) |
| 5 | KW1 mutates the Jacobian only | **Accept**; see n2 |
| 6 | KW6 widened | **Accept.** It covers 3 failed arms x 2 references with `ey`, `ate`, `rr`, `ey_obs`, `par`, `paf`. It kills code mutations M5, M6, M7, M14 and M18 |
| 7 | kappa of the U-shaped law on arm 0 | **Accept.** `kappa = (1.101, 1.042, 1.045)`, so every arm departs from 1. A permuted kappa moves the rows by 0.30 to 6.05, far above the `1e-10` tolerance |
| 8 | some controls in memory | **Accept** (13.2 asks for `monkeypatch`); see n1 |
| 9 | retarget to `ey_obs`/`par` reads the stack | **Accept.** It follows from `STACKED_ESTIMANDS`. The test pins the `ate` SE to the fit's |
| 10 | no docs | **Accept as deferred**, as a merge gate; see m1 |

## Deviation 2: what the generic band changes

**Mechanism.** The band now covers `{e : e.supplies_inference}` and needs `len(banded) > 1`. The
result-level guard `supplies_inference(result.inference_status)` stays. `reported_status`
(`inference/results.py:131-161`) refuses a mix of fit statuses. So on any TMLE-family fit whose
result supplies inference, `banded != estimates` only when an estimate carries a parameter status
(`PARAMETER_STATUSES = {constant_node_plugin, stack_failure_plugin}`). On the point-treatment
path only `stack_failure_plugin` exists, and only an admitted per-arm parametric `CTMLE` sets it.
Before this change, such a mix made `simultaneous_bands` raise (`multiplier.py:469`). LTMLE keeps
its own `_bands` and does not build a `TMLEResult`. The repeat pre-check at `tmle.py:1644` was
gated by the hook, which returned `True` for every non-X58 fit, so it is unchanged for them.

**Non-X58 behaviour changes.**

| fit | `simultaneous` | estimates | summary |
| --- | --- | --- | --- |
| TMLE (any), DRTMLE, CTMLE selector strategies, CTMLE derivative, LTMLE | unchanged | unchanged | unchanged, except where the status record text prints (next rows) |
| CTMLE `strategy="oat"`, shared or per-arm with other learners (`generated_design_plugin`) | unchanged (none) | unchanged | the status reason gains "That fit admits any number of arms and observation weights." This is a record-text edit, not deviation 2 |
| fits that print the `estimated_weight_plugin` reason (guarded DRTMLE, sequential g-computation, sequential IPW) | unchanged | unchanged | reason reworded; this is what turns B1 red |

The probe (`band_probe.py`, `band1.pkl` vs `band2.pkl`) confirms the first two rows on 12
non-X58 configurations.

**X58a-admitted fits (not X58b2's new compositions).** A binary per-arm parametric fit with the
default `simultaneous=True` now builds a band, labelled `experimental`. With `repeats > 1` and
the default band, it now raises `CapabilityError` (n4, planned in 13.5, tested in
`test_oat_per_arm_crossfit_support.py::TestTheDefaultBand`). Its summary note changes.

**Studies.** No registered study's committed results can move.

- Every X58a and X58b1 study fit passes `simultaneous=False`: `canonical_ctmle_oat_per_arm_parametric.py:693` and `..._crossfit.py:638`. The identity check confirms it.
- The point-treatment band studies need no parameter status, so their bands are unchanged: `multi_arm_tmle_properties`, `mar_arm_indexed_cvtmle_properties`, `canonical_composite_drtmle`, and `canonical_ctmle_oat_per_arm`, which builds its band itself from the generated-design curves.
- The longitudinal band studies run LTMLE, whose band code is untouched.

## Correctness against 13.2 and 13.4

| item | status |
| --- | --- |
| K-arm stack: dimension, block order, cross-arm structural zeros, per-arm `x_a` with `K - 1` indicators | correct. KW0 (n=3,000), KW1 (FD < 1e-6, exact zeros), KW2 (n=200,000 within 3%), KW4 (closed form to 1e-10) pass. The composition K=3, V=5, weighted passes W0 and W1 |
| weighted stack: `mass = w / sum w`, rows unweighted, curve `w_i (-A_w^{-1} U_i)`, `psi` packed as the `w`-mean | correct. `A = sum m_i dU_i = (1/n) sum w~_i dU_i = A_w` with mean-one `w~`. DW0, DW1 (duplication, exact), DW3 (n=200,000) and the weighted grid FD pass. The shipped-column mean is not witnessed (M2) |
| `ey_obs`, `par`, `paf` | `ey_obs` keeps `w (Y - P_n^w Y)`. `par` = `ey_obs` - stacked reference (PW1 exact). `paf` delta method (PW3 FD). PW2 SDs within 3% |
| estimated weights | `precedent_status(["estimated_weight_plugin", TMLE status])`. The curves are identical to the fixed-weight fit (DW4). The label is `experimental` with X50 evidence |
| band | BW1 critical value and half-widths equal the stacked-curve multiplier to `rtol 1e-12`. BW2 within 3% at n=200,000. BW3 filters the failed estimates |
| `READS_SINK` / `TargetContext.reads` | Every built-in target in `STACKED_ESTIMANDS` records its reads: `ey`, `ey0`, `ey1`, contrasts, ratios, `ey_obs` (none), `par`/`paf` (reference). The sink is set only by `CTMLE._estimates_for`, reset before the shipped rebuild, and `None` (a no-op) elsewhere. An unrecorded name counts as reading every arm (`_held_estimates`; mutation M8 killed). Regime, tilt and policy contrasts also record codes. That is harmless, because no consumer reads them |
| Q8 walker `parametric_outcomes()` | Finds a learner bare, in a SuperLearner list or tuple, in a Pipeline, and in sklearn meta-estimators. It is cycle-safe. Mutation M10 is killed. The width computation is wrong (M1) |
| RM42b | Unstudied K=3, K=4, weighted, population-target and band fits are admitted and labelled `experimental`. Refused compositions stay at `generated_design_plugin`. The only new raise is a `MethodConfigurationError` for an invalid declaration. The only `CapabilityError` is the existing repeat-band refusal (n4) |
| numpydoc | New public docstrings use `name : type`. `parametric_outcomes` has Parameters and Returns. `stacked_arms` is documented under Parameters. `TargetContext` is not in the API pages. mypy is clean |

## Mutation log

| mutation | result | killing test |
| --- | --- | --- |
| M1 unweighted `psi` pack | killed | composition W0 |
| M2 `mass=None` | killed | composition W0 |
| M3 shipped column at unweighted mean | **survived** (371 passed) | none (M2) |
| M4 unfiltered band | killed | BW3 |
| M5 `par` reads no arm | killed | KW6 |
| M6 `ey_obs` reads the reference | killed | KW6 |
| M7 sink never filled | killed | KW6 |
| M8 fallback inverted | killed | `test_an_unrecorded_estimate_reads_every_arm` |
| M9 preflight width `n_arms` | killed | KW0 fixture |
| M10 walker skips `get_params` | killed | preflight `[library]` |
| M11 estimated-weight status removed | killed | DW4 |
| M12 `shipped_std_error` unweighted | **survived** | none (m2) |
| M14 contrasts read reference only | killed | KW6 |
| M17 mass not normalized | killed | composition W1 |
| M18 ratios read reference only | killed | KW6 |
