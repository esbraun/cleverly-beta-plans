# X20 plan: contrast and test conveniences

Row: main-roadmap priority 1.1, `docs/roadmap.md` section `### X20. Contrast and test conveniences`
(lines 310-327 at `origin/main` 8ec68865). Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20`,
branch `agent/beta-x20`. Revision 2: adopts every finding and decision of `X20-plan-review.md`
(section 6, "Review disposition"). RM37 is merged on `origin/main` at `6a55f038`. RM36 merges during
implementation. Paths below are relative to the worktree.

Scratch inputs kept beside this plan (not repo files):
`scratch_ctmle_functions.R`, `scratch_ctmle_functions_discrete.R`, `scratch_ctmle_discrete.R`
(R `ctmle` at the pinned commit `18de559`, fetched from GitHub), and `scratch_x20_timing.py`
(LTMLE fit timings used for the bootstrap budget).

---

## 1. Scope

### 1.1 The row, quoted

> One pull request delivers the six parts. Each part reads shipped influence curves, so none needs
> new theory. Each part is an exact delta-method or linear-functional computation.

| part | what to add (quoted) | comparator (quoted) |
| --- | --- | --- |
| (a) | "risk ratio and odds ratio of two regimens, and of two survival or cumulative-incidence values at a horizon, on the log scale. Today `contrast(fn, names, scale="ratio")` is the only route" | `lmtp_contrast(type = "rr")` and `"or"` in `lmtp` 1.5.4; `RR` in `concrete` |
| (b) | "a `pvalue` and a Wald test against a declared null value. Today `pvalue` tests 0, or 1 for a ratio" | `wald_test(null = )` in `drtmle` 1.1.2 |
| (c) | "an interval computed on the scale of a user transform `f` and mapped back with its inverse, beside the shipped `contrast(fn, gradient=)`" | `ci(contrast = list(f, f_inv, h, fh_grad))` in `drtmle` 1.1.2 |
| (d) | "RMST up to a declared horizon, as the linear contrast of the survival curve over the horizon grid, with its contrast between regimens" | none |
| (e) | "document `plugin_interval` on the greedy, ordered and discrete paths as the interval that R `ctmle` reports, with no coverage claim. Add the `calc_varIC(ICg = TRUE)` logistic-estimation term as an opt-in diagnostic under a `plugin_` name. The `working_mechanism_plugin` status does not change" | `ctmle` 0.1.2, `R/functions.R`, lines 39 to 60, at `18de559` |
| (f) | "the `n_bootstrap=` option, which `LTMLE` refuses today. Write its resampling and replay contract first: what each replicate refits, how a cluster and a censored row resample, and which status a replicate carries" | none |

Acceptance (quoted): "an exact-law test for each part, and a mutation control for each transform
and gradient. Part (e) adds no status change. A test pins that `ci`, `pvalue` and `std_error` still
refuse on those paths. Part (f) needs a registered coverage study before its interval is
inferential."

### 1.2 Definition-of-done items and how each applies

| DoD item (roadmap lines 192-206) | applies? | how this PR meets it |
| --- | --- | --- |
| estimand registered and covered both ways by oracle and evidence gates in `tests/unit/test_registry.py`, with an evidence row | partly | No part adds a `Target`. `TestEvidenceManifest` keys on `TARGETS` only, and LTMLE parameters already sit outside the registry (`evidence.md` "Longitudinal estimands outside the target registry"). Post-fit outputs cannot enter `TARGETS` (a `Target` needs a fluctuation group and `build(ctx)`). So the registry gate is not applicable. The evidence half applies: add a new `evidence.md` section "Post-fit functionals of reported estimates" with one row per new output, naming its instruments and what none can see (section 3.4) |
| every well-posed composition still refused has a pre-fit test pinning the refusal and message | yes | Section 2.8 lists each refusal with exact text; each gets a test in `tests/unit/test_refusals.py` or the part's module |
| signs, masks, guards, counterfactual blocks that can vanish at truth have a nonzero witness or mutation control | yes | Section 3.1 gives one mutation per transform and gradient. Part (e)'s `term1` vanishes at a correct outcome regression, so its witness runs at a misspecified `Q` |
| cross-module changes satisfy the architecture invariants | yes | All result algebra goes in `inference/results.py` and `inference/delta.py` (invariant at `architecture-invariants.md:288-292`). New spread names go through `spread_name` (`:134-137`). Survival stays a derived scale (`:494-495`) |
| reader-facing behavior, methods, references, evidence updated | yes | Section 4, docs block |
| every relevant check run locally and CI green | yes | Section 4, checks block |

### 1.3 Comparator parity table

| feature | comparator and its API | cleverly API after this PR | note |
| --- | --- | --- | --- |
| RR between two fitted means, log-scale Wald CI | `lmtp_contrast(fit, ref = fit0, type = "rr")`, eif `IC1/psi1 - IC0/psi0` (`lmtp` `R/contrasts.R` L19-57 via `ife` 0.2.3 operators) | `result.ratio(numerator, denominator)` on `TMLEResult` and `LongitudinalResult` | `lmtp` p-value tests ratio 1, fixed. cleverly adds any null through (b) |
| OR between two fitted means | `lmtp_contrast(type = "or")`, eif `IC1/(psi1(1-psi1)) - IC0/(psi0(1-psi0))` | `result.ratio(..., kind="or")` | same formula as `log_odds_ratio_influence` (`inference/delta.py`) |
| RR against a numeric reference | `lmtp_contrast(ref = 0.3)` (warns: anti-conservative unless known) | not offered | Rejected: a numeric reference is a known constant, so `result[name].wald_test(null=...)` on the level, or a transform, answers the same question without the warning case |
| RR of cumulative incidence at a horizon | `concrete` "Rel Risk" (`R/getOutput.R` L127-138; linear-scale CI, SE ignores arm covariance) | `result.ratio("cif_regimen[a, cause @ t=h]", "cif_regimen[b, cause @ t=h]")` | cleverly uses the joint curve and the log scale, as `lmtp` and `tmle3` do. Recorded as a deliberate difference from `concrete` |
| RR of survival at a horizon | none ships it directly | `result.ratio(..., view="survival")` on a one-cause survival fit | the complement view, as `curve(scale="survival")` |
| Wald test at any null, plain mean | `wald_test.drtmle(null=)`, `z = (est - null)/sqrt(cov[j,j])` (`drtmle` `R/test.R` L85-183) | `estimate.wald_test(null=...)` | |
| Wald test of a transformed contrast | `wald_test(contrast = list(f, h, fh_grad), null=)`, `z = (f(h) - f(null))/se` | `result.contrast(h, names, transform=..., gradient=...).wald_test(null=...)` | null given on the `h` scale, mapped by `f`, as in `drtmle` |
| CI on a user transform | `ci.drtmle(contrast = list(f, f_inv, h, fh_grad))`: `f_inv(f(h) ± z·sqrt(gᵀΣg))`, `g` the gradient of `f∘h` (`drtmle` `R/confint.R` L146-167) | `result.contrast(h, names, transform=Transform(...), gradient=...)` | cleverly takes the gradient of `h` and the derivative of `f` and applies the chain rule. `drtmle`'s `fh_grad` form is reproduced by a test |
| p-value and CI of a ratio contrast written by hand | none | `result.contrast(fn, names, scale="ratio")` now works | **defect today**: `.ci`, `.pvalue`, `.to_dict()` raise `ValueError: a ratio-scale estimate requires log_psi`, and `.std_error` returns the psi-scale SE under a log-scale label (probe in section 5, R1) |
| RMST | none of the pinned packages. `survtmlerct` (Díaz) `R/funs_rmst.R` L145-157 sums the survival curve over the grid | `result.rmst(regimen, horizon, versus=None)` | linear functional of reported risks |
| restricted mean time lost per cause | none | `result.rmtl(regimen, horizon, cause, versus=None)` on a competing-risk fit | breadth: same linear map over `cif_regimen` |
| C-TMLE interval as R reports it | `ctmleDiscrete` `CI`/`var.psi` use `calc_varIC(..., ICg=TRUE)` at `best_k` (`R/functions_discrete.R` L200-201 in `evaluate_candidates`; `R/ctmle_discrete.R` L183-196) | `logistic_plugin(result)` returns the ICg-corrected plug-in curve and interval under `plugin_logistic_*` names | **finding**: R's reported interval is the ICg-corrected one, not `plugin_interval` (section 2.6) |
| full-refit bootstrap on longitudinal fits | none of the pinned packages (R `ltmle` has none; `lmtp` none) | `LTMLE(n_bootstrap=..., bootstrap_resampling=...)` and `Inference(n_bootstrap=...)` on a `LongitudinalTreatment` study | needs the new registered study (section 3.3) |

---

## 2. Design

All new public names follow the codebase: `ParameterEstimate` methods, `TMLEResult` and
`LongitudinalResult` methods that delegate to one function in `cleverly.inference.results`, names
built forward (never parsed) with `parameter_name`-style brackets and `parameter_index`.

### 2.1 Shared algebra (one implementation, `inference/results.py` and `inference/delta.py`)

New functions in `cleverly.inference.results` (exported in `__all__`):

```python
def ratio_contrast(
    estimates: Mapping[str, ParameterEstimate],
    numerator: str,
    denominator: str,
    *,
    kind: Literal["rr", "or"] = "rr",
    complement: bool = False,
    n: int,
    cluster: IntArray | None = None,
    alpha: float = 0.05,
    name: str,
) -> ParameterEstimate: ...

