# X374: report the solved iterate of a bounded walk under `iterate="best"`

Opened on 2026-12-28 from the review of the merge of main into X337. The fault is on main (`ad1a0f39`) and does not come from X337.

**What is wrong.** With columns that the user codes (`msm=`, `effect_modification=`), a bounded walk (`step_bound=`) stops when one test holds and ranks its iterates by another quantity. The default test reads the statistic from the Gram matrix. The ranking of `iterate="best"` reads the norm from the information matrix. So the walk can stop because it has solved the equation, and then report an earlier iterate that has not.

**Where.** `_solve_fluctuation_bounded` in `src/cleverly/fluctuation/iterative.py`: `judged()` against the `best.offer` call.

**How to see it.** [best_iterate.py](evidence/best_iterate.py), an array example with 400 rows, three cells and `step_bound=0.5`. `ad1a0f39` and X337's branch give the same numbers:

| rule | `iterate` | converged | reported iterate | failure | rule ratio |
| --- | --- | --- | --- | --- | --- |
| relative | last | yes | 22 of 22 | none | |
| relative | best | no | 21 of 22 | `max_iter_reached`, with `max_iter=500` | |
| `scaled_var` | last | yes | 4 of 4 | none | 0.50 |
| `scaled_var` | best | no | 3 of 4 | `max_iter_reached` | 1.41 |

**Not settled.** How serious it is. No whole fit that shows it has been looked for, so the row is unranked. Also open: whether the ruled Newton solve, which ranks the same way, does it too. The one-step walk reports its last accepted step and is not affected.

**The work.** Not planned. New rows wait for Eric's decision on the pace of work.
