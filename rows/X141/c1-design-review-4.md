# X141 C1 study design review 4

**Verdict: amend.** The hook changes are right. The brief has one deterministic stop between the
two runs, and three smaller gaps. Each is a few lines of brief text, or a few lines of hook code.
None needs a new review run.

- **Read:**
  - `c1-design-review-3.md`: M1, minors 1 to 4, and the Remediation table.
  - All of `brief-c1.md`.
  - `guide/studies.md`, "Runner briefs" and "Scratch and caches".
  - `tools/scratch.py`: the docstring and `judge`.
  - Code, cleverly-tmle at `983bdf19`, read-only: `git diff 131b8026 983bdf19` on the hook
    and its test, then all of `tests/canonical/atmle_equivalence.py`.
  - `tests/canonical/declared_run.py`: `declared` passes `--keep-cache`, and the guard needs a
    clean tree.
  - `tests/canonical/regenerate.py`: `main`, `cleanup` and `_claim_scratch`.
- **Counts:** blocker 0, major 1, minor 3, nit 2.
- **Tests and probes:** in a scratch worktree of `983bdf19`, since removed.
  - `pytest tests/unit/test_atmle_equivalence_hook.py`: 11 passed, 3.4 s. It also passed inside
    the 383-test targeted run of implementation review 4.
  - Mutants, each killed by one test:
    - no leading newline in `_write`;
    - one write attempt instead of `WRITE_ATTEMPTS`;
    - give up after the first failure;
    - `line_matches` ignores `error`.
  - `ruff check` and `ruff format --check` on the hook and its test: clean.

## Review 3, finding by finding

| finding | status | evidence |
| --- | --- | --- |
| M1 rate check | fixed | The rate check is now a Python one-liner. CPython's `open` uses the CRT's share-all mode, so it cannot lock a worker's append. The string holds only single quotes, so PowerShell 5.1 passes it to the interpreter intact. It counts lines that are not blank, so the new leading newline does not double the count. `_write` retries 10 times, 0.5 s apart, on `OSError`. A retry after a partial write can only duplicate a whole line; the line keeps its `written_ns` and its verdict, and `records()` keeps one. The retry test kills both retry mutants. Giving up without raising is minor 2 below. |
| minor 1 torn line | fixed | `text = "\n" + json.dumps(line) + "\n"`. `records()` skips the blank lines this makes. `test_a_torn_line_does_not_swallow_the_next_record` writes a 30-character torn line, then a record from the same pid. It requires `complete` and names the file in `broken_lines`. The no-newline mutant is killed. |
| minor 2 mismatch push | fixed | `$R\mismatch` goes to `claude/x141-c1-records`, the unmerged results branch. |
| minor 3 scratch | partly fixed | The pre-flight's run scratch is deleted after 1c. The `.keep-scratch` file goes in the wrong folder (minor 1 below). |
| minor 4 mechanics | mostly fixed | Step 1a fetches the row branch and `main`, and makes two plans worktrees of the run's own. The brief has literal `Copy-Item`, `Set-Content -Encoding UTF8` and git lines, `$env:NUMBER_OF_PROCESSORS` in 1b, `$R`/`$O` in a new shell, and the size (about 500 MB). The push blocks change directory and nothing changes it back (M1 below). |

## Major

### M1. After the push blocks, the shell is in a plans worktree, so step 4 cleans nothing and step 5 refuses

- **Where:** `brief-c1.md`, "Where results go" (`cd $D\plans-row`, then `cd $D\plans-records`),
  and steps 4, 5 and 6. Neither step 4's clean nor step 5's launch starts with a `cd`.
