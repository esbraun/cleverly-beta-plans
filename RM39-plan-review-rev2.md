# RM39 plan review, rev 2

Reviewer: focused re-review subagent, 2026-10-07. Read against `origin/main` at `572501b8` (fetched and
detached in `cleverly-tmle-beta-rrunner`, nothing edited). Inputs: AGENT-BRIEF.md,
RM39-plan-review.md (rev-1 review), RM39-plan.md (rev 2 with all three decision sets),
_rm39_plan_rev1.md.

Code read: `study_harness.R`; all `study_collect` callers (mclapply/stream call sites, key and
`expected` arguments, worker-count sources); the three off-harness runners and their two
Dockerfiles; every runner-level `tryCatch`/`withCallingHandlers`; `regenerate.py`;
`declared_run.py`; `comparison.py`, `performance.py`, `inference.py` (bias verdict, bootstrap),
`pairing.py`, `schema.validate_replicates`, `seeds.stream_seed`, `red_cells.py`;
`test_canonical_runner_parity.py`, `test_study_provenance.py`, `test_method_evidence.py` (hash
gate); `provenance-revisions.md`; `CoverageStudy.run_replication`; `method-benchmarking.md`
:26-34 and :225-240.

Probes. All were tiny: one container at a time, `-m 1g` or `-m 2g`, and no tests run. Scripts are in
`%LOCALAPPDATA%/Temp/rm39probe/`.

| probe | image | result |
| --- | --- | --- |
| `lmtp_future.R` | `cleverly-lmtp-crossfit:1.5.4` | `lmtp` 1.5.4 fits inside `future::future()` and collects with `future::value()` in `cf_density_ratios`, `cf_sdr`, `cf_tmle`, `lmtp_survival` |
| `origin.R` (the rev-2 classifier, sections 3.3.1-3.3.3) | same | see B4 |
| `cow.R` | `cleverly-drtmle-reference:538a3a2` | see B5 |
| `worst_case.py` (numpy, scipy) | local venv | see section 3 |

Severity counts: **2 blockers, 10 majors, 15 minors.** The blockers are new in rev 2. They are
numbered B4 and B5 so they do not collide with the rev-1 B1-B3.

---

## 1. The 27 prior findings

| finding | rev-2 fix | status | residual |
| --- | --- | --- | --- |
| B1 runner moves fail the source gate | 3.8 in place, no `source()` | **resolved in approach** | drift test weak (M4), Q-e scope unsound (M5), `RUNNERS` widening breaks tests (M6) |
| B2 imputations not worst case | 4.3 candidate sets | **partly** | rates, bias with a fixed scale, and spread are correct (section 3). The reference-side calibration excess is wrong (M1). Study hooks have no rule (M3) |
| B3 bugs counted as failures | 3.3 origin walk; 6 Python rules | **partly** | real fitting failures are fatal for about 22 runners (B4). Argument-validation bugs are still counted (m2) |
| M1 body vs decisions | folded | **resolved for the rev-1 decisions** | rev-2 decisions Q-b, Q-c and Q-e are not yet in the body (m9) |
| M2 failure unit | 2, 3.1 group key | **partly** | the worker cannot know the key; `tmle_cde` breaks "group = collect key" (M7) |
| M3 retry, systematic stop | 3.6 | **mostly** | the retry pass must iterate and should lower concurrency (M10); fatal-stop latency (m4) |
| M4 checkpoint collision | 3.5 namespace | **resolved** | the volume is keyed by slug only (M8) |
| M5 stale key, unkeyed caches | 3.5 | **partly** | the lock cannot test liveness across containers; Python venv versions are missing (M8, m8) |
| M6 persistent cache, declared resume | 3.5 | **mostly** | the slug-keyed volume conflicts with the HEAD-keyed host cache (M8) |
| M7 per-runner resume identity, seed source | 3.4, 5.3 | **partly** | seed range bug (m1); grep cannot find package-internal RNG use (M5) |
| M8 evidence tied to bytes | 5.2, 5.4 | **mostly** | an image ID cannot be a fast-tier gate (m6) |
| M9 existing tests | 5.5 | **partly** | widened `RUNNERS` breaks three tests (M6); `red_cells.py` is missing (M2) |
| M10 split | two PRs | **resolved** | a finer split is advised (m15) |
| M11 `CoverageStudy` checkpoint | 6 | **resolved** (RM39b) | -- |
| M12 recording | 4.1 | **resolved** | consumers of `passed` are missing (M2) |
| m1 inventory | 1.1 | resolved | -- |
| m2 `python-rows` bytes | 3.5, 6 | resolved | -- |
| m3 bound-0 red | 4.1 | resolved | -- |
| m4 other invalid rows | 3.3 `invalid_result` | resolved | it bypasses the origin rule (m3) |
| m5 fallbacks | 3.3 | resolved | -- |
| m6 bind-mount I/O | 3.5 volume | resolved | how Python writes `_meta.json` into the volume is unspecified (M8) |
| m7 witness power | 4.4 | resolved | -- |
| m8 paired union | 4.2, 4.3 | resolved | -- |
| m9 `--skip-reference` | 3.5 | resolved | -- |
| m10 X15/X17 | 3.9 | resolved | -- |
| m11 fixture separation | 5.1 | resolved | -- |
| m12 row text | 8 | resolved as a plan | -- |

