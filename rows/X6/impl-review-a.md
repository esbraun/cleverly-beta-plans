# X6 PR A (a1, switched variance S): implementation review

Reviewed: `x6-part-a` at `d5bd2ccb`, the 9 commits on `99c20c7f`, against plan rev 5 ("if S"
path, 2.1.3 to 2.1.5, 3.1, 4.1, 7.3). Targeted runs only: `tests/unit/test_continuous_survival_variance.py`
(17 passed, 12 s), `test_continuous_survival.py`, `test_continuous_survival_functionals.py`,
`test_continuous_survival_variance_design.py` (91 passed, 1 skipped "study has not run"),
`test_documentation_prose.py` (25 passed), `test_study_provenance.py` with
`test_documentation_api.py` (429 passed). `test_method_evidence.py` did not finish inside a 15-minute
timeout and was not read; `nox -s docs` was not run. Mutations were run on a scratch copy of the tree
(`PYTHONPATH` override), never on the worktree.

**Verdict: approve with fixes.** The PV formula, the n − 1 divisor, the switch and its placement on
each functional's own curve, the refusals and the band are correct. The fixes are one test gap
where a scaling vanishes at the test fits (finding 1), one support-label statement that is false
until the regeneration lands (finding 2), and minor items.

## What checks out

- `predictable_covariance` (`src/cleverly/survival/_targeting.py:595-651`) is the plan's
  $\hat\Sigma_{pv}$. The clever covariate (`:575-585`) is $1\{l=j\}W - \{\sum_{m'\ge m}\omega F_j -
  W F_j\}/S(u_m)$, the same as `_direction` and `evaluate` (all three divide by $S(u_m)$, so the
  identity holds exactly). $\rho = S(u^-)\,w\,\min(1,\pi S_c/g_{\min})$ equals $S(u^-)\pi S_c w^2$
  whether or not the floor binds. `_multinomial_moment` is $\sum_l c_pc_q d\Lambda_l - (\sum_l c_p
  d\Lambda_l)(\sum_l c_q d\Lambda_l)$. Every unit enters both arms' blocks, as $E[M_a^2\mid L]$
  requires. Cross-arm martingale blocks are zero. The plug-in block is the full covariance, shared
  across arms.
- Divisor: `predictable_covariance` returns $\sum/n$; `build_estimates` divides by $n-1$
  (`result.py:497`), so the matrix is $\sum/\{n(n-1)\}$, the scale of `influence_variance`
  (`np.var(ddof=1)/n`). Restricted rows are rescaled by $\tau$ on both sides (`result.py:478-483`,
  since the walk targets RMTL/$\tau$).
- Gradients: RD $e_1-e_0$, log-RR $e_1/\psi_1-e_0/\psi_0$, RMST $-\sum_j e_{\mathrm{RMTL}_j}$, RMST
  difference correct. Each stored estimate reads `variance_rel_sd` on its own curve (log curve for
  the RR), in `build` and again in `make_estimate`.
- `_derive` (`result.py:981-1022`): `smooth_contrast` and `ratio_contrast` are linear in the input
  curves at fixed values (central differences and `log_ratio_influence` read only the values), so
  running them on the gradient rows gives the derived gradient $h$ exactly; the transform slope and
  the ratio's $1/\text{value}$ carry through. The switch is read on the derived curve. `rmtl`/`rmst`
  `versus=` reversal keeps both variances, and the negated curve has the same relative SD.
- Refusals: `covariance_rule()` (`inference/results.py:126-128`) raises `CapabilityError` with
  `API_REDIRECTION` for any switched selection, which covers `smooth_contrast`, `ratio_contrast`
  and `estimate_covariance`. The text names `ContinuousSurvivalResult.contrast`/`.ratio` and
  `variance="influence_curve"`. Nothing returns an IC variance for a contrast of S estimates.
- Band (`multiplier.py:936-950`): the max-t statistic standardizes each curve by its IC SE, so the
  critical value is the IC band's; half-widths take the reported SE (≥ IC), so each band contains
  the IC band (on the logit scale too, by the same slope) and coverage is at least the IC band's.
  As $r \to 0$ the band is the IC band. Valid, and stated in the engine docstring, the
  `_critical_std_error` docstring and the technical page. T-a7 checks equal critical values and the
  1.2 width ratio. A mutation that standardizes by the reported SE gives ratio 1 and fails it.
- T-a1/T-a12 (exact to 1e-10 with the off-diagonal and cross-arm witnesses), T-a2, T-a3, T-a5, T-a4
  (the floor binds on 40% of cells; reading $w$ in place of $\pi S_c w^2$ fails), T-a10 (both
  mutations), T-a13 (IC-only mutation fails) and T-a14 are real tests, not tautologies.
- Shared-test edits (7.3; both in `tests/unit/test_continuous_survival_functionals.py`):
  - `:510-519` (nonlinear contrast): **confirmed.** Needed, because the default SE can now exceed
    the curve's. The delta-method claim it tests (the curve's SE equals the finite-difference
    curve's) is kept exactly on `switched.influence_variance`. The half-width check moves to the
    reported SE, which is what the interval uses.
  - `:625-630` (restricted mean in time units): **confirmed.** Needed for the same reason. The
    time-unit claim is kept on the IC variance. Its third assertion (`std_error ==
    sqrt(switched.variance)`) is tautological but harmless. The time-unit claim for the PV part has
    no check anywhere (finding 1).
- `summary()` note `continuous_switched_variance` names exactly the PV-sourced estimates (tested).
  `to_dict()` row adds `variance_source`, both SEs and `variance_rel_sd`. The result `to_dict()`
  adds `settings.variance` and `predictable_covariance`. `to_frame()` inherits the columns.
  Numpydoc: frozen-dataclass fields under Parameters, properties under Attributes with no
  description, `name : type` throughout.

## Findings

1. **major: the τ rescaling, the n − 1 divisor and the engine's floor wiring have no witness.**
   `src/cleverly/survival/result.py:482` and `:497`, `src/cleverly/survival/engine.py:649-653,725`.
   Each fit in `test_continuous_survival_variance.py` uses `restricted_horizons=(1.0,)`, so the τ
   factor is 1 and vanishes, and every derived check compares two reads of the same matrix. On a
   scratch copy each mutation survives all 108 continuous-survival tests (variance, functionals,
   base, design): (a) `unit[...] = 1.0` in place of `float(tau)`, so RMTL/RMST PV is off by $\tau^2$;
   (b) `/ n` in place of `/ (n - 1)`; (c) `predictable_covariance(..., None)` in place of `floored`.
   *Fix:* one fit test with τ ≠ 1 (e.g. `restricted_horizons=(2.5,)`) that rebuilds the `Problem`
   (or captures it with a spy on `predictable_covariance`) and asserts, for a risk, an RD, an RMTL
   and an RMST, `estimate.switched.predictable_variance == g @ pv @ g * scale / (n - 1)`, where
   `scale` is $\tau^2$ on RMTL entries. Add the floor wiring with `g_bounds` set high enough that
   the floor binds (assert `record.bounded_share > 0`), comparing against `reach = min(1, product /
   floor)`. Mutations (a) to (c) must each fail it.

2. **major: the support text is false on the branch until the regeneration lands.**
   `src/cleverly/survival/result.py:87` (`MEASURED_DEFAULTS["variance"] = "switched"`) with the
   reason at `:235-240`. Today a `variance="influence_curve"` fit reads experimental with "The fit
   sets variance away from the default, and the registered study measures the defaults only", and a
   default fit reads supported with "The registered continuous-time-survival study measures this
   configuration". The registered rows were written under the IC (the technical page says so), so
   both statements are wrong until 5.2's regeneration commits. Plan 3.1 and 5.1 make the default
   conditional on the ship rule ("a failed ship rule keeps the IC"). *Fix:* make it an explicit
   merge condition in the PR description that PR A does not merge before the
   `continuous-survival-variance` readings pass the ship rule and the regenerated
   `continuous-time-survival` rows are committed. If it must merge earlier, keep `variance=` default
   and `MEASURED_DEFAULTS` at `"influence_curve"` until then, so the label matches what was measured.
   T-a8's last assertion (`"variance" in e.support.reason` for every IC estimate) pins the current
   text and should then check the exact reason.

3. **minor: `small_sample_df` is uncentred for switched estimates.** `src/cleverly/inference/influence.py:1165`
   passes `centered=self.covariance_rule == "centered"`, so a `"switched"` estimate gets the
   second-moment Satterthwaite df, although its IC variance is the centred one. No continuous-time
   path reads it today, but `effective_df` and to_dict consumers do. *Fix:* `centered=self.covariance_rule
   in ("centered", "switched")`.

4. **minor: the technical page overstates the tests.** `docs/technical-reference/continuous-time-survival.md:129-130`
   says the identity is checked "to $10^{-14}$" (the test's tolerance is `EXACT = 1e-10`), and lists
   mutation controls for "the cross-arm block" and "the cross-cause entries". The tests drop one
   arm's martingale block (T-a5) and zero the whole off-diagonal (T-a12); no test targets the
   cross-cause entries alone. `evidence.md` repeats "the cross-cause entries". *Fix:* "to
   $10^{-10}$", "one arm's martingale block", "the off-diagonal entries".

5. **minor: copy paths through `make_estimate` fail with an internal message on a switched input.**
   `transform_estimate` (`inference/results.py:390-402`) and similar copies pass
   `covariance_rule=estimate.covariance_rule` without `predictable_variance`, so a switched estimate
   raises `ValueError: a predictable variance needs covariance_rule='switched'...`. It refuses rather
   than approximating, but the message does not say what to do. *Fix:* route the switched rule in
   `transform_estimate` to the same `SWITCHED_REFUSAL`, or carry `estimate.switched.predictable_variance`
   times the slope squared.

6. **minor: `contrast()` and `ratio()` docstrings do not say the variance is switched.**
   `src/cleverly/survival/result.py:922-958, 1028-1060` still describe the IC delta method only.
   *Fix:* one sentence each: under `variance="switched"` the variance is $h^\top\hat\Sigma_{pv}h$
   raised as for a stored estimate, with the switch read on the derived curve.

7. **minor: the floored-weight array outlives the walk.** `src/cleverly/survival/engine.py:649-653`
   builds `floored` (2, n, M) before the walk and frees it only after `predictable_covariance`,
   against the function's own rule that no (2, n, M) array outlives its use (~200 MB at n = 4,000
   where the floor binds). *Fix:* `weight` alone cannot give it back (it is `1/floor` wherever
   the floor binds), so either keep `p1` and the censoring jumps and rebuild `product` after the
   walk, or store `floored` only on the binding cells (sparse indices). At minimum, record the cost
   in the comment.

## Review 2 (stable conditional risk, pilot failure check, opt-in exemption)

Scope: `9512940b..21b22f89` (faf52d5b, 7508b840, 8cf3de46, bc630ef4, 8abe30d4; the 0a1e753f merge
only for its effect on tests). Ran the 368 tests of `test_continuous_survival*.py`,
`test_point_only_scenarios.py`, `test_study_provenance.py` and the prose tests.

**Algebra (item 1): correct.** `curves` gives $S(u_m)$ just after $u_m$ and $F_j$ increments
$S(u_{s-1})d\Lambda_j(u_s)$, so $\sum_{m\ge k}\omega_m\{F_j(u_m)-F_j(u_k)\}=\sum_{s>k}W(u_s)S(u_{s-1})d\Lambda_j(u_s)$
by the swap; `_after` is the strict reverse sum. I rederived the score independently: per $m$,
$\sum_{k\le m}[e_k-(F_m-F_k)r_k]=\sum_{s\le m}[e_s-x_sR(u_s^-)]$, which is exactly
`weighted[j] - before*dlam*ratio_before` cumulated (`_targeting.py:267-282`); mask and arm
handling unchanged. `_direction` receives `current`, the jumps `evaluation` was computed at, on
every walk step (`:502`); `_martingale_block` gets the targeted `dlam` with its evaluation. Point
and restricted rows share the path (weights are just rows of $\omega$; combined walk weights may be
negative, which the linear form handles). Every $1/S(u_k)$ is paired with $S(u_{s-1})\le S(u_k)$ in
both places; `ratio` itself is at most $O(w/10^{-250})$, no overflow. The 1e-250 guard leaves ~58
decades for $S\,d\Lambda\,W$ before subnormals; message accurate (`engine.py:658-665`).

**Tests (item 2): genuine.** I restored the old `evaluate`, the old `_direction`, and separately
replaced $S(u_{s-1})$ by $S(u_s)$ in `conditional_risk`: each fails
`test_the_score_and_direction_hold_where_the_survival_is_tiny` (the index slip also fails the
exact-rational test). Restoring the old `_martingale_block` moves the PV by 8e-17 on the steep
problem, because $\rho=S(u^-)w$ suppresses the old error; no witness is possible or needed there.

**Results (item 3): unchanged.** Refit V1 r3, r1509 and V4 r3, r1501: max differences 4e-16
(estimate), 5e-17 (SE), 2e-15 (`variance_rel_sd`). Refused V1 r214, r276, V4 r585, V3 r44, r72,
r250 now fit with finite SEs and errors at most 0.08. `WALK_SURVIVAL_FLOOR` now only stops the walk
creating near-zero survival the initial fit lacked, and $\min(10^{-8},\min S_0)\ge10^{-250}$ keeps
every accepted step inside the guard. Fine.

**Pilot check and opt-in (item 4).** Jeffreys beta-binomial, `failures.allowed`,
`GATED_CELLS` only, `at_law` on both counts: correct (V1 11/2,000 gives 0.025). I agree a
diagnosis should not lift it: the bound fails the record whatever is written. The opt-in default is
`True`; the two other records with reported scenarios keep gating and the new test pins that; no
provenance effect (the study has not run).

### Findings

1. **major: the fast suite is red at head.** `test_continuous_survival_variance_design.py:330`
   (`test_a_declared_run_waits_for_the_pilot`) fails: after the 0a1e753f extension the pilot
   now owes four "stays below 0.90 on the extended pilot; commit its diagnosis" refusals (V1 one row,
   V4 three). Commit `pilot-diagnosis.md`, or make the test accept the owed diagnoses, before handoff.
2. **major: two registered studies are moved and not accounted for.** The committed
   `tests/canonical/continuous_survival/failures.csv` (14, plus 25 property) and
   `continuous_survival_functionals/failures.csv` (19, plus 6 property) are all the removed
   "survival reaches zero" `DataError`, which the new code fits. The grid rows
   (`validation-grid.md:130-131`, "14 fits failed", "20 fits failed") and those studies'
   replicate sets now describe code that no longer exists. Name both in the PR's regeneration plan
   (the X6 plan's 5.2 covers `continuous-time-survival` only) or regenerate.
3. **minor: the refusal text is stale and points to the wrong remedy.**
   `continuous_survival_variance_pilot.py:292-297` asserts the failures "come from DataError where the
   initial hazard fit's survival reaches zero", a cause it does not check and that the fix removed,
   and says the diagnosis "must diagnose it", which does not lift the check. Say "N fits raised
   (classes ...); find and fix the cause and re-run the cell's pilot; a diagnosis does not lift this
   check". The committed pilot rows also still carry the pre-fix `DataError`s; re-fit the 31 refused
   draws so the gate and the roadmap's "fit since" claim (`roadmap.md:794`) read committed rows.
4. **minor: the recorded-values pin is tighter than library rounding.**
   `test_continuous_survival_functionals.py:297-311` holds psi to rel 1e-7 on a fit whose propensity
   is sklearn `LogisticRegression` at default `tol=1e-4`; a solver change can move it past that. A
   restored old formula or wrong sign moves these values by far more than 1e-4 only where survival is
   tiny, which this fit never reaches, so the pin guards refactors, not the fix. Loosen to rel 1e-4
   (SE 1e-3), or replace it by an inline comparison against the cancelling formula on a fit-scale
   `Problem`.
5. **minor: the method-evidence page still reads V3's 12/1,000 `DataError`s as current**
   (`continuous-survival-variance.md:66-70`). Add that those draws now fit.

Docs otherwise match code: the technical page's guard and floor text, the V3/size-floor wording,
the heavy-weight wording; no refusal table under `docs/` lists the old message. Shared-test edits
(`test_point_only_scenarios.py` helper and opt-in test, the `measured_n` assertion) are needed and
do not loosen anything.

**Verdict: approve with fixes** (1 and 2 before merge; 3 to 5 cheap).
