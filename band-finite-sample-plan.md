# band-finite-sample: plan for the six-regimen band of `longitudinal-sdr`

Status: **rev 2**, 2026-11-11 (planning step, Opus high). Code base cleverly-tmle main `3fa0ff10`.
Rev 2 answers `band-finite-sample-plan-review.md` (1 BLOCKER, 6 MAJOR, 9 MINOR, 5 NIT) and the
first-hand read `band-finite-sample-sources.md`, under the owner's decision of 02:07Z: the corrected
band becomes the default, in two PRs; pointwise intervals stay on the identity scale; 10,000 draws.
The change log is section 13.

Inputs: `band-finite-sample-diagnosis.md`, `X39-band-diagnosis.md`. Probe scripts (nothing written to
either repository): `/tmp/claude-0/-home-user/84f35838-a670-5983-9bce-7f0aa74adeb2/scratchpad/plan/`
(`an1.py`, `an2.py`, `size.py`, `bench.py`; rev 2 adds `r2/refit.py`, `r2/an.py`, `r2/sparse.py`).
`r2/refit.py` refits all 2,000 registered draws (estimates equal the diagnosis to 0.0) and computes
the rev-2 candidate critical values. Every number read on those draws is post hoc and is validated
only by the fresh run of section 7.

## 1. Decision summary

| question | decision |
| --- | --- |
| scale of a probability level in the band | logit, for a mean of a binomial outcome (section 3.1) |
| scale of a difference of two probabilities in the band | the logit of its position in (-1, 1), which gives the `atanh` band (section 3.3) |
| general rule | a mean or difference of means of a **binomial** outcome is banded on `logit((psi - a) / (b - a))` with (a, b) = (0, 1) or (-1, 1). A ratio keeps its log scale. Every other parameter keeps its own inference scale |
| pointwise intervals | unchanged, identity Wald (owner decision; reasons in 3.2) |
| estimate on or outside its range, with SE > 0 | `simultaneous_bands()` raises `CapabilityError`; a fit skips the band and `summary()` says why. A zero-SE column at a bound stays a point band outside `c` (section 3.4) |
| critical value | a **fixed-SE multiplier**, as now. No bootstrap-t: neither the linearised form (it calibrates a statistic the band does not invert) nor the transformed form (it under-covers on the draws). Section 3.5 |
| multiplier kind | Mammen (third-moment matching) replaces Rademacher as the default kind (section 3.5) |
| draws | `n_multiplier=10_000` for the point and longitudinal paths (owner Q3). The `"auto"` value and the two constants go |
| PR 1 | options, bounds, refusals, band-option support rows, witnesses, and the re-declared SDR cell run with **explicit** options. Merges once that cell's family passes |
| PR 2 | flips the defaults and regenerates the band rows of every other band cell (Wave 2) under pre-declared rules (section 8) |
| fresh SDR cell | fresh named stream, R = **13,200**, family pass probability **0.951**, about 2.8 CPU-h (section 7) |
| curve bands | `CurveBand.band()` and `effect_curve()` keep Rademacher, 1,000 draws; `targeting_curves` does not move (section 4.3) |

## 2. What the diagnosis shows, and what rev 2's probes add

The diagnosis reproduced all 2,000 registered fits. The estimates are unbiased and jointly Gaussian
enough: studentized by the true SD, the band at the oracle critical value covers 0.948. The loss is
studentization. The SE of `ey_regimen[always]` (truth 0.625) correlates -0.52 with the error, so a
high estimate gets a small SE.

| reading (same 2,000 fits) | value | consequence |
| --- | --- | --- |
| tails of `always` beyond c = 2.69, identity scale | upper 0.0095, lower 0.0045 | the asymmetry the coupling predicts |
| the same, logit scale | upper 0.0050, lower 0.0055 | the transform removes the asymmetry |
| two-sided miss of `always` against nominal | identity 1.23 times nominal at 1.96 and 1.97 times at 2.69; logit 1.08 and 1.48 | the scale effect grows with the critical value |
| after the transform, every estimand | misses 0.0080 to 0.0105 against a nominal 0.0071 | a residual tail excess that the curves alone do not carry (next rows) |
| linearised restudentized bootstrap-t c minus Rademacher c | +0.015 (empirical), +0.004 (Mammen); corr with max-t 0.016 | the "gain" of rev 1's bootstrap-t is a larger c, taken from the identity-scale coupling in the bootstrap world and applied to a band that no longer has it (review M1) |
| **transformed** restudentized bootstrap-t c (the coherent form, review M1) | 2.638 (empirical), 2.628 (Mammen), against 2.684 for Rademacher | in the bootstrap world the transformed statistic is lighter-tailed than normal, so c falls. The curves do not reproduce the real-world residual excess, which comes from estimating the node regressions (X39 section 2) |
| Rademacher 2,000 against 20,000 draws | 12 gained, 3 lost; mean c difference -0.001 | expected coverage effect about 0.0004; more draws are for reproducibility (MC SD of c 0.034 at 2,000, 0.016 at 10,000) |
| oracle (true SD) band on the transformed scale | 0.945 | the ceiling on this law and n |

Band coverage of each candidate (2,000 replicates; rows are the scale, columns the critical value):

