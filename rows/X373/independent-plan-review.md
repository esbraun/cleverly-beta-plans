# X373: independent review of plan rev 1

**Verdict: amend, then a second reading, then implement.** 3 blockers, 2 majors, 3 minors. The
amendment changes the rule for torch, so [guide/early-challenge.md](../../guide/early-challenge.md)
asks for one more round, on the amendment only. The amended rule can be shorter than this one.

Read: plan rev 1 on plans main `ac69fc7e`, code at `810f4aeb`. Machine: Linux x86-64, 4 cores, Python 3.13,
torch 2.16.0+cpu, threadpoolctl 3.8.0, scikit-learn 1.9.1. Windows and macOS were not tried.
Scripts: [probes/review](probes/review), run with `PYTHONPATH=<tmle>/src:<tmle>`. Those that take a
folder argument get `rows/X373/probes`.

## What torch really does

The plan had no torch to look at. It assumes that torch's setter has one scope, local or shared, and
that torch's count is the OpenMP count. Neither holds. `state.py`, `fresh.py` and `mkl.py` show that
`torch.set_num_threads(n)` writes three things:

1. the OpenMP count of the calling thread, which threadpoolctl also sees;
2. the count of MKL, which is built into torch. Here it is per thread too. **threadpoolctl cannot see it.**
   Until somebody calls the setter, MKL follows OpenMP. After that it no longer does;
3. a default for the process. A thread takes it, over its present OpenMP count, at its **first** torch call.

`torch.get_num_threads()` returns only the first. A fresh thread that reads it also triggers the third.

## Section 4 on the real torch

| run | result |
| --- | --- |
| `real.py` on the base | fails as the plan expects: the late pool stays at 4 under a limit of 1; estimate .40834 before a refresh, .46498 after |
| `real.py` with the plan's controller (`realplan.py`) | passes, although blockers 1 to 3 are present (major 1) |
| the other eight probes run (`repro`, `share`, `oracle`, `attack`, `fit_overlap`, `race`, `scope_check`, `native`) | all pass; the figures of `oracle` and `fit_overlap` equal the plan's |
| `test_dose_response_study.py` then `test_threads_per_fit.py`, base | 167 passed. The ordered run hides the gap, as the scope says |
| `test_thread_limit.py`, `test_recorded_before.py`, base | 632 passed |
| the two torch modules with `CLEVERLY_REQUIRE_TORCH=1`, base | 133 passed |

`timing`, `studies` and `replay` were not rerun.

## Claims checked

| claim | verdict |
| --- | --- |
| a completed late import of torch is missed today, and a rebuild while idle finds its OpenMP pool | holds on the real build |
| choosing the controller and saving the root must be one step under both locks | holds, `race.py` and `attack.py` |
| one root per thread for OpenMP and one per process for pthreads OpenBLAS restores every count in any exit order | holds. I derived the same rule before reading section 2, and the measured scopes here agree |
| no estimand, influence curve, interval or label changes | holds. Only the learner's thread count moves |
| routes of section 2a | complete against a search for `thread_limit(`, `carried_threads`, both decorators and `fit_threads(torch)`. `fit_threads` in `_cost_check.py:183` is another function |
| no study reruns; `deep-ltmle-stack` stands | holds. It is the only registered study with torch, its harness limit is 1, nothing in `tests/` or `src/` outside `fit_threads` calls torch's setter, and in that state MKL follows OpenMP |
| "If no torch setter changed the count in this group, do no torch restoration", and the skip at an equal count (rule 10) | wrong, blocker 1 |
| a setter is local or shared, and an observer thread can tell which (rules 6, 7, 10) | wrong for torch, blocker 3 |
| "every departing thread gets its own local counts and the last exit restores the shared counts" | false for torch, blocker 3 |

## Findings

### Blocker 1. The built-in torch learner loses its limit

Rule 10 opens the native block first and then skips torch's setter, because the count already equals the
target. If the user has called `torch.set_num_threads`, MKL keeps the user's count. `mkl.py`, limit 1 after
`torch.set_num_threads(4)`:

| | torch reports | MKL | cores used by a matrix product |
| --- | ---: | ---: | ---: |
| main (`fit_threads` always sets) | 1 | 1 | 1.03 |
| plan (setter skipped) | 1 | **4** | **4.03** |

It breaks the promise of `learners/torch/_core.py:17-23`, that the same data, seed and count give
bitwise-equal fits. `builtin.py` trains one small network at limit 1 and compares it with a run on one
thread: main is equal bit for bit, the plan differs by up to 4e-7. This happens at every built-in fit
under a limit once the user has set torch's count. So the plan makes a case worse that is right today.

A user's own torch learner has the same gap on main, and neither the plan nor `refresh_thread_pools` closes it.
In `e2e.py` a learner that reads MKL's count gives .40834 [-1.269, 2.090] at limit 1. The right value is .46498 [-.072, .972].

**Smallest fix tried:** always call torch's setter on entry to an outermost block.

### Blocker 2. On a new thread, torch's first call removes the limit

A limited block opens on a worker thread and sets OpenMP to 1. The learner then makes that thread's first
torch call, and torch puts the process default back. `fresh.py`: OpenMP 1 before the call, 4 after it.

`e2e.py`, a five-fold TMLE at `threads_per_fit=1` after `torch.set_num_threads(4)`, `n_jobs=2` on joblib
threads. The controller already knows torch's pool in every arm:

| arm | estimate, seed 0 | counts seen | seeds that miss the right value |
| --- | --- | --- | ---: |
| right value (count 1) | .46498 [-.072, .972] | 1 | |
| main after an explicit refresh | **-.07102 [-1.285, 1.110]** | 1 and 4 | 5 of 5 |
| plan | **-.07102 [-1.285, 1.110]** | 1 and 4 | 5 of 5 |
| fix below | .46498 [-.072, .972] | 1 | 0 of 5 |

This is the plan's own stop rule: "If refresh itself cannot control that backend, record it separately and
return for scope review." My reading of the scope: it belongs in this row. It is the same promise, the same
learner and the same few lines, and the fix below covers it. Without a call of torch's setter in the process the limit
held on a new thread. Today a built-in fit makes that call, so it can also set up this fault.

**Smallest fix tried:** make the thread's first torch call (`get_num_threads`) before the limit is applied.
Rule 3 forbids a call of any torch method. That ban has to go. Never importing torch is right and stays.

### Blocker 3. Overlapping built-in fits leave torch at the wrong count for good

The adapter sorts torch's setter into local or shared. It is local for the caller and also shared through the
default. A second thread that first meets torch inside another thread's block saves that block's limit as its own original count.
`overlap.py`: torch at 4, limits 2 and 3 on two threads, the first exits first. Pairs are (torch, MKL).

| after both exits | main | plan | fix below |
| --- | --- | --- | --- |
| first worker | (3, 2) | (4, 4) | (4, 4) |
| second worker | (4, 4) | **(4, 2)** | (4, 4) |
| a thread started later | (4, 4) | **(2, 2)** | (4, 4) |
| then one serial fit at 1, main thread | **(4, 1)** | (4, 4) | (4, 4) |
| and a thread started after it | **(1, 1)** | (2, 2) | (4, 4) |

The last two rows show a fault of main that needs no overlap: one built-in fit under `threads_per_fit=1`
leaves the user's own matrix products on one core for the rest of the process. `fit_threads` reads its "original" count
inside the native block, so it saves the limit. The row should name and test it.

The observer of rule 7 cannot repair this. Its answer, "local", is right for the count it can read.

### The amended rule, tried

`probes/review/fix.py`, about 40 lines on top of the plan's prototype, closes all three:

- When a completed torch is in `sys.modules`, **every** limited block handles it, not only `fit_threads`.
- Entry: read torch's count on this thread first, then snapshot and apply the native pools as in the plan, then call torch's
  setter with the limit.
- After each call of the setter, a short-lived helper thread sets torch's process default back to the user's value,
  which a helper read before the first block. Setting a count on the helper changes no other thread. So no limit is
  ever visible to another thread, torch is purely per thread, and the overlap problem is gone.
- Exit: the thread's previous limit or its own original count goes back through the same two steps, and
  the native pools after it.
