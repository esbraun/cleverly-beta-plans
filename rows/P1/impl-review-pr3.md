# P1 PR 3 implementation review (`claude/p1-pr3` at `836275ab`, base `cb17f08f`, plan `plan-pr3.md` rev 2)

**Verdict: APPROVE WITH FIXES.** No blockers.

**What is right.**
- The estimator, the influence curve and the refusals match the plan.
- Every term that vanishes at the truth has a witness in the fast tier, except the armwise index
  of `correction_check`. Its code is correct; only the test is missing (F4).
- The study's gates are read by code, and seed and stream hygiene is sound.

**What needs fixing.**
- F1 is a prediction error that rev 2 carried in from my own review. The law P "known
  mechanism" SDs and the `d_star` ratios were computed at the untargeted outcome regression.
  At the targeted limit, the slope's `d_star` reading no longer witnesses `D_A`, and the
  documentation's efficiency figures are wrong.
- F2 is a real fragility in the residual mask of the omitted-variable bound.

Counts: blocking 0, should-fix 4, nit 5.

**Checks run.**
- The new test files pass: 139 passed, 1 skipped (the pilot has not run). The related OVB,
  composition-operations, status, conditional-contrast and curve-assessment files pass (395).
- Ruff check and format are clean on the 36 changed Python files.
- I did not run the full suite.
- Scratch scripts are in `/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/pr3review/`:
  `targeted.py`, `probe_mask.py`, `probe_loaded.py`. Run them with `PYTHONPATH=src` from the
  worktree.

## Verified

| area | verdict | evidence |
| --- | --- | --- |
| Weighted reductions: `phi_j` multiplies the `Q_r` and `g_r2` targets, including the foldwise training targets; `g_r1` is unweighted and `(n, K)` | right | `estimators/reduced.py:795-839`; `test_reduced_projection.py` checks against closed forms on L-g and L-Q with both mutants |
| Equation (9) covariate: term-major `2p` columns at two arms with signs `(-1, +1)`; arm `k`'s columns `k, k+K, ...` at `K > 2` | right | `fluctuation/reduced.py:266-289`; the armwise solver reads `h[:, column : k*width : k]` (`fluctuation/mechanism.py:339-342`) |
| Equation (10): `1_a g_r2,j / g_r1`, one column per arm and term | right | `fluctuation/reduced.py:181-203` |
| Influence curve: `M^{-1}[... - (C_t - C_r)]` with `C_a = D_A,a + D_Y,a`, unscaled and weighted | right | `inference/influence.py:4345-4352`, `:3710-3722`; checked row by row against the closed form at 1e-10 (`test_drtmle_projection.py:232-237`) |
| Status: `reduced_regression_plugin` iff guard non-empty, projection, and no declared mechanism; `guard=()` keeps `influence_curve` | right | `drtmle.py:832-845`; tests `:261`, `:324` |
| Refusals R-dr-* and R-ct-*, before any learner, on the engine and study routes | right | `drtmle.py:361-475, 1724-1729`; `ctmle.py:1187-1237, 4302-4308`; `study.py:6237-6288`; sentinel-learner tests |
| R-dr-tools only at the curve's held-out rows; study score tools unchanged | right | `_curve_assessment.py:654-659`, `assessment.py` curve rows; tests `test_drtmle_projection.py:691-706` |
| Curve `corrections` and `truncation_curve` routed to the producing fit; a curve with no fit refuses through its replay record | right | `probe_loaded.py`: both rows are unavailable on `replace(curve, fit=None)` with `curve_replay_no_producing_fit` |
| OVB representer `submodel.observed @ M^{-1}e_j`, two input arrays, Gram bracket `(phi'z)(phi'b)`, R-ovb-ratio as `_axis_gap` X82, R-ovb-strata, benchmark of a modifier refused | right | `omitted_variable.py:2153-2165, 2201-2205, 2364-2367, 687-716, 3519-3525`; mutants (drop `M^{-1}`, drop `phi_j`, `M` doubled) and Gateaux test |
| Refutation truths per kind (plain, strata per stratum, CDE at `z`, two-mechanism plasmode refused); placebo null 0 | right | `validation/_point_generated.py:258-361`, `refute.py:1518-1521, 3015-3029`; `test_projection_refutations.py` (independent sums at 1e-12; the stratum and `z` witnesses) |
| Study: seed 20261531/2 unique; separate sample and fold streams per group and phase; withheld groups read plug-in columns; cells match `group_cells`; the run refuses undeclared cells | right | `projection_methods.py:62-64`, `projection_methods_properties.py:57-77, 222-232`; design tests `:50-79, 112` |
| Slow offset `n^(-1/3) W2(1+W1)`; ladder signs; growth on the smallest and largest rungs | right | `projection_methods_law.py:62-63`; the rule keys `dr_slow_n{n}__{term}__first_order` match `one_wrong_rule.rungs` |

