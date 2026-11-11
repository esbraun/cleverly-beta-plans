# band-finite-sample: plan for the six-regimen band of `longitudinal-sdr`

Status: plan, 2026-11-11 (planning step, Opus high). Code base cleverly-tmle main `3fa0ff10`.
Inputs: `band-finite-sample-diagnosis.md` (the core reading), `X39-band-diagnosis.md`.
Probe scripts of this plan: `/tmp/claude-0/-home-user/84f35838-a670-5983-9bce-7f0aa74adeb2/scratchpad/plan/`
(`an1.py`, `an2.py`, `size.py`, `bench.py`). They read the 2,000 refits of the diagnosis
(`.../scratchpad/diag/band_*.parquet`, `b2_*.parquet`) and wrote nothing to either repository.
Every number read on those draws is post hoc and is validated only by the fresh run in section 7.

## 1. Decision summary

| question | decision |
| --- | --- |
| scale of a bounded mean in the band | the logit scale, for every level parameter of a binomial-outcome fit (a probability) |
| scale of a contrast of two probabilities in the band | the logit of its position in its range (-1, 1), which gives the same band as `atanh`. Not identity, not MOVER (section 3.3) |
| general rule | a parameter the fit knows lies in the open interval (a, b) is banded on `logit((psi - a) / (b - a))`. A ratio keeps its log scale. Every other parameter keeps its own inference scale |
| pointwise intervals | unchanged (identity Wald for levels and differences). Reasons in section 3.2. Owner question Q1 |
| estimate on or outside its range | `simultaneous_bands()` raises `CapabilityError` naming the estimate. A fit skips the band and `summary()` states why, as it does for a t reference. No silent identity fallback |
| critical value | a new default kind `"bootstrap_t"`: the empirical (unit or cluster) bootstrap of the influence curves, restudentized in every draw. `"rademacher"`, `"mammen"` and `"normal"` stay as fixed-SE options |
| draws | one default, `n_multiplier=10_000`, for the point and longitudinal paths. The `"auto"` value and the two constants in `methods.py` go |
| default or opt-in | **default** (new argument `band_scale="logit"`, with `"identity"` as the shipped construction). Cost in section 8 |
| study | `longitudinal-sdr` `six_regimens` re-declared on a fresh named seed stream, R = 8,000, with a paired identity-scale control that fails if the transform does nothing (section 7) |
| other band cells | every band cell of the 33 studies moves (the critical value changes everywhere). Regenerate them by an audited targeted rerun of the band-carrying keys, after the SDR cell reads (section 8) |

## 2. What the diagnosis shows, and three corrections from this plan's probes

The diagnosis reproduced all 2,000 registered fits. The estimates are unbiased and jointly Gaussian
enough: studentized by the true SD, the band at the oracle critical value covers 0.948. The loss is
studentization. The reported SE of `ey_regimen[always]` (truth 0.625) correlates -0.52 with the
error, so a high estimate gets a small SE. That is the mean-variance coupling of a Wald interval for
a probability.

Probe `an2.py` adds three readings that change the plan's weighting.

| reading (same 2,000 fits) | value | consequence |
| --- | --- | --- |
| tails of `always` beyond c = 2.69, identity scale | upper 0.0095, lower 0.0045 | the asymmetry the coupling predicts |
| the same, logit scale | upper 0.0050, lower 0.0055; corr(error, logit SE) +0.26 | the transform removes the asymmetry |
| two-sided miss of `always` against nominal, identity | 1.23 times nominal at 1.96, 1.97 times at 2.69 | the scale effect grows with the critical value, so the band feels it far more than the pointwise interval |
| the same, logit | 1.08 times at 1.96, 1.48 times at 2.69 | after the transform the tails are still inflated, uniformly: each estimand misses 0.0080 to 0.0105 against a nominal 0.0071. That is variance-estimation noise, which a fixed-SE multiplier ignores |
| bootstrap-t critical value against Rademacher 20,000 | mean +0.0149; corr(difference, max-t) 0.016 | the bootstrap-t gain is almost all a larger c, the t-versus-z inflation of a studentized max. A constant shift of +0.0149 gives 0.9415 against 0.9430 |
| Rademacher 2,000 against 20,000 draws | 12 replicates gained, 3 lost; mean c difference -0.001 | the diagnosis's "0.0045 from the multiplier" is one paired comparison with 15 discordant replicates. The expected effect is about 0.0004 (bias 0.001 times density 0.16, plus a Jensen term of 0.0002). More draws are for reproducibility of the band (MC SD of c 0.034 at 2,000), not for coverage |
| oracle (true SD) band on the transformed scale | 0.945 | the ceiling the transformed band can reach on this law and n |

The band coverage of each candidate (`an1.py`; rows are the scale, columns the critical value):

