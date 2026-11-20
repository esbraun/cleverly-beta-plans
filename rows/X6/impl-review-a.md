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

## Review 3 (2026-11-18): merge, memory, DataError, registration

Scope: `x6-part-a` at `4b071f81` against `origin/main` (merge base `5d34744c`, which is the
current `origin/main`): the merge `d1ae0ede`, `21279bcc`, `4736c5a3`, `0cb80a56`, `99b76e2e`,
`3cf2ce23` and `4b071f81`. The study's big CSVs were read only for a sample check. Targeted runs:
`test_continuous_survival{,_memory,_variance,_variance_design,_functionals}.py` (140 passed),
`test_boundary_node_variance.py`, `test_policy_variance.py`, `test_sparse_influence.py`,
`test_refusal_codes.py`, `test_point_only_scenarios.py`, `test_study_provenance.py` (426 passed),
`test_method_evidence.py -k continuous-survival-variance` (46 passed, 14 skipped),
`test_documentation_prose.py` (25 passed), `ruff check` and `ruff format --check` on src and
tests/studies (clean), and mypy on `inference/{influence,switched,results,multiplier}.py` and
`survival/` (clean). `nox -s docs` was not run.

**Verdict: approve with fixes.** The merge drops nothing from either side. The memory model bounds
every path the engine takes. Raising `DataError` is the right class. The measured constants match
`floors.csv`. Two items block the merge. The first (B1) is an open merge condition already
written down. The second (B2) is a support label that claims a study measured something it did
not.

### What checks out

- **Merge, `influence.py`.** `variance_source` (`:1209-1223`) reads node, then policy, then
  switched. `make_estimate` (`:2144-2190`) refuses a switched rule that comes without a
  predictable variance (`SWITCHED_REFUSAL`). It takes the switched branch before node and policy,
  and main's node branch (centred only) and policy branch are kept verbatim. Main's
  `VarianceSource` import from `policy` is replaced by a local union that covers all four sources.
  The fix for review 1's finding 3 is in: `small_sample_df` is centred for `"switched"`. The
  `to_dict` and docstrings carry both rules.
- **Merge, `engine.py`.** `_target` returns `(estimates, record, covariance)`. Both of main's
  callers in `diagnostics.py:476,487` unpack three values. `fit_data` passes `predictable=covariance`
  beside main's `estimator=` and `data=`. The constructor keeps `variance=` and
  `max_memory_bytes=`, and the memory preflight gets `switched=self.variance == "switched"`.
  `MEASURED_DEFAULTS` holds `variance`, so the truncation curve's `settings` and `copy.copy`
  refits carry it. `_reproduces` compares psi and `plugin_std_error`, and a replay reproduces both
  bit for bit.
- **Merge, `result.py`.** `predictable` sits before main's `estimator`, `data` and `_assessments`.
  The only constructor is the keyword call at `engine.py:667`. Main's `restricted_level` helper is
  removed, and nothing else calls it. Its behaviour, bounds `(0, tau)` with `range_interval=True`,
  is preserved in `build_estimates`' `level`.
- **Dense ratio (`21279bcc`), bit-identical by construction.** Where the product is at or above
  the floor, `min(product/floor, 1)` is exactly 1.0. Below the floor it is the same quotient the
  sparse form stored. `rho * 1.0` is `rho`. The `del` added to `evaluate` only frees memory.
- **Memory model (`_memory.py`).** I traced `predictable_covariance`'s block peak. During
  `conditional_risk` it holds the `(J, JQ, b, M)` clever covariates, about 3Q·c for `_after`, and a
  few c. During `_multinomial_moment` it holds three JQ·c arrays, about 3c, and two `(n, P)`
  plug-ins. That fits within the predicted `8c(J²Q + 3JQ + 4) + 3·influence` for every J ≥ 1, and
  the block size uses the same `_PV_BLOCK_CELLS` formula as `_martingale_block`.
  - The ratio is counted in the `weights`, `walk` and `off_grid` phases, and in `predictable`
    (which runs after `_off_grid_share`). It is left out of `band`, since `floored` is deleted
    before `build_estimates` returns.
  - Cross-fitting off is covered (`fold_size = n`), and so are restricted horizons (`rows = Q`
    includes them). The truncation curve is covered too: `held` plus the per-floor ratio, and its
    test runs the switched default.
  - Contrasts, ratios and `rmst`/`rmtl` reversals use only `(P, P)` arrays after the fit.
  - The fixtures include cross-fitting off, a restricted mean, three causes, the factual tilt and
    an influence-curve fit. Each phase stays under its own prediction, `predictable` included, and
    the ratio has a mutation control.
