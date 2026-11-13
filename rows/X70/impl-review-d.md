# X70 part (d) implementation review

Range `9246a334..19b0d7f` on `claude/project-thread-tkiwcw` (one commit, "Target a working model over
the hazard curve"). Reviewer: adversarial statistics-and-code review, 2026-11-13.

**Verdict: fix then merge.**

The statistics are right. I checked each piece against the code and against my own exact-law
probes (scripts in the session scratchpad, results quoted below).

- The walked score is $P_n\, w \sum_c h\varphi\, D^{(1)}_{c,j}$.
- The direction is the gradient of that submodel.
- $D^*_\beta$ is assembled with the right index order, weights and $M$.

The full-covariance metric is positive definite and leaves the solution set unchanged. I found no
way for a shipped hazard float to move. One fast-tier test fails, and that blocks the handoff. Two
of the plan's witnesses are missing or vacuous: the observation weight in the curve, and a
non-uniform projection weight $h$. The code is correct on both today, but nothing would catch a
regression.

## What I verified (no finding)

**Walked score and direction.** `_walk_scores` (hazard.py:1965-1977) computes
`combine(terms * w).mean(-1)`. Here `combine` is $\sum_c C_{icm}\,x_{r_c j h_c i}$ with
$C = $ `weighted_design` $= h\varphi$ (msm.py:299-305), and the gather `primitive[regimen, :, horizon]`
gives `(C, J, n)` because the advanced indices are separated by a slice. `MSMTargets.coefficients`
(hazard.py:1862-1879) files $\sum_m \gamma_{jm} C_{icm}$ at `out[:, r_c, :, h_c]`. `direction`
then multiplies each unit's row by that unit's coefficient: `by_node[:, r, j]` is `(n, T)`, aligned
with `incidence[..., j]` `(n, T, L)`. The derivative of the weighted log-likelihood along it is
$\sum \gamma_{jm} s_{jm}$, so the gradient claim holds. `test_the_cell_map_files_each_cell_at_its_regimen_and_horizon`
checks the adjoint identity with nonzero random arrays.

**$D^*_\beta$.** `terms[combination.regimen, j, combination.horizon]` mixes an integer with two
index arrays, so all three are advanced indices. The result is `(C, n)`, and `.T` gives `(n, C)`,
which is correct. The terms are unweighted (`_score_terms`), and $w$ enters once, as
`weights[:, None] * bracket` (hazard.py:2525-2527), the same pattern as `msm._influence`
(msm.py:1036-1046). $M$ is `projection.jacobian` $= P_n w \sum_c h\,\dot m\,\varphi\varphi^\top / \bar w$,
and the projection is called with the same `inputs.weights` (= `data.weights`, hazard.py:1078). So
$P_n D^*_\beta = M^{-1}(\text{walk score} + \text{projection score}) \approx 0$.

Probes (saturated hazards, exact law):

| check | max abs error |
| --- | --- |
| one-cause curve vs complex-step EIF | 5e-12 (the shipped test) |
| curve of each of two competing causes vs its exact EIF | 1.9e-12 and 2.3e-12 |
| weighted curve vs $(w/\bar w)\,D^*(P_w)$ of the tilted law | 4.6e-12 (without the $w/\bar w$ factor, 16.6) |
| non-uniform $h(c, V)=1+2W+0.5a+0.3t$, $\hat\beta$ from the wrong learner | 1.0e-12 (truth moves 0.068 from the $h=1$ truth) |
| non-uniform $h$, curve vs exact EIF | 5.1e-12 |
| known stochastic policy regimen, wrong learner, $\hat\beta$ | 7.3e-12 |

**Full metric (the departure from plan 2.2): sound.** $\frac1n F F^\top$ is PSD. Replacing its
diagonal by $\sigma=\max(\mathrm{diag},10^{-12})$ only raises diagonal entries, and the
$10^{-12} I$ ridge then makes it PD. On the test law its eigenvalues run from 0.32 to 59.8.

The step $\gamma = M^{-1}s/\|s\|_{M^{-1}}$ has first-order loss change $-s^\top M^{-1}s/\|s\| < 0$, and
the walk is stationary only at $s = 0$. The stopping test reads the relative score per target, which
does not depend on the metric. So the metric changes the path, and through it the final hazards
by $O(\mathrm{tol})$, but not the solution set. With the covariance close to the submodel's
information, the step is close to a Newton step: 57 steps at the default `step_size=1e-3` on the
test law, against 77 for the cell walk.

`test_the_full_metric_changes_the_path_and_not_the_solution` confirms that a diagonal metric
reaches the same $\hat\beta$ within 1e-8, in more than 10 times the steps. The departure is
acceptable. The citation is not; see finding 5.

**Bounded nodes are unreachable.** `LTMLE._validate_targeting` raises `NODE_BOUNDS_MSM_REFUSAL`
(R-i3) for `node_bounds=` with `msm=` at construction (estimator.py:7250-7257). It runs on either
survival model, so the bounded branch of `target_hazard_msm` cannot be hit (finding 7).

**No movement of shipped paths (argued; the replay gate runs separately).**

- `direction`: the shared coefficient becomes a unit axis of length 1. `by_node[:, r, j][:, :, None]` is
  `(1, T, 1)`, the same values as the old `by_node[r, j][None, :, None]`, through the same
  elementwise operations. `cumsum` on axis 3 of a `(1, R, J, T)` array is the same sequential
  `add.accumulate` as on axis 2 of `(R, J, T)`. The flips are unchanged. So the result is
  bit-identical.
- `_score_parts`: `row = weight*q*per_row` and then `row.mean(axis=1)` is the old expression with the
  temporary named. Same operations, same order.
- `walk_curve` without a combination: `_metric_norm(score, sigma, None)` is the old expression
  verbatim, and `_walk_scores(..., None)` is `scores(...)`. `_rule_state(..., None)` is unchanged.
- `target_regimens` → `_cell_fits`: the moved body is identical (diffed against the base). `horizons`
  is still the tuple built in `target_regimens`.
- `_run_hazard` → `_run_hazard_projections`: `hazard_bounds(...)` and `StopContext(...)` are hoisted but
  take the same arguments. The separable early return is unchanged.
- `_HazardBlock.msm_fits` defaults to `()`. The `SurvivalCTMLE` block returns the six-field tuple.
  `MSMRegimenFit.converged` with `hazard=None` is the old boolean. `_msm_score_rows` is unchanged
  for recursion fits.

**Compositions now reachable with `msm=` on a hazard fit.** I found no silent different estimand.

| composition | status |
| --- | --- |
| static arms, known rules, known stochastic policies | built through $q_r$. Stochastic checked exactly (7e-12, probe), but no test (finding 4) |
| competing causes | built and tested (betas). Curves untested (finding 4) |
| observation weights | built. $\hat\beta$ tested, curve weight untested (finding 2) |
| clusters | runs (probe). Not tested (finding 4) |
| cross-fitting, `repeats=2` | run. Cross-fitting tested |
| `stopping=`, `iterate="best"` | built and tested for plumbing |
| `eliminate=` | runs (probe), same estimand as the shipped eliminated hazard fit |
| `hazard_pooling="pooled"` | runs (probe). It changes the initial fit only |
| `n_bootstrap=` | materialized refit; `_frequency_replicate` excludes hazard and msm; label `experimental` |
| truncation replay | built (`_refit_bound` passes `result.msm`), tested at the fitted bound; `diagnostics.truncation_curve` runs |
| save/load | round-trips `msm_fits[0].hazard` (probe) |
| `isotonic=True` | H5 |
| per-horizon algorithm | H14 |
| `node_bounds=` | R-i3 |
| Separable | `_refuse_separable` (estimator.py:4751) |
| `SurvivalCTMLE`, `SurvivalDRTMLE` | `PROJECTION_REFUSAL` (collaborative.py:1671-1677, drift.py:1683) |
| LearnedRegimen | learned.py:397 |
| modified treatment policy | H7 fires first (H19 is PR (c)) |
| support label | the key carries `survival_model`/`targeting` (_support.py:973-974); fits are labelled `experimental` (probe) |

**Tolerances.** The tests walk to `tol=1e-12` and check to 1e-8. The module comment gives the
reason: $M^{-1}$ amplifies the residual score about a hundredfold. That is honest, and stricter
than the shipped 1e-10/1e-8 pairing. The cross-fitted "within 1 SE" check has a wide margin: the
largest |err|/SE is 0.15 over seeds 0 to 3, so it is robust to library rounding. `mypy` (configured
files) and `ruff` are clean. `test_documentation_api`, the prose and link tests, `test_refusals`,
`test_refusal_codes`, `test_hazard_block_pin`, `test_hazard_survival_law`,
`test_hazard_targeting_rules`, `test_hazard_node_bounds`, `test_longitudinal_msm` and
`test_cross_fitted_longitudinal_msm` pass.

## Findings

### 1. Blocker: the fast suite fails on a stale allow-list entry

**Evidence.**

- `tests/unit/test_longitudinal_mixed_node.py:526` lists `("longitudinal/estimator.py", "_run_hazard")`.
- The `.treatment[...]` read moved into `_run_hazard_projections` (estimator.py:3681-3683).
- `test_every_one_column_treatment_read_sits_in_a_dispatching_function` fails with "unreviewed one-column
  treatment readers: ('longitudinal/estimator.py', '_run_hazard_projections')". I reproduced it with
  `pytest tests/unit/test_longitudinal_mixed_node.py`.

**Failure scenario.** CI's fast tier is red on the PR. The implementer evidently did not run the fast
suite.

**Remediation.**

1. Rename the entry to `_run_hazard_projections` and keep the reason "after refuse_hazard_design".
   The test's second assertion would flag a leftover `_run_hazard` entry as stale.
2. Run the full fast suite before handoff.

### 2. Major: the observation weight in $D^*_\beta$ has no witness, and the "mutation" is vacuous

**Evidence.**

- `test_a_weighted_fit_gives_the_projection_of_the_tilted_law` (tests/unit/test_hazard_msm.py:256-275) checks
  only $\hat\beta$.
- Its "mutation" is computed after the fit: `dropped = fit.influence_curves / scale[:, None]`. It then asserts
  that this array differs from `fit.influence_curves`. That holds whatever the code does.
- The same pattern serves the $M^{-1}$ "mutation" (`unscaled = curves @ jacobian.T`, test line 237). That one
  is harmless only because the exact-EIF assertion above it already covers $M^{-1}$.
- `longitudinal-tmle.md:1190` cites these as evidence: "dropping $M^{-1}$ or $w$ moves the curve".

**Failure scenario.** Delete `weights[:, None] *` from hazard.py:2525. Every test in the file still
passes, and the weighted fit's standard errors are wrong by the factor $w_i/\bar w$ row by row. The
probe shows an error of 16.6 against the correct curve.

**Remediation.**

1. Replace the post-hoc mutation with an exact witness on the weighted law-as-data fit with saturated
   hazards. The tilted law is `probs * w(point)`, renormalized. Assert
   `influence_curves[rows] == (w/mean w)[rows, None] * EIF_tilted` to 1e-10. The probe gives 4.6e-12;
   `_exact_eif` with the tilted probabilities is enough.
2. If a mutation is kept, make it a real one: monkeypatch the code path, for example by wrapping
   `inputs.weights` for the bracket only. Show that it misses while the control passes.
3. Drop or reword the "dropping $M^{-1}$" mutation, and correct the evidence sentence in the doc.

### 3. Major: every test uses a uniform projection weight $h$, so no test sees $h$

**Evidence.**

- No test passes `weights=` to `MSM`.
- $h$ enters `combine`, `coefficients` (through `weighted_design`), the bracket contribution (hazard.py:2526),
  `abs(design)` in the scale, and the projection (`model.weights`).
- With $h \equiv 1$, `weighted_design == design`, so a swap of `design` for `weighted_design` anywhere is
  invisible. CLAUDE.md's rule on exact-law checks applies: a component that vanishes at the test
  point needs a nonzero witness.

**Failure scenario.** A refactor computes the walk score or the bracket from `model.design`. Every
test passes, and a user with `MSM(weights=..., weights_kind="known")` gets the projection of an
unweighted score equation: a different estimand, silently. On the probe law the two truths differ
by 0.068 on the logit scale.

**Remediation.** Add a witness with $h(c, V)$ varying in $V$ and in the cell. The probe used
$1 + 2W + 0.5a + 0.3t$. Extend `_exact_beta` to take $h$ in both the score and the Jacobian.

- A wrong learner gives the exact $\hat\beta$ (probe: 1.0e-12).
- Saturated hazards give the exact EIF (probe: 5.1e-12).
- A control asserts that the $h$ truth differs from the $h=1$ truth by more than 1e-3.
- Optionally, a mutation monkeypatches `RegimenMSM.weighted_design` to return `design` and must miss.

### 4. Minor: plausible regressions with no test (competing-cause curves, stochastic regimens, clusters)

**Evidence.**

- `test_each_competing_cause_gets_its_own_exact_projection` (test line 175) checks betas only. `j` selects
  the residual in `terms[combination.regimen, j, combination.horizon]` (hazard.py:2524), and the betas do
  not read that line. So a cause-index slip there (for example a fixed `0`) passes every test and
  gives cause 2 the curve of cause 1. Probe: the curves are correct today (2e-12).
- No test uses a stochastic or rule regimen with `msm=`, although $q_r$ mixtures go through
  `plug_ins` and `direction`. Probe: exact to 7e-12.
- The doc's "settings" row claims clusters apply (longitudinal-tmle.md:1178). No test fits with `id=`.

**Failure scenario.** A cause-index or mixture regression passes the suite.

**Remediation.** Three cheap additions on the existing laws:

1. Assert each competing cause's curve against `_exact_eif(COMPETING, model, code)` at saturated
   hazards.
2. Fit one `Stochastic` regimen with an exact-$\hat\beta$ check (reuse `POLICY` from
   `test_hazard_survival_law`).
3. Make one clustered fit that asserts the standard errors are the cluster-summed IC variance.

### 5. Minor: the metric's justification is mis-attributed

**Evidence.** Two places attribute "Any fixed positive definite metric leaves the solutions
unchanged" to Rytgaard and van der Laan (2024), Remark 2:

- longitudinal-tmle.md:1176
- `_full_metric`'s docstring (hazard.py:1938-1946)

`docs/references.md:1707-1708` records what Remark 2 says: it fixes the diagonal
$\hat\sigma^2 = P_n D^2$ at the initial estimator. It says nothing about a full matrix.

**Failure scenario.** A statistician reads a source claim that the source does not make. The
CLAUDE.md rule "give evidence for each material claim" is not met.

**Remediation.**

1. State the argument directly: $\gamma \propto M^{-1}s$ with $M \succ 0$ is stationary only at
   $s = 0$; the loss decreases to first order along it; and the stop reads the metric-free relative
   score.
2. Cite Remark 2 only for fixing the metric at the initial fit.
3. Mention that the final estimate moves by $O(\mathrm{tol})$ with the metric. The test shows under
   1e-8.
4. Record the departure from plan 2.2 in `progress.md`.

### 6. Minor: the roadmap says "shipped" while the part's row and acceptance stay open

**Evidence.**

- `docs/roadmap.md:817-818` says "Part (d) is shipped". The table at line 826 still lists (d) under
  "what to add".
- The acceptance list still requires "a registered study for each part". No `hazard-msm` study exists,
  and the page itself says the rows are `experimental` (longitudinal-tmle.md:1192).
- Plan 3.1's support rows and section 6's `survival.md`, `evidence.md` and `index.md` items are not
  done. That may be intended for the study step.

**Failure scenario.** A reader takes (d) as delivered to the roadmap's acceptance bar.

**Remediation.** Say "Part (d) is built; its registered study is pending (experimental)", and mark
the (d) row in the same terms. Drop the row only when `hazard-msm` registers.

### 7. Minor: an unreachable bounded path in `target_hazard_msm`

**Evidence.**

- `target_hazard_msm` takes `node_bounds` and calls `_bounded_records` (hazard.py:2427, 2510-2512).
- `_run_hazard_projections` always passes `node_scale` (estimator.py:3716), which is `None` because
  R-i3 refuses `node_bounds=` with `msm=` (estimator.py:7256).
- The bounded form of the coefficient walk was never derived or tested. It also reads
  `reports[horizons[0]]` for every cell, which is right only because the walk is shared.
- Likewise, the `separable` early return of `_run_hazard_projections` (estimator.py:3698-3702)
  discards `msm` silently. It is unreachable only because `_refuse_separable` refuses the
  composition first.

**Failure scenario.** A later change relaxes R-i3, for example X78. The bounded MSM walk then runs
with no theory or witness behind it.

**Remediation.**

1. Remove the `node_bounds` parameter from `target_hazard_msm`, or assert `node_bounds is None` with
   a comment naming R-i3.
2. In `_run_hazard_projections`, assert `msm is None` on the separable branch.

### 8. Nit: the walk record does not hold the metric it walked under

**Evidence.**

- `HazardFit.sigma`'s docstring says the working-model metric is "the full covariance of its targets'
  curves, whose diagonal this is" (hazard.py:719-721).
- The diagonal actually used is `sigma + SIGMA_FLOOR` (hazard.py:1953-1955).
- The off-diagonal entries are not recorded at all, so `norm_trace` cannot be recomputed from the
  record.
- `_full_metric` also floors twice: it replaces the diagonal by `sigma` and then adds a ridge.

**Remediation.** Store the metric in the record, for example as an optional `metric` field, or
reword the docstring. Use one floor.

### 9. Nit: stale or awkward texts

**Evidence.**

- `longitudinal-tmle.md:1376` still reads "each refusal H1 to H11". H13 and H14 exist, and plan
  section 6 names this line.
- H5's alternative tells a user who already set `survival_model='hazard', targeting='one_step'` to
  use those settings. Only "isotonic=False" helps that user.

**Remediation.**

1. Update line 1376 to "H1 to H14".
2. Optionally lead the H5 alternative with "Set isotonic=False".

### 10. Nit: one 8.3 s fast-tier test

**Evidence.**

- `test_the_full_metric_changes_the_path_and_not_the_solution` takes 8.26 s: the diagonal walk runs
  thousands of steps.
- The rest of `test_hazard_msm.py` runs in about 1 s per test.

**Remediation.** Keep the assertion and make it cheaper. Run the diagonal walk with
`max_steps = 10 * full.n_iter` through the monkeypatched walk. Assert that it is not converged
there, and that the full metric converged. This keeps the "path, not solution" point, and the
same-solution check can stay at a looser cap or move to one cheaper law.
