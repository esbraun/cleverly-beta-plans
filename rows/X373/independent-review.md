# X373: independent review of the finished change

**Verdict: the rule is built right. One major, which I repaired.** 0 blockers, 1 major, 2 minors. No hold.
The merge waits for a second reading of my commit, the two Google checks and CI.

Read: `18d0c8cb` against `f53face3`, and the [build report](build-report.md). My commit: `300ffd98` on
`claude/project-thread-4wigqw` in cleverly-tmle, on top of the build. Linux, 4 cores, Python 3.13, torch 2.16.0+cpu with
MKL, threadpoolctl 3.8.0. Windows and macOS were not tried.

## Checked

| check | result |
| --- | --- |
| The rule against a model of my own (`probes/review/fuzz.py`): three threads, random blocks, any exit order, learners that set torch's count, refreshes. Torch, MKL, local, shared and fresh-thread counts read after every step | 150 trials of 40 steps agree, and 100 more after my repair |
| `real.py`, `wheel.py`, and the earlier reviews' `overlap.py`, `e2e.py`, `lazy.py`, `writer.py` on the real torch, without any stand-in | all give the values of the plan's second reading |
| The builder's seven mutations | each fails its test |
| Six of mine | five fail a test. One did not: dropping torch's check at a nested exit. Minor 1 |
| `test_dose_response_study` then `test_threads_per_fit`; the two torch modules with torch required | 174 and 134 passed |
| `static` tier, in a full checkout | 12,507 passed, including the two cases that lacked a file for the builder |
| Floors, seeds, labels, thresholds | none moved. The edits of shared tests are needed, because the limiter object they spied on is gone |
| Ledger row and study page | true. No rerun, as the plan says |
| Departures: worker in `utils/parallel.py`, docs run offline | accepted |

Not repeated: the builder's byte comparisons (`routes.py`, `matrix.py`). My repair runs only when torch is loaded.

## Major, repaired: a fit on a thread that outlives the script's last line fails

The helper ran in a `ThreadPoolExecutor`. An executor takes no work once the main thread has ended, though Python still waits for
other threads. `probes/review/endscript.py` starts a TMLE on a plain thread, with torch loaded and `threads_per_fit=1`,
and does not join it:

| | main | build | repaired |
| --- | --- | --- | --- |
| fit starts after the main thread ended | .54924 | RuntimeError: cannot schedule new futures after interpreter shutdown | .54924 |
| main thread ends during the fit | .54924 | the same RuntimeError | .54924 |

It happened every time. The repair is a plain thread that answers two calls in `_torch_default`. Its test fails on the build.
The guard `test_keep_learners_sites.py` forbade any plain thread. It now allows exactly one, in that function of that module, and fails
if it moves or a second one appears.

## Minors

1. Repaired. No test failed when a nested exit ignored a count that the learner had set. `test_writer` now covers it.
2. Left as it is. `mypy` 1.19.1 crashes in my environment on `validation/_density_checks.py`, which the change does not
   touch, and crashes on `main` too. The two changed library files pass alone. CI decides.

## Timing

**Without torch.** `wheel.py`, base against the repaired build, three process pairs: median fit 47.62 ms against 47.72 ms, lower end
-2.8%, so it passes here. With the laptop's three runs that makes four passes of the last four. The code path without torch is a few
dictionary lookups and the same native writes: an outer block costs 19.4 µs against 18.4 µs. A true slowdown of 39% cannot come from it, since a fit
opens about 31 blocks and takes 47 ms. I read the cloud's +39.3% as noise of that machine. The quiet Google run settles the gate.

**The loaded outer block.** The builder's 2.13 ms is that machine, not the code. On the machine where I measured .65 ms for
the plan's rule, the build costs .61 to .66 ms, and .55 to .62 ms with the repair. Almost all of it is starting and ending one thread at
entry and one at exit, about .1 ms each for a plain thread and .2 ms for an executor, before torch does anything. It is the price of leaving
torch's process default right.

- With `threads_per_fit`, one outer block per serial estimator call: 47.4 ms against 49.1 ms, lower end -1.1%.
- With `set_thread_limit` or `CLEVERLY_THREAD_LIMIT` alone, one per learner fit and predict: 45.2 ms against 75.9 ms for these very small
  learners. See the next table for larger data.

The default fit by data size (`probes/review/grow_compare.py` with `grow.py`, torch loaded, limit 1 from `set_thread_limit`, 4 cores,
medians in ms, the last two runs). An earlier version of this review said that the cost does not grow with the data. That was
not measured, and it is not quite true:

| rows | main | build | added |
| ---: | ---: | ---: | ---: |
| 300 | 50, 52 | 84, 86 | 34, 34 (about +66%) |
| 3,000 | 179, 182 | 222, 226 | 42, 44 (about +24%) |
| 20,000 | 861, 864 | 926, 967 | 65, 103 (+8% and +12%) |

An earlier run at 20,000 rows gave 123 ms, and another 51 ms. The fit starts 60 helper threads at every size. With the numerical
libraries at one thread from the start, the added time is level (31 ms at 300 rows, 24 ms at 20,000). With four it rises, so
each start seems to cost more while the libraries use all cores. I did not trace that further.

Acceptable: it occurs only with torch loaded and a limit set, it buys right counts, its share falls as the data grow, and
`threads_per_fit` in place of the process default avoids nearly all of it. No change asked. One helper kept for a whole fit would be a
fair later improvement.

## The Google checks, read

[Both pass](evidence/google-checks.md), at `18d0c8cb`. Timing: every lower end is between -1.2% and +0.9%, under the 2% gate. Memory: all 41 tests pass.

With torch loaded, the default fit goes from about 38.8 to 49.8 ms (+28%, the limit set as the process default) and an outer block from about 18.6 to 255 µs. That is the cost
judged above: about 31 outer blocks at .24 ms each explain 7 to 8 ms of the 11. Accepted, for the same reason. These runs are not repeated at `300ffd98`: without torch
the repair does not run, and with torch it starts a cheaper thread (.55 to .62 ms against .61 to .66 ms here).

## The reading of my commit

The outside reading of `300ffd98` found 1 major and 1 minor, and no fault in what the change does. Both are repaired in `9d28c4b1`:

- Major, in the guard test only: it lost the number of threads and missed an aliased import. It now counts each construction, allows
  one, and has a test with seven cases.
- Minor: an interrupt during the helper's start could leave one thread. The cleanup is registered first. A probe leaves 1 thread before, 0 after.

Before the merge: the reading of `9d28c4b1`, and green CI.
