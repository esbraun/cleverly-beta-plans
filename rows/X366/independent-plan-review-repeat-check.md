# X366: answers to the second review of the plan

By the plan's session, 2026-12-30. The [report](independent-plan-review-repeat.md) read plan rev 2 (`87011f67`). It finds both blockers of the first round closed. Its scripts were run again on Linux, on `3447345d` and on the trial patch of rev 2, and their numbers came out the same. `extra.py`, `proj.py` and `trace.py` were not run on their own.

**The answer to the verdict.** Every finding is confirmed. None is disputed or downgraded. Rev 3 takes the blocker's piece out, so the plan has nothing left that the review asks to hold.

| finding | verdict | answer in rev 3 |
| --- | --- | --- |
| Blocker: R7 gives back an interval that can be far too narrow | confirmed (`sim.py`, `guard.py`): 116 of 160 and 79 of 100 covered | R7 is removed. The interval stays withheld, as on main: `sim.py` on the new trial withholds all 380. The question has its own row, [X397](../X397/scope.md) |
| Major: R6 refuses more finite results than section 1 says | confirmed (`routes.py`, `counts.py`): 1.028161 and 1.065877 on main, `DataError` on the trial | the check stays. Section 1 and T2 say "any arm in any stratum", with the numbers |
| Major: mixed failures, and the other causes stay unnamed | confirmed (`cause.py`, `mixed.py`): 12 empty folds and 18 other failures, only the 12 named | the warning and the reason give both counts, section 2.5 states the rule, and T3 tests it. The type of the first other error is not kept: no failed replicate records one today, and the count already tells a user that weights are not the whole cause |
| Minor: R3 misstates a share that rounds to 1 | confirmed (`paired.py`) | "a share of its weight that is 0 or too small to tell from 0" |
| Minor: two checks of T3 can pass with part of the repair removed | confirmed (`remove.py`) | T3 asks for 28 draws, checks the rescued one directly, and checks a contrast after save and load |
| Limit: study neutrality not certified | taken | section 5: the rules act only on weight 0, and the builder checks the smallest weight of every weighted design |