| band scale | Rademacher 2,000 (shipped c) | Rademacher 10,000 | Mammen 20,000 | linearised bootstrap-t, empirical | linearised bootstrap-t, Mammen | transformed bootstrap-t, empirical | transformed bootstrap-t, Mammen |
| --- | --- | --- | --- | --- | --- | --- | --- |
| identity (shipped) | 0.9250 | 0.9285 | 0.9295 | 0.9325 | 0.9275 | 0.9190 | 0.9185 |
| logit means, identity contrasts | 0.9335 | | 0.9350 | | | | |
| logit means, `atanh` contrasts | 0.9375 | 0.9390 | **0.9390** | 0.9420 | 0.9380 | 0.9315 | 0.9295 |
| logit means, MOVER contrasts | 0.9380 | | 0.9400 | | | | |
| arcsine-sqrt means, identity contrasts | 0.9315 | | 0.9325 | | | | |

The chosen band is logit and `atanh` at Mammen with fixed SE: 0.9390. Against the identity band at the
same c it gains 21 replicates and loses 2. Mammen and Rademacher at 20,000 differ on 4 replicates
(2 each way). The transformed bootstrap-t loses 19 (Mammen) and 15 (empirical) replicates against
Rademacher 10,000 on the logit band and gains none.

## 3. The fix, with reasons

### 3.1 Logit for probability levels

A logit Wald band is `expit(logit(psi_hat) +/- c * se / (psi_hat (1 - psi_hat)))`. It is first-order
equivalent to the identity band by the delta method (a fixed number of estimands; a differentiable
monotone map with nonzero derivative), it keeps every limit inside (0, 1), and on these draws it
removes the error-SE asymmetry. Brown, Cai and DasGupta (2002, eq. (2.1)) trace the bias of the
binomial Wald interval to the studentized statistic whose SE estimate moves with the error, with
negative bias for p < 0.5 and positive for p > 0.5. That is the mechanism measured here (read
first-hand, `band-finite-sample-sources.md` section 2).

BCD do not recommend the logit for one proportion. They find its coverage good away from 0 and 1 but
its length "unnecessarily long", and recommend Wilson, Jeffreys or Agresti-Coull (BCD 2001, read
first-hand). Those intervals invert a score test with the variance written as a known function of
the mean, p(1 - p)/n, or use a conjugate posterior.

A TMLE or SDR estimate has no such function: its
influence-curve variance depends on the nuisance fits (the clever covariate, the fitted regressions,
the follower set), not on psi alone. A score-style inversion would need the variance under each null
value, that is, a refit constrained to psi = psi_0 for every candidate value of every estimand, and a
joint inversion over an 11-dimensional grid. No published construction does this for an
influence-curve estimator, and its cost would be many refits per fit. The logit is therefore the
range-respecting construction that applies to an IC-based estimate.

Its length penalty in BCD is a
lattice-binomial result at small n. Here the question is coverage at the band's tail, and the
choice rests on the band's own draws and the fresh run. The arcsine lost on the draws (0.9315),
consistent with BCD 2001's spikes near the edges.

The critical value needs no change. With a fixed SE the max-t statistic is invariant to a per-column
rescaling of the curve and SE, and a delta-method transform with a fixed slope is such a rescaling. So
`c` on the identity curves equals `c` on the transformed curves, draw for draw, for the two-point
kinds. For `kind="normal"` the equality is in distribution only (the eigen factorization of a rescaled
covariance gives other draws from one seed). Montiel Olea and Plagborg-Møller (2019, footnote 9,
Lemma 1, read first-hand) give the sup-t band B(c) for any smooth function h of the parameters, which
covers this band in transformed coordinates.

### 3.2 Pointwise intervals stay on the identity scale

Owner decision Q1. The reasons stand: the pointwise interval is calibrated in this cell (0.9385 to
0.9500), the scale effect at 1.96 is about a quarter of the effect at 2.69, and the pointwise
interval is tied to `std_error`, the Wald p-value and the comparators' identity intervals. The band
has no dual test. Near a boundary the band's upper limit can sit below the identity pointwise upper
limit: at psi = 0.9 and c = 2.69 that happens once se exceeds about 0.027. The band page says so.

### 3.3 Contrasts: the logit of the range, which is `atanh`

A difference of two probabilities lies in (-1, 1), and `logit((1 + d) / 2) = 2 atanh(d)`, so by the
invariance of 3.1 the band is the `atanh` band. It is B(c) in transformed coordinates (MOPM). Its
benefit is empirical: 8 replicates gained and none lost against identity contrasts. It addresses the
range, not the arm-level coupling: Var(d_hat) depends on p1 and p0, not on d, so at d = 0 with
p1 = p0 = 0.9 it does nothing.

| option | basis | result | verdict |
| --- | --- | --- | --- |
| identity | shipped | 0.9335 (logit means) | rejected: keeps the `always vs never` asymmetry |
| range logit (`atanh`) | delta method; B(c) in transformed coordinates, so the max-t quantile calibrates it | 0.9375 at the shipped c | **chosen** |
| MOVER (Newcombe 1998; Zou and Donner 2008; not read) | published for one interval of a difference of proportions | 0.9380 | rejected: a MOVER band is a rectangle but not of the B(c) form in any fixed coordinates, so the max-t quantile does not calibrate it; it would need its own calibration (MOPM Algorithm 2 shows one is possible). It also needs each contrast's arms and their correlation in every fit path. Same coverage on the draws |

### 3.4 Which estimands are bounded, and the boundary rule

