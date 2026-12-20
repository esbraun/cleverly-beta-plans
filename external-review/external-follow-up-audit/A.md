# External follow-up audit findings

- Auditor: Codex, GPT-6, Windows fallback
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: 0.2.11, clean `cleverly[all]` environment
- Machine: 16 logical CPUs, 31.7 GiB RAM, Windows 11 build 26300. Python 3.13.18, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, polars 2.2.0, scikit-learn 1.10.0, narwhals 2.31.0, matplotlib 3.11.2 on both. OMP, MKL and OPENBLAS threads 1, Agg backend, bytecode writes disabled.
- Time spent: approximately 0.25 hours; workstreams run: A

## Summary

The quickstart can mislead readers about when a missing confounder might explain away an effect. Its threshold applies to equal-strength associations and the package’s own plot illustrates a counterexample. The wheel and checkout both run the README's main analysis. Both give the same point estimate, and the last printed decimal of the upper confidence limit differs from the published example. The quickstart's description of Riesz evidence conflicts with its linked reference. The discrepancy concerns how users choose an estimator. This walkthrough tests examples and guidance, without making a statistical validation claim.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| A-003 | S2 | confirmed | seam | DOCS | The quickstart rules out confounding that its own E-value plot allows |
| A-001 | S3 | confirmed | seam | DOCS | Capabilities promises support for a Riesz ATE that reports experimental |
| A-002 | S4 | confirmed | seam | DOCS | Two examples print an outdated upper confidence limit |

## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Getting started | no | not assessed | check method evidence at source | not assessed | A-003, A-001, A-002 |

## Findings

