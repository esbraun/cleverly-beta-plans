# X6 part (c) implementation review

Reviewer: adversarial statistical and code review, 2026-11-13. Code read at `x6-part-c` head
`9392cfea` (pushed as `origin/claude/project-thread-jceyf4`), diffed against `origin/main`
`9201b4df`, the merge base. Spec: `rows/X6/plan.md` rev 2 (sections 1.1, 1.2, 2.3, 3.3, 4.3, 6,
"Rev 2 changes") and `plan-review.md`. Accepted items in the brief (TMLE first, the one-step engine
tilting both arms, E1, restricted means targeted, shared-test edits pre-approved if confirmed) are
not re-raised.

**Checks I wrote and ran** (kept in `/tmp/claude-0/x6-c-review/`; the base tree copy, the mutated
trees and the pickles are deleted):

- `eif_check.py`: an independent brute force of the RMTL and RMST influence curves. Discrete $W$,
  160 units, continuous distinct times, two causes. With stratified Nelson-Aalen hazards and
  censoring and the empirical propensity (the NPMLE, so the walk takes no step), the engine's
  curve must equal the complex-step Gateaux derivative of the plug-in at $P_n$. I computed that
  plug-in from scratch: weighted Nelson-Aalen, Aalen-Johansen, and the exact step integral to
  $\tau$. $\tau$ lies past the last target time and strictly between grid points.
- `byteident.py`: one cross-fitted fit (3 folds, $n = 400$, two causes, band on) run under the
  branch and under `9201b4df`, with every number compared byte for byte.
- `linearity_scale.py`: checks that a restricted weight row equals $\sum_m \omega_m$ times the point
  rows on a non-saturated hazard, and runs the walk with the restricted row rescaled by
  $c \in \{1, 10^3, 10^5\}$ under each norm.
- `units.py`, `units_hours.py`, `units_ctrl.py`: the engine on `_sample()` with time in years,
  days, hours, minutes and seconds, with and without `restricted_horizons=`.
- `mutate.py`: five mutations applied to a copy of `src/` and run against
  `test_continuous_survival_functionals.py`.

## Results of the targeted tests

| run | result |
| --- | --- |
| `test_continuous_survival.py`, `test_continuous_survival_functionals.py` | 72 passed |
| `test_estimator_contract.py`, `test_refusal_paths.py`, `test_continuous_survival_design.py`, `test_documentation_api.py -k continuous` (the `curve`, `ratio`, `rmst` and support examples) | passed |
| `test_documentation_api.py -k "not every_shipped_example"` (numpydoc and API structure) | 67 passed |
| `test_documentation_prose.py` (prose ledger) | 25 passed |
| `test_post_fit_assessment_battery.py`, `test_evalue_part_g.py`, `test_sensitivity_limit_coverage_registry.py`, `test_sensitivity_summaries.py`, `test_sensitivity_units.py`, `test_summary_and_message_accuracy.py` | **1 failed**, 377 passed: `test_evalue_part_g.py::TestAControlledDirectEffect::test_the_requests_reach_every_point_branch` (M2 below) |

I did not run `nox -s docs`.

## Findings

### Blocker

**B1. The walk depends on the unit of time once a restricted mean joins it.** The stopping rule
reads each target's own $|P_n D_p|/\hat\sigma_p$, so it does not depend on scale. The covariance
metric is affine invariant in exact arithmetic, but `_metric` (`_targeting.py:286-296`) floors
each variance at `SIGMA_FLOOR * max(diag)` and adds a ridge of `1e-10 * trace / P`. Both are
relative to the largest variance. An RMTL in time units has a variance of order $\tau^2$ times a
risk's, so a long $\tau$ in fine units lifts the risks' variances to the floor and swamps them
with the ridge. The direction then barely moves the risks.

Measured with `units.py` on `_sample()`, default libraries, `restricted_horizons=(1.5 * unit,)`:

| unit | converged | largest standardized score / cutoff | max \|risk − risk in years\| |
| --- | --- | --- | --- |
| years | yes, 2 steps | 0.32 | 0 |
| days | yes, 2 steps | 0.32 | 1.0e-6 |
| hours | yes, 12 steps | 0.97 | 5.0e-3 |
| minutes | **no**, 500 steps | 3.92 | 2.0e-2 |
| seconds | **no**, 500 steps | 3.98 | 2.1e-2 |

