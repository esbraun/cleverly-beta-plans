# Fix-2 plan: a per-coordinate Student t reference for the simultaneous band

Rev 1, 2026-11-12. Code read at cleverly-tmle `11367449` (main, the merge of #629, the Wave 2
default band). Every `file:line` below is at that commit. The diagnosis this plan rests on is
`rows/Fix-2/diagnosis.md` (same directory; scripts in `diag/`). Sources are only those read
first-hand in `rows/Fix-3/sources.md` and `band-finite-sample-sources.md`; anything else is marked
**unread**. **[derivation]** marks this plan's own reasoning, **[guess]** a guess, **[estimate]** a
number not yet measured.

## Summary

| item | content |
| --- | --- |
| the cells | `default-simultaneous-bands`: `categorical_ltmle__simultaneous_band` (0.9333, 99% CP 0.9191 to 0.9458) and `cde_z0__simultaneous_band` (0.9267, 0.9119 to 0.9397); `canonical-stratified-tmle`: `strata__simultaneous_band` (0.9337, 0.9196 to 0.9462), carried for Fix-3. The other cells TRACKER row 46 lists passed in Wave 2 and left the owner |
| why they are red | not the error-SE coupling of the six-regimen cell, which the logit scale already removed. In every cell each coordinate's tail beyond the band's critical value is 1.3 to 1.5 times its nominal mass. Two of the cells are driven mostly by an SE level 2.6 to 2.8% low, and `strata` by heavy tails of the estimates themselves on its low-Kish coordinates. No defect was found (diagnosis section 2) |
| what ships | an opt-in band option `band_reference="t"`. The multiplier critical value `c` is unchanged; coordinate `j` is banded at `c_j = F_{t, nu_j}^{-1}(Phi(c))`, with `nu_j = max(Kish_j, 5)` and `Kish_j = (sum_i d_ij^2)^2 / sum_i d_ij^4` of the centred curve the multiplier draws from. The default stays `band_reference="normal"`. Support licenses the option only on rows whose study cells pass |
| what it does on the red cells (post hoc, diagnostic) | 0.9421, 0.9458 and 0.9437 on the committed seeds (diagnosis section 4). The rule was chosen on those seeds |
| registered study | `band-t-reference`, its own seed stream. A salted 800-replicate pilot plans R. Cells: the three shapes at n = 2,000 and at n = 8,000, two cross-fitted shapes, two high-Kish green shapes (one unbounded), and the `longitudinal-sdr` six-regimen fit as the other law. Each low-Kish cell has a paired normal-reference control with a gain floor. R comes from the arm-pooled predictive rule, planned at 4,000 a cell [estimate]. About 15 CPU-h [estimate] |
| pointwise intervals (Fix-3) | unchanged by this row. The df function is shared, so Fix-3 can use the same rule. The diagnosis supports logit-scale pointwise intervals for bounded estimates first and the t reference second (section 5.4) |
| decisions for Eric | D1 option first or default flip; D2 whether the red-cell owner closes on the option's study; D3 the df rule; D4 the floor (section 8) |

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| cleverly-tmle code and tests | the anchors in section 3 | current band, SE and support behaviour | read here |
| committed artifacts | `tests/canonical/default_bands/`, `tests/canonical/tmle3_stratified/` (`property-replicates.parquet`, `properties.csv`), `tests/canonical/band-rerun-plan.json`, `tests/canonical/band-rerun-decision.json` | every committed number quoted | read here |
| `rows/Fix-2/diagnosis.md` | sections 1 to 5 | the decomposition, the screening, the sizing numbers | written here |
| `rows/Fix-3/sources.md` | Verdict; sections 2, 5a, 5b, 6, 7, 11 | Satterthwaite t references with a working-model df (Bell and McCaffrey 2002, published; Imbens and Kolesar 2016, NBER WP; Fay and Graubard 2001, author copy; Pustejovsky and Tipton 2018, arXiv v2); "feasible Welch" df from realised terms is noisy and conservative (Bell and McCaffrey §4; Imbens and Kolesar §2-3); trouble below about 4 to 5 df (Bell and McCaffrey, Discussion; Pustejovsky and Tipton §3.1); coverage set by the count of contributing units (Rothe 2017, IZA DP 8758); CCK bounds vacuous at this size (§11) | first-hand by the local research thread |
| `band-finite-sample-sources.md` | sections 1 to 7 | CCK 2013 Theorems 3.1 and 3.2, CCK 2017 Corollary 4.2: first-order validity of multiplier critical values for a max over a fixed family; BCD 2001/2002 on the logit and arcsine intervals; Hall (1986, 1988) on two-sided percentile-t orders; no source analyses a max with the SE re-estimated per resample | first-hand by the local research thread |
| Pipper, Ritz and Bisgaard (2012), *JRSS C* 61(2):315-326 | none | per-model df in a max over models | **unread; requested** |
| Hothorn, Bretz and Westfall (2008), *Biometrical Journal* 50(3):346-363 | none | multivariate-t max-t calibration with one df | **unread; requested** |
| Hall (1988), *JRSS B* 50(1):35-45; Hall (1992), *The Bootstrap and Edgeworth Expansion*, §2.6, §3.6 | none | symmetric percentile-t orders; the two-sided Edgeworth term | **unread; requested** |
| van der Laan (2017), arXiv:1708.09502 | abstract only | finite-sample intervals for HAL-TMLE | **unread; requested** |
| Tran et al. (2023) Appendix B; Fay and Graubard (2001) Appendix A | none | bootstrap consistency; the `B` matrices of the df | **unread; requested** |

