# RM39 plan: keep a study run alive through a failed replicate (rev 3.2)

Rev 3.1 adopts `RM39-plan-review-rev3.md` (the delta check: B6, B7, M11-M15, n1-n13; probe
`%LOCALAPPDATA%/Temp/rm39probe/calib_rev3.R`) and the decisions "rev 3 questions, 2026-10-08"
(Q-f, Q-g, Q-h). Section 10 maps each delta finding to its fix and its PR. Rev 3 is saved as
`_rm39_plan_rev3.md`. RM39a1 is section 3, RM39a2 section 4, RM39b section 5.

Rev 3 adopted `RM39-plan-review-rev2.md` (2 blockers B4-B5, 10 majors M1-M10, 15 minors m1-m15 and
the whole-container kill note) and the orchestrator decisions of 2026-10-08. All decision sets are
kept verbatim at the end. Earlier revisions: `_rm39_plan_rev1.md`, `_rm39_plan_rev2.md`. Section 9
maps every rev-2 re-review finding to its fix and its PR. Probes from the review are in
`%LOCALAPPDATA%/Temp/rm39probe/` (`lmtp_future.R`, `origin.R`, `cow.R`, `worst_case.py`,
`worst_case_b.py`).

Row: remediation priority 0.1, tier b, `docs/roadmap.md#rm39-keep-a-study-run-alive-through-a-failed-replicate`,
merged in PR #272 at `572501b8`. The row leaves the roadmap only when every part has merged (Q-d).

## 0. Three PRs, in order

| PR | branch (from `origin/main`) | scope | stands alone because |
| --- | --- | --- | --- |
| **RM39a1** | `agent/beta-rm39a1` | resilience only, R runners only (M13). **Every error stays fatal.** Memory sizing in fresh forks (B5, B6, M9), chunked dynamic scheduling, every fit in a fork (B7), per-group start markers, the kill-retry loop with halving and a no-progress guard (M10, n13), the stream retry (M12), checkpoints and resume (M7, M8, M11, n10), container and host locks (n11), the automatic re-invocation after a whole-container kill (Q-h), the declared-run audit cache (Q-g), int32-safe seeds (m1), the step-0 seed probe (M5), the drift test (M4), parity-test widening (M6), provenance rows, the smoke fixture and its fast-tier evidence gate (n5), docs, the row rewrite | no failure is ever recorded, so no summary, schema, verdict or artifact changes. It fixes the X15 loss: a kill costs one group, and a crash resumes |
| **RM39a2** | `agent/beta-rm39a2` | failure recording and summary accounting: `study_stage` (B4) in the seven runners, the shared adapters and the drtmle runners (Q-f, M15), failure records, `failures.csv`, `failure-accounting.csv`, the bound, the worst-case rules (B2, M1, m13, m14), `red_cells.py`/`claims.py`/`document.py` (M2), hook rules (M3), the systematic stop, the policy docs | it builds on a1's checkpoints; with no failure it publishes byte-identical artifacts |
| **RM39b** | `agent/beta-rm39b` | the Python phase: `fit_replicates`, the `CoverageStudy` exception policy and checkpoint hook, hand-rolled property loops, the zEpid runner (m11) | it builds on a1's cache and a2's accounting |

---

## 1. What ships today (verified on `origin/main` at `572501b8`)

| where | behavior |
| --- | --- |
| `tests/canonical/study_harness.R:31-53` `study_cores(groups)` | workers = min(cores, floor(0.5 * MemTotal / (0.5 * object.size(groups)))). Input size against total VM memory. Ignores the fit's growth and the copy-on-write copy of the parent heap that each forked worker makes (B5, probe `cow.R`: a child's private memory goes from 3 MB to 99 MB after one `gc(full = TRUE)`, while `VmHWM` does not move) |
| `:55-82` `study_fitter(groups, fit_one, progress_every)` | tryCatch -> `study_error`. Receives no key (M7) |
| `:94-114` `study_refuse_failures` | `stop()` on any `study_error` |
| `:116-174` `study_stream(path, fit_one, expected, chunk_lines)` | chunked read, `split(frame, frame$replicate)`, `mclapply(..., mc.preschedule = TRUE)`, refuse per chunk, results only in memory |
| `:176-205` `study_collect(results, expected, output, versions, key, na)` | refuses killed workers, any `study_error`, a short key count; one `write.csv` |
| harness callers | 45 files call `study_collect`; 18 call `study_stream`. Six are root runners (`categorical_ltmle_runner.R` serves three studies, plus `longitudinal_mtp_runner.R`, `point_survival_runner.R`, `point_survival_policies_runner.R`, `policy_point_mtp_runner.R`, `stochastic_categorical_ltmle_runner.R`). Four probes (`probe_scale_workaround.R` x3, `tmle_cde/probe_native_result2.R`) |
| runner-owned `mclapply` | each calls `mclapply(seq_along(groups), study_fitter(groups, fit_one), mc.cores = study_cores(groups), mc.preschedule = ...)`; 16 calls use `TRUE`, 15 `FALSE`. X15's `known_mechanism_drtmle/run_study.R:101-106` uses `TRUE` |
| group shape | `study_stream` and nine non-stream runners split by `replicate` only (one group spans every scenario). `tmle_cde/run_study.R:63-74` splits by replicate and collects on `c("scenario","replicate")` with `expected = 2L * length(groups)` (M7) |
| off-harness runners | `ctmle3_oat/run_ctmle3_oat.R` (`13621c43...603a`, COPY'd), `ctmle_selector/run_ctmle.R` (`d8567c5d...b486`, COPY'd, in-worker `set.seed`), `drtmle/run_drtmle.R` (`d3e38140...b885`, mounted, `preschedule = TRUE` by recorded reason `:115-116`: per-group forks of the multi-GB frame are expensive) |
| `lmtp` | fits every fold inside `future::future()` and re-signals with `future::value()` (probe `lmtp_future.R`) |
| runner re-signal wrappers | `tmle3/run_tmle3.R:80-86`, `tmle3_cvtmle:100-103`, `tmle3_msm:29-37`, `tmle3_stratified:104-109`, `tmle3_stratified_msm:35-40`, `ctmle3_oat:83-91`, `ctmle_selector:98-108` call `stop(..., call. = FALSE)` from an exiting handler |
| `test_canonical_runner_parity.py` | `RUNNERS = glob("*/run_*.R")` parametrizes four checks (:124-199). The source-hash check reads `runner.parent / "manifest.json"` |
| `regenerate.py:93-135` `Reference.run` | `docker build`; `docker run --rm` with `CLEVERLY_R_CORES`, `/work` bind mount, `check=True` |
| `regenerate.py:220-279`, `:354-356` | `--cache` reuse checks counts only; default scratch is a `TemporaryDirectory`; `samples.csv.gz` gzip with default `mtime` |
| `declared_run.py:106-133` | `--output` and `--jobs` only; refuses a non-empty `--output`; `run_log` writes into `--output` |
| `seeds.py:58-79` `stream_seed` | `int(SeedSequence(...).generate_state(1)[0])`: a uint32, up to 2^32-1; R's `set.seed` refuses about half (m1) |
| artifacts | no committed artifact has a failed or missing replicate (`_rrunner_failed_scan.py`; `test_method_evidence.py:248-251` checks full counts) |

## 2. Terms

| term | meaning |
| --- | --- |
| replicate | one drawn sample and its fits |
| group | the unit one fit call takes: element `index` of a runner's `groups`, or one replicate in `study_stream`. It can span several scenarios and several collect keys (M7) |
| group id | `sprintf("g%09d", index)` for `study_fitter`, `sprintf("r%09d", replicate)` for `study_stream`; zero-padded, so string order is numeric order (n7). The checkpoint stores `unique(frame$scenario)` and `unique(frame$replicate)` beside the result |
| kill | a group with a start marker and no checkpoint after a pass: its worker died |
| incomplete | a group killed twice. The run stops and names it |
| checkpoint | the persisted result of one group (a1); or its failure record (a2) |
| resume key | the fields of 3.6.2; equal keys share a checkpoint directory |
| failure | (a2) an error raised inside a `study_stage`, recorded and counted against the bound |
| fatal error | any other error. It stops the phase. In a1 every error is fatal |
| summary step | the Python computation of the published tables; "`summary.csv`" is the file |

---

## 3. RM39a1: resilience, every error still fatal

Goal: a killed worker costs the group in flight, which is retried; a crashed container or host
resumes from its checkpoints; the worker count follows measured memory. Outputs of a complete run
are byte-identical to today. No error is recorded or tolerated.

**Scope (M13).** Calibration, seeds, the meta check, the volume, the container lock and the
`CLEVERLY_*` R variables apply only when `Reference.interpreter == "Rscript"`. The zEpid Python
runner (`zepid_cvtmle/regenerate.py`, `interpreter="python"`) keeps today's `Reference.run` path
unchanged until RM39b. A driver fast test asserts that a Python-interpreter reference gets no
calibration run, no seeds file and no meta file.

### 3.1 Shared R functions (M4)

The harness defines these functions. The three off-harness runners carry **byte-identical
copies** (inline, no `source()`, no `sys.source`/`eval(parse())`). A runner-specific difference is
an argument, never an edit.

