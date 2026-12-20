# External follow-up audit findings

- Auditor: Codex, E workstream
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: handled by A. E used the pinned editable checkout (0.2.11).
- Machine: Windows 11 build 26300, 16 logical CPUs, 31.7 GiB RAM, Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0. OMP_NUM_THREADS, MKL_NUM_THREADS, OPENBLAS_NUM_THREADS all 1.
- Time spent: approximately 0.45 hours. Workstreams run: E.

## Summary

An ordinary point TMLE interval labelled supported gave a confident wrong sign under randomized treatment and a rare, high-cost outcome. In the lognormal case it covered the true effect in 74% of samples. The same learner specifications and sample size gave 95.6% coverage with Gaussian noise. The models represent the true conditional means in both cases. The evidence gap concerns the interval's finite-sample reliability for such outcome distributions. In the rare-cost mixture coverage fell to 64%. With 250 adjustment variables for 500 observations coverage fell to 70.6%, but each fit gave a warning and an experimental label.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| E-001 | S1 | confirmed | validity | POINT | Supported point ATE intervals can reverse the sign of a rare-cost effect |

## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Ordinary point TMLE for an unbounded continuous ATE | no for rare-cost outcomes | 74% coverage under lognormal shocks and 64% in a rare-cost mixture, versus 95.6% in the normal comparator | The result gives no tail caveat | see H1 | E-001 |
| Point TMLE with weak overlap or very unequal clusters | no | All labels experimental. Weak overlap .934, unequal clusters .992 | Appropriate caveats | see H1 | — |
| Ordinary point TMLE with p/n=.50 | no | 70.6% coverage, all experimental | All 500 gave PositivityWarning | see H1 | Descriptive only under the audit severity rules |

## Findings

### E-001: Supported point ATE intervals can reverse the sign of a rare-cost effect

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** POINT
- **Component:** Ordinary point TMLE with an unbounded continuous outcome, in-sample linear outcome and logistic treatment fits, skew-widened 95% interval.
- **Location:** `src/cleverly/_support_rows.py:72,342-345` defines `CONTINUOUS` as `("gaussian", "unbounded")` and maps it to `point_row("T01", ["canonical-tmle"], ...)`. `src/cleverly/_support.py:1992` assigns `"unbounded"` when no bounds are provided. `src/cleverly/inference/influence.py:2085-2096` invokes `skew_widened_ci` using the sample curve's df and acceleration.

**What is wrong.** The lognormal-shock cell covered in 370/500 draws (.740, MCSE .0196, one-sided exact p=5.50×10⁻⁵⁵). The rare-cost mixture covered in 320/500 (.640, MCSE .0215, p=1.54×10⁻¹⁰¹). All 1,000 intervals read supported. No population subgroup, rare treatment, sparse arm weights or model misspecification are needed. The support reason says “Row T01.continuous covers this configuration” and mentions nuisance convergence. The returned limits tuple is empty. All 310 misses occurred without an inference warning.