## Should-fix

### F1. The law P "known mechanism" predictions use the untargeted outcome regression

The SDs `0.0157 / 0.0159` (DR-TMLE) and `0.0167 / 0.0177` (TMLE), and the `d_star` ratios
`1.063 / 1.113`, evaluate `D*` and `D_A` at the wrong GLM's limit. My review computed them the same
way and rev 2 adopted them, so this error is partly mine.

With a known `g`, the projection fluctuation's population score
`E[phi sum_a s(a)(Qbar_0 - Qbar*)(a)]` is nonzero at the wrong GLM. The estimator's limit is
therefore `Qbar*` with `eps = (-0.0795, 0.0700)`, not `Qbar`. Equation (10) does not move at
`g = g0`. Recomputed at `Qbar*` (`targeted.py`):

| quantity | at the untargeted `Qbar` (shipped) | at the targeted limit |
| --- | --- | --- |
| SD of `D* - D_A`, intercept / slope | 0.0157 / 0.0159 | **0.0157 / 0.0162** |
| SD of `D*` (the TMLE projection) | 0.0167 / 0.0177 | **0.0163 / 0.0171** |
| `d_star` ratio | 1.063 / 1.113 | **1.039 / 1.057** |
| `dr_glm` conservative ratio | 1.19 / 1.00 | 1.189 / 1.00 (unchanged) |
| ladder 1k / 4k / 16k | -0.71 / -0.91 / -1.15; -0.54 / -0.69 / -0.88 | -0.70 / -0.89 / -1.12; -0.52 / -0.66 / -0.83 (signs and floors hold) |

The smoke's reading of about 1.05 (deviation 4) agrees with the targeted figures. Three
consequences follow:

- **No study witness for `D_A`.** The slope ratio 1.057 lies inside the calibration band
  (0.93, 1.07). The study then has no `D_A` witness on either term, which contradicts rev 2's
  5.3. The fast-tier exact-law curve test stays the only witness, and it is sufficient.
- **Wrong efficiency figures.** The figures in `docs/technical-reference/conditional-effects.md:741-746`
  are wrong. DR-TMLE is about 4% and 5% tighter than TMLE, not 6% and 10%.
- **Stale pins.** `READING_CLAIMS` (`tests/studies/projection_methods.py:250-254`) and the design
  test (`tests/unit/test_projection_methods_design.py:160-171, 268-275`) pin the untargeted
  numbers.

**Fix.**
- In `projection_methods_law.py`, solve the population projection fluctuation and evaluate
  `D*`, `D_A` and `Q_r` at `Qbar*`.
- Re-pin the design test to `0.0157 / 0.0162`, `0.0163 / 0.0171` and `1.039 / 1.057`.
- Update `READING_CLAIMS` and the docs paragraph.
- State that the study has no `D_A` witness and that the exact-law curve test
  (`test_drtmle_projection.py:232-251`) is the witness.
- The user-guide sentence "these can be narrower" stays true.
- Record the correction in the plan's revision table.

### F2. The residual mask tests `phi'b != 0.0` exactly, which rounding breaks under an intercept

`omitted_variable.py:1784` masks `support` with `(axis.basis @ axis.coefficient_rows(parameter) != 0.0)`.
Take `Indicators(V, intercept=True)`. The intercept's `b = M^{-1}e_1` is zero on the non-reference
strata in exact arithmetic, but `np.linalg.inv` of the einsum Gram matrix leaves `±2.2e-16` there
at some sample sizes. In a reproduction with the same einsum and inverse, `p_1 = 0.3, n = 4000`;
`0.37, n = 997`; and `0.2718, n = 4000` all gave nonzero values on every non-reference row. The
mask then covers every row, so `sigma^2`, the bound, the robustness value and the contour change
discontinuously with `n`. The test law (n = 18) happens to be exact (`probe_mask.py`), so no test
sees this.

**Fix.** Mask with a relative tolerance, for example
`np.abs(v) > 1e-10 * np.max(np.abs(v))`. Add a test on an `intercept=True` basis at a size that
rounds: assert that the intercept's `sigma^2` equals the reference-stratum-masked value, with a
mutant on the exact-zero mask.