| band scale | Rademacher 2,000 (shipped c) | Rademacher 20,000 | Mammen-t 4,000 | empirical bootstrap-t 4,000 |
| --- | --- | --- | --- | --- |
| identity (shipped) | 0.9250 | 0.9295 | 0.9285 | 0.9290 |
| logit means, identity contrasts | 0.9335 | 0.9350 | 0.9365 | 0.9385 |
| logit means, `atanh` contrasts | 0.9375 | 0.9390 | 0.9400 | **0.9430** |
| logit means, MOVER contrasts | 0.9380 | 0.9395 | 0.9400 | 0.9435 |
| arcsine-sqrt means, identity contrasts | 0.9315 | 0.9320 | 0.9325 | 0.9330 |
| arcsine-sqrt means, MOVER contrasts | 0.9345 | 0.9340 | 0.9345 | 0.9370 |

Paired against the shipped band, logit plus `atanh` at the shipped c gains 27 replicates and loses
2. At the bootstrap-t c it gains 40 and loses 4. `atanh` and MOVER disagree on one replicate.

## 3. The fix, with reasons

### 3.1 Logit for probability levels

A logit-scale Wald band is `expit(logit(psi_hat) +/- c * se / (psi_hat (1 - psi_hat)))`. It is
first-order equivalent to the identity band by the delta method, so its asymptotic joint coverage is
unchanged (a fixed number of estimands, a differentiable monotone map with a nonzero derivative).
It keeps every limit inside (0, 1), and on these draws it removes the error-SE coupling (section 2).
The logit beats arcsine-sqrt here (0.9375 against 0.9315 with the same contrasts), and it treats
0 and 1 alike, so the same rule serves survival risks near 0 and response probabilities near 1.
Brown, Cai and DasGupta (2001, 2002) on the binomial Wald failure, and Borgan and Liestøl (1990) on
transformed survival bands, are the literature for this choice; section 12 lists them for local reading.

The critical value needs no change. The max-t statistic is invariant to a per-column rescaling of
the influence curve and the SE, and a delta-method transform with a fixed slope is exactly such a
rescaling. So `c` computed on the identity curves equals `c` on the transformed curves, draw for
draw, for the two-point kinds and for the bootstrap-t (section 3.5). Only `_band_endpoints` maps
differently. For `kind="normal"` the equality is in distribution only, because the eigen
factorization of a rescaled covariance gives different draws from one seed.

### 3.2 Pointwise intervals stay on the identity scale

The pointwise interval of this cell is calibrated (0.9385 to 0.9500), and the scale effect at 1.96
is about a quarter of the effect at the band's 2.69 (section 2). Three things tie the pointwise
interval and not the band: the reported `std_error` (on the inference scale by definition), the
Wald test and p-value it is dual to, and the identity intervals that every comparator in the grid
reports (R `tmle`, `ltmle`, `lmtp`, `drtmle` defaults). A logit pointwise interval for an effect
would disagree with the reported identity p-value near significance. A pointwise change also moves
every truth row and calibration cell of every binary-outcome study, which is a separate claim with
its own declaration. The band has no dual test, so changing its shape breaks nothing.

The cost of this choice is a visible shape difference. Near a boundary the band's upper limit can sit
below the identity pointwise upper limit: at psi = 0.9 with c = 2.69 that happens once se > 0.023.
There the identity interval is the one that is off. The band page must say so in one sentence.
Whether to move the pointwise interval of probability levels to the logit scale is owner question
Q1; it would likely help the pointwise red cells of `strata-boundary-mean`, `X8-drtmle-small-stratum`
and `composite-high-arm`, all probability levels at small effective counts.

### 3.3 Contrasts: the logit of the range, which is `atanh`

A difference of two probabilities lies in (-1, 1). Mapping its range onto (0, 1) and taking the
logit gives `logit((1 + d) / 2) = 2 atanh(d)`. By the scale invariance of section 3.1 the band is the
`atanh` band. So the contrast follows the same rule as the means, and `atanh` is no longer an ad hoc
choice: it is the logit of the parameter's position in its known range.

| option | theory | result on the draws | cost | verdict |
| --- | --- | --- | --- | --- |
| identity | the shipped construction | 0.9335 (logit means) | none | rejected: keeps the coupling of `always vs never` (corr -0.455) |
| range logit (`atanh`) | delta method; the band stays a sup-t rectangle in transformed coordinates (Montiel Olea and Plagborg-Møller 2019), so the max-t statistic is the band's exact inversion and the bootstrap calibrates that statistic | 0.9375 | per-estimand bounds only | **chosen** |
| MOVER (Newcombe 1998; Zou and Donner 2008), built from the arms' logit limits and their IC correlation | published for one interval of a difference of proportions; reduces to Wald when the arm limits are symmetric | 0.9380 (one replicate apart) | each contrast must carry its arms' estimates and correlation through every fit path; the band row needs a root-found statistic | rejected: not a rectangle in any fixed coordinates, so `c` calibrates a different statistic (equivalent only asymptotically); same coverage; much more plumbing |

