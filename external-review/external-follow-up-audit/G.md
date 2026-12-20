# External follow-up audit findings

- Auditor: Codex GPT-6, Windows fallback
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in G, see A
- Machine: 16 logical CPUs, 31.7 GiB RAM, Windows 11 build 26300, Python 3.13.18, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0. OMP, OPENBLAS and MKL threads 1.
- Time spent: approximately 0.15 hours, workstreams run: G

## Summary

The guide doubles the observed share of residual variance explained by its benchmark covariate. A negative-control report contradicts its own table when a candidate control encodes treatment. A high-stakes analyst should distinguish the numerical size of a sensitivity bound from what the report says it rules out. A-003 covers the unequal-strength interpretation of the E-value and B5-001 covers risk selection for survival. The refutation guide explicitly cautions that a placebo cannot rule out missing confounders. Its negative-control example describes both residual bias and an invalid control as possible explanations. The checks below separate exact arithmetic and planted examples from repeated-sampling calibration.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| G-001 | S2 | confirmed | seam | DOCS | W1 removes 49.9% of remaining variation, reported as 99.5% |
| G-002 | S3 | confirmed | seam | REFUTE | A control contrast of +3 is described as zero by construction |

## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Sensitivity | with stated caveats | selected point calculations only | interpretation and survival selection | see H2 | G-001, A-003, B5-001 |
| Refutation | with stated caveats | no independent size or power study | read the test-specific scope | see H2 | G-002 |

## Findings