**Why it is wrong.** [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#read-the-support-label) says a supported setup has passed a similar simulation. The [licensing study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-point-treatment-tmle.md#accuracy-against-known-truth) measured a **bounded** continuous law. The [quickstart](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#what-the-result-means) acknowledges the gap. [Asymmetric intervals, Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/asymmetric-wald-intervals.md#limitations) reports 0.922 coverage for lognormal skewness 11.2 in a subgroup of about 200. The added evidence is much greater loss for the whole population at n=2,000, without the caveat reaching the result.

**Reproduction.**

```python
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE

def draw(cell, r):
    s = np.random.SeedSequence([20261219, cell, r])
    g = np.random.default_rng(s)
    w = g.normal(size=2000)
    a = g.binomial(1, .5, 2000)
    y = w + .25*a + .1*g.normal(size=2000)
    if cell == 1:
        y += a*(np.exp(3*g.normal(size=2000)-4.5)-1)
    if cell == 10:
        y += 1000*a*g.binomial(1, .001, 2000)-a
    d = PointTreatment(outcome="Y", treatment="A", adjustment=("W1",))
    f = pd.DataFrame(dict(W1=w, A=a, Y=y))
    e = CausalStudy(f, design=d).identify(ATE(reference=0)).estimate(
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(C=np.inf, max_iter=1000),
        cross_fit=False, random_state=int(s.generate_state(1)[0]))["ate"]
    return e.support.label, e.psi, *e.ci

for i in (0, 1, 10):
    draws = [draw(i, r) for r in range(500)]
    print(i, sum(label == "supported" for label, *_ in draws),
          sum(lo <= .25 <= hi for _, _, lo, hi in draws))
```

Run `../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/probes/E/stress.py main 0 1 10` from the plans root with the thread settings in the header. Expected coverage is about 475/500. Cell 1, r=4 gives −.325 with interval [−.489, −.121] against truth +.25. Cell 10, r=0 gives −.748 [−.757, −.740]. The Gaussian comparator covered in 478/500. In cell 10, no treated shock appeared in 180/500 draws and none of these 180 intervals covered (descriptive subgroup).

The truth is .25 in all three cells. The shock has conditional mean zero. Completing the square gives exp(3z−4.5)φ(z)=φ(z−3), integrating to 1, with half the mass above z=3. The binary shock has expectation 1000 × .001 − 1 = 0. The probability of observing no treated binary shock is (1−.5 × .001)^2000 ≈ .368. In those draws the observed treatment contrast is centered near −.75. No estimator can infer the size of this unobserved component just from those samples. This finding concerns the confidence communicated by the interval label.

**Impact.** A cost analysis can report a statistically significant saving even though the intervention increases expected cost. The example uses randomized treatment and correctly specified low-dimensional models.

**Suggested fix.** Limit the support claim to measured outcome regimes and explain rare-cost risk where the estimate is displayed. An empirical skewness check alone cannot detect a component that was never sampled.

**Related.** X151-F5 and X151-F18 concern arm-weight concentration. Here each row has propensity .5 and the rare component is in the outcome.

---

## Scale-envelope table

See H1 and H2.

## Support-label scope table

| support row | dimensions the label conditions on | grid its study measured | unmeasured dimensions a user can vary | probed? | finding |
| --- | --- | --- | --- | --- | --- |
| T01.continuous | in-sample point TMLE, unbounded Gaussian family on this route | canonical-tmle bounded continuous outcome with effect modification | tail weight, rare treatment-specific outcome shocks | yes | E-001 |

## Journey reports

See B1–B6.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X151-F5, X151-F18 | see R for original cells | No supported misses in cell 3. All 500 labelled experimental at a true propensity of .015 in half the population. | — |

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| E | Ordinary point TMLE ATE, inference stress checks | Prior X151 fixes | Generalization to other estimands or methods requires separate laws and checks |

### Design and pilot exclusions

The preregistrations are [E-1](briefs/E-1.md), [E-2](briefs/E-2.md) and [E-3](briefs/E-3.md). Run [stress.py](probes/E/stress.py) with the batch arguments in E-3. Truths come directly from the conditional means, independent of cleverly. Each pilot used one draw per cell and a separate seed. No pilot contributes to coverage.

* Cell 6 returned DataError naming W1 and its 100 levels. This agrees with [the documented 50-level cap](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#column-names-and-text-columns). Cell 9 tests the cap itself.
* Cell 7 labelled the result experimental. Reading .ci raised CapabilityError explaining the three-effective-cluster minimum. With sizes 19 × 10 and 310, 500²/(19 × 10² + 310²) = 2.55. Cell 11 instead uses sizes 19 × 20 and 120, with 11.36 effective clusters overall.
* All remaining cells keep their assigned draws without replacement. The C argument to scikit-learn produced a FutureWarning about deprecation. The JSON counts it separately from inference warnings.

### Monte Carlo results

Each main cell uses 500 independent draws. Coverage h has MCSE sqrt(h(1−h)/m), with m the usable intervals, .00975 at nominal coverage and m=500. The one-sided exact lower-tail Binomial(m,.95) alarm is p<.001. A p in [.0001,.01] triggers one 2,000-draw repeat, with p<.001 required on that repeat. Bias is the mean estimate minus truth and has MCSE sample SD/sqrt(m), with an alarm above 3.5 MCSE absolute. Groups under 500 and lognormal bias are descriptive. No eligible test reached the near-line region. No bias alarm fired. All 5,000 fits returned intervals. Both controls triggered in every full cell. The width mutation halves both distances to the point estimate. The bias mutation shifts estimates by ten sample SD away from truth. See the [per-cell summaries](probes/E/) for exact probabilities, labels, warnings and control results.

| id | stress | labels | hits/m | coverage (MCSE) | bias (MCSE) | half-width hits |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | normal comparator | supported | 478/500 | .956 (.0092) | .000115 (.000196) | 337 |
| 1 | lognormal | supported | 370/500 | .740 (.0196) | .0694 (.0841) | 280 |
| 2 | binary risks .01 and .05 | supported | 475/500 | .950 (.00975) | .000630 (.000478) | 362 |
| 3 | weak overlap, small effective arm | experimental | 467/500 | .934 (.0111) | −.000175 (.00299) | 344 |
| 4 | p/n=.05 | overall | 477/500 | .954 (.00937) | −.00477 (.00412) | 322 |
| 4 | p/n=.05 | supported, descriptive | 408/426 | .958 (.00975) | −.00466 (.00433) | 279 |
| 4 | p/n=.05 | experimental, descriptive | 69/74 | .932 (.0292) | −.00536 (.0125) | 43 |
| 5 | p/n=.50 | experimental | 353/500 | .706 (.0204) | −.00535 (.00818) | 200 |
| 8 | strong effect heterogeneity | supported | 479/500 | .958 (.00897) | .000692 (.00280) | 339 |
| 9 | 50 categorical levels | supported | 474/500 | .948 (.0099) | .00405 (.00282) | 339 |
| 10 | rare large cost | supported | 320/500 | .640 (.0215) | −.0109 (.0445) | 310 |
| 11 | unequal cluster sizes | experimental | 496/500 | .992 (.00398) | −.000745 (.00167) | 422 |

The coverage table shows the total for each cell. When a cell has one label, the total and that label's results coincide. In cell 3 the supported-arm floor is 160 effective rows and 248 draws generated PositivityWarning. The lower-tail probability .0664 did not trigger the alarm. In cell 4, 74 draws received experimental labels, with a recorded reason of an effective arm size below 160. In cell 5 all 500 fits read experimental and emitted PositivityWarning even though true g=.5. Its coverage triggered the statistical alarm (p=1.15×10⁻⁶⁹). The fitting regime can overfit heavily at this dimension and the warning and label make this a scorecard caution only. In cell 11 the largest cluster is 4.80 times the mean, beyond the stated 3.34 limit. Its high coverage is descriptive under the one-sided rule.

## Areas that look sound

The normal comparator, binary rare-event law, heterogeneous-effect law and 50-level cell passed their coverage and bias checks. Their halved intervals triggered the alarm, as did the planted bias. The two pilot exclusions agreed with documented limits.

## Open questions

What tail assumptions can users substantiate before analysis for an outcome whose most expensive events may never occur in the sample?