On the draws the range logit gains 8 replicates and loses none against identity contrasts. No
published source applies `atanh` to a risk difference that this plan knows of. The claim does not
need one: validity is the delta method, and the finite-sample benefit is what the fresh run tests.

### 3.4 Which estimands are bounded, and the boundary rule

`ParameterEstimate` gains `bounds: tuple[float, float] | None = None`: the open interval the
parameter lies in when the fit knows it from the outcome's support. A fit sets it only when
`data.family == "binomial"`.

| estimand kind (binomial outcome) | bounds |
| --- | --- |
| a mean of the outcome under an intervention, regimen, policy, stratum, horizon or the observed law (`ey*`, survival and competing risks, `ey_obs`, dose-response and shift curve levels, incremental means) | (0, 1) |
| a difference of two such means (`ate*`, regimen and policy contrasts, stratum contrasts, ATT and ATC, risk differences of a curve, CDE, natural direct and indirect effects, `par`) | (-1, 1) |
| ratios | none (the log scale already applies) |
| `paf` (scale `fraction`), RMST and RMTL, incidence totals, MSM and blip coefficients, effect-modification and projection coefficients | none |
| any parameter of a continuous outcome, with or without `q_bounds` | none: scaling bounds are a modelling device, often data-derived, and the Bernoulli coupling argument does not apply |
| an estimate from `contrast(..., transform=)` | its own transform wins |

Each target declares whether it is a mean or a difference of means of the outcome; the bound is set
in one helper from that declaration and the family, never from the estimate's name. The
implementer audits every `make_estimate` and `TargetContext.finish` site (19 call sites in 9
modules) and lists the decision for each target in the band page's table.

An estimate with bounds and `psi_hat` on or outside (a, b) has no logit value. Under
`band_scale="logit"` `simultaneous_bands()` and `median_bands()` raise `CapabilityError`
(`RefusalReason.INFERENCE_GAP`) naming the estimate, its value and the alternative
`band_scale="identity"`. A fit's default band is skipped and `summary()` states the reason, the same
handling as a t reference (`estimator.py` 5829, 6268; `tmle.py` 2315). In TMLE and SDR on a binary
outcome this arises only for an arm estimated at exactly 0 or 1, which mostly already carries a
withheld status (`constant_node_plugin`) and so is out of the band. A zero SE inside (a, b) stays as
now: the column is unusable for `c` and its band is the point.

### 3.5 The critical value: restudentized empirical bootstrap

For draw b, take multinomial counts `M_b` over the n units (or the G clusters, on cluster sums) and
form, with C the centered curves:

- `m*_bj = (1/n) sum_i M_bi C_ij`,
- `s*_bj = sqrt((1/n^2) sum_i M_bi (C_ij - mbar*_bj)^2)`, the plug-in SE formula on the resample,
- `t*_b = max_j |m*_bj| / (lambda_j s*_bj)`, with `lambda_j = se_j / s_j` and `s_j` the same formula on
  the full sample.

`c` is the 1 - alpha quantile of `t*`. The factor `lambda_j` carries a reported SE that is not the
plain curve SD (fold-evaluated CV variance, split-adjusted SE, a cluster normalization) at its level.
It equals 1 on an ordinary fit. A draw with `s*_bj = 0` and `m*_bj = 0` contributes 0 for that
column; with `m*_bj != 0` it contributes infinity. The statistic is exactly invariant to a per-column
rescaling, so section 3.1 holds for it.

Why this kind. The fixed-SE multiplier treats the SE as known; the restudentized bootstrap is the
percentile-t, which carries the variance-estimation noise that section 2 measured (the uniform
excess tails after the transform). For one studentized mean the symmetric percentile-t has coverage
error of smaller order than the normal interval (Hall 1992). The empirical bootstrap reproduces the
third and fourth cumulants of the curve, which the symmetric two-sided term needs; wild two-point
weights match the third at most (Mammen 1993). On the draws the empirical bootstrap-t beats Mammen-t
(0.9430 against 0.9400) and the Gaussian-t (identity scale 0.9290 against 0.9260). First-order
validity for a fixed number of estimands is the standard bootstrap of a smooth function of a mean
and covariance, and nothing here claims the higher-order rate for the max over estimands; that is
motivation, read against the sources in section 12, and the registered study is the evidence.

Measured cost (`bench.py`, one core, k = 11):

| n | Rademacher 2,000 | Rademacher 10,000 | bootstrap-t 10,000 |
| --- | --- | --- | --- |
| 2,000 | 0.02 s | 0.07 s | 0.14 s |
| 32,000 | 0.21 s | 0.94 s | 2.17 s |
| 100,000 | 0.56 s | 2.62 s | 10.5 s |

