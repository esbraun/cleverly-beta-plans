# RM39 plan review, rev 3.1 (RM39a1 check)

Reviewer: rev-3.1 check subagent, 2026-10-08. Scope: section 3 (RM39a1) only, against the
RM39a1 findings of `RM39-plan-review-rev3.md` (B6, B7, M11-M14, n1-n13). Inputs:
`RM39-plan.md` rev 3.1 (section 3, section 10, the decisions), `_rm39_plan_rev3.md` (diff).
Repository: `cleverly-tmle-beta-rrunner` fetched and detached at `origin/main` = `572501b8`.
Nothing in the repository was edited.

## Probes

Each probe ran in one container in `cleverly-drtmle-reference:538a3a2` (R 4.5.2), one at a time,
with `-m 900m` or less, next to the running drtmle study container.

`%LOCALAPPDATA%/Temp/rm39probe/calib_rev31.R` implements `study_fork`, `study_calibrate_group`
and the parent check of `study_fit_group` exactly as section 3.1 states them. Before calibration,
the parent made a 400 MB transient peak (parent `VmHWM` 671 MB).

| calibration group (fresh `mcparallel` fork) | `rss_start` | `VmHWM` at start | `hwm_end` | `peak_growth` | `private_after_gc` | `per_worker` |
| --- | --- | --- | --- | --- | --- | --- |
| 200 MB transient, freed before return | 87 | 87 | 388 | **301** | 71 | **371** |
| no transient | 87 | 87 | 88 | 1 | 71 | 71 |
| 200 MB transient, second fresh fork | 87 | 87 | 388 | 301 | 71 | 371 |

- The rev-3 metric (`private_after_gc` alone) gives 71 MB. The rev-3.1 sum gives 371 MB. So the
  B6 method captures the transient peak, and the delta probe's 286 MB growth reappears here as
  301 MB.
- The fork does not inherit the parent's `VmHWM` (671 MB in the parent, 87 MB at fork start), so
  an earlier parent peak does not inflate `peak_growth`. The parent's `VmHWM` did not move.

| B7 path (fork-in-parent rule) | every fit in a child? |
| --- | --- |
| `mclapply(3 ids, mc.cores = 1, mc.preschedule = FALSE)` | yes |
| `mclapply(2 ids, mc.cores = 1, mc.preschedule = TRUE)` | yes |
| `mclapply(one element, mc.cores = 4)` | yes |
| `study_map` with one chunk (`lapply` over the chunk in the parent) | yes |
| solo second attempt, direct call | yes |
| solo fit that kills its own fork (`tools::pskill(Sys.getpid(), 9)`) | `NULL`, parent alive, warning "1 parallel job did not deliver a result" |
| one-core `mclapply` with a kill in the middle | `a` forked, `NULL`, `b` forked |
| solo fit that calls `stop()` | **a `try-error` value is returned; nothing is raised in the parent** (see n14) |

`order_rev31.R`: `mclapply(X, FUN, mc.cores = ...)` forces `mc.cores` before `FUN` (see M16).

## Resolution of the RM39a1 findings