def linear_functional(
    estimates: Mapping[str, ParameterEstimate],
    weights: Mapping[str, float],
    *,
    constant: float = 0.0,
    n: int,
    cluster: IntArray | None = None,
    alpha: float = 0.05,
    name: str,
    scale: Scale,
) -> ParameterEstimate: ...
```

- `ratio_contrast` selects with `select_estimates`, checks `covariance_rule` and `inference_status`
  exactly as `smooth_contrast` does, and requires both inputs at `scale == "level"`. With
  `complement=True` it maps each level to `1 - psi` and its curve to `-IC` first. It then calls the
  existing `log_ratio_influence` or `log_odds_ratio_influence` (their `ValueError` texts for
  `psi <= 0` or `psi` outside `(0, 1)` stay) and builds the estimate with
  `make_estimate(..., scale="ratio", log_psi=...)`, as `ratio_estimates` does.
- `linear_functional` returns `constant + sum_k w_k psi_k` with curve `sum_k w_k IC_k`, through
  `smooth_contrast` with an analytic gradient (so it is exact, not a central difference). RMST and
  RMTL use it.
- `smooth_contrast` gains `transform: Transform | None = None` (2.3) and fixes `scale="ratio"`:
  with `scale="ratio"` the function value `v` must be `> 0` (else `ValueError` "a ratio-scale
  contrast needs a positive value; got ..."), and the estimate stores `log_psi = log(v)` and the
  curve `IC_v / v`. This is the chain rule for `log`. It removes the defect R1.

New in `cleverly.inference.delta`: `Transform` (2.3) and the pure helper
`wald_statistic(value, null, std_error) -> (z, pvalue)`; `two_sided_pvalue` becomes
`wald_statistic(estimate, 0.0, se)[1]` so there is one formula.

### 2.2 Part (b): a Wald test at a declared null

```python
@dataclass(frozen=True)
class WaldTest:            # cleverly.inference.WaldTest
    name: str              # the estimate's name
    null: float            # on the reported scale, as the caller wrote it
    null_inference_value: float  # the null on the inference scale (log for a ratio, f(null) for a transform)
    statistic: float       # (inference_value - null_inference_value) / std_error
    pvalue: float          # two-sided normal
    scale: Scale

class ParameterEstimate:
    def wald_test(self, null: float | None = None) -> WaldTest: ...
```

- `null=None` means the scale's default null: 0 for level, difference and fraction, 1 for ratio,
  and for a transformed estimate the default of its `scale` mapped by `f` (2.3).
- Mapping of the null: ratio scale `log(null)`, so `null` must be `> 0`
  (`ValueError: a ratio-scale null must be positive; got ...`). Transform: `f(null)` must be finite
  (`ValueError` naming the transform and the value).
- Status: calls `refuse_inference(self.inference, operation=".wald_test()")` first, so every
  non-inferential fit refuses it exactly as `.pvalue` does. No diagnostic twin is added: a
  diagnostic estimate reports no p-value under any name (`influence.py` comment at
  `_DIAGNOSTIC_NAMES`).
- `pvalue` stays a property and returns `self.wald_test().pvalue`. One body, so the shipped p-value
  and the test agree bit for bit (a test pins this on every registered target of a fit).
- `to_dict()` does not change (the test is a call, not a column).
- Math: `z = (ψ̃ - ν̃)/se(ψ̃)` with `ψ̃` and `ν̃` on the inference scale, `p = 2Φ(-|z|)`. Same
  as `drtmle` `wald_test` for a plain mean and for a list contrast.

### 2.3 Part (c): an interval on a declared transform

```python
@dataclass(frozen=True)
class Transform:           # cleverly.inference.Transform
    name: str
    forward: Callable[[float], float]
    inverse: Callable[[float], float]
    derivative: Callable[[float], float] | None = None   # None: central difference

    @classmethod
    def log(cls) -> Transform: ...      # forward=np.log, inverse=np.exp, derivative=1/x
    @classmethod
    def logit(cls) -> Transform: ...    # forward=logit, inverse=expit, derivative=1/(x(1-x))
```

`TMLEResult.contrast` and `LongitudinalResult.contrast` gain `transform: Transform | None = None`.
`ParameterEstimate` gains one field `transform: Transform | None = None` (frozen dataclass, after
`inference`). The existing `scale="ratio"` and `log_psi` path is not refactored.

- Estimate: `psi = h(ψ̂)`, the contrast on its own scale, as `drtmle` reports it.
- Curve: `IC_f = f'(h(ψ̂)) · ∇h(ψ̂)ᵀ IC`, the chain rule. `∇h` comes from `gradient=` or central
  differences. `f'` comes from `Transform.derivative` or a central difference.
- `inference_value` returns `f(psi)` when `transform` is set.
- `_wald_interval`: `(lo, hi) = f(psi) ± z·se`, then `sorted((f_inv(lo), f_inv(hi)))`. Sorting makes
  a decreasing `f` correct. A `drtmle` row would not sort; a test states the difference.
- `pvalue` and `wald_test(null)` use `f(null)` (2.2). If `f` of the scale default null is not
  finite (for example `log(0)` on a difference), `pvalue` raises
  `ValueError: the default null 0 has no value under the transform 'log'. Call wald_test(null=...) with a null inside the transform's domain`.
