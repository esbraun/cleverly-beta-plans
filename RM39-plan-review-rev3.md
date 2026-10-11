# RM39 plan review, rev 3 (delta check)

Reviewer: delta-check subagent, 2026-10-08. Read against `origin/main` at `572501b8` (fetched and
detached in `cleverly-tmle-beta-rrunner`; nothing edited). Inputs: AGENT-BRIEF.md,
RM39-plan-review-rev2.md, RM39-plan.md (rev 3, with the decision sets up to "rev 3 questions"),
_rm39_plan_rev2.md.

Code read for this delta: `study_harness.R`; `regenerate.py` (`Reference.run`, `_python_phase`,
`_reference_rows`, `main`); `declared_run.py`; `seeds.stream_seed`; `registry.StudyRecord` fields;
`drtmle/run_drtmle.R`; `test_canonical_runner_parity.py`; the provenance gate in
`test_method_evidence.py:197-216`; `provenance-revisions.md`; every `reference.run(` caller;
`zepid_cvtmle/regenerate.py`; `tests/diagnostics/rm19_one_sided_increment/count_rounds.R` and its
unit test; `.github/workflows/ci.yml`.

Probe (one container, `-m 1500m`, under 1 GB used, beside the running study):
`%LOCALAPPDATA%/Temp/rm39probe/calib_rev3.R` in `cleverly-drtmle-reference:538a3a2` (R 4.5.2).

| measurement | value |
| --- | --- |
| parent: `object.size(groups)`, private, VmRSS | 29 MB, 95 MB, 99 MB |
| child, fit with a 200 MB transient freed before return: `study_private_mb()` after `gc(full = TRUE)` (the rev-3 metric) | **71 MB** |
| same child: VmRSS at fit start, VmHWM at fit start, VmHWM at fit end | 87, 87, 373 MB: **peak growth 286 MB** |
| `mclapply(1:2, mc.cores = 1, mc.preschedule = FALSE)` forks? | **no** (both run in the parent) |
| `mclapply(list(1), mc.cores = 2, mc.preschedule = FALSE)` forks? | **no** |
| `mccollect(mcparallel(...))` forks? | yes |

The child's VmHWM equals its VmRSS at fork, so `VmHWM - VmRSS(start)` in a fresh fork is the fit's
peak growth.

Severity counts for this delta: **2 new blockers (B6, B7), 5 new majors (M11-M15), 13 minors
(n1-n13).** B6, B7 and M11-M14 are RM39a1 items. Each one is a text fix that needs no new
orchestrator decision.

---

## 1. Status of the rev-2 blockers and majors

| finding | rev-3 fix | PR | status |
| --- | --- | --- | --- |
| B4 origin walk | `study_stage`, seven runners; Q-f adds the adapters | a2 | **resolved in design.** The Q-f decision is not yet in 4.1, 4.9, 4.10 or section 6 (M15) |
| B5 copy-on-write | forked-child calibration, `smaps_rollup` after `gc(full = TRUE)` | a1 | **partly.** The copy-on-write half is now measured. The fit's transient peak, which rev 2 did measure, is now lost (B6) |
| M1 reference-side calibration excess | attainable-range distance, root candidate, control (6) | a2 | resolved. The range is connected, and its ends are the cross-product candidates, so `max(0, dist(1, [r_min, r_max]))` is exact |
| M2 red-cell ledger | accounting leg, `unaccounted`, renderers, test | a2 | resolved |
| M3 study hooks | a missing row fails the audit; probes have no stage | a2 | resolved |
| M4 drift test | named functions, byte-identical function text | a1 | resolved |
| M5 RNG grep | `.Random.seed` probe, full check for consumers | a1 | resolved, with residuals n3 |
| M6 `RUNNERS` widening | `RUNNERS` + root runners; `COLLECTORS`; root-runner manifest map | a1 | resolved. All six root runners have `study_arguments` and a line-final `data.frame(` row with `inference_scale`, and seven `regenerate.py` files name them |
| M7 group key | ids from index or replicate; records carry scenarios and replicates | a1 / a2 | resolved, with an ordering residual (n7) |
| M8 volume, lock, `_meta.json` | leaf per key; container name as lock; `/work/_meta.json` | a1 | mostly. The declaration hash is not stable across a declared resume (M11). The per-runner files collide (n4). The leaf is coarser than the key (n10) |
| M9 calibration groups | first group of every scenario, declared heaviest, floor | a1 | resolved |
| M10 retry loop | loop, halving, second attempt alone, stale markers, `MemAvailable` | a1 | **logic resolved; mechanism broken** by `mclapply`'s in-process paths (B7) |

The rev-2 minors m1-m15 are all addressed. Residuals: the m1 seed rule is correct. The values
reach `[0, 2^31 - 1]`, `read.csv` reads them as integer, and `set.seed` accepts them. The m6 fixture
gate is correct. The m12 module rule is correct.