---

## 2. Blockers

### B4. The origin rule makes real fitting failures fatal for about 22 runners, and the plan does not say so

- **Location:** 3.3.1-3.3.3, 3.8, section 11 ("Origin classification gaps" calls it an edge case),
  row part (a).
- **Evidence (probe `origin.R`, the rev-2 walk run in the lmtp image):**

  | case | origin found | rev-2 outcome | correct outcome |
  | --- | --- | --- | --- |
  | learner error inside `lmtp_tmle` (cross-fit) | `future` (`value.list`) | fatal (unlisted namespace) | recordable |
  | `future::value(future::future(stop(...)))` | `future` | fatal | depends on the inner origin |
  | runner `stage()` re-signal of an `lmtp` error | `R_GlobalEnv` (`value[[3L]]`) | fatal | recordable |
  | runner `stop()` | `R_GlobalEnv` | fatal | fatal |
  | runner `glm` with a missing column | `R_GlobalEnv` | fatal | fatal |
  | `lmtp_tmle(outcome_type = "bogus")` (runner bug) | `lmtp` | **recordable** | fatal (m2) |

  - **future.** `lmtp` 1.5.4 fits every fold inside `future::future()` and collects the folds with
    `future::value()`, which re-signals the condition from the `future` namespace. The original
    frames are gone. Fifteen runners call `study_version("lmtp")`: the five root lmtp runners,
    the `lmtp_*` runners, `stochastic_regimes` and `weighted_lmtp_ltmle`. With the allow-list in
    3.3.3 (`lmtp`, `ife`, `origami`), every lmtp fitting failure is fatal. Adding `future` to the
    allow-list is not a fix. In the probe, a bad learner name (a runner bug) also surfaced with
    origin `future`.
  - **tryCatch re-signal.** Seven runners wrap the comparator call in a `tryCatch(error = ...)`
    that calls `stop(sprintf(...), call. = FALSE)` from runner code:
    `tmle3/run_tmle3.R:80-86`, `tmle3_cvtmle:100-103`, `tmle3_msm:29-37`,
    `tmle3_stratified:104-109`, `tmle3_stratified_msm:35-40`, `ctmle3_oat/run_ctmle3_oat.R:83-91`
    and `ctmle_selector/run_ctmle.R:98-108`. The exiting handler unwinds the stack before the
    harness's calling handler sees anything. So the origin is always `R_GlobalEnv`, and the
    outcome is fatal.
  - The two baked ctmle runners are edited in place (3.8), yet 3.8 does not say whether their
    re-signal stays. If it stays, the in-place edit records nothing.