### F3. The stratum bridge checks `nu^2` only, not `sigma^2` or the bound

Plan 4.4 (rev 2) asks for equal bounds, robustness values and contours on an exact law.
`test_the_stratum_bridge` (`tests/unit/test_omitted_variable_axes.py:634-660`) asserts only `nu2`
and `psi_nu2`. The mask that F2 concerns is exactly what the missing `sigma^2` assertion would
cover.

**Fix.** Assert `sigma2`, the bound at one `(cf_y, cf_d)`, and the robustness value against the
stratified ATE. Use a tolerance if the two fits' targeted regressions differ off the exact law,
and say so in the docstring.

### F4. The armwise index of `correction_check` has no witness (deviation 7b)

`_term_rows` reads the stored mechanism score at `column*p + j` above two arms and at `j*K + column`
at two arms (`validation/drtmle.py:841-842`). The two layouts match the solvers: the armwise solver
concatenates each arm's `p` scores (`fluctuation/mechanism.py:337-345`), and the binary route is
term-major. After convergence every stored score is about zero, though, so a swapped index passes
every test. The three-arm path reaches this code through the multi-arm pair composition.

**Fix.** Add a unit test of `_term_rows` with a synthetic `mechanism.score = arange(K p)` and
`reduction.score = arange(K p)`, for `K = 2` and `K = 3`. Assert that each `(arm, term)` row reads
its own entry. A `guard=("g",)` fit also gives a witness for the `D*_Q` side
(`test_an_unsolved_term_reports_its_own_mean` covers the reported side only).

## Nits

- **N1.** `docs/user-guide/conditional-effects.md:212-213` says DR-TMLE "keeps the estimate on target
  when the treatment model is wrong". The extra regressions protect the interval when one model is
  wrong. The point is consistent whenever either model is right, as the plain fit's is. Reword to
  "keeps the interval valid when the outcome model is wrong and the treatment probabilities are
  known".
- **N2.** The `EffectCurveResult` docstring (`effect_curves.py:678`) lists
  `fitted_method : {"tmle", "collaborative_tmle", "ep"}`. A DR-TMLE curve carries `"drtmle"`
  (`test_drtmle_projection.py:696`). The `diagnostics` docstring (`:730-732`) names the C-TMLE
  refusal but not R-dr-tools.
- **N3.** Deviation 5, weights against duplicated rows at 1e-7: acceptable, since the alternation
  stops at different rounds. Passing a tighter solver tolerance in that test would let it assert
  the curves too, not only `psi`.
- **N4.** Deviation 9 (the mypy error at `test_drtmle_projection.py:604`): harmless, because tests
  are outside the mypy scope. Annotate `records` or cast to clear it.
- **N5.** The curve's `corrections` row routes every `"drtmle"` curve, including `guard=()`, whose
  fit solves nothing. The fit's own `corrections` decides what happens there. Pin that behaviour
  with a test, or route only guarded fits.

## The implementer's deviations

| # | deviation | judgment |
| --- | --- | --- |
| 1 | the point-reading fallback is reachable only by forcing, since one row per arm always finds a budget | accept. The forced tests (`test_projection_methods_design.py:377-470`) cover the refusal and the `pilot_2` precondition |
| 2 | 6 bias cells plus the `dr_glm` bias clauses instead of 8 rows | accept. `one_wrong_rule`'s `conservative` and `valid` kinds carry "bias equivalent", which is the same gate |
| 3 | readings in the `spread` family; cells follow the one-wrong naming | accept. `spread` is forced to pass (`projection_methods_properties.py:268`), and the names match `one_wrong_stem` and `rungs` |
| 4 | `d_star` predicted 1.063 / 1.113, smoke about 1.05 | **F1.** The prediction is wrong, not the smoke. The docs label them predictions, but the docs SDs carry the same error |
| 5 | weights at 1e-7 | accept (N3) |
| 6 | `Q_WRONG_ARM1` is `+0.1` at `w = 1, 2` | accept. `Q + 0.1w` would put `Qbar(1, 2)` at 1.0. The tied cells and the 0.0375 figure are unchanged |
| 7a | flipping the sign of an equation (9) column is invisible | accept. Each column has its own fluctuation parameter, so the flip only negates that parameter. `g*` and the reported `D_A` (from `reduced_correction_parts`, not the covariate) are identical, and no test can or needs to see it |
| 7b | stored-score layout has no witness | **F4** |
| 8 | the docs' efficiency SDs are quadrature predictions | accept the labelling. The numbers need F1 |
| 9 | mypy error in a test | N4 |
