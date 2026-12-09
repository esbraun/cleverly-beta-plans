# X141 C1 study design review 5

**Verdict: ready.** Every review 4 fix is in place and correct. Nothing found would stop the
~33 h run, waste it, or make its verdict wrong. One minor is a test gap in the hook. Close it
before `<FINAL>` is stamped; no review run is needed. Three nits are brief text.

- **Read:**
  - `c1-design-review-4.md`: M1, minors 1 to 3, the nits, and the Remediation table.
  - All of `brief-c1.md`.
  - `tools/scratch.py`: the docstring and `judge`.
  - Code, cleverly-tmle at `9c641c0d`, read-only:
    - `git diff 983bdf19 9c641c0d` on the hook and its test;
    - `HookedPrimary`, `_write`, `records` and `summarize` in `tests/canonical/atmle_equivalence.py`;
    - `replication._fit` and `cleverly.validation._failures.recordable`;
    - `regenerate.runs_root`, `cleanup`, and the scratch path at the claim;
    - the slugs of the two studies.
- **Counts:** blocker 0, major 0, minor 1, nit 3.
- **Tests:** `python -m pytest -q tests/unit/test_atmle_equivalence_hook.py` at `9c641c0d`:
  12 passed, 3.4 s. I ran no mutants, to keep CPU light. The mutant claims below come from
  reading the tests.

## Review 4, finding by finding

| finding | status | evidence |
| --- | --- | --- |
| M1 shell left in a plans worktree | fixed | Both final push blocks and the partial block run their git lines inside `Push-Location $D\plans-…` / `Pop-Location`. The copy lines run before `Push-Location` and use absolute paths. A failed `git push` does not end a PowerShell block, so `Pop-Location` still runs. Afterwards, step 4's clean, steps 5 and 6, and the second shell's next `summarize` all run in the code worktree, as `-m tests.…` needs. |
| minor 1 `.keep-scratch` depth | fixed | Step 1a runs the block. It writes `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-trial\.keep-scratch` and `…\adaptive-tmle-selective\.keep-scratch`. `runs_root()` is `%LOCALAPPDATA%\cleverly\runs`, and the scratch is `runs_root() / slug / key12`. The slugs are `adaptive-tmle-trial` and `adaptive-tmle-selective`. `judge` keeps a top-level directory that holds `MARKER`, and it checks this before the row and idle rules. It reads the note as UTF-8 with `errors="replace"`, so the BOM from `Set-Content -Encoding UTF8` is harmless. `New-Item -Force` creates the folder before the driver does, and `scratch.mkdir(parents=True, exist_ok=True)` accepts it. Step 1c's deletion of the smoke's `<key12>` does not touch the marker. |
| minor 2 a lost record | fixed | `_write` makes 10 attempts on `<pid>.jsonl`, then appends to `<pid>-<time_ns>.jsonl`, without a try. `records()` globs `*.jsonl`, and the leading blank line is skipped. The rate one-liner and the gzip line also glob `*.jsonl`, so they include fallback files. **The raise does stop the run.** `_write` runs in `HookedPrimary`'s `finally`. An `OSError` there replaces the return value, or any recordable error the fit raised. `recordable(OSError)` is False: it is not in `RECORDED`, and it is not a plain `ValueError` or `RuntimeError`. So `replication._fit` re-raises the error, the replicate gets no checkpoint, and the driver stops. A relaunch then refits that replicate. The brief adds the `Select-String … "not written"` check to each rate check (but see nit 1). |
| minor 3 partial push | fixed | The literal lines copy only `summary-partial.json`. The text says "never the `$O` copy above". `$P\out` is therefore first created by the final push, so `Copy-Item -Recurse "$O" "$P\out"` does not nest. |
| nit: local branches | fixed | Cleanup lists `git branch -D` for `claude/x141-c1-run`, `x141-c1-row` and `claude/x141-c1-records`, after the worktrees are removed. |
| nit: BOM | left, as agreed | Harmless, as above. |

## End-to-end walk

I walked 1a, 1b, 1c, then 2 to 4 for the trial, then a stop and relaunch, then 5 and 6 for the
selective study and the cleanup. Nothing fails. Points that hold, and that the next reviewer
need not re-derive:

- **1a** ends in the plans checkout. 1b `cd`s into the code worktree before anything runs there.
- **Second shell.** It runs 1b and sets `$R`/`$O`, so the partial block's `summarize` starts in
  the code worktree. `Pop-Location` brings it back there for the next round.
- **Mid-run reads.** CPython's `open` uses the CRT's share-all mode, so the rate check and the
  partial `summarize` cannot block a worker's append.
