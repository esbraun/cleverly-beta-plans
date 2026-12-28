# X373: the thread-count test depends on test order

Opened on 2026-12-28 from the build of X346.

**What is wrong.** `tests/unit/test_threads_per_fit.py` fails when an earlier test in the same worker loads torch after the thread controller was built, as `test_dose_response_study.py` does. This happens only where torch is installed, so the ordinary CI jobs do not show it. No library result is wrong.

**The work.** Reproduce it with torch installed, by running the two modules in that order in one process. Then have the test build its own controller after the imports it depends on, or have the library's controller see libraries that load later, whichever the library's own behavior needs. Check first whether a user's fit has the same gap: if torch loads after the controller, the thread limit may not reach it. If so, the fix belongs in `src/`, and the rank goes up.
