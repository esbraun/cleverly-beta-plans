# G10 independent review of the six-level study description

**Retain one additional S3 documentation finding.** The stream identifier alone is harmless. The generated table separately asserts that both nuisances were correctly specified. The law and actual learner classes contradict that assertion. The page also describes fitted categorical treatment probabilities as generating probabilities. These errors concern the study description and survive correction of the [misplaced G10 support limit](D-g10-refute.md).

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. This is an exact, deterministic review of the pinned sources and committed results. I made no fits or runs. The reproduction below gives the values by direct substitution.

### The six-level longitudinal policy study misstates the nuisance models it tested

- **Severity:** S3
- **Confidence:** confirmed by exact derivation
- **Lens:** seam
- **Area:** DOCS
- **Component:** Longitudinal modified treatment policies, six-level categorical minus-one contrast, one fold
- **Location:** [Theory properties](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md#L114-L127) at line 125, [What was compared](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md#L21-L26) at line 24, and `tests/studies/evidence/descriptions.py:260,5550–5568,5573–5584,5623–5625` (`tested = "both nuisances are correctly specified"`).

**What is wrong.** The “what was tested” column says “both nuisances are correctly specified.” Lines 121–124 use those two categories for the outcome regression and treatment mechanism. Line 24 says the categorical fit uses “the generating probabilities.” In fact the fit estimates treatment probabilities from sample counts within histories. Its two initial outcome regressions cannot represent the corresponding conditional means. The [diagnostic explanation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md#L177-L189) correctly distinguishes the stream name from the misspecified regressions.

**Why it is wrong.** The property declaration does carry `both_correct` at `tests/studies/longitudinal_mtp_properties.py:498–507`. But the categorical branch at lines 735–736 and 776–779 calls `categorical_fit(frame)`, which calls `fit(frame, CATEGORICAL)` at lines 298–299. That branch uses the primary learners. The configuration-specific continuous fit at line 824 never runs for this cell.

* `tests/studies/canonical_longitudinal_mtp.py:24–36,373–379,394–420` supplies `QuasiBinomialGLM(), LinearRegression(), CellProbabilities()`. The last learner calculates weighted sample fractions for each distinct history (`tests/discrete_law_longitudinal_multivalue.py:194–223`). Saturated treatment models can represent the law. The categorical fit still estimates their probabilities. Giving R the same fitted ratio does not supply either implementation with the true probabilities.
* `src/cleverly/longitudinal/sequential.py:3867–3877,3978–3979,4116–4122` concatenates history and categorical arm indicators and selects the outcome and pseudo-outcome learners by node. The quasi-binomial learner adds an intercept and predicts with the logistic link (`tests/studies/fractional_glm.py:291–305,370–375`). Neither design adds interactions. The witnesses below allow a different main effect for every treatment level.

**Reproduction.** From the pinned library root with `src` on the import path, read the law and deterministic policy using `python -B -` with the following input. No random draw or model fit is involved. The law, finite-sum truth and policy are at `tests/studies/longitudinal_mtp_common.py:304–330,337–359,399–413`.

~~~python
from tests.studies.longitudinal_mtp_common import CATEGORICAL_LAW as d, _minus_one

def odds(w, l):
    p = d.q[w, 0, l, 0]
    return p / (1 - p)

def continuation(w, a):
    p = d.p_l2[w, a]
    return sum(prob * d.g2[w, a, l, b] * d.q[w, a, l, _minus_one(b)]
               for l, prob in enumerate((1 - p, p)) for b in range(6))

print(round(odds(0, 0)*odds(1, 1)/(odds(0, 1)*odds(1, 0)), 8))
x, y, z, t = (continuation(w, a) for w in range(2) for a in range(2))
print([round(v, 5) for v in (x, y, z, t)], round(t-z-y+x, 5))
~~~

| Test on positive-probability histories | Required by fitted model | Value from law |
| --- | --- | --- |
| Node 2, fix A1 = A2 = 0 and vary W and L2. An additive logit requires equal W odds ratios across L2. | Cross-product of odds equals 1 | Probabilities 0.15, 0.20, 0.20, 0.25 give (3/17 × 1/3)/(1/4 × 1/4) = 16/17 = 0.94117647 |
| Node 1, conditional mean under the node-2 minus-one policy, varying W and first treatment across 0 and 1. Additive least squares requires equal W differences. | Difference of differences equals 0 | Means 0.335, 0.38775, 0.39775, 0.45150 give 0.00100 |

The first-treatment values used here both survive the minus-one rule unchanged. The second-node sum uses the mapped second treatment and averages over the intervening covariate and natural second treatment conditional on the first. These are restrictions on the initial regression classes. A successful targeting step or agreement of marginal estimates cannot make the classes contain these conditional means.

**Impact.** An analyst could read the efficiency failure as evidence from a fully correctly specified fit with known treatment probabilities. The actual study uses a fitted six-level mechanism with sparse histories. The later explanation mitigates the inconsistency. There is no demonstrated estimator failure or new coverage alarm. In `tests/canonical/longitudinal_mtp/properties.csv:8`, 2,000 draws at n = 2,000 gave coverage 0.9430. Coverage and SE calibration passed, and the upper limits of the empirical and reported efficiency intervals exceeded 1.10. The [red-cell ledger](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/red-cells.md#L222) records the failure under `mtp-longitudinal-limits`. The diagnostic uses the same nuisance classes (`tests/diagnostics/longitudinal_mtp_categorical_efficiency/run.py:17–22`). The discrepancy does not identify a new cause for the efficiency result.

**Suggested fix.** Give this study and categorical arm a specific description through `STUDY_ARM_CELLS` at `descriptions.py:5560–5584`. Say that it estimates saturated treatment probabilities and uses misspecified logistic and least-squares outcome regressions. Correct line 24 to describe fitted cell proportions. Retain the existing cell identifier, independent efficiency-bound description, numerical results and verdict.

**Related.** No earlier finding found for these statements in the deep review, scaling reviews, X145–X183 findings or consolidated follow-up. X157-F10 concerns a binary tilt range and X166-F8 concerns memory. The G10 limit error at `tests/studies/evidence/support_dispositions.py:552–560` affects the public row receiving the numbers. It does not generate this method table.