- `scale` stays the caller's argument and names the reported scale of `psi`. With `transform=`,
  `scale` must be `"level"` or `"difference"`; any other value raises `ValueError` ("with
  transform=, scale names the scale of psi and must be 'level' or 'difference'; the transform
  carries the inference scale"). This covers `scale="ratio"` together with `transform=`.
- `to_dict()` adds `"transform": name` and `"transform_psi": f(psi)` when set, as the ratio
  precedent emits `log_psi` (`influence.py:516-517`). `spread_columns` is unchanged (it reads
  `_wald_interval`).
- Two mechanisms for one idea: `scale="ratio"` with `log_psi` and `transform=Transform.log()`.
  This PR keeps both, because the ratio path is stored on every registered `rr`/`or` estimate and
  its saved artifacts and frames name `log_psi`. A comment in `inference/results.py` records the
  reason, and a test pins that `contrast(h, names, transform=Transform.log())` and
  `contrast(h, names, scale="ratio")` give the same `std_error`, interval and p-value bit for bit
  on `h = p0/p1` with an analytic gradient.
- A transformed estimate never reaches a fit's `estimates`. A test pins this for every result
  constructor path (fit, `CausalStudy` narrowing, replay), so the replay comparison in 2.7 needs
  no `transform` stripping.
- Persistence: a `Transform` built from lambdas does not pickle. The built-in `log` and `logit`
  use module-level functions and pickle. The docstring states this. Results never store a
  transformed estimate, so `result.save()` is unaffected.
- Status: inherited through `smooth_contrast`, so a transformed contrast of non-inferential
  estimates refuses `ci`, `pvalue`, `wald_test` and keeps `plugin_interval`, which maps through
  the inverse too (it shares `_wald_interval`).
- Simultaneous bands: not affected. A fit never reports a transformed estimate, and
  `simultaneous_bands` on user-supplied transformed estimates builds on `inference_value` and
  then must map back. Add one line to `simultaneous_bands`: when an estimate carries a transform,
  map its band through `inverse` and sort, as the ratio branch exponentiates
  (`multiplier.py:489-493`). A test pins it.

### 2.4 Part (a): ratio contrasts on every result

```python
class TMLEResult:
    def ratio(self, numerator: str, denominator: str, *, kind: Literal["rr", "or"] = "rr",
              name: str | None = None) -> ParameterEstimate: ...

class LongitudinalResult:
    def ratio(self, numerator: str, denominator: str, *, kind: Literal["rr", "or"] = "rr",
              view: Literal["risk", "survival"] = "risk",
              name: str | None = None) -> ParameterEstimate: ...
```

Also add `ratio` to the `CausalResult` protocol in `study.py` (both concrete results implement it,
and a method read cannot raise, so the runtime presence check stays safe; see the protocol's Notes).

Math: `log RR = log ψ_a - log ψ_b`, `IC = IC_a/ψ_a - IC_b/ψ_b`. `log OR` with
`IC = IC_a/(ψ_a(1-ψ_a)) - IC_b/(ψ_b(1-ψ_b))`. Survival view: `ψ ↦ 1-ψ`, `IC ↦ -IC`, then RR.
Interval on the log scale, exponentiated. Null 1 by default; any positive null through (b).

Rules and names:

| result | admitted inputs | default name |
| --- | --- | --- |
| `TMLEResult` (TMLE, DRTMLE, CTMLE, CV, clustered, weighted, strata) | two estimates with `scale == "level"`. `kind="or"` uses the registry's own admission rule, `TARGETS["or"].requires_family` against `data.family` (`targets/builtin.py:659-668`), not a new test | the registered name when both inputs are registered arm levels of the fit (`ratio("ey1","ey0")` is `rr`; `ratio("ey[a]","ey[b]")` is `rr[a vs b]`, by `arm_alias`), otherwise `rr[<numerator> vs <denominator>]`, `or[...]` |
| `LongitudinalResult` end-of-study | two `ey_regimen` levels. `kind="or"` needs the binomial family, the same rule | `rr_regimen[a vs b]`, built from `parameter_index` |
| `LongitudinalResult` survival | two `risk_regimen` levels at one horizon. `kind="or"` admitted (the levels are probabilities) | `rr_regimen[a vs b @ t=h]`, `or_regimen[...]`; survival view `survival_rr_regimen[a vs b @ t=h]`, `survival_or_regimen[...]` |
| `LongitudinalResult` competing risks | two `cif_regimen` levels at one cause and horizon. `kind="or"` admitted | `rr_regimen[a vs b, cause @ t=h]`, `or_regimen[...]` |

- The structured longitudinal name is used only when both inputs are levels in `parameter_index`
  with the same cause and horizon. Otherwise the generic `rr[<num> vs <den>]` is used. Built
  forward from `parameter_index` entries through `_index`, never parsed.
- `TMLEResult.ratio` calls `refuse_after_repeats` with the `contrast()` reason.
- Status, covariance rule, cluster unit: inherited exactly as `smooth_contrast` does.
- `kind="or"` with `view="survival"` is computed (`ψ ↦ 1-ψ`, `IC ↦ -IC`, then
  `log_odds_ratio_influence`) and named `survival_or_regimen[...]`. A test pins the reciprocal
  identity `survival OR == 1 / risk OR` and `log` curves of opposite sign.
- A derived estimate that carries a registered name is pinned bit-identical to the registered
  estimate of the same fit (`psi`, `log_psi`, curve, `ci`, `pvalue`).
- `view="survival"` on a fit with two or more causes is refused with the `curve()` reason
  (one minus a cause-specific incidence is not all-cause survival); reuse that text as a module
  constant so the two refusals say one thing.
- `contrast(fn, names, scale="ratio")` is fixed (2.1). It stays the general route.

Fit-time ratio estimands for longitudinal fits (`RegimeContrast(scale="ratio")`) are out of scope:
see open question Q1.

### 2.5 Part (d): RMST and restricted mean time lost

```python
class LongitudinalResult:
    def rmst(self, regimen: str, horizon: int, *, versus: str | None = None,
             name: str | None = None) -> ParameterEstimate: ...
    def rmtl(self, regimen: str, horizon: int, cause: str | None = None, *,
             versus: str | None = None, name: str | None = None) -> ParameterEstimate: ...
```

Definition, in node units. Let `T` be the node of the first event, `T = ∞` when the unit is
event-free through node `K = n_times`. `F(t) = P(T^d ≤ t)` is the reported `risk_regimen[d @ t=t]`
(or the sum of `cif_regimen` over every cause on a competing fit). For `2 ≤ τ ≤ K + 1`:

```text
RMST_d(τ) = E[min(T^d, τ)] = Σ_{t=0}^{τ-1} S(t) = τ - Σ_{t=1}^{τ-1} F(t)
IC       = - Σ_{t=1}^{τ-1} IC_{F(t)}
RMTL_{d,j}(τ) = E[(τ - min(T^d, τ)) 1{J = j}] = Σ_{t=1}^{τ-1} F_j(t),   IC = Σ IC_{F_j(t)}
```

- `versus=b` returns `RMST_a - RMST_b` with curve `IC_a - IC_b` and `scale="difference"`.
  Otherwise `scale="level"`.
- Names: `rmst_regimen[a @ t=τ]`, `rmst_regimen[a vs b @ t=τ]`, `rmtl_regimen[a, cause @ t=τ]`,
  `rmtl_regimen[a vs b, cause @ t=τ]`. Built with `_index`.
- Requirements: a survival or competing fit; `horizons=` must include every `t` in `1..τ-1` for the
  regimen(s); `τ` integer in `2..K+1`; on a competing fit `rmst` needs every declared cause and
  `rmtl` names one cause (on a one-event survival fit `rmtl` takes `cause=None` and equals
  `τ - RMST`).
- Unit: the node index. RMST in calendar time is `Δ × RMST` for an equal grid, which the
  docstring states. No spacing argument (Q3).
- Built through `linear_functional` with weights `-1` and constant `τ`, so status, covariance rule
  and cluster unit are inherited.
- Not on `TMLEResult` (no time axis).

### 2.6 Part (e): the C-TMLE interval R `ctmle` reports

Finding that changes the row's wording. In `ctmle` at `18de559`, `evaluate_candidates`
(`R/functions_discrete.R` L200-201) calls
`calc_varIC(Y[test_set], Q=Qstar[test_set,], h=..., A=..., W=X[test_set, which.cols(colnames(X), Aform)], g1W=Tx$g1W[test_set], ICg=TRUE)`
for every candidate on the full sample (`training_set` all `TRUE`, so `test_set` is all rows).
`ctmleDiscrete` then reports `var.psi = varIC_origscale[best_k]/n` and
`CI = est ± 1.96·sqrt(varIC_origscale[best_k]/n)` (`R/ctmle_discrete.R` L183-196). So R reports
the **ICg-corrected** Wald interval. cleverly's `plugin_interval` is the `varDstar` interval, the
first element `calc_varIC` returns. The docs must say this. They must not say `plugin_interval` is
R's interval. The opt-in diagnostic below is R's interval.

`calc_varIC` (`R/functions.R` L39-60), with `W̃ = [1, W_S]` the selected candidate's propensity
covariates, `g` the bounded fitted propensity and `Q` the targeted fit on the `[0, 1]` scale:

```text
D*_i   = h_i (Y_i - Q_i(A_i)) + Q_i(1) - Q_i(0) - mean(Q(1) - Q(0))
term1  = mean_i[ -(Y_i - Q_i(A_i)) W̃_i (A_i (1-g_i)/g_i + (1-A_i) g_i/(1-g_i)) ]   = ∂ P_n D*(β)/∂β
I      = mean_i[ g_i (1-g_i) W̃_i W̃_iᵀ ]
IC_i   = D*_i + term1 · I⁻¹ · (A_i - g_i) W̃_i
varIC  = var(IC)   (ddof = 1); variance scaled by (b - a)² to the outcome scale
```

R skips the correction when the candidate has no covariates (`NCOL(W) > 0` with `W` before the
intercept is added), and when `solve` fails it falls back silently to `varDstar`.

Public API (module function, so no result-class surface grows for one method):

```python
@dataclass(frozen=True)
class LogisticPlugin:              # cleverly.estimators.LogisticPlugin
    name: str                      # the estimand, "ate", "ey1" or "ey0"
    psi: float
    influence_curve: FloatArray    # D* + term1 I⁻¹ S, outcome scale
    plugin_logistic_std_error: float
    plugin_logistic_interval: tuple[float, float]
    correction_applied: bool       # False for the intercept-only candidate, as R

def logistic_plugin(result: TMLEResult) -> dict[str, LogisticPlugin]: ...   # cleverly.estimators
```

- Covers `ate`, `ey1`, `ey0` of a binary selector fit (`strategy` greedy, ordered, discrete). For
  `ey1`: `term1 = mean(-(Y-Q) W̃ A(1-g)/g)`; `ey0`: `term1 = mean((Y-Q) W̃ (1-A) g/(1-g))`; `ate`
  is their difference, which reproduces R's line. `rr`/`or` are not covered (R reports none).
- Variance: `influence_variance(IC, cluster=data.cluster)` (ddof 1, matches R's `var`), so a
  clustered fit gets the cluster-level diagnostic.
- The status stays `working_mechanism_plugin`. No `std_error`, `ci` or `pvalue` exists on
  `LogisticPlugin`. The `plugin_logistic_` prefix makes no coverage claim.
- Refusals (2.8): non-selector fit; `strategy="oat"`; multi-arm; cross-fitted propensity
  (`cross_fit=True`); observation weights; missing outcomes; `intermediate=`. Each message says
  that R `ctmle` defines the term for a full-sample main-terms logistic fit of a binary treatment.
- The propensity is the fitted learner's prediction. When the learner is not an unpenalized
  main-terms logistic regression, the term is R's formula evaluated at that prediction and not a
  parametric-estimation correction. The docstring and the C-TMLE page state this. The diagnostic
  does not inspect the learner (Q4).
- Inputs read post-fit: `result.data` (A, Y, covariates), `result.nuisance.propensity`
  (bounded `g1`), `result.nuisance.treatment_covariates` (the selected columns), and the targeted
  `Q` from `result.fluctuations`. The implementer confirms each is retained; the C-TMLE agent
  found `nuisance.propensity`, `treatment_covariates` and `targeting_outcome` set at
  `ctmle.py:846-851`.
- The sentence "`plugin_interval` is R's `varDstar` interval" is pinned by a test: on a selector
  fit, `plugin_std_error == sqrt(var(D*, ddof=1) / n)` of the retained curve, with `D*` at the
  bounded `g`.
- Docs: `collaborative-tmle.md:228-231` ("the pinned R ctmle computes a binary parametric term for
  each candidate, then uses the selected candidate's variance") is already correct. Cite it; do not
  rewrite it. The evidence page `method-evidence/selector-based-point-treatment-c-tmle.md` "What was
  compared" table gets the row "variance | `plugin_std_error`, the plug-in variance of `D*` |
  `var.psi`, the `calc_varIC(ICg = TRUE)` variance", and one sentence that the committed SE ratios
  differ by about 0.001 (`summary.csv`: 0.9437 vs 0.9427, discrete) because `term1` vanishes at the
  study's correctly specified `Q`. No study regenerates (decision R3).

### 2.7 Part (f): the full-refit bootstrap on `LTMLE`

Resampling and replay contract (written into `longitudinal-tmle.md` and the `LTMLE` docstring
before the code):

| question | contract |
| --- | --- |
| the unit | one row of the wide table: a unit's whole trajectory, including its censoring and event nodes. A censored row and an event row resample as whole rows, so the censoring and absorbing structure of each trajectory is kept |
| a cluster | `bootstrap_resampling="auto"` resamples whole clusters when `id=` is declared. Each drawn occurrence gets a distinct cluster code (`_BootstrapDesign.sample`). A clustered cross-fitted fit stays refused at fit time |
| weights | resampled with their rows and renormalized, never re-derived (the `bootstrap.py` rule) |
| what each replicate refits | everything: the outer split (redrawn from the replicate seed through `random_partition`), the treatment and censoring mechanism, every backward regression for every regimen, cause and horizon, every fluctuation, and the MSM projection when declared. Same regimens, reference, horizons, causes, bounds and learners (clones). `simultaneous=False` inside a replicate |
| duplicates and folds | a cross-fitted replicate partitions rows, so two copies of one unit can fall in different folds. This matches the point-treatment bootstrap (`_bootstrap_point_estimates`) and is stated (Q5) |
| what a replicate returns | `{name: psi}` for every reported estimate (levels, contrasts, MSM coefficients) |
| a failed replicate | dropped and counted, never redrawn (`run_bootstrap`). A replicate whose resample leaves a regimen with no followers raises in the recursion and is dropped |
| status | a replicate carries no status. The fit's status names the bootstrap columns (`spread_name`): under `few_cluster_plugin` the summary reads `bootstrap sd` and `percentile range`. The bootstrap never changes the status |
| replay | assessments that replay a longitudinal fit (`_refit_bound`) do not rerun the bootstrap. A replayed result carries `bootstrap=None`, and the truncation report says so. `_fitted_replay_matches` (`estimator.py:2723-2743`) compares estimates with `bootstrap` stripped on both sides (`replace(e, bootstrap=None)`), because `_exact_replay_equal` (`:2695-2720`) recurses into every dataclass field and would otherwise refuse every bootstrapped fit. A fast test runs `truncation_curve()` on an `LTMLE(n_bootstrap=2)` fit and asserts the same curve as the `n_bootstrap=0` fit |
| random draws | the bootstrap stream is `SeedSequence(random_state).spawn(B)` inside `run_bootstrap`, as `TMLE` passes `random_state=self.random_state` (`tmle.py:1528-1536`). It consumes no generator the fit uses for its outer partition or its multiplier band, so the fit's own draws do not move. Two pins: (i) at `n_bootstrap=0` a fit is bit-identical to one committed `canonical-ltmle` `replicates.csv.gz` row at its seed (read with `float_precision="round_trip"`); (ii) at `n_bootstrap>0` every analytic field of every estimate (`psi`, curve, variance, `simultaneous` bands) equals the `n_bootstrap=0` fit exactly |
| parallel layers | `run_bootstrap(n_jobs=self.n_jobs)` parallelizes replicates, and each replicate fit runs with `n_jobs=1`, so there is one parallel layer. The study passes `n_jobs=1` to the fit and parallelizes over study replicates only |
| licensing scope | the registered study measures the percentile interval with correctly specified logistic and linear GLM nuisances at `n = 1000`. No result covers a data-adaptive nuisance, and Cai and van der Laan (2020) is the warning (`references.md:1040-1045`). The evidence page, the `longitudinal-tmle.md` compositions row and `inference.md` each state this in one sentence. The `references.md:449` row ("bootstrap inference ... no source covers a bootstrap of this estimator") gains a pointer to the new study |

Code:

- `LongitudinalData.subset(index)` in `longitudinal/data.py`, carrying every node array, weights,
  clusters and fingerprints, as `CausalData.subset` does. `CausalData.subset` re-derives cluster
  codes with `np.unique` (`causal_data.py:873-875`), so two draws of one cluster merge unless
  `_BootstrapDesign.sample` overrides the codes afterwards with `replace(sample, cluster=...)`.
  `LongitudinalData` must accept the same override (a frozen dataclass `cluster` field that
  `replace` sets). The round-trip test (R5) covers, by field name, `cluster`, `weights`,
  `weight_spec`, `uncensored`, `event`, `cause_event` and every `time_varying` array, and fails on
  any field without a subset rule. Delete the `TypeError` branch in
  `run_bootstrap` (`bootstrap.py:229-235`) and widen `RefitFn`'s data type to a protocol with
  `n`, `cluster`, `subset`.
- `LTMLE.__init__(..., n_bootstrap: int = 0, bootstrap_resampling: Resampling = "auto")`.
  Remove `"n_bootstrap"` from `_REFUSED` (`estimator.py:242-245`). Keep `bootstrap_resampling`
  validation as `TMLE` does (`n_bootstrap` is 0 or at least 2, `tmle.py:891`).
- `LTMLE._bootstrap_estimates(data)` runs the recursion on the replicate through the same internal
  path as `fit` (not `_refit_bound`, which holds the mechanism and folds fixed).
- `LongitudinalResult.bootstrap: BootstrapResult | None = None`; estimates get `with_bootstrap`
  through the shared `attach_bootstrap` (move it from `estimators/base.py` to
  `inference/results.py` so both results use one function).
- `summary()` prints the bootstrap columns as `TMLEResult.summary` does; `to_frame()` gets them from
  `ParameterEstimate.to_dict`.
- `methods.py`: remove `n_bootstrap` and `bootstrap_resampling` from `_LONGITUDINAL_POINT_ONLY`
  (`:513-514`) and map them into the LTMLE kwargs. `CausalStudy` narrowing (`_narrow_bootstrap`,
  `study.py:1333-1345`) must apply to a longitudinal result too.
- Licensing the percentile interval as inference follows the pre-declared rule in 3.3.

### 2.8 What stays refused, with exact messages

Each row gets a test that pins the type and the full message.

| request | where | error and message |
| --- | --- | --- |
| `ratio` on an input whose `scale` is not `"level"` | `ratio_contrast` | `ValueError: a ratio compares two levels, and {name!r} is reported on the {scale!r} scale. Pass two level estimates, such as two counterfactual means` |
| `kind="or"` where the fit's family fails `TARGETS["or"].requires_family` | `TMLEResult.ratio`, `LongitudinalResult.ratio` | `CapabilityError: an odds ratio compares two probabilities, and this fit's outcome family is {family!r}. Use kind="rr" for a ratio of means` |
| `view="survival"` with two or more causes | `LongitudinalResult.ratio` | the `curve()` survival-view text, moved to one constant |
| `view="survival"` on an end-of-study fit | `LongitudinalResult.ratio` | `ValueError: an end-of-study fit reports means, not a survival curve. Drop view=` |
| `ratio` or `contrast` after `repeats > 1` | `TMLEResult` | the existing `refuse_after_repeats` text for `contrast()` |
| non-positive or non-finite ratio input | delta helpers | the existing `log_ratio_influence` / `log_odds_ratio_influence` texts |
| `wald_test` on a non-inferential estimate | `ParameterEstimate.wald_test` | `refuse_inference(..., operation=".wald_test()")`, the status reason |
| ratio-scale `null <= 0` | `wald_test` | `ValueError: a ratio-scale null must be positive; got {null}` |
| `transform` with `scale="ratio"` | `smooth_contrast` | `ValueError: a ratio-scale estimate already carries the log transform. Pass scale="ratio" or transform=, not both` |
| `rmst`/`rmtl` on an end-of-study fit or an MSM fit | `LongitudinalResult` | `ValueError: RMST sums a survival curve, and this fit reports {what}. Declare an outcome sequence to estimate a curve` |
| `rmst` with a missing horizon | `LongitudinalResult.rmst` | `ValueError: RMST up to t={τ} needs the risk at every horizon 1 to {τ-1}, and this fit reports {sorted}. Refit with horizons=None or include {missing}` |
| `τ` outside `2..K+1` | `rmst`/`rmtl` | `ValueError: horizon must be an integer from 2 to {K+1}; RMST up to t=1 is the constant 1` |
| `rmst` on a competing fit missing a cause | `rmst` | `ValueError: event-free survival needs every cause's incidence ...` |
| `logistic_plugin` on a non-selector fit, `oat`, multi-arm, cross-fitted, weighted, missing outcomes, `intermediate=` | `logistic_plugin` | `CapabilityError: the logistic-estimation term of R ctmle's calc_varIC is defined for a binary treatment whose propensity is fitted once on all rows without weights, missing outcomes or an intermediate variable. This fit {reason}` |
| `ci`, `pvalue`, `std_error`, `wald_test` on greedy, ordered, discrete | existing | unchanged; one new test asserts all four still raise after `logistic_plugin` runs |
| `LTMLE(n_bootstrap=1)` or negative | `LTMLE.__init__` | the `TMLE` text for `n_bootstrap` |
| `LTMLE(n_bootstrap>0, bootstrap_resampling="cluster")` without `id=` | `run_bootstrap` | existing `ValueError: resampling='cluster' requires the data to carry cluster ids`, raised before any learner by a pre-fit check |
| `LTMLE` sensitivity-bound estimation | unchanged (F16) | unchanged |
| targeted bootstrap | unchanged (F2) | unchanged |

---

## 3. Evidence

### 3.1 Fast tests, each with a nonzero witness or a mutation control

New module `tests/unit/test_contrast_conveniences.py` (parts a to d), new
`tests/unit/test_ctmle_logistic_plugin.py` (e), new `tests/unit/test_ltmle_bootstrap.py` (f).
Exact means `rtol=0` and `atol` at 1e-12 unless a fit enters.

| part | exact-law or identity test | witness or mutation control |
| --- | --- | --- |
| R1 fix | `contrast(lambda p: p[0]/p[1], ["ey1","ey0"], scale="ratio", gradient=...)` equals the registered `rr` on a binary fit: `psi`, `log_psi`, curve, `ci`, `pvalue` bit-identical (analytic gradient) | probe: the pre-fix behavior (no `log_psi`, curve not divided by `v`) must fail the curve comparison; drop the `/v` and the test fails |
| (a) point | `result.ratio("ey1","ey0")` equals registered `rr`; `kind="or"` equals registered `or`, on `tests/discrete_law.py` at saturated learners, so the oracle truth and Gateaux EIF of `rr`/`or` apply | swapped numerator and denominator gives `1/psi` and `-IC` (nonzero at the law); an OR built with the RR derivative fails; multi-arm `ratio("ey[a]","ey[b]")` equals registered `rr[a vs b]` |
| (a) longitudinal | on `tests/discrete_law_longitudinal.py` (binary outcome), `ratio` of two `ey_regimen` levels equals the longhand `log ψ_a - log ψ_b` from `law.functional` and its curve equals `law.eif(a)/ψ_a - law.eif(b)/ψ_b` at the saturated fit; on `tests/discrete_law_survival.py` and `tests/discrete_law_competing.py` the same at each horizon and cause | survival view: `ratio(view="survival")` equals the longhand on `1 - F`; `ratio(kind="or", view="survival")` equals `1 / ratio(kind="or")` and its log curve is the negative; a derived estimate with a registered name equals the registered one bit for bit; mutation using `F` instead of `1 - F` fails (values differ at the law because `F(t) != 0.5`); a cause-swap mutation on the competing law fails |
| (a) inheritance | clustered fit: `ratio(...).std_error` equals `sqrt(influence_covariance(curve, cluster))`; few-cluster fit: `ratio(...).ci` raises with the status reason; DRTMLE and CTMLE selector fits: status inherited | a mixed-status selection raises the `inference_status` `ValueError` |
| (b) | `wald_test(null=c)` equals the longhand `(ψ̃ - ν̃)/se` for level, difference, fraction, ratio (`ν̃ = log c`), and a transform (`ν̃ = f(c)`); `wald_test().pvalue == pvalue` bit for bit on every estimate of a multi-target fit | null-on-wrong-scale mutation: a ratio test with `null=2` that does not log the null fails (statistics differ by `(2 - log 2)/se`); `null=psi` gives `z = 0` and `p = 1` |
| (c) | `contrast(h, names, transform=Transform.log(), gradient=∇h)` reproduces `drtmle`'s list contrast: `se = sqrt(gᵀΣg)` with `g = f'(h)∇h`, interval `f_inv(f(h) ± z se)`; with `Transform.log()` and `h = p0/p1` it equals the registered `rr` interval bit for bit | mutation controls: (1) drop `f'` from the chain rule; (2) map the interval back with `forward` instead of `inverse`; (3) a decreasing transform (`x ↦ -log x` with inverse `exp(-y)`) without the sort gives `lo > hi`. Each must fail. A numeric-gradient run agrees to 1e-8 only, which is pinned so a test cannot assert 1e-12 on it |
| (c) bands | `simultaneous_bands` on transformed estimates maps through `inverse` | mutation without the map fails |
| (d) | **independent truth**: `tests/studies/survival_grid_law.py` exposes `rmst_truth(d, τ) = Σ_paths min(T, τ) · P(path under d)` and `rmtl_truth(d, τ, j) = Σ_paths (τ - min(T, τ)) 1{J = j} · P(path under d)` by direct enumeration over event times, computed without any risk sum. The exact-law fit uses one row per support point of the four-node law with `weights=` equal to the path probability, so the weighted empirical law equals the law exactly (the `K = 4` count layout would need about `2·4^16` rows). With saturated cell-mean learners (`tests/discrete_law_longitudinal.CellMeans`, which must honor `sample_weight`; the implementer confirms this first), `rmst` and `rmtl` at every `τ` in `2..K+1` equal those truths to 1e-12, and the curve equals the normalized weight times the law's EIF combination `-Σ_{t<τ} EIF_{F(t)}`. The two-node laws add the `τ = 3` case through the same enumeration helper applied to `discrete_law_survival.PROBS` and `discrete_law_competing.PROBS`. `rmst + Σ_j rmtl_j == τ` stays as a consistency check only | algebra test on six synthetic `ParameterEstimate`s with distinct nonzero curves (`K = 5`): weights, constant, horizon range checked against a longhand loop. Mutations: off-by-one range `1..τ` and `0..τ-1` without `S(0) = 1` both fail against the enumeration truth; dropping one cause from the competing RMST fails. If the weighted-support fit cannot be made exact (for example the cell-mean learner ignores weights), fall back to a `K = 3` law with the same weighted layout and record the fallback on the evidence page |
| (e) | `logistic_plugin(result)["ate"].plugin_logistic_std_error` equals a line-by-line numpy transcription of `calc_varIC(ICg=TRUE)` on a fixed sample (both use ddof 1 and the `(b-a)^2` scale) | **witness at a misspecified `Q`**: `term1` vanishes at a correct outcome regression, so the test uses a constant-`Q` outcome learner and asserts `term1 != 0` and that it equals the complex-step derivative of `β ↦ P_n D*(β)` at the fitted `β̂` of `LogisticRegression(C=1e6)`. Mutations: flip the sign of `term1`; drop `I⁻¹`; omit the intercept column. Each must fail. Intercept-only candidate: `correction_applied is False` and the diagnostic equals `plugin_std_error` |
| (e) R witness | bounded implementation witness. The committed rows record no selected candidate (`replicates.csv.gz` columns), so pair on the estimate: refit at most 10 replicates of `tests/studies/canonical_ctmle_selector.py` with its own draw and fit (`cross_fit=False`, `LogisticRegression(C=1e6)`, full-sample `Q`), and keep the rows where `abs(estimate_cleverly - estimate_R) < 1e-6` (the paired mean difference is `5.5e-5`, paired SE `4.2e-5`, `equivalence.csv`). On those rows `plugin_logistic_std_error` equals R's committed `std_error` within a declared tolerance (`rtol=1e-6`, written in the test before it runs). The test asserts the qualifying count is at least 5 and the evidence page records the count. Fallback if fewer than 5 qualify: commit one R `ctmleDiscrete` run on one sample (container image as `run_ctmle.R` uses, output hashed in a manifest) and compare on it | this is the bounded witness the evidence row cites |
| (e) status | after `logistic_plugin` runs, `ci`, `pvalue`, `std_error`, `wald_test()` still raise on greedy, ordered and discrete fits; `result.inference_status == "working_mechanism_plugin"` | |
| (f) | `LongitudinalData.subset` round trip by field name (2.7): `subset(arange(n))` reproduces every field; a resample of a censored row keeps its NaN pattern; cluster codes are distinct per occurrence after the `_BootstrapDesign.sample` override. Replay: `truncation_curve()` on an `n_bootstrap=2` fit equals the `n_bootstrap=0` curve. Draw order: the two pins of 2.7 "random draws" | **replicate-refit witness**: with `n_bootstrap=2`, a monkeypatched mechanism fitter counts calls: one per replicate per fold (mutation: reusing the full-sample mechanism must fail the count). Seed determinism: two fits with one `random_state` give identical draws; `n_jobs` does not change draws. The replicate estimate on a supplied index equals a plain `LTMLE.fit` on `frame.iloc[index]` with the replicate seed |

Every new public method gets a numpydoc docstring with `Examples` that run in the fast tier with
explicit learners. `ParameterEstimate`, `TMLEResult` and `LongitudinalResult` are on the task spine
(`tests/unit/test_documentation_api.py:EXAMPLE_TARGETS`), so their class docstrings keep Examples and
See Also; add See Also entries for `ratio`, `wald_test`, `rmst`. Do not add the new methods to
`EXAMPLE_TARGETS` unless the docs owner asks (they are not spine tasks).

### 3.2 Is a registered study needed for parts (a) to (e)?

| part | decision | reason |
| --- | --- | --- |
| (b) Wald test | no study | the statistic is a deterministic function of the reported estimate and its validated standard error. Its level at the default null is what every registered `type_i_error` cell already measures (`pvalue` is now `wald_test().pvalue`). A shifted null is a relabeling of the same Wald pivot. The exact tests pin the arithmetic |
| (c) transform | no study | the interval is the image of a Wald interval under a fixed monotone map. The registered `rr` and `or` cells already measure the one transform that ships by default; a user transform is the user's estimand. Pin arithmetic only |
| (e) logistic plugin | no study | a diagnostic with no coverage claim. The bounded R witness ties it to the comparator's number |
| (a) longitudinal RR and OR | **cells in the new study** | the committed longitudinal artifacts store per-estimate `psi` and SE but no curves and no cross-covariance (`replicates.csv.gz` columns), so a ratio's SE and coverage cannot be recomputed from them. The log-scale small-sample coverage is "a simulation claim, not an identity" (`evidence.md` `rr` row). The cells are cheap because the same fits serve section 3.3 |
| (d) RMST | **cells in the new study** | same artifact gap. Also, the shipped survival laws have two nodes, so `RMST(2) = 2 - F(1)` is a relabeling of a validated estimate. A four-node law makes the sum a real multi-term functional |

The registered studies that RM36 regenerates are not touched. No cell is added to an existing study,
so no shipped study regenerates (no collision with RM36's regenerations).

### 3.3 The new registered study: `full-refit-bootstrap-and-derived-contrasts`

Named without an `ltmle-` slug because it carries a point-TMLE cell (decision Q6).
Files: `tests/studies/canonical_full_refit_bootstrap.py` (record, draw, fit),
`tests/studies/full_refit_bootstrap_properties.py` (cells), `tests/studies/survival_grid_law.py`
(four-node law and its exact truth), artifacts in `tests/canonical/full_refit_bootstrap/`, page
`docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md`, a grid
row in `method-evidence/validation-grid.md`, and `registered()` in
`tests/studies/evidence/registry.py`. No external comparator (none ships these), so the record has
no `reference` and every cell is a property cell, as the other properties studies.

Laws:

| law | use | truth |
| --- | --- | --- |
| `tests/discrete_law_longitudinal.py` sampled at `n` (the law `ltmle_properties.py` uses), binary outcome | end-of-study `ey_regimen`, `ate_regimen`, `rr_regimen`, `or_regimen` | `law.TRUTH` and the ratio of two truths |
| new `survival_grid_law.py`: `K = 4` nodes, binary `W`, `L_t`, `A_t`, `C_t`, `Y_t`, conditional probabilities in `[0.2, 0.8]`, absorbing event | survival risks at `t = 1..4`, `rr_regimen` at `t = 4`, `survival_rr_regimen` at `t = 4`, `rmst_regimen[d @ t=5]` and its contrast | exact enumeration over the `2^(1 + 4·4)` paths under each regimen; a fast test pins the enumeration against a 10^6-draw Monte Carlo to 4 SE |
| a clustered draw of the end-of-study law: 60 clusters of 25 with a shared effect-modifier latent (the `clustered_dgp` pattern, non-confounding, nonzero within-cluster witness asserted) | cluster bootstrap | unchanged truth, as `evidence.md` describes for the longitudinal generators |

Cells (all fits `simultaneous=False`, `g_bounds` as `canonical_ltmle.G_BOUNDS`, logistic/linear GLM
learners correctly specified as in `ltmle_properties.py`):

| family / cell | fit | n | replicates R | bootstrap B | measured |
| --- | --- | ---: | ---: | ---: | --- |
| `ratio_calibration/end_of_study` | `n_folds=1` | 2,000 | 2,400 | 0 | coverage, SE ratio (log scale) and standardized bias of `rr_regimen` and `or_regimen` |
| `ratio_calibration/survival` | `n_folds=1` | 2,000 | 2,400 | 0 | the same for `rr_regimen` and `survival_rr_regimen` at `t = 4` |
| `rmst_calibration/survival` | `n_folds=1` | 2,000 | 2,400 | 0 | the same for `rmst_regimen[d @ t=5]` and the contrast |
| `rmst_calibration/crossfit` | `n_folds=5` | 2,000 | 1,200 | 0 | the same, cross-fitted |
| `bootstrap_calibration/end_of_study` | `n_folds=1` | 1,000 | 1,000 | 400 | percentile coverage and `bootstrap_sd / empirical sd` of `ey_regimen`, `ate_regimen` |
| `bootstrap_calibration/crossfit` | `n_folds=5` | 1,000 | 1,000 | 400 | the same |
| `bootstrap_calibration/survival` | `n_folds=1` | 1,000 | 1,000 | 400 | the same for risks at `t = 2, 4` and `rmst` (from the replicate psi) |
| `bootstrap_calibration/clustered` | `n_folds=1`, `id=` | 1,500 rows | 1,000 | 400 | the same, cluster resampling |
| `bootstrap_calibration/point_tmle` | point `TMLE`, `cross_fit=False`, `tests/discrete_law.py` sampled | 1,000 | 1,000 | 400 | percentile coverage of `ate` (decision Q6: closes the same gap for the shipped point bootstrap) |
| `bootstrap_control/shrunken` | the end-of-study cell's draws | | | | percentile interval shrunk about its median by `SHRUNKEN_SE_FACTOR = 0.70` must fail coverage (the shared `calibration_controls` pattern) |
| `ratio_control/shrunken` | the `ratio_calibration` draws | | | | log-scale SE times 0.70 must fail |

Margins: the shared `Margins` of `tests/studies/evidence` as `canonical_ltmle.STUDY.margins` declares
them (coverage band, SE-ratio band, standardized bias). The design test
`tests/unit/test_full_refit_bootstrap_cell_design.py` commits every number in the table, the margins,
the seed streams (`stream_seed(STUDY, ...)`), the failed-replicate cap below and the extrapolated
budget before any run, as RM36's design test does.

Failed-replicate cap (pre-declared): each bootstrap cell records the failed fraction of bootstrap
replicates per study replicate. A cell whose mean failed fraction exceeds 1% publishes its verdict as
`conditional on surviving replicates` and claims no coverage, because dropping narrows the spread
when failures correlate with the estimate (`bootstrap.py:20-27`).

Budget, from `scratch_x20_timing.py` on this machine (16 cores): one LTMLE fit takes 0.02 to 0.04 s
in sample and 0.06 to 0.10 s at five folds at `n = 500` to `1,000` with GLM learners.

| block | fits | core-seconds (est.) |
| --- | ---: | ---: |
| bootstrap end-of-study | 1,000 × 401 × 0.03 | 12,000 |
| bootstrap cross-fitted | 1,000 × 401 × 0.08 | 32,000 |
| bootstrap survival (K = 4, 3 regimens) | 1,000 × 401 × 0.06 | 24,000 |
| bootstrap clustered | 1,000 × 401 × 0.04 | 16,000 |
| bootstrap point TMLE | 1,000 × 401 × 0.02 | 8,000 |
| ratio and RMST cells | about 10,000 × 0.05 | 500 |
| total | | about 93,000, so about 1.7 h wall on 16 cores |

The 0.06 s for the four-node survival fit is a guess: the timings are of two-node fits, and twelve
backward recursions of up to four nodes can cost 5 to 10 times more (up to about 240,000
core-seconds in that block, so the study could take 5 h wall). Before the registered run, a
20-replicate smoke pass per cell measures the cost, and the extrapolated budget goes into the design
test. Only `R` and `B` as declared there run; neither moves after a verdict.

Run it once, last, after every code change that can move it (brief rule), and after merging
`origin/main` a second time (RM36). Parallelize at the replicate level only (`STUDY_JOBS`), with
`n_jobs=1` inside each fit and inside `run_bootstrap`, so there is one parallel layer.
Write artifacts as LF and verify the manifest hashes after writing (autocrlf trap).

Pre-declared red-cell policy (recorded in the design test and the evidence page before the run):

1. The study policy is `reporting`. No budget, margin, law or learner changes after a verdict is
   seen.
2. A red derived-contrast cell (`ratio_calibration`, `rmst_calibration`) is first checked against
   the fast-tier exact-law tests on the four-node law (3.1, rows (a) and (d)). These cells run
   correctly specified GLM nuisances at `n = 2000`, where the delta-method curve is exact and the
   registered point `rr`/`or` cells are green, so a red cell is most likely a defect. A defect found
   there is fixed, and the study is regenerated once, declared in the PR body and in
   `tests/canonical/provenance-revisions.md`. A red cell that the exact tests cannot explain is
   published red under `reporting` with an owner row `X20-derived` in "Red-cell owners", and the
   `ratio`/`rmst` docstrings and the evidence page name the shortfall. No margin, budget, law or
   learner moves in either branch.
3. A red `bootstrap_calibration` cell on a longitudinal fit: the longitudinal percentile interval
   ships as a diagnostic, through a new `BootstrapSummary.inferential: bool` field (named after
   `supplies_inference`). `ParameterEstimate.to_dict`, `spread_columns` and the two `summary()`
   bodies read it beside the status and publish `bootstrap_sd`, `bootstrap_range_lower`,
   `bootstrap_range_upper` and "percentile range" when it is `False`. `spread_name` keeps its one
   key, the status (`architecture-invariants.md:134-137`). One helper beside it in
   `inference/influence.py`, `bootstrap_column(name, status, inferential)`, returns `name` when the
   status supplies inference and the flag is `True`, and `_DIAGNOSTIC_NAMES[name]` otherwise; the
   four readers call only that helper. An owner row `X20-bootstrap` goes in "Red-cell
   owners". Both branches are implemented and tested before the run, so the run only selects one.
4. A red `bootstrap_calibration/point_tmle` cell: publish under `reporting` with owner
   `X20-point-bootstrap`; the point bootstrap was shipped before this PR, so the route is the same
   as rule 3 applied to `TMLEResult` (decision recorded before the run).
5. A control that does not fail means the instrument cannot see the defect; the study is then
   reported as `control underpowered by design` and the cell's positive verdict is not claimed.

### 3.4 Evidence-manifest rows (`evidence.md`, new section "Post-fit functionals of reported estimates")

Columns: `functional | built from | instruments | nonzero or mutation witness | not covered`.
Rows: ratio contrasts (point), ratio contrasts (longitudinal), Wald test at a declared null,
transformed contrast, RMST and RMTL, C-TMLE logistic plug-in diagnostic, LTMLE full-refit
bootstrap. Each row names its test modules from 3.1 and the new study page. If
`TestEvidenceManifest`'s "every backticked `tests/...py` path exists" check reads the whole file
(it does, `:642`), every path named must exist.

---

## 4. Ordered checklist

RM37 is merged (`6a55f038`). RM36 merges while this PR is in implementation. Merge, do not rebase
(the branch may already be pushed); never use bare `git stash`.

- [ ] Step 0: `git fetch origin && git merge origin/main` on `agent/beta-x20` before any edit (brings
  RM37's `_REFUSED`, `longitudinal-tmle.md`, `scope-and-refusals.md`, `test_refusals.py` and
  `docs/roadmap.md` changes). Re-read the line numbers this plan cites in those files after the merge.
- [ ] Step N (before the full study run, after all code and fast tests are green): merge
  `origin/main` again to bring RM36 (`tests/studies/evidence/*`, `registry.py`, `validation-grid.md`,
  `evidence.md`, `tests/unit/test_method_evidence.py`, `tests/canonical/provenance-revisions.md`,
  `docs/roadmap.md`). Resolve conflicts in the shared append points (registry list, grid rows,
  evidence sections, red-cell owners), rerun the fast suite, and only then run the new study.

### Code

- [ ] `inference/delta.py`: `Transform` (with `log`, `logit`), `wald_statistic`; `two_sided_pvalue` delegates to it.
- [ ] `inference/influence.py`: `ParameterEstimate.transform` field; `inference_value`, `_wald_interval`, `pvalue` honor it; `wald_test()`; `WaldTest` dataclass; `to_dict` adds `transform` and `transform_psi`; `bootstrap_column` helper.
- [ ] `inference/results.py`: fix `smooth_contrast(scale="ratio")` (R1); add `transform=` with the `scale in ("level", "difference")` rule and the two-mechanisms comment; add `ratio_contrast` (registered-name rule, survival-view OR), `linear_functional`; move `attach_bootstrap` here.
- [ ] `inference/multiplier.py`: map a transformed estimate's band through `inverse` and sort.
- [ ] `inference/__init__.py`: export `Transform`, `WaldTest`.
- [ ] `estimators/base.py`: `TMLEResult.contrast(transform=)`, `TMLEResult.ratio`.
- [ ] `longitudinal/estimator.py`: `LongitudinalResult.contrast(transform=)`, `ratio`, `rmst`, `rmtl`; one constant for the multi-cause survival-view refusal; `bootstrap` field; summary columns; `LTMLE(n_bootstrap=, bootstrap_resampling=)`; `_bootstrap_estimates`; drop `n_bootstrap` from `_REFUSED`.
- [ ] `longitudinal/data.py`: `LongitudinalData.subset`, with the cluster-code override of `_BootstrapDesign.sample`.
- [ ] `inference/bootstrap.py`: drop the no-`subset` `TypeError`; widen `RefitFn`; replicate fits run with `n_jobs=1`.
- [ ] `longitudinal/estimator.py` `_fitted_replay_matches`: compare estimates with `bootstrap` stripped on both sides.
- [ ] `methods.py`: drop `n_bootstrap`, `bootstrap_resampling` from `_LONGITUDINAL_POINT_ONLY`; route them to `LTMLE`.
- [ ] `study.py`: `CausalResult.ratio` in the protocol; `_narrow_bootstrap` for longitudinal results.
- [ ] `estimators/ctmle.py`: `LogisticPlugin`, `logistic_plugin`; export from `cleverly.estimators`.
- [ ] Branch for red-cell rules 3 and 4 (`BootstrapSummary.inferential`, read through `bootstrap_column` by `to_dict`, `spread_columns` and both `summary()` bodies; `spread_name` unchanged), implemented and tested, default `True`.
- [ ] Replay: a replayed longitudinal result carries `bootstrap=None`, and the replay still equals the fit field for field apart from `bootstrap` (`architecture-invariants.md:124-128`).

### Tests

- [ ] `tests/unit/test_contrast_conveniences.py` (a to d rows of 3.1).
- [ ] `tests/unit/test_ctmle_logistic_plugin.py` (e rows: misspecified-`Q` witness, estimate-paired R witness on at most 10 refits, the `plugin_std_error == sqrt(var(D*, ddof=1)/n)` pin, status still refuses).
- [ ] `tests/unit/test_ltmle_bootstrap.py` (f rows: subset round trip by field name, replay with `truncation_curve()`, the two draw-order pins against a committed `canonical-ltmle` row, refit-count witness).
- [ ] Pins that a transformed estimate never reaches a fit's `estimates`, and that `transform=Transform.log()` and `scale="ratio"` agree bit for bit.
- [ ] `tests/unit/test_refusals.py`: every row of 2.8; delete the LTMLE `n_bootstrap` refusal row (`:154` area) and the `test_ltmle.py:1113-1126` no-`subset` test; update `test_causal_study.py:1073-1074, 1126-1127`.
- [ ] `tests/unit/test_inference.py`: `pvalue == wald_test().pvalue`; update `:373-389` if the bare `scale="ratio"` message changes (it does not).
- [ ] `tests/unit/test_contrasts.py`: add the R1 regression test.
- [ ] `tests/studies/survival_grid_law.py` with `rmst_truth`/`rmtl_truth` by enumeration over event times, the weighted-support exact-law frame, and its Monte Carlo pin; `tests/unit/test_full_refit_bootstrap_cell_design.py` (numbers, margins, seeds, failed-replicate cap, budget).
- [ ] Study modules (`canonical_full_refit_bootstrap.py`, `full_refit_bootstrap_properties.py`), registry entry, `tests/unit/test_study_provenance.py` module list.
- [ ] Run the fast suite. Run the 20-replicate smoke pass per cell and commit the extrapolated budget in the design test.
- [ ] Merge `origin/main` (step N above), rerun the fast suite, then run the new study once, last; apply the pre-declared rules; write artifacts as LF and verify the manifest hashes.

### Docs (STE rules; one idea per sentence; tables for parallel content)

- [ ] `docs/user-guide/results-assessment.md` "Contrasts and simultaneous inference": `ratio`, `wald_test(null=)`, `contrast(transform=)`; show working examples only.
- [ ] `docs/user-guide/longitudinal.md`: ratio of regimens and of risks at a horizon, `rmst`/`rmtl`, `n_bootstrap`; remove the point-only `n_bootstrap` sentence in `methods-learners.md:231`.
- [ ] `docs/technical-reference/inference.md` "Transformed parameters": the transform chain rule, the sorted inverse map, the Wald test at a null, the `ratio` scale fix. "Simultaneous bands" bootstrap sentence, with the licensing-scope sentence (2.7).
- [ ] `docs/technical-reference/longitudinal-tmle.md`: RMST/RMTL definition and its unit; ratio contrasts; the bootstrap contract table (2.7, including replay, draw order and parallel layers); remove the bootstrap from the refusal-table row for the full-refit bootstrap and sensitivity-bound estimation (about `:313` before the merge; re-locate after step 0), leaving sensitivity bounds; add the bootstrap and derived rows to the compositions table (about `:265-270`) with the standard step and the new study, and the licensing-scope sentence on the bootstrap row.
- [ ] `docs/technical-reference/scope-and-refusals.md:55` (re-locate after step 0): split the row, keep sensitivity-bound estimation. Rows `:125, 151, 196, 232` are missing-outcome contracts and stay. Add the new refusals that a reader can hit (2.8) where that page lists refusals by kind.
- [ ] `docs/technical-reference/collaborative-tmle.md`: cite the existing correct sentence at `:228-231`, do not rewrite it; add that `plugin_interval` is R's `varDstar` interval and `logistic_plugin` gives R's reported interval, both with no coverage claim; status unchanged.
- [ ] `docs/technical-reference/method-evidence/selector-based-point-treatment-c-tmle.md` "What was compared": the variance row and the 0.001 sentence (2.6).
- [ ] `docs/technical-reference/evidence.md`: new section 3.4.
- [ ] `docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md` (with the licensing-scope sentence, the failed-replicate counts and the R-witness qualifying count) and the validation-grid row; `docs/technical-reference/index.md` if it lists method pages.
- [ ] `docs/references.md:449`: point the "bootstrap inference ... no source covers a bootstrap of this estimator" row at the new study; keep the Cai and van der Laan (2020) entry (`:1040-1045`) as the warning.
- [ ] `docs/references.md`: `lmtp` `R/contrasts.R` L19-57 at 1.5.4 and `ife` 0.2.3 operators; `drtmle` 1.1.2 `R/confint.R` L146-167 and `R/test.R` L85-183; `ctmle` `R/functions_discrete.R` L200-201 and `R/ctmle_discrete.R` L183-196 at `18de559` beside the existing `calc_varIC` entry; an RMST definition source (Royston and Parmar 2013, *BMC Med Res Methodol* 13:152, locator to be read) and the RMTL source (Andersen, Hansen and Klein 2004, *Lifetime Data Anal* 10:335-350, locator to be read). Mark any unread locator "pending source read", per the roadmap labels.
- [ ] numpydoc: `name : type` everywhere; Examples that run fast with explicit learners; See Also entries with descriptions on `ParameterEstimate`, `TMLEResult`, `LongitudinalResult`.
- [ ] `python -m tests.prose`, review each finding, `python -m tests.prose --update`, judge every retained finding in `tests/prose-report.md`.

### Roadmap edits

- [ ] Delete the 1.1 row and the `### X20` section. Renumber nothing else (IDs are fixed; priorities 1.2 onward keep their numbers or the orchestrator re-triages; follow the file's rule that priorities can be reassigned and IDs never change).
- [ ] Search for `x20-contrast-and-test-conveniences` and `X20` across `docs/`, `src/`, `tests/` and fix every reference (none outside the roadmap today).
- [ ] If rule 2, 3 or 4 fires, add the owner rows to "Red-cell owners".
- [ ] F2 (targeted bootstrap) and F16 rows stay; check their "current boundary" text still reads true after the LTMLE bootstrap ships (F2 says "existing bootstrap inference is not this procedure", still true).

### Checks before handoff

- [ ] `ruff format .` and `ruff check .` over the tree; mypy as configured.
- [ ] `pytest -q -n auto --dist loadgroup`.
- [ ] `python -m tests.prose` clean of unjudged findings.
- [ ] `nox -s docs` (builds with `-W`).
- [ ] The new study's `manifest.json` and artifacts verified as LF; `tests/unit/test_method_evidence.py` and `test_red_cell_ledger.py` green.

---

## 5. Risks and decisions

Every question is decided. The review confirmed each decision; R3 and Q6 carry the review's
wording.

| id | risk or question | decision |
| --- | --- | --- |
| R1 | `contrast(fn, names, scale="ratio")` is broken today: `.ci`, `.pvalue`, `.to_dict()` raise `ValueError` and `.std_error` returns the psi-scale SE under a log-scale label (probe on `make_linear_ate(n=80)`: `psi = 1.742`, `std_error = 0.1403`). No study or test uses it | Fix in this PR (2.1). It moves no registered study. Tier e/b defect, delivered here because part (a) names this route |
| R2 | The row says `plugin_interval` is "the interval that R `ctmle` reports". The pinned source shows R reports the ICg-corrected interval | Document the truth (2.6). The roadmap row leaves the file with this PR, so no roadmap text needs a correction |
| R3 | The registered `canonical-ctmle-selector` paired comparison sets cleverly's `plugin_std_error` (no ICg) against R's `var.psi` (with ICg). Its paired SE cells pass today | Not a study-moving defect; do not regenerate. The study compares what each implementation ships, and cleverly ships `plugin_std_error`. The SE ratios differ by about 0.001 because `term1` vanishes at the correctly specified `Q`, and no verdict is wrong. This PR adds the comparison row and sentence (2.6) and the construction-matched witness (3.1). Switching the paired column to `plugin_logistic_std_error` would be a declared design change before some future regeneration, recorded in `tests/canonical/provenance-revisions.md`; it is not part of X20 and gets no roadmap row |
| R4 | A new field on `ParameterEstimate` (`transform`) touches a type every module uses | Default `None`, frozen, no behavior change when unset. Run the full fast suite; pickle round trip test on a fitted result |
| R5 | `LongitudinalData.subset` must carry every node array, survival masks and cause columns; a missed field silently refits a different design | The round-trip test compares every dataclass field of `subset(arange(n))` to the original by name, so a new field without a subset rule fails |
| R6 | Bootstrap replicate failures concentrate on rare regimen followers, which narrows the surviving spread (`bootstrap.py` docstring) | Report `n_failed` in `summary()`; the study records failed replicates per cell |
| R7 | The new study's budget is an estimate from two-node timings; the four-node survival block may cost 5 to 10 times more | Run a 20-replicate smoke pass per cell, commit the extrapolated budget in the design test, and run only that; nothing moves after a verdict (brief rule) |
| R9 | The bootstrap licenses a percentile interval only where it was measured | The scope sentence of 2.7 on three pages; `references.md:449` points at the study; the failed-replicate cap of 3.3 |
| R10 | The bootstrap could move the fit's own seeds and break every `tests/canonical/ltmle*` regeneration | The bootstrap stream is spawned inside `run_bootstrap`; the two pins of 2.7 "random draws" |
| R8 | RM36 adds joint-coverage cells to the survival and competing studies; editing the same studies would force a second regeneration | This plan adds no cell to an existing study (3.2) |
| Q1 | Should longitudinal ratios also be fit-time estimands (`RegimeContrast(scale="ratio")`), so `CausalStudy` reports them and bands include them? | No, in this PR. `lmtp_contrast` is post-fit, and the post-fit route covers every result. A fit-time scale would add parameter names, band members and study narrowing rules. Leave it out and do not add a roadmap row unless the orchestrator asks |
| Q2 | Support a numeric reference in `ratio` (as `lmtp_contrast(ref = number)`)? | No. `lmtp` warns that it is anti-conservative unless the number is known. `wald_test(null=)` on the level, or a transform, covers a known constant |
| Q3 | RMST in calendar time, with a `spacing=` or `times=` argument? | No. Node units only; the docstring states `Δ × RMST` for an equal grid. An unequal grid would need a time label on `LongitudinalData`, which does not exist |
| Q4 | Should `logistic_plugin` refuse when the treatment learner is not an unpenalized main-terms logistic regression? | No refusal (R computes it for any fitted `g`); the docstring and page say it is a parametric-estimation correction only for that learner. A learner check by type would be fragile (SuperLearner, pipelines) |
| Q5 | In a cross-fitted bootstrap replicate, copies of one unit can fall in different folds | Keep row-level partitioning for parity with the point bootstrap, state it in the contract, and let the cross-fitted bootstrap cell measure it. If that cell is red, rule 3 applies |
| Q6 | Add a point-TMLE bootstrap cell, although X20 does not name it? | Yes. The point bootstrap ships an inferential percentile interval that no registered study measures (`tests/e2e/test_variants.py:465-480` is the only check), and RM36 does not cover it. The cell costs about 8,000 core-seconds in a study that runs anyway. The study is named `full-refit-bootstrap-and-derived-contrasts` so a point cell does not sit under an `ltmle-` slug. Rule 4 stands |
| Q7 | A joint (chi-square) Wald test over several estimates? | No. No pinned comparator ships it, and a linear combination is already a `contrast`. Not added to the roadmap |
| Q8 | One-sided tests (`alternative=`)? | No. No comparator ships it in these APIs |

---

## 6. Review disposition (`X20-plan-review.md`)

Every finding and decision is adopted. No finding is rejected: each piece of cited code was
re-read and agrees with the review (`_exact_replay_equal` recurses into every dataclass field,
`estimator.py:2695-2720`; `TMLE` passes `random_state=self.random_state` to `run_bootstrap`,
`tmle.py:1528-1536`; `TARGETS["or"].requires_family = "binomial"`, `targets/builtin.py:659-668`;
`LongitudinalData` has the fields `cluster`, `weights`, `weight_spec`, `uncensored`, `event`,
`cause_event`, `time_varying`).

| finding | severity | disposition | where |
| --- | --- | --- | --- |
| 1 replay refuses bootstrapped fits | blocker | adopted: strip `bootstrap` in `_fitted_replay_matches`; `truncation_curve()` test; pin that a transformed estimate never reaches a fit | 2.3, 2.7 "replay", 3.1 (f), checklist |
| 2 R witness cannot pair on the candidate | blocker | adopted: pair on `abs(est_cleverly - est_R) < 1e-6`, at most 10 refits, declared `rtol`, count at least 5 and recorded, container fallback | 3.1 (e) R witness, checklist |
| 3 bootstrap must not move the fit's draws | major | adopted: stream spawned inside `run_bootstrap`; two pins (committed `canonical-ltmle` row; analytic fields unchanged at `n_bootstrap>0`) | 2.7 "random draws", R10 |
| 4 RMST lacks an independent exact-law test | major | adopted: enumeration truths `rmst_truth`/`rmtl_truth` on the four-node law and on the two-node laws at `τ = 3`; the `τ` identity demoted to a consistency check. Added detail: the exact fit uses weighted support rows, because a count layout of the four-node law is infeasible; `K = 3` fallback declared | 3.1 (d) |
| 5 licensing scope and ledger row | major | adopted: scope sentence on three pages, `references.md:449` pointer, 1% failed-replicate cap | 2.7 "licensing scope", 3.3, checklist docs |
| 6 rule 2 must separate defect from shortfall | major | adopted verbatim in substance | 3.3 rule 2 |
| 7 flag off `spread_name` | minor | adopted: `BootstrapSummary.inferential`, one `bootstrap_column` helper | 3.3 rule 3, checklist |
| 8 survival-view OR computes | minor | adopted: `survival_or_regimen`, reciprocal pin; OR admitted on `risk_regimen` and `cif_regimen`; registry admission rule reused | 2.4, 2.8, 3.1 (a) |
| 9 registered names | minor | adopted: registered name when both inputs are registered arm levels; bit-identity pin | 2.4, 3.1 (a) |
| 10 `transform_psi` and scale rule | minor | adopted | 2.3 |
| 11 two mechanisms | minor | adopted: reason recorded in code comment; bit-for-bit pin | 2.3 |
| 12 `plugin_interval` claim pinned | minor | adopted | 2.6, checklist |
| 13 parallel layers and budget | minor | adopted: `n_jobs=1` per replicate fit; smoke pass and budget in the design test; 5 h upper estimate stated | 2.7, 3.3, R7 |
| 14 subset and cluster codes | minor | adopted | 2.7 code, R5 |
| 15 docs cross-references | minor | adopted: cite `collaborative-tmle.md:228-231`; selector evidence-page variance row; missing-outcome rows of `scope-and-refusals.md` stay | 2.6, checklist docs |
| R3 | decision | adopted: no regeneration, no roadmap row | section 5 |
| Q1-Q5, Q7, Q8 | decisions | adopted as planned | section 5 |
| Q6 | decision | adopted, study renamed `full-refit-bootstrap-and-derived-contrasts` | 3.3, section 5 |
