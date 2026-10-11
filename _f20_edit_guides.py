def edit(p: str, pairs: list[tuple[str, str]]) -> None:
    s = open(p, encoding="utf-8", newline="").read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, old[:80])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="").write(s)


edit(
    "docs/user-guide/estimands.md",
    [
        (
            """Pass `stacked_mar` when you estimate `NaturalCourseMean()` from a study with `missingness=`. The
fit generates one near-balanced outer partition. Both configurations require binary treatment,
unweighted iid rows, and iterative unweighted logistic targeting.
""",
            """Pass `stacked_mar` when you estimate `NaturalCourseMean()` from a study with `missingness=`. The
fit generates one near-balanced outer partition. Both configurations require iterative unweighted
logistic targeting. The treatment can have two or more arms. The ordinary fit also accepts fixed
weights and clusters. The stacked fit requires unweighted iid rows.

`PopulationAttributableRisk` and `PopulationAttributableFraction` accept `missingness=` too. The
fit stacks the natural-course mean and the reference-arm mean on the same rows, so it also uses a
treatment model:

```python
import numpy as np

from cleverly import CausalStudy, PointTreatment, PopulationAttributableRisk

rng = np.random.default_rng(7)
observed = frame.assign(Delta=(rng.random(len(frame)) < 0.85).astype(int))
observed.loc[observed["Delta"] == 0, "Y"] = np.nan
mar_study = CausalStudy(
    observed,
    design=PointTreatment(
        outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), missingness="Delta"
    ),
)
in_sample_mar = TMLEMethod(
    models=ModelSpec(
        outcome_learner=LogisticRegression(max_iter=1000),
        treatment_learner=LogisticRegression(max_iter=1000),
        missingness_learner=LogisticRegression(max_iter=1000),
    ),
    cross_fitting=CrossFitting(enabled=False),
)
attributable = mar_study.estimate(PopulationAttributableRisk(reference=0), method=in_sample_mar)
```

The [PAR and PAF contract](../technical-reference/point-treatment-tmle.md#par-and-paf-with-missing-outcomes)
gives the stack, its conditions, and the compositions it refuses.
""",
        ),
    ],
)

edit(
    "docs/technical-reference/validation-methods.md",
    [
        (
            "| 3 | `natural_course` | a missing-outcome `NaturalCourseMean` fit | `unavailable` |",
            "| 3 | `natural_course` | a missing-outcome `NaturalCourseMean` fit that reports `ey_obs` alone | `unavailable` |",
        ),
        (
            """The omitted-variable bound refuses a fit with a response mechanism. Its sentence points at the tilt
only when this table admits the fit.""",
            """The tilt is arm-specific. A fit that reports `ey_obs`, PAR or PAF beside arm means passes the
table, and three rules keep the natural-course targets out of the tilt:

| request | result |
| --- | --- |
| `missingness_tilt(estimands=...)` that names `ey_obs`, `par` or `paf` | `CapabilityError` that names those targets and the arm-mean remedy |
| the default sweep | the arm means and contrasts only. The capability row's interpretation names the skipped targets |
| a bare `tipping_gamma()` whose default would fall to the one reported arm mean | the same `CapabilityError`, rather than a silent switch to the arm mean |

A fit that reports PAR or PAF and no arm mean meets rule 7. `tests/unit/test_attributable_mar_capabilities.py`
checks each row.

The omitted-variable bound refuses a fit with a response mechanism. Its sentence points at the tilt
only when this table admits the fit. On a fit that reports `ey_obs`, PAR or PAF, the pointer names
the arm means, and a bound request for PAR or PAF carries no pointer.""",
        ),
    ],
)