- **`DataError` (`0cb80a56`): the right class.** `CapabilityError` is "a request the package
  refuses for a reason other than the data alone", and `DataError` is "the supplied data violates
  an assumption" (`exceptions.py:144-164`). Both guards read the draw: an arm's first event of a
  cause, and an arm's follow-up. The longitudinal precedent raises `DataError` for the same
  condition (`longitudinal/data.py:1642`, "has no event at or before the last grid time").
  `validation/_failures.py` lists `CapabilityError` as FATAL and `DataError` as RECORDED, so a
  study now records such a draw as a lost replicate, as the declared run needed. The technical
  page's refusal table says which rows raise which (`continuous-time-survival.md:363-379`). No
  user-guide page or `scope-and-refusals.md` table lists these two rows under another class.
  `refute`'s subset path catches `CleverlyError`, so it is unaffected.
- **Constants (`99b76e2e`).** I recomputed `floor_values` from `floors.csv`:
  - `r_prim` = 0.24582894675266365, the rung of `v2_heavy_weights/cif[treated, cause2 @ 2.32]`.
    The red V2 rows sit just above it, at 0.24616, 0.28902 and 0.31828.
  - The share floor stays 0.40 (8 of 30 first-quartile rows fail), so `r_cal` is None.
  - `measured_n` = 500, because all 12 V3 primary rows pass.

  `test_the_floor_constants_are_pending_until_the_run` ties all three to the artifact by exact
  equality. If V2 were left out, `r_prim` would be 0.3156. The declared readings
  (`regenerate.py`, "still feeds `r_prim`") include V2, so 0.2458 is the declared value and is the
  conservative one.
- **Evidence page, sample check.** It agrees with the committed CSVs:
  - The per-cell coverage, SE-ratio, largest standardized bias and lost-fit table
    (`performance-tests.csv`, `summary.csv`: V3 5,988 fits, 12 lost).
  - The first-quartile switched and influence-curve pass counts: 5/3, 2/0, 4/2, 5/2 and 6/3,
    recomputed from `candidate-readings.csv` with the calibration rule.
  - V1 treated cause 2 at 0.921 / 0.947.
  - The ship-rule rows: S harm 0 and benefit 20; PV×1.15 4 harm rows, PV×1.3 16; never-switch
    and shrunk do not ship.