`ParameterEstimate` gains `bounds: tuple[float, float] | None = None`, set only when
`data.family == "binomial"`. The helper reuses `_level_range` (`estimator.py:612-643`) for the
binomial branch, which already returns (0, 1); it does not use the continuous branches.

| estimand kind (binomial outcome) | bounds |
| --- | --- |
| a mean of the outcome under an intervention, regimen, policy, stratum, horizon or the observed law (`ey*`, survival and competing risks, discrete-time hazards, `ey_obs`, dose-response and shift curve levels, incremental means) | (0, 1) |
| a difference of two such means (`ate*`, regimen, policy and stratum contrasts, ATT, ATC, curve risk differences, CDE, natural direct and indirect effects, `par`) | (-1, 1) |
| ratios | none (log scale) |
| `paf`, RMST, RMTL, incidence totals, MSM, blip, effect-modification and projection coefficients | none |
| any parameter of a continuous outcome, with or without `q_bounds` | none: the Bernoulli coupling argument does not apply and scaling bounds can be data-derived |
| an estimate from `contrast(..., transform=)` | its own transform |

Each target declares mean, difference of means, or neither; the bound comes from that declaration and
the family, never from a name. The audit covers the 19 `make_estimate` sites, the direct
constructions (`tmle.py:6490`, `_strata.py:737`, `atmle_result.py:888`, `median_estimates` at
`influence.py:1639`) and the longitudinal contrast paths; a test lists every builtin target.

**Out-of-range estimates.** Rev 1 was wrong that this "arises only for an arm estimated at 0 or 1".
SDR is a one-step estimator with an unclipped pseudo learner, and its levels can leave the range
(`_warn_parameter_space`, `estimator.py:652-683`, `ParameterSpaceWarning`, "reported as computed").
IPW (`iptw.py:1659`), the g-computation and parametric g-formula baselines, and any one-step path can
do the same. Rule:

| column | band |
| --- | --- |
| bounds set, SE > 0, estimate on or outside the range | `simultaneous_bands()` and `median_bands()` raise `CapabilityError` (`RefusalReason.INFERENCE_GAP`) naming the estimate, its value and the alternative `band_scale="identity"`. A fit's default band is skipped and `summary()` states the reason, as for a t reference |
| bounds set, SE = 0 at a bound | a point band on either scale, outside `c` (`usable` mask), not refused |
| bounds set, estimate inside | the transformed band |

On the 2,000 registered draws no band estimand left its range (levels 0.358 to 0.792; contrasts
-0.04 to 0.36). The fresh run counts it (section 7). The reason code stays `INFERENCE_GAP`, not the
`INVALID_DECLARATION` of the ratio-scale refusals: the default band is not a user declaration, the
estimate is reported, and what is missing is a band construction at that value.

### 3.5 The critical value: fixed-SE Mammen multiplier, 10,000 draws; no bootstrap-t

Rev 1 proposed a restudentized empirical bootstrap-t of the linearised identity-scale statistic. The
review (M1) showed it calibrates a statistic the band does not invert, and the read sources give it no
theory: none of CCK 2013, CCK 2017, Deng and Zhang 2020 or CCKK 2022 analyses a maximum with the SE
re-estimated on each resample (`sources` sections 5 to 8), and Hall 1988 (AoS) shows equal-tailed
two-sided errors of order n^-1 for every method. The coherent alternative, the bootstrap-t of the
transformed statistic `|g(psi + m*) - g(psi)| / (lambda s* |g'(psi + m*)|)`, was computed on all 2,000
draws: its c is lower, and it covers 0.9315 (empirical) and 0.9295 (Mammen), below the fixed-SE band
(0.9390). Both forms are declined. Rev 2 makes no higher-order claim, which matches MOPM footnote 12
(a simple bootstrap is not expected to refine the sup-t critical value).

That also removes review B1. The restudentized empirical bootstrap breaks on a column carried by a few
units because a resample can omit all of them (`r2/sparse.py`: with 3 carriers, 4.9 percent of draws
are infinite and c is 4.3; with 2, c is about 7e8 without a floor). A fixed-SE multiplier keeps every
unit in every draw with a fixed SE; on the same columns Mammen gives 2.54 to 2.61 for 1 to 5 carriers
and 2.66 to 2.83 for 10 to 40, close to Rademacher. A unit witness keeps this (section 6).

**Why Mammen over Rademacher.** The first-order theory ties them: CCK 2013 Thm 3.1 and 3.2 (the
approximate-means route covers an estimated SE in the original statistic), CCK 2017 Cor 4.2, and
CCKK 2022 Thm 2.2 give the same bound for every multiplier with their condition (12). Deng and Zhang
(2020) prove their improved rate for a wild bootstrap with E W^3 = 1 (Thm 2) and for Rademacher only
under vanishing third and fifth moments (Thm 3), and their simulations on skewed data rank Mammen first
and Rademacher "clearly worse". A binomial-outcome influence curve is skewed, and X39 measured
Rademacher's c 0.015 low on heavy-tailed curves. On these draws the two tie (0.9390, 2 replicates each
way). So Mammen is the better-founded default; the tie means the fresh run carries a Rademacher row for
the record, not a gate (section 7). Theory status under "Theory and comparators": first-order validity
of a fixed-SE multiplier critical value for a maximum over a fixed number of estimands is covered by
the read CCK results; no claim is blocked.