- **Effect:** these failures are fatal, which is the safe direction. But RM39a then delivers
  per-fit failure isolation to about half the runners, and it claims all of them. Kill retry,
  checkpoints and resume still help every runner, and they cover the X15 loss.
- **Remediation (needs an orchestrator decision before implementation):**
  1. Add a per-runner column to 1.1, "comparator failures classifiable: yes/no, why", from a
     fixture probe per container family. Do not derive it from reading the code.
  2. Choose one option for each family:
     - (a) Accept fatal in RM39a, and state it in the row, the docs and the PR body.
     - (b) For the tmle3 family and the two ctmle runners, replace the runner `stage()` with a
       harness helper `study_stage(label, expr)`. The helper classifies at signal time with an
       inner `withCallingHandlers` and re-signals a `study_fitting_failure` or a fatal class.
       Each harness runner then gets a gated ledger row and a byte-identity witness, so the
       ledger grows by five rows.
     - (c) For lmtp, classify inside the future. Neither `globalCallingHandlers` nor an outer
       handler can see a condition that `future` catches. The only routes are a
       comparator-specific hook or "fatal".
  3. Add fixture cases for a `future` re-signal and a `tryCatch` re-signal, with the expected
     outcome stated.
  4. Correct the section 11 risk text. This is the common case, not an edge case.

### B5. The memory sizing omits the copy-on-write copy of the parent heap in every forked worker

- **Location:** 3.7.1 (per-worker memory = peak minus the shared baseline, measured in-process
  with `CLEVERLY_R_CORES=1`).
- **Evidence (probe `cow.R`):** the parent holds a 4,000-group `split()` list of 58 MB, with 128 MB
  of private heap. A forked child does one small fit:

  | child action | child private memory | child `VmHWM` |
  | --- | --- | --- |
  | small fit, no full GC | 3 MB | 118 MB |
  | the same fit, then `gc(full = TRUE)` | **99 MB** | 118 MB |

  R's garbage collector writes mark bits into every live object's header. In a forked child,
  that dirties and copies nearly the whole parent heap. `VmHWM` does not move, because shared
  pages already count in RSS. So neither an in-process peak nor a child `VmHWM` can see the
  copy. Every real fit runs several collections. Each worker therefore costs about the fit
  growth plus the parent's R heap. For `known_mechanism_drtmle`, that heap is the multi-GB
  `samples` plus `groups`. The `run_drtmle.R:115-116` comment already records the same cost
  ("thousands of expensive forks of the multi-gigabyte shared input frame"). The rev-2 formula
  under-provisions by about the parent heap per worker in exactly the case that motivated 3.7.
- **Remediation:**
  - Run the calibration in a forked child through the same `mclapply` path as the real run. Use
    2 groups, `mc.cores = 2` and `mc.preschedule = FALSE`.
  - Read the child's `Private_Dirty + Private_Clean` from `/proc/self/smaps_rollup` at fit end,
    after a `gc(full = TRUE)`. Use that value as the per-worker cost, not `VmHWM - baseline`.
  - Alternatively, use the conservative bound: per-worker = fit growth + parent private heap.
  - Add a fixture case with a large parent `groups` object, and assert that the chosen worker
    count falls as the parent heap grows.
  - Measure the per-fork copy time with `preschedule = FALSE` at the largest parent heap (see m5).

---

## 3. B2 spot checks (`worst_case.py`, R = 200, k = 4, survivors N(0, 1))

| rule | check | result | verdict |
| --- | --- | --- | --- |
| spread: maximum SD at a vertex split | candidates vs 200,000 random box points | candidate max 1.06395 >= search max 1.05818 | correct |
| spread: minimum SD at the survivor mean | same | candidate min 0.957426 <= search min 0.957451 | correct (it is the stationary point of a convex function) |
| bias interval endpoints with the scale held | all 2^k vertices vs j-splits vs search | upper 0.262088 = 0.262088 >= 0.259111; lower -0.243182 = -0.243182 <= -0.239218 | correct. The upper endpoint is convex and the lower is concave, so the extremes sit at vertices and symmetry reduces them to j |
| holding the scale matters | biased survivors (+0.21), k = 12, margin 0.25 SD, j = 0 | held margin 0.2418: fail. Floating margin 0.2829: **pass** | the rule is needed, and the mutation control (3) is real |
| rates | every split j = 0..k | exact for any rule on the count | correct |
| **reference-side calibration excess** | reference SE near 1; candidates (splits, mean) x (SE at min, max) | candidates span [0.947, 1.023] around 1. Minimum `|ratio - 1|` is **0.0214** over the candidates and **0.0000** over the box | **wrong** (M1) |