A repeated fit computes one `c` per draw (`median_bands`), so its cost multiplies by the number of
draws. The prototype resampled by `bincount` per draw in blocks; the implementation keeps the
byte-sized blocking of `_two_point_statistics`, draws the counts with a seeded generator, and needs
no `(B, n)` float matrix beyond one block.

### 3.6 Draw count

`n_multiplier=10_000` for every engine. The MC SD of `c` falls from about 0.034 at 2,000 to about
0.015, so the band's half-width is reproducible to about half a percent across seeds. Coverage
moves by about 0.0004 in expectation (section 2), so this is a precision choice, and 10,000 keeps the
bootstrap-t cost under a fit's cost at n up to about 30,000 (table above).

## 4. API and code

| file | change |
| --- | --- |
| `src/cleverly/inference/influence.py` | `ParameterEstimate.bounds` (frozen field, documented under Parameters); `make_estimate(..., bounds=)`; `median_estimates` carries it |
| `src/cleverly/inference/multiplier.py` | `MultiplierKind` adds `"bootstrap_t"`; `multiplier_critical_value`, `simultaneous_bands`, `median_bands` default `kind="bootstrap_t"`, `n_replicates=10_000`, and gain `band_scale: Literal["logit", "identity"] = "logit"`; `_band_endpoints` resolves one transform per estimate (explicit transform, then ratio log, then bounds under `"logit"`, then identity); `SimultaneousBands` gains `band_scale` and `scales: dict[str, str]` (per estimand: `"logit"`, `"range_logit"`, `"log"`, `"identity"` or the transform's name), printed by `summary()` and `to_frame()`; the boundary refusal; the module docstring rewritten (why bootstrap-t, why the transform, the invariance) |
| `src/cleverly/inference/delta.py` | `Transform.range_logit(low, high)` classmethod (module-level functions, picklable), used by the band; `Transform.logit()` is its (0, 1) case |
| `src/cleverly/targets/base.py`, `targets/builtin.py` | each target declares mean, difference of means, or neither; `finish` sets `bounds` from it and the family |
| `src/cleverly/estimators/tmle.py` (1136, 2333), `ctmle.py`, `dose_response.py` (511, 657), `iptw.py`, `_strata.py`, `atmle_result.py`, `effect_curves.py` (858) | defaults `n_multiplier=10_000`, `multiplier_kind="bootstrap_t"`, new `band_scale="logit"`; pass `band_scale` to the band; set `bounds` |
| `src/cleverly/longitudinal/estimator.py` (4331, 6268-6290, 6970, 7237, 7508, 7748), `structural.py` (1346, 1854), `collaborative.py` (1501, 1649 refusal test of non-default values) | the same defaults and argument; regimen means, risks and contrasts set `bounds` |
| `src/cleverly/methods.py` (84-85, 782-825, 984-986, 1239-1307) | `InferenceOptions.band_scale`; `n_multiplier: int = 10_000`; `multiplier_kind="bootstrap_t"`; drop `"auto"`, `DEFAULT_POINT_MULTIPLIER`, `DEFAULT_LONGITUDINAL_MULTIPLIER` |
| `src/cleverly/study.py` (2920-2975) | the narrowed band passes `band_scale=bands.band_scale` |
| `src/cleverly/effect_curves.py` `CurveBand` (`band()`, 274) | default `kind="bootstrap_t"`, `n_replicates=10_000`; no transform (a projection curve has no bounds) |
| `tests/studies/evidence/simultaneous.py` | `inference_scale` reads `result.simultaneous.scales[name]`, so the row statistic is on the band's scale; `joint_coverage_rows` asserts `covered == (statistic <= critical)` for the band row before it returns |
| `src/cleverly/inference/bootstrap.py` `bootstrap_band` | unchanged: a bootstrap kind held diagnostic by `X20-bootstrap` |

Out of scope and unchanged: the pointwise `ci`, `std_error`, p-values, `wald_test`, and every
estimate. The serialized result format changes with the new fields, and no migration is written.

## 5. Documentation

| page | change |
| --- | --- |
| `docs/technical-reference/inference.md` `## Simultaneous bands` and its choice table | the transform rule and its table of bounded estimands, the refusal, the bootstrap-t formula, the draw count and its cost, the shape note of section 3.2, the invariance |
| `docs/technical-reference/scope-and-refusals.md` | the boundary refusal row |
| `docs/technical-reference/method-evidence/sequentially-doubly-robust-estimation.md` | the re-declared cell, its controls and result; the red row and `band-finite-sample` text removed if it passes |
| `docs/technical-reference/method-evidence/default-simultaneous-bands.md` and every study page whose band cell is regenerated (section 8 list) | regenerated numbers through `tests/studies/evidence/claims.py` |
| `docs/technical-reference/method-evidence/red-cells.md`, `validation-grid.md`, `evidence.md` (rows 500, 509), `longitudinal-tmle.md` (2068) | cell counts and owner text |
| `docs/roadmap.md` `band-finite-sample` row | drop the cells that pass; rewrite the reading for any that stay red |
| `docs/user-guide/results-assessment.md`, `longitudinal.md`, `survival.md` (data-scientist pages that mention the band) | one plain sentence: for a probability the band is built on the log-odds scale so it stays between 0 and 1, and it can be asymmetric. Reader review per the guide |
| `src/cleverly/inference/multiplier.py` docstrings, the estimator docstrings of `n_multiplier`, `multiplier_kind`, `band_scale` | numpydoc `name : type`; an `Examples` block for `band_scale` only if `simultaneous_bands` is on the task spine |
| notebooks that print a band (`docs/examples/longitudinal-survival`, `interventions`, `treatment-rules`, `weekly-outcomes`, `sequential-offers`, `schedules-and-intensity`, `discharge-to-readmission`, `msm-projections`, `model-based-over-time`; the implementer greps the stored outputs) | re-execute with `scripts/execute_notebook.py`, then `pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow` |

Then `python -m tests.prose`, judge each finding, `--update`, record reasons in
`tests/prose-report.md`, and `nox -s docs`.

## 6. Unit tests (fast tier)

All in `tests/unit/test_inference.py::TestSimultaneousBands` and a new
`tests/unit/test_band_scale.py`. Explicit learners, compact data.

| test | what it pins | why it can fail |
| --- | --- | --- |
| endpoint law | for a binary-outcome TMLE with `ey1` near 0.85 and `ate` near 0.4, band limits equal `expit(logit(p) +/- c se / (p(1-p)))` and `tanh(atanh(d) +/- c se / (1-d^2))` to 1e-12 | nonzero witness: at these values the upper and lower distances differ by more than 1e-3. At p = 0.5 or d = 0 the asymmetry vanishes, so the test asserts its witness values are far from both |
| deliberate mutation of the transform | monkeypatch the resolver to return identity for bounds (0, 1), then for (-1, 1); each endpoint test fails | proves the test sees the transform of means and of contrasts separately |
| wrong slope | a mutant that skips the division by `p(1-p)` fails both the endpoint law and the row consistency check | catches a scale applied to the centre but not the SE |
| invariance of `c` | for `"rademacher"`, `"mammen"` and `"bootstrap_t"`, rescaling column j of the curve and SE by `a_j` (including a negative `a_j`) leaves `c` equal to 1e-12, same seed | negative control: rescaling the curve without the SE moves `c` |
| `c` independent of `band_scale` | `simultaneous_bands(..., band_scale="logit").critical_value == ...("identity")` exactly | |
| bootstrap-t longhand | the vectorized statistic equals a loop of index resamples on n = 37, k = 3, B = 64, and the cluster version equals a loop over resampled clusters | mutant without restudentization (fixed SE) gives a different `c`; mutant with `lambda_j = 1` fails on an estimate whose SE is scaled |
| block independence | the block size does not change the bootstrap-t draws (as the existing Rademacher test) | |
| bounds plumbing | `bounds` is (0, 1) on `ey*`, (-1, 1) on `ate*`, `None` on ratios, `paf`, RMST, MSM coefficients, and on every estimate of a continuous outcome with `q_bounds`; survives `median_estimates`, `CausalStudy` narrowing and `save`/`load` | a target table in the test lists every builtin target, so a new target without a decision fails |
| continuous outcome | the band of a continuous-outcome mean equals the identity band | |
| boundary refusal | an estimate with bounds at 0, at 1 and outside raises `CapabilityError` naming it; the fit returns `simultaneous=None` and `summary()` prints the reason; `band_scale="identity"` builds the band | |
| repeated fit | `median_bands` uses the per-draw bootstrap-t `c` and the transformed endpoints around the combined estimate | |
| joint row consistency | `joint_coverage_rows` on a transformed band records the statistic on the band's scale and `covered == (statistic <= critical)` | the assertion inside the helper fails on the wrong-slope mutant |
| committed-artifact check | for every registered study, every `*__simultaneous_band` row satisfies `covered == (estimate <= std_error)` | generalizes the check in `test_band_shortfall_reading.py` to every band row |

## 7. The registered study: `longitudinal-sdr` `six_regimens`, re-declared

**Declaration** (a fresh declaration commit before any run, stating the library change, this plan,
and that the scale and critical value were chosen on the registered draws of this cell).

| item | value |
| --- | --- |
| law, estimator, n | unchanged: `tests.discrete_law_longitudinal`, SDR with the study's `discrete_fit(..., simultaneous=True)`, n = 2,000, the 11 band estimands |
| seeds | a fresh named stream: `stream_seed(STUDY, "property_sample", "simultaneous_coverage", "six_regimens", "band-finite-sample", r)`. The cell label stays `six_regimens`; the old draws are not reused |
| replicates | R = 8,000 (section 7.2) |
| configuration | the shipped defaults after this change: `band_scale="logit"`, `multiplier_kind="bootstrap_t"`, `n_multiplier=10_000`, `random_state=0` as the study already sets |
| publication | the study stays `reporting` (its `X4-finite-sample` cell is red). This cell's verdict is declared gated in the sense that the owner row closes only on its pass, decided now, before the run |

**Cells on the same fits.**

| cell | role | rule | expected (post hoc reading) |
| --- | --- | --- | --- |
| `six_regimens__simultaneous_band` | positive | 99% exact joint-coverage interval inside (0.92, 0.98), unchanged | 0.943 |
| `six_regimens__pointwise_joint_control` | control | 99% upper endpoint below 0.95, unchanged | 0.70 |
| `six_regimens__identity_scale_control` | paired control | the identity-scale band at the same `c` (`band_scale="identity"`, same seed; a run-time assertion checks the two critical values are equal). Verdict on the pair: the 99% lower bound of the paired coverage gain (`coverage_gain_interval`) is at least 0.002. A null transform gives a gain of exactly 0 on every replicate and fails | gain 0.014 |
| `six_regimens__shipped_band_reporting` | reporting, no verdict | identity scale, Rademacher, 2,000 draws: the band as it shipped | about 0.925 |
| `six_regimens__fixed_se_band_reporting` | reporting, no verdict | logit scale, Rademacher, 10,000 draws: what the bootstrap-t adds | about 0.939 |

The two reporting rows give the decomposition (scale, then critical value) on fresh draws. They carry
no verdict, so they cannot turn the family red, and that is declared before the run.
`tests/unit/test_simultaneous_cell_design.py` keeps its can-fail check for the pointwise control;
add the identity-control pair to it with the mutation argument above.

### 7.1 Gated versus reporting, decided before the run

Gated (decide the owner row): the band cell, the pointwise control, the paired identity control.
Reporting: the two decomposition rows. Nothing else in `longitudinal-sdr` reruns; its other cells'
fits do not call the band (`simultaneous=False` in `_sdr` defaults), so their rows are unaffected.

### 7.2 Size by the arm-pooled predictive rule

Predictive for the band's true coverage: normal, centre 0.940, SD 0.0068. The centre is the post hoc
reading 0.943 minus a declared selection allowance of 0.003 (the choice was the best of about 15
scale and critical-value combinations on these draws). The SD combines the binomial SE of the shipped
reading (0.0059, R = 2,000) and the SE of the paired gain (0.0033, 44 discordant replicates). The pass
event is the exact 99% interval inside (0.92, 0.98). The gain clause uses a predictive gain of
0.014 with SD 0.0027.

| R | band pass | gain clause | family (control about 1) |
| --- | --- | --- | --- |
| 6,800 | 0.940 | 0.999 | 0.938 |
| 7,600 | 0.949 | 0.999 | 0.948 |
| **8,000** | **0.951** | **0.999** | **0.950** |
| 8,000 at the unadjusted centre 0.943 | 0.981 | | |
| 4,800 at the unadjusted centre | 0.954 | | |

R = 8,000 is the smallest multiple of 400 that reaches 0.95 under the declared predictive. Without
the bootstrap-t (centre 0.9375) no R up to 8,000 reaches 0.95 (0.912 at 8,000), which is the
statistical reason the critical value is part of the fix and not an extra.

Cost: about 0.85 s per replicate (0.6 s fit, 0.14 s bootstrap-t, 0.09 s for the two reporting
critical values), so 1.9 CPU-h, about 30 minutes on four cores.

### 7.3 Runner brief outline (for the Sonnet runner, after the Opus medium design review)

1. Check out the declared commit; clean tree; `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`.
2. Smoke: the study's regenerate with `--replicates 20 --output <scratch>`, band keys only if the
   tool allows; check that the five cells appear, that the identity control's critical value equals
   the band's on every row, and that `covered == (estimate <= std_error)` on every band row. Paste
   timings. Commit nothing.
3. Declared run: the study's regenerate (or the targeted band tool of section 8 restricted to this
   study) into an empty `--output`, `--jobs 4`. Do not add replicates, change seeds or rerun on a
   failure; a raised fit stops and is pasted.