No source derives a df for an influence-curve estimator, and no source gives a t-calibrated
simultaneous band for one. The plan claims only first-order validity on theory (section 2.3). Its
finite-sample claim rests on the registered study alone, and says so.

## 1. Scope

### 1.1 What ships

1. **`band_reference`**, a new keyword with values `"normal"` (default, the shipped band) and
   `"t"`, on `simultaneous_bands`, `median_bands` and every estimator that already takes
   `band_scale` and `multiplier_kind`: `TMLE` (`src/cleverly/estimators/tmle.py:1150-1152`,
   `:1217-1219`, used at `:2351-2359`), `LTMLE` (`src/cleverly/longitudinal/estimator.py:6333`,
   and the repeated path at `:5879`), the structural fits (`src/cleverly/longitudinal/structural.py:1869`),
   and `CausalStudy` re-banding (`src/cleverly/study.py:2998`). Every other estimator that builds a
   band through these functions inherits the keyword through its existing options. Section 3
   lists each call site.
2. **The `t` band.** For a band over estimates `1..k` the critical value `c` is computed as now
   (`multiplier_critical_value`, `src/cleverly/inference/multiplier.py:429`). Each estimate gets
   `c_j = F_{t, nu_j}^{-1}(Phi(c))`: the same two-sided tail `2(1 - Phi(c))` on its own Student t
   reference. The band of estimate `j` is the shipped band with `c_j` in place of `c`, on the same
   scale (`_band_endpoints`, `multiplier.py:809`). Section 2.1 defines `nu_j`.
3. **What a band reports.** `SimultaneousBands` (`multiplier.py:266-305`) gains `reference`
   (`"normal"` or `"t"`), `reference_df` (estimand to `nu_j`, empty for `"normal"`) and
   `critical_values` (estimand to `c_j`). `critical_value` keeps meaning `c`. The summary prints
   the df column and marks a df the floor raised.
4. **Support.** `BandOption` (`src/cleverly/_support.py:123`) becomes a triple
   `(multiplier_kind, band_scale, band_reference)`. `DEFAULT_BAND_OPTION`
   (`_support.py:127`) becomes `("mammen", "logit", "normal")`. A support row lists
   `("mammen", "logit", "t")` only where every band cell `BAND_CELLS` maps to it from this row's
   study passes; elsewhere the `t` band reads experimental through the existing
   `UNMEASURED_BAND_OPTION` path of `band_support` (`_support.py:1379`).
5. **A shared df function** in `cleverly.inference` (proposed `kish_df(curve, cluster=None,
   floor=5.0)`), used by the band and offered to Fix-3 for pointwise intervals.

### 1.2 What is refused, and with which text

- **`band_reference="t"` together with `kind="normal"`.** The Gaussian closed form
  (`_normal_statistics`, `multiplier.py:539`) has no curve fourth moment. It is allowed: the df
  reads the curve, not the multiplier. No refusal.
