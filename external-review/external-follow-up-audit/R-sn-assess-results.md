# R · SNMM learner guidance

### R-113: A supported SNMM interval directs GLM users to an unavailable learner check

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** LONG
- **Component:** StructuralNestedMean, interval support reason and nuisance assessment
- **Location:** `src/cleverly/_support.py:1550–1555,3502–3511`, `src/cleverly/assessment.py:680–716`, `src/cleverly/longitudinal/structural.py:967–971`.

**What is wrong.** The interval tells users that their learner fits must converge fast enough and says “check them with result.assess().” For a structural model with ordinary GLMs the assessment has no held-out nuisance report. It redirects to an empty learner record and a count of constant classifications. Neither shows whether the outcome regressions predict well.

**Why it is wrong.** The [general guidance](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/nuisance-learners.md#L653-L658) repeats that instruction. The [method reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L562-L570) accurately documents the redirect. The inconsistency is in the guidance on the interval itself. Predictive checks can reveal problems but cannot certify a convergence rate.

**Reproduction.** On the [fixed balanced panel](external-follow-up-audit/briefs/R-sn-assess.md) with 2,000 observations, fit two treatment nodes with five folds and seed 165404. From the audit checkout at `cfe7b784d25767c2b1d0fadeb103c307d7453608` run `python -B reviews/X165-assess.py` with the pinned library. Compare

```python
result.estimates["blip[A2:1:A1]"].support.reason
result.assess().validation["nuisance_models"]
result.structural_diagnostics.learner_diagnostics
result.structural_diagnostics.n_constant_fits
```

**Observed and expected.** [Records 2–5](runs/R-sn-assess/assess.jsonl#L2-L5) show the supported G42.two_nodes prompt, an explicit `unavailable` result, zero learner records and zero constant fits. Treatment predictions remain available. The wrapped learner produced ten inner risk records under the same split. The [LTMLE control](runs/R-sn-assess/assess.jsonl#L10-L13) returned actual held-out losses. All five controls passed. The prompt should name the structural checks and explain which learner checks remain with the analyst.

**Impact.** An analyst following the instruction cannot assess the outcome GLMs there. The assessment explicitly records the omission. It makes no false success claim.

**Suggested fix.** Use a structural-specific rate caveat and align the nuisance guide. Explain the limited diagnostics for plain GLMs and distinguish inner learner risks from an outer validation report.

**Related.** EFA-048 concerns sparse coverage. This interface discrepancy also occurs with balanced treatment histories.
