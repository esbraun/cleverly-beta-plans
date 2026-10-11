from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/docs")


def edit(rel: str, old: str, new: str) -> None:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


edit(
    "user-guide/methods-learners.md",
    """rather than being ignored. A longitudinal fit refuses a point-only control such as `n_bootstrap=`
instead of accepting it and discarding it.""",
    """rather than being ignored. A longitudinal fit refuses a point-only control such as `repeats=`
instead of accepting it and discarding it.""",
)

edit(
    "user-guide/results-assessment.md",
    """A contrast inherits the inference status of its inputs. On a fit whose status supplies no
inference, the contrast refuses `ci` as its inputs do. The fit builds no simultaneous band.
""",
    """A contrast inherits the inference status of its inputs. On a fit whose status supplies no
inference, the contrast refuses `ci` as its inputs do. The fit builds no simultaneous band.

Use `ratio` for the risk ratio or the odds ratio of two levels. The interval is on the log scale.
Use `wald_test(null=...)` to test an estimate against a value other than the default null. Pass
`transform=` to `contrast` to compute the interval on the scale of a monotone map.

```python
from cleverly.inference import Transform

risk_ratio = result.ratio("ey[1]", "ey[0]")
test = risk_ratio.wald_test(null=1.5)
logged = result.contrast(
    lambda values: values[0] / values[1],
    ["ey[1]", "ey[0]"],
    transform=Transform.log(),
)
print(risk_ratio.ci, test.statistic, test.pvalue, logged.ci)
```

| call | what it reports | the null it tests by default |
| --- | --- | --- |
| `result.ratio(a, b)` | $\\psi_a / \\psi_b$, interval on the log scale | 1 |
| `result.ratio(a, b, kind="or")` | the ratio of the two odds. The outcome must be binary | 1 |
| `estimate.wald_test(null=c)` | the Wald statistic and its two-sided p-value at $c$ | the scale's default: 0, or 1 for a ratio |
| `result.contrast(fn, names, transform=f)` | $fn$ of the estimates, with the interval $f^{-1}(f(\\hat h) \\pm z\\,se)$ | $f(0)$, so pass `wald_test(null=...)` when 0 is outside the domain of $f$ |

[Transformed parameters](../technical-reference/inference.md#transformed-parameters) gives the
arithmetic.
""",
)

edit(
    "user-guide/longitudinal.md",
    """Each node fit uses the relevant uncensored, event-free risk set. The result key preserves regimen
and horizon.
""",
    """Each node fit uses the relevant uncensored, event-free risk set. The result key preserves regimen
and horizon.

Read ratios and the restricted mean survival time (RMST) off the fitted curve. They refit nothing.

```python
risk_ratio = risks.ratio("risk_regimen[always @ t=2]", "risk_regimen[never @ t=2]")
survival_ratio = risks.ratio(
    "risk_regimen[always @ t=2]", "risk_regimen[never @ t=2]", view="survival"
)
rmst = risks.rmst("always", 3, versus="never")
print(risk_ratio.ci, survival_ratio.psi, rmst.psi, rmst.ci)
```

| call | what it reports |
| --- | --- |
| `ratio(a, b)` | the risk ratio of two levels at one horizon, with its interval on the log scale |
| `ratio(a, b, view="survival")` | the ratio of the two survival probabilities |
| `ratio(a, b, kind="or")` | the odds ratio of the two levels |
| `rmst(d, tau)` | the RMST up to node `tau`, $\\tau - \\sum_{t<\\tau} F_d(t)$, in node units |
| `rmst(d, tau, versus=b)` | the difference of two RMSTs |
| `rmtl(d, tau, cause)` | the restricted mean time lost to one cause |

`rmst` needs the risk at every horizon from 1 to `tau - 1`. For nodes spaced $\\Delta$ apart,
multiply by $\\Delta$ to get calendar time.

Pass `n_bootstrap=` to refit the whole estimator on resamples. Each estimate then carries a
percentile interval beside its influence-curve interval.

```python
bootstrapped = study.estimate(
    RegimeMean({"always": 1, "never": 0}, horizons=(1, 2)),
    outcome_learner=LinearRegression(),
    pseudo_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    n_bootstrap=200,
    random_state=0,
)
print(bootstrapped.summary())
```

The [bootstrap contract](../technical-reference/longitudinal-tmle.md#the-full-refit-bootstrap)
states what each replicate resamples and refits. The registered study measures the percentile
interval with correctly specified GLM nuisances at $n = 1000$ only.
""",
)
print("ok")
