# Independent challenge of R-127

**Retain as confirmed S3, RESULT.** The default direct Riesz risk ratio reports a measured shortfall in a diagnostic the fit cannot compute. The technical reference [Arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L377-L379) calls for an experimental result under `sparse_arm_plugin`, an explanation that the arm count is unavailable, and unchanged variance. The disputed count is an effective count based on variance shares. It is distinct from the number of observed people in each arm.

## What the receipt establishes

[Point line 4](../runs/R-recovered/point.jsonl#L4) prints `rr experimental sparse_arm_plugin` and “sit on fewer effective rows than the arm support floor”. The assertion is complete before the cutoff. Historical X155 p10 blob `5ae6c4487c0d9d8f34037b4156888febfb06c011`, lines 18–37, prints only the first 140 characters of the reason from the frame. The default call uses `RiskRatio()`, 1,200 rows, data seed 3 and fit seed 0 with no cluster or weight arguments. The excerpt supplies no count, matched row ID, suffix, interval, variance or summary.

Line 2 expected a supported default. This positive control failed. The five changed fits also read experimental, with option differences in their prefixes. Final labels alone cannot test whether the key distinguishes the options. Those truncated prefixes do not independently demonstrate the full below-floor claim.

## What follows from the pinned source

At `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, paths below are under `src/cleverly/`.

1. `methods.py:4124` defaults to direct Riesz. `riesz/engine.py:335–370` sets `fit_treatment=False` and attaches the representer. In the discrete point path (`estimators/tmle.py:4911–4936`), `estimators/_arm_leverage.py:288–289` returns `None` for this draw. RR qualifies at lines 66 and 432–435. Lines 395–398 label it and return before the correction and floor comparison at 412–416.
2. The full status definition distinguishes both cases (`_inference_status.py:1642–1654`). The classified result instead takes the unconditional `shown_reason` at 1669–1673 through `_support.py:3486–3502`. The observed prefix matches that string. `_arm_leverage.py:325–360` then appends line 63’s “The arm count is not available for this estimator.” The experimental row exports `self.support.reason` (`inference/influence.py:2719–2722`). The appended sentence is a source deduction. It leaves the initial assertion intact.
3. The generic `plain_reason` also claims widening (`_inference_status.py:1636–1641`). This is a related wording risk. No summary rendering or numerical widening was observed.

## Independence and impact

[EFA-007](../../external-follow-up-audit-findings.md#efa-007-capabilities-promises-support-for-a-riesz-ate-that-reports-experimental) compares guide predictions with an ATE label and row. Editing the guides leaves this result unchanged. [X151-F5](../../library-audit-2026-12-06/findings/X151-F5.md) addresses interval coverage under concentrated weights. [X155-F4](../../library-audit-2026-12-06/findings/X155-F4.md) addresses settings that shared a support key. Even perfect key discrimination leaves the same status text on this default fit.

A reader could diagnose poor overlap from an unavailable measurement. That factual inconsistency warrants S3. There is no demonstrated error in the label, estimate or variance. Select the explanation by count availability, preserving measured shortfalls and independent option mismatches. Check the frame and summary against both branches.