- **Witnesses.**
  - Switch: `test_the_engine_passes_each_curves_spread_to_the_floor` (`:366-404`) asserts both
    sides of 0.125. `test_the_switch_reads_the_relative_sd_threshold` moves the threshold.
  - τ, the n − 1 divisor and floor wiring (review 1's finding 1): `:526-590`, at τ = 1.5 with a
    binding floor of 0.3.
  - Each `DataError` guard has a test that raises and matches its message
    (`test_continuous_survival.py:644,751`, `test_continuous_survival_functionals.py:447,452`).
    Removing a guard fails it.
- **Earlier findings.** Review 1's findings 1 and 3 to 7 are resolved. Its finding 2 is now a
  written merge condition (B1). Review 2's findings 1 and 3 to 5 are resolved: the design test is
  green, the pilot text reads "does not lift this check", and the pin is rel 1e-4 / 1e-3. Its
  finding 2 is part of B1.

### Findings

**B1. blocking (open merge condition): the two continuous-time regenerations are not committed.**
`src/cleverly/survival/result.py:85` (`MEASURED_DEFAULTS["variance"] = "switched"`) and
`:291-295`. A default fit at n ≥ 1,000 reads "The registered continuous-time-survival study
measures this configuration", but that record still holds influence-curve rows and the removed
survival-floor failures. The functionals study is in the same state. `regenerate.py` of the
variance study states the condition. This is not a defect of the code; PR A merges only after
both records land (`continuous-time-survival` waits on Fix-17, per progress.md).

**B2. blocking: the size floor of 500 labels configurations that no study measured as
`supported`.** `result.py:41` (`MEASURED_N = 500`), `:261-265`, `:289-295`. V3 measured risks
and risk differences at n = 500 without restricted horizons. Three things follow.
- (a) `continuous_survival_support(scale="level", n=500, restricted=True, restricted_horizons=1,
  event_share=0.75, ...)` returns `supported` with evidence `('continuous-survival-functionals',)`.
  The same happens for the RMTL/RMST differences and for the risks of a functionals fit. That
  study ran only n = 1,000 (`continuous_survival_functionals.py:68`), and its `limits` text says
  "n = 1,000". I reproduced this.
- (b) A risk at n = 500 to 999 reads supported with evidence `('continuous-time-survival',)`
  alone, whose limits also say n = 1,000. The measurement at 500 is V3 of
  `continuous-survival-variance`, which the evidence tuple never names. This holds even though
  `MEASURED_REL_SD` from that study gates every risk and difference.
- (c) The refusal text says "the registered study gates n = 500" (`:263`). The registered study
  gates 1,000.

*Fix:* scope the 500 floor the way plan 5.1 scopes the `variance_rel_sd` floor (risks and risk
differences only, review 4 m9):
- A fit with restricted horizons keeps `n >= 1_000` (a separate `FUNCTIONALS_N`, or a
  `MEASURED_N` that depends on `functionals`).
- Add `VARIANCE_STUDY` to the evidence tuple of a supported risk or difference. At least add it
  when `n < 1_000`. Arguably add it always, since its floor applies to every one.
- Name the variance study in the n reason.
- Add one test of each branch, including an n = 500 restricted mean that reads experimental.

**S1. should-fix: `property_verdicts.read_property_table()` is compatibility code for one saved
artifact. Key it off the record's declaration instead.** `tests/studies/evidence/property_verdicts.py:1833-1856`,
callers `claims.py:135`, `red_cells.py:953`, `test_method_evidence.py:951,1004`. The shim
completes the verdict columns of any empty `properties.csv`. Its docstring says it exists because
one record wrote a short header, so readers adapt to an old-format artifact, which is what
CLAUDE.md forbids. It is also unbounded: a future record of any study that writes an empty table
with missing columns now passes the schema checks silently.
- `provenance-revisions.md` cannot legitimize the obvious alternative of fixing the file. It
  declares only `reference_sha256` differences. The `sha256` group "refuses every difference",
  and rewriting `properties.csv` together with its recorded hash is the "do not rewrite a recorded
  hash" case (method-benchmarking, "What makes a study stale").
- Don't regenerate the study only for this. An empty table carries no evidence, and the run took
  10 h.

*Fix:* readers return `property_verdicts.empty_property_table()` when `not
record.property_cells`, and never read that record's file. That is a schema rule about records
with no property cell, not about bytes. `test_paper_property_verdicts_are_recomputed_...` and
`..._row_passed_...` then skip such a record, as `test_method_evidence.py:3729` already does.
`summarize_properties` keeps writing the full header, so the record's next regeneration
(including one forced by Fix-17, if Fix-17 moves its Cox fits) writes the standard table, and the
shim's docstring goes.

**S2. should-fix: the floor is described as read from "every gated row", but reported V2 rows set
it.** `result.py:46-53` (docstring), `:257-259` (the reason users see: "the largest at which every
gated row of the continuous-survival-variance study passes"), and the method page's readings
table at `continuous-survival-variance.md:186`. V2 is reported, not gated, and its three red rows
are what cap `r_prim` (page `:202` says so correctly). *Fix:* "every primary row of its cells, the
reported heavy-weight cell included".

**N1. note: the switched branch of `make_estimate` silently ignores node, policy and gradient
arguments.** `inference/influence.py:2147-2155`. Main's node branch refuses a non-centred rule,
but the switched branch takes precedence and drops `node`/`node_gradient`/`policy`/`gradient`
without a word. Today only internal callers pass `predictable_variance`, so nothing reaches this.
A `ValueError` when any of them accompanies `predictable_variance` would make the function total.

**N2. note: `VarianceSource` is defined three times.** `policy.py:53`, `switched.py:56` and
`influence.py:164` (the union). It is correct now, but a fourth source must be added in two
places. `ParameterEstimate.variance_source` could reuse `policy.VarianceSource |
switched.VarianceSource`.

**N3. note: `refute`'s subset pre-check still raises `CapabilityError` for the same data
condition.** `validation/_continuous_survival_refute.py:168-205`. It is defensible there, because
it refuses the test's `subset_fraction`. It does not check the restricted horizons, so such a draw
now surfaces mid-test as a wrapped `DataError` rather than before the first refit. That predates
this PR.

**N4. note: the `predictable` phase has an upper-bound check but no tightness control.**
`tests/unit/test_continuous_survival_memory.py:233`. Dropping the J²Q term from the prediction
would still pass `peaks <= predicted` on the fixture if another phase binds. A one-line control
(`predicted["predictable"] - 8*c*J*J*Q < peaks["predictable"]`) would mirror the ratio control.
`peak_bytes(switched=True)` as the default over-predicts for any future caller that forgets the
flag, which is the safe direction.

**N5. note: some IC-era support text remains, pending B1.** `result.py:271-275` ("the in-sample
fit covered 0.855 to 0.950 at n = 1,000 (reported, not gated)") and the `CONTINUOUS_LIMITS` text.
V4 is now gated and passed under S, at 0.937 to 0.951. Update them with the
`continuous-time-survival` regeneration, along with the sentence on that page at
`continuous-time-survival.md:421`.

## Review 4 (2026-11-18): port onto the C2 block walk

Scope: `cd9366c3` (merge of main `1a17f11` with the port and memory model), `1ffa9025` (dense
reference and golden moved to part A's walk, overflow-bound witnesses), `879de7cd` (docs), at
`879de7cd` = `origin/claude/x6-functionals-regen`. Compared against both parents, `d2b949e5`
(part A before the port) and `1a17f11` (main with C2). Read-only on the code repo; scratch
worktrees of `d2b949e5` and `879de7cd` were used for refits and mutations and then removed.

### What checks out

- **Overflow bound (claim 1).** The derivation holds. At a dropped full-grid position `m` with
  next kept time `g`, the dense `conditional_risk` is `_after(W S(u^-) dΛ_j)[m] / S(m)`. Its
  reverse sum adds exact `0.0` at every dropped time, so it equals the inclusive reduced reverse
  sum from `g`. `S(m)` is the reduced `S` at `g - 1`, which is `_before(S)[g]`, or exactly 1
  before the first kept time. `Walker.reach` forms `(tail · before) · jumps` in the dense order,
  cumulates it in reverse, divides by `before[:, ends]` and sums causes from zero in the same
  order, so `H` is bitwise the dense value. Only `W_l` moves within a run. Taking the max over `l`
  and over the run's positions, then `max(0, ·)` and the largest dropped weight, is monotone under
  rounding. That bounds every dense increment, and a trailing run has `H = 0`. The risk branch
  (`gap_ends`, no trailing run, since `W = 0` there) and the restricted branch (`expand[mask] + 1`
  as the run's end, `np.maximum.at` for each run's peak W) both index correctly.
  - **Mutations** (scratch copy, `-k overflow_bound`):
    - W at the run's end (restricted): the inner-runs witness fails.
    - The trailing run dropped: the trailing witness fails.
    - The `/ before` dropped: all three fail.
    - Main's `(R − F W)/S`: the first witness compares it directly, and `old · margin < largest`
      holds on ≥ 3 pairs.
  - W at the run's *start* survives. See N4-1.
- **Engine (claim 2).** These are intact and match `d2b949e5`:
  - The `SURVIVAL_UNDERFLOW` check (`<`, 1e-250) is collected over chunks, and the combined-jump
    `DataError` is still raised first.
  - The arm/event and follow-up refusals are `DataError`.
  - `make_estimate`'s switched-branch refusal is in place (`influence.py:2140-2159`, file
    unchanged from `d2b949e5`), and so are `result.py`'s floors (only a docstring and the
    `AssessmentCache` from main differ).
  - `conditional_risk`, `_martingale_block`, `_multinomial_moment` and `predictable_covariance`
    are byte-identical to `d2b949e5`.

  C2's pieces are kept:
  - event-support grid, residency and replay, `ALLOCATOR_MARGIN`;
  - the overflow exact check, which now passes full-grid jumps to `_direction`;
  - off-grid vectors, and no budget-dependent output.

  `_TargetedJumps.add`'s chained `[:, :, lo:hi][..., kept] =` writes through the basic-slice view.
  `diagnostics.py` unpacks `_target`'s new 3-tuple, and `_target` has no other caller.
- **Equivalence (claim 3).** I refit at `d2b949e5` and at `879de7cd` with the public estimator
  (default `variance="switched"`). The risk fits:
  - J = 1, n = 1,000, cross-fitted;
  - J = 2, n = 1,500;
  - J = 2, n = 1,200, cross-fitted, factual tilt.

  In each, every ψ, variance, influence curve, the predictable matrix and the record are
  bit-identical. An RMST fit (J = 1, n = 1,000, cross-fitted, τ = 2) differs by at most 3.5e-15
  relative, and it is bit-identical with `CHUNK_CELLS = 2**40` (one block). `golden_records()`
  run against `d2b949e5`'s `src` reproduces all 8 fixtures of `_continuous_dense_golden.py`
  exactly.
- **Tests.** These all pass:
  - `tests/unit/test_continuous_survival*.py` with the refuter-calibration design test: 373 passed,
    170 s, `-n 8`;
  - `test_documentation_prose.py`;
  - mypy on `survival/`, `inference/switched.py` and `inference/influence.py`;
  - `ruff check` and `ruff format --check` on `src` and `tests`.
- **Claim 6.** The import fix (literal `1e-12`, explained as the floor at design time) and the
  study docstring are correct. No `SURVIVAL_FLOOR` reference remains. The study module's hash is
  ungated, and the study is still pending its runner, so nothing is regenerated.

### Findings

**B4-1. blocking (scope): the default fit loses C2's bounded memory, against C2 plan §7, with no
plan revision.**
- **Code.** `engine.py:1288, 1316` (`_TargetedJumps`, `dense_predictable`) and `_memory.py:224`.
- **The departure.** C2 plan §7 says that if X6 merges second, "PR A ports … the full-grid block
  pass" (2.6: martingale blocks regenerated per block in the final pass, the dense reach and
  `floored` arrays gone). The port instead collects `(2, J, n, M)` targeted jumps and rebuilds
  product, weight, floored ratio and curves for every unit at once. `variance="switched"` is the
  default and the only variance the facade uses.
- **Size.** `peak_bytes(n=100_000, causes=1, times=60_000, rows=2, kept=40_200, …)` predicts
  0.24 GiB with `switched=False` and 536.5 GiB with `switched=True` (phase `predictable`). At
  4,000 units it is 0.04 GiB against 0.99 GiB.
- **Failure scenario.** A `CausalStudy` continuous fit at 100k that main runs today is refused
  after this merges. C2's R2 to R4 runner cells (100k, 300k, 1m) no longer describe the default
  fit.
- **What is right already.** The docs (`879de7cd`) and the roadmap row state the deferral
  honestly.
- **Fix.** Either implement 2.6's block pass, or have the coordinator accept the deferral in a C2
  plan revision (rev 2.3, §7 and §11) and an X6 plan note, with S4-2 fixed either way. The code
  is correct; the condition is the registered design.

**S4-1. should-fix: the `predictable` prediction under-predicts for J ≥ 2 with Q ≥ 3, so "every
phase's prediction is an upper bound" fails.**
- **Code.** `_memory.py:235`
  (`blocked = F8 * b * M * (J*J*Q + 3*J*Q + 4) + …`).
- **Measured** with `tracemalloc` through the test module's `_measure` (`CHUNK_CELLS = 2**17`,
  N = 2,000):

  | fixture | peak | predicted | short by |
  | --- | ---: | ---: | ---: |
  | three causes, `restricted_horizons=(2.0,)`, cross-fitted, no block kept | 605,143,267 | 603,967,976 | 0.19% |
  | two causes, `restricted_horizons=(1.5, 2.0)`, factual, every block kept | 483,388,898 | 478,443,008 | 1.0% |

  `predictable_covariance` alone peaks (Q − 2) `· 8bM` above the `blocked` term: 1.03 `· 8bM` at
  J = 3, Q = 3 and 2.02 `· 8bM` at J = 2, Q = 4.
