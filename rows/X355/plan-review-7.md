# X355: seventh plan review, rev 10 only

By a session that did not write the plan. Read: "Policies that share an empty history" (2.2), T12, section 17, and the uncommitted prototype. It judged the derivation and not the study that led to the change.

**Verdict.** The derivation is right and the prototype follows it. No blocker. Rev 10 can be built when finding 1 is settled.

| # | severity | finding | smallest fix |
| --- | --- | --- | --- |
| 1 | major (text) | Rev 10 shows a harmful contrast that rev 9 withholds, once the error is above one standard deviation of the outcome. Section 17 says that such a case ends the change, so read literally its condition is met | restate the condition for errors of at most $\sigma$, limit the claims of section 17 to the laws run, add the case, and say in 2.6 that contrasts are then as exposed as single means. The author should decide this openly |
| 2 | minor | two identical policies leave a shift near $10^{-16}$, and with SE = 0 the status depends on it | set the shift to 0 when it is at most $10^{-12}$ of the sum before the saving |
| 3 | minor | T12 misses a continuous outcome with a range far from 1, a label at the last visit, three means or a `ratio()` with unequal gradients, two causes at one horizon, `SDR` and five folds, and identical policies | add them, with a mutant for each |
| 4 | nit | T12 says the estimate moves when the true value moves. Its bias does. Equality holds only at an error of $\sigma$ and net masses of one sign | reword |
| 5 | nit | "not at a fitted tilt" should be "not where the last visit is a fitted tilt" | reword |

**The case of finding 1.** Two visits, 1,000 units, 300 samples. Nobody untreated at visit 1 is treated at visit 2. The first-visit shares are .5 and .9, and both policies start late with share .03. The risk is .03 to .05.

| true risk in the empty history | $B$ rev 9 | $B$ rev 10 | bias of the contrast, in standard errors | coverage of the contrast | coverage of the first policy's mean, shown by both |
| --- | --- | --- | --- | --- | --- |
| what the model predicts | .73 | .48 | .08 | .927 | .930 |
| .23, about one standard deviation away | .73 | .48 | -.33 | .923 | .903 |
| .60, more than two away | .73 | .48 | -1.14 | .767 | .733 |

`SDR` gives .767 and five folds .777 in the last row.

**Checked and right.** The bound against 20,000 random cases (2 to 5 means). The multiplier is the same for both policies at one unit. Followers that differ, a binding bound, a constant treatment learner, nearly equal shares, and opposite errors in two baseline groups: no further harmful case is newly shown. Units and scale of the predictions, separate horizons, dropped entries of pooled levels.

**Not run.** Competing causes, clusters, ratio trim, fitted policies, `contrast()`.