| finding | rev-3.1 fix | resolved? | note |
| --- | --- | --- | --- |
| B6 | 3.1 `study_calibrate_group`, 3.4.1, 3.4.3, smoke "transient peak" | **yes** | probe above. The method is correct. Where calibration is called from is a new gap (M16) |
| B7 | 3.1 `study_parent_pid`, `study_fork`, parent check; 3.2; 3.5; smoke "every fit forks" | **yes** | probe above: every path forks, a kill gives `NULL`. The error path needs n14 |
| M11 | 3.6.2 declared record without `artifacts`; canonical types; fast tests | **yes** | every `StudyRecord` and `Margins` field type is covered: `str`, `int`, `float`, `bool`, `None`, `Path`, `Mapping`, `tuple`, `frozenset`, dataclass. `main` builds the hashed record at `regenerate.py:333` |
| M12 | 3.2 per-chunk `study_retry`, carried worker count; 3.4.1 first-chunk calibration; smoke | **yes** | the stream's ids must be registered so that `study_collect` knows to assemble only. That is an implementation detail |
| M13 | section 3 scope paragraph; driver fast test | **yes, residual n21** | the host cache key in 3.6.4 applies to every study, and some key fields do not exist for a Python reference |
| M14 | 3.6.1 declared-run cache; 3.6.6 re-invocation with `CLEVERLY_R_WORKER_CAP`; 3.1 `cap`; tests | **yes in design, residuals n15, n16** | the driver has no channel for "the last logged workers" (n15). The cleanup sentence names the volume (n16) |
| n1 | 3.8, 3.10 | yes | `git rev-parse 572501b8:tests/canonical/study_harness.R` = `feb435e9...5715`; `63defdd8` is not an object |
| n2 | 3.12 step 6 after step 5 | yes | |
| n3 | 3.8 calibration groups, nested-fork rule, `env=`, inputs | **yes, residual n17** | `--replicates 2` gives 2 groups for a replicate-grouped runner; steps 0.1 and 0.3 need 3. How "forks internally" is detected is not stated |
| n4 | 3.6.2 `<leaf>.meta.json`, `<leaf>.seeds.csv`, env paths; fast test | yes | |
| n5 | 3.10 smoke tier plus a fast evidence gate | yes | `study_harness.R` and `run_drtmle.R` are `eol=lf` in the index and the work tree, so the gated sha256 is platform-stable |
| n6 | 3.2 refusals on the assembled list | yes | |
| n7 | section 2, 3.1 `g%09d`, `r%09d` | yes | |
| n8 | 3.1 `study_startup` clears and logs `_fatal` | yes | this makes n14 more important: a fatal error must not exit as "rerun resumes" |
| n9 | 3.3 RM19 bullet | **yes, residual n20** | `count_rounds.R:35` appends to `<pid>.csv` and `:50` refuses a duplicate draw, so one fork per fit is compatible. `CLEVERLY_R_NO_RETRY` has no smoke test |
| n10 | 3.6.1 `key12` over every field except the image ID; exit table | yes | |
| n11 | 3.6.4 `O_EXCL` lock, dead-holder rule; 3.6.1 cleanup | **yes, residuals n16, n18** | |
| n12 | 3.1 `study_memory`; smoke "memory: plan" | yes | |
| n13 | 3.5 guard; smoke "no progress" | **yes, residual n14** | |

## New findings (section 3)

No new blocker.

### M16 (major, text fix). Calibration has no shared driver, and the three in-place runners have no calibration entry

- **Location:** 3.1 (only `study_calibrate_group`, which handles one group), 3.3 (call list), 3.4.1.
- **Evidence:**
  - 3.4.1 says "the harness" picks the groups, runs them, writes `calibration.json` and quits. No
    3.1 function does this, so the drift test does not cover it.
  - The 3.3 call list for `run_ctmle3_oat.R`, `run_ctmle.R` and `run_drtmle.R` does not call any
    calibration function. The n9 bullet assumes that `run_drtmle.R` has a calibration mode.
  - The scope paragraph runs calibration for every `Rscript` reference. Without an entry, the
    calibration container of these three runners runs the full study and writes no
    `calibration.json`. That is the M13 failure, now for three R runners. `run_drtmle.R` holds
    the multi-GB frame, so it needs calibration the most.
  - The hook point matters. `mclapply` forces `mc.cores` before `FUN` (probe `order_rev31.R`).
    So a runner's `study_cores(groups)` runs before `study_fitter(groups, fit_one)`, and before
    `calibration.json` exists. Only `study_fitter` and `study_stream` receive `fit_one`.