- **Estimates with a Student t reference (few clusters).** `T_REFERENCE_BAND_REFUSAL`
  (`multiplier.py:194`, raised at `:691`) **stays**, under either reference. The cluster count
  df of F28 and the Kish df answer different questions, and no source read gives a band at a few
  clusters. The diagnosis (section 3) suggested replacing it; this plan does not, because Fix-4
  owns F28 and changes `reference_df` semantics for fold-evaluated fits (`rows/Fix-4/plan.md`
  1.1).
- **A value other than `"normal"` or `"t"`**: `ValueError("band_reference must be 'normal' or
  't'; got ...")`, as `_check_band_scale` does for the scale (`multiplier.py:740-743`).

### 1.3 Out of scope

- Changing the default band. That is decision D1, and if Eric chooses it, it is a Wave-3 re-read
  of every moved band cell (section 7).
- Pointwise intervals, which are Fix-3's (section 5.4).
- The low multiplier critical value in `cde_z0` (0.020 below the oracle value, about 0.005 of
  coverage). The t mapping does not touch it (section 9).
- A variance correction (bootstrap of the targeting step, Tran et al. robust variance). The
  diagnosis's SE level finding in `categorical_ltmle` is noted as a risk (section 9).

## 2. Theory

### 2.1 The definition

For estimate `j` with influence curve column `D_j` (length n, the reported curve on the
estimate's inference scale):

1. The curve the band reads: `d_j = D_j - mean(D_j)`. On a clustered fit, `d_j` is the centred
   cluster sums of `D_j` (`cluster_sums`, as `multiplier_critical_value` already forms them at
   `multiplier.py:482-483`). So the df counts the units the multiplier draws.
2. `Kish_j = (sum_i d_ij^2)^2 / sum_i d_ij^4`, which is n (or the cluster count) divided by the
   sample kurtosis of `d_j`. This is the existing `kish_count`
   (`tests/studies/evidence/simultaneous.py:333`) moved into the package. A zero curve gives
   `inf`.
3. `nu_j = max(Kish_j, 5)`.
4. `c_j = F_{t, nu_j}^{-1}(Phi(c))`, computed as `t.isf(norm.sf(c), nu_j)`, so the tail is
   computed in the tail, not as `1 - small`.

**Weights.** A weighted fit's reported curve already carries its observation weights, so steps 1
and 2 read it as it is, with no separate weight term. Fixed weights make some terms large, and the
Kish count falls, which is the intended effect. **[derivation]**

**Scale invariance.** The delta method multiplies a column of the curve by a constant. `Kish_j`
is unchanged by that, so `nu_j` is the same on the identity, logit, range-logit and log scales.
That makes the rule's behaviour the same on bounded estimates (logit or range-logit band), on
ratios (log band) and on unbounded estimates (identity band) **[derivation]**. Only the band's
scale differs, and that stays as shipped.

**Zero SE.** An estimate with SE 0 keeps the point band (`_band_endpoints`, `multiplier.py:827`);
its `nu_j` is reported as `inf`.

**Repeated longitudinal fits.** `median_bands` takes the median of the per-draw `c_r`. The `t`
band maps that median with `nu_j` from the combined curve. No cell measures it, so it is
experimental (section 1.1 item 4).

### 2.2 The statistic, and why covered equals statistic inside c

The joint row of a study (`joint_coverage_rows`, `simultaneous.py:367`) records one statistic
and one critical value per replicate and asserts `covered == (statistic <= critical)`
(`_checked`, `simultaneous.py:204`). For the `t` band it records

`u = max_j Phi^{-1}(F_{t, nu_j}(|T_j|))`, computed in the tail as
`max_j norm.isf(t.sf(|T_j|, nu_j))`,

where `T_j` is the standardized deviation on the band's scale (`standardized_deviation`,
`simultaneous.py:155`). The critical value stays `c`. Because `x -> norm.isf(t.sf(x, nu))` is
strictly increasing, `u <= c` if and only if `|T_j| <= t.isf(norm.sf(c), nu_j) = c_j` for every
`j`, which is exactly "every truth inside its `t` band" **[derivation]**. So the identity keeps
its form. The row module computes `nu_j` with its own copy of the formula, not the package's, so
a wrong df in the package fails the identity, as the range-logit slope already does
(`simultaneous.py:189-190`).

### 2.3 What theory supports

