# X141 C1 design review 9 (2026-12-15)

Scope: `rows/X141/brief-c1-cloud.md` at plans `80c11076`, `tools/wait_run.py` (diff against
`origin/main`), `rows/X141/c1/refit_keys.py`. Code at frozen run commit `129134cb`
(`claude/x141-c1-run-6`).

## Verdict: ready

I found no blocker or major defect. The review-8 remediations hold. The findings below are
minor or nits. None of them stops a runner from starting.

## How I checked

- **Mechanical dry run, one Bash call per brief block.** Paths were rewritten from `/tmp/x141`
  to a scratch directory, which I deleted afterwards. The remote was a local bare repository
  seeded with the plans `.gitignore`; the plans clone came from it.
  - Fresh start: step 2 printed `ok`. `push.sh` pushed the checkpoints (`*.pkl.gz`), the
    gzipped records, `mismatch/*.npz` and `shard-start.json`, all despite `.gitignore`. A stray
    `.tmp` file was left out.
  - Repeat push with nothing new: exit 0, no commit.
  - Push after a new checkpoint: one new commit. The tip check and the count check both passed.
  - Network failure in step 2 (origin pointed at a missing repository): it printed
    `STOP: could not reach the remote`, exited 1, and created no worktree.
  - Successor container (`/tmp` wiped, new clone): step 2 took the existing branch (`-B` on
    `FETCH_HEAD`), step 3 restored all 4 checkpoints, the records and the mismatch input, and the
    next push succeeded.
- **`set -eu` interactions.**
  - `grep -c … || true` gives `0`, not an abort, when nothing is tracked.
  - `[ -f failures.csv ] && cp` in step 6 does not trip `set -e`.
  - `push.sh` aborts with an error, as it should, while `$O/checkpoints` does not exist yet.
    That happens only before the primary phase's `mkdir`, or after a launch that was refused.
- **Checkpoints mid-write.**
  - `_work` and `_Spilling` write to `*.tmp` and then call `os.replace`, so `find -name
    '*.pkl.gz'` never sees a half-written file.
  - `ondisk` counts the snapshot `$W`, not the live `$O`, so the count check compares a snapshot
    with itself.
  - Records are written by the hook during the fit, and the checkpoint only after the fit. With
    checkpoints copied first and records second, every checkpoint in a snapshot has its record.
    `_drop_unrecorded` covers torn lines.
- **`wait_run.py`.**
  - `python -m unittest test_wait_run`: 5 tests pass.
  - X141 schedule (`--max-minutes 50 --checkpoint-every 45`, reserve 300 s):
    - The first call starts the clock and never pushes, because the push comes due at 45:00,
      when the reserve already blocks it.
    - Every later call pushes once, at its start.
    - So a push lands about every 50 minutes, early in a call, with about 50 minutes left to
      finish.
  - The other briefs on plans main all pass `--checkpoint-every 60 --max-minutes 50`. These are
    X138 calibrate-b, -c and -f; X158 F2, the F6 acceptance brief, F6 dose-response and F6
    msm-parts; and X165 F10.
    - They now push hourly, at 10, 20, 30 … minutes into a call. Before, they never pushed
      mid-run.
    - Their `--max-minutes 9` fallback has a 108 s reserve and pushes once an hour.
    - I found nothing that breaks for them. A stale stamp left by an earlier run on the same log
      only brings the first push forward.
- **`refit_keys.py`.**
  - `_sample(record, key, cells=)` and `_primary(record, key, frame, cells)` have the same
    signatures at the run commit, at `origin/main` and at the merge base `5535a74b`.
  - `adaptive_tmle_selective.STUDY` and `CELLS` exist at all three commits.
  - `compare_rows` emits `over_tolerance` as `[scenario, replicate, n, gap]`, largest first.
  - `_primary` returns one row per key and has the four value columns.
  - The selective study calls `base.draw_and_fit(record=STUDY, cells=CELLS)`, so the refit uses
    the declared run's seeds.
