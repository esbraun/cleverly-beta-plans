# X406: repair the interval of a fold-targeted arm estimate when folds are thin

Opened on 2026-12-30 from X402, which closed with a documented limit and no change of any interval. Eric has not been asked for this row; its priority is S3.

**What is wrong.** With `targeting_scheme="fold"` each fold fits its own update. The residuals of an arm shrink by about one over its rows in the fold, and folds with few rows of an arm add noise that the influence curve does not carry. Today's leverage factor reads the arm over all folds together. In 14 readings of 12 settings on thin folds, 1,000 fits each at cleverly-tmle `ef521ad4`, 95% intervals cover .70 to .94 ([final-test.txt](final-test.txt)). Pooled targeting, the default, does not have the fault.

**What X402 found.** One factor for each arm, computed from the fold leverages, covered .94 to .98 in the same settings. Theory, routes, code anchors and tests are in X402's plan rev 1, plans commit `7036c31d`, file `plan.md` in that row's folder. The candidate is `G` in [pieces.py](probes/pieces.py). [hard-inputs.txt](hard-inputs.txt) holds skewed and heavy errors, [trial-att.txt](trial-att.txt) today's ATT.

**Why X402 closed.** It wrote its limits before the final draws, and one was missed: mean width 1.031 times today's in a clustered setting that was supposed to be sound, against a limit of 1.03. Its own rule then allowed no change, and the independent review held it to that. The limit had been set without working out what that setting needs. 8,000 further fits put today's variance there at .937 of the simulated one (error .014) and the candidate's at .996 ([missed-limit.txt](missed-limit.txt)).

**Conditions for this row.**

1. The limits come from theory, and are pushed before any draw. For each setting, derive the variance factor that section 2 of X402's plan asks for from the design alone (rows or clusters of each arm in a fold), and set the allowed width from it. A fixed cap on width without that derivation repeats the mistake. State in advance how width is weighed against coverage where the two conflict.
2. The rule, its cutoff of 5 residual degrees of freedom included, is fixed before the draws too.
3. All draws of the test use new seeds. X402 used seeds below 25,000, from 500,000 to 501,000 and from 600,000 to 608,000. Its results may shape the design, and count for nothing in the verdict.
4. The settings are not picked by how X402's candidate did in them. Any setting of X402 that is left out is named with the reason.
5. X402's review stopped at the missed limit. **Nobody has independently checked** its theory, the share `u` for folds without a row of the arm, the base variance and contrasts after the fit, clusters, or the routes. The review of this row's plan has to read all of it.

**Not urgent.** One `supported` row covers a fold-targeted estimate (T04, the difference of two arms, yes/no outcome, fold evaluation). Its supported fits covered .934 to .953.
