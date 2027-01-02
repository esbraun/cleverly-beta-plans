# X138 timing gate

**Open question.** Do the frozen prices still apply after X373 changed the work inside the timer? Step 0 stops here under the build brief.

The default learners and their fitting algorithms are unchanged. The timer in `probes/p02c_calibrate.py:783–787` starts inside the outer thread limit and encloses `fit_learner`. That call enters a second limit at `src/cleverly/learners/_fitting.py:826`. Cross-fitting is outside this measurement.

At 45645f68, `_threads.py:347,369` called `controller.limit` on entry and again on exit. Both calls took a snapshot. X373 (18d0c8cbc) replaced the second snapshot with direct restoration. At BASE, `_threads.py:380,446` reads each pool on entry and restores it without rereading it on exit.

The isolated nested block in `evidence/costs/check_threads.py` reproduced this with threadpoolctl 3.8.0 and no torch. Each of two OpenBLAS pools and one OpenMP pool went from two reads to one. Write counts stayed the same. The check establishes a change in timed overhead. It does not measure its size or establish that a price would fail.

No library changes, study draws or later steps.