### A-003: The quickstart rules out confounding that its own E-value plot allows

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Quickstart, sensitivity interpretation and short assessment
- **Location:** [Check the fit and its sensitivity](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#L253-L257), `docs/getting-started/quickstart.md:253-257`, `README.md:128-129` (Quick start), `src/cleverly/_summary/vocabulary.py:4539-4543`

**What is wrong.** The guide says the two associations would need to be about 3.5 each, then concludes “If no plausible unrecorded factor is that strongly tied to both, the conclusion stands.” The short assessment also says a confounder “would need a risk ratio of 3.52 with both”. A user could accept the estimate even when a plausible asymmetric pair lies on the package’s own explain-away curve.

**Why it is wrong.** The E-value is the equal-strength point. [Sensitivity analysis, The E-value](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L200-L216) correctly allows a stronger association to compensate for a weaker one. [Ding and VanderWeele, section 2, result 1, equation (1)](https://arxiv.org/pdf/1507.03984#page=7) give the joint factor `xy/(x+y−1)`. At (3, 4.5) this is 2.077, exceeding the example’s converted 2.0515, although 3 is below 3.52. As a control, (3, 3) gives 1.8, too low. The conversion for the continuous score is approximate. This checks the guide’s logic on that scale, without asserting a real confounder exists.

**Reproduction.** Run `python -B probes/A/reading.py`. This uses the quickstart’s seeded data before the cosmetic renaming of its columns.

```python
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
from sklearn.linear_model import LinearRegression, LogisticRegression
import numpy as np
df, _ = make_linear_ate(n=2000, seed=7)
e = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A",
                adjustment=("W1","W2","W3","W4"))).identify(ATE(reference=0))
r = e.estimate(outcome_learner=LinearRegression(),
               treatment_learner=LogisticRegression(C=np.inf, max_iter=1000),
               cross_fit=False, random_state=7)
v = r.sensitivity.evalue()
line = v.plot(max_strength=8).axes[0].lines[0]
x, y = line.get_data()
i = np.argmin(abs(x-3))
print(v.point, v.risk_ratio, line.get_label(), x[i], y[i])
print(r.assess().summary())
```

Observed `3.520173 2.051475 Could explain the estimate away 3.002088 4.320616`. The estimate curve itself contradicts the guide’s condition. The expected reading is that the equal-strength case requires 3.52 apiece, while plausible unequal strengths require a joint check.

**Impact.** A reader following the instructions for reporting a program effect can mistakenly treat it as robust. The curve and calculation are consistent. The error lies in the decision rule given to the reader.

**Suggested fix.** Replace the reassurance and qualify both short summaries with the equal-strength assumption, directing readers to the trade-off curve for unequal associations.

**Related.** None. X176-F11 concerns the standardizing SD.

---

### A-001: Capabilities promises support for a Riesz ATE that reports experimental

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Choosing an estimator for the ATE
- **Location:** [Quickstart, Other methods for the same question](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#L372-L374), `docs/getting-started/quickstart.md:372-374` and `docs/user-guide/capabilities.md:151-155` (Weights learned without a treatment model)

**What is wrong.** The capabilities page says that a default direct cross-fitted binary ATE without weights or clusters “reads supported”. The quickstart gives the opposite label for the wrong reason. It says “No validation study covers it yet, so its results read experimental”. It follows examples with both continuous and binary outcomes.

**Why it is wrong.** The linked [capabilities page, Weights learned without a treatment model](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/capabilities.md#L147-L161) lists four studies and explicitly covers certain binary ATEs. `docs/technical-reference/riesz-tmle.md:309-326` names those studies and reports cell counts.

**Reproduction.** Run `python -B probes/A/catalog.py /workspace/cleverly-tmle` from the audit directory.

```python
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
from sklearn.linear_model import LogisticRegression
df, _ = make_binary_outcome(n=2000, seed=11)
e = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A",
                adjustment=("W1","W2","W3"))).identify(ATE())
r = e.estimate(method="riesz_tmle", outcome_learner=LogisticRegression(max_iter=1000),
               random_state=7)
s = r.estimates["ate"].support
print(s.label, s.row)
```

The capabilities page predicts `supported`. The probe returned `experimental RZ01`. The [arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L377-L379) explains why. Without an arm propensity the final label is `sparse_arm_plugin`, even when a study row matches. See also `tests/unit/test_riesz_direct.py:1151-1160`, which disables the leverage check for its supported-label assertion. This is a documentation conflict, distinct from the known X151 leverage work.

**Impact.** A reader could promise a supported result after reading the catalog or rule out a studied estimator based on the introductory comparison.

**Suggested fix.** Distinguish the matched study row from the final label in both pages, including the no-arm-count override.

**Related.** X147-F11 concerned the count in the same guide. The Riesz evidence statement is separate. The leverage override is part of X151-F5.

---

### A-002: Two examples print an outdated upper confidence limit

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Point TMLE, printed confidence interval
- **Location:** [README, Quick start](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/README.md#L102-L116), `README.md:102,116` and [Reading a summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L128), `docs/user-guide/reading-output.md:128`

**What is wrong.** The example prose and table give “[1.422, 1.603]”.

**Why it is wrong.** Both installations return an upper limit of 1.6035318140544506, which the library displays as 1.604 at three decimals.

**Reproduction.** Run `python -B probes/A/pages.py /workspace/cleverly-tmle 0/1 README` on each install.

```python
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
from sklearn.linear_model import LinearRegression, LogisticRegression
df, _ = make_linear_ate(n=2000, seed=7)
e = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A",
                adjustment=("W1","W2","W3","W4"))).identify(ATE(reference=0))
r = e.estimate(outcome_learner=LinearRegression(),
               treatment_learner=LogisticRegression(C=float("inf"), max_iter=1000),
               cross_fit=False, random_state=7)
print(r["ate"].ci, r.summary())
```

Observed `[1.422, 1.604]` versus the published `[1.422, 1.603]`. The ATE prints as 1.513 in both cases.

**Impact.** A reader comparing output sees a last-digit difference, with no change to the example's conclusion.

**Suggested fix.** Refresh the displayed endpoint in the two places, or give the prose at two decimals.

**Related.** None.

---

## Scale-envelope table

Outside A.

## Support-label scope table

Outside A.

## Journey reports

Outside A.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X147-F11, method count | no, five listed | separate evidence wording | A-001 |
| X150-F7, continuous ATE | no, README summary note names `q_bounds` and `cross_fit=False` | not tested | — |

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| A | README, installation, quickstart, assessment, conditional-effects, data-design, estimands, inference on both installations (55 blocks each), nine estimands via available_methods, five group signatures on checkout, static binding across 641 examples on both installations | Prior audits screened for overlap | 60 pages per install await A-1. No statistical study or scale run, both outside A |

`pages.py` discovers the Python fences and notebook cells at the pinned checkout. It uses the input fixtures in `tests/unit/test_documentation_runtime.py` for incomplete fragments, including the synthetic trial CSV, without its sample-size reductions. It runs ordinary Python with fresh page namespaces and temporary working folders. It allows 900 seconds per cell, including refit cells. It compares notebook stdout and plain display text with stored output using `tests/notebook_freshness.py`, checking that changes to a count and an ATE are detected. Differences in rich representation need manual review.

## Areas that look sound

The [supplemental signature check](reviews/signatures.md) parsed 189 Python fences and 452 notebook cells. Each environment resolved 818 of 819 import occurrences and successfully bound 1,234 of 1,235 direct calls. The remaining example explicitly required PyTorch, absent from both environments. Planted import and argument faults were detected. This does not test instance-method dispatch or output. The 66 default values in the five group signatures matched the main settings tables after separating method-specific overrides. All nine arm and population estimands checked listed TMLE. The binary quickstart's two separate plans count 360 candidate fits at defaults and 20 with the explicit learners. The page says that the 360 refers to the omitted-learner case. The README estimate, row count, population truth, covariate list and method count matched on both installations. Changing an expected count from 2,000 to 1,999 and changing an ATE from 1.513 to 1.113 both triggered the text comparator.

## Open questions

The pilot covered seven pages. The A-1 runner completed the eight additional cells of `docs/user-guide/inference.md` without exceptions, output mismatches or stderr on [source](runs/A-1/source/07.json) and [wheel](runs/A-1/wheel/07.json). [A-1](briefs/A-1.md) has 60 pages remaining (586 cells per installation), including every notebook. Method-specific overrides and prose return-type claims were not exhaustively checked. No claim is made about notebook rendering or the TWINS download.
