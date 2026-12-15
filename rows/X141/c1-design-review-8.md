# X141 C1 study design review 8 (cloud, sharded)

**Verdict: amend.** There is one blocker, and it is a one-word fix. The plans repository's
`.gitignore` ignores `*.gz`, `*.parquet` and `*.npz`. `push.sh` and step 6 stage with
`git add -A x141-c1`, which skips ignored files without an error. So every checkpoint push and
the final results commit push only the JSON and text files. No checkpoints, no records, no
`rows.parquet` and no mismatch inputs reach the remote. Every `wait_run` call still reports
`ckpt=ok`. A successor container restores nothing and refits its shard from zero. At the end,
the row thread has no records to `summarize` and no rows to `compare`, so it cannot reach a
C1 verdict without rerunning every shard.

There is one major. A `STOP` in step 2 still ends the block with `ok`. A runner that carries on
gets a `push.sh` that creates the worktree path as a plain directory, and after that step 2
skips the worktree for good.

The review-7 remediations to `wait_run.py`, `compare_rows`, the attribution rule and
`refit_keys.py` hold, apart from the minors below. No code change at `129134cb` is needed, and
neither is a new smoke.

- **Read:**
  - Plans `claude/x141-c1-cloud` at `1254d9f9`: `brief-c1-cloud.md`, plan section 5 ("C1 in the
    cloud, sharded" and the amended C1 bullet), `c1/refit_keys.py`, `progress.md`, and
    `git diff origin/main -- tools/`.
  - The `wait_run.py` calls of every brief on plans main: X138 calibrate-b/c/f, X158 F2,
    X158 F6 (acceptance, dose-response, msm-parts), X165 F10 (primary, study), X169 F2 (moves,
    regen), and `guide/studies.md` ("Runner briefs").
  - Code `129134cb`: `git diff 5134d28c 129134cb`, `_shard`, `_drop_unrecorded`, `main`,
    `_emit`.
  - Code `129134cb`, the study side: `adaptive_tmle_trial._primary`, `_sample`, `fit_cell` and
    `draw_and_fit`; `adaptive_tmle_selective.draw_and_fit`, `CELLS` and `STUDY`;
    `replication._fit`, `_work`, `_run` and `_count_kills`.
  - `git diff 5535a74b 129134cb -- tests/studies/`: only `_atmle_laws._unpenalized_selection`
    changes, gaining a `lars_columns` argument. `uv.lock` and `pyproject.toml` are unchanged.
- **Tests:**
  - `pytest -q tests/unit/test_atmle_equivalence_hook.py`: 20 passed.
  - `python -m unittest discover -s tools -p "test_wait_run.py"`: 5 passed.
- **Probes:** all in scratch directories. `/tmp/x141` was never created, and neither repository
  was changed apart from this file.
  - **Brief dry run.** Steps 2 and 3 and `push.sh` were extracted verbatim from the brief, with
    the paths rewritten. They ran against a bare clone of the plans repository whose `main` is
    `origin/main`.
    - The push committed only `shard-start.json`.
    - With `git add -A -f`, the checkpoint, record, mismatch and start files were all pushed,
      and a successor clone restored all of them.
    - The STOP path, simulated with an unreachable remote, wedges step 2 as described in M1.
  - **`wait_run.py` timing.** A push that becomes due 0.5 s before a 3 s deadline and lasts 8 s
    makes the call return after 11 s.
  - **`refit_keys.py` at both commits.** Trial keys `(a3, 0, 4000)` and `(b1y, 0, 4000)` were
    refitted with the five thread variables at 1. The baseline was `git archive 5535a74b src
    tests` on `PYTHONPATH`, and the candidate was the `129134cb` checkout. Both runs succeeded.
    - Candidate against baseline: at most 1 ulp apart (`a3`: estimate 2.2e-16), which is about
      2e-14 standard errors.
    - Candidate against main's committed row: at most 3.3e-14 standard errors.
  - **Laptop C1 records** (`claude/x141-c1-records`, one trial worker file, 2,658 keys):
    - Per-call `coef_relative` has a median of 6e-15, a 99th percentile of 2.8e-13 and a
      maximum of 2.4e-12.
    - The proxy `max coef_relative x |estimate| / std_error` has a 99.9th percentile of 5.7e-11
      standard errors.
- **Counts:** blocker 1, major 1, minor 5, nit 5.

## What holds (verified; the next reviewer need not re-derive)

1. **`wait_run.py`'s cross-call stamp.**
   - **The X141 brief at 45/50.** The first call writes `<log>.ckpt.stamp` and does not push.
     Each later push falls 45 minutes after the end of the previous one, inside a call. Calls
     return about 50 minutes in, plus any push still running (see minor 1).
   - **The stamp is per shard.** It sits beside `$D/stdout.log`, and `$D` is per shard, so two
     shards never share a stamp. The other briefs on main each use their own log name, per part,
     per stage or per run.
   - **Restarts.**
     - A same-container restart with `/tmp` intact appends to the same log and finds an old
       stamp. It pushes at the first poll, which is the right direction.
     - A successor container, or a run restarted with a new log, starts the clock afresh.
   - **Corrupt stamp.** A corrupt or empty stamp counts as a first call.
   - **Failure path.** The stamp is rewritten even after a failed push. The brief has the runner
     push by hand at once, so a retry 45 minutes later is acceptable.
   - **Other briefs.** Under `--checkpoint-every 60 --max-minutes 50`, the timed push now runs
     hourly in mid-run, as those briefs intend. The X138 briefs copy `wait_run.py` from
     `origin/main`, so they change only after this branch merges. X169 F2 has already merged.
2. **`compare_rows`.**
   - It scales every gap by the committed row's `std_error`. Both committed parquets have no NaN
     in the four columns, and their smallest `std_error` values are 0.0124 (trial) and 0.093
     (selective), so the `1e-300` floor never binds.
   - The near-zero test witnesses the reason for the scaling.
   - `over_tolerance` is sorted largest first.
3. **The attribution tolerance has room.** The real candidate-against-baseline gap is about
   2e-14 standard errors, and the pessimistic coefficient proxy stays below 6e-11 at its 99.9th
   percentile. A `1e-10` flag therefore does not turn X141's last-bit differences into "X141
   moved the study". Main's own drift on the two probed keys is also about 1e-14, so
   `over_tolerance` will probably be short and the 50-key sample may never be needed.
4. **`refit_keys.py` reproduces the declared run's row.**
   - **Keys.** It builds `key = (scenario, replicate, n)` from the joined rows. That is
     `draw_and_fit`'s key, because `sizes(n)` at the declared `n` gives the committed `n`.
   - **Draw.** It calls `_sample(record, key, cells)`, which draws from `replicate_seed`, as the
     driver does.
   - **Fit.** It calls `_primary(record, key, frame, cells)`, which takes the fold seed from
     `stream_seed(record, "fold_partition", ...)`.
   - **The driver adds no state.** `task.seed` only labels failure records, and `_fit` adds no
     RNG or thread state.
   - **Selective.** The selective study is `base.draw_and_fit(..., cells=CELLS)`, which the
     script mirrors.
   - **The baseline.** At `5535a74b` every name it imports exists. The study modules match the
     run commit's apart from `_unpenalized_selection`, which each commit pairs with its own
     library. With the same `uv.lock`, one venv serves both commits. `PYTHONPATH` precedes
     hatchling's editable `.pth`.
5. **Step 2's `ls-remote` logic** is right when the remote answers:
   - Exit 0 fetches the branch and resets it with `-B`.
   - Exit 2 starts the branch from `origin/main`. None of the six shard branches exists yet.
   - Any other exit prints `STOP`.
   - An existing worktree is skipped.
   - `run-6` exists on the code remote at `129134cb`.
6. **Step 3 restores correctly once the files are on the branch.** Checked with `-f`:
   checkpoints, records gunzipped back to `<pid>.jsonl`, `mismatch/` and `shard-start.json`.
7. **Step 6.** `summarize` exits 0 whatever it finds, so `set -e` stops step 6 only on a real
   error. `[ -f failures.csv ] && cp` does not trip `set -e`.

## Blocker

### B1. The plans `.gitignore` keeps every checkpoint, record and result file out of the pushes

- **Where:** the `push.sh` heredoc in step 2 (`git add -A x141-c1`), and step 6 (`git add -A
  x141-c1`). Plans `.gitignore` lists `*.gz`, `*.parquet` and `*.npz`.
- **Failure:**
  - `git check-ignore` matches `checkpoints/**/*.pkl.gz`, `records/*.jsonl.gz`,
    `records/mismatch/*.npz` and `rows.parquet`.
  - **Checkpoint pushes.** In the dry run, `push.sh` exited 0 and the branch held only
    `x141-c1/trial/s1/shard-start.json`. After the first push nothing is ever staged, so `git
    diff --cached --quiet` skips the commit, the push is a no-op, and `wait_run` prints
    `ckpt=ok` every call.
  - **Successors.** Step 3 finds no `$W/checkpoints` and restores nothing. Step 4 refits the
    shard from zero: up to 10 hours lost per restart on a selective shard.
  - **Results.** Step 6 pushes `summary.json`, `shard.json`, `shard-start.json`,
    `stdout-tail.txt` and any `failures.csv`, but not `rows.parquet` or the records. Then
    "Clean up" deletes `/tmp/x141`.
  - **The row thread.** It then has nothing to run the union `summarize` or `compare` on, so C1
    must be rerun.
  - **Why review 7's dry run passed.** Its "local bare remote" cannot have carried main's
    `.gitignore`. The X169 F2 regen brief already used `git add -A -f` for this reason, and the
    laptop's `claude/x141-c1-records` branch holds `.jsonl.gz` files that were forced in.
- **Fix:**
  - Use `git add -A -f x141-c1` in `push.sh` and in step 6.
  - Make the push prove itself. Add a last line to `push.sh` that fails when the remote tree
    lacks the local checkpoints, for example:

    ```bash
    test "$(git ls-tree -r --name-only HEAD x141-c1/$S/s$I/checkpoints | wc -l)" \
      -eq "$(find $O/checkpoints -name '*.pkl.gz' | wc -l)"
    ```

    Under `set -e`, a mismatch becomes `ckpt-failed`.
  - Have step 6 also print `git ls-tree -r --name-only HEAD x141-c1/$S/s$I | grep -c
    'rows.parquet\|jsonl.gz'`, and add that count to the report.

## Major

### M1. A `STOP` in step 2 still ends with `ok`, and continuing wedges the shard

- **Where:** step 2. The `STOP` branch, and also the `exit 0` branch when its `git fetch` or
  `git worktree add` fails, falls through to writing `push.sh` and `echo ok`. The text says what
  `STOP` means, but not "do not go on to step 3".
- **Failure** (reproduced with an unreachable remote):
  - A mechanical runner that sees `ok` last goes on. Step 3 has no `$W` and restores nothing. In
    a successor, step 4 refits from zero (the same loss as B1).
  - At the first push, `push.sh` runs `mkdir -p $W.new/...`, which creates
    `/tmp/x141/ckpt-$S-$I` as a plain directory. `git add` then fails with `fatal: not a git
    repository`, and `wait_run` reports `ckpt-failed`.
  - Re-running step 2 now prints `worktree already there`, because the `-d` test passes. Every
    later push fails the same way until someone deletes the directory by hand.
  - A Sonnet runner left in this state improvises, for example with `git init` or a new clone,
    which risks the force-push the brief forbids.
- **Fix:**
  - In step 2, make every failure path `exit 1` before `push.sh` is written:

    ```bash
    { git fetch origin $B && git worktree add ...; } || { echo STOP; exit 1; }
    ```

    The same goes for the `STOP` branch.
  - Test the worktree with `git -C /tmp/x141/ckpt-$S-$I rev-parse --is-inside-work-tree`
    instead of `-d`.
  - In `push.sh`, before `rm -rf $W.new`, add `git -C /tmp/x141/ckpt-$S-$I rev-parse --git-dir
    >/dev/null`, so that `push.sh` never creates the directory.
  - Say in the brief: "on `STOP` or any error, do not continue to step 3; run step 2 again".

## Minor

1. **A push due just before the deadline still runs past `--max-minutes`.**
   - `due()` is checked at every poll up to the deadline. A push that starts at minute 49.9
     makes the call return at 49.9 plus the push time; the probe gave 11 s against a 3 s
     deadline. `now` is also read before the push, so the loop sleeps once more.
   - Under the stamp, the push drifts 5 minutes earlier each call, so it lands near the end of a
     call every few hours.
   - **In the 50/55 mode:** a trial push (re-hashing about 24k files after `rm -rf $W`) takes
     well under the 5-minute margin, so this is harmless.
   - **In the guide's 9-minute fallback** (timeout `600000`, 1-minute margin): a push that starts
     in the last minute is killed by the Bash tool, leaving `index.lock`, and the next push
     fails.
   - The remediation says "never after the deadline". That is true of the start of a push, not
     of its end. Review 7's `reserve` was dropped.
   - **Fix:** in `due()`, also require `time.monotonic() + reserve < deadline`, with
     `reserve = min(5 min, max_minutes / 4)`. Test it with a due push near the end. Optionally,
     have `push.sh` remove a stale `index.lock` when no git process is running.
2. **Step 4's liveness guard uses `kill -0`, not the `ps -o args= | grep atmle_equivalence`
   that review 7 minor 2 gave.**
   - After a same-container restart that keeps `/tmp`, the old pid can belong to an unrelated
     live process. Pids restart low, and steps 1 to 3 repeat the same process sequence.
   - Step 4 then says "already running", and `wait_run` waits on a foreign pid indefinitely,
     while `progress` stays flat. The rate check only tells the thread once and keeps waiting.
   - **Fix:** use the `ps` form in step 4. In the rate check, also say: "if `progress` does not
     grow across two calls, run `ps -p $(cat $D/pid) -o args=`; if it is not the driver,
     relaunch with step 4".
3. **`refit_keys.py` is fragile in the row thread's hands.**
   - It reads a bare list, but `compare --output` writes the whole report. Passing that file
     iterates the dict's keys and fails on `int('o')`.
   - It refits every listed key, while the plan says "the 50 largest". A list of thousands would
     run for days, serially; selective keys take about 3 minutes each.
   - It does not check the five thread variables that its docstring requires.
   - One `DataError` at the baseline, for example a refusal that `5535a74b` raises and X141 does
     not, kills the script and loses every row.
   - **Fix:**
     - Accept the report (`report["over_tolerance"]` when it is a dict).
     - Add `--limit 50`.
     - Refuse unless the `THREADS` variables are 1, as `_shard` does.
     - Write a row with `error=...` for a failed key instead of raising.
4. **`compare_rows` leaves out a NaN gap.**
   - A candidate row with a NaN `estimate`, `std_error` or bound gives a NaN `scaled` value,
     because `np.maximum` propagates NaN. `NaN > tolerance` is false, so the key is missing from
     `over_tolerance` and is never attributed.
   - Only `largest_gap_in_standard_errors` (`nan`) and `identical: false` show it.
   - The committed parquets have no NaN, so only a candidate NaN can trigger this.
   - **Fix:** `scaled = np.where(np.isnan(scaled), np.inf, scaled)` before the selection, with a
     one-line test.
5. **`progress.md` is stale.** It still says "frozen for C1 as `claude/x141-c1-run-5`" at
   `5134d28c`, and "review 7 pending". The brief uses `run-6` at `129134cb`.
   - **Fix:** update the branch line and the review state.

## Nits

1. **`wait_run.py` crashes when the log directory is missing.** `stamp.write_text` raises
   `FileNotFoundError` at the first poll and prints a traceback instead of a state line.
   Step 4's `mkdir -p $D` covers X141.
   - **Fix:** create the parent, or skip the stamp.
2. **`run_shell`'s timeout does not bound a push.** On timeout, `subprocess.run(shell=True)`
   kills the shell only. `communicate()` then waits for `git`, which still holds the pipe.
   This predates the change.
   - **Fix:** use `start_new_session=True` and `os.killpg` on timeout.
3. **Plan section 5 refits by "the 50 largest", but names no slice or flag.** Add
   `over_tolerance[:50]`, or minor 3's `--limit`.
4. **Plan section 5 has no sanity check.** Add: "the run-commit refit equals the shard's row
   within tolerance". That check shows the refit is of the declared run on the row thread's
   machine. The selective smoke did it once.
5. **The brief's step 5 does not name the guide's 9-minute fallback.** If a runner falls back,
   it should keep `--checkpoint-every 45`, and minor 1 applies.

## Cost and pass probability

- **Cost.** Unchanged: the trial needs 2 runners for about 7.5 h, the selective 4 runners for
  about 10 h. The B1 and M1 fixes are brief text only, about 10 lines. Minors 1 and 4 are small
  tool and test edits.
- **Pass, operationally, as written:** about 0 %. Every runner would "succeed" while pushing
  nothing that the row thread can use. With B1 and M1 fixed, it is about 85 to 90 %, as in
  review 7.
- **Pass, scientifically.** Unchanged (trial about 90 to 95 %, selective about 95 %). The
  attribution leg is now unlikely to produce a false "moved", given the measured 2e-14
  standard-error gaps.

## Remediation (2026-12-15)

Brief, `tools/wait_run.py`, `rows/X141/c1/refit_keys.py`; code unchanged (`129134cb`).

- **B1.** `push.sh` and step 6 stage with `git add -A -f` (the plans `.gitignore` ignores `*.gz`,
  `*.parquet`, `*.npz`). `push.sh` then checks the branch tip equals the pushed commit and that
  the tracked checkpoint count equals the count on disk, failing (`ckpt-failed`) otherwise.
  Dry run against a clone of plans main (with its `.gitignore`): checkpoints, records, mismatch
  input and `shard-start.json` all reached the remote; a successor restored all of them.
- **M1.** Step 2 tests the worktree with `git rev-parse --is-inside-work-tree`, removes a plain
  folder in its place, and exits with an error on every failure path (unreachable remote,
  fetch or worktree failure), so it prints `ok` only on success; the brief says never to go on
  without `ok`. `push.sh` checks it is in a git worktree before creating anything.
- **Minors.** 1: `wait_run.py` starts no push in the last fifth of a call (at most 5 minutes);
  it falls to the next call. 2: step 4's guard checks the pid's command line with `ps`. 3:
  `refit_keys.py` reads `compare`'s whole report or the list, refits at most 50 keys, refuses
  unless the thread variables are 1, and records a refusal per key instead of aborting (checked
  on the selective smoke key: reproduces the shard row exactly). 4: left as is, noted: a failed
  fit writes no row (it goes to `failures.csv`), and neither committed parquet has a missing
  value, so a NaN can only come from a non-failing fit with a missing standard error, which the
  row-thread reading checks by eye. 5: `progress.md` updated.
- **Nits.** 1: `wait_run.py` now creates the log's directory before its stamp. 2: `run_shell`
  runs the command in its own session and kills the process group on timeout (test added); a
  push gets the reserve less a minute (240 s at 50 minutes). 3: `refit_keys.py` takes the first
  50 of `over_tolerance`. 4: the selective smoke showed the run-commit refit equal to the shard
  row; the plan's reading keeps that check. 5: step 5 names the 9-minute fallback with
  `--checkpoint-every 45`.