The same fits without `restricted_horizons=` are identical in every unit (0 difference, 3 steps
each; `units_ctrl.py`). `linearity_scale.py` shows the same effect on the exact law: with the
weight row scaled by $10^5$, neither the covariance norm nor the variance norm converges in 5,000
steps, and the euclidean norm fails from $10^3$. In minutes or seconds the reported risks and RMTLs
carry unsolved scores, about one standard error off, with only a `ConvergenceWarning`. In hours
the walk converges, but the risks differ by 0.005 from the same fit in years.

Fix: make the walk scale free before the study. The cheapest fix scales each restricted row by
$1/\tau$, so the walk targets $\mathrm{RMTL}/\tau \in [0, 1]$, and multiplies psi and the curve by
$\tau$ in `build_estimates`. Standardizing the metric to a correlation before the floor and ridge
also works, and covers user-scaled point targets too. Add a test that fits the same data in two
units (years and seconds) and requires identical risks, and RMTLs that scale exactly. The fix
moves every estimate of a restricted fit, so it must land before
`continuous-survival-functionals` runs.

### Major

**M1. The grid extension past the last target time has no witness.** When $\tau > t_K$ the grid
runs to $\tau$ (`engine.py:542`). Mutation M6 (`last = self.horizons[-1]`) leaves the grid at
$t_K$. `restricted_weights` then gives the last grid point the weight $\tau - u_M$, so the RMTL
holds $F$ flat from $t_K$ to $\tau$, a plug-in of an extrapolated curve. **All 29 functionals tests
pass under it.** The exact-law tests use $\tau \le t_K = 3$. The sample fits use $\tau = 1.5 > 1.0$
but check only names, convergence and labels.

The code itself is right. `eif_check.py`, with $\tau$ past $t_1$ and between grid points, matches
the brute force to 2e-15 for every arm and cause, the RMTL difference and the RMST difference.
Fix: add that check, or an equivalent one, as a test: the saturated NPMLE with $\tau > t_K$ and its
own Gateaux derivative. It also supplies the independent derivation that T-c1 lacks, since T-c1
sums the risks' Gateaux derivatives by linearity.

**M2. The fast tier is red: a shared test needs the new branch.**
`tests/unit/test_evalue_part_g.py:230` builds
`point_branches = set(get_args(_Branch)) - {"time_to_event_rr"}`. The new `continuous_rr` literal
is not a point branch, so the assertion fails. The needed edit is
`- {"time_to_event_rr", "continuous_rr"}`. It is needed, and it games nothing:
`continuous_rr` is reached only from a `ContinuousSurvivalResult`, never from a CDE fit, exactly
like `time_to_event_rr`. Plan 7.3 does not list it. Add it there, and confirm the fast suite before
handoff.

**M3. The RMTL and RMST intervals stay on the identity scale, but plan rev 2 and its study read
range-logit on $(0, \tau)$.** "Rev 2 changes" item 2 states that the functionals study reads
"range-logit levels with bounds $(0, 1)$, and $(0, \tau)$ for RMTL and RMST". The implementer
left the identity scale because `ParameterEstimate._range_scale` (`influence.py:1162-1179`) fires
only for `bounds == (0.0, 1.0)`. That is a limit of the code, not a statistical reason. The
technical reference presents it as the reason ("applies to a mean bounded by 0 and 1 only").

The case that matters is a short $\tau$ with few events: an RMTL near 0 and an RMST near $\tau$,
where an identity interval leaves the bounds. That is the boundary behavior E1 chose range-logit
to fix for the risks. `ParameterEstimate` already has a `transform` field, and
`Transform.range_logit(lo, hi)` takes any bounds. So setting
`transform=Transform.range_logit(0, tau)` on the four level estimates per $\tau$ is cheap, and it
leaves `_range_scale` and every other estimator alone. Decide before the study, because the
study's coverage rows read this interval. Either ship range-logit, which I recommend because it
matches rev 2 and E1, or have the planner amend 5.4 and the docs to state identity with a
statistical reason. As shipped, the code and the plan disagree.

### Minor

