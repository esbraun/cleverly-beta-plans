Verdict — amend then implement

X323 rev 1 at plans 6fe5dcfb139c562819593ba0da61f9766b526349, read on main
2859f0786503. Library 8eb4dc1501c8, with the X318 delta at 0c2d8b794b66 reviewed separately.

Blocker 0, major 0, minor 1, nit 0.

| Claim checked | Verdict |
| --- | --- |
| Scope and probe | No finding. The fixed fixture distinguishes row and cluster variance, count loss despite equal variance, and BCa acceleration despite equal endpoints. The probe uses fabricated aligned bootstrap records and makes no population claim. |
| Theory and sources | No finding. The equal-share formula follows from cluster.py:393-411. The stated centered example separates the two formulas. The argument check adds no identification, gradient, fitted index, linear remainder or interval. The roadmap and architecture anchors support one implementation and a nonzero witness. |
| Routes and variance sources | No finding. Checked the cited results.py and influence.py ranges. Rule validation dominates the covariance shortcuts and both contrast routes, including linear combinations through smooth. Direct partition and transform checks are needed. Jackknife and both replicate routes still retain curve variance and the count, so none merits an exception. |
| Selection and repeats | No finding. Names select inputs except for the opaque median callback, whose entire mapping is supplied. Check each draw and callback output before transform translation. Scalar covariance bypasses matrix validation. X318's callback arity check must precede the draw loop, as planned. Its indexed structural call forwards codes at structural.py:4767-4772 on the reviewed head. |
| Bootstrap | The selected-input and derived checks cover no-summary, percentile and BCa paths. See F1 for simultaneous errors. Supplying codes leaves the resampling choice at results.py:2048-2051 intact, including row resampling of a clustered fit. |
| Compatibility and tests | No other finding. Checked the cited wrapper and intentional independent calls and the test anchors. The mixed jackknife test and replicate reference need codes to keep testing their original subjects. No relaxation is needed. The planned mutation, later input, unselected entry, singleton, callback, acceleration and exact valid-path checks target distinct failures. |
| Studies and evidence | No finding. The cited development rules favor a fast deterministic witness. A source search for direct helper calls in tests/studies found no gated caller requiring a rerun. No study sizing, comparator, changed gate or recorded-before entry applies. |
| Plots, assessment and nuisances | No finding. Valid records and the result surface stay unchanged, including plot and assessment consumers. No learner ships or is inspected by the guard. LogisticRegression in probe.py supplies fixed fixture fits. No nuisance tracking, certification, learner gate or learner guidance changes. |
| Docs and questions | No finding. Searched docs and tests for X323 and helper references. The inference refusal table and helper docstrings cover this rule. Other mentions concern status, support or method-specific behavior. No open design question. |

1. **F1 (minor) — specify bootstrap error precedence for doubly invalid calls.**
   Sections 1 and 3 preserve specific malformed-input diagnostics. A single entry check
   before all early returns would instead mask mixed intervals and absent BCa derived
   estimates on clustered inputs missing codes. At results.py:2021-2052 the interval
   check follows the no-summary exits and the BCa requirement even follows callback
   execution. Existing tests in test_bootstrap_intervals.py:686-704 exercise those
   errors without this collision. Specify that the guard runs on no-summary exits,
   skipping absent keys, and on the complete path after checking interval consistency
   and the BCa requirement but before invoking the callback. Keep the original ordering
   on supplied-code and independent calls. Pin both clustered collisions with a
   callback that fails if reached. This clarifies malformed arguments only.

## Remediation

| Finding | Decision | Plan sections | Resolution |
| --- | --- | --- | --- |
| F1 | Adopted | 3 and 4 | Guard no-summary exits separately. On complete draws preserve both interval diagnostics before a missing-code error. Pin both collisions and the existing callback order for independent and supplied-code calls. |