- **`summarize`** exits 0 whatever its verdict, so step 6's `set -e` cannot drop the results of
  a mismatching shard.

## Minor

1. **A push can still outlast the Bash timeout when `git push` stalls.**
   - **Failure:**
     - `run_shell` allows the checkpoint command 600 s, but the reserve is 300 s.
     - In the other briefs' schedule (`--checkpoint-every 60`), a push may start as late as
       minute 45. If `git push` stalls (it has no timeout of its own), `run_shell` gives up at
       minute 55. The progress command and the print come after that, so the call ends past the
       55-minute Bash timeout.
     - The 9-minute fallback has the same problem: the reserve is 108 s, but the push gets
       600 s.
     - The final push after `finished` or `stopped` is not under the reserve at all.
     - When the Bash tool kills `wait_run`, the runner sees a tool timeout instead of a state
       line. A `git add` or `git commit` killed mid-way can leave `index.lock`, and every later
       push then fails.
     - Separately, on timeout `subprocess.run(shell=True)` kills only the shell. I checked: it
       returns at once, and the `git` child keeps running, orphaned. Review 8's nit 2 said it
       hangs; that part was wrong.
     - X141 itself is barely exposed, because its pushes land at the start of a call.
   - **Fix:**
     - Give the checkpoint command a timeout of `min(600, reserve - 60)`, or raise the reserve
       to cover 600 s plus the 60 s progress command.
     - Run the command with `start_new_session=True` and call `os.killpg` on timeout, so no
       orphaned `git` holds the lock.
     - Optionally, wrap the push in `push.sh` as `timeout 240 git push`.

## Nits

1. **`push.sh`'s branch-tip check fails silently.**
   - **Failure:** `[ "$(git rev-parse HEAD)" = "$(git ls-remote …)" ]` exits 1 under `set -e`
     and prints nothing. This happens when `ls-remote` blips right after a good push. Both
     `<log>.ckpt.log` and the runner's run by hand then show no reason.
   - **Fix:** append `|| { echo "remote tip differs from HEAD"; exit 1; }`.
2. **Step 6 has no failure instruction.**
   - **Failure:** if the final `git push` fails, `set -e` stops the block before
     `git rev-parse HEAD`. The runner might then report without a commit.
   - Repeating step 6 is safe, because `push.sh` rebuilds `$W` and the results are copied in
     again.
   - **Fix:** add one line: "If step 6 fails, run it again; it is safe to repeat. Report only
     after it prints a commit."
3. **Review 8's nits 1 and 5 are neither fixed nor waived in its remediation.**
   - Nit 1: `stamp.write_text` raises when the log directory is missing. Step 4's `mkdir -p $D`
     covers X141.
   - Nit 5: step 5 does not name the 9-minute fallback. Under the fallback,
     `--checkpoint-every 45` still works, with a 108 s reserve.
   - Neither affects X141 as written. Note them as waived, or fix them.

## Not defects (checked)

- **Same-container restart.**
  - Step 2 reuses the worktree.
  - Step 3 skips the restore, because `$O/checkpoints` exists.
  - Step 4's `ps … | grep atmle_equivalence` rejects a recycled pid.
  - The stamp persists, so the first call may push at once, which is harmless.
- **`-B $B origin/main` on a new branch.** The local branch tracks `origin/main`, but every push
  names `HEAD:$B` explicitly, so this is harmless. Plans main has no `x141-c1/` tree, so the
  count check is not polluted.
- **Checkpoint size.** Trial and selective checkpoints hold one row each (`rows_at=None`, no
  sample spill), so a full rebuild and rehash of about 24k files on every push is cheap.

## Remediation (2026-12-15)

- **Minor.** `run_shell` kills the whole process group on timeout; a push's timeout is the
  reserve less a minute (240 s at 50 minutes), also for the final push. Test
  `test_a_timed_out_command_loses_its_children`.
- **Nits.** 1: the branch-tip check prints its reason. 2: step 6 says it is safe to rerun and to
  report once it prints a commit. 3: review 8's nits 1 and 5 are recorded as fixed in its
  remediation.