---

## 4. Majors

### M1. The reference-side worst case for `|ratio - 1|` terms is not in the candidate set

- **Location:** 4.3, the row "reference-side failures ... for its SE leg, the spread rule above on
  the reference side". The calibration leg is `comparison.py:207-215`.
- **Evidence:** `calibration_excess = |subject_ratio - 1| - |reference_ratio - 1|`. The worst case
  for the subject is the *best-calibrated* reference, which minimizes `|reference_ratio - 1|`.
  That point is interior whenever the achievable reference ratio range contains 1. The spread
  candidates reach only the range's ends. In the spot check, they understate the subject's excess
  by 0.0214, which is 43% of the default `calibration_noninferiority = 0.05`, with k/R = 2%.
  A reference failure can therefore turn this leg green. That breaks "no gain from a failure".
- **Remediation:**
  - For the reference term, compute the attainable reference ratio range from the vertex and
    mean candidates. Set the term to `max(0, distance(1, [r_min, r_max]))`.
  - For the bootstrap bound, add one candidate that sets the reference's failed values so that
    its full-sample ratio equals 1 (a one-dimensional root over a common imputed SE or spread),
    or the closest attainable value.
  - State explicitly that the subject-side SE-ratio legs use the cross product. The upper edge
    takes the SE at the maximum and the estimates at the survivor mean. The lower edge takes the
    SE at the minimum and the estimates at a vertex.
  - Name the RMSE ratio in the table. It is monotone in each squared error, so the worst case is
    the endpoint farther from the truth, which j = 0 or j = k covers.
  - Add mutation control (6): a calibration cell that passes only because a reference failure
    sat at a spread extreme.

### M2. The red-cell ledger and the verdict renderers break on an accounting-only red cell

