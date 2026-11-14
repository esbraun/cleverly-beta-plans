# X101 plan, rev 2

Refutation, the truncation curve and the simulated common cause for continuous-time survival
fits (`ContinuousSurvivalResult`, X91 part G). cleverly-tmle base: main `7da99c5` (after #656).
Roadmap: `docs/roadmap.md:827-845`. Evidence that opened the row:
`rows/Fix-15/coverage-review.md` item 1. X6 (#657) shipped the facades and the refusal records
this row lifts.

## Rev 2 changes

Review 1 (`plan-review.md`, amend then implement) is adopted in full. No finding was rejected:
each one checked out against `7da99c5` (`refute.py:4828-4848` and `4889-4912`,
`positivity.py:1787-1803`, `_targeting.py:194-195`, `cox.py:419-426`, `engine.py:224`, `649`,
`700`, `learners/_fitting.py:86`, `roadmap.md:821`).

| finding | change | where |
| --- | --- | --- |
| M1 subset redraws the split | subset refits keep each unit's original outer fold through a private fold override (`_frozen_folds`), compacted as `_sliced_folds` does; the fit records its outer labels; witness in T6 | 2, 3.1, 3.2, T6 |
| M2 stale-row power is unreachable on the registered law | PR 2's power cells run on a separate power law whose every calibrated difference is at least 4 SE at n = 1,000; per-trial power computed from a probe in the design test | 5 |
| M3 `truncated_fraction` misses counterfactual cells | the point definition: the share of units with any `(arm, u)` cell of `pi S_c(u-)` below `b`; `bounded_share` and `last_time_floor_share` stay as their own columns; nonzero witness on the sweep fit | 2, 3.3, T11 |
| M4 user learners and the band unseeded | the treatment learner and each sklearn hazard member go through `seed_unset(learner, seed)`; `simultaneous_bands` takes the resolved seed; witness with an unseeded SAGA treatment learner | 3.1, T2 |
| M5 support-label scope drifts | explicit axes `event_share` (range) and `causes` (`{2}`) with `n_min`; the support label stays as an extra restriction only | 3.2, 5, 9 |
| m1 generator state, curve memory | `_Initial` carries the generator state after the nuisance phase and `_target` builds a fresh generator from it at each floor; the fit pops `dlam`, the curve keeps one extra `(2, J, n, M)` array alive | 3.1, 3.3 |
| m2 tolerance | exact equality on every compared field; the refusal names library versions, BLAS threads and `VersionMismatchWarning` | 3.3, 9 |
| m3 fitted-floor row experimental | the fitted floor keeps the fit's settings; T12 asserts its `support` equals the fit's | 3.3, T12 |
| m4 subset size and late refusals | the point size rule `min(n, max(20, int(fraction * n)))`; every draw is checked against the engine's two event and follow-up guards before the first subset refit | 3.2, T6 |
| m5 configuration axes | hazard members fingerprint by `repr(member)`; `treatment_kind="discrete"` added | 3.2 |
| m6 placebo limits | section 2 states the symmetry argument, the self-normalized `t` and the `n1 != n0` caveat; PR 2 adds two reporting cells (dependent censoring, imbalanced treatment) | 2, 5 |
| m7 vacuous truncation mutation, missing exact check | the mutation runs on `_arm_censored`; T11 adds the exact check that a curve row equals a refit with `g_bounds=b` | T11 |
| m8 committed snapshot | T1 becomes a same-process identity; the comparison against main's `_fit_arrays` runs once during development and is reported in the PR body | T1 |
| m9 X105 overlaps X6 (d) | the resampling refusals name X105 and say that the fold rule for duplicated units is the one X6 (d)'s bootstrap needs; X105 names X6 (d) as its dependency | 6.2, 7 |
| m10 family pass at exact size only | the design test computes the family pass from the pilot's measured per-cell rejection rates and their uncertainty | 5 |
| n1 CI count | about 150 to 250 small refits, still under a minute | 4 |
| n2 shared dicts | the stored estimator copies `arms` and `causes` | 3.1 |
| n3 point wording | continuous-time sentences for `placebo_mode="markov"` and `noise_nodes=True` | 6.2 |
| n4 docs, cost, T4 law | `docs/api/plotting.md:100` added; the refit cost at n = 4,000 stated; T4's law specified | 4, 7 |
| adapter duplication | the placebo, subset and noise record builders of `refute.py:5216-5470` are factored into helpers that the point loop and the continuous adapter share | 3.2 |

## 0. Sources read

| source | locator | gives |
| --- | --- | --- |
| Rytgaard and van der Laan (2024), *Biometrika* 111(1), as implemented | `survival/_targeting.py:1-15`, `131-171` (`evaluate`), `174-196` (`_direction`), `311-355` (`walk`) | the estimand, the efficient influence curve and the one-step walk. The floor enters only through the weight `1 / max(pi S_c, b)` (`engine.py:605-607`), applied to both arms of every unit in the tilt (`_targeting.py:194-195`), and the walk never writes the initial jumps in place (`_targeting.py:353`) |
| the X82 refuter-calibration design, as implemented | `tests/studies/refuter_calibration_longitudinal.py:1-120`, `validation/_interpretation.py:720-878`, `881-1056` | the placebo `t`, subset `rho` and negative-control `z` rules, the 200-trial size rule (pass at <= 17 rejections), the 50-trial power rule (pass at >= 38), the registry row shape |
| `validation/_readings.py:89` (`placebo_reading`), `166-196` (`subset_reading`), `232` (`paired_shift`) | code | the three readings the adapter reuses unchanged |
| `validation/refute.py:4828-4848` (`_subset_draw`), `4889-4912` (`_sliced_folds`) | code | the point subset size rule and the frozen-fold rule every family's subset follows |
| X91 part C design (plans repo `X91-C-design.md`, rev 2.1, sections 3 to 8) | plans | the coupled replay of a survival panel under a latent shift: identity at zero strength, CAR up to the censoring model, calibration on the replay's own model. PR 3 transposes it to continuous time |
| `longitudinal/estimator.py:9756-9786`, `9937-10116` | code | the replay contract of a truncation curve: reproduce the fit at its own bound exactly first (`_fitted_replay_matches`), refuse on mismatch, then replay the grid |
| `docs/architecture-invariants.md:76-95`; `learners/_fitting.py:86` (`seed_unset`) | docs, code | "a seeded fit is a function of its data and seed": a user learner takes the seed in scope through `seed_unset` |

No new theory: every refit runs the shipped estimator on a perturbed copy of its own data, and
the truncation curve reruns the shipped walk at another floor. The asymptotic linearity of the
engine is what its shipped intervals already assume (`survival/result.py:289-329`); the source's
theorem was not reread for this plan.

## 1. Scope

| part | what ships | refused, with text (section 6) |
| --- | --- | --- |
| S, storage | the result keeps the unfitted estimator (a copy with its seed resolved, its outer fold labels recorded) and its data as a `ContinuousSurvivalData`; `estimator.refit(data, random_state=...)`. Every learner and the band read the resolved seed | none |
| (a) refutation | `refute(..., tests=("placebo", "random_common_cause", "subset"))` on a continuous-time fit, through shared record builders and a continuous adapter. Readings are descriptive until PR 2 registers evidence | the placebo on an arm risk (no fixed null); `negative_control_outcome`, `dummy_outcome`, `simulated_outcome`, `plasmode` (X105); `bootstrap_stability`, `bootstrap_measurement_error` (X105, sharing X6 (d)'s fold rule); `future_treatment`, `placebo_mode="markov"`, `noise_nodes=True` (invalid declaration) |
| (c) truncation curve | `diagnostics.truncation_curve(bounds)` reruns the walk at each floor `b` on `pi(a | L) S_c(u- | a, L)` from refitted initial hazards, after proving the replay reproduces the fit exactly | `mechanism=True`; a floor outside `(0, 1)`; a replay that does not reproduce the fit |
| verdicts | PR 2: a registered calibration study `refuter-calibration-continuous-survival` licenses `L2` verdicts for the placebo `t` and the subset `rho` of a risk difference inside its measured event-share range, two causes, n >= 1,000 | everything outside the scope stays descriptive (no verdict), as on every family |
| (b) simulated common cause | PR 3: a coupled continuous-time replay under a latent log-hazard shift, refitting the engine per cell; descriptive, no verdict | until PR 3, the row keeps an X101 refusal with new text |

Out of scope: the omitted-variable, marginal and tilt bounds (F16), the E-value (X6 (c)), the
full-refit bootstrap (X6 (d)), the plots of the result itself (X100, X103; unchanged), any change
to the estimator's numbers on a seeded fit with the default learners.

## 2. Theory

**Estimand.** For arm `a`, cause `j`, time `t_k`: `psi_ajk = E_L F_j(t_k | a, L)`, identified
under conditional independence of censoring given `(A, L)`, no unmeasured confounding and
positivity of `pi(a | L) S_c(t_k- | a, L)`. Contrasts: `ate_regimen = psi_1jk - psi_0jk` (null 0)
and `rr_regimen = psi_1jk / psi_0jk` (null 1, read on the log scale).

**Placebo.** Permute the recorded treatment column among the units.

- *Functional.* Treat censoring as cause 0. Then `P(T~ >= u | a, L) = S(u- | a, L) S_c(u- | a, L)`
  holds for the observed cause-specific hazards with or without CAR, so `Psi` and its efficient
  influence curve are functions of the observed law alone. Under the permutation law the
  treatment is independent of `(L, T~, Delta)`, so the observed law given `A* = a` does not depend
  on `a`, and `Psi` takes the same value in both arms: the identified risk difference and log risk
  ratio are exactly 0, whether or not censoring is CAR given `(A*, L)` there.
- *Estimator.* On the placebo law every main-terms Cox model is misspecified (the hazard given
  `L`, marginal over the real `A`, is a mixture), and so is the censoring model when censoring
  depends on `A`; double robustness does not carry the null. Symmetry does: at `beta_A = 0` the
  risk-set mean of `A*` equals its marginal mean, so the Cox score for `beta_A` vanishes there
  for any `beta_L`, and the same holds for the logistic propensity. The working models' limits are
  arm-symmetric, and the limiting difference is 0 under any misspecification.
- *Reading.* The placebo `t` is self-normalized, `mean / (sd / sqrt R)` over the refits
  (`_readings.py:114-135`); it does not lean on the influence-curve SE, which need not be valid on
  the misspecified placebo law.
- *Limit.* The reading tests the permutation-conditional mean `E_perm[psi* | data] = 0`. The engine
  is label-equivariant up to the arm coding, so that mean is 0 exactly when `n1 = n0` and carries
  a bias of order `1/n` otherwise. Placebo refits share the fit's folds, which read only `D`.
- *Arm risks.* Both arms equal `Psi(P*)`, which equals the marginal risk only when censoring is
  independent of the event time given `L` alone, and is estimated from the same data. No fixed
  null: the placebo is refused there, with the reason code of the point outcome-level refusal
  (`refute.py:1695-1718`).

Whether 20 permutation refits of one sample read the null at nominal size is what PR 2 measures.

**Subset.** A refit on `m` of `n` units drawn without replacement, **keeping each drawn unit's
original outer fold**, differs from the full fit with variance `sigma^2 (1/m - 1/n)`, which
`subset_reading` compares with `SE^2 (n/m - 1) n/(n - 1)`. Redrawing the split would add
fold-assignment noise the reference omits (`refute.py:4889-4895`). This holds for each arm risk,
difference, and log ratio (delta method), given the fit's own regularity (cross-fitting, or the
Donsker default libraries in sample).

**Random common cause.** An independent noise covariate `N` leaves the estimand unchanged
(`E_{L,N} F_j(t | a, L, N) = E_L F_j(t | a, L)`), so the expected value is the original estimate
and the paired shift measures finite-sample movement of the nuisance fits. With every learner
seeded (M4), the shift contains no learner-seed noise. No registered rule: descriptive, as on
every family.

**Truncation curve.** The estimand does not depend on the floor. A floor `b` replaces the clever
covariate's weight by `1 / max(pi S_c, b)` in **all `(2, n, M)` cells**: `evaluate` masks the
score to the received arm, but `_direction` multiplies `weight[a]` into every unit's tilt in both
arms (`_targeting.py:194-195`). So a floor that binds only counterfactual cells moves `psi`; on the
sweep fit `bounded_share = 0` while `last_time_floor_share = 0.02` at the auto floor. Exact facts
the tests use: for every `b` below the minimum of `pi S_c` over all cells, `psi_n(b) = psi_n(0)` bit
for bit; the unit share and `bounded_share` are non-decreasing in `b`; at the fitted floor the
replay equals the fit; the row at `b` equals a refit with `g_bounds=b`. The interval at another
floor is the influence-curve interval of that refit, which reads `experimental`
(`survival/result.py:48-59`, `159-164`).

**Simulated common cause (PR 3).** A latent `U ~ N(0, 1)` flips the binary treatment as the point
surface does and shifts every cause-specific log-hazard by `gamma U` (or one cause's, with
`outcome_cause=`). Event and censoring times are redrawn by an inverse-transform coupling on the
replay's own Cox fits, conditioned on what was observed, so the zero cell is the observed data
array for array and the anchor is the original estimate. CAR holds exactly when the replay's
censoring model is right (`X91-C-design.md` section 6). Descriptive; it claims no bound.

**Linear-remainder check.** Not applicable: no estimator, mechanism or reduced regression changes.
Every refit is the shipped engine.

## 3. Code

### 3.1 Storage, seeding and engine split (PR 1)

- `survival/engine.py:436-499`: `fit()` builds a `ContinuousSurvivalData` from its parsed arrays
  (the constructor, not `from_frame`, so the direct-engine error texts stay) and calls a common
  `_fit_data(data)`; `fit_data` calls the same.
- Seed: `_fit_data` resolves `self.random_state` once (an unseeded fit draws
  `np.random.SeedSequence().generate_state(1)[0]`). The resolved seed reaches the folds
  (`engine.py:538`), the lasso members (`201-203`), the off-grid draws (`649`), the band
  (`simultaneous_bands(..., random_state=seed)`, `700`), the user treatment learner
  (`seed_unset(learner, seed)` before `clone(...).fit`, `224`) and each sklearn hazard member
  (`seed_unset` in `cox._clone`'s sklearn branch, `cox.py:419-426`, with the seed passed down from
  `select_hazard`). This is a defect fix under `docs/architecture-invariants.md:76-95`; it moves no
  registered study, which uses the default learners and a seed.
- Stored estimator: `copy.copy(self)` with `random_state` = the resolved seed and fresh copies of
  `arms` and `causes`, plus the fit's outer fold labels (`folds`, `engine.py:539-541`) in a private
  attribute read by the subset refit.
- `engine.py:501-713` splits in two private steps:
  - `_initial(data, seed, *, folds=None) -> _Initial` (lines 512-604): grid, target index, folds
    (the override when given, else drawn), initial `dlam`, `pi`, the `(2, n, M)` product
    `pi S_c(u-)`, at-risk and event indicators, the selections, the event shares, and the
    generator state `rng.bit_generator.state` after the nuisance phase;
  - `_target(initial, floor, *, settings) -> (WalkResult, record fields)` (lines 605-671), which
    builds a fresh generator from the stored state for the off-grid draws.

  The fit calls both once and pops `dlam` out of `_Initial` into the walk, so the memory
  discipline of `engine.py:613-630` holds on the fit path.
- `ContinuousSurvivalTMLE.refit(data, *, random_state, _frozen_folds=None)`: a copy with that seed,
  then `_fit_data` with the fold override.
- `survival/result.py:369-376`: two fields, `estimator: ContinuousSurvivalTMLE | None` and
  `data: ContinuousSurvivalData | None` (Parameters entries; `None` only for a result built by
  hand, which the refusals name).

### 3.2 Refutation (PR 1)

- `validation/refute.py:5216-5470`: factor the placebo, subset and random-common-cause record
  construction into private builders (`_placebo_record`, `_subset_record`, `_noise_record`) that
  take the original, the refit values and SEs, the null, the resolution and the detail clauses.
  The point loop calls them with unchanged output (the existing refutation tests pin it).
- New `validation/_continuous_survival_refute.py`:
  - `continuous_survival_rules(result, request) -> Refusal | None`: the refusals of 6.2 in order:
    estimator and data, estimand, tests, options, no-effect null.
  - `continuous_survival_refute(result, request, seed, subset_fraction, seed_spread)`: perturbs
    `result.data` with `dataclasses.replace`. The placebo permutes (`"permute"`, default) or draws
    (`"draw"`) `data.treatment`; `random_common_cause` appends one standard-normal column to
    `data.baseline` and a name to `data.names`; `subset` draws
    `min(n, max(20, int(subset_fraction * n)))` units without replacement (`refute.py:4840`) and
    refits with `_frozen_folds` = the fit's outer labels at the drawn rows, compacted as
    `_sliced_folds` does (an in-sample fit keeps one fold).
  - Before the first subset refit, every one of the `R` draws is checked against the engine's two
    guards (`engine.py:516-534`: an event of every cause in every arm by the first target time,
    every arm followed to the last target time); a failing draw refuses the request before any
    refit, naming the draw and the guard (as `structural_subset_refusal`, `refute.py:5435-5439`).
    Any other refit refusal is re-raised through `_on_draw` (`refute.py:4660`).
  - Each refit is `result.estimator.refit(replacement, random_state=seed, ...)`, so placebo and
    noise refits draw the fit's folds. Readings `placebo_reading`, `subset_reading`,
    `paired_shift`; child seeds from `_CHILD_SEED_TAGS` (`refute.py:855-860`); records from the
    shared builders.
- `validation/refute.py:2003-2006` (`refute_refusal`) and `5058-5059` (`refute`): a continuous-time
  fit runs `continuous_survival_rules` instead of `_REQUEST_RULES` (whose later rules read
  `result.data` as `CausalData`), after `_validated_tests`; `refute` then calls the adapter.
- `validation/_interpretation.py:252-275`: `fit_configuration` routes a continuous-time fit to
  `continuous_survival_configuration(result, estimand)`: method `"ContinuousSurvivalTMLE"`;
  estimand kind `"continuous:risk"`, `"continuous:ate_regimen"` or `"continuous:rr_regimen"`;
  outcome family `"survival"` (one cause) or `"competing_risks"`; `treatment_kind="discrete"`;
  learners `repr(member)` for each hazard and censoring member (the names `HazardSelection`
  records; `learner_fingerprint` cannot tell `CoxHazard` settings apart, `_interpretation.py:101-104`)
  and `learner_fingerprint` of a user treatment learner or `"default"`; cross-fitting `folds=<k>`
  or `off`; inference from the estimate; `known_mechanism=False`; `n`; covariates per row;
  `min_event_count` = the fewest events of any arm and cause at or before the estimand's time;
  `clusters=None`; `arms=2`; `nodes=None`. Two new axes, `event_share` (the share of observed
  events, any cause, by the estimand's time, as `engine.py:672-673` computes it) and `causes`
  (the cause count); `None` on every other family. PR 2 adds the matching `CalibrationScope`
  axes (section 5).

### 3.3 Truncation curve (PR 1)

New `survival/diagnostics.py:continuous_truncation_curve(result, bounds=None, *, estimands=None)`:

1. refuse a missing estimator or data (the `_refuse_missing_estimator` sentence);
2. resolve the grid: `None` gives `f x (1/4, 1/2, 1, 2, 4)` inside `(0, 1)`, with the `1x` point
   exactly `f = record.weight_floor`; an explicit grid needs finite scalars in `(0, 1)`,
   deduplicated; a fitted `f = 0` with `bounds=None` is refused;
3. `_initial` once at the stored seed and stored folds, `_target` at `f` with the fit's own
   settings, and refuse unless every reported `psi`, `se`, `initial_psi`, `bounded_share`,
   `last_time_floor_share`, `frozen_share` and `off_grid_share` equals the fit exactly. Refusal
   (invalid declaration): "the stored estimator and data do not reproduce this fit at its own
   floor, so no other floor can be read against it. A refit reproduces a fit bit for bit only
   under the same library versions and BLAS thread settings; cleverly.load warns with
   VersionMismatchWarning when the artifact was saved by another version.";
4. `_target` at each other floor with `settings["g_bounds"] = b` (the fitted floor keeps the
   fit's settings, so its row's support equals the fit's);
5. emit one row per floor and estimand in the result's backend: `bound`, `estimand`, `psi`, the
   spread columns (`ParameterEstimate.spread_columns(pvalue=False)`), `truncated_fraction` (the
   point definition, `positivity.py:1787-1803`: the share of units with any `(arm, u)` cell of
   `pi S_c(u-)` on the grid below `b`), `bounded_share` (received-arm followed cells),
   `last_time_floor_share`, `frozen_share`, `converged`, `steps`, `is_fitted_bound`,
   `upper_bound` (1.0), `fitted_lower_bound`, `fitted_upper_bound`, `fitted_psi`,
   `delta_from_fitted`, `scale`, `level`, and `support`, `support_reason` on experimental rows.
   These are the point columns (`positivity.py:1608-1638`), so `plotting.sensitivity` draws the
   curve (`plotting/_sensitivity.py:168`).

Memory: the curve keeps the initial `dlam` alive through every walk, one extra `(2, J, n, M)`
array over the fit's peak (about 400 MB at n = 4,000), released when the function returns.

- `assessment.py:3438-3553` (`DiagnosticsFacade.truncation_curve`): a continuous branch beside the
  longitudinal one at `3508`; it refuses `mechanism=True` and caches under the same key shape.
- `sensitivity/positivity.py:1484`: the free `truncation_curve` delegates to this function
  instead of refusing.

### 3.4 Rows, replay and refusal records (PR 1)

- `_continuous_survival_family.py`: delete `_TRUNCATION` and the `refute` entry; `_REFIT` becomes
  `_SIMULATED` (text in 6.2) for `simulated_confounding` only until PR 3; update the module and
  `continuous_survival_refusal` docstrings and the doctest.
- `assessment.py:718-735`: the continuous `truncation_curve` row: available, artifacts
  `("estimator configuration", "analysis data")`, `execution="refit"`, `cost="expensive"`,
  `requires_replay="refit_nuisances"`. The `refute` row as the longitudinal row (`520-533`):
  refit, not deterministic, expensive, `accepts_random_state=True`,
  `requires_replay="rerun_configuration"`.
- `assessment.py:3066-3112` (`_refute_gated`): unchanged; it resolves through `refute_refusal`.
- `assessment.py:1847-1853` (`replayability`): `Replayability(True, False, False, ok, False,
  missing, rerun_configuration=ok)`, `ok` when both `estimator` and `data` are present.
- `validation/_interpretation.py:275`, `refute.py:90-92`: drop the `refute` refusal imports.

### 3.5 Simulated common cause (PR 3)

New `sensitivity/_simulated_confounding_continuous.py`, routed from
`simulated_confounding.py:1849-1850`, its request rules beside
`_simulated_confounding_request.py`, and a live row replacing the refused one in
`_continuous_survival_sensitivity_rows` (`assessment.py:5005-5028`). A design note
`rows/X101/design-simulated.md`, reviewed before code, settles: the replay's Cox fits (main terms
in `(A, L)`, one per cause and censoring, once per surface); the coupled uniform of an observed
event (uniform on the jump `[S(T), S(T-))`, which inverts to `T` exactly), of a censored unit
(uniform on `(0, S(C))`) and of the latent censoring time of an event unit (conditional on
`C > T`); the cause draw at a replayed time by coupled hazard shares; follow-up past the last
target time; ties with the engine's event-first ordering (`engine.py:542-544`); the benchmark
scale (the Cox coefficient of the weighted-standardized covariate in the replay's own fit, as
`X91-C-design.md` section 8); the refusals of `arm_pair`, a non-row latent, `observation_reads`
and `bounded_outcome_law` (invalid declaration).

## 4. Tests

On small in-sample fits with one main-terms Cox per hazard (the sweep's `fit_continuous_survival`,
`tests/unit/_capability_sweep_support.py:1110-1136`, n = 300) unless stated. New file
`tests/unit/test_continuous_survival_refute.py`; edits to
`tests/unit/test_continuous_survival_assessment.py:44`, `56`, `213-245`.

| id | check | witness or mutation control |
| --- | --- | --- |
| T1 | same-process identity: `fit(frame)` and `fit_data(ContinuousSurvivalData)` of the same rows agree bit for bit, in sample and cross-fitted. During development the split path is compared once against main's `_fit_arrays`, and the PR body reports it; no committed snapshot | a split that reorders the generator's draws fails T2's refit identity on the cross-fitted fit |
| T2 | `result.estimator.refit(result.data, random_state=seed)` reproduces every psi, se and record field bit for bit, in sample and cross-fitted; an unseeded fit stores an integer seed and two refits agree; a fit with an unseeded SAGA `treatment_learner` (`cross_fit=True`) and with `simultaneous=True` reproduces psi and band bit for bit | mutations: refit at `seed + 1` moves some psi; the SAGA fit without `seed_unset` differs on refit |
| T3 | placebo copy: treatment is a permutation (same multiset) and differs on at least one row; time, event and baseline are bit-identical | a placebo that returns the data unchanged fails the "differs" witness |
| T4 | placebo null on the sweep law with the cause-1 arm coefficient raised to -1.5 (`h1 = exp(-1.5 + 0.5 w - 1.5 a)`) at n = 300: the test asserts the original `|t| > 5`, then the placebo `t` of 20 refits lies in `[-3, 3]` at the fixed seed | stale-row mutation (keep 80% of recorded treatments) drives `|t| > 5` |
| T5 | ratio placebo reads `log(psi)` against 0 | hand-computed `t` from the stored values; reading `psi - 1` fails |
| T6 | subset: `min(n, max(20, int(0.7 n)))` distinct rows; the refit's outer fold labels equal the fit's labels at the drawn rows (cross-fitted fit); `rho` equals `subset_reading` recomputed from values, SE, `n`, `m`; a fraction whose draws lose an arm's cause-2 events refuses before any refit (refit counter 0) | mutations: a redrawn split fails the label equality; `m = n` changes `rho` |
| T7 | random common cause: one extra baseline column, standard normal by its moments, others bit-identical; the refit's seed and folds are the fit's | nonzero witness: at least one refit psi differs from the original |
| T8 | `random_state=None` repeats the report; the report records the seed | equality |
| T9 | refusals: each request of 6.2 raises its reason, text and roadmap from `refute`, from the facade and as the row's deferral or refusal; the level placebo defers the row on `tests`, and `tests=("random_common_cause", "subset")` runs | the sweep's row/call agreement (T13) |
| T10 | PR 1 readings print `passed=None` with `DESCRIPTIVE_SENTENCE`; `continuous_survival_configuration` returns the axes of 3.2, with `event_share` equal to the record's share at the estimand's time | a patched registry row with the fit's scope licenses a verdict; one with an `event_share` range excluding the fit does not |
| T11 | truncation: two floors below the global minimum of `pi S_c` give bit-identical psi and `truncated_fraction = 0`; both shares non-decreasing in `b`; on the sweep fit a floor between the global minimum and the received-arm minimum moves some psi while `bounded_share` stays 0 and `truncated_fraction > 0`; exact: on the sweep fit and on `_arm_censored` (`test_continuous_survival_assessment.py:282-294`), each curve row equals `estimator.refit(data, random_state=seed)` built with `g_bounds=b` in psi, se and the record's shares | mutations: a curve that floors received-arm cells only leaves psi flat and fails the witness; flooring `pi` alone, run on `_arm_censored`, fails the exact refit check |
| T12 | the row at `f` equals the fit and its `support` equals the fit's; a corrupted stored datum (one time changed) is refused with the replay text; `mechanism=True` and a floor of 1.5 are refused; `plotting.sensitivity(curve)` draws | the corrupted-datum mutation is the control of step 3 |
| T13 | capability sweep: the `continuous_survival` kind becomes `_kind(fit_continuous_survival, *_READ, *_POINT)` with `refits=True` (`_capability_sweep_support.py:1326`); PR 3 adds `"simulated_confounding"` | the sweep's `must_run` witness |
| T14 (PR 3) | the zero cell reproduces the data array for array; on a known-hazard injection with constant hazards and no censoring, `T' = T exp(-gamma U)` exactly; the correlation of `U` with the replayed event by `t_K` has the sign of `gamma` | mutations: a sign flip of `gamma`; dropping the conditioning of a censored unit's uniform breaks the zero-cell identity |

CI cost: about 150 to 250 refits of n = 300 in-sample fits (0.09 s each) and a few cross-fitted
ones (0.6 s): well under a minute added to the fast tier.

## 5. Studies

PR 1 needs none: refute and the truncation curve report descriptively, and the engine split and
the seeding fix leave a seeded default fit unchanged (T1, T2), so `continuous-time-survival`
cannot move (result-neutral under `docs/development/method-benchmarking.md`).

**PR 2: `refuter-calibration-continuous-survival`** (`tests/studies/refuter_calibration_continuous_survival.py`
and `_properties.py`, canonical artifacts beside it, registry rows in
`validation/_interpretation.py` after `_point_rows`).

| item | declaration |
| --- | --- |
| size law | the registered base law of `tests/studies/continuous_survival_law.py` (van Hage et al. 2025 scenario 1 with an arm-specific term: two causes, independent censoring, about half treated) |
| power law | the same law with the arm-specific term raised so that each of the four calibrated risk differences is at least 4 SE at n = 1,000, set by a probe and checked in the design test |
| fit | the default `ContinuousSurvivalTMLE`, cross-fitted (10 folds), default libraries, n = 1,000, the two gated times (median and upper quartile of the observed event times) |
| replicates | R = 20 for the placebo (`"permute"`) and for the subset (fraction 0.7, frozen folds) |
| size cells | 200 trials on the size law. Placebo `t` on the risk difference of each cause at each gated time (4 cells); subset `rho` on the same four (4 cells). All readings of a trial come from the same 41 fits. Pass at <= 17 rejections (the X82 rule) |
| power cells | 50 trials on the power law: the placebo with a stale-row share sized by the probe for per-trial power >= 0.95 on every calibrated difference, computed in the design test; the subset half and double SE recomputed exactly from the size trials. Pass at >= 38 of 50 |
| reporting cells | 100 trials each, placebo only, not gated: the size law with censoring that depends on the arm and the covariates (`sample(..., dependent_censoring=True)`), and with an imbalanced treatment (about 25% treated). Their rejection rates are reported; the scope sentence names both as unmeasured by the gate |
| family | the design test computes the family pass of the 8 size cells from the pilot's measured per-cell rejection rates, with their binomial uncertainty and the pilot's correlation (the predictive rule of `guide/studies.md` "Sizing"), and must read >= 0.90 before the declaration. At exact size and independence it is 0.907; at 0.06 per cell it falls to 0.943 per cell |
| seeds | a new named stream `x101-refuter` for size trials, separate tags for the power and reporting cells |
| comparator | none; a missing comparator does not block |
| red reading | declared before the run as in the X82 study: a size red is a defect suspect until diagnosed; a red with no defect goes to reporting with an owner and its row stays descriptive; a power red with no defect means the defect was sized too small |
| budget | about 5 s per fit at n = 1,000 (`tests/studies/continuous_survival.py:15`; 4.1 to 5.1 s measured by the review). Size: 200 x (1 + 20 + 20 subsets at 0.7) = about 9.7 core-hours; power: 50 x 21 = 1.5; reporting: 2 x 100 x 21 = 5.8; pilot and probes about 3: **about 20 core-hours**, about 5 h on 4 vCPU |
| registry | `_continuous_survival_rows()`: instruments `placebo` and `subset`, rung `L2`, scope `methods={"ContinuousSurvivalTMLE"}`, `estimand_kinds={"continuous:ate_regimen"}`, `outcome_families={"competing_risks"}`, the default learner fingerprints, `cross_fitting={"folds=10"}`, `inference={"influence_curve"}`, `replicates={20}`, `placebo_draws={"permute"}` (placebo only), `nodes={None}`, `n_min=1000`, the cells' `min_event_count_min`, and the new axes `causes={2}` and `event_share_range` = the range of the gated times' event shares over the size trials. The support label (`supports={"supported"}`) is an extra restriction only |

New `CalibrationScope` axes: `causes: frozenset[int] | None` and
`event_share_range: tuple[float, float] | None` (default `None`, unrestricted), read against
`FitConfiguration.causes` and `.event_share`, and `supports: frozenset[str] | None` against
`FitConfiguration.support`. A future change to the estimator's support band cannot widen the
verdict, because the event-share range is the measured one.

## 6. Plots and assessment

### 6.1 Every operation on `ContinuousSurvivalResult`

| operation | after this row | test |
| --- | --- | --- |
| `diagnostics.support()`, `score_equations()`, `nuisance_models()`, `influence()` | unchanged: they read the record, which this row does not change | existing `test_continuous_survival_assessment.py:95-165` |
| `diagnostics.corrections()` | unchanged, `not_applicable` | existing |
| `diagnostics.refute()` | supported (PR 1 descriptive; PR 2 `L2` verdicts in scope) for placebo, random_common_cause, subset; other tests refused (6.2) | T3-T10, T13 |
| `diagnostics.truncation_curve()` | supported (PR 1) | T11, T12, T13 |
| `sensitivity.simulated_confounding()` | refused, `implementation_gap`, X101 (PR 1); supported (PR 3) | T9, T14 |
| `omitted_confounding`, `robustness_value`, `elements`, `contour`, `benchmark`, `marginal_bounds`, `missingness`, `tipping_gamma` | unchanged, F16: the stored data adds no representer or tilt | existing |
| `evalue` | unchanged, X6 | existing |
| `validate()`, `assess()` | `assess(include_refits=True)` runs refute (after the estimand and tests deferrals) and the truncation curve | T13 |
| `replayability` | `refit_nuisances` and `rerun_configuration` true with estimator and data | T2, T13 |
| plots of the result (`forest`, `curve`, `influence`, `overlap`, `weights`, `balance`, `learners`, `calibration`, `repeats`, `bootstrap`) | unchanged: they read estimates and record, not the stored data; matrix entry `test_plotting_result_matrix.py:406-417` stays | existing |
| `plotting.sensitivity(TruncationCurve)` | draws (point columns) | T12 |
| `plotting.confounding(SimulatedConfoundingResult)` | draws (PR 3) | T14 |

Sweep: the `continuous_survival` kind's `must_run` gains `refute` and `truncation_curve` and
`refits` turns true (PR 1), then `simulated_confounding` (PR 3). No new kind, result class,
method, engine, target family, estimand or support-key value; no `UNSWEPT` change. The sweep reaches
refute through the first reported estimate, an arm risk, so it runs the noise test; T9 covers the
placebo on a contrast.

### 6.2 Refusals on a continuous-time fit

| request | reason | text (condition; alternative) | roadmap |
| --- | --- | --- | --- |
| placebo on `risk_regimen[...]` or `cif_regimen[...]` | invalid declaration | "the placebo has no fixed null for {estimand!r}: under the placebo law both arms' risks equal one functional of the observed hazards, which is estimated from the same data and equals the marginal risk only when censoring is independent of the event time given the covariates alone."; "The placebo runs on ate_regimen (null 0) and rr_regimen (null 1); random_common_cause and subset run on this estimand." | none |
| `negative_control_outcome` | implementation gap | "no negative-control adapter is implemented for a continuous-time survival fit: a control is a time-to-event pair with its own censoring and target times, and the refit needs a declaration of both." | X105 |
| `dummy_outcome`, `simulated_outcome`, `plasmode` | implementation gap | "no generated event-time process is declared for a continuous-time survival fit: the survival processes draw per-node indicators on a time grid, and this fit has none." | X105 |
| `bootstrap_stability`, `bootstrap_measurement_error` | implementation gap | "no resampling refit is implemented for a continuous-time survival fit: a unit drawn twice must share a cross-fitting fold, and the engine draws its folds from the data. The full-refit bootstrap of X6 (d) needs the same fold rule." | X105 (with X6 (d)) |
| `future_treatment` | invalid declaration | "the future_treatment test reads a later treatment node, and a continuous-time survival fit has one baseline treatment." | none |
| `placebo_mode="markov"` | invalid declaration | "placebo_mode='markov' draws treatment trajectories of a longitudinal panel; a continuous-time survival fit has one baseline treatment, which the placebo permutes ('permute') or draws ('draw')." | none |
| `noise_nodes=True` | invalid declaration | "noise_nodes=True appends a noise column to every node of a longitudinal fit; a continuous-time survival fit has baseline covariates only. Leave noise_nodes=False: random_common_cause appends one baseline column." | none |
| a subset draw that fails an engine guard | invalid declaration | "subset draw {k} of {R} leaves arm {arm!r} with no event of cause {cause!r} by the first target time" (or "followed only to {t}, before the last target time"); "Raise subset_fraction, or drop subset from tests=." | none |
| a result with no stored estimator or data | invalid declaration | "refute needs the fitted estimator and the data that produced the result" | none |

Alternative on each implementation gap: "The placebo, random_common_cause and subset tests run on
this fit." `simulated_confounding` until PR 3: implementation gap, "no simulated-confounding replay
is implemented for a continuous-time survival fit: the replay redraws event and censoring times
under a latent shift of the cause-specific hazards, and the shipped survival replay reads a time
grid.", roadmap X101.

## 7. Docs

- `docs/technical-reference/continuous-time-survival.md:113-147` (Assessment): the refute and
  truncation rows run, with what they read and their descriptive status; the witnesses paragraph
  names the new tests; the cost of a refute (about 41 refits of the fit; at n = 4,000 a fit takes
  60 to 120 s, `continuous_survival.py:15`). PR 2 adds the verdict scope, PR 3 the simulated row.
- `docs/technical-reference/validation-methods.md`: a `#### Continuous-time survival refutation`
  section after "Longitudinal refutation" (`3005`): the tests, the nulls and limits of section 2,
  the refusals by link to the owning code page; the continuous curve in "Truncation stability"
  (`202`), with the unit-share definition; PR 3 a subsection under "Simulated common-cause stress
  surface" (`1472`).
- `docs/api/plotting.md:100`: the continuous-time truncation curve draws through
  `plotting.sensitivity`.
- PR 2: `docs/technical-reference/method-evidence/refuter-calibration-continuous-survival.md`, the
  rows in `docs/technical-reference/evidence.md` and `index.md`.
- `docs/roadmap.md`: PR 1 marks parts (a) and (c) delivered in the X101 table (`827-845`) and adds
  X105 (negative controls, generated event-time outcomes and resampling refits of continuous-time
  fits; roadmap only, on demand; its resampling part depends on the fold rule of X6 (d)), with a
  note in X6 (d) pointing back. PR 3 removes X101 and its summary row (`87`).
- Docstrings: `ContinuousSurvivalResult` Notes and `assess` (`result.py:361-366`, `503-505`), the
  new fields, `refit`, `continuous_truncation_curve` (numpydoc, `name : type`).
- `python -m tests.prose`, judged findings, `--update`, reasons in `tests/prose-report.md`;
  `nox -s docs`.

## 8. Order of work and dependencies

| PR | content | study | gate |
| --- | --- | --- | --- |
| 1 | 3.1 to 3.4, T1-T13, docs, X105 on the roadmap | none | fast tier, `nox -s docs` |
| 2 | the calibration study, the new scope axes, registry rows, evidence docs | about 20 core-hours, after a pre-queue design review | study committed, registry test green |
| 3 | design note and review, then 3.5, T14, docs, roadmap removal | none (descriptive) | fast tier |

PR 2 and PR 3 each need PR 1 only and can run in either order. Verdicts ship second because the
fix rows take study compute first (`guide/decisions.md`, 2026-11-11), and a descriptive reading is
honest meanwhile. Fix-15 PR 2 (in flight) edits the sweep's `KINDS`; whichever merges second
rebases line 1326. X104 follows this row and may reuse the storage shape. This plan claims X105;
the plans PR that adopts it bumps the next free X id to X106.

## 9. Open questions

1. Open X105 for the negative control, generated outcomes and resampling refits? Answered by the
   review: yes, roadmap only, naming X6 (d) for the resampling part.
2. Scope by support label or explicit axes? Answered: explicit `event_share` and `causes` axes
   with `n_min`; the support label only as an extra restriction.
3. Replay tolerance? Answered: exact equality on every compared field, refuse otherwise.
4. Accept `placebo_mode="draw"`? Answered: yes; it stays descriptive under
   `placebo_draws={"permute"}`.
5. Subset `rho` on arm risks in PR 2? Answered: no, for now.
6. Simulated common cause in this row? Answered: yes, PR 3 after a reviewed design note.
7. Default grid? Answered: yes, with the `1x` point exactly `record.weight_floor`.
8. New: `continuous_survival_law.sample` (`tests/studies/continuous_survival_law.py:73-79`) has a
   `dependent_censoring` option but no treatment-share option. Recommended: PR 2 adds a
   `treated_share` option to the law module, so the law stays in one place.
