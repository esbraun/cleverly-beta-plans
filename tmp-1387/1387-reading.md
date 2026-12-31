# PR 1387, short independent reading of bb8265cc..8011fe7c (2026-12-31)

**Do not merge yet.** 0 blockers, 2 major, 1 minor. All four original cases passed at `8011fe7c`.
File: tests/unit/test_continuous_survival_blocks.py ("test lines"); engine.py and _chunked.py are under src/cleverly/survival/.

1. **Major: the locked tests can repair a broken engine lock.** Test lines 783-784, 818-819: both arms overwrite the binding imported at engine.py:64-65, and the watcher goes straight to `_chunked` (766-772). Replacing only the engine binding with `nullcontext()` left all four green. The parent patched only the unlocked arms. Fix: assert identity with the walk lock before patching, and wrap the original engine object.
2. **Major: contention can come before an unprotected fit.** Test lines 744-752, 767-769: contention or overlap opens one event for the whole run. With `fit_job(k)` (engine.py:2049-2050) moved outside the lock and 350 ms of work left inside, one waiter signalled before fitting and the unlocked fits ran far enough apart: both locked tests and both controls passed. A separate censoring lock escaped too. The bitwise checks (788-791, 823-826) cannot show ownership. Fix: track the watcher's acquisition depth per thread and check it inside every locked user fit. Keep the overlap control.
3. **Minor: the wait limits each entry, not the run.** Test lines 727-729, 751 promise more. Document the scheduling requirement, report which job timed out; a shared deadline would bound repeated waits.

N nuisance, T treatment, L locked, U unlocked control:

| variation | N L | N U | T L | T U |
|---|---|---|---|---|
| original, also on one CPU with three or two workers | pass | pass | pass | pass |
| engine binding alone inert | pass | pass | pass | pass |
| engine lock skipped, shared lock inert, or a lock per fitted clone | fail | pass | fail | pass |
| released just before the fit | fail | pass | fail | pass |
| released after a delayed prelude | pass | pass | pass | pass |
| separate late censoring lock | pass | pass | pass | pass |
| independent locks per supplied learner | fail | pass | timeout | timeout |
| one worker, or first peer too late | timeout | timeout | timeout | timeout |

Hang and cleanup: no circular wait in the normal fixtures. Three unsignalled serial entries can cost about 180 s, and the blocking acquire at test line 769 has no timeout if an owner never releases. Exceptions in both learners left the counter at 0, the event set and the lock free. A slow machine: no sustained overload was reproduced; waits were shortened (150 ms to 4 s) for these variations, the full serial N L run failed at 60.02 s as designed.
