# X437: an arm held only by rows of weight 0 gets an estimate and an interval

Found on 2027-01-02 by the [review of X436's plan](../X436/independent-plan-review.md), at cleverly-tmle `c5e25d03`.

**What happens.** With three or more arms, give weight 0 to every row of one arm, as trimming by weight can do. `TMLE` still reports that arm's mean and its contrasts, with the status `influence_curve` and a narrow interval. No row with weight has the arm, so the value is the outcome model's guess.

**Witness** ([script](evidence/arm_without_weight.py)): 400 rows, arm 2 with a true mean of .95 and weight 0. Over five seeds `ey[2]` lies between .415 and .579 with intervals about .05 wide, in sample and with five folds. `CTMLE` gives the same number, with the status `working_mechanism_plugin`. `LTMLE` refuses with "no unit of positive weight followed regimen '2' through time 2". `AdaptiveIPTW` fails with a bare `ZeroDivisionError`, and a two-arm fit with "arm_fractions must lie in (0, 1)".

**Severity.** S2: a number with a supported interval that never holds the truth, and no warning. The input is uncommon.

**The work.** Refuse the fit before any learner runs, with one message for every point route: name the arm, say that no row with positive weight has it, and say what to do (delete those rows, or give them weight). Do not drop the arm silently, because the user asked for it.

**To settle**

- The same check within a requested stratum, and for an arm whose rows with weight all lack an outcome.
- Whether a training fold without weight on an arm is refused already.
- Dose-response and continuous doses are not affected; X421 and X432 cover them.
