# External follow-up audit findings

- Auditor: Codex (GPT-6), B2 continuation
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this continuation, pinned editable 0.2.11
- Machine: Windows 11 build 26300, 10 cores / 16 logical, 31.7 GiB, Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0, CatBoost 1.2.10, matplotlib 3.11.2, psutil 7.2.2. BLAS, OMP, MKL, CatBoost and jobs set to one.
- Time spent: about 0.2 h including setup and retries, workstreams run: B2 only. Supplement to [B2](B2.md).

## Summary

Keep the offer in one three-level column to compare each offer with control. The two indicators in the first pass exclude each other. With the default adjustment each fit conditions on the other offer, so a customer receiving the other offer has zero chance of the focal offer. A native three-level candidate plus two independent channels avoids this problem. Reordering these candidates changes the default CatBoost ranking's numbers despite the documented guarantee. The learned rule gave no clear improvement over always sending offer 2 in this draw. The rule and the multiplicity adjustment were both labelled experimental.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| B2-101 | S3 | confirmed | seam | COND | Candidate order still moves CatBoost estimates and adjusted p-values |

## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Exposure ranking | with stated caveats | adjustment experimental | fix the adjustment column order | no | B2-101 |
| Multi-arm policy | with stated caveats | experimental, one split | realized actions and within-fit differences checked | no | — |

## Findings

### B2-101: Candidate order still moves CatBoost estimates and adjusted p-values

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** COND
- **Component:** `rank_exposures`, default mutual adjustment and max-T
- **Location:** [src/cleverly/exposure_ranking.py:1373–1378](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/exposure_ranking.py#L1373-L1378), `chosen.extend(name for name in candidate_names if name != candidate)`. See also lines 1521–1522 and 1672–1675.

**What is wrong.** The list order sets the order of the adjustment columns handed to the learners. Reversing the same list changes the fitted effects, raw p-values and adjusted p-values before the analyst changes any statistical setting. The library sorts the labels when drawing multipliers, after the learner has seen columns in a different order.

**Why it is wrong.** [Rank candidate exposures, The adjusted p-values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/rank-exposures.md#the-adjusted-p-values) promises “the same p-values, whatever order the candidates are listed in”. [Exposure ranking, lines 5819–5826](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L5819-L5826) repeats the claim. A seeded learner can depend on column position. The outer function controls that position.

**Reproduction.** From the plans root with the pinned environment, run `python -B external-review/external-follow-up-audit/probes/B2/native_uplift.py`. See the [script](probes/B2/native_uplift.py) and [observations](runs/B2/native_uplift.txt). Minimal comparison with the same thread limits:

```python
import numpy as np, pandas as pd
from catboost import CatBoostRegressor, CatBoostClassifier
from cleverly import rank_exposures
from cleverly.estimators import TMLE
g = np.random.default_rng(119)
n = 600
x, a = g.uniform(-1,1,n), g.integers(3,size=n)
f = pd.DataFrame(dict(x=x, a=a, email=g.integers(2,size=n),
    sms=g.integers(2,size=n), w=g.normal(size=n),
    y=a*(.4+x)+np.clip(g.standard_t(3,n),-20,20)), index=100+g.permutation(n))
k = dict(iterations=12, depth=4, thread_count=1, allow_writing_files=False,
         verbose=False, random_seed=119)
m = TMLE(outcome_learner=CatBoostRegressor(**k), treatment_learner=CatBoostClassifier(**k),
         n_folds=3, q_bounds=(-22.,23.), random_state=119, n_jobs=1)
names = ["a","email","sms"]
for cols in (["x","w"], ["x","w",*names]):
    for order in (names, names[::-1]):
        t = rank_exposures(f, candidates=order, covariates=cols, outcome="y", estimator=m)
        print(t.to_frame().sort_values(["candidate","parameter"]))
```

Expected the same adjusted p-values keyed by candidate and parameter. For a=1 vs 0, observed 0.0275 then 0.0353, effect 0.537413 then 0.510951. The maximum absolute raw p change was 0.002391. For a=2 vs 0 the effect moved from 0.879493 to 0.898289. Explicitly naming the same other candidates in a fixed covariate order makes both full tables identical after sorting, preserving the adjustment sets. Disabling mutual adjustment also restores equality but changes the models. This is a deterministic comparison of two calls on one frame, with the same default seed 0 and 10,000 adjustment draws. No error-rate claim.

**Impact.** Analysts who reorder a campaign list cannot exactly reproduce the advertised numbers. No 5% decision changed here. The underlying estimates move too, so increasing the multiplier draw count cannot address the cause.

**Suggested fix.** Append the other candidates in a canonical order before preparation and test the whole call with a seeded column-order-sensitive learner.

**Related.** X160-F1, incomplete for this learner. That finding concerned the draw order with invariant raw p-values. Its draw fix is present.

---

## Scale-envelope table

See [H1](H1.md) for the measured point-fit ladder and the scope limits below.

## Support-label scope table

See [D](D.md). No independent licensing verdict in B2.

## Journey reports

The seeded 600-row probe adds independent email and SMS indicators to the bounded law in B2. The noise is a symmetric t(3) clipped at ±20. For uniform x on [−1,1], the conditional mean a(0.4+x) gives marginal effects 0.4 and 0.8 and zero effects for the added channels. With only x and w in the adjustment, the native arm rows matched a direct ATE to 1e−12. Swapping the two direct arm values failed the comparison. The plan returned 18 fits. Dropping retained fits left the table unchanged. The ranking labels its three-level contrasts experimental, the two binary estimates supported, and the joint adjustment experimental. The null email channel had raw p=0.044 and adjusted p=0.0896. A reader who used the unadjusted interval to choose a channel would miss the multiplicity correction.

The three-fold learned policy assigned 54, 129 and 417 customers to 0, 1 and 2. Evaluating their assigned conditional means on these covariates gives 0.9071, versus 0.6869 with the actions deliberately reversed and 0.9924 for the sample oracle. The population oracle chooses 2 above −0.4 and 0 below, giving the integral of 0.4+x from −0.4 to 1, or 0.98. None is the population value of the fitted fold rules. The estimated value was 1.0302 [0.7768, 1.2883]. The same actions alongside fixed comparators yielded value 1.0277 and differences 0.9574 over always 0 and 0.0732 [−0.1099, 0.2581] over always 2. The current-practice comparator matched the observed mean 0.449451 and the gain was 0.580775. Each difference matched subtraction within its own fit. Use those joint contrasts for a deployment decision. A non-specialist should see uncertainty about replacing always 2 and avoid reading the estimated value as the performance of a single retrained policy.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X160-F1 | original linear repro outside this journey | yes, CatBoost and three candidates | B2-101 |

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| B2 continuation | native three-arm exposure, ordering, retention, learned value and fixed and natural comparators | assessment, plots, sensitivity and refutation | 1M × 300 on shared desktop, no coverage simulation or full refutation budget |

## Areas that look sound

The candidate and policy checks used zero-strength omitted-confounding bounds, seeded refutation calls with three repeats to check execution only, forest plots and save/load. The candidate bound centred at 0.8795. The source frame remained unchanged. No statistical clearance follows from this one sample.

## Open questions

Can the joint workload finish under a measured memory and runtime budget on an isolated host?