- **m1. Several texts still say "last target time" for what is now the last time any target
  reads.** This covers the record docstrings of `last_time_floor_share` and `frozen_share`
  (`engine.py:121-128`), the `SURVIVAL_FLOOR` `DataError` ("before the last target time ...
  $S(t_K \mid a, L)$", `engine.py:607-613`) and the Breslow-jump `DataError` ("choose earlier
  target times"). On a restricted fit, all three read the grid's end, $\max(t_K, \tau)$. The
  conditions are right, since the RMTL clever covariate divides by $S(u)$ up to $\tau$, but the
  texts name the wrong time. `off_grid_share` now draws over $[0, \tau]$, so a restricted fit's
  reading is not comparable with the registered 40% measured over $[0, t_K]$. Say so in its
  docstring.
- **m2. The user-guide sentence about the RMTL difference has the wrong sign** (`survival.md`,
  new section). It reads: "the second is the time lost to relapse that it saves." But
  `rmtl("treated", 2.0, "relapse", versus="control")` is $\mathrm{RMTL}_{treated} -
  \mathrm{RMTL}_{control}$, which is negative when treatment saves time. Write "the change in
  time lost to relapse, negative when treatment saves time".

### Nit

- `to_dict()["settings"]` omits the engine's other settings (`norm`, `tilt`, `g_bounds`, `tol`,
  the libraries). Plan 1.1 says "the settings".

### Plan notes (no finding against the code)

- Plan 3.3's `study.py` bullet assumes `TimeToEvent` declares a `tau` "for the binned route's
  `rmst`". It does not: `TimeToEvent` has no such field, and the binned `rmst` is a result method.
  So nothing passes `restricted_horizons` through the study route, and 8.8's fallback ("otherwise
  the study route offers only the risks") applies. Amend 3.3.
- The implementer's byte-identical claim names `cad9419`, which predates #637. I checked it against
  the real base, `9201b4df`.

## Checks that pass (no finding)

- **RMTL and RMST clever covariate and influence curve.** The brute force matches to 2e-15
  (`eif_check.py`). The engine's curves for $\mathrm{RMTL}_{a,j}(\tau)$ (all four arm-cause pairs,
  standard deviation of the curve 0.42 to 0.66), the RMTL difference `0 vs 1` and the RMST
  difference `1 vs 0` all equal the independent Gateaux derivative, and psi agrees to 1e-15. The
  brute force perturbs both causes' hazards, so the cross-cause terms (the $-\{\ldots\}/S(u)$ part
  on cause $l \ne j$) are checked, along with the both-arm difference. On a non-saturated hazard
  the weighted row's curve and score equal $\sum_m \omega_m$ times the point rows to 3e-13
  (`linearity_scale.py`). The closed form in `_direction` and in the technical reference matches
  2.3.
- **The grid extension does not change the targets at the original times.** On the saturated fit,
  the risks' psi and curves are bit-identical with and without $\tau$ (106 against 62 grid points).
  The Breslow jumps at $u \le t_K$ do not change, and the extension adds only the positivity and
  survival checks at $u \in (t_K, \tau]$, which the RMTL needs (m1 covers the texts). The record's
  `bounded_share`, `last_time_floor_share`, `off_grid_share` and `frozen_share` now cover the longer
  window, by design.
- **The weighted direction and `evaluate`.** A point target is the unit row (`point_weights`).
  `evaluate` keeps the same operation order, $(a - b) + c$, and multiplying by a unit row is exact.
  The byte-identity check confirms it on a cross-fitted fit: psi, the influence-curve bytes, CIs,
  SEs, every record field (steps, halvings, standardized scores, initial psi, the four shares,
  grid size) and the band are identical to `9201b4df`. Only the support *reason* of the six
  `rr_regimen` estimates changed ("risk ratio" became "risk ratio or odds ratio"), and their label
  stays `experimental`.
- **The walk with mixed targets.** The stopping rule is per target and scale free. Apart from B1,
  the covariance metric is affine invariant. An RMTL that is a linear combination of point targets
  (the exact law with $\tau = 3$) makes the covariance singular. The existing ridge handles it, and
  the walk test converges.
