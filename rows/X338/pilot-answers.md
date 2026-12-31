# X338: answers to the reading of the pilot

Answers to [pilot-reading.md](pilot-reading.md). All five findings stand. The code is cleverly-tmle 11bdbb20, with 7d548cbf as its parent. It changes only the study's second calculation and its tests, so no gate, law, size, seed or library line moves.

| Finding | Answer |
| --- | --- |
| Blocker: the run's limits | The [brief](run-brief.md) and section 5 of the [plan](plan.md) now state one set: 20 CPU-hours a shard, 160 in all, 7 hours, 12 GB, and a stop at the first failed draw. [run_shard.py](run_shard.py) enforces it every 20 seconds and keeps the hours over restarts. It also sets all five thread variables. The brief asks for a branch with an upstream, and it separates a recorded failed fit from a failed comparison |
| Major 1: a cleared loading is subtracted | `_verify` now subtracts the loading before rounding. The tolerances are unchanged. `_check` also compares both decisions, a ratio under .95 and a reach of at least .65 |
| Major 2: the prefix map | `_verify_blip` builds the map by itself from the inverse Gram matrix and clears an entry by its size times the range of its moment. The plan's section 2 says the same |
| Minor 1: Mix | The [result](pilot-result.md) states the claim of .90 beside .914, and the loss of 4.3 points |
| Minor 2: .9993 | The result names the check that the number leaves out |
| Condition on the amended rule | Section 5 keeps the judgement on the number of shown draws of a control that miss |

## Checks

- Four new cases put a loading or a map entry between 1e-10 and 9e-10 of the largest (C7, C8, I8). All four pass, and all four fail with the second calculation of 7d548cbf, by 1.1e-10 to 5.0e-9.
- Two new cases place a ratio or a reach within 1e-12 of its cut, on the wrong side. Without the new comparison both pass unseen.
- The first 50 pilot pairs of each of the 20 streams run without a failure, and every value equals the pilot's.
- The design tests of the study, the static tier (12,367), ruff and mypy pass.
- `run_shard.py` was run on small trials with each limit set low, with a planted failed draw before and during a call, and with a resumed shard. Each stopped with its own code, left no process behind and resumed to a complete shard.