4. Copy the artifacts, commit LF, push. Report the five cells' rows. The planning thread reads the
   verdicts; the runner does not edit docs or verdicts.

## 8. Every other band cell moves: regeneration

The critical-value change moves every band row of every registered study; the transform also moves
the endpoints of probability estimands. No other row moves: the band uses its own generator
(`np.random.default_rng(random_state)` in `multiplier_critical_value`) and changes no estimate or SE.
So the work is the band rows of 33 studies (about 80 cells, about 395,000 band fits in all; the
list is `grep -l simultaneous_band tests/canonical/*/properties.csv`).

**Route: an audited targeted rerun of band-carrying keys**, under
`docs/development/testing-strategy.md#targeted-reruns` and the record of
`method-benchmarking.md#targeted-regeneration-record`, modelled on
`tests/studies/evidence/seed_repair.py` (mode `targeted_band_rerun`). Before any fit, the tool lists
each study's keys whose cells include a `simultaneous_coverage/*__simultaneous_band` cell. It refits
those keys with their committed seeds, requires every non-band row of each key to reproduce its
committed `csv_text` exactly (the replay witness: pointwise controls, and co-fitted cells such as
the 13 calibration cells that `sdr_repeated`'s band shares), replaces only the band rows, and
re-summarizes with the study's own `summarize_properties`. Primary, reference and equivalence
artifacts stay byte-identical, so no R container runs, which matters because many of these studies
have a comparator. The design (law, n, R, seeds, margins) is unchanged, so no fresh declaration is
needed: the method was chosen on the `longitudinal-sdr` draws only, and these draws act as independent
checks.

The implementer first audits the 33 modules' key interfaces and lists the route per study in the PR.
A study whose keys the tool cannot reach falls back to a complete property-phase rerun
(`--reuse-subject` where it has no reference).

**Cost estimate** (to be replaced by a step-0 timing of five keys per study):

| group | band fits | per fit | CPU-h |
| --- | --- | --- | --- |
| n up to 5,000, 25 studies (`default_bands` 61,600; C-TMLE extensions 59,200; point survival family 86,400 rows, partly shared fits; the rest) | about 295,000 | 0.3 to 2 s | 40 to 160 |
| `sdr_repeated` (38,000 at n = 32,000) | 38,000 | 1.2 s measured | 13 |
| other large n: `lmtp_ltmle_competing`, `longitudinal_repeated_crossfit`, `longitudinal_incremental_dropout`, `ipsi_repeated`, `ltmle_repeated`, the two long-horizon studies | about 50,000 | 1 to 60 s | 100 to 220 |
| bootstrap-t overhead (B = 10,000, times the draws of a repeated fit) | all | 0.1 to 30 s | 50 to 100 |
| **total** | | | **about 200 to 500 CPU-h**, 50 to 125 wall-hours on one four-core runner; the studies are independent, so several runners can split them |

**Red cells that move.** All nine readings of `tests/unit/test_band_shortfall_reading.py` are
rebuilt or removed: `six_regimens` (fresh run), and `all_reported` of `ltmle_survival`,
`categorical_ltmle`, `categorical_ltmle_crossfit`, `cde_z0`, `clustered_regimens` (owner
`band-finite-sample`), `strata` and `crossfit_strata` (`strata-boundary-mean`), `arms`
(`F4-calibration-draws`); also `three_arm_active` of `drtmle_oat_per_arm` (0.871). Each reads its
new verdict at its registered budget and margin. A cell that passes leaves its owner row and the
ledgers (`red-cells.md`, `_support_rows.py` 2479-2527, `support_dispositions.py`, `red_cells.py`
inputs). A cell that stays red keeps its owner with a rebuilt reading. A green cell that turns red is
diagnosed before anything else (section 9).

**Order.** Wave 1 is the `longitudinal-sdr` cell (section 7) on the final library code. Wave 2 runs
only after Wave 1 reads, so 200 to 500 CPU-h are not spent on a method that failed its validation.
Everything lands in one change, as `docs/architecture-invariants.md` ("Option defaults keep the
shipped code path", reconsider clause) requires for a default moved on purpose. Run the fast suite,
the property differential job, the slow notebook tests for the re-executed stems, and `nox -s docs`
before handoff.

**Opt-in alternative, for the record.** Keeping `band_scale="identity"` and Rademacher as defaults
and validating the options in a new cell would cost about 2 CPU-h and would formally close the owner
row ("a small-sample interval correction with its own registered study"). It leaves every default
user with the band this study shows under-covers, so it is the cheaper option with poorer results,
and this plan does not recommend it.

## 9. Risks

| risk | effect | handling |
| --- | --- | --- |
| the post hoc gain does not replicate | the fresh band reads near 0.935 and fails | the selection allowance and R = 8,000 are sized for it; the route of section 10 |
| bootstrap-t over-covers on heavy-tailed curves (long-horizon kurtosis near 4,000, positivity-limited fits) | a cell near 0.96 (`long_horizon_categorical_ltmle` 0.9605, `m_ltmle` 0.9604, DR-TMLE 0.958) crosses the 0.98 ceiling | Wave 2 reads each; a cell above the ceiling is diagnosed (is `c` driven by a few resamples with tiny `s*`?) before any verdict is accepted; no margin moves |
| a green cell turns red | a regression in a shipped claim | stop Wave 2 for that study; diagnose; the default does not merge until the cell is understood |
| cost of the bootstrap-t at large n with repeats | user-facing slowness (10 s per draw at n = 100,000) | documented in the band page with `n_multiplier` and `multiplier_kind="rademacher"` as the faster options |
| a target mislabelled as bounded | a band on the wrong scale for a coefficient | the target table test of section 6 fails on any undeclared target; the bound comes from a declaration, never a name |
| the targeted tool cannot reach some study's keys | more compute (complete property phases) | the per-study audit lists the fallback before Wave 2 is queued |
| the band now differs in shape from the pointwise interval | reader confusion near a boundary | the sentence of section 3.2 on the band page and the user-guide note |

## 10. If the fresh run is still red

Nothing loosens: no margin, R, law, n, label or seed changes, and no rerun on new seeds to try again.

1. Read the declared decomposition from the fresh rows: the shipped-band and fixed-SE reporting rows,
   the paired gain, the per-estimand tails on the band scale (add a sidecar of per-estimand
   `psi`, `se` for the band fits to the run's scratch so the reading needs no refit).
2. If the gain clause passed and the band reads above the shipped band, the method works as designed
   and the remaining loss is finite-sample. The cell stays red under `reporting` with
   `band-finite-sample` and a rebuilt reading; the library change still ships if no green cell
   regresses in Wave 2, because it is the better band. That is an owner decision at that point.
3. A further correction (for example the bootstrap-t applied to the nonlinear transformed statistic,
   `logit(psi_hat + m*)`, which also carries the transform's curvature) is a new method with its own
   fresh declaration, named stream and sizing, not a rerun of this cell.
4. If the gain clause failed, the transform did not act: treat it as a defect, fix, and re-declare.

## 11. Open questions for the owner

1. **Q1, pointwise scale.** Keep pointwise intervals on the identity scale (this plan), or also move
   the pointwise interval of probability levels (not differences) to the logit scale? The latter is
   recomputable from committed `estimate` and `std_error` columns without refits, but it rewrites the
   truth rows and calibration cells of nearly every binary-outcome study and breaks comparator
   interval parity. It would likely help three pointwise red-cell owners.
2. **Q2, one change or two.** This plan lands the default and all regenerated band cells together.
   Splitting into (A) options plus the fresh SDR cell with explicit options and (B) the default flip
   plus Wave 2 is possible; B would then reproduce A's SDR rows byte for byte, a free replay witness.
3. **Q3, draw count.** 10,000 is a precision choice (coverage effect about 0.0004). Accept, or prefer
   5,000 to halve the large-n cost (MC SD of `c` about 0.021)?

## 12. Sources to read locally

arXiv and journal sites are not reachable from this cloud session, so none of these was opened here.
The plan's claims do not rest on recall of their contents beyond what each row says depends on them.

| source | claims that depend on it |
| --- | --- |
| van der Vaart (1998), *Asymptotic Statistics*, ch. 3 (delta method) and ch. 23 (bootstrap) | first-order validity of the transformed band and of the bootstrap-t critical value for a fixed number of estimands |
| Montiel Olea and Plagborg-Møller (2019), *J. Applied Econometrics* 34(1), "Simultaneous confidence bands: theory, implementation, and an application to SVARs" | the sup-t band as a rectangle in chosen coordinates, and its calibration by the quantile of a max-t statistic (section 3.3's argument against MOVER) |
| Chernozhukov, Chetverikov and Kato (2013), *Ann. Statist.* 41(6), and (2017), *Ann. Probab.* 45(4) | multiplier and empirical bootstrap validity for maxima of (studentized) sums |
| Deng and Zhang (2020), *Ann. Statist.* 48(6); Chernozhukov, Chetverikov, Kato and Koike (2022), *Ann. Statist.* 50(5) | whether the empirical bootstrap or third-moment-matched wild bootstrap is more accurate for maxima (motivation for `"bootstrap_t"` over Mammen) |
| Hall (1992), *The Bootstrap and Edgeworth Expansion*, ch. 3; Hall (1988), *Ann. Statist.* 16 | the symmetric percentile-t coverage error for one studentized mean |
| Mammen (1993), *Ann. Statist.* 21 | which moments a wild bootstrap matches |
| Brown, Cai and DasGupta (2001), *Statist. Sci.* 16(2); (2002), *Ann. Statist.* 30(1) | identity Wald failure for a proportion; logit and arcsine interval expansions |
| Borgan and Liestøl (1990), *Scand. J. Statist.* 17; Bie, Borgan and Liestøl (1987), *Scand. J. Statist.* 14 | transformed pointwise intervals and bands for survival curves in small samples |
| Newcombe (1998), *Statist. Med.* 17 (both 1998 papers); Zou and Donner (2008), *Statist. Med.* 27 | MOVER for differences of proportions (the rejected option) |
| R `drtmle` 1.1.2, `R/confint.R` lines 146-167 | the transform form already mirrored in `Transform` |
