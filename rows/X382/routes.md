# Call audit at fcae02df915bfdb07c1e94d8c87d6d709453331f

Paths relative to src/cleverly/longitudinal. There are 18 calls plus the
definition at sequential.py:5445. Keep that definition unchanged.
"Live" below means only the explicitly opted-in per-regimen route of
[section 2](plan.md#2-the-rule-and-its-basis). All shared sites retain
today's mask on every other route, including every MSM cell, before and
after stitching. Use the same opt-in in planning, refits and saved copies.

| Call | Decision and reason |
|---|---|
| sequential.py:4260 | Change live. Regression target after any scaling, followers intersect training rows (:4205), then positive mass. Propagate into per-arm recursion :4468. Keep pooled MSM preparation via :4606, MSM folds via :6187, IPSI ipsi.py:394, g-computation via baselines.py:138 and Riesz on original masks. Learned rules refuse weights at learned.py:552 before :865. |
| :4904 | Change live. Intercept shortcut and initial equality :4905 read identical positive solve rows. In sample :5884, pooled :6805, fold solve :6880. |
| :5002 | Change live. Same on rescaled target and initial :5004 before root test, forward same scope at :5045. |
| :5148 | Change live. Ruled solve and equality :5149 must agree with default. |
| :5310 | Change live. Whole step on saved positive followers, stitched regression target when present. Keep hazard and IPW dispatch :5303. |
| :5347 | Change live. Same endpoint and rows for boundary detection. Unit counter already filters at :5425. |
| :6288 | Change live. Horizon planning on its own full or training sample. Lower nodes remain upper bounds. Keep separate classifier check :6292. |
| :6357 | Change live. Flag the training complement before slicing. Include the recursive candidate of the joint stack. Keep msm.py:852 and ../riesz/longitudinal.py:664 on old masks. |
| msm.py:718 | Keep. Live stacked cells use all fitted rows and refusal :723, both in sample :831 and pooled :868. |
| joint.py:636 | Change live. Positive training followers for each existing override. Preserve the stack union :736. No MSM here (:949). |
| ipsi.py:442 | Keep. Separate incremental recursion and fold flags. |
| sdr.py:397 | Change live. Same training set as :324, before slice :426 and stitch :846, :896. Opt out before estimator.py:5283 when projecting SDR cells. |
| baselines.py:666 | Keep. IPW cause term, no regression. |
| :667 | Keep. Companion all-cause IPW term. |
| :672 | Keep. Scaled final IPW term. |
| frequency.py:545 | Keep. Already intersects present rows (:508, :534), pass legacy scope to :605. Unweighted single fold only (estimator.py:11608–11673). |
| ../riesz/longitudinal.py:502 | Keep. Separate representer solve and equality (:541), even if :983 reports the TMLE support key. Its recursion is :1248. |
| ../validation/longitudinal.py:1835 | Change live. Saved route and weights, same regression target and mask as :5310. Keep existing omission and fold reporting. |

Estimator.py:8045–8110, :8148–8194 restrict survey refits to eligible TMLE,
one fold and draw, no joint or learned regimen. At :8251–8268 the refit
uses its own weights, fixed split and seed. Empty positive follower sets
fail before the learner. Linearization uses the full fit. Replicates are
separate fits, never training folds.

Preserve sequential.py:3833, :3877 support checks. X345 is on main.
Its :5261 checks original final outcomes on positive scored followers,
including the nonzero clever restriction. Keep that separate at
estimator.py:7167, :7426, :7612. The earlier L31 target is carried at
sequential.py:5244–5258. The study audit uses support plus direct replay
rather than assuming every solve converged.