- **Cause, confirmed.** In `_martingale_block` (`_targeting.py:670`) the last cause's `shared`,
  `(Q, b, M)`, stays alive through `_multinomial_moment`. A `del shared` before that call lowers
  the peak by exactly Q `· 8bM` in both cases. The model's constant 4 equals Q + 2 only at Q = 2,
  which is every committed fixture, so the tests cannot see it.
- **Size of the error.** Small n is the worst case: when `b = n` the miss is `8 Q n M`, about 7%
  of the phase at J = 2, Q = 4.
- **Fix.** Count it, `(J*J*Q + 3*J*Q + Q + 2)`, or add `del shared`; the second changes memory
  only, no bits. Add a memory fixture with J = 2 and a restricted horizon. The technical
  reference's sentence at `continuous-time-survival.md:401` then holds.

**S4-2. should-fix: the memory refusal is false when the `predictable` phase binds, and it does
not name the way out.**
- **Code.** `_memory.py:429-441`.
- **The text.** It says "That is the least the fit needs: it walks over blocks of units … so what
  remains grows with n times the number of targets". Under the switched variance the binding
  phase grows as `n M`, and `variance="influence_curve"` needs roughly 1/2000 of it at 100k. The
  alternative offers only `max_memory_bytes=`.
- **The facade.** `study.py:7027` spells the engine call without `variance`, so a user who
  copies it gets the same refusal.