- **`Select-String` on the UTF-16 log** needs no `-Encoding`. In 5.1 it reads through a
  `StreamReader`, which detects the BOM that `*>` writes.
- **The committed runs have no `failures.csv`.** So `line_matches`'s rule "nothing raised" is not
  set up to fail the C1 verdict on a fitting failure the committed runs never had.
- **On relaunch,** `$R` is kept. Duplicates resolve by `written_ns`, and the fallback files take
  part like any other file.

## Minor

1. **No test shows that a failed fallback write raises.** That raise is now the property that
   keeps a lost record from passing unseen.
   - **Where:** `tests/unit/test_atmle_equivalence_hook.py`. The new
     `test_a_record_file_held_throughout_is_written_to_a_new_file` refuses only
     `<pid>.jsonl`, so the fallback always succeeds there.
   - **Failure scenario:**
     1. A later edit wraps the fallback in `try/except OSError: pass`, for example to "never
        fail a replicate", which is what the comment before review 4 said.
     2. All 12 tests still pass.
     3. Persistent write failures then checkpoint the replicates with no record again. The
        study ends after 7.5 or 25 h with `complete: false`, and the summary does not name the
        missing keys.
     4. The shipped code is correct, so this is a guard against regression, not a defect in
        the run.
   - **Remediation:** add a test that refuses every `.jsonl` open, then asserts that
     `pytest.raises(OSError)` fires around `hook._write(...)` and that no line reached the
     directory. (`CLAUDE.md`: a deliberate-mutation control for a guard.) Land it before the
     brief is stamped READY, so `<FINAL>` includes it. Retry mutants stay killed: in
     `test_a_record_file_held_by_a_reader_is_retried`, a mutant that gives up early sends its
     fallback into a still-failing `open`, which raises.

## Nits

1. **"not written" is now a false alarm, and it may never reach the log.**
   - **Where:** the `print` in `_write`, and the brief's `Select-String` line (154).
   - **The false alarm.** The message prints before the fallback write, which normally
     succeeds. A runner who follows "report any line at once" then reports a lost record that
     was not lost.
   - **It may not reach the log.** The message is a worker's stderr. Loky starts Windows
     workers with `CreateProcess(..., bInheritHandles=False, ...)`, and a redirected pipe
     handle is not passed to such a child. I have not verified that worker stderr reaches
     `$D\<study>.stdout.log` under `*>`, so the check may be blind.
   - **Why it is only a nit.** Neither problem matters to the verdict. The fallback holds the
     record, and a failed fallback stops the driver, which the parent's log does show.
   - **Remediation:**
     - Reword the message to say "written to `<fresh>`".
     - In the brief, swap the `Select-String` line for one that does not depend on worker
       stderr: `Get-ChildItem $R -Filter '*-*.jsonl'` must list nothing. If it lists a file,
       a held-file event happened, so report it, though nothing was lost.
2. **Cleanup leaves the two `.keep-scratch` markers.**
   - **Where:** brief, Cleanup, last paragraph. It deletes the `<key12>` folders but not
     `runs\adaptive-tmle-*\.keep-scratch`.
   - **Effect:** the weekly sweep then keeps both top-level folders forever. That includes the
     committed runs' older `<key12>` folders from the beta-x90 checkout, which are large, and
     any later run of these studies.
   - **Remediation:** add "and delete both `.keep-scratch` files" to the cleanup sentence.
3. **Text slips.**
   - Step 5 says "after steps 6"; it should say "after step 6".
   - Line 222 starts with a stray space after the code fence.
   - If a final row push is repeated after a failed `git push`, `Copy-Item -Recurse "$O"
     "$P\out"` nests a second copy as `out\<study>-out`. Add "on a retry, push only; do not
     copy again", or remove `$P\out` before the copy.

## Remediation

| finding | change |
| --- | --- |
| minor 1 | A test that refuses every `.jsonl` open and requires `_write` to raise `OSError` and write nothing; land it before `<FINAL>`. |
| nit 1 | Reword the stderr message; replace the brief's `Select-String` check with a `*-*.jsonl` listing in `$R`. |
| nit 2 | Cleanup also deletes the two `.keep-scratch` files. |
| nit 3 | "after step 6"; drop the stray space; a retry of the final row push does not copy `$O` again. |

## Remediation

| finding | change |
| --- | --- |
| minor 1 | `test_a_record_that_cannot_be_written_anywhere_raises` (cleverly-tmle `3dc77394`). |
| nit 1 | The message says the record goes to a new file; the brief's check lists `*-*.jsonl` fallback files instead of searching stderr. |
| nit 2 | Cleanup deletes both `.keep-scratch` files. |
| nit 3 | "after step 6"; stray space removed; the final `$O` copy removes an earlier `out` first. |