- **Failure scenario:**
  1. Step 4 says "Push the trial results (section 'Where results go'), then clean the tree". The
     second push block ends with the shell in `$D\plans-records`.
  2. `git checkout -- tests/canonical/` fails there with "pathspec did not match".
     `git clean -fd tests/canonical/adaptive_tmle_trial` does nothing.
     `git status --porcelain` prints nothing, because the plans worktree is clean, so the check
     passes. The trial's declared copy stays in the code worktree.
  3. Step 5 runs `& $PY -m tests.canonical.atmle_equivalence ...` from `$D\plans-records`.
     `-m` puts the current directory first on `sys.path`, and `PYTHONPATH` holds only `src`, so
     Python stops with `No module named 'tests'`.
  4. Suppose the runner then goes back to the code worktree, or runs 1b ("before every
     launch"), which `cd`s there. The tree is still dirty from step 2. The declared-run guard
     then refuses, because RM18 R6 requires a clean tree.
  5. The brief says "Any other error is a failure to report", so a runner that follows it
     mechanically stops and reports. The 25-hour selective run does not start until someone
     intervenes. The trial ends about 7.5 h after launch, which is likely overnight, so the
     selective start can slip by a night.
- **The same trap elsewhere:**
  - In the second shell, the 3-hourly partial summary runs `python -m tests.canonical...`.
    After the first partial push, that shell is in `$D\plans-row`, so the next summary fails
    the same way.
  - Steps 3 and 6 are safe only because they run before the push.
- **Remediation:**
  - Wrap each push block in `Push-Location <worktree>` ... `Pop-Location`, instead of `cd`.
  - Alternatively, start step 4's clean, steps 3, 5 and 6, and the partial summary command with
    `cd C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1`.
  - In either case, the step 4 check should read: "`git status --porcelain` in the code
    worktree must print nothing".

## Minors

1. **`.keep-scratch` sits one level too deep, so the weekly sweep still deletes the run scratch.**
   - **Where:** brief, "Cleanup": "put a `.keep-scratch` file in its run scratch folder (named
     on the first `run scratch:` line of the stdout log)". That folder is
     `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-trial\<key12>`.
   - **Why it fails:** `tools/scratch.py` judges only the top-level entries of `runs`, and keeps
     an entry only when `(path / MARKER).exists()` (`judge`, line 100). Here the entry is
     `adaptive-tmle-trial`. A marker inside `<key12>` is not seen.
   - **Failure scenario:**
     1. Writing the marker resets the entry's newest change once.
     2. Fourteen idle days later, the local queue thread's weekly run with `--delete-idle`
        deletes all of `adaptive-tmle-trial`, checkpoints included.
     3. If the code PR has not merged by then, the audit copy the brief promises is gone, and
        so is the option of regenerating from it. The verdict is not affected.
   - **Remediation:** put the marker in `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-trial\` and
     `...\adaptive-tmle-selective\`, which is what review 3 asked for. Note that the declared run
     passes `--keep-cache`, so `cleanup` keeps the `<key12>` folder at the end of the run. The
     sweep is the only threat to it.
2. **A record that cannot be written is lost for good, and the brief does not watch for it.**
   - **Where:** `_write`. After 10 failed attempts it prints `X141 C1: record of <key> not
     written` to stderr and returns. The brief has no check for that line.
   - **Failure scenario:**
     1. `HookedPrimary` returns normally, so the replicate is checkpointed.
     2. A resume never refits a checkpointed replicate, so its record can never be written.
     3. At the end, `summarize` reports `complete: false`, which plan 5 counts as "no result",
        after 7.5 or 25 hours.
     4. The summary gives only a count. It does not say which key is missing, so a targeted
        repair (delete one checkpoint, resume) needs forensic work.
   - **The persistent case:** a full disk, or a record directory a sync or backup tool removed
     or locked. Every replicate then loses its record and waits 4.5 s. The run goes on to the
     end, unless the runner sees the rate check stall.
   - **The old behaviour** was a raise. That aborted the run, but it left the replicate
     uncheckpointed, so a resume refitted it.
   - **Likelihood:** low, now that the rate check no longer locks the files. But the consequence
     is the whole study's result.
   - **Remediation:**
     - **Hook.** After the last attempt, write the line to a new file
       `<pid>-<time_ns>.jsonl`, which no reader can be holding; `records()` already globs
       `*.jsonl`. If that write also fails, raise, so the replicate is not checkpointed and the
       driver stops. The brief's relaunch then refits it.
     - **Brief.** In the 30-minute check, also run
       `Select-String -Path "$D\<study>.stdout.log" -Pattern "not written" -Encoding Unicode`.
       The log is UTF-16. If the pattern is found, tell the X141 thread.
     - **Optional.** Have `summarize` list the missing keys when `expected` is the declared
       count.
3. **The partial-summary push has no literal lines, and "the same way" would copy `$O`.**
   - **Where:** brief, "Where results go": "The partial summaries ... go to the row branch the
     same way, as `rows/X141/c1/<study>/summary-partial.json`".
   - **Failure scenario:**
     1. A runner who repeats the row-branch block also runs `Copy-Item -Recurse "$O" "$P\out"`
        mid-run. The declared run has already made `$O`, and it may hold a partial `run.log`.
        This creates `$P\out`.
     2. At the final push, `Copy-Item -Recurse $O $P\out` finds `$P\out` and nests the copy as
        `$P\out\trial-out\`.
     3. The row branch then holds the real artifacts one level down, and a stale partial copy
        where the row thread's end-to-end diff looks.
     4. The block also copies `<study>-summary.json`, which does not yet exist mid-run.
   - **Remediation:** give the partial push as literal lines:
     - `Push-Location $D\plans-row`;
     - `Copy-Item "$D\<study>-summary-partial.json" "$P\summary-partial.json"`;
     - `git add`, `commit`, `pull --rebase`, `push`;
     - `Pop-Location`.

     Also add "do not copy `$O` before the run ends".

## Nits

- **Local branches outlive the cleanup.** Cleanup removes the worktrees and the remote
  `claude/x141-c1-records`. It leaves these local branches: `x141-c1-row` and
  `claude/x141-c1-records` in the plans checkout, and `claude/x141-c1-run` in the code
  checkout. Add `git branch -D` for each.
- **`Set-Content -Encoding UTF8` writes a BOM in PowerShell 5.1.** It is harmless:
  `stdout-tail.txt` stays text to git. For `.keep-scratch`, `scratch.py` reads the note with a
  leading U+FEFF. No change is needed. Mention it only if the brief explains encodings anyway.

## Not findings (checked)

- **The plans worktrees.**
  - `git fetch origin claude/project-thread-dy0om6 main` updates both remote-tracking refs.
  - `-b x141-c1-row --track origin/claude/project-thread-dy0om6` makes the later
    `pull --rebase` and `push origin HEAD:claude/project-thread-dy0om6` work.
  - `-b claude/x141-c1-records origin/main` takes `origin/main` as its upstream. The first
    `push -u` re-points that upstream, and the selective push fast-forwards.
- **The code worktree.** `--track origin/claude/x141-c1-run` gives the upstream that the guard's
  "HEAD equal to its upstream" check reads. The brief never fetches during the run.
- **Run scratch retention.** `declared` passes `--keep-cache`, so a run that completes keeps its
  `<key12>` folder. The smoke has no `--keep-cache`, and it ends before `context.completed`, so
  its scratch survives until 1c deletes it.
- **The rate figures.**
  - Trial: 47,600 replicates in 7.5 h is about 106 a minute.
  - Selective: 4,800 in 25 h is about 3.2 a minute.
  - Both match the brief.
- **The gzip one-liner and `Copy-Item -Recurse $R\mismatch`.**
  - `Get-ChildItem $R\*.jsonl` excludes the `mismatch` folder.
  - With one file, `.FullName` is a string, and the command still works.
- **The new hook code at runtime.** It uses `time` and `sys`, which the module already imports.
  The blank first line of a fresh file is skipped. `_reference_seconds` and the counts are
  unaffected.

## Remediation

| finding | change |
| --- | --- |
| M1 | Every push block runs in `Push-Location` / `Pop-Location`, so the shell returns to the code worktree. |
| minor 1 | `.keep-scratch` goes in the top-level `runs\adaptive-tmle-trial` and `runs\adaptive-tmle-selective` folders, written in step 1a's cleanup block. |
| minor 2 | `_write` writes a record whose file stays held to a new `<pid>-<ns>.jsonl`, and raises if that fails (cleverly-tmle `9c641c0d`, `test_a_record_file_held_throughout_is_written_to_a_new_file`); each rate check searches the stdout log for "not written". |
| minor 3 | Literal partial-summary lines that copy only `summary-partial.json`. |
| nits | Cleanup deletes the three local branches; the UTF-8 BOM is harmless and left. |