- **Fix.** When `estimate.phase == "predictable"`, say that this phase holds every unit at every
  grid time, and name `variance="influence_curve"` and its prediction. One test of the message
  would pin it.

**N4-1. note: the restricted witness does not separate "max of W over the run" from "W at the
run's start".**
- **Code.** `test_continuous_survival_blocks.py:844` (`v = np.ones(...)`).
- **Why it passes.** With `v ≥ 0` and nonnegative weights, `W` does not increase, so its value at
  the start is the max and that mutation passes. With mixed signs `W` can increase within a run:
  for two restricted rows τ1 < τ2 and `v = (+1, −1)`, `W(u) = −(τ2 − max(u, τ1))` on
  `(τ1, τ2]`. Start-of-run would then under-bound.
- **Fix.** The code (`np.maximum.at`) is right. A second parametrization with mixed-sign `v`
  would pin both ends.

**N4-2. note (claim 4, flake risk): the predictable phase's ~0.2% headroom is acceptable.**
- **What the headroom is.** The ~0.9 MB is the `fixed` allowance, not slack in a term.
- **Precedent.** Main already runs the `final` phase at 0.14% on "three causes, half kept", and I
  measured 0.03% on a three-cause restricted fit.
- **Why it does not flake.** `tracemalloc` counts NumPy's own allocations, deterministically and
  independent of BLAS threads and platform. NumPy's temporary elision only lowers peaks.
- **What could break it.** A NumPy release that adds an `(n, M)` or `(Q, b, M)` temporary in
  `cumsum`, `concatenate` or a broadcast product would fail the upper bound. That is a real model
  change, which the test should catch.
