# X369 check of the read of plan rev 4

Read: [independent-plan-read-rev4.md](independent-plan-read-rev4.md): 2 blockers, 4 majors, 2 minors. It closes the blocker of the read of rev 3. It could not run the library, so what it read in the code was run here, on cleverly-tmle `3e2fe8ff` and on a copy with the trial patches. **All findings stand**, one with a correction.

| finding | verdict | what was seen | change in [plan](plan.md) rev 5 |
| --- | --- | --- | --- |
| Blocker: the proof needs its scale throughout | confirmed by its example, contributions of size J^(-3/2) | the remainder can exceed the whole variance | (b) starts with the scale. The claim is consistency for the variance of the linear part, not for the variance of the estimator |
| Blocker: the sentence on ties breaks `repr` | confirmed: `KeyError` | with the entry it prints | 3.6 lists each place, T8 runs them |
| Major: the weight shortcut | confirmed by its example | a rare huge mass is not in the sample | for fixed masses. Random ones need a bound on the tail |
| Major: a row-wise cut can lose coverage | confirmed: .872, .866 and .869 at 100, 300 and 1,000 clusters | the cut sits on tied values, so a whole group switches | the claim is limited to a covariate with a smooth distribution, and the example is in 2a.3 |
| Major: the sentence reaches fixed plans and misses public refits | confirmed | with [note.patch](probes/note.patch) it follows the plans that each estimate reads | 3.6 and T8. The public refit has it too |
| Major: several splits given to `refit` | confirmed for static plans, corrected for fitted ones | static: the median of three splits, -.05081, with the first split's standard error .12103. Fitted: a `KeyError`, no number | both refused, by the number of splits (3.7, T9) |
| Minor: independence is more than needed | confirmed | | "need not be the variance" |
| Minor: the 16 of 26 | confirmed | | the design and its 35 converged fits are named, with what fitting alone cannot do |

Its remarks on T5 and T7 are in the tests.

**The rule for the interval that Eric chose is the same, and so is every measured coverage of it.** The repairs are conditions, sentences, entries for the display and one missing refusal. The patches change no estimate, standard error or interval of a fit with one split: [draws.py](probes/draws.py) gives the same numbers for static plans before and after, and the default interval of the fitted plan too. By the read's own terms no further read of the plan is needed. The review of the finished change checks these repairs, and it should run T8 and T9, which the read could not.

No blocker is left, so the hold is lifted.
