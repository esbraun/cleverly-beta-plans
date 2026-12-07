# X141 C1 study design review 3

Verdict: **amend** (do not start the run yet). The amendments are one brief line, two short code
changes and a few brief mechanics. None of them needs a new run to review.

- Read: `rows/X141/c1-design-review-2.md` (N1, M1, M2, minors 1 to 8, and its Remediation table),
  all of `brief-c1.md`, `plan.md` section 5, `guide/studies.md` ("Runner briefs", "Where a study
  runs", "Scratch and caches"), `tools/scratch.py` (docstring). Code: cleverly-tmle
  `claude/project-thread-dy0om6` at `131b8026`, read-only: `git diff 777ea33a 131b8026`, then all of
  `tests/canonical/atmle_equivalence.py` and `tests/unit/test_atmle_equivalence_hook.py`, and the
  call sites they depend on: `tests/canonical/declared_run.py` (`publish_run`, `declared`, `run`),
  `tests/canonical/regenerate.py` (`main`'s scratch and `cleanup`, `_claim_scratch`,
  `_python_phase`), `tests/studies/evidence/replication.py` (`_fit`, `_work`, `_pool`, `_run`,
  the reuse message), `cleverly.validation._failures.recordable`.
- Counts: **blocker 0, major 1, minor 4**. All findings of review 2 are fixed or soundly
  answered. Two parts are only partly done: M1's bounded push (minor 2 below) and m4's literal
  push commands (minor 4).
- Probes (scratch `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/c1review3/`):
  - `pytest tests/unit/test_atmle_equivalence_hook.py`: 8 passed in 3.2 s.
  - `probe_torn.py`: a record file ends in a torn line with no newline, and the same pid then
    appends one more replicate. That replicate's line is joined to the torn one and lost:
    `replicates 2 of 3, complete False, broken_lines ['<pid>.jsonl']` (minor 1).
  - The committed `replicates.parquet` files both have the 14 columns, including `estimate`,
    `std_error`, `ci_lower` and `ci_upper`, which plan 5's end-to-end diff names.
  - Nothing was committed, and nothing in either repository changed except this file.

## Review 2, finding by finding

| finding | status | evidence |
| --- | --- | --- |
| N1 artifacts | fixed | The brief pushes all of `$O` to the row branch, the report says whether `failures.csv` is there, and `$D` and both run scratches are kept until the code PR merges. The weekly sweep can still delete the run scratch first (minor 3). |
| M1 dump cap | fixed in code; brief partly | `_save_inputs` stops after `DUMPS = 20` per process, catches every exception and returns `not saved: ...`, so `_record` always runs. The count goes up only after a save succeeds. The test covers the cap and an unwritable directory. The brief still pushes the whole `mismatch` folder to the row branch (minor 2). |
| M2 torn lines | fixed | `records()` skips a line that does not decode (and `KeyError`/`TypeError` on a malformed key), names its file in `broken_lines`, and reads with `errors="replace"`. `_reference_seconds` returns NaN on any error, so `noted`'s `finally` can no longer replace the driver's outcome. Test added. One case remains: a torn line followed by an append from the same pid (minor 1). |
| m1 resume strings | fixed | Both strings match the code: `{implementation}/{label}: reusing N checkpointed replicates` (`replication.py:617`, implementations `cleverly-adaptive-tmle` and `cleverly-adaptive-tmle-selective`) and `reusing the cached Python phase in ...` (`regenerate.py:1208`). |
| m2 step 1 | fixed | 1a is run once. 1b is per shell, and the relaunch uses only 1b. |
| m3 exit codes, sizes | fixed, one regression | `$LASTEXITCODE`, the UTF-16 and banner note, and the 3-hour partial summary are in. The new `[IO.File]::ReadLines` rate check can stop the run (M1 below). |
| m4 push mechanics | mostly fixed | The plans checkout is named, there is a results branch, the REST fallback is there, Eric's hands are stated, and the checkpoint push waiver is explained. What remains: no `git fetch`, "copy the files in" is not a literal command, and the shared plans checkout gets switched under the local queue thread (minor 4). |
| m5 streaming | fixed | Plan 5's coverage bullet names the multi-block streaming and `test_atmle_streamed.py`. |
| m6 digest | fixed | 1b prints `_installed_digest()`, which returns `(sha256, count)`, so "the printed pair" is right. |
| m7 wording | fixed | Plan 5 names `python-rows.csv.gz` and `fit_seconds`, `truth_seconds` and `cell_seconds`, and says the hook's seconds reach the artifacts only through `reported.csv`. The `noted` comment names `publish_run`, which matches `declared_run.py:119`. |
| m8 pre-flight | fixed | The smoke form passes `--jobs 16 --fresh` through to `regenerate.main`, which accepts both (`regenerate.py:1023, 1029`). The smoke takes no guard and refuses only the declared count. `--expected 34` is 2 x 17. Its scratch outlives it (minor 3). |

## Major

### M1. The rate check's `[IO.File]::ReadLines` holds the record files with `FileShare.Read`, so a worker's append fails and stops the run

- **Where:** brief, "Checkpoints, progress and restarts", the 30-minute rate check
  `Get-ChildItem $R\*.jsonl | ForEach-Object { [IO.File]::ReadLines($_.FullName) } | Measure-Object`.
  `atmle_equivalence._write`, which opens `<pid>.jsonl` for append in `HookedPrimary`'s
  `finally`.
- **Mechanism:** Windows PowerShell 5.1 runs on .NET Framework. There, `File.ReadLines(path)`
  builds a `StreamReader(path)`, which opens
  `FileStream(path, Open, Read, FileShare.Read)`. While the enumeration runs, that handle refuses
  any other writer. CPython's `open(path, "a")` on Windows goes through `_wopen` with
  `_SH_DENYNO`, and that open fails with `ERROR_SHARING_VIOLATION`, which Python raises as
  `PermissionError: [Errno 13]`. The reverse also fails: ReadLines throws if a worker holds the
  file open at that moment, but that only breaks the check itself. Python's own reads
  (`summarize`) share read and write, so they are safe. So is `Get-Content`, which opens with
  `FileShare.ReadWrite`.
- **Failure scenario:**
  1. During a rate check, a worker finishes a replicate and `_write` opens its own
     `<pid>.jsonl` while ReadLines is reading that file.
  2. `PermissionError` is raised in `HookedPrimary`'s `finally`. It is not `recordable`
     (`_failures.recordable` admits only the listed classes and a library `ValueError` or
     `RuntimeError`), so `_fit` re-raises it. It leaves the loky worker, and joblib re-raises it
     in the driver, which aborts the whole Python phase.
  3. `publish_run` catches only `RuntimeError`, so no copy is made. The run exits 1 with a
     traceback.
  4. The brief then says "On any other end, still do steps 3 and 4 and report; do not rerun". The
     summary is incomplete, so C1 has no result until the row thread authorizes a relaunch. If
     this happens at night, or in the 25 h selective run, the lost hours are the whole slack of
     the slot.
- **Exposure:** trial appends about 1.75 lines a second across 16 files, about 0.11 a second per
  file. Each check holds each file for some tens of milliseconds (about 3,000 lines per file by
  the end). That is roughly 0.3% per file per check, about 5% per check over 16 files, and on the
  order of a coin flip over trial's 15 checks. Selective's risk is lower but not zero. I could
  not reproduce this on Linux, which has no share modes. The reasoning rests on the .NET Framework
  and CRT reference behaviour above.
- **Remediation:**
  1. **Brief.** Count through Python, which opens with share-all. For example:
     `& $PY -c "import pathlib,sys; print(sum(p.read_bytes().count(b'\n') for p in pathlib.Path(sys.argv[1]).glob('*.jsonl')))" $R`.
     Another option is `(Get-ChildItem $R\*.jsonl | Get-Content -ReadCount 1000 | ForEach-Object { $_.Count } | Measure-Object -Sum).Sum`.
  2. **Hook, as defence in depth.** In `_write`, retry the open and write on `OSError` a few times
     with a short sleep, for example 10 tries 0.5 s apart, before raising. Another process on the
     laptop (a backup or sync tool, or a runner's ad hoc `type`) must not be able to stop a
     33-hour run. Retrying can at worst duplicate a line, and `records()` already keeps the
     latest.
  3. **Optional, brief.** Distinguish an infrastructure crash (a traceback naming `OSError` or
     `BrokenProcessPool`, not a study verdict) from a study failure. Allow one relaunch without
     `--fresh` (steps 1 to 4 of "Relaunch after a stop"), then report, so that a crash does not
     wait on the row thread.

## Minors

1. **A torn last line joins the next append from the same pid, and that replicate is lost.**
   - **Where:** `_write` appends `json + "\n"` with no check that the file ends in a newline.
   - **Failure scenario:**
     1. A power loss or BSOD can cut a line mid-write. The cut replicate is not checkpointed,
        because `_work` checkpoints after `_fit` returns, so it reruns. This much is harmless.
     2. Windows reuses pids. If a worker after the relaunch gets the cut file's pid, its first
        line is appended to the torn text and becomes undecodable.
     3. That replicate is checkpointed, so it never reruns. The summary is then incomplete, which
        plan 5 calls "no result". The probe shows exactly this.
   - **Likelihood:** low. It needs both a cut write and a pid match. The cost, though, is a full
     rerun.
   - **Remediation:** write `"\n" + json.dumps(line) + "\n"`. Blank lines are already skipped.
     Alternatively, prefix a newline when the file is non-empty and its last byte is not `\n`.
     Extend `test_a_broken_record_line_is_skipped_and_named` so that the second line is appended
     after the torn one with no newline between them, and require that it is counted.
2. **The mismatch push is not bounded as M1 asked.**
   - **Where:** brief, "Where results go": "`$R\mismatch\` if it exists (at most 20 files a
     worker)" goes to the row branch.
   - **Failure scenario:** on a systematic mismatch, the cap is per process, not per worker.
     The loky pool also respawns after a `BrokenProcessPool`, and halves `jobs` each time. So the
     push can be 16 to 30 or more processes x 20 x up to 1.4 MB, about 0.5 to 1 GB of `.npz` in the
     plans row branch. That branch merges into plans `main` and stays in its history.
   - **Remediation:** put `mismatch\` on the unmerged results branch `claude/x141-c1-records`,
     beside the records. Alternatively, push the first 50 files by name order and list the rest
     in the report, as review 2 asked.
3. **Scratch: the weekly sweep can delete the kept run scratch, and the pre-flight's scratch is
   unnamed.**
   - **The sweep:** `tools/scratch.py` judges the top-level entries of `%LOCALAPPDATA%\cleverly\runs`.
     `adaptive-tmle-trial` and `adaptive-tmle-selective` carry no row ID, so they are "untied".
     The local queue thread runs the sweep weekly with `--delete-idle`, which deletes an entry
     that has not changed in 14 days. Trial's scratch goes idle about a day into the run. If the
     code PR merges more than about two weeks later, the sweep deletes the scratch that the
     brief, and the guide's `--keep-cache` rule, keep for audit.
   - **The pre-flight:** the smoke ends in the expected coverage error, so `context.completed` is
     false and `cleanup` does not run (`regenerate.py:2446`). Its own
     `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-trial\<key12>` stays. Neither the `Scratch:`
     line nor "Cleanup" names it, since Cleanup names only "both folders named in the run logs".
   - **Remediation:**
     - Have the runner put a `.keep-scratch` file in both `adaptive-tmle-*` top-level folders,
       saying "X141 C1 audit, until the X141 code PR merges". The guide's "Keep on purpose"
       rule covers this.
     - Have the runner delete the pre-flight's run scratch after step 1c. The path is the
       `run scratch:` line in `$D\pre.stdout.log`. Alternatively, add that path to `Scratch:`
       and "Cleanup".
4. **Brief mechanics** (the rest of review-2 m4, and the guide's "Runner briefs").
   - **Fetch and literal copies.** "Where results go" has no `git fetch origin`. If the local plans
     checkout has not fetched since the row branch was created, `git switch claude/project-thread-dy0om6`
     fails. "Copy the files in" is not a literal command, and it is unclear whether `$O` goes
     flat or into `out\`. Give the `Copy-Item` lines, for example
     `Copy-Item $O\* rows\X141\c1\trial\out\ -Recurse`,
     `Copy-Item "$D\trial-summary.json" rows\X141\c1\trial\summary.json`, and
     `Get-Content "$D\trial.stdout.log" -Tail 200 | Set-Content -Encoding UTF8 rows\X141\c1\trial\stdout-tail.txt`.
     The `Set-Content` matters: plain `>` writes UTF-16, which git treats as binary.
   - **The shared checkout.** `C:\Users\erics\Documents\Projects\cleverly-beta-plans` is
     probably the local queue thread's checkout too. Switching it between two branches every 3
     hours for the partial summaries can collide with that thread's work. It can also fail on an
     uncommitted change there. Use a dedicated plans worktree for the pushes, for example
     `git worktree add C:\Users\erics\Documents\Projects\cleverly-beta-plans-x141c1 claude/project-thread-dy0om6`.
     Add it to `Scratch:`. Alternatively, require `git status --porcelain` to be empty before
     each switch and switch back afterwards.
   - **The relaunch.** "Run the first launch's command" leaves out `$R`/`$O`, which a new shell
     no longer has. Say "the first launch's two lines". The same goes for the rate check in a new
     shell.
   - **The job count.** Per the guide, add `$env:NUMBER_OF_PROCESSORS` (the Windows `nproc --all`)
     to 1b, so that `--jobs 16` is checked against the machine.
   - **The `$D` size.** "About 350 MB" omits the gzipped copies and a possible `mismatch`
     folder. Say "about 0.5 GB, up to 1.5 GB on a mismatch".

## Not findings (checked)

- **`noted` under every outcome.** `_reference_seconds` cannot raise, so the declared run's
  outcomes are unchanged. Trial exits 0 with `copied N files`. Selective re-raises its
  `RuntimeError` after the copy. Since `records()` no longer raises on a broken line, the
  `except` is a backstop for a `MemoryError` or an I/O error.
- **The dump cap at runtime.** Within a replicate, `len(_CURRENT['calls'])` is read before
  `_record` appends, so each mismatching call of a replicate gets its own file name. The test's
  `>= 1` file assertion is weak, because all of its names collide, but the code is right.
- **The partial summary while workers write.** `summarize` opens with Python's share-all open,
  and a line caught mid-write is skipped and named. At 3 hours it loads about 120 MB of JSON,
  which is about 1 GB in memory. The workers' memory budget checks need a few MB, so it cannot
  cause a refusal.
- **The plans `.gitattributes`** (`* text=auto eol=lf`). The pushed `.parquet`, `.npz` and `.gz`
  files all contain NUL bytes early (Parquet pages, zip headers, gzip's NUL-terminated FNAME), so
  git detects them as binary and stores them byte-exact. The study's CSVs are written with LF
  (`manifest.NEWLINE`), so the manifest's sha256 still describes the pushed bytes.
- **The failure rule.** Both studies declare no property cell (`*_properties.py` return empty
  tables), so `failures.csv` (with `failure-accounting.csv`) is the only failure file a run can
  write. The brief's report line and plan 5's rule cover it.
- **The git commands.** `git switch -c claude/x141-c1-records origin/main` sets `origin/main` as
  upstream, so the first `git pull --rebase` succeeds, and `push -u` then re-points the upstream.
  The worktree command and the guard were checked in review 2. The gzip one-liner closes each
  `GzipFile` by refcount when `copyfileobj` returns, so the trailers are written.

## Remediation summary

| finding | change | where |
| --- | --- | --- |
| M1 | count lines through Python (or `Get-Content`), not `[IO.File]::ReadLines`; `_write` retries on `OSError`; optionally, one resume relaunch after an infrastructure crash | brief, hook |
| m1 | `_write` starts each line with a newline; the test appends after a torn line | hook, test |
| m2 | `mismatch\` goes to the results branch, or at most 50 files are pushed | brief |
| m3 | `.keep-scratch` in both `adaptive-tmle-*` run folders; delete or name the pre-flight's run scratch | brief |
| m4 | `git fetch`; literal `Copy-Item` and UTF-8 tail; a dedicated plans worktree; the relaunch's `$R`/`$O` line; `NUMBER_OF_PROCESSORS`; the size | brief |

Re-review: only the hook diff for M1 and m1 and the amended brief. No run is needed.

## Remediation

| finding | change |
| --- | --- |
| M1 | The rate check counts lines through Python, which opens without locking; `_write` retries a held file 10 times 0.5 s apart and then reports the record as not written instead of failing the replicate (cleverly-tmle `983bdf19`, test `test_a_record_file_held_by_a_reader_is_retried`). |
| minor 1 | Each record line starts with a newline, so a torn line ends before it (test `test_a_torn_line_does_not_swallow_the_next_record`). |
| minor 2 | Mismatch inputs go to the unmerged results branch, not the row branch. |
| minor 3 | `.keep-scratch` in both run scratch folders; the pre-flight's run scratch is deleted after step 1c. |
| minor 4 | Two dedicated plans worktrees (fetched in step 1a), literal `Copy-Item`, `Set-Content -Encoding UTF8` and git lines, `$env:NUMBER_OF_PROCESSORS` in 1b, `$R`/`$O` in a new shell, `$D` size about 500 MB. |