- **After S4-1.** With S4-1's term the J ≥ 2 fixtures gain Q `· 8bM` (about 1%) of headroom, and
  the 1.10 tightness still holds.
- **Default.** `peak_bytes(switched=False)` by default is the unsafe direction for a future
  caller. Every current caller passes the engine's shape dict, so a required keyword would be
  safer.

**N4-3. note (claim 5): the two tests moved to `variance="influence_curve"` are legitimate.**
- **The tests.**
  - "Peak grows with n": the switched pass is `n M` by design (B4-1).
  - Memory budget bitwise: under switched, the smallest budget is the dense pass's, which keeps
    every block, so the test would stop exercising replay.
- **Coverage kept.** Each still checks C2's walk property.
- **The gap.** No test now runs a switched fit whose walk replays blocks. The dense pass reads
  only the final targeted jumps, which the bitwise witnesses pin (`np.array_equal(fit.predictable,
  reference.predictable)`), so the gap is low risk. A switched fit at a large explicit budget
  with a patched `resident_blocks = 0` would close it.

**N4-4. note: the dense reference calls the package's `_targeting.predictable_covariance`.**
- **Code.** `_continuous_dense_reference.py:563`.
- **Effect.** The bitwise predictable check pins the block engine's inputs (targeted jumps, product,
  floored ratio, curves), not the kernel. The golden SEs from `d2b949e5` at `rtol=1e-10` anchor
  the kernel, which is adequate. A frozen copy, as the reference keeps for `_direction`, would
  make the reference self-contained.

### Verdict

The port is faithful:
- risk fits are bitwise equal to part A;
- restricted means differ only by block-size summation order;
- the rederived overflow bound is exact and witnessed;
- nothing from either parent was dropped.

Merge after B4-1 is settled, by the block pass or by a coordinator-accepted plan revision, and
after S4-1 and S4-2. Review 3's B1/B2 are untouched by the port and stay open as written.

## Review 5 (2026-11-18): bounded switched pass

Scope: the fixes to Review 4, `879de7cd..08d4b507` on `origin/claude/x6-functionals-regen`:
- `f8e7a875`, the predictable variation per buffer in the final pass;
- `05b6cfdf`, the memory refusal text;
- `0bbe6cf6`, the mixed-sign overflow witness;
- `08d4b507`, the docs.

I did not edit the code repo. Mutations ran in scratch worktrees of `08d4b507`, refits in one of
`879de7cd`, and both were removed afterwards. Environment: Python 3.13.14, NumPy 2.5.4,
`OMP_NUM_THREADS=1`.

### What checks out

- **Equivalence to the formula (check 1).**
  - **The martingale term matches in exact arithmetic and in bits.**
    `PredictableVariation.add` (`_targeting.py:722`) calls `_martingale_block` on a buffer of
    at most `predictable_rows(J, Q, M)` units, so each call runs one block of the old loop.
    `_Predictable.add` (`engine.py:1693`) cuts its buffers at `start + size` from 0, which is
    `range(0, n, block)`. `moments[a]` starts at zero and adds one block's moment per call in
    row order, the same sequence as the old `out += …`. `matrix()` then adds `moments[a] / n`
    exactly as before.
  - **The plug-ins match in exact arithmetic but not always in bits.** They are formed per
    buffer and centred once. Only the `(b, M) @ (M, Q)` product's summation order can change.
    For a risk the weight row picks one time exactly, so it is bitwise. For a restricted mean
    it can differ in the last bit.
  - **The inputs are built per unit.** `curves`, `_product` (a cumprod over time) and
    `_inverse` are row-wise, and `floored = min(1, product / floor)` uses the buffer's own
    product. The jumps come from `walker.state(k)` after the last accepted step, so they are the
    targeted jumps.
  - **Blocks arrive in order.** `run_walk` hands them in row order, each exactly once
    (`_chunked.py:672`).
  - **Boundaries are handled.** The `while at < hi` loop splits a walk block across buffers.
    The last partial buffer is flushed when `end == stop == n`, and `matrix()` asserts
    `added == n`. Cross-fitting reads `censoring_jumps(lo, hi)` per unit, and both arms are
    built in every buffer.
  - **Other callers are unchanged.** `predictable_covariance` builds one `PredictableVariation`
    and makes one `add` over all `n`, which is the old computation operation for operation.
- **Mutations (check 1).** Each ran against `tests/unit/test_continuous_survival{,_blocks,_variance,_memory}.py`.

  | mutation | caught by |
  | --- | --- |
  | initial instead of targeted jumps | 12 `…dense_walk_bit_for_bit` cases |
  | last partial buffer never flushed | the `added == n` assert, in many tests |
  | `reach=None`, floor ignored | `test_the_stored_variances_read_the_walks_matrix…` only, because the bitwise fixtures never bind the floor |
  | rest of a straddling block skipped | only by a crash: `ValueError` shape mismatch in the memory test "peak grows with n" |
  | straddling block's rows shifted by one | nothing: all 335 tests pass (S5-1) |