- **Fix:**
  - Add `study_calibrate(frames, ids, fit_one, seeds, declared)` to 3.1. It selects the first
    group of each scenario and the declared groups, calls `study_calibrate_group` for each, writes
    `calibration.json`, and calls `quit(save = "no", status = 0)`. It joins the drift test.
  - Call it from `study_fitter` and from `study_stream` (first chunk), and from each of the three
    runners after it builds `groups`. Add it to the 3.3 call list.
  - In calibration mode, `study_cores` returns 1 without reading a plan.

### Minors

| id | location | finding | fix |
| --- | --- | --- | --- |
| n14 | 3.1 `study_fork`, 3.5 | an error in a forked fit comes back as a `try-error` value, and nothing is raised in the parent (probe). The 3.5 loop has no `_fatal` check. So a fatal error in a solo or one-core fit gives one more pass in which every worker returns at once. The pass after that stops as `no progress`, exit 3 ("a rerun resumes"). Then `study_startup` clears `_fatal` (n8), and the rerun repeats the error | `study_fork` re-raises a `try-error` in the parent (`stop(attr(r, "condition"))`). The first line of each loop pass is "if `_fatal` exists: stop with its message" (exit "other"). Add the solo error case to the "error is fatal" smoke |
| n15 | 3.6.6 | the driver computes `floor(last logged workers / 2)`, but `Reference.run` does not capture the container's stdout (`regenerate.py:113-134`). So the driver has no worker count to read | R writes the plan (workers, binding reason, `MemAvailable`) to a state file in the leaf or `/work` at start and before each pass. The driver reads it after exit 137 |
| n16 | 3.6.1 cleanup | "deletes its key directory, volume and host scratch" can mean the shared `cleverly-cache` volume, which holds other keys and other studies' checkpoints. "keeps both" follows a list of three. A user's `--cache DIR` is also host scratch | delete the key directory in the volume, never the volume. Delete the default host scratch only, never a `--cache` directory, and only after the host lock is released |
| n17 | 3.8 inputs | `--replicates 2` gives 2 groups for the nine replicate-grouped runners and for every stream runner. Steps 0.1 and 0.3 use 3 groups. The method that detects "forks internally" is not stated | use `--replicates 3`. State the detection: a grep of the runner and its adapters for `mclapply`, `mcparallel`, `future` and `parallel=` arguments, recorded in the `determinism.csv` flag |
| n18 | 3.6.4 dead-holder rule | the usual liveness check `os.kill(pid, 0)` sends `CTRL_C_EVENT` on Windows (`signal.CTRL_C_EVENT == 0`), and `psutil` is not a dependency | state a Windows-safe check (for example `OpenProcess` and `GetExitCodeProcess` through `ctypes`) and cover it in the "host lock" fast test |
| n19 | 3.4.1, section 6 | a fit that forks internally (a comparator's own `mclapply`) puts the grandchildren's memory outside the calibration fork's `VmHWM`. Calibration then undersizes that runner | state the limit in section 6. A runner with the step-0 nested-fork flag declares `worker_memory_mb` or a `memory_override` with its reason |
| n20 | 3.3, 3.10 | the RM19 wrapper depends on `CLEVERLY_R_NO_RETRY=1`, but no smoke test exercises it | add a smoke row: with `NO_RETRY=1`, the first kill stops the run |
| n21 | section 3 scope, 3.6.2, 3.6.4 | 3.6.4 replaces the count-only reuse checks with an equal resume key for every study. The zEpid Python reference has no harness, seeds file or calibration, so several key fields do not exist | list the key fields of a Python reference (runner, Dockerfile, image ID, inputs, versions), or keep its count-only reuse until RM39b |

## Verdict

| PR | verdict |
| --- | --- |
| **RM39a1** | **Ready to implement after M16 is folded in.** M16 is a text fix that needs no orchestrator decision. B6, B7, M11, M12, M13 and M14 are resolved. All of n1-n13 are resolved. The probes confirm the B6 metric and the B7 fork rule. Fold n14-n21 in with M16, or give them to the implementer as stated. No further review is needed |