| function | role |
| --- | --- |
| `study_env(name, default)` | read a `CLEVERLY_*` env var |
| `study_memory()` | `MemTotal`, `MemAvailable` from `/proc/meminfo`; `memory.max` and `memory.current` from `/sys/fs/cgroup/` when present. `memory.max` reads `max` when the container has no `-m`; that parses as no limit (n12). Returns MB |
| `study_rss_mb()`, `study_hwm_mb()` | `VmRSS`, `VmHWM` from `/proc/self/status`, in MB |
| `study_private_mb()` | `gc(full = TRUE)`, then `Private_Clean + Private_Dirty` from `/proc/self/smaps_rollup`, in MB |
| `study_parent_pid` | the PID recorded when the harness (or the runner's copy) loads |
| `study_fork(expr)` | `parallel::mccollect(parallel::mcparallel(expr))[[1]]`. A `NULL` result is a kill, as with `mclapply` (B7) |
| `study_worker_plan(granted, per_worker_mb, factor, share, cap)` | `available = min(MemAvailable, memory.max - memory.current)` (no limit: `MemAvailable`); `workers = clamp(floor(share * available / (factor * per_worker_mb)), 1, min(granted, cap))`, where `cap` is `CLEVERLY_R_WORKER_CAP` when set (M14); returns workers and the binding reason (`cores`, `memory`, `declared estimate`, `worker cap`); logs every field (3.4.3) |
| `study_seeds(path)`, `study_seed_for(frame, seeds)` | read the leaf's seeds file (`CLEVERLY_R_SEEDS`, n4); look up `(scenario, replicate)` when the group has one scenario, else `("*", replicate)` |
| `study_checkpoint_paths(dir, id)` | `<id>.started`, `<id>.rds`, `<id>.kills` |
| `study_fit_group(id, frame, fit_one, dir, seeds)` | **if `Sys.getpid() == study_parent_pid`, it returns `study_fork(study_fit_group(...))`**, so no fit ever runs in the parent R process (B7). In a fork: checks `_fatal`; writes `.started`; `set.seed(study_seed_for(...))`; with `CLEVERLY_HARNESS_RNG_PROBE=1` saves `.Random.seed`; calls `fit_one(frame)`; prints `rng-probe: <runner> <id> untouched|consumed` under the probe; writes `list(id, pid, scenarios, replicates, result)` with `saveRDS` to `<id>.rds.<Sys.getpid()>.tmp`, then `file.rename`; deletes `.started`. On error: writes `_fatal` (message, id, call) and re-raises |
| `study_calibrate_group(id, frame, fit_one, seeds)` | (B6) always through `study_fork`, so each calibration group gets a **fresh fork**: reads `study_rss_mb()` at fit start, fits, reads `study_hwm_mb()` at fit end **before any GC**, then `study_private_mb()`. Returns `peak_growth = hwm_end - rss_start`, `private_after_gc`, and `per_worker = peak_growth + private_after_gc` (conservative: a retained allocation counts in both terms). Writes nothing else |
| `study_map(ids, fun, workers, chunk)` | chunked dynamic scheduling: split `ids` into chunks of `chunk` groups, `mclapply(chunks, ..., mc.cores = workers, mc.preschedule = FALSE)`. `mclapply` runs in the parent when `mc.cores = 1` or there is one chunk (probe `calib_rev3.R`); `study_fit_group`'s parent check then forks each fit, so every fit runs in a child in every case (B7) |
| `study_startup(dir, meta)` | compares the leaf's meta file (3.6.2); clears stale `.started` without counting them and logs the count (M10); clears a leftover `_fatal` and logs its message, so an environmental stop (a full disk) does not block every resume (n8); deletes `*.tmp`; read-back of every `.rds` (an unreadable one is deleted); logs "resumed: reused N groups, fitting M" |
| `study_retry(ids, fun, dir, workers, chunk)` | the loop of 3.5. Returns the final worker count |
| `study_assemble(dir, ids)` | reads every `.rds` in id order (zero-padded ids, so string order is numeric order, n7) and returns the result list |

The failure records of a2 are built with `list()` or a one-line `data.frame(..., stringsAsFactors
= FALSE)`, never a line-final `data.frame(`, so `published_keys` does not merge them with the
published row (rev-2 m7). a1 builds no data frame of its own.

### 3.2 Harness entry points keep their signatures

- `study_cores(groups)` returns `study_worker_plan(...)$workers` from the env the driver passes
  (3.4). Its old cap stays as a second bound.
- `study_fitter(groups, fit_one, progress_every)` registers `groups`, `fit_one` and the ids in a
  harness environment and returns `function(index) study_fit_group(id(index), groups[[index]],
  fit_one, dir, seeds)`. A runner-owned `mclapply` with `preschedule = TRUE` keeps its slices; each
  finished group is checkpointed, so a kill loses only the group in flight and defers the rest of
  its slice to the retry loop. A runner-owned `mclapply` that gets one core runs `lapply` in the
  parent; the parent check forks each fit (B7).
- `study_stream` (M12): for each resident chunk it skips ids that hold an `.rds`, fits the rest
  with `study_map`, then runs `study_retry` over **that chunk's ids while the chunk is resident**,
  then checks `_fatal`. The worker count `study_retry` returns carries into later chunks. It keeps
  no results in memory. For a stream, `study_collect` only assembles.
- `study_collect(results, expected, output, versions, key, na)`: for a non-stream runner, runs
  `study_retry` over the registered ids; stops on `_fatal` with its message; runs `study_assemble`;
  and keeps its three refusals, applied to the **assembled** list, not the `results` argument,
  which can hold `NULL`s from killed slices (n6): a malformed result, an error, a short key count.
  The short-count message keeps the word "replication". `write.csv` arguments are unchanged.
- Without `CLEVERLY_CHECKPOINT` (a direct `Rscript` call), the checkpoint directory is
  `tempdir()`, so one code path serves every call.
- Fatal latency (rev-2 m4): every worker checks `_fatal` before each fit and returns at once, so a
  fatal error stops a runner-owned `mclapply` after the groups in flight.

### 3.3 The three off-harness runners, in place (B1, M4)

Each keeps its fit code, its re-signal wrapper (a1 changes no error behavior), its published row
and its `write.csv` call. It gains the shared functions of 3.1 (byte-identical copies) and calls:
`study_startup`, `study_worker_plan` (replacing its `CLEVERLY_R_CORES` read), `study_fit_group`
inside its worker function, `study_map` or its existing `mclapply`, `study_retry`, `study_assemble`.

- `run_drtmle.R` moves from `preschedule = TRUE` to `study_map` with chunks. Its recorded reason
  (`:115-116`) is the per-fork cost of copying a multi-GB frame (rev-2 m5). Chunking keeps few
  forks; the smoke measures the fork-plus-copy time per chunk and sets the default `chunk` (3.4.2).
- **The RM19 wrapper (n9).** `tests/diagnostics/rm19_one_sided_increment/count_rounds.R` sources
  `run_drtmle.R`, and `test_rm19_one_sided_increment_diagnostic.py:1171` asserts the string
  `"returned no result"` in the runner. Keep that string in `run_drtmle.R`'s malformed-worker
  stop. Calibration mode ends with `quit(save = "no", status = 0)` after writing
  `calibration.json`, so a wrapper never reads a missing output after a returning calibration. A
  retried group under the wrapper could count its rounds twice, so the wrapper sets
  `CLEVERLY_R_NO_RETRY=1`, under which any kill is fatal; state this in the wrapper's header
  comment (a diagnostic file, not a gated source). The RM19 unit test keeps passing; run it.
- The parity checks keep passing: no new `source()`; the "replication" stop stays; the `inherits`
  or `is.data.frame` check stays.
- The two COPY'd runners are rebuilt into their images. The Dockerfiles do not change.

### 3.4 Memory (B5, B6, M9, Q-c, Q-h; orchestrator memory addition)

1. **Calibration in fresh forks (B6).** `regenerate.py` runs the container once in calibration
   mode (`CLEVERLY_HARNESS_CALIBRATE=1`). The harness reads the samples and builds `groups` as in
   the real run, so the parent heap matches. It picks the **first group of every scenario**
   (detected from the data) and any group the runner declares heaviest
   (`Reference(calibration_groups=...)`), and runs `study_calibrate_group` for each, one at a
   time, each in its own fresh fork. It never uses the runner's `mclapply`, because a prescheduled
   slice would fit two calibration groups in one child and the second would see a stale `VmHWM`.
   The per-worker cost is the maximum `per_worker` over the groups. The harness writes
   `calibration.json` (per group: `rss_start`, `hwm_end`, `peak_growth`, `private_after_gc`,
   `per_worker`; plus the parent's private MB and `study_memory()`) and ends with
   `quit(save = "no", status = 0)` (n9). For a stream runner, calibration reads the first chunk
   only (the first replicate spans every scenario), calibrates its groups and quits (M12).
   Calibration fits are discarded and cost one fit per scenario. A resume with the same key
   reuses `calibration.json`.
2. **Sizing.** `per_worker_mb = max(measured, Reference(worker_memory_mb=...))`; `factor = 1.25`;
   `share = 0.85` (harness defaults, Q-c). A runner may override `factor` or `share` with
   `Reference(memory_override=(factor, share, "reason"))`; the reason is printed. Python passes
   `CLEVERLY_R_WORKER_MB`, `CLEVERLY_R_MEMORY_FACTOR`, `CLEVERLY_R_MEMORY_SHARE` and, after a
   whole-container kill, `CLEVERLY_R_WORKER_CAP` (3.6.6). R computes the count with
   `study_worker_plan` **inside the container**, after it has read the samples and built
   `groups`, so `MemAvailable` already excludes the parent. `chunk` defaults to
   `max(1, ceiling(n_groups / (workers * 8)))`, overridable per runner after the smoke measures the
   fork cost.
3. **Run log.** At phase start: `MemTotal`, `MemAvailable`, the cgroup limit or `none`, the
   measured `peak_growth`, `private_after_gc` and `per_worker`, the declared per-worker MB, the
   parent's private MB, the factor and share with any override reason, the granted cores, the
   worker cap if any, the chosen workers, the chunk size, and the binding reason. Before each retry
   pass: `MemAvailable` and the new worker count.
4. `testing-strategy.md` recommends a `.wslconfig` memory limit for the study machine and names
   the log line. RM39a1 does not edit machine configuration.

### 3.5 Kills and the retry loop (Q7, M10, B7, n13)

```
workers <- planned
repeat
  pending <- ids without .rds
  if none: break
  killed <- pending ids with .started            # killed in flight
  for id in killed: increment .kills, delete .started
  if any .kills == 2: stop("incomplete: <ids> were killed twice; <memory line>")   # exit 3
  if this is not the first pass and no new .rds, no kill and no _fatal appeared in the last pass:
      stop("no progress: <pending ids>; <memory line>")                              # n13
  if killed is not empty: workers <- max(1, floor(workers / 2))
  log MemAvailable, workers
  second <- pending ids with .kills == 1        # their second attempt runs alone
  study_map(setdiff(pending, second), fit, workers, chunk)
  for id in second: study_fit_group(id, ...)    # in the parent call path, so it forks (B7)
```

Every fit runs in a child: one worker, one chunk and the solo second attempt all go through
`study_fit_group`'s parent check and `study_fork` (B7). A kill of that child returns `NULL` and
leaves `.started`, which the next pass counts. Groups never started in a killed slice get their
first attempt in the loop, and a kill there is their first kill. The loop ends only when every
group has an `.rds`, a group is killed twice, a pass makes no progress, or a fatal error occurs.
`CLEVERLY_R_NO_RETRY=1` (the RM19 wrapper) makes the first kill fatal.

### 3.6 Checkpoints, resume key, cache and locks (Q8, Q-g, Q-h, M5, M6, M8, M11, n4, n10, n11)

1. **Location.** One Docker volume `cleverly-cache`, mounted at `/cache`. Checkpoints live in a
   leaf `/cache/<slug>/<key12>/<runner-stem>__<output-stem>/`, where `key12` is the first 12 hex
   digits of the sha256 over **every resume-key field except the image ID** (n10). A new key of any
   kind opens a fresh leaf automatically, so an uncommitted runner fix starts fresh instead of
   refusing. Inside a leaf only the image ID can differ; a different image ID refuses and names
   it. A probe runner in the same scratch gets its own leaf. `--fresh` deletes only the current
   key's directory.
   - **Cleanup (Q-g).** A non-declared run deletes its key directory, volume and host scratch on
     successful completion. A **declared** run keeps both until its PR merges, for audit: it prints
     the volume leaf and the host scratch path, and the implementer records both in the row's
     progress file (never committed). The docs give the one-line cleanup commands for the volume
     (`docker run --rm -v cleverly-cache:/cache alpine rm -rf /cache/<slug>/<key12>`) and for the
     host scratch.
2. **Resume key.** Python writes per-leaf input files into the host scratch: `<leaf>.meta.json`
   and `<leaf>.seeds.csv`, with `<leaf> = <runner-stem>__<output-stem>`, and passes their paths as
   `CLEVERLY_R_META` and `CLEVERLY_R_SEEDS` (n4). `study_startup` compares the meta file with the
   leaf's copy and writes the copy on first start. Fields:
   - the declaration hash (M11): sha256 of the canonical JSON of
     `dataclasses.replace(study.STUDY, replicates=..., n=...)` with the `artifacts` field left out.
     The run record (`artifacts=out`) is never hashed, so a declared run resumed into a new empty
     `--output` keeps its key. `canonical()` maps `None`, `bool`, `int` and `str` to themselves; a
     float to `repr`; a mapping to a sorted dict; a tuple or list to a list; a `set` or `frozenset`
     (`StudyRecord.incomparable_se`) to a sorted list; a `Path` inside `ROOT` to its posix path
     relative to `ROOT` and any other `Path` to its absolute posix path; a callable to
     `module.qualname`; a dataclass recursively; an enum to its value; any other type raises
     `TypeError`. Fast tests: every registered `StudyRecord` canonicalizes without error; one
     record hashes equal in two processes; two declared runs with different `--output` give one
     key;
   - HEAD and the clean flag, from `git status --porcelain --untracked-files=all`. A dirty tree
     adds the sha256 of `git diff HEAD` and of each untracked file;
   - sha256 of the runner, the harness, every `extra_files` entry and the Dockerfile; the image ID
     (compared, not in `key12`);
   - the decompressed-content sha256 of `samples.csv.gz`, `truth.csv` and the leaf's seeds file;
   - n, replicates, the group-id list hash;
   - for the Python-phase cache: `python`, `numpy`, `scipy`, `pandas`, `scikit_learn` versions,
     as in `generated_with.subject`.
   The output path is not a key field (M11).
3. **Container lock (M8).** `docker run --name cleverly-<slug>-<key12>-<runner-stem>`. Docker
   refuses a second live container of that name. If the name belongs to a stopped container (a
   whole-container kill before `--rm` cleanup), the driver removes it after `docker inspect` shows
   it is not running, and logs that.
4. **Host lock and host cache (M6, n11).** Every `regenerate.main` run gets a persistent host
   scratch at `%LOCALAPPDATA%/cleverly/runs/<slug>/<key12>/` (`~/.cache/cleverly/runs/...` off
   Windows), outside the repository. `--cache DIR` overrides it. The `TemporaryDirectory` goes.
   `main` takes a host lock for its whole run: `os.open(<scratch>/_lock, O_CREAT | O_EXCL)`,
   holding the PID, host name and start time; a second driver on the same key refuses and prints
   the holder. A lock whose PID is not alive on this host is reported and removed. The
   `python-rows.csv.gz` and `reference-results.csv` reuse paths require an equal resume key; their
   count-only checks are deleted. The driver prints what it reused. `samples.csv.gz` and
   `python-rows.csv.gz` are written with `{"method": "gzip", "mtime": 0}`.
5. **Declared runs (M6).** `declared_run.py` accepts `--fresh`. The cache stays outside
   `--output`. A resumed declared run takes a new empty `--output`, and `run.log` records "resumed
   from <cache>, reused N groups". `test_declared_run.py` gains both cases and the "two outputs,
   one key" case.
6. **Exit handling.** `Reference.run` stops using `check=True`:

   | exit | action |
   | --- | --- |
   | 0 | complete |
   | 3 | stop: `incomplete` (a group killed twice) or `no progress`, with the ids and the memory line. A rerun resumes |
   | 137, or the container vanished | the first time: log "container killed", the last memory line and the last worker count, then re-invoke the container once, automatically, with `CLEVERLY_R_WORKER_CAP = max(1, floor(last logged workers / 2))`, reusing `calibration.json` and the checkpoints (Q-h, M14). The worker count is computed in R, so halving `CLEVERLY_R_CORES` alone would not halve it when memory binds. A second 137: stop with "container killed twice, rerun to resume" and the memory line |
   | other | the fatal message. Checkpoints are kept. A runner or harness fix changes `key12`, so the rerun starts a fresh leaf (n10) |

### 3.7 Seeds (Q5, rev-2 m1, M7)

- Python writes the leaf's seeds file with columns `scenario, replicate, seed`: one row per
  (scenario, replicate) and one `("*", replicate)` row per replicate.
  `seed = stream_seed(record, "reference", runner_stem, scenario, replicate) % 2**31`, a valid R
  integer in `[0, 2^31 - 1]` (verified by the delta review: `read.csv` reads it as integer and
  `set.seed` accepts it). A fast test checks the range and the mapping on the uint32 edges `0`,
  `2^31 - 1`, `2^31` and `2^32 - 1`.
- `study_fit_group` calls `set.seed(seed)` before `fit_one`. A runner that seeds itself overrides
  it inside its fit, as today.

### 3.8 Step 0: the seed probe and the determinism gate (M5, Q-e, B1, n1, n2, n3)

Run in the machine queue, never beside a study, one container at a time, under 4 GB.

- **Inputs (n3).** Make each study's inputs with
  `python -m tests.canonical.<study>.regenerate --replicates 2 --primary-only --cache <dir>`, then
  cut the samples to the groups listed below. `Reference.run` gains an `env` pass-through
  (`Reference.run(..., env={...})`) so `CLEVERLY_HARNESS_RNG_PROBE` and the other step-0 variables
  reach the container.
- **Old harness (n1).** The old harness is the git blob `feb435e9`, read with
  `git show 572501b8:tests/canonical/study_harness.R` into a temp directory mounted over
  `/fixture/study_harness.R`. `63defdd8...9878` is the manifests' sha256 of that file, not a git
  object. The working file is never written over.

1. **Off-harness runners, current code.** Run each of the three current runners on 3 groups twice
   (1 core, 2 cores). Unseeded R seeds from the clock and PID, so the two runs see different RNG
   states. Different bytes: **stop and report** (B1).
2. **Seed probe for every harness runner** (47 directory runners, 6 root runners, 4 probes), with
   the new harness mounted from the work branch, on the **calibration groups** (the first group of
   each scenario, n3). Each prints `rng-probe: <runner> <id> untouched|consumed`. An all-
   `untouched` runner is deterministic, and the printed lines are its evidence. Blind spot,
   stated in `determinism.csv` and the docs: a draw inside a nested fork (a comparator's own
   `mclapply`) does not move the worker's `.Random.seed`; the full check covers it only for
   runners it selects, so every runner whose comparator forks internally goes to the full check too.
3. **Full check** for every runner that consumed or forks internally, and for the three in-place
   runners **after their new code exists** (checklist step 5, n2): 3 groups; old code at 1 and 2
   cores; new code with two different seeds files. All four outputs must match. A mismatch means
   seeding moves that study's numbers: **stop and report**; do not regenerate in RM39a1.
4. Record every line in `tests/canonical/harness_fixture/determinism.csv` (runner, groups, probe
   result, nested-fork flag, full-check sha256s, date, image ID).

### 3.9 Provenance (RM39a1)

| source | recorded | manifests | judgement and witness |
| --- | --- | --- | --- |
| `tests/canonical/study_harness.R` | `63defdd8...9878` (git blob `feb435e9`) | 45 (49 entries) | result-neutral: with no kill and no resume, the new harness writes the same bytes in the same order; seeding is neutral for each runner by `determinism.csv`. Witnesses: the fixture old/new test and the real-runner witnesses (3.10) |
| `ctmle3_oat/run_ctmle3_oat.R` | `13621c43...603a` | 1 | result-neutral: same fit and row; witness: old/new on 3 groups in its image; `determinism.csv` |
| `ctmle_selector/run_ctmle.R` | `d8567c5d...b486` | 1 | same; its own in-worker seed overrides the harness seed |
| `drtmle/run_drtmle.R` | `d3e38140...b885` | 1 | same; chunked scheduling fits each group from its own inputs |
| Dockerfiles | unchanged | -- | no row |

`tests/diagnostics/rm18_runtime/arms/*-manifest.json` also records the old harness hash; no test
gates it, and it needs no row. RM39a2 edits the harness and these runners again; it updates the
`current` column of these rows and extends each judgement. A study that merges between a1 and a2
and records the a1 harness hash needs its own a2 row. X15/X17: their in-flight runs use the old
harness and are covered by the `63defdd8` row (Q9). Before a1 merges, check X15/X17 for harness
edits; after it merges, they merge `origin/main` before their PRs (stacked-branch trap).

### 3.10 Tests (RM39a1)

**Where each test runs (n5).** CI installs no R (`.github/workflows/ci.yml`), and no fast test
runs `Rscript`. So every test of R behavior is **smoke tier**: `python -m
tests.canonical.harness_fixture.smoke` runs it in the `tmle3` image, one container at a time, and
writes committed LF outputs plus `fixture-manifest.json` (the sha256 of each input file and each
output, the image ID, the date). The fast tier then gates the evidence, not the behavior: it
asserts that `fixture-manifest.json` names the current sha256 of `study_harness.R`, both fixture
runners, the smoke driver and the `tmle3` Dockerfile (the image ID is recorded, not gated, rev-2
m6), and that each committed smoke output matches its recorded sha256 and its expected content
(for example, the kill-retry output equals the no-kill output). A harness edit without a fresh
smoke run therefore fails the fast tier. The Python halves (key fields, leaf paths, locks, exit
handling, seeds, canonicalization) are ordinary fast tests.

Fixtures: `tests/canonical/harness_fixture/fixture_runner.R` (named so the `*/run_*.R` glob does
not pick it up), 12 groups in two shapes (replicate-only and scenario+replicate). Controls:
`CLEVERLY_FIXTURE_KILL=<id>[,<id>]` and `CLEVERLY_FIXTURE_KILL_ATTEMPTS=<n>` (the fit kills its
own fork with `tools::pskill(Sys.getpid(), 9)` on its first n attempts, counted in `.kills`),
`CLEVERLY_FIXTURE_ERROR=<id>`, `CLEVERLY_HARNESS_STOP_AFTER=k`, `CLEVERLY_FIXTURE_HEAP_MB=m` (a
parent object of m MB), `CLEVERLY_FIXTURE_TRANSIENT_MB=<scenario>:<m>` (the fit allocates m MB
and frees it before it returns), `CLEVERLY_FIXTURE_PARENT_KILL=1` (the parent kills itself after
k checkpoints). The identity fixture draws no random numbers; `fixture_random_runner.R` draws
random numbers inside each fit for the resume test (Q5).

| test | tier | asserts |
| --- | --- | --- |
| every fit forks (B7) | smoke | each `.rds` records a `pid` different from the parent's, at 1 worker, at several workers, for one chunk, for a solo second attempt, and under a runner-owned `mclapply` with one core |
| kill and retry | smoke | one kill -> retried -> complete; output equals the no-kill run |
| prescheduled kill | smoke | under `preschedule = TRUE` a kill loses only the in-flight group; its slice's unstarted groups run in the loop |
| killed in the loop (B7) | smoke | a group first started in the loop, killed there (`KILL_ATTEMPTS=1`), is retried alone in a fork and completes; the container survives |
| killed twice (B7) | smoke | `KILL_ATTEMPTS=2`: exit 3; the message names the id and the memory line; the container is not killed |
| concurrency halves (B7) | smoke | after a kill, the next pass logs `floor(workers / 2)`; at one worker every fit still forks |
| no progress (n13) | smoke | a fixture control that makes a pass return without fitting (a `try-error` not from a fit) stops with `no progress` |
| stream retry (M12) | smoke | a kill in chunk 1 of a stream fixture is retried inside chunk 1; the halved count carries into chunk 2 |
| error is fatal | smoke | `CLEVERLY_FIXTURE_ERROR` stops the phase with the message; other workers stop at their next `_fatal` check; checkpoints kept; a resume clears `_fatal` and logs it (n8) |
| resume bit-identity | smoke | `STOP_AFTER=5`, resume, sha256 equals the uninterrupted run; for `study_fitter`, for `study_stream` across a chunk boundary, with the RNG-drawing fixture |
| stale markers | smoke | a resume after `STOP_AFTER` clears `.started` without counting kills |
| torn checkpoint | smoke | a truncated `.rds` is deleted and refitted |
| whole-container kill (Q-h) | smoke | `PARENT_KILL=1`: the driver logs the kill, re-invokes with `CLEVERLY_R_WORKER_CAP`, and completes from the checkpoints; a second parent kill stops with the message |
| memory: copy-on-write | smoke | with `CLEVERLY_FIXTURE_HEAP_MB` at 0, 500 and 1500, `private_after_gc` and `per_worker` rise and the chosen worker count falls |
| memory: transient peak (B6) | smoke | `TRANSIENT_MB=b:400` in scenario `b`: `peak_growth` of `b` exceeds 400 MB, `per_worker` is the sum of both terms, and `b` sets the per-worker MB. A metric that reads only private memory after GC would miss it |
| memory: plan | smoke | `study_worker_plan` arithmetic on fixed inputs, `memory.max = max` parsed as no limit, the worker cap, the override reason |
| run log | smoke | every field of 3.4.3 is present |
| complete-run old/new identity | smoke | old harness from `git show 572501b8:tests/canonical/study_harness.R` (blob `feb435e9`) vs new: identical bytes |
| real-runner witnesses | smoke | old vs new harness, 3 groups, identical bytes, for `tmle3/run_tmle3.R` (runner-owned `mclapply`) and `lmtp_regimes/run_study.R` (`study_stream`); old vs new runner for the three in-place runners |
| smoke evidence gate | fast | `fixture-manifest.json` matches the current input files and the committed outputs (above) |
| resume key | fast | each field changed alone changes `key12`, except the image ID, which refuses inside a leaf; every registered `StudyRecord` canonicalizes; the declaration hash is stable across processes; two `--output` values give one key (M11) |
| leaf files | fast | two runners in one scratch get distinct meta, seeds and checkpoint leaves (n4) |
| host lock | fast | a second driver on one key refuses; a dead holder's lock is removed (n11) |
| exit handling | fast (mocked `subprocess`) | 0, 3, 137 once (re-invoke with the cap), 137 twice (stop), other |
| Python reference scope | fast | a `python`-interpreter `Reference` gets no calibration, seeds or meta (M13) |
| cleanup | fast | a non-declared success deletes the key; a declared run keeps it and prints both paths (Q-g) |
| seeds | fast | range and mapping (3.7) |
| drift (M4) | fast | parse each 3.1 function definition (name to its matching brace, skipping strings and comments) from the harness and the three runners; texts identical |
| parity widening (M6) | fast | `RUNNERS` = `*/run_*.R` plus the six root runners, for the published-contract checks. `COLLECTORS` = every file that calls `study_collect` or `study_stream`, plus the three in-place runners, for the harness-contract checks. The source-hash check maps each root runner to the manifests of the studies whose `Reference.runner` names it (parsed from each study's `regenerate.py`) |
| RM19 wrapper (n9) | fast (existing) | `test_rm19_one_sided_increment_diagnostic.py` passes; `"returned no result"` stays in `run_drtmle.R` |
| existing artifacts | fast | unchanged; nothing in the summary step moves |

### 3.11 Files (RM39a1)

`tests/canonical/study_harness.R`; `ctmle3_oat/run_ctmle3_oat.R`, `ctmle_selector/run_ctmle.R`,
`drtmle/run_drtmle.R`; `tests/diagnostics/rm19_one_sided_increment/count_rounds.R` (sets
`CLEVERLY_R_NO_RETRY=1`; header comment); new `tests/canonical/harness_fixture/`
(`fixture_runner.R`, `fixture_random_runner.R`, `smoke.py`, outputs, `fixture-manifest.json`,
`determinism.csv`); `tests/canonical/regenerate.py` (all new Python goes here or under
`tests/studies/evidence/`, never a new `tests/canonical/*.py` module, because four manifests list
`regenerate.py` and a new import would open a provenance gap); `tests/canonical/declared_run.py`;
`Reference` fields `calibration_groups`, `worker_memory_mb`, `memory_override` and the `env=`
argument of `run` (Python, not gated); `tests/studies/evidence/seeds.py` (the `% 2**31` helper);
tests: `test_canonical_runner_parity.py`, `test_canonical_regenerate.py`, `test_declared_run.py`,
new `test_harness_fixture.py` (the smoke evidence gate), `test_harness_drift.py`;
`tests/canonical/provenance-revisions.md` (four rows); `docs/development/testing-strategy.md`
(resume, `--fresh`, cache locations, locks, cleanup, the declared-run audit cache, the memory log,
the automatic re-invocation, `.wslconfig`, the smoke command and when to rerun it);
`docs/development/method-benchmarking.md` (one sentence: a run resumes from checkpoints; its policy
text on failures changes only in a2); `docs/roadmap.md` (3.13); prose ledger.

### 3.12 Checklist (RM39a1)

0. Branch from `origin/main`. Check X15/X17 for harness edits.
1. Step 0.1 (off-harness runners, current code). Stop and report on any difference.
2. Harness functions (3.1, 3.2), `study_worker_plan`, calibration mode, the retry loop with the
   parent-fork rule and the no-progress guard, the stream retry.
3. Fixtures and the smoke; commit LF outputs; `fixture-manifest.json`.
4. Step 0.2 (seed probe) and step 0.3 for the harness runners selected by it; `determinism.csv`.
   Stop and report on any mismatch.
5. The three in-place runners and the RM19 wrapper; their old/new witnesses; the drift test.
6. Step 0.3 for the three in-place runners, on their new code (n2). Stop and report on any
   mismatch.
7. `regenerate.py` (scope by interpreter, seeds and meta per leaf, volume, `key12`, container and
   host locks, host cache, exit handling and the automatic re-invocation, the calibration run,
   `env=`, cleanup), `declared_run.py`.
8. Parity widening; provenance rows; `git ls-files --eol` on every added file.
9. Docs, row (3.13), prose ledger; ruff, mypy, the fast suite when the machine is free,
   `nox -s docs`. PR body: the determinism table, the memory smoke numbers (both calibration
   terms), the fork-cost measurement and the chosen chunk default.

### 3.13 Roadmap row (RM39a1 rewrites it)

Rewrite the RM39 section to the rev-3.1 contract, with one acceptance table per part (a1, a2, b) and
a status line. Corrections (rev-1 m12): the counts and rates go in `failure-accounting.csv` (Q4);
a killed group is retried once, then stops (Q7); the resume key of 3.6.2 (Q8); part (d) lists the
Q6 classes and the recorded classes; part (e) says "No study is regenerated, because the edits are
result-neutral; a runner that fails the determinism gate stops the row"; part (c) carries the
worst-case rules; the memory sizing; the three runners stay off the harness; stage-based
classification (B4); one word per term (section 2). On a1 merge its acceptance rows are marked
delivered; the section leaves the file when a2 and b merge (Q-d).

---

## 4. RM39a2: failure recording and summary accounting

### 4.1 Stage-based classification (B4; supersedes the namespace walk and Q-b)

- The harness provides `study_stage(label, expr)`. It evaluates `expr` under
  `withCallingHandlers(error = ...)`; any error signalled while inside the stage, including an
  error that `future::value()` re-signals and an error a package re-raises from its own
  `mclapply`, is re-signalled as class `c("study_fitting_failure", "error", "condition")` with the
  label, the original message and call. A `study_stage` call is the **declared comparator-fit
  stage**. Every error outside a stage is fatal.
- `study_fit_group` records a `study_fitting_failure` as a checkpointed failure record; anything
  else writes `_fatal`.
- Runner and adapter edits (gated, ledger rows; Q-f, M15). Each wraps the comparator-fit call,
  and only that call, in `study_stage`:

  | family | files |
  | --- | --- |
  | tmle3 | `tmle3/run_tmle3.R`, `tmle3_cvtmle/run_tmle3_cvtmle.R`, `tmle3_msm/run_study.R`, `tmle3_stratified/run_tmle3_stratified.R`, `tmle3_stratified_msm/run_study.R`: the stage replaces the re-signal wrapper |
  | ctmle (in place) | `ctmle3_oat/run_ctmle3_oat.R`, `ctmle_selector/run_ctmle.R`: the stage replaces the re-signal wrapper; a byte-identical copy of `study_stage`, checked by the drift test |
  | lmtp | `lmtp_crossfit_adapter.R`, `lmtp_competing_adapter.R`, `lmtp_held_survival_adapter.R`, `lmtp_mtp_adapter.R`, `lmtp_point_adapter.R`, `lmtp_policy_adapter.R`, `lmtp_weighted_glm_adapter.R` |
  | ltmle | `ltmle_regimen_adapter.R` |
  | point tmle | `tmle_point_adapter.R` and `tmle_continuous_point_adapter.R`, **identically**: `TestTheTwoPointAdaptersStayOneTranscription` in `test_canonical_runner_parity.py` requires the pair to agree outside the declared divergences, so the stage enters both with the same text |
  | multi-arm | `multi_arm_helpers.R` |
  | drtmle | `drtmle/run_drtmle.R` (in place, byte-identical `study_stage` copy), `drtmle_composite/run_study.R`, `drtmle_mar/run_study.R`, `drtmle_mar_multi_arm/run_study.R`, `drtmle_stratified/run_drtmle_stratified.R`, `multi_arm_drtmle/run_multi_arm_drtmle.R` |

  A runner outside these families (for example `npcausal_*`, `ltmle_few_cluster`, and survival
  runners whose comparator call is inline) keeps no stage, so every one of its errors stays fatal.
  Section 4.9 lists them with the reason (Q-i).
- Contract assertions stay outside the stage and stay fatal: `drtmle`'s propensity-bound stop,
  the join and truth assertions, `tmle_mar_attributable`'s checks, and `ltmle_few_cluster`'s
  warning promotion (Q-a).
- The limit (documented in the docs and the row): a bug inside the stage, such as a bad learner
  name or an invalid argument (m2), is recorded. It fails every group, so the systematic stop
  (4.2) catches it; an intermittent in-stage bug is limited by the declared bound. The PR body of
  every publishing run with failures diagnoses each distinct failure message (m2).
- Invalid rows (m3): after a fit, a non-finite `estimate`, `inference_estimate` or `std_error`,
  `std_error <= 0`, or `ci_lower > ci_upper` becomes a record of class `invalid_result`, kept
  separate so a reviewer sees it. Rows are built by runner code, so a transcription bug can show
  up here; the systematic stop catches a constant one.
- Probe runners declare no stage, so every probe error stays fatal (M3).
- Fixture cases: a `future` re-signal inside the stage (recorded), a `tryCatch` re-signal outside
  the stage (fatal), a runner `stop()` (fatal), a package argument error inside the stage
  (recorded; documents m2).

### 4.2 Systematic stop (Q2, M7)

Before each fit the worker reads the failure records of the first 20 groups in id order. When
every group holds one scenario (detected from the data), the prefix is per scenario; otherwise
it is overall. If all 20 failed, it writes `_fatal` with class `systematic` and the first
message. In-stage bugs that fail every group stop here.

### 4.3 Records and expansion (M7)

A failure record: `group_id, scenarios, replicates, attempt, class, stage, call, message, seed`.
The summary step expands it to every (implementation, scenario, estimand) cell the `StudyRecord`
declares for those scenarios and replicates. `tmle_cde` (one group, two collect keys) expands
correctly because the record carries both scenarios. A failure in one scenario of a multi-scenario
group costs every scenario of that group; the docs state it.

### 4.4 Declaration, artifacts and reconciliation

- `StudyRecord.failure_bound: Mapping[str, float]`, default empty = 0, `0 <= b <= 0.05`, declared
  before the run, never raised after it (Q3). Manifest `configuration.failure_bound` only when
  non-empty, tested "equal when declared, absent otherwise". New comparator studies are advised to
  declare 0.01 before their first run; at 0, one failure is a red cell until a re-declared run
  (rev-1 m3).
- `failures.csv` and `failure-accounting.csv`, each written and hashed only when non-empty (Q4).
  `failure-accounting.csv` carries per cell: counts and rates per implementation, the bound,
  `dropped_replications` (union for a paired cell), each leg's complete-case and worst-case value
  and its imputation, the gate result and a `reason` (`within bound`, `bound exceeded`,
  `worst case fails`, `failures not accountable`), and the descriptive informative-failure witness.
- `validate_replicates`: `successes + expanded failures == record.replicates`; success and
  failure ids cover `0..R-1` exactly; a short cell without `failures.csv` refuses.
- `paired_wide`: `tolerated_drops` removed; complete pairs; union drop reported.
- Gate (Q1): a cell is red when `failed > floor(bound * requested)` or any worst-case leg fails.
  Red, not refused.

### 4.5 Worst-case rules (B2, M1, m13, m14)

The complete-case verdict must pass, and each leg must pass under every candidate imputation of
its row. Legs are imputed independently.

| leg | candidates for the k failed values |
| --- | --- |
| indicator rates (coverage, rejection, simultaneous coverage, the efficiency control's disjunction) | every split j = 0..k as favourable and unfavourable |
| bias interval, standardized bias, paired mean difference | every split j = 0..k between the survivor min and max, with the margin's scale (SD, pooled SD) held at its complete-case value. For the negative-control `discriminated` union (`L > M` or `U < -M`), every candidate must pass on the side of the complete-case bias (m14) |
| RMSE ratio | monotone in each squared error, so the endpoint farther from the truth: j = 0 or j = k |
| subject-side SE ratio and efficiency ratios | the cross product: upper edge with the failed SE at the survivor max and the estimates at the survivor mean; lower edge with the failed SE at the survivor min and the estimates at each vertex split |
| spread slopes | every split plus the survivor mean |
| reference-side failures in `rmse_ratio`, `coverage_difference` | the reference best case: estimate = truth, covered = 1 |
| reference-side failures in `calibration_excess = abs(subject_ratio - 1) - abs(reference_ratio - 1)` (M1) | the attainable reference ratio range `[r_min, r_max]` from the vertex and mean candidates; the reference term takes `max(0, distance(1, [r_min, r_max]))`. For the bootstrap bound, one more candidate sets the reference's failed SEs to a common value (a one-dimensional root) so that its full-sample ratio is 1, or the closest attainable |
| the reference's own `performance-tests.csv` cells (truth gates, `reference_valid`) | the subject rules above (extremes), not the best case (m13) |
| study hooks: `scientific_failures` per-row audits, `extra_artifacts`, `reference_artifacts` (M3) | a missing row is a failing row. Each hook gate counts each failed group's missing rows as failing its audit and applies its own threshold. A hook that cannot count rows has gate `failures not accountable` (red) whenever a failure exists |
| families with no rule (necessity displacement, warning rate, fold policy, contraction ladders) | red, `failures not accountable` |

The vertex argument is exact for the point statistic and for t-type intervals; bootstrap
percentile intervals use the same enumeration, and the docs say so. Range-bounded imputation
assumes a failed value lies within the observed range; the bound limits that blind spot; the rate
and best-case rules need no such assumption. Complete-case pairing estimates the difference given
both succeeded; the rules bound its bias.

Cost (m10): a bootstrap leg costs (k + 2) x 10,000 resamples x R. At R = 5,000 and bound 0.05,
k = 250: about 1.26e10 index draws per leg. Run the candidates sequentially inside a cell with the
batched bootstrap (`inference.py:98-125`) to bound memory; cells run in parallel. Per-study
numbers go in the PR body; at the typical bound 0.01 and R = 2,000, k = 20 and the cost is 22
bootstraps per leg.

### 4.6 Red-cell ledger and renderers (M2)

`red_cells.findings` reads `failure-accounting.csv` when present and applies the gate as an extra
leg named `failure accounting`; the recomputed verdict then matches the committed `passed`, and no
`ValueError` is raised. The conclusion word for an accounting-red cell is `unaccounted`.
`_truth_measured`, `claims.py` and `document.py` render the reason. A fast test runs a synthetic
accounting-red study through `red_cells.findings` and requires an owner row, as for any red cell.

### 4.7 Docs (RM39a2)

`method-benchmarking.md`: replace `:30-31` and the `reporting` sentence at `:229-237` with the
bound rule; add the bound-0 consequence, the fallback ban (rev-1 m5), the stage rule and its limit,
the range assumption, the union drop, and the descriptive witness. `how-to-read.md` names the two
new artifacts.

### 4.8 Tests (RM39a2)

| test | asserts |
| --- | --- |
| recorded failure (fixture) | one in-stage error -> record with id, scenarios, class, message, seed; phase completes; summary step reports 1; bound 0 -> red, not refused |
| stage cases (4.1) | `future` re-signal recorded; outside-stage re-signal fatal; runner stop fatal; package argument error recorded |
| systematic stop | 20 failing groups -> stop, first message, class `systematic` |
| invalid rows | each kind -> `invalid_result` |
| accounting gate | `floor(b*R)` passes, `+1` red; removing the gate (monkeypatch) fails the test |
| worst-case mutation controls | each red under rev 3 and passing under the rev-1 rule: (1) a two-sided SE-ratio band broken through its upper edge; (2) an efficiency control broken at an intermediate split; (3) a bias cell that passes only because the SD-scaled margin grew; (4) an RMSE non-inferiority cell that passes only because reference failures sat at the extremes; (5) a coverage cell whose failures sit on misses; (6) a calibration cell that passes only because a reference failure sat at a spread extreme (M1); (7) a negative control whose candidates discriminate on opposite sides (m14) |
| hooks (M3) | a synthetic per-row audit hook with a failure is not a pass |
| no-rule family | red, `failures not accountable` |
| red-cell ledger (M2) | an accounting-red study routes through `red_cells.findings` |
| reconciliation | ids cover `0..R-1`; a missing `failures.csv` with a short cell refuses; the manifest hashes the two files iff they exist; `failure_bound` iff declared |
| existing tests | `test_method_evidence.py:185-194` artifact set; `TestPublishedVerdicts` and the recompute test read `failures.csv` when present; `test_evidence_framework.py:391` replaced |
| existing artifacts | every committed study recomputes byte-identically |

### 4.9 Per-runner classification table (B4.1)

The a2 PR body carries a table: runner (every `COLLECTORS` entry and the three in-place
runners), the file that holds its stage, comparator failures recorded (yes/no), why, and the
fixture probe per container family that shows it (a fitting error inside the stage is recorded; a
runner stop outside it is fatal). Expected: yes for every runner of the tmle3, ctmle, lmtp, ltmle,
point tmle, multi-arm and drtmle families of 4.1 (Q-f), including each runner that reaches the
stage through a sourced adapter; no for every other runner, with the reason "no declared stage;
every error fatal, as before RM39".

### 4.10 Provenance (RM39a2)

Update the four a1 rows' `current` column and extend their judgements. Add one row per recorded
hash of every other file edited in 4.1, each result-neutral with an old/new witness on 3 groups in
its image (Q-f, M15). Recorded-hash counts on `origin/main` at `572501b8`:

| file | distinct recorded hashes | manifests | note |
| --- | ---: | ---: | --- |
| five tmle3-family runners | 1 each | 1 each | |
| `lmtp_crossfit_adapter.R` | 3 | 14 | the two existing rows (`9ec0c76f`, `7f5d2b66`) get a new `current`; the third recorded hash needs a new row |
| `lmtp_competing_adapter.R` | 2 | 2 | the existing row (`c4f5d807`) gets a new `current`; one new row |
| `lmtp_held_survival_adapter.R`, `lmtp_weighted_glm_adapter.R` | 1 each | 1 each | |
| `lmtp_mtp_adapter.R` | 1 | 2 | |
| `lmtp_point_adapter.R` | 1 | 3 | |
| `lmtp_policy_adapter.R` | 1 | 4 | |
| `ltmle_regimen_adapter.R` | 2 | 11 | the existing row (`03f1b3d2`) gets a new `current`; one new row |
| `tmle_point_adapter.R` | 1 | 3 | |
| `tmle_continuous_point_adapter.R` | 1 | 2 | |
| `multi_arm_helpers.R` | 1 | 6 | |
| five harness drtmle runners | count at implementation | | |

Recount before editing, because a study merged after `572501b8` can add a recorded hash. A study
recorded with the a1 harness hash gets its own row.

---

## 5. RM39b: the Python phase

- `tests/studies/evidence/replication.py` `fit_replicates(keys, fit_one, *, n_jobs, checkpoint,
  implementation)`. Exception policy (Q6, B3):
  1. re-raise first: `CapabilityError`, `MethodConfigurationError`, `KeyboardInterrupt`,
     `SystemExit`, `MemoryError`, `TypeError`, `AttributeError`, `NameError`, `ImportError`,
     `AssertionError`, checked before any `ValueError` rule (the first two subclass `ValueError`);
  2. record: `DataError`, `LongitudinalError`, `numpy.linalg.LinAlgError`, `FloatingPointError`,
     `ZeroDivisionError`, `OverflowError`, and a plain `ValueError` or `RuntimeError` whose
     innermost traceback frame is in `numpy`, `scipy`, `sklearn` or `statsmodels`;
  3. everything else re-raises.
  m11 additions: the classifier runs **inside the worker**, because joblib re-raises in the parent
  with joblib frames innermost; a `raise X from e` chain is classified by its outermost exception
  `X` (the explicit chain is a deliberate translation), and `__context__` is ignored; a
  library-detected error caused upstream by `cleverly` (a scikit-learn `check_array` on a NaN) is
  classified by the detecting module, which is a known limit, so the systematic stop and the bound
  catch a constant cause and the docs state it.
- `CoverageStudy` (`src/cleverly/validation/simulation.py`): `run_replication` applies the same
  policy; an optional `checkpoint=` hook (`ReplicationCheckpoint` protocol: `load(replicate)`,
  `save(replicate, outcome)`). Numpydoc, changelog, user-guide validation page.
  `generate_property_rows(n_jobs=..., checkpoint=...)` and `run_cells` plumb the cache explicitly.
- Hand-rolled property loops route through `fit_replicates`; `replicate_row`/`control_row` take
  `failed`; each hand-rolled family declares a module-level `FAILURE_BOUND`;
  `property-failures.csv` only when non-empty; `require_complete` -> `require_accounted`; property
  verdicts apply 4.5.
- Systematic prefix: the first 20 replicates of every cell run first, then the rest
  (result-neutral: each replicate depends on its seed only).
- `zepid_cvtmle/run_zepid_cvtmle.py` (gated, `52208a9c...bdb`): a self-contained copy of the
  policy, one ledger row with an old/new witness in its image.
- The Python-phase cache uses a1's resume key, including the environment versions (m8).
- Byte identity of migrated modules: compare decompressed `python-rows` content or the final
  `replicates.csv.gz` (`mtime: 0`), on two studies at tiny counts against `main`.

---

## 6. Risks

- **The determinism gate fails for a runner** (likeliest: `ctmle3_oat` through sl3/origami folds,
  or an lmtp path through `future`'s seed). Then seeding moves that study: stop and report.
- **Calibration misses a heavier draw** within a scenario: the 1.25 factor, `MemAvailable` at
  sizing, the halving retry and the second-kill stop cover moderate error, and the log shows it.
- **Fork cost** of chunked scheduling at multi-GB parent heaps: measured in the smoke; the chunk
  default follows it.
- **Stage coverage** (a2): the tmle3, ctmle, lmtp, ltmle, point tmle, multi-arm and drtmle
  families record failures (Q-f). Each edit is a gated hash with a ledger row and a witness, about
  25 rows in all. A family outside that list stays fatal, which is the pre-RM39 behavior plus
  resume (Q-i).
- **Point-adapter pair** (a2): the stage must enter both point adapters with the same text, or the
  paired-adapter test fails.
- **Every fit forks** (a1, B7): a study whose fits ran in the parent at one core now pays one fork
  per group. The fork-cost smoke measures it, and chunking bounds it.
- **In-stage bugs** are recorded (m2); the systematic stop and the bound limit them, and the PR
  body diagnoses each distinct message.
- **Worst-case cost** at high k (4.5).
- **Volume lifetime**: removing `cleverly-cache` loses resumability, not results.
- **Nested forks** (n19, rev 3.2): a fit that forks internally (a comparator's own `mclapply`)
  puts its grandchildren's memory outside the calibration fork's `VmHWM`, so calibration
  undersizes that runner. A runner with the step-0 nested-fork flag declares
  `Reference(worker_memory_mb=...)` or a `memory_override` with its reason. The halving retry and
  the whole-container re-invocation remain the backstop.

## 7. Open questions for the orchestrator

Q-f, Q-g and Q-h are decided and folded in (4.1, 4.9, 4.10, 6; 3.6.1; 3.6.6). No open question
remains for RM39a1. One remains for RM39a2:

- Q-i. The families outside Q-f (npcausal, `ltmle_few_cluster`, survival runners whose comparator
  call is inline) stay all-fatal in a2. Q-a already keeps `ltmle_few_cluster`'s promoted warnings
  fatal. Add a stage for the others in a2 too, or leave them as a named follow-up?

## 8. Ordered delivery

1. RM39a1 (3.12), PR, CI, merge.
2. RM39a2 (section 4), from the new main; fixture extensions; provenance updates; PR, merge.
3. RM39b (section 5); PR, merge. The RM39 row leaves the roadmap.

## 11. Rev 3.2 (folded by implementer), from `RM39-plan-review-rev31.md`

These amend section 3 as implemented on `agent/beta-rm39a1`. Where this table and section 3
disagree, this table holds.

| finding | fix as implemented | PR |
| --- | --- | --- |
| M16 calibration has no shared driver | `study_calibrate(frames, ids, fit_one, seeds, declared)` in the shared block (drift test covers it): selects the first group of each scenario plus the declared groups, runs `study_calibrate_group` for each, writes `calibration.json` (`CLEVERLY_R_CALIBRATION`) and quits with status 0. Called from `study_fitter`, from `study_stream` on the first resident chunk, and from each in-place runner after it builds `groups`. `study_cores` returns 1 in calibration mode without reading a plan | a1 |
| n14 forked errors not raised | `study_fork` re-raises a `try-error` in the parent with its condition. Every pass of `study_retry` starts with `study_check_fatal`, which stops with the `_fatal` message (exit "other"). Smoke `error_fatal` covers the 2-worker path; a one-worker or solo error propagates from `study_fork` | a1 |
| n15 driver cannot read the worker count | the harness writes `key=value` lines to `CLEVERLY_R_STATE` (`/work/<leaf>.state`): `workers`, `reason`, `mem_available_mb` at plan time and before each pass, `reused` at startup, `stop` on any stop. The driver reads it after exit 137 and 3 | a1 |
| n16 cleanup wording | cleanup deletes the key directory `/cache/<slug>/<key12>` inside `cleverly-cache` (never the volume), and the default host scratch only (never a `--cache` directory), after the host lock is released. A declared run (`--keep-cache`, passed by `declared_run`) keeps both and prints both paths | a1 |
| n17 step-0 inputs and fork detection | inputs: 3 replicates per study from its own `draw_and_fit` (`determinism.py inputs`). Detection: grep of the runner and its sourced files, without the harness, the shared block, comments, the group dispatch `mclapply(groups` / `mclapply(seq_along(groups)` and `future::plan(future::sequential)`, for `mclapply`, `mcparallel`, `future` and `parallel =`; the flag goes in `determinism.csv`. On `572501b8` code no runner is flagged | a1 |
| n18 Windows liveness | `process_alive`: `OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION)` and `GetExitCodeProcess == STILL_ACTIVE` through `ctypes` on Windows (access denied counts as alive); `os.kill(pid, 0)` elsewhere; no psutil. Fast test with a finished child process | a1 |
| n19 nested-fork limit | section 6 below: a fit that forks internally puts its grandchildren's memory outside the calibration fork's `VmHWM`, so calibration undersizes it. A runner with the step-0 nested-fork flag declares `Reference(worker_memory_mb=...)` or `memory_override` with its reason. No runner is flagged today | a1 |
| n20 `CLEVERLY_R_NO_RETRY` untested | smoke case `no_retry`: with the switch, the first kill stops the run with "CLEVERLY_R_NO_RETRY=1 makes a kill fatal" | a1 |
| n21 resume key of a Python reference | a Python-interpreter reference keeps the one-container path (no calibration, seeds, meta, volume or container lock). Its `reference-results.csv` is reused only when the stamp `reference-results.csv.key` holds the same key: the host key (declaration, git state, n, replicates, Python versions), the runner, Dockerfile and extra files, the content of samples and truth, and the image ID | a1 |

Implementer notes (no finding):

- Two keys, not one. The host scratch is `runs/<slug>/<host12>`, where `host12` hashes the
  declaration, git state, n, replicates and Python versions: the samples do not exist before the
  Python phase draws them. The checkpoint leaf's `key12` adds the reference files, the harness and
  the content of samples and truth. The seeds file and the group-id list are functions of key
  fields, so they are not hashed separately.
- Two probes (`tmle_cde/probe_native_result2.R`, `tmle_mar_arm_indexed_cvtmle/probe_scale_workaround.R`)
  source the harness but fit inline. They never reach `study_calibrate` or `study_fit_group`, so
  the driver gives a runner without `study_fitter`, `study_stream` or `study_calibrate` no
  calibration run, and the harness edit cannot change their fits.
- `study_stream` refuses an archive whose replicates are not in increasing order across chunks,
  because the group id is the replicate.
- Containers on the resumable path run with `--init`, so a parent killed inside the container
  exits 137 (an R process with PID 1 ignores `SIGKILL` from inside its namespace).
- The fixture's kill controls take group ids; its smoke records facts in `smoke/results.json`.

## 10. Rev-3.1 changelog (rev 3 delta check)

| finding | fix | PR |
| --- | --- | --- |
| B6 calibration omits the transient peak | 3.1 `study_calibrate_group`: one fresh fork per group via `mcparallel`/`mccollect`; `VmRSS` at start, `VmHWM` at end before GC, private memory after GC; `per_worker = peak_growth + private_after_gc`; both terms in `calibration.json` and the log; the transient-peak smoke frees its allocation before returning | a1 |
| B7 `mclapply` runs in the parent at one worker or one element | 3.1 `study_parent_pid`, `study_fork`; `study_fit_group` forks itself when called in the parent, which covers the solo second attempt, a one-worker pass, a one-chunk pass and a runner-owned one-core `mclapply`; 3.5 rewritten; smoke tests "every fit forks", "killed in the loop", "killed twice" and "concurrency halves" corrected | a1 |
| M11 declaration hash moves with `--output`; canonicalizer raises | 3.6.2: hash the declared record without `artifacts`; primitives listed; `set`/`frozenset` to a sorted list; out-of-repository `Path` to its absolute path; tests for every registered record and for two outputs giving one key | a1 |
| M12 stream retry has no frames | 3.2: `study_stream` retries each chunk while it is resident and carries the worker count; `study_collect` only assembles for a stream; 3.4.1 stream calibration on the first chunk; smoke "stream retry" | a1 |
| M13 zEpid Python runner | section 3 scope paragraph: calibration, seeds, meta, volume and locks only when `interpreter == "Rscript"`; driver fast test | a1 |
| M14 Q-g and Q-h not in the body; halving cap | 3.6.1 declared-run audit cache, printed paths, progress file; 3.6.6 automatic re-invocation with `CLEVERLY_R_WORKER_CAP`; 3.1 `study_worker_plan(cap)`; smoke and driver tests | a1 |
| M15 Q-f not in the body | 4.1 family table (lmtp, ltmle, point tmle, multi-arm, drtmle added); point-adapter pair constraint; 4.9 expected table; 4.10 per-file recorded-hash counts and existing ledger rows; section 6 | a2 |
| n1 wrong blob | 3.8 and 3.10: `git show 572501b8:tests/canonical/study_harness.R`, blob `feb435e9` | a1 |
| n2 step order for the in-place runners | 3.12 step 6 runs their full check after their new code (step 5) | a1 |
| n3 probe groups, nested forks, env pass-through, inputs | 3.8: probe on the calibration groups; nested-fork blind spot stated and sent to the full check; `Reference.run(env=...)`; inputs via `--replicates 2 --primary-only --cache` | a1 |
| n4 per-runner input files collide | 3.6.2: `<leaf>.meta.json`, `<leaf>.seeds.csv`, passed by `CLEVERLY_R_META`, `CLEVERLY_R_SEEDS`; fast test | a1 |
| n5 R tests cannot run in CI | 3.10: every R-behavior test is smoke tier; the fast tier gates `fixture-manifest.json` against the current inputs and the committed outputs | a1 |
| n6 malformed-worker refusal on `results` | 3.2: the refusals test the assembled list | a1 |
| n7 stream id order | section 2 and 3.1: `g%09d`, `r%09d` | a1 |
| n8 leftover `_fatal` | 3.1 `study_startup` clears and logs it | a1 |
| n9 RM19 `count_rounds.R` | 3.3: keep `"returned no result"`; calibration ends with `quit(status = 0)`; the wrapper sets `CLEVERLY_R_NO_RETRY=1`; the RM19 test runs | a1 |
| n10 leaf coarser than the key | 3.6.1: `key12` hashes every key field except the image ID; exit table corrected | a1 |
| n11 host scratch: no lock, no cleanup | 3.6.4 `O_EXCL` host lock with a dead-holder rule; 3.6.1 cleanup rule | a1 |
| n12 `memory.max = max` | 3.1 `study_memory` parses it as no limit; smoke "memory: plan" | a1 |
| n13 no-progress pass | 3.5 guard; smoke "no progress" | a1 |

## 9. Rev-3 changelog (rev 2 re-review)

| finding | fix | PR |
| --- | --- | --- |
| B4 origin walk fatal behind `future` and runner re-signals | 4.1: stage-based classification with `study_stage`; seven runners declare a stage; the rest stay fatal; fixture cases for both re-signals; per-runner table 4.9; risk text corrected (section 6) | a2 |
| B5 copy-on-write omitted | 3.4.1: calibration in a forked child, `smaps_rollup` private memory after `gc(full = TRUE)`; heap-size smoke | a1 |
| M1 reference-side calibration excess | 4.5: attainable-range distance and the root candidate; subject SE-ratio cross product stated; RMSE ratio named; control (6) | a2 |
| M2 red-cell ledger raises | 4.6: accounting leg in `red_cells.findings`, `unaccounted`, renderers, test | a2 |
| M3 study hooks | 4.5 hook row: a missing row fails; probes run with no stage, so fatal; synthetic hook test | a2 |
| M4 drift test | 3.1 named shared functions; 3.10 byte-identical function-text test; `study_stage` in a2 joins it | a1 (a2) |
| M5 RNG grep | 3.8: `.Random.seed` probe per runner, full check for consumers and the three in-place runners | a1 |
| M6 `RUNNERS` widening | 3.10: `RUNNERS` + root runners for published-contract checks, `COLLECTORS` for harness checks, root-runner manifest mapping | a1 |
| M7 group key | 2 and 3.1: group ids from index or replicate; records carry scenarios and replicates; a2 expansion; per-scenario prefix only when detected | a1 (ids), a2 (expansion) |
| M8 volume, lock, `_meta.json` | 3.6: leaf keyed by the full resume key; deterministic container name as lock; `_meta.json` via the `/work` bind mount; cleanup rule | a1 |
| M9 calibration groups | 3.4.1: first group of every scenario, runner-declared heaviest, `worker_memory_mb` floor | a1 |
| M10 retry loop | 3.5: loop until done; halve after a kill; second attempt alone; stale markers cleared; `MemAvailable` per pass | a1 |
| m1 uint32 seeds | 3.7: `% 2**31`, edge test | a1 |
| m2 package argument errors counted | 4.1 limit stated, fixture case, PR-body diagnosis rule | a2 |
| m3 `invalid_result` | 4.1 kept as its own class, limit stated | a2 |
| m4 fatal latency | 3.2 `_fatal` marker checked before each fit | a1 |
| m5 drtmle preschedule | 3.3 chunked dynamic scheduling, fork cost measured | a1 |
| m6 image ID gate | 3.10: gate file hashes, record the image ID | a1 |
| m7 `published_keys` trap | 3.1: records via `list()` or one-line `data.frame` | a1 (a2) |
| m8 key: env versions, untracked files | 3.6.2 | a1 |
| m9 Q-b, Q-c, Q-e not in body | Q-b superseded by B4 (no namespace list remains); Q-c in 3.4.2; Q-e in 3.8 | a1, a2 |
| m10 worst-case cost | 4.5 numbers and batching | a2 |
| m11 Python classifier details | section 5 | b |
| m12 new helper module gap | 3.11: no new `tests/canonical/*.py` module | a1 |
| m13 reference's own cells | 4.5 row | a2 |
| m14 `discriminated` union | 4.5 row; control (7) | a2 |
| m15 split | section 0: a1, a2, b | -- |
| whole-container kill | 3.6.6 exit 137 message; Q-h | a1 |

---

## Orchestrator decisions (2026-10-07)

- Q1: at the default bound of 0, a failure gives a red cell, not a refused run. The red-cell
  rule routes it: diagnose, fix a genuine defect and re-run, or report it.
- Q2: yes. Stop the phase when the first 20 replicates of a cell all fail. Record the stop
  as a systematic failure with the first error message.
- Q3: the maximum declarable bound is 0.05, and the typical value is 0.01. The bound is
  declared before the run and is never raised after it.
- Q4: write separate failure files (`failures.csv`, only when a failure exists). The published
  schema stays unchanged.
- Q5: strict. Every replicate seeds itself from its declared seed. The resume test asserts byte
  identity on a fixture whose runner draws random numbers, so an unseeded draw fails it.
- Q6: re-raise, rather than record, these exceptions: CapabilityError, MethodConfigurationError,
  KeyboardInterrupt, SystemExit and MemoryError, and programming errors (TypeError,
  AttributeError, NameError, ImportError, AssertionError). A bug must never become a counted
  failure. Record only numerical and fitting failures. List the recorded classes explicitly.
- Q7: retry a killed worker once, automatically. A second kill marks the replicate incomplete,
  and the run stops with a clear message.
- Q8: `regenerate.py` resumes automatically from valid checkpoints whose declaration hash and HEAD
  match. It prints what it reused, and `--fresh` discards the checkpoints.
- Q9: implement RM39 now. X15's and X17's in-flight study runs continue under the current
  harness. The provenance-revisions rows cover their harness hashes when RM39 lands. The RM39 PR
  merges when it is ready and needs no study re-run.

## Orchestrator decisions (plan review, 2026-10-07)

- B1: keep the three runners (`run_ctmle3_oat.R`, `run_ctmle.R`, `run_drtmle.R`) off the harness.
  Give them per-replicate isolation and checkpointing in place, plus provenance-ledger rows. Do not
  regenerate studies. If an in-place edit cannot keep the runner-parity test passing without a
  regeneration, stop and report before implementing.
- B2: adopt the reviewer's worst-case rules:
  - rates: check every split j = 0..k of the failed replicates;
  - bias: hold the scale at its complete-case value;
  - spread statistics: check every split, plus imputation at the survivor mean;
  - reference-side failures in non-inferiority legs: use the reference's best case.
  Give each rule a mutation control.
- B3: record only an explicit list of failure classes.
  - Python: check the re-raise list before any `ValueError` rule, and judge a plain `ValueError`
    by the module that raised it.
  - R: record an error only when package code raised it. Runner code marks a stop as recordable
    on purpose; every other stop still halts the phase.
- M10: split the work into two PRs. RM39a covers the R phase and summary accounting. RM39b covers
  the Python phase, including a `CoverageStudy` checkpoint hook (M11). RM39a goes first.
- M1-M9, M12 and all minors: fix them as the review proposes. The RM39 roadmap row is already
  merged (#272), so its text corrections ride in RM39a: the "Do not regenerate" wording, and Q4, Q6,
  Q7 and Q8.
- Late addition (2026-10-07): R worker memory in RM39a. Size workers by measured per-worker peak
  (calibration or declared estimate) against the VM's actual memory; schedule dynamically
  (`mc.preschedule=FALSE` or chunking) so a kill loses only the fit in flight; report the VM limit,
  worker count and reason in the run log. Folded into 3.7.

## Orchestrator decisions (rev 2 questions, 2026-10-08)

- Q-a: keep the promoted `ltmle_few_cluster` warnings fatal. RM39 does not change which fits
  publish.
- Q-b: count the learner packages as recordable origins (SuperLearner, glmnet, sl3, origami and the
  other learners the images install) as well as each comparator package. Name them in one explicit
  allow-list, kept in a single place.
- Q-c: use the defaults 1.25 per worker and 0.85 of available memory, set in the harness. A runner
  may declare an override with a stated reason. A study does not have to declare them.
- Q-d: RM39b keeps the RM39 ID as part b. The RM39 row leaves the roadmap only when both parts
  have merged.
- Q-e: run the full determinism check on the three runners edited in place, and on every runner
  that draws random numbers (grep for set.seed, sample, sl3, origami, cvFolds and similar). Skip
  the runners shown to be deterministic, and list them with that evidence. Step 0 is a machine-heavy
  job, so it runs in the machine queue, never alongside a study.

## Orchestrator decisions (rev 2 re-review, 2026-10-08)

- Split into three PRs, in order:
  - RM39a1, resilience only. Every error is still fatal. It covers B5 memory sizing (calibrate in
    a forked child, read private memory from /proc/self/smaps_rollup, calibrate on the heaviest
    scenario per M9), dynamic scheduling, per-fit start markers, the killed-worker retry loop that
    lowers concurrency (M10), checkpoints and resume (M7, M8 keying and liveness), the int32-safe
    seeds (m1), and the step-0 determinism check by an empirical .Random.seed probe per runner
    (M5).
  - RM39a2, failure recording and summary accounting.
  - RM39b, the Python phase.
- B4: classify by stage, not by namespace, for every runner. An error raised while inside the
  declared comparator-fit stage is recordable. Every other error is fatal. The runner wraps the
  comparator call in a `study_stage` helper, which the harness provides; the in-place runners
  carry a byte-identical copy that the drift test checks. A bug inside the stage, such as a bad
  learner name, fails every replicate, so the 20-replicate systematic stop and the declared
  failure bound catch it. Document that limit. The tmle3 family and the ctmle runners get the
  helper and ledger rows. This lands in RM39a2.
- M1: add the reference-side worst case for the calibration-excess leg to the candidate set, with
  a mutation control.
- M2: red_cells.py must recompute verdicts including the failure accounting, not raise on it.
- M3: give every study hook a failure-accounting rule. A missing row is a failure and never a
  pass.
- M4: the drift test compares each shared function's text byte for byte.
- M6 and M7: resolve them as the review proposes.
- Fold Q-b, Q-c and Q-e into the plan body (m9), and fix all the minors.

## Orchestrator decisions (rev 3 questions, 2026-10-08)

- Q-f: yes. RM39a2 adds `study_stage` to the shared adapters for lmtp, ltmle, point tmle,
  multi-arm and drtmle, so those families record fitting failures. Each edit gets its ledger row.
  The user's request is that no comparator family loses a run to a single fitting failure.
- Q-g: keep a declared run's cache until its PR merges, for audit, then delete it. Record the cache
  path in the progress file. It is never committed.
- Q-h: yes. After a whole-container kill (exit 137), `regenerate.py` re-invokes the container once,
  automatically, with half the workers, and logs it. A second kill stops the run with the message.

## Orchestrator decision (rev 3.1 question, 2026-10-08)

- Q-i: RM39a2 gives every runner that calls a comparator a stage: npcausal, `ltmle_few_cluster`,
  and the survival runners that call the comparator inline. `ltmle_few_cluster`'s promoted
  warnings stay fatal under Q-a: they are raised outside the recordable class, or marked
  non-recordable explicitly, with a test. No comparator runner is left all-fatal.