- **First-order validity.** Under a fixed law with a finite fourth curve moment, the sample
  kurtosis converges, so `Kish_j = n / kappa_hat_j -> infinity` and `c_j / c -> 1` in
  probability. The `t` band is asymptotically the shipped band, and it inherits the shipped
  band's first-order justification (CCK 2013 Theorems 3.1 and 3.2; CCK 2017 Corollary 4.2) and
  nothing more **[derivation]**. The floor does not affect the limit.
- **Finite-sample improvement.** No theory. The Satterthwaite t references in `rows/Fix-3/sources.md`
  are derived for regression or estimating equations with a working model. For a scalar IC
  estimator, the source read derives `nu = (sum s_i^2)^2 / sum s_i^4` under working normality
  (its own derivation). The Kish count is that formula with the realised `d_i^2` for `s_i^2`, the
  "feasible Welch" version that the regression literature finds conservative. Here it is the
  version that comes close to 0.95, and the model-assisted one is too mild (diagnosis section
  4). That is an empirical finding on three cells, chosen post hoc, and the study is the whole
  evidence for it.
- **The per-coordinate mapping** (the same marginal tail on each coordinate's own reference) is
  this plan's construction. Pipper, Ritz and Bisgaard (2012) is requested because it may treat a
  max over estimates with different df; it is **unread** and nothing here rests on it (section
  10).
- **Linear-remainder check.** Not applicable: the row changes no estimator, nuisance or curve. A
  band still covers only estimates that supply inference, and a withheld estimate stays out of
  the band (the rule at `tmle.py:2310-2337`).
- **Natural extension.** It is a calibration choice on an existing band, and it needs no new
  limit theorem for the first-order claim. The finite-sample claim is a measured claim
  (`guide/science.md`, "Theory and comparators": missing theory blocks only the claim it
  affects).

### 2.4 Why the floor is 5

- Bell and McCaffrey (Discussion) and Pustejovsky and Tipton (§3.1) report Satterthwaite tests
  that hold or overcorrect above about 4 to 5 df and misbehave below (`rows/Fix-3/sources.md`
  5a, 6).
- It bounds the widening: `c_j / c` is at most 1.75 on `strata` (c about 2.83) and 1.45 on
  `cde_z0` (c about 2.32) on the committed fits.
- It is not binding on the red cells. Floors of 2 and 5 give the same coverage on all three; 10
  and 20 lower `cde_z0` to 0.9421 and 0.9396 and leave the other two unchanged. On `strata` the
  floor binds on some coordinate in 11.5% of replicates (Kish below 5), and Kish is below 2 in
  0.5%.
- A floor rather than a refusal: a refusal at Kish below 5 would withhold about one `strata` band
  in nine, and the sparse coordinate's band is still informative at `nu = 5`.

## 3. Code

| file:line | change |
| --- | --- |
| `src/cleverly/inference/multiplier.py:229-242` | `BandReference = Literal["normal", "t"]`, `DEFAULT_BAND_REFERENCE = "normal"`, `_check_band_reference` beside `_check_band_scale` (`:740`) |
| `multiplier.py:266-305` | `SimultaneousBands`: fields `reference`, `reference_df`, `critical_values`; numpydoc `Parameters` entries for each (frozen dataclass rule in `CLAUDE.md`) |
| `multiplier.py:576-672` | `simultaneous_bands(..., band_reference=DEFAULT_BAND_REFERENCE)`: after `critical = multiplier_critical_value(...)` (`:653`), compute `nu_j` and `c_j` when `"t"`; pass a per-estimand critical mapping to `_band_endpoints` |
| `multiplier.py:809-858` | `_band_endpoints` takes `critical` as a mapping (estimand to `c_j`), or a float for the normal reference; the half-width is `c_j * se` (`:821`) |
| `multiplier.py:861-948` | `median_bands`: the same keyword, mapping the median `c` with `nu_j` from `combined` |
| new, `src/cleverly/inference/` (beside `cluster.py`) | `kish_df(curve, cluster=None, floor=5.0) -> float`, exported; the docstring states the definition, the floor and that it is scale invariant |
| `src/cleverly/estimators/tmle.py:1150-1152, 1217-1219, 2351-2370` | `band_reference` keyword and attribute; pass it to `simultaneous_bands`; `band_support(..., options=(kind, scale, reference))` |
| `src/cleverly/longitudinal/estimator.py:5879, 6333-6350`; `structural.py:1869-1885`; `study.py:2998`; `src/cleverly/estimators/dose_response.py:675` | the same keyword through each existing band call |
| `src/cleverly/_support.py:123, 127, 1379-1420` | `BandOption` triple; `DEFAULT_BAND_OPTION = ("mammen", "logit", "normal")`; `band_support` reads the triple. `support_rows` entries that list `band_options` (`_support.py:1062-1084`) become triples |
| `src/cleverly/_support_rows.py:2600-2630` | the `t` option on the rows whose cells pass, through `BAND_CELLS`, with its draws |
| `src/cleverly/inference/influence.py:416, 615` | unchanged. The `t` band does **not** set `ParameterEstimate.reference_df`, so pointwise intervals, p-values and `has_t_reference` do not move |
| `tests/studies/evidence/simultaneous.py:155, 268, 333, 367` | the row module reads the `t` band: statistic `u` (2.2), its own Kish formula, the same refused-band sentinel; `kish_count` stays as the reference copy |
| `tests/studies/evidence/property_verdicts.py:860-910` | the paired-gain rule, reused for the reference control (5.2) |

## 4. Tests

Fast tier, `tests/unit/test_band_reference.py` (new):

1. **Definition.** `kish_df` on a constructed curve equals `(sum d^2)^2 / sum d^4` of the centred
   curve; with clusters, of the centred cluster sums; `floor` raises a small value to 5; a zero
   curve gives `inf`.
2. **Scale invariance.** `kish_df(a * D) == kish_df(D)` for `a` in {-3, 0.01, 7}; the `t` band of
   a bounded estimate reads the same `nu_j` under `band_scale="logit"` and `"identity"`.
3. **Nonzero witness for the mapping.** A family of three curves, one heavy (one term carries most
   of the square mass, Kish about 8) and two Gaussian (Kish about n/3). Pins that `c_j > c` for the
   heavy column only, that `c_j / c` for it equals `t.isf(norm.sf(c), nu)/c` to 1e-12, and that
   the Gaussian columns' `c_j / c - 1` is below 1e-3. **Mutation controls** (each must fail this
   test): df pooled over columns; df from the first column for all; `nu = inf`; the tail computed
   one-sided (`t.isf(2 * norm.sf(c), nu)`); the floor not applied.
