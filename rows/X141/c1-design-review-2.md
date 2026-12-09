# X141 C1 study design review 2

Verdict: **amend** (do not start the run yet). Each change is small and needs no new run to
review.

- Read: `rows/X141/c1-design-review-1.md`, `plan.md` section 5 (C1 and "If C1 mismatches"),
  `brief-c1.md`, `guide/studies.md` ("Runner briefs", "Where a study runs", "The local Study
  queue", "Scratch and caches"). Code: cleverly-tmle `claude/project-thread-dy0om6` at `777ea33a`,
  read-only: `tests/canonical/atmle_equivalence.py`, `tests/unit/test_atmle_equivalence_hook.py`,
  `tests/unit/_atmle_dense_reference.py`, both `regenerate.py`, `tests/canonical/declared_run.py`,
  `tests/canonical/regenerate.py` (`main`, `_python_phase`, `RUN_NOTES`),
  `tests/diagnostics/rm18_shared.py` (`refusals`, `run_log`, `note`),
  `tests/studies/evidence/replication.py` (`fit_primary` checkpoints), `atmle.py` (`_Columns`,
  `_select`, the memory check), `tests/studies/adaptive_tmle_trial.py` (`fit_cell`, `_primary`,
  `draw_and_fit`).
- Counts: **blocker 1, major 2, minor 8**. All 2 blockers, 7 majors and 7 minors of review 1
  are fixed or soundly answered, except two parts of review-1 minor 4 (m3 and m4 below).
- Probes (scratch `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/c1review2/`):
  - `probe_npz.py`: a hooked n = 4,000 public fit with every selection forced to mismatch. All 6
    `.npz` dumps were written and load back: `basis` (2,666 x 14 or 28), `multiplier`,
    `response`, `n_unpenalized`, `inner` (1-D int), `rest` = `[lars limit]`. Each file is
    0.22 MB at these widths. File names look like `a2c-7-4000-1-18716.npz`, which is safe on
    Windows. The 19 scenario names hold only `[a-z0-9_]`.
  - Record sizes from the row thread's smokes: `m4/R1` has 34 trial lines in 217 KB, about
    6.4 KB each, and `m4/R2` has 4 selective lines in 35 KB, about 8.7 KB each. gzip reduces
    them about 6x.
  - `git worktree add <path> -b claude/x141-c1-run --track origin/claude/x141-c1-run` after a
    single-branch fetch, tried in a throwaway repository: `HEAD == @{u}` and the tree is clean.
  - `pytest tests/unit/test_atmle_equivalence_hook.py tests/unit/test_docs_map.py`: 20 passed in
    4.7 s.
  - Nothing was committed, and nothing in either repository changed except this file.

## Review 1, finding by finding

| finding | status | evidence |
| --- | --- | --- |
| B1 refusals | fixed | Both wrappers catch the candidate's exception, run the reference, record `_refused` (a match only on the same class), and re-raise. `line_matches` needs `error is None`. `summarize.match` needs `complete` and no mismatched line, and a failed line is mismatched. Plan 5 declares "no replicate failed, and `$O` holds no `failures.csv`". Test 4 covers it. (N1 below: nobody can check `$O`.) |
| B2 sequence, exit 1 | fixed | Steps 4 to 6 are in order: push, `git checkout`, `git clean -fd`, then `git status --porcelain` must print nothing. Selective's "expected end: exit code 1" and its "do not rerun" are stated. `run.log` and `manifest.json` come from `$O`. |
| M1 values | fixed | `compare_dictionaries` compares the keep sets, the `*_unsupported` sets and `names`, plus `phi`, `psi(w, a)`, `psi(w, 0)`, `psi(w, 1)` and both `columns=` subsets at `1e-12`. The reference refits `fitted` from a clone on the call's rows, so a basis fitted on other rows shows as a value gap. Test 3 perturbs `phi`. |
| M2 completeness | fixed | `expected_replicates` gives 2,800 x 17 = 47,600 and 2,400 x 2 = 4,800 (checked against `STUDY`). The brief makes `--fresh` the first launch only. Checkpoints are keyed by `(implementation, label, cell, replicate)` (`replication._ident`), not by the hooked function, so a relaunch resumes. The resume strings the brief gives are wrong (m1). |
| M3 note | fixed | `noted` appends in a `finally` inside `publish_run`'s `regenerate(...)` call, before `publish_run`'s own `finally` writes `RUN_NOTES` to `run.log`. The note carries the sha256 of the hook and both references, and the reference seconds. The comment in `noted` says that `regenerate.main` clears `RUN_NOTES`. In fact `publish_run` clears it (`declared_run.py:119`). The behaviour is right and the comment is wrong (m7). This path runs only in a declared run, which no smoke has exercised; it is correct by reading. |
| M4 hooked vs unhooked | answered | The row thread runs it (plan 5). Wording: m7. |
| M5 mismatch branch | fixed | Mismatch inputs are dumped (probe above), `risk_at` holds both codes' risks at both indices, the diagnosis order is declared, and the `s6_cv` re-pin and Eric's acceptance are named. The dump has no cap (M1 below). |
| M6 interpreter, HEAD | fixed | Frozen run branch, named worktree and venv, `PYTHONPATH` to the worktree `src` with a `cleverly.__file__` check, and "never fetch or reset on relaunch". The relaunch's "same shell setup as step 1" runs the once-only lines again (m2). |
| M7 mutation controls | fixed | The test module is in `tests/tiers.py`, its six tests pass, and all five of review 1's assertions are present. |
| minors 1, 2, 3, 6 | fixed | `written_ns` latest-wins with `conflicting_duplicates`; `grid_relative`, a "coefficient shape" reason and `risk_at`; `solver_paths` counters; the reference pins `KKT_TOLERANCE`, `_N_LAMBDA` and `_RANK_TOLERANCE` as literals. |
| minor 4 brief mechanics | mostly fixed | `summarize --output` writes UTF-8; the gzip, tail, rate-check, `Scratch:` and power lines are present. Missing: where the plans checkout is and how to push into it (m4). The size is understated (m3). |
| minor 5 old artifacts | answered in the plan | The plan adds the `replicates.parquet` diff, but the brief never delivers that file (N1). |
| minor 7 placement | stands | |

## Blocker

### N1. The run's study artifacts are neither pushed nor kept, so the declared rule cannot be checked and a mismatch costs a rerun

- **Where:** brief, "Where results go" (only `summary.json`, the records, `run.log`,
  `manifest.json` and a log tail are pushed); step 4 (`git checkout -- tests/canonical/` and
  `git clean` discard the declared copy in the worktree); "Cleanup" (deletes
  `C:\Users\erics\Documents\x141-c1\`, which holds `$O`, and both run scratches once the row thread
  "confirms receipt"). Plan 5, the run rule and the mismatch branch.
- **Failure scenarios:**
  1. **The run rule:** plan 5 says the run matches only if "`$O` holds no `failures.csv`". No file
     list from `$O` reaches the row thread, so it cannot apply its own rule.
  2. **The end-to-end net:** the plan's diff of the run's `replicates.parquet` against the
     committed one (review 1's M1 second net and minor 5) needs the run's `replicates.parquet`.
     It is never pushed, and it is deleted at cleanup.
  3. **The mismatch branch:** "the study is regenerated in this PR from this run's artifacts". The
     only copies are `$O` and the worktree copy. The brief discards the worktree copy at step 4
     and deletes `$O` at cleanup. A mismatch found after cleanup then needs another 7.5 or 25 h
     run.
  4. **The scratch rule:** `guide/studies.md`, "Scratch and caches", says a declared run with
     `--keep-cache` (which `declared()` always passes) keeps its run scratch for audit until its
     results PR merges. The brief deletes it on receipt.
- **Size:** everything in `$O` is small. The committed `replicates.parquet` files are 0.27 MB
  (trial) and 2.7 MB (selective), and the other files are a few KB each.
- **Remediation:**
  1. Push all of `$O` to `rows/X141/c1/<study>/out/`.
  2. Have the runner's report say whether `failures.csv` or `failure-accounting.csv` exists in
     `$O`.
  3. In "Cleanup", keep `$D` and both `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-*\<key12>`
     folders until the row thread says the row's results PR merged. The local queue thread then
     deletes them, per the guide.

## Majors

### M1. The mismatch dump has no cap and no error guard

- **Where:** `atmle_equivalence._save_inputs` and its call in `select`. Brief, which pushes
  `$R\mismatch\`.
- **Failure scenario:** a systematic mismatch writes one file for every selection call. Causes
  include a real defect, or a platform rounding difference that pushes `grid_relative` past
  `1e-12` on the Windows stack, which the Linux smoke cannot show. The run makes about 400k
  trial and 58k selective selection calls (review 1, M5), and each file is 0.2 to 1.4 MB (probe:
  0.22 MB at q = 14 or 28, and the review-1 estimate of 1.4 MB at q = 44). That is 100 GB or
  more on the laptop disk. The run then fails in one of two ways:
  - the disk fills, and the other processes on the machine fail with it;
  - `np.savez_compressed` raises `OSError`. The call is outside any `try`, so `_record` is never
    reached and the call's comparison is lost. The `OSError` propagates out of the hooked
    `select` and fails the replicate, and every later replicate fails the same way.

  The `mismatch` folder could not be pushed to git either. The first few dumps are all a
  diagnosis needs.
- **Remediation:**
  1. Cap the dumps per process, for example the first 20 per process, which with 16 workers is
     at most about 0.5 GB. Record `"inputs": "capped"` past the cap.
  2. Wrap `_save_inputs` in `try`/`except Exception`, and record `inputs_error` on failure.
  3. In the brief, push `$R\mismatch\` only up to about 50 files, and list the rest in the
     report.

### M2. A torn record line breaks `summarize` and the end of the run

- **Where:** `records()` calls `json.loads` on every line without a guard. It is called by
  `summarize`, by the brief's hourly partial summary, and by `noted` (`_reference_seconds`) in a
  `finally` at the end of each run.
- **Failure scenarios:**
  1. The hourly `summarize` reads files that 16 workers are appending to. A line caught
     mid-write raises `JSONDecodeError`, and the runner gets a traceback instead of a partial
     summary.
  2. A hard stop (power loss, BSOD, the forced restart that the relaunch section exists for)
     can leave a partial last line. On Windows the next process may get the same pid, in which
     case it appends its own line to that partial one. Every later `records()` call then raises:
     - in `noted`'s `finally` the `JSONDecodeError` replaces the driver's outcome. Trial ends
       with exit code 1 and no `copied N files`. Selective's expected `RuntimeError` becomes a
       different error, which the brief tells the runner to report as a failure. In both cases
       `publish_run` skips the copy (it catches only `RuntimeError`);
     - steps 3 and 6 fail, so the 33 h run ends with no summary.
- **Remediation:**
  1. In `records()`, skip each line that does not decode, and count it. Report
     `undecodable_lines` in `summarize`. A torn line whose replicate was rewritten after the
     relaunch is harmless, and one that was not shows as incomplete.
  2. Wrap `_reference_seconds` in `noted` so that a failure notes "reference seconds
     unavailable" instead of raising.
  3. Add a test that writes a truncated line.

## Minors

1. **The brief's resume checks name strings the stdout log never prints.** "resumed from ..." is
   a `RUN_NOTES` line and goes only to `run.log` (`regenerate.py:898, 1209`). On stdout, a
   replicate resume prints `cleverly-adaptive-tmle/<label>: reusing N checkpointed replicates`
   (`replication.py:617`), and a phase reuse prints `reusing the cached Python phase in ...`.
   - The first-launch check ("not followed by a 'resumed from' note") is vacuous.
   - The relaunch check ("the log must say it resumed") fails on a correct resume. A runner who
     sees it fail may stop, or may relaunch with `--fresh` and throw away hours.

   Quote the two real strings. On the first launch neither may appear. On a relaunch, the first
   must appear with N close to the rate-check count.
2. **Step 1 mixes once-only and per-shell lines.** The relaunch says "same shell setup as step 1".
   Running block 1 again runs `git fetch`, `git worktree add` (which errors, since the worktree
   exists) and `New-Item` (which also errors). Split it:
   - 1a, once: fetch, worktree add, mkdir;
   - 1b, every shell: `cd`, `$PY`, `$D`, `PYTHONPATH`, the five thread variables, the
     `cleverly.__file__` check and `git rev-parse HEAD`.

   The relaunch and steps 2 to 6 then reference 1b only.
3. **Exit codes and the size of the records.**
   - After each launch, print `$LASTEXITCODE`, the number the brief's "expected exit code"
     refers to. Say what follows an unexpected end: still run the summary and push, then report.
     Do not rerun.
   - In Windows PowerShell 5.1, `*>` writes the log as UTF-16 and prefixes the first stderr line
     with a `NativeCommandError` banner. This is harmless, but name it so the runner does not
     read the banner as a failure. Alternatively, launch through `cmd /c "... > log 2>&1"`.
   - The records are about 6.4 KB a replicate for trial and 8.7 KB for selective (probe), so
     about 300 MB raw for trial (about 50 MB gzipped) and 42 MB for selective. The brief says
     140 MB.
   - At that size, `Get-Content | Measure-Object` and the hourly `summarize` each read the whole
     set while 16 workers run. `summarize` holds it all in memory, a few GB of Python objects.
     Count lines with `[IO.File]::ReadLines`, or run the partial summary every few hours rather
     than every hour.
4. **Push mechanics** (the rest of review-1 minor 4, plus `guide/studies.md`, "Runner briefs"):
   - Name the local plans checkout and give literal commands: copy, `git add`,
     `git pull --rebase` (the row thread pushes to the same branch), `git push`. Include the
     REST fallback the guide requires.
   - Say which steps need Eric's hands. PowerShell steps refuse auto mode.
   - Say why the guide's checkpoint push to `<run branch>-ckpt` is waived: the run is local, and
     its checkpoints stay on the laptop.
   - Consider a results branch rather than about 100 MB of gzipped records in the plans history.
5. **C1 never exercises the multi-block streaming path.**
   - `_BLOCK_BYTES` is 32 MiB, so `_Columns.blocks` yields one block for up to about 95,000 rows
     at width 44. Every C1 call has 4,000 rows or fewer, and so the reference's `np.asarray`
     and the candidate's solver read the same single block.
   - Add "the multi-block streaming of `_Columns`" to plan 5's coverage bullet, beside the TSQR
     screen, and name the test that covers it (`tests/unit/test_atmle_streamed.py`).
6. **The brief never checks the stack that the end-to-end diff assumes.**
   - The `a7b2289e…` digest is written to `run.log` only at the end of the run, so a venv
     upgraded since 2026-11-30 shows up 33 h later.
   - Add a check to step 1b:
     `& $PY -c "from tests.diagnostics.rm18_shared import _installed_digest; print(_installed_digest())"`.
     If the digest differs, continue (C1's verdict does not depend on it), but report the
     difference, because the parquet diff then compares two stacks.
7. **Wording.**
   - Plan 5 says "identical `replicates.parquet` apart from the `*_seconds` columns". The
     committed `replicates.parquet` has 14 columns and none of them is `*_seconds`; the timing
     reaches `reported.csv` (`mean_fit_seconds`). State the columns the row thread actually
     compared.
   - The comment in `noted` (`atmle_equivalence.py:424`) should say that `publish_run`
     clears `RUN_NOTES`.
8. **A five-minute Windows pre-flight would catch environment faults before the 33 h slot is
   taken.**
   - Before step 2, run `& $PY -m tests.canonical.atmle_equivalence run trial --record $D\pre --replicates 1 --output $D\pre-out --jobs 16`.
     The smoke form takes no guard. Then run `summarize trial $D\pre --expected 17`, which must
     report 17 replicates that match.
   - This exercises, on the laptop, `CLEVERLY_ATMLE_EQUIVALENCE` reaching the loky workers,
     `PYTHONPATH` and the worktree's `tests` package in spawned workers, and the record write.
   - It ends with the expected small-sample error, as the Linux smoke did. Add `$D\pre*` to the
     `Scratch:` line.

## Not findings (checked)

- **Coverage of the hook.**
  - Both studies reach the hook through `draw_and_fit`'s `partial(_primary, ...)`, which reads
    the module global at call time.
  - `HookedPrimary` pickles by class. In a worker, `_unhooked_primary` is absent, so it uses
    the worker's own unpatched `_primary`. In the parent, it uses `_unhooked_primary`.
  - `_select` passes `lars_columns` positionally, so the wrapper's `*rest` catches it. There
    is no other `select_working_model` call site.
- **Refusals.** The memory checks (`check_memory_budget` with "the memory available now") run
  outside the compared calls. A refusal there still fails the replicate through
  `fit_cell` → `DataError` → `error`, and so fails the run. At n = 4,000 and q = 44 the
  prediction is a few MB.
- **Completeness and relaunch.**
  - A replicate rerun after a crash writes a newer line, and `written_ns` keeps the latest.
  - A failed replicate is checkpointed and its earlier error line stands.
  - A relaunch after the Python phase completes reuses the phase, adds no record, and loses
    none.
- **The guard.** On the frozen branch it is satisfied: tracking is set by `--track`, and the
  record and output directories lie outside the tree. `git clean -fd` leaves the ignored
  `__pycache__`. With `PYTHONPATH` set, the worktree's `src` is ahead of the x90 venv's
  editable `.pth`, because hatchling's editable install appends to `sys.path`.
- **Trial's exit code.** Trial has no timing gate (`*_seconds` reach only `reported.csv`), so
  the hook's time cannot turn its exit 0 into 1.

## Remediation summary

| finding | change | where |
| --- | --- | --- |
| N1 | push all of `$O`; report `failures.csv`; keep `$D` and the run scratch until the PR merges | brief |
| M1 | cap the `.npz` dumps per process; `try` around `_save_inputs`; push a bounded `mismatch` folder | hook, brief |
| M2 | `records()` skips and counts undecodable lines; guard `_reference_seconds`; one test | hook, test |
| m1-m8 | as listed | brief, plan 5, hook comment |

Re-review: only the hook diff for M1 and M2 and the amended brief. No run is needed.

## Remediation

| finding | change |
| --- | --- |
| N1 | The brief pushes all of `$O` (and reports whether `failures.csv` exists); `$D` and the run scratch are kept until the code PR merges. |
| M1 | `_save_inputs` saves at most `DUMPS = 20` per process and returns `not saved: ...` instead of raising (cleverly-tmle `131b8026`, test `test_the_mismatch_dumps_are_capped_and_never_raise`). |
| M2 | `records()` skips undecodable lines and names their files in `broken_lines`; `_reference_seconds` never raises (test `test_a_broken_record_line_is_skipped_and_named`). |
| m1 | The resume checks quote `reusing N checkpointed replicates` and `reusing the cached Python phase`. |
| m2 | Step 1 split into 1a (once) and 1b (every shell); the relaunch uses 1b only. |
| m3 | `$LASTEXITCODE` after each launch, with what to do on an unexpected end; the PowerShell 5.1 log encoding and banner named; sizes corrected; the rate check streams with `[IO.File]::ReadLines`; the partial summary every 3 hours. |
| m4 | Local plans checkout named, literal git commands with `pull --rebase` and the REST fallback, Eric's hands stated, checkpoint push waiver explained, records on a separate unmerged results branch. |
| m5 | Plan 5's coverage bullet names the multi-block streaming as covered by the unit tests, not C1. |
| m6 | Step 1b prints the installed-distributions digest; a difference is reported. |
| m7 | Plan 5 names the per-replicate rows and timing columns actually compared; the `noted` comment names `publish_run`. |
| m8 | Step 1c: a two-replicate hooked pre-flight (`--replicates 1` is refused) with `summarize --expected 34`. |