- **Refusals.** C1 has the rev 2 text ("only about 40%"), and its 0.40 is tied to
  `targeting-readings.csv` by a test. C2 covers `curve(times=)` and `ratio()`. C3 points to
  `contrast()`. C4 and the first-event refusal name "restricted horizon", and both conditions are
  right: RMTL is identically 0 with a zero curve when no event of that cause precedes $\tau$. The
  survival-view refusal on several causes uses `DIFFERENT_ESTIMAND`, which is correct. Every
  refusal fires before any learner or reads only the result. None returns an approximation.
- **`ratio()`, `contrast()`, `curve(times=)`, `to_dict()`, `evalue`.** `ratio` goes through
  `ratio_contrast` on the log scale. Its curve is $IC_1/\psi_1 - IC_0/\psi_0$ for a risk ratio and
  the logit difference for an odds ratio, and T-c5 ties it to the stored `rr_regimen` to 1e-14. The
  names copy LTMLE. `contrast` is `smooth_contrast`, and T-c6 checks it against finite
  differences. `curve` reports targeted points only, mirrors survival levels and negates and swaps
  differences. `to_dict` round-trips through JSON. `evalue` reads `result.ratio()`, takes the level
  from the estimates' alpha, prints the continuous conditions and leaves the limit unlicensed. The
  refusal of a non-pair is honest.
- **Support.** Every estimate of a fit with restricted horizons reads `experimental`: risks and
  differences with "moves its risks", ratios with the ratio reason and that one, RMTL and RMST with
  "restricted mean", and more than one horizon with its own reason. The event share at $\tau$ is
  passed for restricted means, as rev 2 item 3 asks. No configuration without restricted horizons
  changes label (byte check above).