4. **Limit.** With every Kish above 1e7, `c_j == c` to 1e-9 and the `t` band equals the normal
   band.
5. **Identity of the row.** On fitted results, `joint_coverage_rows` for a `t` band satisfies
   `covered == (u <= c)`; a deliberately wrong df in a patched package fails the row's
   assertion.
6. **Refusals.** A `t`-reference estimate under either `band_reference` still raises
   `T_REFERENCE_BAND_REFUSAL`; an unknown `band_reference` raises the `ValueError`.
7. **Support.** A fit with `band_reference="t"` on a row that does not list the triple reads
   experimental; on a row that lists it, reads the row's support; the default reads as today.
8. **Unchanged default.** The band defaults test (`tests/unit/test_band_defaults.py`) gains
   `band_reference == "normal"`, and the committed default-band rows replay bit for bit
   (`band_reference="normal"` is the shipped arithmetic).

## 5. Studies

### 5.1 `band-t-reference`

- **Record.** `tests/studies/band_t_reference.py` (`StudyRecord`, slug `band-t-reference`, its own
  `seed` and `resampling_seed`) and `tests/studies/band_t_reference_properties.py`. Seeds:
  `stream_seed(STUDY, "property_sample", "simultaneous_coverage", label, r)`, so no draw is
  shared with `default-simultaneous-bands`, `canonical-stratified-tmle` or `longitudinal-sdr`.
- **Reuse.** The fit sources of `tests/studies/default_band_properties.py` (`SOURCES`: the
  `categorical_ltmle`, `categorical_ltmle_crossfit`, `cde_z0`, `ordinary_binary` and `point_msm`
  shapes); the strata fits of `tests/studies/stratified_tmle_properties.py` (`_calibration`,
  `:273`) and `tests/studies/stratified_law.py`; the six-regimen fit of
  `tests/studies/longitudinal_sdr_properties.py`; the joint rows of
  `tests/studies/evidence/simultaneous.py`. Each fit runs once with the default band and reads the
  `t` band from the same curves and the same `c`, so the two bands are paired by construction.
