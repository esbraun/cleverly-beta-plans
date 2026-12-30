# X390: the levels inside a stored restricted difference

Opened on 2026-12-30 from the [second review of batches E and N](../X389/batch-e-n-review.md), finding 5. X363 (batch N, #1367) made each level that a contrast stores carry the support record of that level. A restricted-mean difference that holds one risk of each regimen is built later, from the report, so inside a retained draw its two risks keep the report's record.

**What is wrong.** On a survival fit with `restricted_horizons=` whose first risk has few effective rows, the copy inside `result.repeats[0]` differs from the draw's own risk. A replay at another truncation bound then writes the few-rows reason twice, keeps it at a bound where the count is enough, and misses the truncation reason. No estimate, interval or displayed label is wrong.

**The work.** Give each copy the record of its own level in the draw, and record what a replay must restore. Read the truncation reason by the row of the copy. Test the fit, the retained draws and two bounds on both sides of the floor, with one and two repeats and after save and load.

**Not in this change.** The reason of such a contrast in the main result says "No registered study covers this configuration" twice, because the reasons of its two inputs are joined (finding 6). It is a repetition in the text, with the right label.
