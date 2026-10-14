# X46 plan: repeated cross-fitting for longitudinal fits

Rev 1, 2026-10-14. Cloud session hmaaex. Code read at `cleverly-tmle` `bb7a0ce` (main after #296).
Every `file:line` anchor below is at that commit. Plans repo scratch: `_x46/` (probes cited in 5.9).

The roadmap row (`docs/roadmap.md:792-806`, milestone row `docs/roadmap.md:223`) asks for this:
point-treatment fits already repeat the fold draw and report the median over draws with the
split-adjusted median variance of Chernozhukov et al. (2018), Definition 3.3 and equation (3.14).
Longitudinal fits take `n_folds` only. X46 extends trajectory-level split provenance to repeated
fold draws for `LTMLE` and `SDR` and applies the same fixed-repeat rule. The contract keeps the
joint covariance of paired policy contrasts within each draw. Acceptance: (i) a witness that each
draw reproduces a single-draw fit, (ii) a mutation control that reuses one draw, (iii) a registered
study of the median and its variance.

Decisions already made and not reopened here: the aggregation is the median with the eq. (3.14)
variance; comparator parity counts as acceptance evidence when labelled; a missing comparator never
blocks the row; no backward compatibility; plans never enter `cleverly-tmle`; the best theoretical
option wins over study cost.

---

## 0. Sources read

| source | locator | what it gives | read? |
| --- | --- | --- | --- |
| Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey and Robins (2018), *Econometrics Journal* 21(1):C1-C68, DOI 10.1111/ectj.12097 | Section 3.4, Definition 3.3, eq. (3.14), Corollary 3.3 | the median point over S splits, the median of within-split variance plus squared split displacement, and the fixed-S validity of the resulting interval | **NOT READ BY ME.** The OUP and Wiley pages, the OUP PDF, the arXiv v7 PDF and two HTML renderings were all unreachable or truncated before Section 3.4 from this container (proxy 403 for curl; WebFetch text cut at Theorem 3.2, arXiv v7 p. 27). The locators above are the ones the repository records as read first-hand: `docs/references.md:217-222` ("Section 3.4 defines the coordinatewise median point. Equation (3.14) defines the median of the within-partition variance plus squared split displacement. Corollary 3.3 gives the fixed-repeat interval") and `src/cleverly/inference/influence.py:1136-1160`. Open question Q1 makes a reviewer read of the DOI version a precondition of implementation |
| arXiv:1608.00060v7 (same paper, preprint) | Definitions 3.1 (DML1) and 3.2 (DML2), pp. 23-24; Theorem 3.1 and Theorem 3.2 (variance estimator), pp. 24-27 | per-split linear expansion `sqrt(N)(theta_s - theta_0) = N^{-1/2} sum psi(W_i; theta_0, eta_0) + o_P(1)` with a leading term that does not depend on the split | read through p. 27 only (WebFetch). Preprint, so it supports the argument in 2.3 but is not cited for a published locator |
| DoubleML for Python, `doubleml/double_ml_framework.py` on `main` (GitHub, read 2026-10-14) | `DoubleMLFramework.__init__` (`_aggregate_coefs_and_ses`), `pvals` (median over repetitions, comment "Definition 4.2 https://arxiv.org/abs/1712.04802"), `confint(joint=True)` (per-repetition max-t quantile; `ci = np.median(self._all_cis, axis=2)`) | an independent implementation that aggregates repeated splits per repetition and takes coordinatewise medians of joint intervals. The body of `_aggregate_coefs_and_ses` was not shown, so I do not cite its variance rule | read through a WebFetch summary; not pinned. Cited only as design context in 2.5, never as acceptance evidence |
| zEpid at `16a0f96`, `zepid/causal/doublyrobust/crossfit.py:1602-1641` | the median point and variance for repeated cross-fit TMLE | the aggregation-level corroboration the point-treatment row already cites | **not re-read here**; cited by `docs/technical-reference/method-evidence/repeated-cross-fitting.md` |
| Repository code at `bb7a0ce` | every anchor in section 3 | the shipped behaviour this plan extends | read |

No other source is cited. The argument in section 2 uses only the per-draw expansion of the
already-shipped single-draw estimators plus standard steps (finite maximum, Slutsky, continuous
mapping, the delta method), which the roadmap's Eligibility table admits without a further source
(`docs/roadmap.md:328-372`).

---

## 1. Scope

### 1.1 What ships

`repeats=R` (integer, default 1) on the shared constructor `_SequentialEstimator.__init__`
(`src/cleverly/longitudinal/estimator.py:2988-3044`), so `LTMLE`, `SDR` and `IPSI` all take it, and
through `CrossFitting(repeats=R)` on the `CausalStudy` route (remove the row
`("cross_fitting", "repeats", "repeats")` from `_LONGITUDINAL_POINT_ONLY`,
`src/cleverly/methods.py:540-560`). A fit with `R > 1`:

| part | rule |
| --- | --- |
| draws | `R` independent complete fold draws, seeds from `CrossFitPlan(...).seeds()` (`src/cleverly/learners/crossfit.py:1425-1455`): `SeedSequence(random_state)` spawning for `R > 1`, `random_state` passed through for `R = 1`, a fresh seed per draw (`_fresh_seed`, `crossfit.py:1332-1343`) under `random_state=None`. Each draw is `random_partition(n, n_folds, cluster=..., seed=seed_r)` (`crossfit.py:1205`), grouped under `id=`. Each seed also reaches every learner (`resolve_learner(..., random_state=seed_r)`, so a Super Learner's inner folds redraw) and the pseudo learner, as `TMLE._resolve_learner` does (`src/cleverly/estimators/tmle.py:3046-3060`) |
| preflight | every draw is realized and passes `check_integrity`, `preflight_mechanism_support` and `preflight_terminal_outcomes` (today `estimator.py:3333-3367`) before the first learner of any draw, as `TMLE._repeat_draws` does (`tmle.py:2948-2995`) |
| per draw | the whole single-draw construction: mechanism (`fit_mechanism`, `estimator.py:3381`), SDR/IPSI training-fold mechanisms (`estimator.py:3403`), the recursion (`_run_recursion`, `estimator.py:3420`), and that draw's estimates from `_estimates`/`_msm_estimates` (`estimator.py:2756-2845`, `2912-2973`). Every in-fit contrast `ate_regimen[a vs ref]` is composed **inside the draw** from that draw's two fits, with curve `IC_a - IC_ref` (`estimator.py:2822-2843`). This is how the joint covariance of the paired contrast is kept: the draw's contrast variance carries `-2 cov(IC_a, IC_ref)` of the same draw |
| point | coordinatewise median of the per-draw points, per reported name (levels, contrasts, horizons, causes, MSM coefficients), via `median_estimates` (`src/cleverly/inference/influence.py:1136-1240`) |
| variance | `median_r { sigma_r^2 + (psi_r - psi_med)^2 }`, the same function. Ratios (from `ratio()`) on the log scale, as the function already does for `scale == "ratio"` |
| status | each parameter takes the **precedent** of its draws' statuses (`precedent_status`, `src/cleverly/_inference_status.py:380`) before the median. Reason in 2.6 |
| derived functionals | `contrast()`, `ratio()`, `rmst()`, `rmtl()` and `incidence_total()` (`estimator.py:1205`, `1280`, `1478`, `1582`, `1777`) are computed **per draw** from that draw's estimates, then combined by the same median rule. Median of the contrast per draw, never the contrast of medians |
| bands | a simultaneous band over the reported parameters (the shipped default `simultaneous=True`) uses the split-adjusted marginal SE and the median of the per-draw multiplier critical values (2.5). One multiplier stream is shared by all draws |
| result | `LongitudinalResult.repeats`: one `LongitudinalRepeat` per draw holding `folds`, `seed`, `fits`, `msm_fits`, `mechanism`, `fold_mechanisms`, `psi`. The existing fields `fits`, `mechanism`, `folds`, `fold_mechanisms`, `msm_fits` read through to draw 0, as `TMLEResult.nuisance` does (`src/cleverly/estimators/base.py:686-717`). New `n_repeats`, `split_plan`, `repeat_spread()` mirror `TMLEResult` (`base.py:715-800`) |
| provenance | `fold_fingerprint` over every draw in order (`src/cleverly/provenance.py:70-93`). For `R = 1` the digest is byte-identical to today's `fingerprint_array(folds.assignment)` (`estimator.py:3834`), because every `Folds.assignment` is `int64` (`crossfit.py:1187`, `1284`). `LongitudinalConfig` records `repeats`, and `describe()` (`estimator.py:946`) adds "median over R draws" |
| diagnostics | mechanism and stagewise diagnostics describe draw 1 and say so with `format_draw(REPORTED_DRAW, R)` (`src/cleverly/utils/text.py:46`, `src/cleverly/data/weighting.py:755`), as the point-treatment nuisance report does (`src/cleverly/validation/nuisance.py:548-552`). Score-equation rows are emitted per draw with a `[draw r]` suffix, as `src/cleverly/validation/score.py:592-677` does |
| sensitivity | `longitudinal_truncation_curve` (`estimator.py:4883`) replays every draw at each bound (`_refit_bound`, `estimator.py:4669`) and reports the median per bound. Every number-producing analysis follows all R draws, the point-treatment rule (`tmle.py:657-660`) |
| `R = 1` | bit-for-bit today's fit: same seed, same folds, same learner seeds, same digest. Enforced by tests (4.1) and by `tests/canonical/replay_committed.py replay` over every longitudinal study (7) |

Families covered: every design a single-draw cross-fitted `LTMLE`, `SDR` or `IPSI` fit accepts at
the implementation base: end-of-study, survival, competing risks, static, dynamic, stochastic,
MTP and incremental plans, MSM, weights, clusters (grouped draws), known mechanisms, and few-cluster
t references (marginal intervals only; the band is not built under a t reference, unchanged,
`estimator.py:3771-3774`). A design keeps the inference status it has with one draw.

### 1.2 What is refused, with the text

| composition | where | exception | text |
| --- | --- | --- | --- |
| `repeats` not an integer or below 1 | `_validate_settings` (`estimator.py:3046`) | `ValueError` | `repeats must be an integer of at least 1; got {value!r}. It is how many independent draws of the cross-fitting split the fit combines by their median.` |
| `repeats > 1` with `n_folds = 1` | `_validate_settings` | `ValueError` | `repeats above 1 needs n_folds of 2 or more. One fold fits every nuisance on every row, so there is no split to draw again. Set n_folds to 2 or more, or set repeats=1.` (`CrossFitting(enabled=False, repeats>1)` is already refused at construction, `methods.py:241-255`) |
| `repeats > 1` with `n_bootstrap > 0` | `_validate_settings` | `ValueError` | `n_bootstrap is not combined with repeats above 1. No registered study measures a bootstrap of the median over fold draws, and each replicate would refit R complete draws. Fit with repeats=1 for the bootstrap, or with n_bootstrap=0 for the split-adjusted median interval.` (Q4) |
| `result.covariance()` on `R > 1` | `LongitudinalResult.covariance` (`estimator.py:1188`) via `refuse_after_repeats` (`src/cleverly/exceptions.py:177-226`) | `CapabilityError` | `covariance() is not defined for median-combined repeats. No source this package has read gives a joint covariance rule for a coordinatewise median, and an elementwise median of covariance matrices need not be positive semidefinite. Use contrast() or ratio(), which apply per draw, or read each draw in result.repeats.` (Q1 reopens this if the DOI text gives a matrix rule) |
| any longitudinal option that merges after X46's base and has no repeat witness | a registry test (4.4) | test failure | the test names the option and asks for a per-draw witness or a refusal by name |

`split_plan=` stays refused on the longitudinal engine (`methods.py:551`). X46 records the plan
(`result.split_plan`); accepting one back is not in the row.

### 1.3 Out of scope

- The point-treatment `TMLEResult` refusals of `contrast()`, `ratio()` and bands under repeats
  (`base.py:996-1092`, `tmle.py:458-462`). Q2 asks whether X46 should harmonize them.
- A mean aggregation. The decision is median only.
- A longitudinal `split_plan=` input.
- Any change to the single-draw estimators, their statuses or their studies.

---

## 2. Theory

### 2.1 Estimand and identification

Unchanged from the single-draw fits: regimen means `E[Y^d]`, risks and incidences per horizon and
cause, their contrasts against the reference, MSM coefficients, and incremental plan values. Each
is identified by the sequential g-formula under sequential exchangeability, consistency and
positivity, as each single-draw row states. Repeating the split changes the estimator, never the
estimand.

### 2.2 Per-draw expansion

Fix `R`. Draw `r` uses fold assignment `B_r`, drawn from `(n, cluster labels, seed_r)` only, so it is
independent of the data given `n` and the cluster labels (`crossfit.py:1205-1217`). Conditional on
`B_r`, draw `r` is exactly the shipped single-draw estimator, so its validated expansion holds:

`psi_r - psi_0 = P_n D*(P_0) + Rem_r + o_P(n^{-1/2})`,

where `D*` is the efficient influence function of the target (the same for every draw) and `Rem_r`
is that estimator's second-order remainder: for `LTMLE` and `SDR` a sum over nodes of products of
outcome-regression and cumulative-mechanism errors; for `IPSI` the products of its training-fold
recursion (`estimator.py:4317-4330`). Each `Rem_r = o_P(n^{-1/2})` under the single-draw row's own
conditions. Nothing in X46 changes those conditions.

### 2.3 The median inherits the expansion

For each coordinate `j`, `min_r psi_{r,j} <= median_r psi_{r,j} <= max_r psi_{r,j}`, and the even-`R`
median (mean of the two central values) obeys the same bounds. With `R` fixed, `max_r |Rem_{r,j}|`
is `o_P(n^{-1/2})` (a finite maximum). So

`psi_med - psi_0 = P_n D*(P_0) + o_P(n^{-1/2})`, jointly over every coordinate.

This is the arXiv v7 per-split statement (Theorem 3.1, p. 25) applied to a finite set of splits. It
needs no new limit theorem. **Reading of the roadmap sentence** "the median does not inherit an
ordinary influence function": it holds as a finite-sample statement (no single curve represents
the median's split variability, and `median_estimates` stores the central draw's curve for marginal
diagnostics only, `influence.py:1147-1152`). It does not hold asymptotically at fixed `R`. The docs
in section 6 state it that way.

### 2.4 Variance

`sigma_med^2 = median_r { sigma_r^2 + (psi_r - psi_med)^2 }`. Each `sigma_r^2` is consistent for
`Var D*` (single-draw row). Each displacement `(psi_r - psi_med)^2 = (Rem_r - Rem_med)^2 =
o_P(n^{-1})`. So `n sigma_med^2 -> Var D*` and the Wald interval has asymptotic coverage `1 - alpha`.
The displacement term is the finite-sample split adjustment the source supplies. It is
nonnegative, and the median is monotone, so `sigma_med^2 >= median_r sigma_r^2` exactly (a witness,
4.2).

### 2.5 Vector targets, paired contrasts and bands

| object | rule | why |
| --- | --- | --- |
| in-fit contrast `ate_regimen[a vs ref]` | median of the per-draw contrast, variance by (3.14) on the per-draw contrast and its per-draw paired variance | the paired covariance of `a` and `ref` lives inside each draw. The contrast of medians would mix draws and lose that covariance. The median of differences is not the difference of medians (a witness, 4.2) |
| `contrast(f, names)`, `ratio()`, `rmst()`, `rmtl()`, `incidence_total()` | apply the single-draw delta method (`smooth_contrast`, `src/cleverly/inference/results.py:183`) to each draw's estimates, then the median rule on the derived scalar. A ratio is combined on the log scale | each draw's derived estimate is asymptotically linear with curve `grad f' D*` (delta method within the draw), so 2.3-2.4 apply to the scalar unchanged. This is the same estimator a fit would give if the functional had been an in-fit estimand |
| MSM coefficients | coordinatewise median of `beta_r`; (3.14) per coefficient; `contrast()` of coefficients per draw | 2.3 is coordinatewise. The projection is fitted inside each draw |
| `covariance()` | refused (1.2) | no matrix rule read; an elementwise median of PSD matrices can be indefinite |
| simultaneous band | `psi_med,j +- c_med * sigma_med,j`, with `c_r` the multiplier max-t critical value of draw `r` (`multiplier_critical_value`, `src/cleverly/inference/multiplier.py:405-520`, called with draw `r`'s curves and SEs and the fit's one multiplier seed) and `c_med = median_r c_r`. Ratios on the log scale | 2.3 gives the vector `psi_med` the joint limit `N(0, Omega)`. Each `c_r` is consistent for `c(Omega)` (the single-draw band's own justification), so `c_med` is too (median of finitely many consistent estimators). With `sigma_med,j / sigma_j -> 1`, Slutsky gives `P(max_j |psi_med,j - psi_0,j| / sigma_med,j <= c_med) -> 1 - alpha`. Standard steps only |

The band forks three ways. The choice is the third.

| option | finite-sample split adjustment | asymptotic level | verdict |
| --- | --- | --- | --- |
| refuse, as point treatment does (`tmle.py:1726-1732`) | none | none | weaker: a default longitudinal fit with two regimens has `simultaneous=True` and would raise |
| median of per-draw band endpoints (DoubleML's `confint(joint=True)` shape) | none: each endpoint ignores displacement, and the result is not centred at `psi_med` | exact | weaker: its marginal width can fall below the published marginal interval |
| `psi_med +- c_med sigma_med` | yes, through `sigma_med` | exact | **chosen**. It contains every marginal interval whenever `c_med >= z_{1-alpha/2}`, which holds because each `c_r >= z_{1-alpha/2}` for two or more parameters (a witness, 4.2) |

A conservative alternative exists: the majority-vote set of per-draw bands at level `1 - alpha/2` has
finite-`R` coverage `>= 1 - alpha` by Markov's inequality. It is valid without 2.3 but wider at every
`n`, and 2.3 holds under the single-draw conditions, so it is not chosen.

### 2.6 Status across draws

`median_estimates` raises on a mix of statuses (`influence.py:1196-1203`; invariant
`docs/architecture-invariants.md:159`). A longitudinal parameter status is data-dependent per draw:
`_parameter_status` stamps `constant_node_plugin` when a node regression of that draw is constant
(`estimator.py:2847-2864`), and one draw can hit it while another does not. Raising would stop a
legitimate fit. The chosen rule: re-stamp each draw's estimate with `precedent_status` over its
draws, then take the median. A parameter whose any draw omitted a node's variance withholds its
interval. The fit status (`_inference_status`, `estimator.py:2691-2729`) reads only cluster labels
and weights, so it is the same in every draw. The invariant row changes to state this (section 6).

### 2.7 Linear-remainder verdict

**Not exposed.** The repeat layer fits no regression or mechanism on an estimated index. It takes a
median of estimators each of which is the shipped single-draw estimator, and
`PLAN-SCREEN-LINEAR-REMAINDER.md` (rows X4, X19) records no exposure for the `LTMLE`, `SDR` and
`IPSI` intervals. The median's remainder is bounded by the per-draw remainders (2.3), so it is a
product remainder wherever the single-draw one is. Intervals ship exactly where the single-draw fit
ships them (both nuisances consistent at product rates, or a known mechanism), and every withholding
status carries over through 2.6. The study keeps estimated mechanisms in every positive cell (5.2),
so it sees any index term a future single-draw change might add.

---

## 3. Code

### 3.1 Files and interfaces

| file | change |
| --- | --- |
| `src/cleverly/longitudinal/estimator.py` | (a) `repeats: int = 1` in `_SequentialEstimator.__init__` (`2988-3044`) and `_validate_settings` (`3046-3093`); docstrings of `LTMLE` (`3898`), `SDR` (`4097`), `IPSI` (`4317`). (b) Split `fit` (`3173-3531`) into the draw-independent prefix (prepare, plans, tilts, known-mechanism preflight, scaler, bounds, replay recipe, horizons, MSM evaluation: `3291-3330`, `3342-3364`, `3415-3419`), a `_draws(prepared)` method that realizes and preflights all draws (replaces `_folds`, `3876-3895`; `R = 1` returns today's single draw), and `_fit_draw(prepared, folds, seed, ...) -> LongitudinalRepeat` (learner resolution at `seed`, mechanism, fold mechanisms, recursion, per-draw `_estimates`). (c) `_aggregate(draws)`: status precedence, `median_estimates`, bands by 2.5. (d) `_provenance` (`3801-3837`) takes all draws and uses `fold_fingerprint`. (e) `_pseudo_learner(seed)` in the base and the `SDR` (`4295`) and `IPSI` (`4561`) overrides. (f) `_warn_on_truncation` (`3691`) once over all draws, naming the draws that truncated. (g) `LongitudinalRepeat` dataclass; `LongitudinalResult` (`979-1124`) gains `repeats`, `n_repeats`, `split_plan`, `repeat_spread()`; `fits`, `mechanism`, `folds`, `fold_mechanisms`, `msm_fits` become read-through properties to draw 0. (h) `covariance` refuses (1.2); `contrast`, `ratio`, `rmst`, `rmtl`, `incidence_total` route through a per-draw helper. (i) `summary` (`2175`) prints the coordinatewise note and the split-noise lines that `TMLEResult.summary` prints (`base.py:1602-1625`). (j) `_refit_bound` (`4669`) and `longitudinal_truncation_curve` (`4883-5008`) loop over draws; `_fitted_replay_matches` (`4781`) checks every draw |
| `src/cleverly/inference/influence.py` | a public helper `median_derived(per_draw, function)` beside `median_estimates` (`1136`), and `median_bands(per_draw, combined, *, alpha, n_replicates, kind, random_state, cluster)` beside it or in `multiplier.py`. Both are family-neutral, so Q2 can reuse them |
| `src/cleverly/estimators/base.py` | move the body of `repeat_spread` (`719-800`) into a shared function both results call. No behaviour change on point treatment |
| `src/cleverly/methods.py` | delete the `repeats` row of `_LONGITUDINAL_POINT_ONLY` (`549`) and its comment count ("All 18 settings", `540`); pass `cross.repeats` in the longitudinal branch (`740-760`); `SDRMethod` (`1021`) and `IPSIMethod` (`1105`) inherit it. `CrossFitting.repeats` docstring (`188-190`) names longitudinal fits |
| `src/cleverly/validation/longitudinal.py` | `_longitudinal_stagewise` (`567`), `_longitudinal_nuisances` (`906`), `_treatment_report` (`843`): draw-1 description with `format_draw`; `_longitudinal_scores` (`757`) and `_longitudinal_msm_scores` (`720`): per-draw rows with the `[draw r]` suffix; repeat-spread rows from the shared helper, as `validation/nuisance.py:991-1012` |
| `src/cleverly/assessment.py` | the longitudinal replay route (`1193-1201`) reads per-draw recipes; capability rows (`394-455`) unchanged except the interpretation text of `truncation_curve` ("the median over draws at each bound") |
| `src/cleverly/estimators/serialize.py` and `LongitudinalResult.save` (`estimator.py:1869`) | persist `repeats`. No migration |
| `src/cleverly/exceptions.py` | no change; `refuse_after_repeats` is reused |

### 3.2 Order inside `fit`

1. Everything that reads no split (unchanged order and refusals).
2. `_draws`: seeds, partitions, `check_integrity`, both preflights, for every draw.
3. For each draw, `_fit_draw`. Draws run sequentially. `n_jobs` keeps its meaning inside a draw;
   no nested pool (AGENT-BRIEF "Cores").
4. `_aggregate`, `LongitudinalConfig`, warnings on the aggregated estimates (`_warn_parameter_statuses`,
   `_warn_parameter_space`), bands, result.

---

## 4. Tests

New file `tests/unit/test_longitudinal_repeats.py`, modelled on `tests/unit/test_repeated_crossfit.py`.
Fixtures: the discrete law `tests/discrete_law_longitudinal.py` (`law.CellMeans` everywhere, `n` about
2,000), and the incremental law `tests/discrete_law_longitudinal_incremental.py` for `IPSI`.

### 4.1 Identity and draw witnesses (acceptance item i)

| test | asserts |
| --- | --- |
| `test_one_repeat_is_bit_for_bit_today` | for `LTMLE`, `SDR`, `IPSI`, an MSM fit, a survival fit and a clustered fit: `repeats=1` equals a golden record captured at the implementation base before the refactor (psi, std_error, IC digest, fold digest), `rtol=1e-12` for floats, equality for digests |
| `test_each_draw_reproduces_a_single_draw_fit` | for each estimator, draw `r` of a `repeats=3` fit equals `cls(..., repeats=1, random_state=seeds[r])` field for field: folds, psi of every name, IC, mechanism predictions, fold mechanisms |
| `test_every_draw_gets_its_own_split_and_seed` | three distinct assignments, three distinct seeds, seeds equal `CrossFitPlan(...).seeds()` |
| `test_every_draw_resolves_learners_at_its_seed` | monkeypatch `resolve_learner`; the four learner slots and the pseudo learner see `seed_r` in draw `r` |
| `test_all_draws_preflight_before_any_learner` | a sample whose third draw fails `preflight_mechanism_support`; `fit_mechanism` is never called |
| `test_grouped_draws_keep_clusters_whole` | with `id=`, every draw passes `check_integrity` and differs |
| `test_provenance_covers_every_draw` | `provenance.fold_fingerprint == result.split_plan.fingerprint`, and changes when one draw changes |
| `test_read_through_fields_are_draw_zero` | `result.fits is result.repeats[0].fits`, and likewise for the other four |

### 4.2 Aggregation witnesses (nonzero by construction)

| test | asserts | can vanish at truth? |
| --- | --- | --- |
| `test_point_is_the_median_of_draws` | every reported name | no |
| `test_variance_is_median_within_plus_displacement` | equals the formula on `result.repeats`; and `> median_r sigma_r^2` on a fit whose draws differ (displacement nonzero) | the displacement vanishes when draws agree. The fixture uses `n = 500` and two folds so draws differ by at least `1e-4` in psi; the test asserts that gap first |
| `test_contrast_is_median_of_paired_draw_contrasts` | `ate_regimen[always vs never]` equals the median of the per-draw contrasts **and** differs from `median(ey_always) - median(ey_never)` on the fixture (asserted gap `> 1e-8`) | yes; the asserted gap is the nonzero witness |
| `test_contrast_variance_keeps_the_paired_covariance` | each draw's contrast variance equals `var(IC_a - IC_ref)/n` and differs from `var(IC_a)/n + var(IC_ref)/n` | yes; asserted gap |
| `test_ratio_is_per_draw_on_the_log_scale` | `ratio()` on `R = 4` (even) equals `exp` of the mean of the two central per-draw log ratios, and differs from the ratio-scale median | for odd R the two scales commute, so the witness uses even R |
| `test_rmst_and_contrast_apply_per_draw` | `rmst()` and `contrast()` equal the median of per-draw results | yes; asserted gap from the functional of the medians |
| `test_msm_coefficients_median_coordinatewise` | per coefficient | no |
| `test_band_uses_split_adjusted_se_and_median_critical_value` | band half-width `== c_med * sigma_med,j`; `c_med == median(c_r)`; the three `c_r` differ; each band contains its marginal interval | the `c_r` gap is asserted |
| `test_status_is_the_precedent_of_the_draws` | synthetic per-draw estimates: one draw `constant_node_plugin`, two `influence_curve` → the combined parameter is `constant_node_plugin` and supplies no interval | nonzero by construction |
| `test_median_of_monotone_curves_is_monotone` | if every draw's risk curve is nondecreasing, so is the reported one | property, exact |
| `test_truncation_curve_follows_every_draw` | each bound's row equals the median of per-draw replays | yes; asserted gap from draw 0's replay |
| `test_score_rows_cover_every_draw` | one `[draw r]` row per node and draw | no |
| `test_repeat_spread_is_the_sd_of_draws` | log scale for a ratio, `nan` on a non-finite draw, raises on `R = 1` | no |

### 4.3 Mutation controls (acceptance item ii)

Run each by source mutation with the backup-and-sha256 rule (AGENT-BRIEF "Source mutations"). Each
must turn at least one named test red. The progress file records the result.

| mutation | must fail |
| --- | --- |
| M1 **reuse one draw**: every draw uses draw 0's assignment and seed | `test_every_draw_gets_its_own_split_and_seed`, `test_variance_is_median_within_plus_displacement` (displacement zero), and in the study the `repeat_stability` cell (ratio exactly 1, 5.3) |
| M2 contrast of medians in place of median of contrasts | `test_contrast_is_median_of_paired_draw_contrasts` |
| M3 drop the displacement term | `test_variance_is_median_within_plus_displacement` |
| M4 combine ratios on the ratio scale | `test_ratio_is_per_draw_on_the_log_scale` |
| M5 learners keep `self.random_state` in every draw | `test_every_draw_resolves_learners_at_its_seed` |
| M6 status of draw 0 only | `test_status_is_the_precedent_of_the_draws` |
| M7 band from draw 0's critical value and SE | `test_band_uses_split_adjusted_se_and_median_critical_value` |
| M8 preflight inside the draw loop | `test_all_draws_preflight_before_any_learner` |
| M9 truncation replay of draw 0 only | `test_truncation_curve_follows_every_draw` |

### 4.4 Refusals and composition registry

- One pre-fit test per row of 1.2, pinning type and message.
- `test_every_longitudinal_option_has_a_repeat_witness`: a table of every `LTMLE`, `SDR`, `IPSI`
  constructor and `fit` keyword, each mapped to a witness test name or a refusal. Introspection of
  the signatures makes a new keyword (X32a horizons, X33 options, X14 parts) fail until it is
  mapped.
- `CausalStudy` route: `CrossFitting(repeats=3)` with a `LongitudinalTreatment` reaches the engine;
  `tests/unit` method-translation tests drop `repeats` from the refused list.
- Serialization round trip of a repeated result.

---

## 5. Study

Slug `longitudinal-repeated-crossfit`; modules `tests/studies/longitudinal_repeated_crossfit.py` and
`tests/studies/longitudinal_repeated_crossfit_properties.py`; artifacts
`tests/canonical/longitudinal_repeated_crossfit/`; page
`docs/technical-reference/method-evidence/repeated-cross-fitted-longitudinal.md`. Python only.
`draw_and_fit` returns `replication.PhaseResult` (`tests/unit/test_study_drivers.py`). The property
module declares the 0.01 property-phase failure bound the recent modules use. Publication policy
`reporting`, with owner `X46-finite-sample` declared in the declaration commit (red-cell rule).

### 5.1 Laws, all with exact truth

| law | source | truth | nuisances (estimated in every positive cell) |
| --- | --- | --- | --- |
| D (discrete end-of-study, two decisions, censoring) | `tests/discrete_law_longitudinal.py` (`law.PROBS`, `law.TRUTH`, `law.eif`), sampled with `ltmle_crossfit_properties.sample` | closed form over the finite support | `law.CellMeans` for outcome, pseudo-outcome, treatment and censoring: saturated, so correctly specified, and refit in every fold of every draw |
| I (incremental, three nodes) | `tests/discrete_law_longitudinal_incremental.py` `LAW_A`, plans `constant_plans(law.DELTAS)`, fit by `longitudinal_incremental_common.fit` | `law.truth` | `CellMeans` everywhere (X19 plan 3.5); the fallback-read bound of `longitudinal_incremental_common.fallback_bound` is asserted below 0.1 SE in the design test |
| S (survival, three horizons) | the survival law of `tests/discrete_law_longitudinal_incremental.py` (`_law_d`, static `arm` plans) | `law.truth(..., horizon=k)` | `CellMeans` |
| C (clustered) | the law X25 registered for `clustered-crossfit-ltmle` (`tests/studies/clustered_longitudinal_laws.py`) at a cluster count above `FEW_CLUSTER_THRESHOLD`, so the normal reference applies | that law's oracle | as in X25's positive cell |
| M (MSM) | law D with `law.MSM_REGIMEN_DESIGN` (`discrete_law_longitudinal.py:264`) | `law.msm_coefficients` | `CellMeans` |

The implementer confirms S and C exist on the base with exact truth before the declaration. If
either needs a new oracle, the design test checks it against a 1e6-row Monte Carlo at 5 MC SE.

### 5.2 Cells

`R_draws = 3`, `n_folds = 5`, `learner_folds = 2`, `n = 2,000` unless stated.

| family | cells | role | gate |
| --- | --- | --- | --- |
| primary (1,600 replications) | D: `LTMLE` and `SDR`, names `ey_regimen[never, always, treat_if_l2]`, `ate_regimen[always vs never]`, `ate_regimen[treat_if_l2 vs never]`, and the derived log `rr` (always over never); I: `IPSI`, three plan values and two contrasts; S: `LTMLE` risks and risk differences at horizons 1-3; C: `LTMLE` static contrast; M: `LTMLE` MSM coefficients | positive | the shared bias, coverage-floor and SE-ratio-sanity verdicts |
| `interval_calibration` | D-LTMLE static, D-LTMLE dynamic, D-SDR static, D-SDR dynamic, I `odds x2 vs natural course`, I `odds x0.5 vs natural course`, S risk difference at horizon 3, C static contrast, M slope coefficient (9 cells) | positive | SE-ratio 99% bootstrap interval in [0.93, 1.07] and coverage 99% interval in [0.92, 0.98] |
| `interval_calibration` controls | `shrunken_se_control` (reported SE times 0.70) per law, read off the same fits | control | must fail. Exact-law power about 1: the SE ratio sits at 0.70, outside 0.93 by more than 6 interval half-widths at 3,200 rows |
| `simultaneous_coverage` | `joint_cells(label)` (`tests/studies/evidence/simultaneous.py`) for D-LTMLE, D-SDR (5 names each), I-IPSI (5 names), S (6 names), M (coefficients); read off the calibration fits with `simultaneous=True` | band positive; `pointwise_joint_control` control | band joint coverage interval in [0.92, 0.98]. The control must fall below 0.92. Law D's exact-law joint coverage of pointwise 95% intervals over the 5 names is **0.822** (`_x46/joint_probe.log`, from `law.eif`), and the max-t critical value is 2.50, so the control fails with power about 1. The design test computes this Gaussian orthant probability for every label and declares only labels whose control power is at least 0.90 |
| `repeat_stability` | one fixed law-D sample (n = 2,000) for `LTMLE` and `SDR`, one fixed law-I sample for `IPSI`; 400 paired fold-seed trials each: `three_repeats` vs `one_repeat_control` (the first seed the three-repeat plan derives, asserted to reproduce draw 0) | positive and control | paired spread-ratio 99% bootstrap upper endpoint below 1, as `repeated_crossfit_properties.py:199-232`. Expected ratio about 0.67 (median of three conditionally independent draws). Under M1 the ratio is exactly 1 and the cell fails |
| `root_n_and_efficiency` and `root_n_rate` | D-LTMLE and D-SDR static contrast at n = 1,000, 2,000, 8,000, 800 replications each | positive | the shared ladder verdicts, slope band [-0.625, -0.375] excluding -0.25 |

Why no double-robustness, type-I or targeting-necessity family: those are properties of the
single-draw estimator, registered in `canonical-ltmle-crossfit`, `longitudinal-sdr` and the IPSI
studies. The repeat layer changes the aggregation only, and the calibration family's
deliberately-invalid control satisfies `docs/development/method-benchmarking.md:221-226` for the
coverage claim.

### 5.3 The repeat-stability control and the failure each control targets

| control | failure it targets |
| --- | --- |
| `one_repeat_control` | a repeat layer that does not reduce split noise: reused draws (M1), the same seed per draw, or a median of identical copies |
| `shrunken_se_control` | a calibration gate too wide to see a 30% SE error |
| `pointwise_joint_control` | a band gate that a pointwise interval would also pass |
| ladder slope exclusion of -0.25 | a median that converges slower than root n |

The displacement share `median_r (psi_r - psi_med)^2 / sigma_med^2` is published per calibration
cell as a reported column, not gated. The timing probe measured the split SD at 0.18 SE (n = 2,000)
and 0.08 SE (n = 8,000) on law D (`_x46/timing_probe.log`), so the share is about 3% at n = 2,000.
A gate on it would have no power; 4.2 and 4.3 carry the exact check.

### 5.4 Replications and pass probability

Calibration family of 9 cells. A simulation of the gate under perfect calibration
(`_x46/passprob.py`, `_x46/passprob.log`; normal estimates, reported SE with 3% spread, the gate's
own bootstrap and Clopper-Pearson intervals, 4 correlated cells as LTMLE/SDR x static/dynamic with
correlation 0.99 and 0.5) gives family-wise pass probability 0.943 at 2,400, 0.957 at 2,800, 0.987
at 3,200, 0.997 at 3,600. With 9 cells, of which the I, S, C and M cells are less correlated,
**declare 3,600 provisionally**. The design test applies the arm-pooled predictive rule (smallest
multiple of 400 giving family-wise pass probability at least 0.95, computed from the smoke's
pooled kurtosis and cross-cell correlations) and may raise it, never lower it below 3,200. Every
single cell then passes at about 0.99 or more, above the 0.90 floor. The coverage leg never binds
at these sizes: at 3,600 rows the 99% interval half-width is 0.0094 against a band of plus or
minus 0.03.

Joint band cells use the same rows, so their size is the calibration size. At 3,600 the band
coverage interval half-width is about 0.0094, so a band with true joint coverage in [0.930, 0.970]
passes with probability at least 0.95.

Root-n ladder: 800 per rung (the shared ladder budget; the slope interval and coverage floor are
not calibration-band gates). Repeat stability: 400 trials, power about 1 at an expected ratio of
0.67 (the point-treatment cell measured 0.635 with interval 0.564-0.715 at 400 trials,
`repeated-cross-fitting.md`).

Power cells: none, because no type-I cell is declared.

### 5.5 Comparator

None. The pinned `lmtp` 1.5.4 (`tests/studies/canonical_ltmle_crossfit.py:32-35`) and `npcausal`
runners accept a supplied fold list through the repository's adapters
(`tests/canonical/lmtp_crossfit_adapter.R:80-171`, `tests/canonical/npcausal_ipsi_adapter.R:5-8`).
Per-draw parity with them is therefore the existing evidence of `canonical-ltmle-crossfit`,
`longitudinal-sdr` and `longitudinal-incremental` for any fold draw. Neither adapter passes a
repeat or aggregation option, and I did not audit the pinned packages for one; the implementer
greps the pinned tarballs before the declaration and records the result on the page. Running them
once per draw and applying this package's median would compare the aggregation with itself, so it
is not acceptance evidence. DoubleML aggregates DML models (2.5 context), not these estimators. The
study writes the zero-row equivalence artifact and the page states the absence.

### 5.6 Declared red-cell reading (declared before the run)

AGENT-BRIEF "Reading a red calibration row": a red calibration or band row is finite-sample only
when its SE-ratio 99% interval contains 1, its coverage is consistent with 0.95, and the diagnosis
finds no defect. Diagnosis compares the same cell's single-draw `one_repeat_control` rows (the
draw-0 estimate and SE, recorded in every calibration replicate as extra columns) with the median
rows. A red median row whose draw-0 row is equally red belongs to the single-draw estimator and its
owner row; a red median row whose draw-0 row is green is a defect suspect in the repeat layer. A red
control (passes when it should fail) is a design defect and is fixed before any rerun. Margins,
sizes and laws never move after a verdict.

### 5.7 Phases and where they run

| phase | R? | where |
| --- | --- | --- |
| design test, smoke (`--replicates 20`), declaration | no | cloud |
| primary, one invocation per law | no | cloud, saved per law |
| properties, one invocation per family | no | cloud, saved per family; `--skip-properties` reuses committed property artifacts for the final assembly |

Cloud containers restart, so each part writes its own artifact before the next starts. If
`tests/canonical/regenerate.py` cannot run one family alone, the property module exposes a
`--family` switch that writes a part file, and an assembly step merges the parts in declared order.
Nothing goes to the local queue.

### 5.8 Budget (measured on this machine, 4 vCPU, single-threaded BLAS)

Per draw-fit CPU seconds from `_x46/timing_probe.log` and `_x46/ipsi_probe.log` (medians of 6 and
4 fits): `LTMLE` 0.074 at n = 2,000 and 0.178 at 8,000; `SDR` 0.126 and 0.380; `IPSI` 0.350 and
1.308. Laws S, C, M were not timed; 0.35 s per draw is assumed and the smoke measures them.

| phase | fits | CPU-h |
| --- | --- | --- |
| primary, 1,600 x 3 draws | D 960 s, I 1,680 s, S/C/M 5,040 s | 2.1 |
| calibration and bands, 3,600 x 3 draws, +10% for bands | D 2,160 s, I 3,780 s, S/C/M 11,340 s | 5.3 |
| repeat stability, 400 x 4 draw-fits | 880 s | 0.25 |
| ladder, 800 per rung x 3 draws | 2,160 s | 0.6 |
| **total** | | **about 8.3 CPU-h; plan for 12 (range 8-25)** |

At 4 workers that is about 3 to 4 hours of wall time, in parts. If the smoke projects more than 40
CPU-hours, the implementer reports before the declaration; sizes never shrink.

---

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/longitudinal-tmle.md` | a "Repeated fold draws" subsection: the rule, per-draw contrasts, the band rule, the status precedence, the diagnostics that describe draw 1, the refusals |
| `docs/technical-reference/cv-tmle.md` (repeat rule at lines 125-145) | extend to longitudinal fits; state the 2.3 reading of the median's expansion; record that point-treatment fits still refuse post-fit contrasts and bands (unless Q2) |
| `docs/technical-reference/scope-and-refusals.md` (rows at 139, 359) | the four refusals of 1.2 |
| `docs/technical-reference/inference.md` | the band under repeats |
| `docs/technical-reference/evidence.md` | the instrument row for the repeated longitudinal estimands and what no instrument sees (the displacement share is not gated) |
| `docs/technical-reference/index.md` (cross-fitting row, line 37) | add the new study |
| `docs/technical-reference/method-evidence/repeated-cross-fitted-longitudinal.md` | new, generated by `python -m tests.studies.evidence.document --slug longitudinal-repeated-crossfit` |
| `docs/technical-reference/method-evidence/repeated-cross-fitting.md` | the limitation row "The scientific scope is point treatment" links the new page |
| `docs/technical-reference/method-evidence/validation-grid.md` and the red-cell ledger | generated rows |
| `docs/user-guide/methods-learners.md` (129-132, 248) | longitudinal fits accept `repeats` |
| `docs/user-guide/results-assessment.md` (212-230) | repeat spread on a longitudinal result |
| `docs/architecture-invariants.md:159` | the status-precedence rule for longitudinal draws |
| `docs/references.md:217` | the Chernozhukov entry names the longitudinal use; corrected locators if Q1 finds any |
| `docs/roadmap.md` | delete the B4 row (`223`) and the X46 details (`792-806`). No other page links `#x46-...` at `bb7a0ce` (grep) |
| numpydoc | `LTMLE`, `SDR`, `IPSI` `repeats` parameter; `LongitudinalResult` `repeats` field; `CrossFitting.repeats` |

Then `python -m tests.prose`, judge each finding, `python -m tests.prose --update`, and `nox -s docs`.

---

## 7. Order of work and dependencies

| step | work | gate |
| --- | --- | --- |
| 0 | Q1 source read by the reviewer | locators confirmed or corrected |
| 1 | wait for X32a (hk5ncx) and X19 (790g2z) to merge; branch from that main | both touch `estimator.py` heavily |
| 2 | capture golden `R = 1` records at the base (4.1) | committed as a unit fixture |
| 3 | refactor `fit` into prefix, `_draws`, `_fit_draw`, `_aggregate` with `R = 1` only | golden test plus `python -m tests.canonical.replay_committed replay` on every longitudinal study, exact on this machine (`--rtol 0`) |
| 4 | `repeats`, aggregation, bands, result API, refusals | 4.1-4.2 |
| 5 | consumers: validation, truncation curve, assessment, serialization, `CausalStudy` | 4.2, 4.4 |
| 6 | mutation controls M1-M9 | each turns its test red |
| 7 | study modules, design test, smoke, declaration, cloud run in parts | 5 |
| 8 | docs, prose ledger, roadmap edit, fast suite, `nox -s docs` | CLAUDE.md handoff |

Merge-conflict risk (`TRACKER.md` at this session):

| row | status | shared files | risk |
| --- | --- | --- | --- |
| X32a repeated-outcome curves | implementing, study running | `estimator.py` (`fit`, `seed_carried`, horizons, result API), `sequential.py` | high. Go after it |
| X19 IPSI part a | study S1 running | `estimator.py` (IPSI), `ipsi.py`, the incremental test helpers law I reuses | high. Go after it |
| X33 fitting options d, e, j | implementing, waiting on X22 | `LTMLE.__init__`, `sequential.py` | medium. The registry test (4.4) forces a repeat witness for each new keyword |
| X14 hazard and monotone survival | implementing | `estimator.py` survival path, `curve()` | medium. Its monotone projection composes per draw; the registry test enforces a witness |
| X22 targeting options | waits on X32 | `LTMLE` targeting | medium, later |
| X39 three to five decisions | not started | studies only | low |

No dependency on X38-X45.

---

## 8. Open questions, each with a recommended answer

| # | question | recommendation |
| --- | --- | --- |
| Q1 | I could not read the DOI version of Chernozhukov et al. (2018). Does Section 3.4 state Definition 3.3 and eq. (3.14) as written in `docs/references.md:217`, and does it define the vector or matrix median? | Make a reviewer read of the published Section 3.4 a precondition of step 3. If eq. (3.14) is stated for a variance matrix with a defined median, revisit the `covariance()` refusal. If the text differs from the repository record, fix `references.md` in the same change |
| Q2 | Should X46 also lift the point-treatment refusals of `contrast()`, `ratio()` and bands under repeats, using the same per-draw and median-critical-value helpers? | Yes, as X46 part (b) after part (a) merges: the theory in 2.3-2.5 does not depend on the family, the helpers are shared, and the two families would otherwise expose opposite contracts. It adds one joint cell and one derived-ratio cell to the `repeated-crossfit-tmle` property phase and regenerates only that phase. If the orchestrator keeps X46 longitudinal-only, `cv-tmle.md` states the asymmetry and its reason |
| Q3 | `IPSI` is not named by the row. Include it? | Yes. It shares `_SequentialEstimator.fit`, it is a cross-fitted one-step estimator (the DML setting itself), and refusing it would be an arbitrary hole. Sequence X46 after X19 merges |
| Q4 | Bootstrap with `repeats > 1`: refuse, or attach as a non-inferential diagnostic? | Refuse (1.2). An unvalidated interval is not shipped, and a diagnostic that costs R x B fits has no reader. Revisit when a study measures it |
| Q5 | Which `R` does the study use? | 3, matching the point-treatment row, so the stability ratios are comparable. The API default stays 1 |
| Q6 | Status precedence changes an architecture invariant (`architecture-invariants.md:159`). Accept? | Yes. The alternative, raising, stops valid fits whose constant-node status differs between draws, and the precedence rule withholds rather than publishes |
| Q7 | Compositions outside the five study laws (weights, competing risks, MTP, known mechanisms, few-cluster t): ship or refuse under repeats? | Ship, with the status the single-draw fit gives. The aggregation is family-neutral and is validated on five designs; each single-draw composition is validated by its own row. The new page lists them as not covered by this study |
| Q8 | The roadmap sentence "the median does not inherit an ordinary influence function" | Keep the decision, correct the reading in the docs as in 2.3: finite-sample, not asymptotic at fixed R |