- **Location:** 4.1 ("`passed` takes the accounting gate; the reason lives in
  `failure-accounting.csv`"); 5.5 omits these files. Rev 1 named this risk in its section 7;
  rev 2 dropped it.
- **Evidence:** `red_cells.py:637-644` recomputes each paired verdict from the committed leg
  endpoints with `comparison_verdict`. It **raises** `ValueError` when the result disagrees with
  the committed `passed`/`comparison_conclusion`. An accounting-red cell has passing endpoints and
  `passed = False`, so the red-cell ledger cannot route it. Q1 relies on that route ("The red-cell
  rule routes it"). Truth rows use `_truth_measured`, which carries no reason. `document.py:132`
  and `claims.py` render conclusions. The plan does not say which `comparison_conclusion` an
  accounting-red cell publishes.
- **Remediation:**
  - Make `red_cells.findings`, `claims` and `document` read `failure-accounting.csv` when it
    exists, and apply the gate as an extra leg with its own name ("failure accounting").
  - Define the conclusion word, for example `unaccounted`.
  - Add a fast test with a synthetic accounting-red study through `red_cells.findings`, and give
    it an owner row as for any red cell.

### M3. The study hooks have no accounting rule

- **Location:** 4.3 "families with no rule" lists only property families, which are RM39b.
- **Evidence:** five studies define `scientific_failures`
  (`canonical_drtmle.py:545`: per-row score audit and solver health). Ten define
  `extra_artifacts`/`reference_artifacts`. Four run a `PROBE_RUNNER` over the same samples.
  A per-row audit reads only the rows that exist, so a failed fit cannot fail it, and it reads as
  a pass. A probe runner under the new harness either records its own failures, with no artifact
  to receive them, or a hook that expects every replicate fails on a short probe file.
- **Remediation:**
  - When any failure exists, mark every hook-derived gate `failures not accountable` (red) unless
    the hook declares an accounting rule.
  - Run probe runners with an empty allow-list, so any probe error stays fatal, as today.
  - State both in 4.3, and add a fast test with a synthetic hook.

### M4. The drift test between the four copies is not a real drift test

- **Location:** 3.8 (marker strings), section 11 ("catches structural drift only").
- **Evidence:** pinning the skip-list words, the column names and the file names passes when the
  classifier walk, the retry loop or the kill counter differ in logic. Those are the parts a later
  harness fix would change. This is the failure the parity-module docstring records ("a fix
  landed in the copy the author happened to be in").
- **Remediation:**
  - Make the shared code a set of named R functions (`study_classify`, `study_checkpoint_write`,
    `study_retry`, and so on) defined verbatim in the harness and in each of the three runners.
  - The test parses each named definition from the four files and asserts byte-identical text
    per function.
  - A runner-specific difference must be an argument, not an edit. This keeps the "no
    `source()`" rule and makes drift impossible without a failing test.

### M5. Q-e's grep scope cannot find RNG use inside packages

- **Location:** decision Q-e; 3.4; 5.3; step 0.
- **Evidence:** `lmtp` fits inside `future::future()` (probe). `SuperLearner` draws its CV folds
  with `sample`, and `cv.glmnet` draws `foldid`. None of these appears in a runner's text. The
  harness header claims "deterministic learners", and the parity docstring says the three
  off-harness runners "consume randomness". Q-e also says "skip the runners shown to be
  deterministic, and list them with that evidence". A grep miss is not that evidence.
- **Remediation:** run an empirical RNG-consumption probe per runner as the screen. An env var
  `CLEVERLY_HARNESS_RNG_PROBE=1` makes `study_fitter`/`study_stream` compare `.Random.seed`
  before and after one fit and print the result. This is one group per runner, so it is cheap.
  - A runner whose state did not move is deterministic, and the printed line is its evidence.
  - A runner whose state moved goes to the full 3-group determinism check.
  - Keep the three in-place runners in the full check.
  - Run the screen in the machine queue, as Q-e says.

### M6. Widening `RUNNERS` as written breaks three parity tests

- **Location:** 5.5, row 1.
- **Evidence:** `RUNNERS` parametrizes four checks (`test_canonical_runner_parity.py:124-199`).
  - The probes (`probe_scale_workaround.R` ×3, `probe_native_result2.R`) have no
    `if (length(args) != 3) stop(` and no published row with `inference_scale`, so
    `test_the_runner_takes_the_three_paths...` and `test_the_published_row_is_the_declared_schema`
    fail.
  - The root runners live in `tests/canonical/`, so
    `test_every_file_a_runner_sources_is_hashed_by_its_own_manifest` reads
    `tests/canonical/manifest.json`, which does not exist. Each root runner serves one or more
    studies (`categorical_ltmle_runner.R` serves three).
- **Remediation:** keep `RUNNERS` for the published-contract tests and add the root runners to
  it. Add a separate `COLLECTORS` list (every file that calls `study_collect`/`study_stream`)
  for the harness-contract checks. For the source-hash test, map each root runner to the
  manifests of the studies whose `Reference.runner` names it.

### M7. The worker cannot know the group key, and "group = collect key" is false for one runner

- **Location:** section 2 ("group = its `study_collect(key=...)` key"); 3.1 ("reads the key columns
  from each group's first row"); 3.6 ("registers `groups`, `fit_one` and the key columns").
- **Evidence:**
  - `study_fitter(groups, fit_one, progress_every)` and
    `study_stream(path, fit_one, expected, chunk_lines)` receive no key. The key reaches only
    `study_collect`, after every worker has run.
  - The first row of a replicate-only group carries one scenario, so it mislabels the group.
  - `tmle_cde/run_study.R:63-74` splits by `replicate` but collects on `c("scenario","replicate")`
    with `expected = 2L * length(groups)`. One group yields two collect keys.
- **Remediation:**
  - Name checkpoints by the group's identity: `names(groups)[index]` or the index for
    `study_fitter`, and the replicate for `study_stream`.
  - Put `unique(frame$scenario)` and `unique(frame$replicate)` in each failure record, and let the
    summary step expand from those values.
  - Define the systematic prefix per scenario only where every group holds one scenario, and
    detect that from the data.
  - Fix the section 2 definition.

### M8. The cache, volume and lock design is inconsistent and can lose a declared run's progress

- **Location:** 3.5 (the "Directory", "Start-up", "Storage" and `regenerate.py` bullets).
- **Evidence:**
  - The host cache is keyed by slug, declaration hash and HEAD. The volume
    `cleverly-cache-<slug>` is keyed by slug only, and its checkpoint subpath
    `<runner-stem>__<output-stem>` is the same for every run of a study. A smoke run and a
    declared run share it. After a new HEAD, every run refuses until `--fresh`, and a
    `--fresh` smoke run wipes a crashed declared run's checkpoints (hours of fits).
  - `_lock` holds "PID + host". Container PIDs are namespace-local and the hostname is the
    container ID, so a new container cannot tell whether a lock is live.
  - "`_meta.json` (written by Python)" into a named volume needs a container step, and the plan
    does not specify it.
- **Remediation:**
  - Key the volume subpath by the full resume key:
    `/cache/<slug>/<declaration-hash>-<HEAD12>/<runner-stem>__<output-stem>/`. A new key then
    starts fresh automatically, and refusal is reserved for same-key mismatches (image ID,
    dirty-file hashes). `--fresh` then deletes only its own key.
  - Use a deterministic container name, `docker run --name cleverly-<slug>-<key12>`, as the lock.
    Docker refuses a second container of that name, and `--rm` releases the name on exit.
    Alternatively, take a host-side lock in the driver.
  - Write `_meta.json` and `seeds.csv` through a one-shot helper container. State a volume
    cleanup rule.

### M9. Calibrating on the first two groups does not find the heaviest fit

- **Location:** 3.7.1.
- **Evidence:** groups in key order start with the first scenario. Studies with scenario-specific
  sample sizes, horizons or learner sets have their heaviest fit elsewhere. Section 11 names
  "rare large draws" but not scenario differences.
- **Remediation:** calibrate on the first group of every scenario and take the maximum. A runner
  may declare its heaviest scenario. Keep `worker_memory_mb` as a floor.

### M10. The retry pass leaves first-time kills unretried, and it retries at the concurrency that just failed

- **Location:** 3.6.
- **Evidence:**
  - Groups from a killed prescheduled slice were never started, so their first attempt happens
    in the retry pass. If one is killed there, its `.kills` is 1, no further pass runs, and it is
    neither complete nor "killed twice". Q7 promises it a retry.
  - The retry uses "the memory-sized worker count". After an OOM kill, that count has just been
    shown to be too high (X15: 7 of 12 workers).
  - On resume, stale `.started` markers from a crashed container would count as kills.
- **Remediation:**
  - Loop the retry pass until every group has an `.rds` or `.kills == 2`.
  - Halve the worker count after any kill. Use one worker for a second attempt.
  - At start-up, clear stale `.started` markers without counting them, and log that.
  - Log `MemAvailable` before each pass.

---

## 5. Minors

| id | location | finding | remediation |
| --- | --- | --- | --- |
| m1 | 3.4 | `stream_seed` returns `generate_state(1)[0]`, a uint32 up to 2^32-1 (`seeds.py:79`). R's `set.seed` takes a signed 32-bit integer, so about half the seeds raise "supplied seed is not a valid integer". That error is raised in harness code, so it is fatal | Map the seed into [0, 2^31-1] in Python, and test the mapping |
| m2 | 3.3 | Package argument validation turns a runner bug into a counted failure. In the probe, `outcome_type = "bogus"` had origin `lmtp`. Q-b's broad learner allow-list widens this. The systematic stop catches only constant bugs | State the limit in the docs and the plan. Add a fixture case. In `failure-accounting.csv`, require that each distinct failure message is diagnosed in the PR body before publication |
| m3 | 3.3 `invalid_result` | Rows are built by runner code (for example `sqrt(covariance[...])`, `run_drtmle.R:67-71`), so a runner transcription bug that yields NaN is recorded, not fatal | State it, and keep `invalid_result` as its own class so a reviewer can see it |
| m4 | 3.2 | Under a runner-owned `mclapply`, "a fatal error stops the phase" happens only after every group finishes | Have the worker write a `_fatal` marker, and check it before each fit, as for the systematic marker |
| m5 | 3.7.2 | Moving `run_drtmle.R` to `preschedule = FALSE` contradicts its recorded reason (`:115-116`). With B5, every fork copies the parent heap again | Measure the per-group fork-plus-copy overhead in the smoke. Consider chunked dynamic scheduling (chunks of g groups with `preschedule = FALSE`) |
| m6 | 5.2 fixture gate | A CI fast test cannot read a local image ID, and IDs differ across machines | Gate the file hashes (harness, fixture runner, Dockerfile). Record the image ID as provenance only |
| m7 | 3.8 | `published_keys` (`test_canonical_runner_parity.py:96-116`) takes the first line-final `data.frame(` up to the next `stringsAsFactors`. An inline failure-record `data.frame(` without `stringsAsFactors` placed before the published row merges both argument lists and fails the schema test | Build failure records with `list()` or `data.frame(..., stringsAsFactors = FALSE)` on one line. Add a note in the plan |
| m8 | 3.5 key | The Python-phase key lacks the environment versions (python, numpy, scipy, pandas, scikit-learn, as in the manifest's `generated_with.subject`). The clean-tree flag must include untracked files | Add both to the key |
| m9 | body vs decisions | Q-b (one allow-list in one place, learners included) conflicts with per-study `Reference(failure_namespaces=...)`. Q-c (a runner may override the factors with a reason) is not reflected. Q-e scope conflicts with 5.3 and step 0 ("47 + 3 + 6 + probes"). The allow-list is no gated source, yet it decides which errors publish as failures | Fold in all three. Keep the allow-list as one Python constant passed by env var. Record it in `failure-accounting.csv` (or the manifest configuration) only when a failure exists |
| m10 | 4.3 cost | Each bootstrap leg costs (k+2) x 10,000 resamples x R (`registry.py:37`). At R = 5,000 and bound 0.05, k reaches 250 | Give per-study numbers. Run the candidates sequentially within a cell (batched bootstrap, `inference.py:98-125`) to bound memory |
| m11 | 6 (RM39b) | joblib re-raises a worker exception in the parent with joblib frames innermost, so the classifier must run inside the worker. `raise X from e` chains need a rule. A scikit-learn `check_array` ValueError on a NaN from a cleverly bug is classified by the module that detected it, not the module that caused it | State all three in section 6 |
| m12 | 7 files | `test_study_provenance.py` walks study modules into non-framework `tests/` modules. Four manifests list `tests/canonical/regenerate.py`. A new helper module imported by `regenerate.py` (for example `tests/canonical/checkpoint.py`) opens a gap in those four studies | Put new Python code in `regenerate.py` or under `tests/studies/evidence/` |
| m13 | 4.3 | The plan does not say which rule the reference's own `performance-tests.csv` cells (truth gates, `reference_valid`) use | State that they use the subject rules (extremes), not the reference best case |
| m14 | 4.3 bias | The negative-control `discriminated` verdict is a union (`L > M` or `U < -M`). Vertex enumeration is exact for each half, not for the union | Require one fixed side, the side of the complete-case bias, for every candidate |
| m15 | split | RM39a is still large: the harness, three runners, the fixture, `regenerate.py`, the accounting with bootstrap legs, ledger and renderer changes, and docs | Optionally split it. **RM39a1**: memory, scheduling, kills and retry, checkpoints and resume, and seeds, with every error still fatal. This alone fixes the X15 loss. **RM39a2**: classification, failure records and accounting. Each part stands alone and passes CI |

A container killed as a whole (parent OOM, exit 137) is not covered either. Name it in 3.5's
exit handling: print "container killed, rerun to resume" with the memory line.

---

## 6. Answers to the eight checks

1. **Prior findings.** See section 1. Of the 27 findings, 18 are resolved or resolved with a minor
   residual, 6 are partly resolved and 3 are mostly resolved. No finding is unaddressed.
2. **B1.** The in-place approach is sound. It adds no `source()`. The four hash moves have ledger
   routes: `test_method_evidence.py:197-216` maps (source, recorded) to current, and all 49
   manifest entries record `63defdd8...9878`. No existing ledger row targets the harness, so no
   chained row needs an update. The three recorded runner hashes match the working tree.
   `test_a_missing_replication_stops_the_run` and the `inherits` check keep passing if the
   messages stay. What fails: the planned `RUNNERS` widening (M6) and the m7 parser trap. The
   drift test is not real (M4). The step-0 gate is sound as a byte test: old code twice, which
   seeds from the clock, plus new code with two seeds files. Its Q-e scoping by grep is unsound
   (M5).
3. **B2.** Rates, bias with a fixed scale and spread extremes are correct (section 3). The
   reference-side `|ratio - 1|` term is not (M1). The five mutation controls are necessary but
   not sufficient. Add M1's calibration control and M3's hook control. "Failures not
   accountable" is red for the property families named. It is undefined for study hooks and
   probes (M3).
4. **B3.** The R walk works for direct package errors and for runner stops (probe). It turns
   real fitting failures fatal behind `future` and behind runner `tryCatch` re-signals (B4, about
   22 runners). It still counts runner bugs that a package's argument checks detect (m2). A
   comparator's own `mclapply` returns `try-error` values to the package, which re-raises them as
   package-origin errors. The Python innermost-frame rule needs the m11 additions.
5. **Memory and scheduling.** The sizing misses the copy-on-write cost (B5) and samples
   unrepresentative groups (M9). `preschedule = FALSE` plus per-group `.started` markers do give
   "a kill loses only the fit in flight". Under a runner-owned `preschedule = TRUE`, the rest of
   the slice is deferred, not lost. The retry pass needs iteration and lower concurrency (M10).
6. **Resume and caches.** The key fields are nearly complete (m8). The volume keying, the lock
   and the `_meta.json` mechanism need M8. `mtime: 0` is right, and keying on the decompressed
   content makes the key robust anyway. Read-back validation and temp cleanup are adequate.
7. **Split and size.** RM39a stands alone. With M2 and M6 fixed, it passes CI: no committed
   artifact has a failure, so the latent M2 defect does not trip CI, but it would trip the first
   real failure. It is large. m15 suggests a cleaner cut.
8. **Consistency with the orchestrator decisions.** Q1-Q9, B1, B2, M10 and the memory addition
   are folded in. Q-a matches. Q-b, Q-c and Q-e are not yet in the body (m9). Q-d matches
   section 8.

## Verdict

**Not ready for RM39a implementation.**

- B4 needs an orchestrator decision: accept fatal per family and document it, or add the
  `study_stage` runner edits (5 more ledger rows). The decision changes the edit list, the ledger
  and the row's acceptance text.
- B5 is a small but essential correction to the memory fix that motivated the late addition.
- M1, M2, M3, M7, M8 and M10 are design gaps that an implementer would otherwise improvise.

A short rev 3 is enough: fold in B4's decision, B5, M1-M10 and m9. A delta check of rev 3, not
a full review, should then clear RM39a. If the orchestrator wants the X15 fix sooner, the m15
RM39a1 cut (resilience without failure recording) is ready once B5, M5, M7, M8, M9, M10 and m1
are fixed. It does not depend on B4 or on the accounting.
