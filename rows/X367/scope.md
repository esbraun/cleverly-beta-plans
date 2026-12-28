# X367: the balance table of a longitudinal fit resolves a fitted policy a second time

Opened on 2026-12-28 from the build of [X362](../X362/build-notes.md).

**What is wrong.** `balance_components` in `src/cleverly/validation/_learner_longitudinal.py` resolves a `FittedPolicy` again from its declaration. For a fitted policy that returns a randomized policy it raises `DataError`. The estimate itself is not affected.

**The work.** Confirm it on main after X362 has merged. Read the policy that the fit has stored for each fold, and do not run the user's fitting step again. Check that other validation tools do not do the same. Test a fitted policy with equal and with different probabilities by fold, at a dose visit and at a categorical visit. Compare the table with one worked out by hand.

**Not settled.** Whether a fitted policy without randomization gets a table for the wrong policy, because the second resolution may see other rows. If so, the rank goes up.
