# X373: the thread limit misses native libraries that load late

Opened on 2026-12-28 from the build of X346.

**What is wrong.** `tests/unit/test_threads_per_fit.py` fails when an earlier test in the same worker loads torch after the thread controller was built, as `test_dose_response_study.py` does. This happens only where torch is installed, so the ordinary CI jobs do not show it.

**The work.** Reproduce it with torch installed, by running the two modules in that order in one process. Then have the test build its own controller after the imports it depends on, or have the library's controller see libraries that load later, whichever the library's own behavior needs. Check first whether a user's fit has the same gap: if torch loads after the controller, the thread limit may not reach it. If so, the fix belongs in `src/`, and the rank goes up.

**What is confirmed (2026-12-28, on `ecfaa552`, torch 2.16.0+cpu).** A user's fit has the same gap. With the controller built before torch was imported, a TMLE outcome learner under `threads_per_fit=2` saw 4 torch threads. After `refresh_thread_pools` it saw 2, and leaving the fit restored 4. The built-in torch wrapper is not affected, because it sets its own count. The ordered test run did not fail there: the limit had reached one of the two OpenMP pools, and `_openmp` reads only the first, so the test can hide the gap.

**What the plan must settle.**

- How `_controller` in `learners/_threads.py` notices a late import of torch without importing it, and when it may rebuild. It must not rebuild during active blocks.
- The race the review found. `_controller()` returns before `_acquire()` takes `_STATE_LOCK`, so one thread can set the root snapshot from the old controller after another has rebuilt it. A pool found later would then be limited and never restored. Choosing the controller and setting the root must be one atomic step under the existing lock order.
- The proof. Compare the stale, corrected and explicitly refreshed runs. Equality of the last two alone does not show that old results are unchanged. Use a learner whose predictions depend on the thread count, two controllers with different pools, and every relevant pool in place of the first.