- **Tests and mutations.** The plan's mutations (dropping $W(u)F_j(u)$, and an RMTL left out of the
  direction) fail as described. Of my mutations, M1 (no $\tau$ cut in `restricted_weights`) fails
  `test_the_restricted_weights_integrate_the_step_function_exactly`. M2 (no cross-cause term in
  `_direction`) fails `test_the_weighted_direction_is_the_sum_over_grid_points`. M3 (RMST curve
  over one cause) fails `test_the_engine_assembles_the_restricted_means_and_the_rmst`. M7 (the
  support no longer moves a restricted fit's risks) fails
  `test_the_fit_reports_and_targets_every_restricted_mean`. M6 survives (finding M1 above).
- **Shared-test edits.** Both are needed and game nothing. `test_continuous_survival.py:_problem`
  builds unit rows with `point_weights`, required by the field rename and producing the same
  problem. The study-route E-value assertion now matches the new refusal of a call without a pair
  ("two arms' risks at one cause"), and still requires `evalue(fit)` to refuse. The third edit,
  which is needed and missing, is M2.
- **Docs.** The numpydoc structure tests and the prose ledger pass. The technical reference's
  formulas match the code, and its refusal table matches the refusals. The `index.md` and
  `evidence.md` rows state that no study measures the ratios or restricted means. The roadmap row
  (c) now names the study that remains, so it stays in the table until the study ships, consistent
  with plan 6. The identity-scale sentence goes with M3.
- **Linear remainder.** The verdict "not exposed" stands: the restricted means are linear targets
  of the same walk, and no regression is fitted on an estimated index.

## Verdict

**fix then ready**: B1 (a scale-free walk, with a two-unit test), M1 (a witness for $\tau > t_K$),
M2 (the shared-test edit in `test_evalue_part_g.py`) and M3 (range-logit on $(0, \tau)$, or a plan
amendment) before `continuous-survival-functionals` runs.

## Re-review (head `03051857`, commits `d1eada38` and `03051857`)

I reran my own checks on the fixed head. The tree is clean at `03051857`.

| finding | fix | independent check | status |
| --- | --- | --- | --- |
| B1 | each restricted row is divided by $\tau$ (`engine.py`), and `build_estimates` multiplies psi and the curve by $\tau$ | `units.py` in years, days, hours, minutes and seconds: every fit converges in 2 steps, with largest standardized score / cutoff 0.322 in every unit. Risks agree to 1.1e-16 and RMTL / unit to 4e-17 (before the fix: 5e-3 in hours, no convergence in minutes or seconds). Mutation S1 (walk unscaled, report unchanged) fails the new `test_the_walk_does_not_depend_on_the_unit_of_time` | closed |
| M1 | `test_a_restricted_mean_past_the_last_target_time_is_its_own_gateaux_derivative` | mutation M6 (grid stops at $t_K$) now fails it. `eif_check2.py`, my brute force read on the reported scale: every RMTL, the RMTL difference and the RMST difference agree to 2.2e-15 with $\tau > t_1$ between grid points | closed |
| M2 | `test_evalue_part_g.py:230` also excludes `continuous_rr` | the test passes. The edit is needed and games nothing (reasons above) | closed |
| M3 | RMTL and RMST levels take `Transform.range_logit(0, tau)` through `transform_estimate`, and differences keep identity with bounds $(-\tau, \tau)$ | intervals sit inside $(0, \tau)$. Mutation S2 (identity levels) fails `test_a_restricted_mean_takes_the_range_logit_interval_of_its_range` | closed, but see R1 |
| m1, m2 | texts name the grid's end, and the user-guide sign is right | read | closed |
| nit | skipped | | accepted |

**The scaling keeps the stopping rule's meaning and the curves correct.** Scaling a target row by
$1/\tau$ scales $P_n D_p$ and $\hat\sigma_p$ alike, so $|P_n D_p|/\hat\sigma_p$ and the cutoff are
unchanged. The record's standardized scores agree across units to rtol 1e-6 in the new test, and
are identical in `units.py`. The cutoff test is per target, so each RMTL is still solved to
$1/(\sqrt n \log n)$ in its own standard deviation. The curve reported for every level, read with
`_reported_curve` (`transform_estimate` stores it on the logit scale, the library's convention for
a transformed estimate), equals the Gateaux derivative. `contrast()` maps input curves back through
`_reported_curve` before the delta method. The reversed `rmtl/rmst(..., versus=)` now negates the
stored identity-scale difference instead of subtracting two logit-scale curves, which is correct.
`ratio()`, `curve()` and the band read only risks.

The byte check against `9201b4df` on the cross-fitted fit without restricted horizons gives no
numeric difference and no label difference.

The first run's mutations still fail: M1, M2, M3 (rewritten for the new code), M7. The targeted
tests pass: `test_continuous_survival*.py`, `test_evalue_part_g.py`, `test_estimator_contract.py`,
`test_documentation_prose.py`, and `test_documentation_api.py` with its continuous examples, 330
passed.

### New finding

**R1 (major). An RMTL or RMST level reports its standard error on the logit scale, while the risk
beside it, with the same `interval_scale == "range_logit"`, reports its SE on the risk scale.** The
risks reach range-logit through `_range_scale`, which keeps the curve on the natural scale.
Restricted levels go through `transform_estimate`, which stores the curve times the logit slope, so
`std_error` and the `std_err` column of `to_frame()` and `to_dict()` are logit-scale numbers. On the
`eif_check2.py` fit, `rmst_regimen[1 @ t=1.23]` reads `std_err` 0.185, but its standard error in time
units is 0.046. The risk next to it reads 0.0395 against a natural 0.0394, and the RMST difference
below it is in time units. A reader of the table takes 0.185 as time units, four times too wide.
`ParameterEstimate.std_error` documents "the inference scale", so the number follows its docstring.
But two rows with the same `interval_scale` have SEs on different scales, and nothing in the result
or the technical reference says so.

This matters for evidence. Plan 5.4 gates an SE ratio ("Studies" preface, `se_ratio_sanity`). A
study module that reads `std_error` for the RMTL and RMST rows would compare a logit SE with a
sampling SD in time units, and the gate would fail, or pass, for the wrong reason.

Fix before the study, preferably by giving the restricted levels the risks' mechanism: the natural
curve, with the interval formed on range-logit of the estimate's own bounds. That could be an
opt-in on `_range_scale` for these estimates, so Fix-3's scope for other bounded means stays
untouched. Otherwise, document the SE scale in the technical reference and in `rmtl()`/`rmst()`,
and have 5.4 read the natural-scale SE (the standard deviation of `_reported_curve` over
$\sqrt n$). Either way, add a test that checks the reported SE of an RMST level against its natural
curve.

### Re-review verdict

**fix then ready**: R1 only. B1, M1, M2 and M3 are closed, each with a test that fails under its
mutation.
