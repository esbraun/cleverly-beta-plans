# X392: a stored restricted difference can replace a restricted mean of the same name

Opened on 2026-12-30 from the [independent review of X389 and X390](../X389/independent-change-review.md), blocker 2. Reproduced at cleverly-tmle `df3c1b3d` with its script [`collision.py`](../X389/evidence-review/change/collision.py). The defect is older than that change.

**What is wrong.** With `restricted_horizons=`, the fit stores the restricted mean of each regimen as `rmst_regimen[<label> @ t=2]`, and the difference of two regimens as `rmst_regimen[<label> vs <reference> @ t=2]`. A third regimen that the user names `always vs never` has the same name as the difference of `always` and `never`. The later entry replaces the earlier one without a word: `result.rmst("always vs never", 2)` gives 1.859, and `result.estimates` under that name holds 0.058, the difference. The restricted mean time lost has the same clash. The place is `_restricted_weights` and `_with_restricted` in `longitudinal/estimator.py`.

**The work.** Refuse the clash before any model is fitted, in the preview and in the fit, and name both regimens. Check what `RegimeMean` through `CausalStudy` reports for such a label. Look for the same clash wherever a name joins two labels with ` vs `, and in the exact-time survival fit. No fit with distinct names may change.
