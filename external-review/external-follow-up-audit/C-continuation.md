# External follow-up audit findings

- Auditor: Codex (GPT-6), workstream C independent finding review
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this continuation. Both probes use the pinned 0.2.11 source.
- Machine: [Windows 11](C.md), 16 logical CPUs, 31.7 GiB, Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0. Independent [GCP replay](runs/wave-scale1.txt) on Debian 12 x86_64, 8 vCPUs, 32 GiB provisioned, Python 3.13.18, NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1, scikit-learn 1.9.1. Both limit OpenMP, OpenBLAS and MKL to one thread.
- Time spent: shared C continuation and independent review. The [Linux process](runs/review1/screen.time) took 5.36 seconds.

## Summary

One weight-routing error blocks a screened treatment pipeline and a user-nested pipeline. Both failures survived independent replay. The standard-error comparison in the original probe omitted a documented adjustment.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| C-101 | S2 | confirmed | seam | LEARN | Treatment pipelines crash under screening or user nesting, even without sampling weights |

## Findings

### C-101: Treatment pipelines crash under screening or user nesting, even without sampling weights

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** LEARN
- **Component:** Point-treatment TMLE, `treatment_learner`, `screen_treatment=True`, scikit-learn `Pipeline`
- **Location:** `src/cleverly/learners/_fitting.py:297–301,305–331,687–709` (`name, step = estimator.steps[-1]`, then `return step, name`), `src/cleverly/learners/screeners.py:649`, `src/cleverly/estimators/_nuisance.py:1503–1504,2116–2123`, `src/cleverly/data/validate.py:620–621`.

**What is wrong.** A treatment pipeline of `StandardScaler` followed by `LogisticRegression` fits until screening is enabled. Screening puts that pipeline inside another pipeline. A user who nests a pipeline in the final step encounters the same error with screening off. Both paths raise `ValueError: Pipeline.fit does not accept the sample_weight parameter.` This happens even when the analyst supplies no weights.

**Why it is wrong.** [Learner choices, lines 380–394](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L380-L394) accepts an “sklearn-compatible estimator object” in every nuisance slot, explicitly “screened (`screen_treatment=True`) or not.” [What a learner must provide, lines 10–34](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/nuisance-learners.md#L10-L34) describes forwarding observation weights. The classifier here accepts them, and neither step selects named columns.

The point fit sends `weights[rows]` on every fold. Missing design weights become an array of ones. The screen adds an outer step called `model`. The router stops at the inner pipeline, counts its variadic fit arguments as accepting weights, and sends `model__sample_weight`. The screened example needs `model__classifier__sample_weight`. The unscreened nested example needs `classifier__lr__sample_weight`. The inner pipeline receives a bare keyword in both failures.

**Reproduction.** From the plans root with the pinned source installed, run `python -B external-review/external-follow-up-audit/reviews/C/screen.py`. This is the unweighted part of the [independent replay](reviews/C/screen.py).

```python
import cleverly as cl
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression as LR
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(7139)
x = rng.normal(size=800)
a = rng.binomial(1, np.where(x > 0, .64, .36))
y = rng.binomial(1, .20 + .16*a + .27*(x > 0))
design = cl.PointTreatment(outcome="y", treatment="a", adjustment=("x",))
q = cl.CausalStudy(pd.DataFrame(dict(x=x, a=a, y=y)), design=design).identify(cl.ATE())
for screen, last in [(False, LR()), (True, LR()), (False, Pipeline([("lr", LR())]))]:
    model = Pipeline([("scale", StandardScaler()), ("classifier", last)])
    try:
        fit = q.estimate(outcome_learner=LR(), treatment_learner=model,
                         screen_treatment=screen, n_folds=2, random_state=7139)
        print(fit["ate"].psi)
    except ValueError as error:
        print(error)
```

The [screening floor](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L1465-L1476) retains the sole covariate. The three models should fit and return the same ATE within each design. A screened bare classifier only needs to fit because it omits scaling.

**Linux independent replay.** The [transcript](runs/review1/screen.jsonl) records a single two-fold draw with metadata routing disabled. Direct scikit-learn fits with the full parameter paths gave a maximum absolute probability difference of 0.0 between flat and nested pipelines in each design.

| Design | Flat, screen off | Bare, screen on | Flat, screen on | Nested, screen off |
| --- | --- | --- | --- | --- |
| No weights | 0.1499456502 | 0.1499452644 | ValueError | ValueError |
| Sampling weights 1 or 2 | 0.1501515763 | 0.1501528032 | ValueError | ValueError |

All four errors pass through `_fitting.py:709`. The [warning](runs/review1/screen.stderr) concerns whole-number sampling weights that could represent counts. It cannot explain the unweighted failures. The [process exited normally](runs/review1/screen.status) because the probe catches each exception.

**Windows original probe.** Run `python -B external-review/external-follow-up-audit/probes/C/continuation_cv.py --parallel` with the pin installed. The [probe](probes/C/continuation_cv.py) uses seed 101, 600 rows and three folds. Its [transcript](runs/C/continuation_cv.txt) shows a single unweighted draw changing from an ATE of 0.1777032666 to the same error when screening is enabled. With three repeats, both failing configurations crashed across four designs covering plain, weighted, clustered and weighted clustered data. The flat unscreened and bare screened controls fit in all four. Direct weighted nested fitting succeeded. These are fixed-input checks with different data on each machine. No simulation or coverage claim is involved.

**Impact.** Analysts using ordinary preprocessing cannot combine their treatment pipeline with the documented screen. Removing sampling weights cannot restore the fit. The exception advises passing a step-qualified keyword, but cleverly controls that call. No estimate returns in the failing cases.

**Suggested fix.** Follow the final estimator recursively when checking weight support and construct the full step path when passing the weights. Test both nesting routes with unit and nonconstant weights.

**Related.** [X146-F1](../library-audit-2026-12-06/findings/X146-F1.md) concerned column-name selection on an unnamed matrix. The present failure requires no column selection. The two forms of nesting share one cause.

---

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| C continuation | Binary point ATE, treatment pipeline, screening and weights, independently replayed | Repeats, clustering, fold evaluation, learner retention and two workers in the Windows probe | Other estimators and metadata routing enabled fall outside this replay |

## Areas that look sound

**Rejected standard-error lead.** In the plain Windows repeated fit, the probe reconstructed 0.0407144248 from the split variances and squared deviations about the median. The reported SE was 0.0409060385. The probe stopped at the split adjustment. [Arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#arm-leverage-correction), lines 223–253, 353–357 and 378–382, applies a further variance factor using the smallest count over draws and leaves the individual draws unchanged. `src/cleverly/estimators/tmle.py:4710,4833,4872–4896` combines the draws before applying this correction to the final estimates. The comparison omits that step, so it provides no evidence of a faulty aggregation. This review did not independently recompute the factor.
