# X363: carry the few-rows label into the copy of an estimate inside a contrast

Opened on 2026-12-28 from the check of [X337's label change](../X337/independent-review-label-check.md), last section.

**What is wrong.** In a longitudinal fit, the label for few rows behind an arm is set on the estimate. The contrast also stores a copy of each estimate that it is built from. The copy does not get the label. So the copy can read `supported` while the estimate itself reads `experimental`.

**How to see it.** In an in-sample fit of `G13.in_sample` with two causes, 8 of 16 copies differ from their estimate. The script is [comp_older.py](../X337/evidence-review/label/comp_older.py), with `sweep.py` beside it. The fault is older than X337. A label on the whole fit used to hide it in sparse fits, so it shows more often after X337.

**Not settled.** Whether any public output shows the label of the copy, and so how serious this is. Settle that first, then rank the row. No estimate, interval or label of the contrast itself is known to be wrong.

**The work.** After X337 has merged, set the few-rows label on the copies in the same place that sets it on the estimates, on the fit and on a replay. Add a test that compares every copy with its estimate, and a planted fault that it catches.