### G-001: The guide credits W1 with explaining 99.5% of residual variation when it explains about 50%

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** omitted-variable benchmark
- **Location:** [docs/user-guide/sensitivity.md:151-179, Compare with a covariate you recorded](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#compare-with-a-covariate-you-recorded), `src/cleverly/sensitivity/omitted_variable.py:4050-4062,4112-4121,4635-4640`, `docs/technical-reference/validation-methods.md:2062-2068`

**What is wrong.** The advice on presenting the comparison to a manager says “W1 explains almost all the outcome variation the others leave (0.995)”. That number is the proxy used to model a hypothetical additional confounder. It overstates the observed fraction explained by W1 by about 49.6 percentage points.

**Why it is wrong.** Write S and L for residual variances without and with W1. The actual fraction removed by W1 is (S−L)/S. The code computes `self.sigma2_short / self.sigma2_long - 1.0`, or (S−L)/L. [Chernozhukov et al., Appendix E.5, equation 29 and Remark 8](https://arxiv.org/pdf/2112.13398#page=66) use this latter gain as a proxy for a hypothetical strength under the equal-gain assumption. The technical reference preserves that distinction. For gain G the fraction removed is G/(1+G).

**Reproduction.** Run `python -B probes/G/benchmark.py` from the audit directory. See `runs/G/benchmark.txt`.

```python
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.datasets import make_linear_ate
df, _ = make_linear_ate(1000, seed=1)
design = PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"))
f = CausalStudy(df, design=design).estimate(ATE(), outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
b = f.sensitivity.benchmark(covariates=("W1",), random_state=1)
print(b.cf_y, 1-b.sigma2_long/b.sigma2_short)
```

Observed proxy 0.995486, actual fraction 0.498869. The residual variance falls from 1.969323 to 0.986889. The printed bound at the proxy strengths is [1.205, 1.721], as expected.

**Impact.** The guide encourages users to judge the plausibility of omitted confounders by comparison with observed variables. Calling a variable that halves residual variance an almost perfect predictor can make the benchmark look implausibly demanding. The example’s numerical bounds can stay as computed.

**Suggested fix.** Say that W1 removes about half the remaining variance, then explain how an equal absolute gain from an additional variable would remove nearly all the variance still left.

**Related.** None. X175-F3 concerns a different calibration for simulated confounding.

---

### G-002: A negative-control estimate of +3 is described as zero by construction

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** REFUTE
- **Component:** negative-control outcome summary and detail
- **Location:** `src/cleverly/validation/refute.py:5364-5387,7444-7451,7477-7483`, [docs/user-guide/refutation.md:282-291, Test a control outcome the treatment cannot affect](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/refutation.md#test-a-control-outcome-the-treatment-cannot-affect), `docs/technical-reference/validation-methods.md:5216-5228`

**What is wrong.** On a candidate control that encodes treatment, the report shows 3.0000 and states “the adjustment set determines the control, so its contrast is 0 by construction”. The detail repeats the causal explanation. The report appropriately withholds a Wald test.

**Why it is wrong.** The guide explicitly says a nonzero estimate can flag an invalid control. The check `std_error < _ROUNDING_SE * spread` cannot distinguish a function of W alone from a perfect fit by A and W. In this balanced example, conditional on W the two equally likely values are 2W and 2W+3. Their variance is 2.25. The conditional contrast is exactly 3 everywhere.

**Reproduction.** Run `python -B probes/G/alias.py` from the audit directory. See `runs/G/alias.txt`.

```python
import pandas as pd
import numpy as np
from cleverly import CausalStudy, PointTreatment, ATE
from sklearn.linear_model import LinearRegression, LogisticRegression
a,w,u=np.indices((2,2,250)).reshape(3,-1)
df=pd.DataFrame(dict(A=a,W=w,Y=a+w+u%3))
f=CausalStudy(df,design=PointTreatment(outcome="Y", treatment="A",adjustment=("W",))).estimate(
    ATE(),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
    random_state=1776,cross_fit=False)
z = f.diagnostics.refute(tests=("negative_control_outcome",),
    negative_control_outcome=2*w+3*a, random_state=1776)
print(z.summary(), z.tests[0].detail)
```

Observed +3, SE 2.88e-16 and the claim above. Expected +3 with a warning that the SE cannot support a Wald statistic. The W-only control 2W is correctly refused. Adding balanced noise to the treatment-contaminated control retains +3 and gives p below 0.0001.

**Impact.** The exact estimate is visible, but someone checking a suspected treatment leak gets a contradictory explanation that could lead them to dismiss it.

**Suggested fix.** Describe the small SE and withhold the statistic. Only attribute degeneracy to the adjustment set when established separately.

**Related.** X172-F10. The original false alarm is fixed. The new explanation overgeneralizes the guard.

---

## Scale-envelope table

See H2.

## Support-label scope table

See D.

## Journey reports

See B1 and B5.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X172-F10 | no for 2W | yes, treatment also determines the control | G-002 |

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| G | Binary point ATE, benchmark, negative controls and E-value worked examples | refutation guide and point calibration study | No new Monte Carlo size or power estimates pending design review. No full replication of the 401(k) or catheterization empirical analyses. |

## Areas that look sound

Source checks use [Ding and VanderWeele, Illustration and equation 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC4820664/), the authors’ [EValue worked examples](https://cran.r-project.org/web/packages/EValue/vignettes/unmeasured-confounding.html), [Chernozhukov et al., Theorem 2 and Table 2](https://arxiv.org/pdf/2112.13398) and [Dorn, Guo and Kallus, section 4, equation 9](https://arxiv.org/pdf/2112.11449). The empirical papers require fitted nuisance quantities to reproduce their full tables. The binary calculations here use known cell probabilities.

Run `python -B probes/G/exact.py` from the audit directory. Observations and controls are paired in `runs/G/exact.txt`. No Monte Carlo conclusions follow.

- The E-value conversion matched the authors’ worked examples for RR 3.9 and its nearer limit 1.8 (7.263034 and 3), protective RR 0.8 and 0.91 (1.809017 and 1.428571), and the smoking example 10.73 and 8.02 (20.9478 and 15.5234). RR 1 gives 1. Using the RR alone fails every non-null case. The probe supplies the relevant limit directly.
- The 4,000-row balanced binary law has arm risks 0.6 and 0.2 at each W. The residual variance is 0.2 and the mean squared representer is 4. Omitted-variable bias vanishes on either zero axis and increases with each strength in the grid, matching the square root of 0.8 times cf_y times cf_d/(1−cf_d). Dropping the denominator gives 0.438 instead of 0.566 at (0.6, 0.4).
- The six marginal ranges expand from [0.4, 0.4] at gamma 1 to [−0.16, 0.64] at 5, matching the Bernoulli formula. Combining both lower endpoints misses the true zero lower bound at 3 by 0.267.
- Recording half of every cell and tilting only the treated arm gives `0.1 + 0.5 expit(log(1.5) + gamma)`. The results increase from 0.18437 to 0.55862, passing through 0.4 at zero. Ignoring the tilt fails at every nonzero value. The separate simulated-confounding analysis on an identified fit returns the original 0.4 at zero and 0.18956 after a 25% treatment flip. This is a single stress scenario.
- A balanced binary control gave contrast 0 and p = 1. Planting a 0.3 difference yielded 0.3 and p below 0.0001. The reports appropriately describe both cases without issuing a verdict. See G-002 for an exceptional control. The [published point calibration page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/refuter-calibration-point.md)’s T2 cell reports 49/50 detections of a confounded control and 44/50 for stale placebo rows. These are the project’s own counts, not an independent replication.

## Open questions

Which refutation verdicts retain their measured operating characteristics beyond the published laws? A deterministic null/alternative pair alone cannot establish that.