- **Pilot.** 800 replicates per positive cell on the salted stream `band-t-reference/pilot`. It
  reads each cell's `t` band coverage, the paired gain and seconds per fit, and plans R. Pilot
  draws never enter a verdict. The pilot replaces the post hoc planning values, which were
  selected on the committed seeds.

### 5.2 Cells

All positive band cells read the joint rule: the 99% Clopper-Pearson interval inside
`calibration_coverage` (0.92, 0.98) (`tests/studies/evidence/registry.py:59`).

| cell | n | role | what it shows | design Kish (median, lowest coordinate) |
| --- | ---: | --- | --- | --- |
| `categorical_ltmle__t_band` | 2,000 | positive | a red default cell, SE-level driver | 64 |
| `cde_z0__t_band` | 2,000 | positive | a red default cell, heavy `ey0`, oracle nuisances | 18.6 |
| `strata__t_band` | 2,000 | positive | the heavy-tail driver, 24 bounded coordinates | 8.8 |
| the same three, `__t_band_n8000` | 8,000 | positive | the correction shrinks toward the normal band and does not over-cover as Kish grows | about 4 times the above [derivation] |
| `categorical_ltmle_crossfit__t_band` | 2,000 | positive | a cross-fitted shape that passed Wave 2 (0.9421): no push above 0.98 | to read in the pilot |
| `crossfit_strata__t_band` | 2,000 | positive | the cross-fitted strata shape that passed (0.9500) | to read in the pilot |
| `ordinary_binary__t_band` | 1,000 | positive | a green high-Kish bounded shape: the `t` band equals the normal band to rounding | large |
| `point_msm__t_band` | 2,000 | positive | an unbounded identity-scale shape | to read in the pilot |
| `six_regimens__t_band` | 2,000 | positive | the other law: the `longitudinal-sdr` six-regimen fit, whose heavy `always` path has Kish 37 to 52 and which passed at 0.9419 on the logit Mammen band | 37 |
| `<label>__normal_reference_control` for each low-Kish cell (the three red shapes at both n, and `six_regimens`) | as its cell | control | the paired gain of the `t` band over the normal band on the same fits: the 99% lower bound of the mean paired coverage gain must reach `SCALE_GAIN_FLOOR = 1e-4` (`simultaneous.py:60`), with the rule of `property_verdicts.py:883-904`. A `t` band that does nothing (`nu = inf`, a df of the wrong column) gains exactly 0 on every replicate and fails | |
| `<label>__pointwise_joint_control` for each band cell | as its cell | control | the existing pointwise joint control (joint pointwise coverage below 0.95), which shows the band's wider critical value does work | |

The gain control is declared only where the pilot predicts its pass probability at least 0.99:
on the high-Kish shapes the gain is near 0 by design, so a gain clause there would be a planned
failure. Expected gains on the committed fits: 0.009 (categorical), 0.019 (cde), 0.010 (strata)
at n = 2,000.

### 5.3 Sizing

The arm-pooled predictive rule (`guide/studies.md`, "Sizing"): normal-normal pooling of the
positive band cells' planning coverages, tau at its one-sided 80% Q-profile upper bound, the
study's Monte Carlo noise drawn, family-wise pass of the CP rule, smallest multiple of 400 with
pass probability at least 0.95 (`rows/Fix-2/diag/sizing.py`). Computed so far:

| planning values | family | R |
| --- | --- | ---: |
| the three red shapes, post hoc (0.9421, 0.9458, 0.9437), R_pilot 2,400 | 3 cells | 2,800 (pass 0.954) |
| the same, deflated 0.003 for selection | 3 cells | 4,000 (0.957) |
| the same, deflated 0.005 | 3 cells | 5,200 (0.956) |
| the same means from an 800-replicate pilot | 3 cells | 4,000 (0.967) |
| deflated 0.003, from an 800-replicate pilot | 3 cells | 6,000 (0.957) |
| the three at the post hoc means plus six cells guessed at 0.948 to 0.955, pilot 800 | 9 cells | 2,400 (0.956) [guess] |
| the realised-moment Satterthwaite df instead (0.937 to 0.940) | 3 cells | 5,600; pass at 2,400 only 0.54 |

