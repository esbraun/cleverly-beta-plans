# X369 check of the closing read of plan rev 3

Read: [independent-plan-read-rev3.md](independent-plan-read-rev3.md): 1 blocker, 1 major, 3 minors. Its scripts for the split, the choice, the masses, the fits, the note and the mixed fits were run again on cleverly-tmle `3e2fe8ff` and on a copy with both patches. All numbers agree up to rounding. Not run again: `rare.py`, `stress.py`, `cap.py`, `cells.py`, `tables.py`. All five findings stand.

| finding | verdict | change in rev 4 |
| --- | --- | --- |
| Blocker: folds chosen from the data | confirmed: variance ratio 1.35, and 1.00 with an independent split. Reached only through `refit(frozen_folds=...)` | condition (a) asks for a split independent of every measurement |
| Major: a choice on a covariate alone can lose coverage | confirmed: .928 to .873 at 100 clusters, .911 to .868 at 300 | the favourable claim is limited to a choice independent of the errors. The case has its place in sections 1, 2a.3 and 7 |
| Minor: the shortcut on the weights | confirmed | (b) asks for a variance that does not vanish and for moments of the training scores |
| Minor: where the sentence on ties appears | confirmed | the text speaks of the fit, and T8 tests the fixed plan and the public refit |
| Minor: the cost of the convergence rule | confirmed: 16 of 26 fixed-arm intervals lost in a hard design | the cost is stated, and the warning advises to fit the plan alone |

## How far the major goes

[modifier.py](probes/modifier.py) is new. The loss belongs to a rule that **switches the whole group** between two policies that are about equally good. It is gone from about three standard errors. A rule that treats each row above a cut on the same effect modifier loses nothing (.950 and .956 at 100 clusters), and there today's jackknife is the one that is too narrow when the cut is a high quantile (.934 at 100 clusters, .928 at 300).

**In the library's own examples.** No example, guide or study uses a fitted policy with the jackknife, and none cuts on an effect modifier. Three texts describe a step that picks one of a few policies, which is the kind that can lose coverage: the user guide on longitudinal plans, the guide on policies ("the shift that looks best") and the docstring of `FittedPolicy`. The last two return doses, where the jackknife does not run. The two registered studies solve for a shift, which moves smoothly. How often users do it is not known.

## The choice

Eric chose the first option on 2026-12-30.

| option | for | against |
| --- | --- | --- |
| **Hold the policies and warn (recommended)** | right away from a tie, for smooth cuts and for choices independent of the errors. Better than the default at few clusters | near a tie of a switch, coverage falls from about .93 to .96 today to about .87 to .94 |
| withhold the jackknife interval for a fitted policy | no jackknife number is shown that can fall short | takes a right interval from everyone else. The status sends the user to the default interval, which is as short at a tie (.877 against .893 in `LTMLE` fits) |
| leave main as it is | widest at a tie, .91 to .98 | standard errors on average up to 5 times too large at a switch and worse with more clusters, and too narrow for some smooth cuts. No theory |
