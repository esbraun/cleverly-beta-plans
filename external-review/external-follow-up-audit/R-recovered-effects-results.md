# R · Recovered effects on trial and direct Riesz fits

**X154-F6 did not recur on the reconstructed integer outcome or its variants. X155-F4 did not recur on any fitted change.** The three regimen tuning comparisons discriminate. Both default point controls failed their expected supported label. The final point labels alone are therefore inconclusive under §2.4. Printed option mismatches and the pinned code provide separate evidence about the key. Two narrower issues concern eligibility for a displayed interval and the explanation for an experimental label. Neither demonstrates a wrong numerical result or an unsupported configuration labelled supported.

## Receipts and scope

Read at plans checkpoint `2f11151783880261b9fcfc28e34246253cbb6f02`. The [worker record](runs/wave-odds-a.txt) pins library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and plans `8b1c4b0689abb9cf54583c1a2bf90366612942a1`. Source checkout, Debian 12 x86-64, 8 CPUs, 31 GiB reported, no swap, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1. Six thread limits at one. No PyPI comparison.

The [odds brief](briefs/R-odds.md) included the [recovered set](briefs/R-recovered.md) in the same reservation. The recorded launch was `bash briefs/short.sh odds-a 8b1c4b0689abb9cf54583c1a2bf90366612942a1 odds-plus`. The [dispatcher](probes/R/recovered.sh) and [driver](probes/R/recovered.py) use separate isolated Python processes, verify the historical plans blobs in [R-recovered](R-recovered.md) and select these lines. The `.jsonl` receipts contain text. Each sibling `.status` and GNU time exit status was 0 and each `.stderr` empty. The observations below include caught exceptions. These are fixed inputs, with no coverage, bias, scaling or Monte Carlo verdict.

| receipt | historical plans source under `rows/…/probes/` | selected lines | wall / cap in seconds | max RSS KiB |
| --- | --- | --- | ---: | ---: |
| [trial](runs/R-recovered/trial.jsonl) | `880616fc8e7` X154 `p04_atmle_surface.py` | 1–10, 13–18 | 5.72 / 360 | 267272 |
| [point](runs/R-recovered/point.jsonl) | `deb020c5374` X155 `p10_labels.py` | 1–16, 18–37, 48–49, 51–54 | 8.26 / 360 | 305016 |
| [keys](runs/R-recovered/keys.jsonl) | `deb020c5374` X155 `p10b_key_gaps.py` | all 35 | 8.27 / 540 | 303632 |
| [regime](runs/R-recovered/regime.jsonl) | `deb020c5374` X155 `p11_regimen.py` | 1–15, 17–22 | 10.04 / 720 | 314980 |

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| [X154-F6](../library-audit-2026-12-06/findings/X154-F6.md) | No on the reconstructed p04 witness. The integer classifier refuses at planning and estimation. The regressor works. | No on a scaler pipeline or the original continuous outcome. | — |
| [X155-F4](../library-audit-2026-12-06/findings/X155-F4.md) | No false supported result observed. Point label contrast inconclusive. The printed p10 option differences and source support the narrower key fix. | RR changes name the mismatch. Regimen tuning loses support with a working default. The regimen sieve also drops part of the history. | EFA-007 for the failed default expectation. R-126 and R-127 below concern distinct behavior. |

### Adaptive TMLE

The old report described rounding and clipping in prose. The driver reconstructed `np.clip(np.round(frame.Y), -2, 5).astype(int)` on the archived 400 rows, seed 0. The eight counts from −2 through 5 were 8, 24, 66, 95, 97, 53, 32 and 25. The trial indicator is Bernoulli(0.5), treatment probabilities 0.5 in trial and 0.3 outside. With independent standard normal W1, W2 and noise, Y is 1 + A + W1 + 0.5(1 − S)(1 + A) + noise. The target is `TrialATE(population="trial")` with `TrialWithExternalData`, both covariates, logistic treatment learner, three outer and three learner folds and fit seed 1.