Declared R is the rule's output on the pilot, applied to every positive band cell. The working
budget is 4,000 a cell. If no R up to 8,000 sizes the family, the shortfall goes to Eric before
any main run; the margins are never widened.

### 5.4 Budget

Measured on the committed fits at n = 2,000: about 0.4 s a replicate for `categorical_ltmle`,
0.55 s for `cde_z0` and 0.25 s for `strata`, including the band. The multiplier cost scales with
n, so an n = 8,000 fit is about 4 times that [estimate]. At R = 4,000: the three shapes at both n
about 6.7 CPU-h, the four other shapes about 3 CPU-h, the six-regimen fit about 2 CPU-h [guess,
to be timed], the pilot about 2.5 CPU-h; about **15 CPU-h** in all. `--timing` measures it
before the brief.

### 5.5 Declared red-cell reading

Policy `gated` for the option's support: a cell that passes licenses `("mammen", "logit", "t")`
on the support rows `BAND_CELLS` maps it to. A red positive cell keeps the option experimental on
its rows, and it is diagnosed as usual. Neither outcome changes the default band. A failing gain
control is a design failure: the cell cannot see the correction, and it is redesigned before any
reading.

### 5.6 Fix-3 and the pointwise intervals

Fix-2 does not change pointwise intervals. On the same fits, the diagnosis read (section 4):

| coordinate | identity Wald | logit Wald | logit, t(Kish) |
| --- | --- | --- | --- |
| strata `ey[1][V=2]` (`v2_ey1`, the `strata-boundary-mean` cell) | 0.9208 | **0.9496** | 0.9696 |
| cde `ey0` | 0.9138 | 0.9258 | **0.9488** |

So, for Fix-3: logit-scale pointwise intervals for bounded estimates first, then the t reference
with the same `kish_df` as a second arm. One df rule for both rows is possible and is what this
plan proposes. The open risk is over-coverage of a very sparse coordinate under logit plus t
(0.970 against a 0.98 ceiling). Fix-3 owns that study. If Fix-3 adopts a different df rule after
its own study, Fix-2's band keeps the Kish rule only if its own study passed with it, and the
shared function then takes a `rule=` argument.

## 6. Docs

- `docs/technical-reference/inference.md`, the simultaneous band section: the `t` reference, its
  definition, the floor, what is and is not claimed, and the evidence link.
- `src/cleverly/inference/multiplier.py` module docstring: a "Why a t reference is an option"
  paragraph next to "Why no bootstrap-t" (`:66`).
- A new method-evidence page for `band-t-reference`, registered in the evidence index and the
  implementation validation grid.
- `docs/roadmap.md`, the `band-finite-sample` and `strata-boundary-mean` owner rows: the
  correction and its study, worded per decision D2.