---

## 2. New blockers (RM39a1)

### B6. The calibration metric omits the fit's transient peak

- **Location:** 3.1 `study_private_mb()`, 3.4.1 ("the child reports `study_private_mb()` at fit
  end, after `gc(full = TRUE)`").
- **Evidence (probe):** the child's fit allocates 200 MB and frees it. After `gc(full = TRUE)`,
  the private memory is 71 MB, which is the copy-on-write copy. The fit's peak growth is 286 MB.
  At its peak, the worker costs about 286 + 71 MB. The plan sizes it at 71 MB, which is 5x too
  small. glibc returns large freed blocks (mmap above 128 kB) to the OS. So model matrices,
  SuperLearner prediction matrices and bootstrap arrays disappear before the measurement. Rev 2
  measured this peak with VmHWM and missed the copy. Rev 3 measures the copy and misses the peak.
  The 1.25 factor cannot cover the gap.
- **Fix:**
  - Run each calibration group in a **fresh fork**, through `mcparallel` and `mccollect`. Do not
    use the runner's `mclapply`, because a prescheduled slice fits two calibration groups in one
    child, and the second fit then sees a stale VmHWM.
  - Read `VmRSS` at fit start. Read `VmHWM` at fit end, before the GC. Then run `gc(full = TRUE)`
    and read `study_private_mb()`.
  - Set `per_worker = (VmHWM_end - VmRSS_start) + private_after_gc`. The sum is conservative,
    because retained allocations count twice. Alternatively, reset VmHWM at fit start with
    `writeLines("5", "/proc/self/clear_refs")`.
  - Log both terms in `calibration.json`.
  - In the "heaviest scenario" smoke test, make the 4x larger fit a **transient** allocation that
    is freed before the fit returns. Otherwise the test cannot detect B6.

### B7. `mclapply` runs in the parent for one worker or one element, so the retry loop's isolation fails

- **Location:** 3.1 `study_map`, 3.5 (`study_map(second, fit, 1, 1)`, `workers <- max(1, ...)`),
  3.2 (the runner-owned `mclapply` with `mc.cores = study_cores(groups)`).
- **Evidence (probe, R 4.5.2):** with `mc.cores = 1`, `mclapply` returns
  `lapply(X, FUN)`. With `length(X) < 2`, it does the same for any `mc.cores`. Both cases run the
  fit in the parent R process. So:
  - every "second attempt alone" runs in the parent. An OOM kill or the fixture's
    `tools::pskill(Sys.getpid(), 9)` then kills the container (exit 137), not the group. The
    "killed twice: exit 3" contract (Q7) cannot happen, and the smoke tests "killed twice",
    "killed in the loop" and "concurrency halves" fail as written;
  - after halving to one worker, every pending group runs in the parent;
  - a study whose memory plan gives one worker gets no per-group isolation at all. The same holds
    for a runner-owned `mclapply` that `study_cores` gives one core;
  - a single-chunk `study_map` (few groups, or the stream's last chunk) runs in the parent too.
- **Fix (harness only, no runner edit):** `study_fit_group` checks whether it runs in the parent.
  It compares `Sys.getpid()` with the PID recorded when the harness loads. If so, it runs the fit
  through `mccollect(mcparallel(...))`, so every fit runs in a fork. A NULL from `mccollect` is a
  kill, as with `mclapply`. `study_map` uses the same rule for one worker or one chunk. Add a
  smoke assertion that every fit's PID differs from the parent's.

---

## 3. New majors

### M11 (a1). The declaration hash changes on every declared resume, and the canonicalizer raises

- **Location:** 3.6.2, first bullet.
- **Evidence:** `main` hashes `record = replace(study.STUDY, replicates, n, artifacts=out)`.
  `out` is `--output`, and 3.6.5 requires a *new* empty `--output` for a resumed declared run.
  So the declaration hash, and with it the leaf, differs on every resume. A crashed declared run
  then starts from scratch, which defeats the main purpose of RM39a1. Also, `out` lies outside the
  repository for every declared and smoke run, so the rule "a `Path` relative to `ROOT`" raises.
  `StudyRecord.incomparable_se` is a `frozenset`, and the listed rules send any other type to
  `TypeError`. So every record raises.
- **Fix:** hash `replace(study.STUDY, replicates=..., n=...)`, the declared record, never the run
  record, and leave out `artifacts`. Map `set` and `frozenset` to a sorted list. List `None`,
  `bool`, `int` and `str` as JSON primitives. Add a fast test: two declared runs with different
  `--output` give one key.

### M12 (a1). The retry of a streaming study has nowhere to get its frames

- **Location:** 3.2 (`study_collect` "runs `study_retry` over the registered ids"; `study_stream`
  "fits the rest of each chunk").
- **Evidence:** all 18 stream runners call `results <- study_stream(...)` and then
  `study_collect(results, ...)`. By then each chunk has been discarded. `study_collect` holds no
  frames for a stream's pending groups, and nothing re-reads the archive.
- **Fix:** `study_stream` runs `study_retry` (and the `_fatal` check) over each chunk's ids
  while that chunk is resident. The halved worker count carries into later chunks. For a stream,
  `study_collect` only assembles. Then state the calibration path for a stream: the first chunk
  only, followed by `quit`.

### M13 (a1). `Reference.run` also runs the Python zEpid runner

- **Location:** 3.4.1, 3.6 (calibration run, volume, lock, seeds, `_meta.json`, exit table).
- **Evidence:** `zepid_cvtmle/regenerate.py` declares `interpreter="python"`. Under rev 3, its
  calibration container would ignore `CLEVERLY_HARNESS_CALIBRATE` and run the whole reference.
  It would write no `calibration.json`, and the driver would then refuse or size from nothing.
- **Fix:** apply the calibration run, the seeds and the meta check only when
  `interpreter == "Rscript"`. Keep the zEpid path unchanged until RM39b. Add a driver fast test.

### M14 (a1). Q-g and Q-h are not in the body, and they change a1

- **Location:** 3.6.1 ("on successful completion ... deletes the key's directory"), 3.6.6 (exit
  137: "rerun to resume"), 3.10, 3.12.
- **Evidence:** Q-g keeps a declared run's cache until its PR merges and records the path in the
  progress file. Q-h re-invokes the container once, automatically, with half the workers. The
  workers are computed in R, so halving `CLEVERLY_R_CORES` does not halve them when memory binds.
- **Fix:**
  - 3.6.1: delete on success only for a non-declared run. A declared run prints the leaf and the
    host scratch for the progress file.
  - 3.6.6: on 137, re-invoke once with a new `CLEVERLY_R_WORKER_CAP` = floor(last logged
    workers / 2), and reuse `calibration.json`. On a second 137, stop with the message.
  - Add a smoke test (a fixture parent kill) and a driver fast test (mocked exit codes).

### M15 (a2). Q-f is not in the body

- **Location:** 4.1 runner edits, 4.9 expected table ("yes for the seven"), 4.10 ledger rows,
  section 6 "Stage coverage".
- **Fix:** list the adapters (`lmtp_crossfit_adapter.R` and the six other lmtp adapters that
  runners source, `ltmle_regimen_adapter.R`, `tmle_point_adapter.R`,
  `tmle_continuous_point_adapter.R`, `multi_arm_helpers.R`), `run_drtmle.R`, and the
  harness-sourcing drtmle runners. Give each one a ledger row (one per recorded hash) and an
  old/new witness. Name the paired-adapter divergence test as a constraint: add the stage to both
  point adapters identically. This changes nothing in a1.

---

## 4. Minors (n1-n13)

| id | location | finding | fix |
| --- | --- | --- | --- |
| n1 | 3.8.3, 3.10 | "harness from git blob `63defdd8`" and "`git show 63defdd8...`": `63defdd8...9878` is the manifests' sha256, not a git object (`git cat-file` rejects it). The blob is `feb435e9` | use `git show 572501b8:tests/canonical/study_harness.R` |
| n2 | 3.12 | step 0.3 for the three in-place runners needs their new code (checklist step 5), but it runs in step 4 | run their full check after step 5 |
| n3 | 3.8.2 | one group per runner can miss scenario-specific RNG use. A draw in a nested fork (a comparator's own `mclapply`) does not move the worker's `.Random.seed`. `Reference.run` passes only fixed env vars, so `CLEVERLY_HARNESS_RNG_PROBE` cannot reach the container. How the step-0 inputs are made is not stated | probe the calibration groups (the first of each scenario). State the nested-fork blind spot. Add an env pass-through to `Reference.run`. Make inputs with `regenerate --replicates 2 --primary-only --cache <dir>` |
| n4 | 3.6.2, 3.7 | `/work/_meta.json` and `/work/seeds.csv` are one file per scratch, but a probe runner (`reference_artifacts`, `PROBE_RUNNER`) shares the scratch. The meta holds the runner hash, and the seeds depend on `runner_stem` | name both per leaf (`<runner-stem>__<output-stem>`) and pass the paths by env var |
| n5 | 3.10 | "fast" tests of R behavior (torn checkpoint, `study_worker_plan` arithmetic, a resume-key refusal naming the field) cannot run in CI. `ci.yml` installs no R, and no fast test runs `Rscript` | make the R halves smoke-tier, and keep the Python halves (key fields, leaf paths) fast |
| n6 | 3.2 | `study_collect`'s malformed-worker refusal must test the assembled list, not the `results` argument, which holds NULLs from killed slices | state it |
| n7 | 2, 3.1 | the stream id `sprintf("r%s", replicate)` sorts `r10` before `r2`, so "canonical id order" reorders the R output. The Python side sorts, so artifacts do not move, but the old/new byte witnesses fail | use `sprintf("r%09d", replicate)` or assemble by numeric replicate |
| n8 | 3.1 `study_startup` | a `_fatal` left by an environmental error (a full disk) stops every resume at the same key | clear and log `_fatal` at start-up |
| n9 | 3.3 | `tests/diagnostics/rm19_one_sided_increment/count_rounds.R` sources `run_drtmle.R`. Its unit test asserts `"returned no result"` in the runner. A calibration that returns, rather than quits, makes the wrapper read a missing output. A retried group can write a second round count | keep that string, calibrate with `quit(save = "no", status = 0)`, and state that a retry under the wrapper is fatal there |
| n10 | 3.6.1 vs 3.6.6 | "a fix to the runner changes the key" is false. The leaf holds only the declaration hash and HEAD, so an uncommitted fix refuses at the meta check until `--fresh` | put a hash of every key field except the image ID in the leaf path (rev-2 M8), or correct the message |
| n11 | 3.6.4 | the host scratch has no cleanup rule. Samples are multi-GB per key. Two drivers with one key write one scratch, and nothing locks before the container | add an `O_EXCL` lock file in the host scratch for the whole of `main`, and a cleanup rule beside the volume rule |
| n12 | 3.1 `study_memory` | without `-m`, `memory.max` reads `max` | parse `max` as no limit |
| n13 | 3.5 | a pass with no new `.rds`, no kill and no `_fatal` repeats forever (a child killed outside its `.started` window, or a `try-error` that does not come from a fit) | stop with "no progress" after such a pass |

---

## 5. Answers to the focus questions

1. **RM39a1 as the gate.**
   - **B5 calibration:** the forked child and `smaps_rollup` are right for the copy. The metric
     drops the fit peak (B6).
   - **Retry loop:** the logic is right, and it now covers first-time kills in the loop. The
     mechanism fails at one worker or one chunk (B7). It needs a no-progress guard (n13). For
     streams it needs a home inside `study_stream` (M12).
   - **Resume keys and locking:**
     - The key fields are complete (m8 folded in).
     - The declaration hash breaks declared resumes and raises on the record's own field types
       (M11).
     - The container-name lock is sound. With `--rm`, removal can lag the exit, and the
       stopped-container rule covers that.
     - Per-runner files collide (n4).
     - The host side has no lock (n11).
   - **int32 seeds:** correct.
   - **Step-0 determinism:** sound as a procedure. Fix n1, n2 and n3. The lmtp adapters fit `SL.glm` alone with
     supplied folds. Many runners will therefore print "consumed" and still pass the full check,
     as designed.
   - **Function copies and drift test:** sound. No unit test reads the harness text except through
     `runner_source`. The rm19 wrapper constraint (n9) is the only external dependency on
     `run_drtmle.R`.
   - **Provenance rows:** correct. 45 manifests hold 49 entries of `63defdd8...9878`. The ledger
     maps (source, recorded) to current. `tests/diagnostics/rm18_runtime/arms/*-manifest.json`
     also records the old harness hash, but no test gates it.
   - **Parity widening:** correct (M6 status above).
   - **Stands alone and passes CI:** yes, once n5 is applied, because no failure is recorded and
     no artifact moves.
2. **B4, B5, M1-M10:** see section 1. B4, M1, M2 and M3 are resolved (a2). M4, M6, M7 and M9
   are resolved (a1). M5 and M8 are resolved with minor residuals (a1). B5 and M10 still need
   B6 and B7 (a1).
3. **RM39a2 and RM39b:** no blocker that forces a change to a1's design.
   - `study_stage` works with `withCallingHandlers` as specified. Inner `try`/`tryCatch` recovery
     inside a package stays invisible, which is correct. A `future::value()` re-signal and a
     package's re-raise of an `mclapply` `try-error` reach the stage.
   - a2 can extend a1's `.rds` record with a kind field, because the a2 harness hash opens a new
     leaf anyway.
   - RM39b uses a1's key, and a1 already includes the Python versions.
   - a2 needs only the Q-f fold (M15).

## Verdict

| PR | verdict |
| --- | --- |
| **RM39a1** | **Not ready as written.** Fold in B6, B7, M11, M12, M13 and M14 (all text fixes, no orchestrator decision) and the minors. After that it is ready to implement without another full review. A check of those six items is enough |
| **RM39a2** | **Ready to implement after a1 merges**, once M15 (the Q-f fold) is in the body. No design blocker |
| **RM39b** | **Ready to implement after a1 and a2 merge.** No blocker found |