[Trial lines 4–19](runs/R-recovered/trial.jsonl#L4-L19) show six `CapabilityError` refusals across `planned_fits` and `estimate` for logistic regression on integers, a StandardScaler → logistic pipeline on integers and logistic regression on the raw outcome. Each names the classifier and Gaussian mean requirement, recommends a regressor and records zero observed logistic or linear fit calls. The integer linear regression control planned exactly 30 fits with zero observed calls during planning and made 30 calls in estimation, ψ 1.408369, SE 0.113150. That reproduces the old regressor to reported precision. The former silent classifier result was 1.336 (0.135). No warning categories recorded. The counter sees only sklearn logistic and linear regression fits in the profiled thread. The [adaptive preflight](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle.py#L3514-L3517) calls `learners/_fitting.py:124` before the adaptive input checks. No broader learner claim follows.

### Direct Riesz point estimates

Both historical scripts draw 1,200 rows with NumPy generator seed 3. W1 and W2 are independent uniforms on [−1,1], Z is an independent fair binary variable. Bernoulli treatment and outcome have logits 0.8 W1 − 0.5 W2 + 0.4 Z and −0.2 + 0.8 A + W1 W2 + 0.3 Z. The fits adjust for all three covariates with `LogisticRegression(max_iter=1000)` and seed 0. p10 also creates unused cluster and weight columns. Neither fit uses weighting or clustering.

* [Point lines 4–9](runs/R-recovered/point.jsonl#L4-L9) show all six results as `experimental sparse_arm_plugin`. The **default RR control failed**. Its first 140 reason characters report an under-floor arm. The ATE appendix control names `tuning='appendix'`, the fixed 0.5 ATE and added fixed 0.5 and two-inner-fold RR variants name `tuning='user'`, and the ATE full growing cosine tensor names `dictionary='declared_sieve'`. All five name RZ01 as nearest. This checks the reason independently of the final label. No interval endpoints or row IDs for a matched default were printed. The selected p10 lines omit the original warning suppression.
* [Keys lines 4–12](runs/R-recovered/keys.jsonl#L4-L12) show the **default ATE control also failed**. Every fitted row reads experimental. The receipt prints the first six column names, without inference values or support reasons. It suppresses warnings. Neither the individual reason for each change nor a clean default-to-changed contrast can be read from these labels.

| p10b ATE | ψ | printed SE or disposition |
| --- | ---: | --- |
| default | 0.1876 | 0.028148 |
| penalties 50 and 1000 | — | both `CleverlyError`, zero representer, member 0 stage 0 |
| penalty 5 | 0.1909 | 0.019017 |
| penalty 2 | 0.1916 | 0.024443 |
| penalty 0.01 | 0.1844 | 0.031247 |
| c2 0.99 | 0.1881 | 0.028026 |
| inner folds 2 | 0.1882 | 0.028096 |
| slow declared sieve | 0.1849 | `nan` from a lookup with a missing-column fallback, discussed below |

The large penalties reproduce the documented [D8 refusal](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/riesz-tmle.md#L103-L107) and cannot test a fitted label. Penalty 5 still cuts the displayed SE to about two thirds of default. This single contrast cannot establish interval validity. The historical default was 0.1869 (0.0282). The replay checks support, without asserting numerical parity across library revisions.

### Regimen contrast and support scope

[Regime lines 3–7](runs/R-recovered/regime.jsonl#L3-L7) use the p11 censored two-node `make_longitudinal(n=1500, seed=12)` panel, W1 and W2 at baseline, L2 at node two, always versus never with never as reference, linear outcome and pseudo learners, five folds and seed 5. Only the direct representer changes. The driver retains distinct warning categories, without counts or messages.

| option | ψ | ordinary SE | support | warnings |
| --- | ---: | ---: | --- | --- |
| default | 0.395494 | 0.029482 | supported | PositivityWarning |
| penalty 0.5 | 0.393460 | 0.029716 | experimental | PositivityWarning |
| c2 0.99 | 0.395696 | 0.029123 | experimental | PositivityWarning |
| inner folds 2 | 0.397920 | 0.029463 | experimental | PositivityWarning |
| declared tensor | 0.386161 | absent | experimental, `riesz_fixed_dictionary_plugin` | none recorded |

The first three changes all name `tuning='user'`. The nearest row printed is analytic RZ04. `_support.py:3295–3308` counts differing axes, so an options tie keeps the earlier row. RZ05 is the registered direct comparator. No row ID was printed for the default. The two-factor tensor uses W1 and W2 on [−8,8], size 3 and `max(3, int(n**0.2))`. It omits L2. The first history can be classified as a declared sieve while the second fails full coverage. `riesz/longitudinal.py:941–978,1280–1294` and `_support.py:3060–3068` explain the simultaneous `declared_sieve` reason and fixed-stage withholding. This is a mixed-history test. It cannot isolate a full declared sieve at every stage.

The [catalog and conditions](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/riesz-tmle.md#L309-L354) and `src/cleverly/_support_rows.py:4926–4999,8583–8630` distinguish RZ01 binary point arms, RZ02 missing outcome, RZ03 policy and RZ05 direct regimen. The default direct rows require the default dictionary and theorem tuning on the respective cross-fitted, unweighted, unclustered designs. RZ01 cites default ATE and RR calibration at n=2,000. RZ05 cites D-both calibration at 2,000 and bias at 1,000, 2,000 and 4,000. Neither these historical inputs nor a supported label validate a learner or establish its rate conditions. RZ02 and RZ03 were outside this replay.

[DirectRiesz selectors](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/representers.py#L199-L238) reserve theorem tuning for CV penalty, c2 0.1 and five inner folds, and split a user sieve from the default. Both engines call them (`riesz/engine.py:259–290`, `riesz/longitudinal.py:941–978`). The existing unit check at `tests/unit/test_riesz_direct.py:1135–1165` tests classification separately and explicitly disables arm leverage for its fitted comparison. This replay left the override active. [EFA-007](../external-follow-up-audit-findings.md#efa-007-capabilities-promises-support-for-a-riesz-ate-that-reports-experimental) already covers the guide conflict.

## Findings

### R-126: Two sample sizes decide whether a declared Riesz sieve qualifies for an interval

- **Severity:** S3
- **Confidence:** confirmed by exact derivation of the dictionary decision
- **Lens:** validity
- **Area:** POINT
- **Component:** `DirectRiesz(dictionary=Sieve(...))`
- **Location:** [src/cleverly/riesz/dictionary.py:69,201–251](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L201-L251), `:263–272,449–456`, `riesz/engine.py:690–716`, [Riesz-representer TMLE, The direct representer, Dictionary kind](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/riesz-tmle.md#L173-L180).

**What is wrong.** The technical reference requires a full cosine tensor with a schedule that “grows without bound”. The code reads a callable at 1,000 and 1,000,000,000 and uses `return large > small`. That can admit an eventually fixed span and exclude a slowly growing schedule. An integer or a mapping is always treated as fixed.

**Why it is wrong.** [DirectRiesz](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/representers.py#L79-L91) accepts a schedule and states “Any other dictionary that is not dense withholds the interval.” A capped callable is a permitted size declaration (`bases.py:1673–1688,1714–1743`, `riesz/dictionary.py:479–500`). For p10 with a cap at four, no member has a W1 frequency above four. Under the independent uniform W1 law, `cos(5π(W1+1)/2)` is nonzero and orthogonal to every such tensor column and the constant, by cosine orthogonality and independence from W2 and Z. See `bases.py:741–748` and `riesz/dictionary.py:331–355` for the actual domain and evaluation. The union lies in a finite-dimensional span. No analyst assumption about learner rates can make this dictionary dense on that history.

**Reproduction.** The completed command above supplies the p10 and p10b inputs. The following minimal deterministic check isolates the decision, with expected outputs derived from source. This additional snippet and the capped fit were **not executed**. It needs no sample or random draws.

```python
from cleverly.bases import Cosine, Indicators, Sieve, Tensor
from cleverly.riesz.dictionary import dictionary_kind

names = ("W1", "W2", "Z")
def kind(schedule, size):
    a, b = [Cosine([w], size, domains={w: (-1., 1.)}) for w in names[:2]]
    q = Tensor(Tensor(a, b), Indicators("Z", (0., 1.)))
    return dictionary_kind(Sieve(q, schedule), names, (True, True, False))

grow = lambda m: max(3, int(m**0.2))
print(kind(grow, 3))                       # sieve
print(kind(lambda m: min(4, grow(m)), 3))  # sieve, expected fixed
print(kind(lambda m: 3 + int(m >= 1024), 4))  # sieve, expected fixed
print(kind({1: 3, 1024: 4}, 4))               # fixed
```

The capped callable returns 3 and 4 at the probes. It matches p10's uncapped schedule at every actual training size up to 1,200. Both pass the growth check, take the `_grown` branch and avoid the fixed-dictionary gate. The general `Sieve.at` caps the supplied basis (`bases.py:1743–1759`). The direct engine bypasses that cap for a recognized growing sieve. The last two lines isolate the growth decision even when the declared maximum of four is respected. Those schedules agree at every positive integer, independently of floating-point roots, yet only the callable passes.

[Point line 7](runs/R-recovered/point.jsonl#L7) actually reports the uncapped full tensor as `experimental sparse_arm_plugin`, `dictionary='declared_sieve'`. This status permits a shown interval (`_inference_status.py:1667–1673`). No endpoints were logged. The converse [keys line 12](runs/R-recovered/keys.jsonl#L12) uses size-one cosines and `1 + int(np.log10(np.log10(m)))`. It returns 1 at both probes and reaches 2 at 10¹⁰. The rule selects fixed, and the direct engine then uses the capped `Sieve.at`. The archived formula has small-m domain limitations. An everywhere-defined slow alternative `1 + len(str(m)) // 11` also returns 1 at both probes and grows without bound. Neither slow growth alone nor the printed `nan` establishes entitlement to inference.

Specifically, p10b line 35 prints `r.get('std_err', r.get('se', float('nan')))`. Fixed dictionaries trigger withholding (`riesz/direct.py:312–314`, `riesz/engine.py:703–716`, `_inference_status.py:1958–1977`). `inference/influence.py:345,386–415,2487–2515` uses `plugin_std_err` for a diagnostic. The lookup misses that column. The receipt cannot establish a numerical NaN, a particular winning status if another refusal also applies, or a missing diagnostic. It suppresses warnings. The uncapped point run had empty stderr. No warning or interval was observed for the derived capped case.

**Impact.** A user can declare a bounded schedule and pass the dictionary requirement for showing an interval that the public contract says to withhold. The result still has experimental support. Other status checks and the analyst's duty to assess nuisance rates and approximation remain. The exact issue is the inference gate. No incorrect SE, interval coverage failure, or false supported label is established. The modest severity reflects that limit. The same helper is used on regimen histories, without a matched all-stage test here.

**Suggested fix.** Treat an arbitrary callable as unverified unless the user explicitly declares the growth assumption or selects a recognized schedule, and document when the direct engine overrides the basis cap. Test an equivalent capped callable and mapping plus a slowly growing declaration.

**Related.** X155-F4 separates user settings from registered support. That separation survives this check. R2 defers further inference work, while the existing public withholding rule is at issue here.

### R-127: Direct Riesz reports a below-floor arm count when the count is unavailable

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `riesz_tmle` point arm support reason
- **Location:** [src/cleverly/estimators/_arm_leverage.py:288–289,325–362,395–398](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_arm_leverage.py#L325-L362), `src/cleverly/_support.py:3486–3494`, `src/cleverly/_inference_status.py:1635–1673`.

**What is wrong.** The default RR support reason claims that the arm has “fewer effective rows than the arm support floor”. The direct representer supplies no arm propensity for this count. The code appends `"The arm count is not available for this estimator."` to the generic sparse-arm explanation.

**Why it is wrong.** [How every method reports uncertainty, Arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L377-L381) says this branch keeps its variance and gives unavailability as the reason. `arm_counts` returns `None` when `nuisance.riesz is not None`. The missing-count branch calls `_labelled` and returns before the correction. `support_for` inserts the generic `shown_reason` and `_sparse_support` appends the note from line 63. The full status reference itself acknowledges both cases. The generic plain explanation additionally says the interval is widened, though this receipt did not exercise a separate summary rendering.

**Reproduction.** The recorded launch above runs `point`. In the historical p10 setup, lines 1–16 and 18–37, the minimal seeded call is

```python
row("direct default RR", estimand=RiskRatio())
```

[Point line 4](runs/R-recovered/point.jsonl#L4) gives `rr experimental sparse_arm_plugin` and the quoted below-floor claim. The archived print truncates at 140 characters. The later unavailability sentence follows from the pinned source. Empty stderr, no count value or interval endpoints printed. Under the documented override the expected final label is experimental with unavailability alone as the explanation. The original driver expectation of supported is retained above as a failed positive control.

**Impact.** A reader could infer measured poor overlap and a variance adjustment from a method that supplied no such measurement. The appended note mitigates the error but leaves contradictory explanations. No error in the final label or variance is shown.

**Suggested fix.** Select the explanation from the measured versus unavailable branch and preserve any independent option mismatch. Use the same distinction in the plain summary.

**Related.** X151-F5 motivated the sparse-arm override. EFA-007 addresses the guide's prediction of the final label. Correcting that guide alone leaves the erroneous explanation in the returned result.
