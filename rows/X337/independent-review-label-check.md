# X337 check of the independent review of the label change

| Finding | Reported severity | Checked severity | State at c4a21b71 |
| --- | --- | --- | --- |
| 1. A replay gives a clean arm the warning of its contrast | major | minor | real at e2168c34, fixed |
| 2. Parts of the rule are not held by a test | major | major | real at e2168c34, fixed for the parts that decide a label; the optional patch adds three more |
| 3. The reason names neither the solve nor its count | minor | minor | real, not fixed, does not block |

## Finding 1

The finding is real. At e2168c34 I replayed the isotonic example with five events at visit 2 in one arm. The clean arm read `supported` as an estimate and `experimental`, with the few-events reason, inside the contrast. The same happened with the sparse arm swapped, and with two causes and five folds.

At c4a21b71 each component in these replays has the label it has in the fit.

I rate it minor for three reasons. The error only withheld `supported`, and never granted it. The top-level labels were right. The replay is internal: the truncation curve that it feeds reports no support label.

## Finding 2

The finding is real and major, because losing the projection step lets an estimate that rests on five events read `supported`. I switched off one part of the rule at a time and ran the label tests.

| Part switched off | Tests at e2168c34 | Tests at c4a21b71 |
| --- | --- | --- |
| Projection step in the fit | pass | fail |
| Projection step in the replay | pass | fail |
| The replay adds a label | pass | fail |
| Own label for each component of a replay | part absent | fail |
| Every draw of a repeated fit | pass | fail |
| The reference arm of a contrast | pass | fail |
| Caution for a solve that no estimate is known to read | fail | fail |
| Labels of the fitted components | fail | fail |
| Exempting every estimate by mistake | fail | fail |
| Labels of the members of a band | pass | pass, but an older band test outside this class fails |
| Labels of the bootstrap intervals | pass | pass |
| Replicate-weight stamp | pass | pass |
| All risks of a restricted mean in the replay | pass | pass |
| One label for a working model, in the fit and in the replay | part absent | pass |

"Fail" is the wanted result: the tests see the fault. The last four parts cannot give a wrong `supported`. Losing the bootstrap or replicate part only withholds it. A restricted mean is always experimental, because no row licenses one. The working-model part changes no label on a covered fit, as explained below.

Ratios, derived estimates and saved results have no test of this label at c4a21b71. They behaved correctly in my runs. The attached patch adds tests for restricted means, bootstrap intervals, both bands and a saved result.

## Finding 3

The finding is real and unchanged. Two estimates with 3 and 2 events get the same sentence, and the numbers that follow (about 10 and about 9) belong to a different check on the weights. In an isotonic fit the reason at visit 1 does not say that visit 2 caused it.

Minor is right. The sentence is true, and the score table of the result lists regimen, cause, horizon, visit and effective events for each solve. Naming the solve in the reason is a good follow-up and need not delay the merge.

## The two new behaviours

**Each component of a replayed contrast takes its own label.** This is right. I replayed seven configurations at five bounds, 420 replays, and three of them again with more samples, 900 replays. In the second set, ten replays had a new sparse solve that the fit did not have. Every estimate and component that rests on such a solve was labelled.

**One label for all coefficients of a working model with several causes.** This is safe, but it is not needed because of a shared projection.

- In the hazard walk the causes share one solve, so the label per cause and the label per model are the same.
- In the backward recursion each cause has its own projection and its own solves. In my example one cause had no sparse solve and the other had three. One label would hold back the clean cause there.
- No support row covers a backward working model with several causes, so those coefficients read `experimental` already. The only covered working model with several causes is the hazard walk. No reported label changes today.

The sentence in the code that every coefficient reads every fit is therefore wrong for the backward recursion. The patch corrects it. If a row for that case is ever added, use one label per cause.

## Does any estimate read `supported` on too few events?

I found none. I rebuilt the expected labels from the score table and the estimate names, without the code under test, and compared them with the reported labels.

- **Registered configurations over time:** 374 fits at up to three sample sizes. 107 had a sparse solve, and in 66 of those only some of the estimates rested on one. No label was missing and none was extra. This includes isotonic, per-horizon and one-step hazards, competing causes, folds, weights and working models.
- **Bootstrap:** percentile and BCa intervals follow the label of their estimate. The bootstrap band and the multiplier band read `experimental` and give the reason.
- **Changed bounds:** a fit at a tighter bound, and the replays above, had no fault.
- **Replicate weights:** both types and both variance routes kept the label on the sparse arm and its contrast, and left the other arm free. The learners of these rows failed before they reached a sparse solve, so I set the flag by hand. This tests how the label travels and not the count.
- **Cluster jackknife:** no support row covers it, so every estimate reads `experimental` whatever the events. A sparse solve cannot matter there. I also set this flag by hand.
- **Ratio, contrast, a contrast renamed after a clean estimate, restricted mean, save and load:** the label was kept each time.
- **Repeats:** the configuration I fitted is experimental by itself, so the reported label proves nothing. The new test reads the set of exempt estimates directly and fails when only the first draw is read.

## Numbers

Estimates, variances, standard errors, intervals, bands and event floors are identical to the parent of the label change (8ae8ec3f). I compared 19 fits with 260 estimates, and their replays at two bounds where the fit allows one. The two record files are the same byte for byte.

## An older gap, outside this change

The label for few rows behind an arm reaches an estimate but not the copy of it inside a contrast. That copy can read `supported` while the estimate itself reads `experimental`. The parent commit does the same: 8 of 16 components in an in-sample fit with two causes. The whole-fit label used to hide this in sparse fits, so it shows more often now. It deserves its own row.

## What I ran

- Ten test modules on labels, floors, replays, hazards, replicate weights, bootstrap and jackknife: 670 passed and 1 failed. The failure is a missing committed study file in the lean checkout, not a fault of the change.
- Lint and format checks pass on the changed files. The type check passes on the two changed source files, which is the scope the project checks.
- With the patch, the label module passes (152 tests), and lint, format and types pass.
- I did not run the full suite or any study.

The change may merge from the review's side; the patch is optional and changes one docstring and adds two tests.
