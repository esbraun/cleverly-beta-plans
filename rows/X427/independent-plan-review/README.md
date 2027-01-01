# Scripts of the plan review

Run with one thread and `PYTHONPATH=<tmle>/src:<tmle>`. `prototype.patch` is the plan's rule written into main `f53face3`, with the fix of M1. Apply it to a scratch checkout to see the repaired numbers.

| script | question |
| --- | --- |
| `derivative.py` | Which label does a direct retarget of a derivative C-TMLE carry, with and without its partner? |
| `inputs.py` | Does the corrected retarget equal the fit on inputs the plan does not name? Two lines report only refused fits: three folds with strata, and `DRTMLE` without its reduced learner |

Second reading (rev 2): `prototype-rev2.patch` applies to main `ab7b9df6` and holds the amended rules. With it on `PYTHONPATH`, run `failures.py iterative`, `failures.py one_step`, `fresh_fit.py` and `fold_cap.py`. Each takes under a minute.
