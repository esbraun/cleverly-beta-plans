# X5 implementation review 1 (PR 1 steps 1-4, commits 993ddf6 and 7e586ae)

Verdict: merge after fixes (fix the three majors before step 5; no re-review needed if they land as described).

Counts: 0 blockers, 3 majors, 6 minors, 1 nit.

## Verified, no finding

- Plan conformance (check 1). Every in-scope item of 3.1-3.6, 3.8, 4.1 (static part) and 6 is built. Nothing outside the plan changed beyond the gate-driven edits the progress log names. F43 in `docs/roadmap.md` is early but gate-driven and correct.
- Signs, masks and guards (check 2). Traced a 3,000-row resample of the finite law and a 2,000-row GLM draw through `target_static`:
  - H_Z = 1{A=a'} Δu / g(a') at the observed A, with Δu fitted at A = a*.
  - H_Y = 1{A=a'} q̃(Z|a') h(a*) / {g(a*) r(Z|a') h(a')}, read at the observed Z.
  - H_M = 1{A=a*} / g(a*).
  - g, h and r are truncated at the bound; q and the h numerator are not.
  - The counterfactual-arm columns in `_apply` agree with the observed ones. The final-score check enforces this, and M6 witnesses it.
  - Treatment codes stay correct for levels {1, 2} and for string levels; a recode does not change the estimates.
- Fold rule. u_j (`fit_fold`) and ṽ_j are built from fold j's own models on T_j, and each prediction goes to V_j only. In-sample fits use one fold.
- Order q → b → v and P_n D = 0. On the shipped code, every block and effect has max |mean IC| ≤ 7e-13 off the truth (pairs qb, gq and hb cross-fitted, and the GLM fit). See major 1 for the missing test.
- Rank-revealed solve: `max(n, k) · eps · s_max`, numpy's default, as in 2.3 step 9.
- Natural-effect reduction: with no Z, b has one level, there is no q tilt or z term, and ratio = 1. Natural and interventional agree bitwise without Z.
- Refusals:
  - Natural effects with Z refuse at `identify` and in the engine.
  - A non-binary Z refuses F43 before any learner.
  - The ratio scale refuses a non-binary Y, and an outcome outside `q_bounds` refuses.
  - The role, method-field and n_bootstrap refusals carry the codes of 3.8. stratify_by is unreachable because `CrossFitting` refuses it (shared F32).
  - The method table matches 3.1, with riesz_tmle on R1.
- Exact-law tests and mutation controls (check 3):
  - The Gateaux, remainder, robustness-table, M1-M3, M16, M17 and M19 tests are present.
  - M4-M11 have engine witnesses.
  - I re-ran the rep37 tolerance mutation and the M9 mutation, and both fail as they should.
  - An extra mutation of `predict_u` that evaluates u at a' instead of a* fails six tests (the Gateaux IC test and the q-alone cells).
  - The 242 mediation tests pass in 12 s.
- Replicate-37 row check. `tests/unit/test_mediation_targeting.py:66-90` is present: 5 directions kept, relative score below 1e-10, `singular_hessian` recorded. The 1e-6 tolerance mutation drops to 4 directions with a score above 1e-10, and the test asserts both.
- Experimental row check. `MEDIATION_MEASURED` is empty, so every block and effect reads experimental in its support, `to_frame`, the summary table and its note. `result.ratio` and `contrast` inherit it through `combine_support`.
- Static `max_iter` row check. Refused IMPLEMENTATION_GAP X5 with a true reason. That matches the plan's treatment of `iterate`, an unread static setting. PR 2 must make it readable on the IPSI path only.
- `assess_score` and `targeting_curve` refuse INVALID_DECLARATION. This is correct: `RefusalReason` has no NOT_APPLICABLE, and the generic refusal for any non-ConditionalContrast estimand on the next line uses INVALID_DECLARATION too. The special case is redundant but harmless.
- Plots and assessment (check 7):
  - The sweep kinds and the plot-matrix family exist (4 static kinds; the 2 IPSI kinds are PR 2).
  - Each refusal text in the code matches the plan's section 6 table word for word.
  - The diff adds no `UNSWEPT` or plot-matrix exemption.
  - `test_plotting_result_matrix.py -k mediation` passes (17).
- Docs impact (check 8). The API listings, settings rows (`used_on` "mediation") and the regenerated `validation-methods.md` column match `MEDIATION_FIELDS` and `ASSESSMENT_CAPABILITIES`. The F43 quotes and page range match `sources.md:126-127`.
- Project rules (check 5): no compatibility code, numpydoc field docs on the dataclasses, no 3.12+ syntax.

## Findings

### Major 1: P_n D = 0 after targeting has no test off the truth
`src/cleverly/estimators/_mediation_targeting.py:405-420`; tests `tests/unit/test_mediation_exact.py:212-232`.

Two terms of the influence curve are invisible to every test, because at the truth both tilts are zero:

