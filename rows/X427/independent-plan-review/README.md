# Scripts of the plan review

Run with one thread and `PYTHONPATH=<tmle>/src:<tmle>`. `prototype.patch` is the plan's rule written into main `f53face3`, with the fix of M1. Apply it to a scratch checkout to see the repaired numbers.

| script | question |
| --- | --- |
| `derivative.py` | Which label does a direct retarget of a derivative C-TMLE carry, with and without its partner? |
| `inputs.py` | Does the corrected retarget equal the fit on inputs the plan does not name? Two lines report only refused fits: three folds with strata, and `DRTMLE` without its reduced learner |