- **Refits against `879de7cd` (check 6).** Each fit used the public estimator with
  `CHUNK_CELLS = 2**17`, so walk blocks straddle buffers, and each spans several buffers.

  | fit | n | M | buffers | result |
  | --- | ---: | ---: | ---: | --- |
  | risk, J = 3, cross-fitted | 1,500 | 1,285 | 6 of 259 | `to_frame()`, `to_dict()` and the predictable matrix bit-identical |
  | risk, J = 2, factual tilt | 1,800 | 1,393 | 4 of 538 | the same |
  | RMST, J = 2, Q = 4 | 1,500 | 1,132 | 5 | `to_frame()` bit-identical; the predictable matrix differs by at most 4.5e-16 relative |

  This agrees with the implementer's report and the docs' explanation that the plug-in product
  runs per buffer.
- **Memory (check 2).**
  - **The prediction now stays bounded as n grows.** `peak_bytes(n=100_000, causes=1,
    times=60_000, rows=2, kept=40_200)` is 0.63 GiB under switched, against 536.5 GiB before.
    The `off_grid` phase binds. At 1m units it is 2.32 GiB against 1.90 GiB.
    `PeakEstimate.influence_curve` equals `peak_bytes(switched=False).bytes` on 9 shapes I
    checked.
  - **The `working` term holds per buffer.** I traced every `_Predictable._flush` with
    `tracemalloc` and compared its peak above the start with `_variation`'s `working`. I used
    J/Q of 1/2, 2/4, 3/3 and 2/2, the factual tilt, cross-fitting, and `_PV_BLOCK_CELLS` from
    2^17 to 2^21.
    - At large b the measured peak is 1.0007 to 1.003 times `working`.
    - The overshoot is a constant of 30 to 165 KB (the `tail` (Q, M), slices, the `Problem`).
      It does not grow with b and fits inside `FIXED = 1 MiB`. On small last buffers it shows
      as up to 1.14x.
    - So `working + FIXED` bounds every buffer I measured, and the comments' accounting
      (`48 bM` held beside the `J²Q + 3JQ + 2` moment) matches my own count.
  - **`peak_bytes(..., switched: bool)` is keyword-only with no default.** Every caller passes
    the engine's shape dict (`engine.py:839`).
  - **`resident_blocks` now subtracts the variation from the budget.** It reads
    `max(walk, off_grid)`, and `off_grid` now holds the variation, so the blocks it keeps and
    the buffer are counted together.
  - **The patched `_PV_BLOCK_CELLS` in "peak grows with n" is legitimate.** It mirrors the
    `CHUNK_CELLS` patch. The model and the engine read the same global at call time. The test
    asserts `predictable_rows < block < n` and that every window stays below its prediction. A
    buffer of every unit (`n M`) would still fail its 2.5x growth bound.
  - **S4-1 and the new fixtures.** S4-1's `del shared` and `del clever, rho` are in place
    (`_targeting.py:692-694`). The new fixtures, J = 2 with two restricted means and J = 3
    restricted cross-fitted, run 9 and 16 buffers at the default cell count and pass the
    per-window upper bound and the 1.10 tightness.
- **Refusal (check 3).**
  - When the variation binds, the refusal names "the final pass (the off-grid diagnostic and
    the switched variance's predictable variation)". It offers `variance="influence_curve"`
    with its own prediction only when that is lower (`_memory.py:493`).
  - `test_a_refusal_names_the_phase_and_the_lower_memory_variance` pins both, and that the
    influence-curve refusal names neither.
  - `CausalStudy`'s spelled call now includes `variance='switched'` (`study.py:7072-7074`). It
    is pinned in `test_a_study_refusal_spells…`. Adding `variance` to `settings` is safe,
    because `settings` is only spelled.
- **N4-1 (check 4).** I replaced `np.maximum.at` with W at each run's first dropped time
    (`np.unique(run, return_index=True)`). The new
    `test_the_restricted_overflow_bound_takes_a_run_s_largest_w_when_w_rises` fails, and the
    other three overflow witnesses pass.
- **Docs (check 5).**
  - The technical reference's `8 b M (J²Q + 3JQ + 8)` is `_variation`'s third term (48 bM +
    8 bM(J²Q + 3JQ + 2)), which dominates for every J, Q ≥ 1.
  - Its "at most about 0.4 GB with one cause and two targets" is 0.43e9 bytes at
    bM = 3e6.
  - Its "about 0.7 GB at n = 100,000" is 0.68 GB.
  - The explanation of the restricted-mean last bit is right, for the reason above.
  - The user guide's 0.7 / 0.4 / 0.3 GB split is consistent with these, and so is roadmap
    X106 (c).