- the z term reads the tilted q̃(1 | a', W);
- the b term reads the tilted b̃.

I ran two mutations through the whole mediation test set:

- **X1:** `z_obs - tilted.q[:, treated]` → `z_obs - view.q[:, treated]`.
- **X2:** `outcome - b_tilde_obs` → `outcome - b_obs`.

No test fails apart from the four `mutate`-based tests, which fail only because their own anchors collide with the patch.

Off the truth, the in-sample finite-law fit with q and b wrong (`oracle_learners("qb")`) gives max |mean IC| of:

| code | max \|mean IC\| |
| --- | --- |
| shipped | 3.0e-15 |
| X1 | 1.6e-2 |
| X2 | 1.7e-2 |

With g and b wrong (`"gb"`), X2 gives 1.4e-2. The standard errors move too. The M7 test asserts a centred IC only at the truth (`wrong=""`), where the efficient influence function has mean zero exactly anyway, so it witnesses nothing about the targeting.

Pattern search: the same at-the-truth-only centring is the sole P_n D check in `test_mediation_exact.py`. `test_mediation_targeting.py`, `test_mediation_crossfit.py` and `tests/e2e/test_mediation.py` assert tilt scores but never the IC mean.

Smallest fix: in `test_mediation_exact.py`, add a test that `max |mean(result[name].influence_curve)| < 1e-10` for every estimate, on `_cached("with_z", w)` for w in ("qb", "gb", "hb"). It fails under X1 and X2.

### Major 2: `planned_fits` undercounts the u regressions and the test pins the wrong number
- Code: `src/cleverly/estimators/mediation.py:860`.
- Test: `tests/unit/test_mediation_result.py:88-95`.

`fit_fold` fits one u model per distinct treated level of the blocks, which is `{a', a*}` because θ(a*, a*) has treated level a*. That makes 2 per fold. `_planned_fits` counts 1.

On `sweep.fit_mediation_interventional()` (2 folds), the fit makes 10 pseudo-learner fits (`len(m.u) == 2` in each fold), but the plan reports 8 and calls itself `exact`. The test's comment ("one u per fold") and its pinned `"pseudo_learner": 8` enshrine the error, so this gate passes for the wrong reason.

Fix:
- Use `times=len({t for t, _ in blocks})`, which is 2, on the u row.
- Correct the test to 10 and the comment.
- Derive the expected count from `result.nuisance.models`, so the test cannot drift again.

### Major 3: `MediationData` breaks the repr gate it was added to
`src/cleverly/data/mediation_data.py:35`, with `tests/unit/test_summary_coverage.py:224` (`test_every_repr_only_object_prints_one_short_line`).

`MediationData` is listed in `REPR_CLASSES` by this diff, but the test fails. The `@dataclass(frozen=True)` decorator on the subclass generates a field-by-field `__repr__`. That repr overrides `CausalData.__repr__` (`causal_data.py:146`) and prints every array across many lines.

I ran `test_sweep_coverage.py`, `test_assessment_contract.py`, `test_documentation_settings.py` and `test_summary_coverage.py` together: 181 passed and this 1 failed. The fast-suite gate is red. The progress log's "summary/assessment tables 25 + 3 passed" did not include this test.

Fix: `@dataclass(frozen=True, repr=False)`, so the inherited one-line repr applies, or a short `__repr__` that also names the mediators and the confounder.

### Minor 1: the fold-dependency test misses two of the plan's assertions
`tests/unit/test_mediation_crossfit.py:73-123`. Plan 4.1 asks for three things:

1. Perturb Y and M on V_j.
2. Assert that û_j is unchanged on fixed inputs.
3. Run an unpinned control in which ṽ_j moves.

The test perturbs Y only, has no û_j assertion, and has no unpinned control. So the u half of the fold rule has no witness: building u's target from `nuisance.oof.b` instead of fold j's b would pass every test.

Fix:
- Also flip M on V_0.
- Assert that `predict_mean(models[0].u[a], X_T0)` is bitwise unchanged.
- Add `assert` that the unpinned v_0 coefficients move by more than 1e-6.

### Minor 2: no damping witness
`tests/unit/test_mediation_targeting.py:147-152`. Plan 4.1 says the strong-q case is "a nonzero witness for the damping": an undamped step stalls on it. The test checks only that the shipped solve converges.

Fix: add a mutation that sets `_newton_logistic`'s backtracking to one full step, or call it with the line search disabled, and assert that the q score stays above 1e-10.

### Minor 3: wrong and unread citations in user-facing text
- `src/cleverly/study.py:7589` attributes the incremental mediation effects to "Díaz et al. (2021), Section 5". They are from [2] (Hejazi et al. 2023), and section 5 of [1] is its simulation (`sources.md:132`).
- `study.py:5949` cites "Biometrika 108(3), Sections 2-4", but only the arXiv version was read (plan section 0).

Fix: cite Hejazi et al. (2023) for IPSI, and cite [1] as arXiv:1912.09936v2, as `mediation.py`'s docstring already does.

### Minor 4: the effect-sum IC test is pinned below one ulp
`tests/unit/test_mediation_exact.py:113` uses `atol=1e-15`. The ICs reach |IC| = 14.85 on the finite law, and one ulp there is 1.8e-15. The observed gap is already 8.9e-16. A summation-order or BLAS change fails it with no real change.

Fix: `rtol=0, atol=1e-12`, or `atol=4 * np.spacing(max |IC|)`.

### Minor 5: inner Newton stop is absolute while the fit's gate is relative
- Fit gate: `src/cleverly/estimators/mediation.py:775`.
- Inner stop: `src/cleverly/fluctuation/iterative.py:1427`.

The inner solve stops at `max|score| / total_weight ≤ 1e-12`. The fit then refuses any tilt whose relative score (score / mean|w h|) exceeds `tol = 1e-10`. When a column's mean |h| is below 1e-2, which happens when Δu is small, a converged solve can be refused with a misleading "check positivity" message.

On the finite-law resample with GLM learners, the q tilt read 8.2e-11, within 20% of the bar. I saw no refusal in 40 simulated fits at Z effects down to 1e-3.

Fix: pass `tol * score_scale(columns)` (the smallest column scale) as the inner tolerance, or take one more Newton step until the relative rule holds.

### Minor 6: e2e covers one family
`tests/e2e/test_mediation.py:33`. Plan 4.1 asks for "the public path ... for each family". Only `InterventionalMediation` runs end to end.

Fix: add a `NaturalMediation` case on the `no_z` law through `CausalStudy`. IPSI comes in PR 2.

### Nit 1: support report Kish size omits q/r
`src/cleverly/estimators/_mediation_assessment.py:188-194`. The docstring says this is "the Kish effective size of each block's outcome clever covariate", but with Z the column omits the q̃/r factor of H_Y.

Fix: either include the factor or say "its g and h part". Also, the `data.is_continuous_treatment` branch at `mediation.py:656` is unreachable (the data layer refuses first); it can go.

## Not run
`nox -s docs` and the fast suite, which are known state. `test_sweep_coverage.py`, `test_assessment_contract.py`, `test_documentation_settings.py` and `test_summary_coverage.py` were run together: 181 passed and 1 failed (major 3). `test_plotting_result_matrix.py -k mediation` passed 17 of 17. The full plot matrix and `test_serialization.py` were not completed.

## Remediation (2026-11-29, commit dceb09a)

| finding | fix | test |
| --- | --- | --- |
| Major 1 | Off-truth P_n D = 0 test on fits `qb`, `gb` and `hb` (it first asserts the tilts move). Mutations X1 and X2 are now controls. | `test_mediation_exact.py::test_the_targeted_influence_curve_is_centred_off_the_truth`, `test_an_untilted_confounder_in_the_z_term_is_not_centred`, `test_an_untilted_outcome_regression_in_the_b_term_is_not_centred` |
| Major 2 | The u row counts the distinct treated levels (2). The test derives its counts from `nuisance.models` and `folds_v` and pins 10. | `test_mediation_result.py::test_the_planned_fits_count_each_fold_s_models` |
| Major 3 | `@dataclass(frozen=True, repr=False)` on `MediationData`. | `test_summary_coverage.py::test_every_repr_only_object_prints_one_short_line` |
| Minor 1 | Y, M1 and M2 changed on V_0. Fold 0's `du` is bitwise equal. Unpinned control: v_0 moves above 1e-6. Added a mutation that fits u on every row, which fails the u assertion. | `test_mediation_crossfit.py::test_a_fold_pseudo_regression_reads_no_validation_outcome`, `test_unpinned_tilts_move_the_fold_pseudo_regression`, `test_a_fold_u_fitted_on_every_row_reads_the_validation_rows` |
| Minor 2 | Damping witness: line search removed, so the q tilt refuses as "not solved". The shift is raised from 2 to 4, the smallest integer at which full steps fail; at 2, full steps solve. The docstring records why. | `test_mediation_targeting.py` strong-q test |
| Minor 3 | IPSI refusal cites Hejazi, van der Laan, Rudolph and Díaz (2023). Identification cites arXiv:1912.09936v2, Sections 2-4. | `study.py` text |
| Minor 4 | `rtol=0, atol=4 * np.spacing(max abs IC)`. | `test_mediation_exact.py::test_effects_add_up_exactly` |
| Minor 5 | The inner Newton tolerance is `tol * min column scale * n / sum(w) / sqrt(k)`, so inner convergence implies the relative rule. | the existing targeting and exact tests |
| Minor 6 | The e2e test is parametrized over interventional (with Z) and natural (no Z) through `CausalStudy`. | `tests/e2e/test_mediation.py` |
| Nit 1 | The Kish docstring and the assessment interpretation say "g and h part". The unreachable continuous-treatment branch is removed. | n/a |

Gates:
- Mediation unit and e2e tests, plus the four gate modules: 280 passed.
- Gateaux, remainder and refusal modules: 177 passed.
- `test_plotting_result_matrix.py` and `test_serialization.py` in full: 1272 passed.
- ruff and mypy: clean.
- Not run: the fast suite, the full suite and `nox -s docs`.
