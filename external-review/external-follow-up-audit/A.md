# External follow-up audit findings

- Auditor: Codex, GPT-6, Windows fallback
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: 0.2.11, clean `cleverly[all]` environment
- Machine: 16 logical CPUs, 31.7 GiB RAM, Windows 11 build 26300. Python 3.13.18, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, polars 2.2.0, scikit-learn 1.10.0, narwhals 2.31.0, matplotlib 3.11.2 on both. OMP, MKL and OPENBLAS threads 1, Agg backend, bytecode writes disabled.
- Time spent: approximately 0.13 hours so far; workstreams run: A

## Summary

The wheel and checkout both run the README's main analysis. Both give the same point estimate, and the last printed decimal of the upper confidence limit differs from the published example. The quickstart's description of Riesz evidence conflicts with its linked reference. The discrepancy concerns how users choose an estimator. This walkthrough tests examples and guidance, without making a statistical validation claim.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| A-001 | S3 | confirmed | seam | DOCS | Capabilities promises support for a Riesz ATE that reports experimental |
| A-002 | S4 | confirmed | seam | DOCS | Two examples print an outdated upper confidence limit |

## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Getting started | with stated caveats | not assessed | check method evidence at source | not assessed | A-001, A-002 |

## Findings

### A-001: Capabilities promises support for a Riesz ATE that reports experimental

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Choosing an estimator for the ATE
- **Location:** [Quickstart, Other methods for the same question](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#L372-L374), `docs/getting-started/quickstart.md:372-374`

**What is wrong.** “No validation study covers it yet, so its results read experimental” is too broad. It follows examples with both continuous and binary outcomes.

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

**Impact.** A reader could rule out a studied estimator based on the introductory comparison.

**Suggested fix.** Distinguish the matched study row from the final label in both pages, including the no-arm-count override.

**Related.** X147-F11 concerned the count in the same guide. The Riesz evidence statement is separate.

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
| A | README, installation, 9 point estimands via available_methods, catalog and quickstart | Prior audits screened for overlap | No statistical study or scale run, both outside A |

`pages.py` discovers the Python fences and notebook cells at the pinned checkout. It uses the input fixtures in `tests/unit/test_documentation_runtime.py` for incomplete fragments, including the synthetic trial CSV, without its sample-size reductions. It runs ordinary Python with fresh page namespaces and temporary working folders. It allows 900 seconds per cell, including refit cells. It compares notebook stdout and plain display text with stored output using `tests/notebook_freshness.py`, checking that changes to a count and an ATE are detected. Differences in rich representation need manual review.

## Areas that look sound

The README estimate, row count, population truth, covariate list and method count matched on both installations. Changing an expected count from 2,000 to 1,999 and changing an ATE from 1.513 to 1.113 both triggered the text comparator.

## Open questions

Running 68 pages, including 28 notebooks, in each environment. Only completed examples count toward coverage.