- **Tests and tooling.**
  - `tests/unit/test_continuous_survival*.py`, the refuter-calibration continuous design test,
    `test_inference.py` and `test_sparse_influence.py` all pass: 551 passed, 233 s, `-n 8`.
  - `test_documentation_prose.py` passes.
  - `ruff check` and `ruff format --check` pass on `src` and `tests`.
  - mypy passes on `_memory.py`, `_targeting.py`, `engine.py` and `study.py`.

### Findings

**S5-1. should-fix: no value test runs the predictable variation over more than one buffer,
so a boundary bug passes the suite.**
- **Code.** `engine.py:1708-1722` (`_Predictable.add`'s split of a walk block across buffers).
- **The coverage gap.** Every fixture of `test_the_block_walk_equals_the_dense_walk_bit_for_bit`
  and of the budget test has `n ≤ predictable_rows`. I counted one buffer in each of the 8:
  n = 600 to 800, M = 382 to 548. The only multi-buffer fits are in the memory tests, which
  check bytes, not values.
- **Concrete scenario.** Change line 1715 so that a block continuing past a buffer boundary
  reads its rows one unit early: `state.jumps[:, :, max(0, at - lo - 1) : max(0, at - lo - 1) +
  (end - at)]`. The first unit of each new buffer then repeats the previous unit's jumps, and
  one unit is lost. The predictable matrix, and every switched SE that reads it, is wrong. All
  335 tests of `tests/unit/test_continuous_survival*.py` pass.
- **Partial cover.** Skipping the rest of a straddling block is caught only by a shape crash in
  "peak grows with n".
- **Fix.** Add a bitwise check with `_PV_BLOCK_CELLS` patched so that b < n and b does not
  divide the walk's block. For example, patch it in `_patched` for the "blocks, none kept"
  regime, or add one parametrization. The dense reference's `predictable_covariance` reads the
  same patched constant, so its cuts match and `np.array_equal(fit.predictable,
  reference.predictable)` still holds. Assert that more than one buffer was flushed.

**N5-1. note: the floor in the predictable variation is pinned by one spy test only.**
- **Code.** `engine.py:1733-1735`.
- **The gap.** No bitwise fixture has a product below the floor, so `floored` is 1 everywhere
  and passing `reach=None` changes no bit there. Only
  `test_the_stored_variances_read_the_walks_matrix…` catches it. That is enough. A
  `frozen pair`-style fixture with a bound share above 0 in the bitwise test would make it
  redundant.

**N5-2. note: the refusal says "That is the least the fit needs" and then that
`variance="influence_curve"` needs less.**
- **Code.** `_memory.py:482-484` and `493-499`.
- **Why it is only a note.** Both statements are true: the first holds for the fit as
  configured, the second for another variance. A reader may still trip on "least" followed by
  "less". "the least this fit needs, with these settings" would remove the tension.

**N5-3. note: the fitted constants are robust here, with the same caveat as N4-2.**
- **What holds.** Per buffer the `working` term is within 0.3% of the traced peak at large b.
  The constant overshoot (≤ 165 KB) relies on `FIXED`.
- **What could break it.** The accounting assumes NumPy's temporary elision. Elision fires only
  above 256 KiB and with CPython's refcount semantics, for example `1.0 - np.clip(…)` in
  `_product` and `1.0 / np.maximum(…)` in `_inverse`. An interpreter or NumPy release where it
  does not fire adds about one `(2, b, M)` temporary (16 bM, about 4% of `working` at J = 1,
  Q = 2) to the weight path. That path is not the binding branch of the max (64 bM against
  8 bM(J²Q + 3JQ + 8) ≥ 96 bM), so the binding term is unaffected.
- **Consequence.** The memory tests would catch a real regression in the moment path and would
  not flake on rounding.

**Review 4 status.**
- **B4-1 is resolved in code.** The default fit no longer grows as `n M`, which restores C2's
  bound: 0.63 GiB at 100k against main's 0.24 GiB, the difference being a working term that
  does not grow with n.
- **S4-1 is resolved** (`del shared` plus the J = 2/3 restricted fixtures).
- **S4-2 is resolved.**
- **N4-1 is resolved.** The witness catches the run-start mutation.
- **N4-2 is resolved.** `switched` is now required.
- **N4-3 is resolved.** The budget test is back on the default variance and asserts
  `replayed > 0` with an equal predictable matrix.

### Verdict

Merge after S5-1's multi-buffer bitwise check is added. The implementation itself is correct:
- it is equal to the formula and to `879de7cd`, bitwise on risks, in my refits and by
  inspection;
- the memory model bounds every buffer I traced;
- the refusal and docs are accurate.

Review 3's B1/B2 stay open as written.