- A nested block at the same count writes nothing.

`fit_threads` then needs no stack, counter, lock or scope of its own. It becomes `thread_limit()` with no argument.
The observer of rule 7 loses its main user (minor 1).

Limits of what I tried. The setter makes MKL's count explicit, and torch offers no way to undo that; the count is the user's
again, but MKL no longer follows a later OpenMP change made outside the package. `fit_threads` does this today.
There is a moment between the setter and the helper in which another thread's first torch call can take the
limit; say so, or find a closed form. Errors in the setter or the helper, forks, Windows and macOS were not tried.
An outermost block costs about .40 ms against .018 ms, a nested one .025 ms, and only with torch loaded. With `threads_per_fit` that is one outermost
block per estimator call. With `set_thread_limit` it is one per learner fit and predict, about 12 ms for the 31 blocks the plan counts,
so measure it, and join the helper calls of one transition into one.

### Major 1. The planned checks cannot see any of this

`real.py` passes with the plan's controller installed. It reads torch's reported count and the pools threadpoolctl
lists, on the main thread, and MKL and new threads are in neither. The stubs of section 4 are "local" or
"shared", which torch is not. Section 4 needs, in the torch tier:

- MKL's count, from `torch.__config__.parallel_info()`, next to torch's own, inside and after a block, after an
  explicit `torch.set_num_threads`. Skip with a reason on a build without MKL;
- a five-fold fit with `n_jobs=2` on threads, compared with the forced-count oracle (`e2e.py`);
- the count on a thread **started after** the blocks end, serial and overlapping (`overlap.py`);
- the bitwise check of `builtin.py`;
- for the ordinary jobs, a stub with a count per thread, a second hidden count and a process default taken
  at the first call. Each of the three repairs, removed alone, must fail a test.

### Major 2. A learner that imports torch in its own `fit` gets no limit in the whole first call

This is the most natural late import. Rule 4 holds the pools fixed until the process is idle, and the estimator's block is
open for the entire call. `lazy.py`, the same call twice in one process at `threads_per_fit=1`:

| | first call: counts by fold | estimate | second call | estimate |
| --- | --- | ---: | --- | ---: |
| main | 4 4 4 4 4 | .40834 | 4 4 4 4 4 | .40834 |
| plan | 4 4 4 4 4 | .40834 | 1 1 1 1 1 | .46498 |
| fix above | 4 1 1 1 1 | .49883 | 1 1 1 1 1 | .46498 |

So the plan makes two identical calls disagree, without a word to the user. The torch handle of the amended rule can
join at the next nested block, because its root is saved per thread and does not depend on the pinned
native pools. The built-in learner needs this too: it imports torch inside `fit`. The block in which the import happens
cannot be repaired. State that in `run-time-and-memory.md` with the remedy, which is to import torch before the first
fit, and test both parts. The plan's reason, a consistent snapshot, holds for the other native pools and stays.

### Minors

1. **The observer thread.** With torch handled as above, rule 7 serves only providers nobody here has measured. The
   simpler form is a fixed table (the plan's rule 6) with "shared" for anything unknown, which is what main does with every pool.
   Drop rule 7, its RuntimeError and its tests unless a real library needs them.
2. **The timing gate** of section 4 blocks any slowdown whose 95% bound is above zero, however small. The repair does cost
   something when torch is loaded. Set a size, for example 2% of the median five-fold fit without torch, and report the
   figure with torch.
3. **Docs.** `_core.py:17-23` calls torch's count process-wide, and the module docstring of `_threads.py` lists what a limit
   reaches. Both need the three facts above.

## Studies, plots, open questions

- Studies: no finding. No rerun, and the ledger row for `deep-ltmle-stack` is enough. Its text should also say that the
  library no longer leaves MKL at the limit after a fit, which changes run time only.
- Plots and assessment: no finding. Nothing is added.
- Other late backends: agreed, torch only. Rebuild inside a fit: agreed for the native pools, not for
  torch (major 2). Ship without the real torch: agreed, no.
- Nothing here takes an interval or a supported label from a user, so no decision of Eric is needed.