**Cost** (`bench`, one core, k = 11):

| n | Rademacher 2,000 | Rademacher 10,000 | Mammen 10,000 (current code) |
| --- | --- | --- | --- |
| 2,000 | 0.02 s | 0.07 s | 0.16 s |
| 32,000 | 0.21 s | 1.0 s | 2.6 s |
| 100,000 | 0.64 s | 2.3 s | 7.6 s |

The current Mammen fill draws a float64 uniform per element. PR 1 replaces it with a uint32 draw
compared against `round(p * 2**32)` (probability error below 2^-32), which keeps the in-place, byte-
blocked buffer and should bring Mammen near Rademacher's cost. That changes the Mammen draw stream, so
it lands in PR 1 before the fresh run, and a unit test pins the two-point moments to 1e-9. A repeated
fit multiplies the cost by its draws (`median_bands`). PR 2 measures the fast-suite and notebook-gate
time with the new default and puts the numbers on the inference page (review MINOR 9).

## 4. API and code

### 4.1 PR 1 (options and witnesses; defaults unchanged)

| file | change |
| --- | --- |
| `inference/influence.py` | `ParameterEstimate.bounds`; `make_estimate(..., bounds=)`; `median_estimates` carries it |
| `inference/multiplier.py` | `simultaneous_bands`, `median_bands` gain `band_scale: Literal["logit", "identity"] = "identity"` (PR 2 flips); `_band_endpoints` resolves one transform per estimate (explicit transform, ratio log, bounds under `"logit"`, identity); the boundary refusal; `SimultaneousBands` gains `band_scale` and `scales: dict[str, str]` (`"logit"`, `"range_logit"`, `"log"`, `"identity"` or a transform name), shown by `summary()` and `to_frame()`; faster Mammen fill. `multiplier_critical_value` keeps its z shortcut for one estimand (exact for a fixed-SE law, to MC error) |
| `inference/delta.py` | `Transform.range_logit(low, high)` (module-level functions, picklable) |
| `targets/base.py`, `targets/builtin.py`, the direct construction sites of 3.4, longitudinal contrast paths | the mean/difference declaration and `bounds` |
| `estimators/tmle.py`, `ctmle.py`, `dose_response.py`, `iptw.py`, `longitudinal/estimator.py`, `structural.py`, `collaborative.py`, `methods.py`, `study.py` | accept and pass `band_scale`; `collaborative.py:1649` also refuses a non-default `band_scale` (its test compares with literal defaults, so PR 2 updates the literals) |
| `_support.py` (734, 921, 1006), `_support_rows.py` (73, 3195, 4471, 4500) | move `multiplier_kind` out of the fit key into a band-option check in `band_support`: a row declares `band_options` (kind, `band_scale`), and an unlisted band configuration makes only the band experimental, not the whole fit (review M4). Every row starts with `("rademacher", "identity")`; the SDR row `G23.in_sample` adds `("mammen", "logit")` once the fresh cell passes |
| `tests/studies/evidence/simultaneous.py` | `inference_scale` reads `result.simultaneous.scales[name]`; one statistic per row (band row on the band's scale, control row on the pointwise scale); each row asserts `covered == (statistic <= critical)` before it returns; a refused band yields a band row with `covered = 0` and a `refused` flag instead of the current `AssertionError` (section 7) |
| `tests/studies/longitudinal_sdr_properties.py`, `canonical_longitudinal_sdr.py` | the re-declared cell (section 7) |

### 4.2 PR 2 (defaults and Wave 2)

| file | change |
| --- | --- |
| `inference/multiplier.py`, every estimator, `methods.py` | defaults `band_scale="logit"`, `multiplier_kind="mammen"`, `n_multiplier=10_000`; drop `"auto"`, `DEFAULT_POINT_MULTIPLIER`, `DEFAULT_LONGITUDINAL_MULTIPLIER`; rewrite the module docstring (why the transform, why Mammen, the invariance, why no bootstrap-t) |
| `_support_rows.py` | each row's `band_options` moves to `("mammen", "logit")` when its Wave 2 cell passes; `rademacher`, `normal` and `band_scale="identity"` become experimental with the reason "no registered study after band-finite-sample" |
| studies that pin `N_MULTIPLIER` (`canonical_composite_drtmle.py:196`, `canonical_multi_arm_mar_drtmle.py:147`) | keep the pinned draw count (fixed design); kind and scale follow the default unless pinned. Their pages say so |
| manifest description strings naming "2000 rademacher draws" (`canonical_ltmle.py:166`, `canonical_ltmle_survival.py:179`, `canonical_ltmle_competing.py:148`, `canonical_multi_arm_tmle.py:89`) | updated with the regenerated band rows |

### 4.3 Unchanged

`CurveBand.band()` (`effect_curves.py:274`) and `effect_curve()` (`estimators/base.py:1531`) keep
Rademacher and 1,000 draws: a projection curve has no bounds, the diagnosis says nothing about them,
and `targeting_curves` (`H_band`, `N_band`, `U_band`, `P_band`, 18,800 replicates) measures them as
shipped near the top of its band (0.956 to 0.959), where a larger c could only push coverage up and
power down. Its rows stay byte-identical. `bootstrap_band` stays as is (held diagnostic by
`X20-bootstrap`). Pointwise `ci`, `std_error`, p-values, `wald_test` and every estimate are unchanged.
`_project_bands` (`estimator.py:3626-3664`) projects the transformed limits; the projection of any
band limits keeps Westling's Theorem 1(iv) property, and PR 1 reruns the M10 and M13 mutations. When
the engine band is refused, `_narrow_bands` (`study.py:2937-2939`) returns `None` even if the narrowed
family excludes the offending estimate. That is intended: the result reports what the engine
computed, and `simultaneous_bands()` on the subset gives the narrowed band.

## 5. Documentation

| page | PR |
| --- | --- |
| `technical-reference/inference.md` `## Simultaneous bands` (rule, bounded table, refusal, Mammen, invariance, shape note, cost) | 1 (options), 2 (defaults) |
| `technical-reference/scope-and-refusals.md` (boundary refusal row) | 1 |
| `method-evidence/sequentially-doubly-robust-estimation.md` (re-declared cell, explicit options, result) | 1 |
| `technical-reference/point-treatment-tmle.md` (387, 428), `conditional-effects.md`, `method-evidence/learned-rule-contrast.md`, `method-evidence/default-simultaneous-bands.md`, every regenerated study page | 2 |
| `method-evidence/red-cells.md`, `validation-grid.md`, `evidence.md` (500, 509), `longitudinal-tmle.md` (2068), `docs/roadmap.md` `band-finite-sample` row | 1 for the SDR cell, 2 for the rest |
| user guide `results-assessment.md`, `longitudinal.md`, `survival.md`, `conditional-effects.md`, `methods-learners.md`, `docs/workflow.md`: one plain sentence (for a probability the band is built on the log-odds scale so it stays between 0 and 1 and can be asymmetric); reader review | 2 |
| summary text naming the kind (`inference/_summaries.py`, `_point_summary.py`, `_summary/vocabulary.py`) | 1 (scale column), 2 (default wording) |
| notebooks with stored band output (`longitudinal-survival`, `interventions`, `treatment-rules`, `weekly-outcomes`, `sequential-offers`, `schedules-and-intensity`, `discharge-to-readmission`, `msm-projections`, `model-based-over-time`, `dose-response`, `separable-effects`, `sequential-pricing`; grep the outputs): re-execute, then the slow test per stem | 2 |

Each PR runs `python -m tests.prose`, judges findings, `--update`, records reasons, and `nox -s docs`.

## 6. Unit tests (PR 1, fast tier)

| test | what it pins | why it can fail |
| --- | --- | --- |
| endpoint law | binary-outcome TMLE with `ey1` near 0.85 and `ate` near 0.4: limits equal `expit(logit(p) +/- c se/(p(1-p)))` and `tanh(atanh(d) +/- c se/(1-d^2))` to 1e-12 | witness values far from p = 0.5 and d = 0, where the asymmetry vanishes; the test asserts the distances differ by more than 1e-3 |
| transform mutation | the resolver patched to identity for (0, 1), then for (-1, 1): each endpoint test fails | |
| wrong-slope mutation | skipping the division by `p(1-p)` fails the endpoint law and the row assertion | |
| invariance of `c` | for Rademacher and Mammen, rescaling column j of curve and SE by `a_j` (one negative) leaves `c` equal to 1e-12 | negative control: rescaling the curve alone moves `c` |
| `c` independent of `band_scale` | equal critical values, same seed | |
| sparse column | a column carried by 3 units gives a finite Mammen `c` within 0.2 of Rademacher's on the same data (B1 witness) | a mutant that resamples units (multinomial weights with restudentization) gives an infinite share above alpha/10 or `c` above 4, which the test catches |
| Mammen fill | uint32 two-point draws have mean 0, variance 1, third moment 1 to 1e-9 over 10^7 draws; block size does not change the draws | |
| bounds plumbing | `bounds` on every builtin target per the 3.4 table, survives `median_estimates`, narrowing and `save`/`load`; `None` on continuous outcomes with `q_bounds` | a new target without a declaration fails the table test |
| boundary rule | SE > 0 and estimate at 0, at 1 or outside raises `CapabilityError` naming it; the fit returns `simultaneous=None` with the summary reason; `band_scale="identity"` builds the band; a zero-SE column at a bound gives a point band and no refusal | |
| repeated and isotonic | `median_bands` and `_project_bands` on transformed limits; the M10 and M13 mutations still fail | |
| support | a fit with a non-default band option keeps its fit classification and only the band turns experimental | the old key would unclassify the fit |
| joint rows | per-row statistics; `covered == (statistic <= critical)` on band and control rows; a refused band writes `covered = 0` with `refused = 1` | |
| committed artifacts | for every registered study, every `*__simultaneous_band` row satisfies `covered == (estimate <= std_error)` (restricted to that suffix; `targeting_curves` rows mean something else) | |
| declared rewrites | `test_simultaneous_cell_design.py` and `test_band_shortfall_reading.py` read `estimate <= c*` as an identity-scale oracle; PR 1 rewrites the `six_regimens` entries for the per-row statistic and PR 2 the rest | |

## 7. The fresh SDR cell (PR 1)

**Route.** A re-declared cell (review M5): a fresh declaration commit before any run, stating the
library change, this plan, that the scale and kind were chosen on the registered draws of this cell,
and the optimism replay below. Its rows replace the old 2,000 in full and are never pooled with them.
Every other `longitudinal-sdr` cell is inherited under the targeted record (their fits call no band:
`simultaneous=False` in `_sdr`); the manifest records the baseline commit, the replaced cell, the
inherited cells and their hashes.

| item | value |
| --- | --- |
| law, estimator, n | unchanged: `tests.discrete_law_longitudinal`, SDR through `discrete_fit(..., simultaneous=True)`, n = 2,000, the 11 band estimands |
| seeds | `_seed(JOINT, "six_regimens/band-finite-sample", r)`, which is `stream_seed(STUDY, "property_sample", "simultaneous_coverage", "six_regimens/band-finite-sample", r)`; the cell label stays `six_regimens` |
| configuration | explicit: `band_scale="logit"`, `multiplier_kind="mammen"`, `n_multiplier=10_000`, `random_state=0` as the study sets |
| replicates | R = 13,200 |
| a refused band | counts as **not covered** (conservative; the default band's coverage includes its refusals) and is counted in a `refused` column. It is not a failed replicate |
| publication | the study stays `reporting` (its `X4-finite-sample` cell is red); this cell's family is declared gated: PR 1 merges only on its pass |

**Cells on the same fits.**

| cell | role | rule |
| --- | --- | --- |
| `six_regimens__simultaneous_band` | positive | 99% exact joint-coverage interval inside (0.92, 0.98), unchanged |
| `six_regimens__pointwise_joint_control` | control | 99% upper endpoint below 0.95, unchanged (expected 0.70) |
| `six_regimens__identity_scale_control` | new role `scale_control` with its own rule | the identity band at the same `c` (a run-time assertion checks equal critical values). Verdict on the pair: the 99% lower bound of `coverage_gain_interval`, seed `stream_seed(STUDY, "simultaneous_coverage", "six_regimens/scale_gain")`, is at least 1e-4. A null transform gives a gain of exactly 0 on every replicate and fails. Not judged by the generic control rule (`property_verdicts.py:879-880`) |
| `six_regimens__shipped_band_reporting` | `DIAGNOSTIC_ROLE`, no verdict | identity, Rademacher, 2,000 draws |
| `six_regimens__rademacher_band_reporting` | `DIAGNOSTIC_ROLE`, no verdict | logit, Rademacher, 10,000 draws |

**Critical value, gated or not (review M6).** Decided now: not gated. Mammen and Rademacher tie on the
draws (2 replicates each way), so no paired cell could be sized to pass. The Mammen default rests on
the read theory (3.5), first-order validity, and Wave 2 non-regression. The Rademacher row reports the
difference on fresh draws. The paired scale control gates what the fix does claim: that the transform
moves coverage.

**Sizing by the arm-pooled predictive rule.** Reading 0.9390 (Mammen, fixed SE, logit and `atanh`).
Selection allowance 0.001: a bootstrap of the best of the 30 scale and critical-value candidates over
the 2,000 replicates (2,000 resamples, seed 20261111) gives a mean optimism of 0.0004 (SD 0.005),
and the chosen band is not the best-scoring candidate. Predictive centre 0.938, SD 0.0068 (binomial SE
of the shipped reading 0.0059 and paired-gain SE 0.0033). Gain clause: predictive gain 0.0095, SD
0.0024 (21 gained, 2 lost).

| R | band | gain clause | family |
| --- | --- | --- | --- |
| 12,000 | 0.947 | 0.998 | 0.945 |
| 12,800 | 0.951 | 0.998 | 0.950 (0.9495) |
| **13,200** | **0.953** | **0.998** | **0.951** |
| 16,000 | 0.961 | 0.999 | 0.959 |

Sensitivity at R = 13,200: centre 0.936 gives about 0.92; centre 0.939 about 0.965. At R = 8,000 with
centre 0.938 the band passes with about 0.92, which is why R grew from rev 1: the rev-1 centre
leaned on the bootstrap-t reading (0.943) that rev 2 declines. Cost: about 0.75 s a replicate (fit
0.6 s, Mammen 10,000 at 0.16 s before the faster fill, two reporting critical values 0.09 s), so about
2.8 CPU-h, under an hour on four cores. An out-of-range smoke count is part of step 2 below.

**Runner brief outline** (Sonnet runner, after the Opus medium design review):

1. Check out the declared PR 1 commit; clean tree; BLAS threads 1.
2. Smoke: regenerate `longitudinal-sdr` with this cell only, 20 replicates, into scratch. Check that the
   five cells appear, the identity control's critical value equals the band's on every row,
   `covered == (estimate <= std_error)` on band and control rows, and report the `refused` count and
   any `ParameterSpaceWarning`. Paste timings. Commit nothing.
3. Declared run: the re-declared-cell route above, `--jobs 4`, empty `--output`. No added replicates,
   seed changes or reruns; a raised fit stops and is pasted.
4. Copy, commit LF, push, and report the five rows. The planning thread reads the verdicts.

## 8. PR 2: the default flip and Wave 2

The new default moves every band row of every band cell that uses the default band (kind, draws, and
the scale of probability estimands); no other row moves (`multiplier.py:402` uses its own generator;
no estimate or SE changes; confirmed by the review). The list is built by a code audit of the cells
that call `simultaneous_bands`, `median_bands` or fit with `simultaneous=True`, not by a name grep: 80
positive band cells in 33 studies, about 383,000 band fits, with `targeting_curves` excluded (4.3).
Green cells rerun too: the construction changes, and a green cell can cross 0.98 or miss on the
narrowed side of a logit band (owner exchange of 02:07Z).

**Route: audited targeted rerun of band-carrying keys** (`testing-strategy.md#targeted-reruns`;
`method-benchmarking.md#targeted-regeneration-record`), modelled on `seed_repair.py` (mode
`targeted_band_rerun`). Before any fit the tool lists each study's keys whose cells include a band
cell. It refits them with committed seeds, replaces only band rows, re-summarizes with the study's own
`summarize_properties`, and keeps primary, reference and equivalence artifacts byte-identical, so no R
container runs.

**Replay rule, declared before fitting** (copying `seed_repair.replay_check`). Numeric fields of every
non-band row of a refitted key (estimate, std error, interval ends, statistics) must agree within
`REPLAY_TOLERANCE = 1e-9` (absolute or relative, whichever is larger); keys, counts, cell names, roles
and the discrete fields (`covered`, `rejected`, failure flags) must agree exactly. Each study replays
on its recorded `generated_with.subject` stack where the runner can install it; otherwise the
difference is recorded under `declared_stack`. A replay miss means the inherited evidence is stale:
that study takes a complete rerun (property phase with `--reuse-subject` where it has no reference;
otherwise the owner schedules the full regeneration, which needs R).

**Decision rule, declared before Wave 2 (review M6).**

| Wave 2 reading | action |
| --- | --- |
| every previously green band cell still passes | PR 2 flips the defaults and merges |
| any previously green band cell fails, on either side (a miss below 0.92, or an upper limit at or above 0.98), with refused bands counted as not covered | the flip is blocked. PR 2 ships the regenerated readings with the defaults unchanged; the options stay opt-in, supported only where a registered cell measures them; each failing cell's reading is recorded. No re-diagnosis changes this rule |
| a red cell turns green | it leaves its owner row and the ledgers (`red-cells.md`, `_support_rows.py` 2479-2527, `support_dispositions.py`) |
| a red cell stays red | it keeps its owner with a rebuilt reading; it does not block |

Before Wave 2 a 20-replicate smoke per cell reports the minimum Kish count, the share of refused bands
and the count of out-of-range levels, so cells the refusal would empty are known before the run.

**Cost** (step-0 timing of five keys per study replaces this):

| group | band fits | per fit | CPU-h |
| --- | --- | --- | --- |
| n up to 5,000, 25 studies | about 295,000 | 0.3 to 2 s | 40 to 160 |
| `sdr_repeated` (38,000 at n = 32,000, measured) | 38,000 | 1.2 s plus about 1 s of Mammen at k = 15 | 23 |
| other large n (`lmtp_ltmle_competing`, `longitudinal_repeated_crossfit` with 3 repeats to n = 80,000, `longitudinal_incremental_dropout`, `ipsi_repeated`, `ltmle_repeated`, the two long-horizon studies) | about 50,000 | 1 to 60 s | 100 to 220 |
| Mammen 10,000 overhead elsewhere, times repeats | all | 0.1 to 8 s | 20 to 60 |
| **total** | | | **about 180 to 460 CPU-h**; budget the upper end; studies are independent and split across runners |

## 9. Risks

| risk | handling |
| --- | --- |
| the post hoc gain does not replicate | sized at the measured optimism; section 10 |
| a near-ceiling cell crosses 0.98 (`long_horizon_categorical_ltmle` 0.9605, `longitudinal_repeated_crossfit` `m_ltmle` 0.9604, DR-TMLE 0.958) | Mammen raises c slightly; the Wave 2 rule blocks the flip; nothing moves a margin |
| refusals empty a cell (early survival risks, rare strata, SDR out-of-range levels) | the smoke counts them before Wave 2; refused bands count as not covered, so the rule sees them |
| replay misses on stack drift | declared tolerance; a miss sends the study to a complete rerun |
| a target mislabelled as bounded | the target table test |
| the band differs in shape from the pointwise interval | the sentence on the band page and the user-guide note |
| default runtime | the faster Mammen fill; measured on the fast suite and notebook gate in PR 2 |

## 10. If the fresh run is still red

Nothing loosens: no margin, R, law, n, label or seed changes, and no rerun on new seeds.

1. Read the declared decomposition from the fresh rows (shipped and Rademacher reporting rows, the
   paired scale gain, per-estimand tails on the band scale from a sidecar of per-estimand `psi` and
   `se` kept in the run's scratch).
2. If the scale clause passed and the band reads above the shipped band, the remaining loss is
   finite-sample (the node-regression variance that no curve-based calibrator carries, section 2).
   The cell stays red under `reporting` with a rebuilt `band-finite-sample` reading. PR 1 does not
   merge as the owner's closing route; whether the options still ship opt-in is an owner decision.
3. A further correction targets that residual, for example a variance correction for the node
   regressions; it is a new method with its own declaration, stream and sizing.
4. If the scale clause failed, the transform did not act: a defect; fix and re-declare.

## 11. Open points for the owner

1. **The critical value is no longer a bootstrap-t.** Rev 2 declines both forms on evidence (3.5) and
   switches the default kind to Mammen on the read theory. Confirm.
2. **R = 13,200** for the fresh cell (about 2.8 CPU-h), up from 8,000, because the declined bootstrap-t
   carried part of rev 1's predicted coverage.
3. **A blocked flip.** If Wave 2 blocks the flip, PR 2 ships readings and opt-in options only. Confirm
   that this is the intended fallback.

## 12. Sources

Read first-hand (`band-finite-sample-sources.md`): Brown, Cai and DasGupta (2001, 2002); Hall (1988,
*Ann. Statist.*); Mammen (1993); Chernozhukov, Chetverikov and Kato (2013, 2017); Deng and Zhang
(2020); Chernozhukov, Chetverikov, Kato and Koike (2022); Montiel Olea and Plagborg-Møller (authors'
2018 version of the 2019 paper).

Not read, and no claim of rev 2 rests on them: van der Vaart (1998), chapters 3 and 23 (the standard
delta method and bootstrap validity; MOPM cite chapter 23 for the same); Hall (1988, *JRSS B*) and
Hall (1992, section 3.6) (the symmetric percentile-t result, no longer used); Borgan and Liestøl
(1990) and Bie, Borgan and Liestøl (1987) (background only: they compare log-minus-log and
arcsine-root transforms, so they are not evidence for the logit); Newcombe (1998) and Zou and Donner
(2008) (MOVER, rejected on the B(c) argument).

## 13. Change log (rev 1 to rev 2)

| finding | resolution |
| --- | --- |
| B1 sparse-curve breakdown of the bootstrap-t | resolved by declining the bootstrap-t (3.5). The fixed-SE multiplier has no resample that omits units; the sparse-column witness of section 6 keeps it. The relative-floor and refusal machinery is not needed. Declined: tying a refusal to `SPARSE_INFLUENCE_THRESHOLD` (0.125, Kish about 64), because the cell under repair has Kish 37 to 52 and would lose its band; that warning already flags the pointwise interval |
| M1 calibrated statistic differs from the inverted one | the transformed bootstrap-t was computed on all 2,000 draws and under-covers (0.9295 to 0.9315); the linearised form is incoherent. Both declined; `c` is a fixed-SE quantile, invariant to the scale, and the invariance claims of 3.1 and 3.3 now hold exactly |
| M2 out-of-range estimates; refused band in a study | 3.4 corrected (SDR, IPW, baselines, one-step); zero-SE column at a bound kept as a point band; a refused band counts as not covered with a `refused` column (7); smoke counts before Wave 2 (8) |
| M3 `targeting_curves` | `CurveBand` and `effect_curve()` keep their shipped kind; the study stays byte-identical (4.3); artifact check restricted to `*__simultaneous_band`; the Wave 2 list built by code audit |
| M4 support keyed on `multiplier_kind` | band options leave the fit key and go into `band_support`; rows declare `band_options`; retained options experimental after PR 2 (4.1, 4.2) |
| M5 replay tolerance; SDR route | declared 1e-9 tolerance with exact structural fields, recorded stack or `declared_stack`, a miss means a complete rerun (8); the SDR cell is a re-declared cell whose rows replace the old ones, not pooled (7) |
| M6 Wave 2 rule; critical-value gate | the rule table of section 8; the critical value is declared not gated, with the reason (7) |
| MINOR 1 cost | re-estimated without the bootstrap-t; Mammen overhead and repeats included; budget the upper end (8) |
| MINOR 2 formulas and edge cases | the cluster centring and `lambda` rules belonged to the bootstrap-t and lapse; the one-estimand z shortcut is kept for the fixed-SE kinds and stated (4.1) |
| MINOR 3 bounds plumbing | direct construction sites, hazards, the reworded rule, `_level_range` reuse (1, 3.4) |
| MINOR 4 joint rows | per-row statistics and declared rewrites of the two oracle tests (4.1, 6) |
| MINOR 5 identity control wiring | own role and rule, named gain seed, reporting rows under `DIAGNOSTIC_ROLE` (7) |
| MINOR 6 API, docs, notebook omissions | added (4.2, 5) |
| MINOR 7 wording | Borgan and Liestøl as background only; `atanh` gain called empirical with the d = 0 caveat; MOVER rejection on the B(c) argument first (3.3, 12) |
| MINOR 8 isotonic and narrowed bands | `_project_bands`, M10 and M13 reruns, narrowing behaviour stated as intended (4.3) |
| MINOR 9 default runtime | faster Mammen fill; measurement on the fast suite and notebook gate in PR 2 (3.5) |
| NIT 1 | 0.027 (checked: crossing at se of about 0.0268) |
| NIT 2 reason code | declined: `INFERENCE_GAP` kept deliberately (3.4) |
| NIT 3 stream label | spelled as passed (7) |
| NIT 4 sensitivity | stated (7) |
| NIT 5 `collaborative.py` | literal-default comparison and `band_scale` covered (4.1) |
| source 1 (BCD) | BCD 2002 eq. (2.1) cited for the mechanism; the expansions row dropped; why logit and not a score inversion (3.1) |
| source 2 (Hall) | no higher-order claim (3.5) |
| source 3 (empirical against Mammen) | reconsidered: Mammen chosen on the read theory and simulations, with the draws tied (3.5) |
| source 4 (restudentized theory) | the restudentized bootstrap is gone; theory status of the fixed-SE multiplier stated, no claim blocked (3.5) |
| source 5 (MOPM and MOVER) | B(c) cited for the transformed band; the MOVER objection narrowed (3.1, 3.3) |
| owner decisions | two PRs (1, 4, 7, 8); pointwise stays identity (3.2); 10,000 draws kept (3.5) |
