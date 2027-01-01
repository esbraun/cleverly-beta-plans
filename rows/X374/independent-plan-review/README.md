# Scripts of the plan review

Run with one thread and `PYTHONPATH=<tmle>/src:<tmle>:<this row>/probes`. To see the repair, point the first entry at a copy of `src` with the edit of plan §2.

| script | question | time |
| --- | --- | --- |
| `arrays.py free 60`, `raw 60`, `newton 60` | How often does `best` drop an iterate that passed, on the three kinds of walk? | under 2 min each |
| `roots.py` | Is the passing iterate nearer the solved fit than the one reported today? | 1 min |
| `longi.py` | Does `LTMLE(msm=)` show the fault? | 1 min |
| `em.py` | `effect_modification=`, difference and log ratio | 1 min |
| `separated.py 1e-3` | A walk that meets the test at the boundary, without a finite root | seconds |