- The support table pages generated from `_support_rows.py` (regenerated).
- `python -m tests.prose` and the ledger for every changed page (`CLAUDE.md`, "Documentation
  writing").

## 7. Order of work and dependencies

1. Plan review (`guide/step-prompts.md` section 2), then remediation.
2. Implementation of sections 1 to 4 on the row's cleverly-tmle branch; implementation review.
3. Study declaration and design test (pass probabilities, gain-control power, the floor), then
   the salted pilot, then sizing, then the design review (`guide/studies.md`).
4. Runner brief and the main run; read and register; support rows; docs.
5. PR, merge, and Eric's decision D1 on the default.
6. Only if D1 says default: a Wave-3 re-read with `tests/studies/evidence/band_rerun.py`
   (`targeted_band_rerun`) of every band cell, which needs refits because the committed rows
   carry no Kish count. That is the same scale as Wave 2 (32 studies, 339,800 band fits, about
   175 CPU-h) and its own declaration.

Dependencies: Fix-3 (the shared df function and the pointwise route; agree the function before
either row implements); Fix-4 (F28 and `reference_df`; this plan leaves both alone).

## 8. Decisions for Eric

| id | question | options | recommendation |
| --- | --- | --- | --- |
| D1 | Ship the `t` reference as an option first, or as the new default band? | (a) option, licensed only where its cells pass; default later through a Wave-3 re-read if it holds. (b) default now, with the Wave-3 re-read in this row | **(a)**: the df rule was chosen on the red cells' own seeds, has no derivation, and changes every band in the library. An option keeps the shipped default's evidence intact while the study tests the rule on fresh seeds |
| D2 | Does the red-cell owner close when the option's study passes? | (a) close: the roadmap's closing text says "a small-sample interval correction with its own registered study passes"; the committed default cells stay published as the default band's reading, with the corrected option named. (b) keep the owner until the default flips, because the red cells measure the default | **(b)**: the cells measure the default band, and a red default cell should keep an owner; the owner's text names the option as the available correction |
| D3 | The df rule | (a) Kish count, empirical. (b) the source read's model-assisted normal-working df. (c) the realised-moment Satterthwaite `2n/(kappa - 1)` | **(a)** as the declared rule, with (b) and (c) read on the same fits as diagnostic arms. (b) and (c) are better founded but read 0.934 to 0.940 here |
| D4 | The floor | 5, 2, 10 | **5** (section 2.4) |

## 9. What this row cannot claim

- **The df rule was chosen on these seeds.** The three post hoc readings are selected, and the
  pilot exists to remove that bias from planning, not to validate the rule.
- **No source derives a df for an influence-curve estimator,** or gives a t-calibrated
  simultaneous band. The finite-sample claim is the study's, cell by cell.
- **The `cde_z0` low critical value** (multiplier `c` 0.020 below the oracle value, about 0.005
  of coverage) is not addressed. The `t` band passes there, if it does, by widening.
- **The `categorical_ltmle` SE level** (2.8% low on every coordinate, a guessed second-order
  nuisance term) is repaired only because its df is moderate. A law with large Kish counts and
  the same SE shortfall would not be helped.
- **Even post hoc, no cell reaches 0.95** (0.942 to 0.946). The rule targets the CP band
  (0.92, 0.98), not nominal coverage.

## 10. Papers requested from the local research thread, and what each could change

| source | if it says | the plan changes |
| --- | --- | --- |
| Pipper, Ritz and Bisgaard (2012), *JRSS C* 61(2):315-326 | the equal-marginal-tail mapping with per-coordinate df is their construction, with conditions | cite it for the mapping (2.3) at the read locator |
| the same | they use a different combination (for example a common df, or a joint multivariate t over heterogeneous df) | add that combination as a study arm read on the same fits; adopt it only if it passes and has the better theory |
| Hothorn, Bretz and Westfall (2008), *Biom. J.* 50(3):346-363 | a common-df multivariate t calibration with a stated df rule | add a common-df arm (`nu = min_j Kish_j`, more conservative), diagnostic |
| Hall (1988), *JRSS B* 50(1); Hall (1992) §2.6, §3.6 | the symmetric percentile-t reaches a higher order, and the two-sided Edgeworth term gives a usable per-coordinate correction | reconsider a restudentized multiplier or a Cornish-Fisher `c_j` as a further arm; the six-regimen diagnosis read the restudentized multiplier worse, so the prior is low |
| van der Laan (2017), arXiv:1708.09502 | a finite-sample-valid (conservative) TMLE interval construction | cite as context; it would change the band only if it gives a usable band |
| Fay and Graubard (2001) Appendix A | their `d_H` applied to a one-parameter estimating equation `U_i = D_i` gives a df close to the Kish count | adopt it as the derivation of the df rule (the plan's main gap) and rename the rule after it |
| Tran et al. (2023) Appendix B | the targeting-step bootstrap is consistent under conditions that hold here | reconsider a bootstrap SE as the remedy for the SE level component (`categorical_ltmle`), as a separate option |

## 11. Open questions

| question | recommended answer |
| --- | --- |
| Q1 Should `band_reference="t"` also be offered on the `CurveBand` and `effect_curve` path (Rademacher, 1,000 draws)? | No: that path has its own evidence and no red cell; leave it for a later row |
| Q2 Should the pilot also read the two secondary df rules (D3 (b), (c))? | Yes, on the same fits, diagnostic, at no extra fit cost |
| Q3 Does the summary flag the floor? | Yes: the df column prints `5 (floor)` where the floor binds |
| Q4 The n = 8,000 cells cost about half the budget. Keep them? | Yes: they are the only cells that show the correction vanishing on the same laws, and a correction that over-covers at larger n would otherwise go unseen |
