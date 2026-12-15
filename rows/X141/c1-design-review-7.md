# X141 C1 study design review 7 (cloud, sharded)

**Verdict: amend.** There are no blockers. Every remediation of review 6 holds against the code
and the brief. A runner that follows the brief as written, in the 50-minute mode, pushes,
restores and resumes correctly.

Two majors remain:

- **The shared `wait_run.py` change.** In the guide's 9-minute fallback it pushes on every call
  and runs past the Bash timeout. That fallback is open to the X141 runners too, and the change
  also reaches other rows' briefs.
- **The new attribution rule in plan section 5.** It can call rounding noise "X141 moved the
  study" and so trigger a regeneration and an ask to Eric.

The first must be fixed before launch, in the tool or in the brief. The second must be fixed
before the row thread runs `compare`. Neither fix needs a code change at `5134d28c`, a review run
or a new smoke.

- **Read:**
  - Plans `claude/x141-c1-cloud` at `0a122ba3`: `brief-c1-cloud.md`, plan section 5 (C1 bullets
    and "C1 in the cloud, sharded"), `tools/wait_run.py`, `tools/test_wait_run.py`, `guide/studies.md`
    ("Runner briefs"), and the other briefs that call `wait_run.py`.
  - The branch tip moved to `15c996c4` during the review. That commit changes only
    `progress.md`.
  - Code `5134d28c`: all of `tests/canonical/atmle_equivalence.py`, and `git diff dbe86679
    5134d28c`.
  - Code `5134d28c`, the study side: `replication.fit_replicates`, `fit_primary`, `_work`,
    `_run`, `_count_kills`, `checkpoint_file`, `_ident` and `in_shard`;
    `adaptive_tmle_trial.draw_and_fit`; `StudyRecord.sizes`; `.gitignore`.
  - The committed `replicates.parquet` of both studies. Both have an `n` column, and their keys
    are unique.
- **Tests:**
  - `pytest -q tests/unit/test_atmle_equivalence_hook.py`: 20 passed in 3.4 s.
  - `python -m unittest discover -s tools -p "test_wait_run.py"`: 5 passed.
- **Probes:**
  - `gzip -1 -c` of a file that grows while it is read: gzip 1.12 warns and exits 0, three of
    three times.
  - `find -exec cp --parents {} \;` over 23,800 small files took 36 s on an idle 4-core
    container. The same copy with `-exec cp --parents -t DIR {} +` took 0.4 s.
- **Counts:** blocker 0, major 2, minor 6, nit 7.

## What holds (verified; the next reviewer need not re-derive)

1. **B1.**
   - Step 5 passes `--checkpoint-every 45` with `--max-minutes 50`. The timed push therefore runs
     at minute 45 of every call, inside the loop, and the call returns about minute 50.
   - The deadline push is inert here, because `ckpt` is already `ok`.
   - The new test exercises the deadline push.
2. **B2: the copy order.**
   - `HookedPrimary._write` fsyncs the record line in `finally`, inside `fit_one`. `_work`
     writes `.tmp` and `os.replace`s it to `.pkl.gz` only after `_fit` returns.
   - `push.sh` copies only `*.pkl.gz` (written atomically), and copies them before it gzips the
     records.
   - So every checkpoint in a snapshot had its record line on disk before the records copy began.
3. **B2: `_drop_unrecorded` matches the driver's names.**
   - **Path.** `checkpoint_file(implementation, "primary", scenario, replicate)` under
     `output/checkpoints` is the driver's `root/implementation/label/<_ident>.pkl.gz`.
   - **Ident.** `_ident` stringifies its parts and takes `int(replicate)`. `cell_of` is `key[0]`,
     a scenario name, and both studies' `SCENARIOS` are dicts keyed by `str`.
   - **Keys.** The JSON record keys decode to `[str, int, int]`, so `(scenario, replicate)` from
     the records equals the loop's `(str, int)`. No valid checkpoint is deleted for a type
     disagreement.
   - **Failures.** A failed fit still writes its line in `finally`, so its checkpoint is kept.
   - **Partial restores.** A restore that copied the checkpoints and then failed while gunzipping
     makes `_drop_unrecorded` delete the unrecorded checkpoints. That is the safe direction.
4. **B2: the shard checks itself.** `shard.json` carries `complete`, `match`,
   `missing_keys[:20]` and `dropped_checkpoints` from `summarize(..., study, shard)`.
5. **M1: the restore.**
   - The step 3 condition (`$W/checkpoints` exists and `$O/checkpoints` does not) restores in a
     successor and never twice.
   - The restored records keep their `<pid>.jsonl` names. A successor worker with a colliding pid
     appends behind a leading `\n`, which is harmless.
   - `git worktree prune` precedes `worktree add`.
6. **`shard-start.json` never refuses a legitimate resume.**
   - Step 3 does not restore it, so a successor writes a fresh one at the same pinned commit.
     Step 1 checks out `5134d28c` detached.
   - A same-container relaunch reads its own file at the same commit.
   - Nothing the run writes dirties the tree: `__pycache__`, `.venv` and `*.egg-info` are ignored,
     and the venv is in `/tmp`.
   - The guard does not span containers (nit 6).
7. **M2: shell state.**
   - Every block after step 1 sources `/tmp/x141/env.sh` and `cd`s.
   - The env heredoc is unquoted on purpose, so it expands `$S $I $K $N` when it is written.
   - The push heredoc is quoted, so it expands at run time.
   - The `--progress-cmd` glob is quoted, so `run_shell` expands it.
8. **Minors 3 and 5, and nit 2, of review 6.**
   - **Summary.** `summarize --shard i/k` checks the declared key set and slug.
   - **Several shards with `--shard`.** Given every shard's directories, it reports the other
     shards' keys as `unexpected_keys` and `complete: false`, which is correct.
   - **Several shards without `--shard`.** Given `DIR1 ... DIRk`, it checks the whole run, as the
     row-thread section says.
   - **`compare`.** It joins on `(scenario, replicate, n)` and refuses repeated keys. Both
     committed parquets have `n` and unique keys.
   - **`in_shard`.** It delegates to `replication.in_shard`.
9. **The shard sizes are right.**
   - **Selective:** 2,400 replicates over 4 shards is 600 per shard, times 2 scenarios = 1,200
     keys (`N=1200`).
   - **Trial:** 2,800 replicates over 2 shards is 1,400 per shard, times 17 scenarios = 23,800
     keys (`N=23800`).
   - **Smokes:** shard 1/1200 holds 4 keys and shard 1/1400 holds 34.
10. **gzip of a record file being appended to.** It yields a valid `.gz` whose last line may be
    torn. That replicate's checkpoint is not in the snapshot, so the replicate is refitted, and
    `records()` skips the torn line.

## Major

### M1. The `wait_run.py` deadline push breaks the 9-minute fallback, here and in every other brief

- **Where:** `tools/wait_run.py`, lines 115-123, and `guide/studies.md`'s fallback ("If the long
  timeout is refused ... `--max-minutes 9` with timeout `600000`").
- **Failure 1: the cadence.**
  - The deadline push fires whenever a call has not pushed yet. So the push interval becomes
    `min(--checkpoint-every, --max-minutes)`.
  - In the fallback mode that means a push every 9 minutes. That holds for the X141 runner
    (`--checkpoint-every 45 --max-minutes 9`) and for every brief with `--checkpoint-every 60`.
  - The X169-F2 `brief-regen.md` push tars the whole run cache, splits it into 90 MB parts and
    commits them. At a 9-minute cadence it would bloat the plans repo by a full tarball per call.
  - Before this change, the same briefs never pushed mid-run. That is review 6's B1, the defect
    this change was meant to fix.
- **Failure 2: the overrun.**
  - The deadline push runs *after* the deadline. The call then lasts `--max-minutes` plus the
    push (`run_shell` allows up to 600 s), plus the progress command.
  - The fallback's Bash timeout leaves 1 minute of margin. A trial-shard push needs more: it
    copies about 23,800 checkpoints (36 s idle for the `-exec \;` copy alone), then runs
    `git add` and the push.
  - So the Bash tool kills the call mid-push, every call. That can leave `index.lock` in the
    checkpoint worktree, after which every push fails.
  - The runner sees a tool timeout, not a state line.
  - In the 50-minute mode, the other briefs' deadline push gets 5 minutes of margin, which a
    large push can also exceed.
- **Fix (tool):**
  - Keep the last successful push time across calls in `<log>.ckpt.stamp`. Push when
    `time.time() - stamp >= --checkpoint-every`, never merely because a call is ending.
  - Schedule that push before the deadline, at `deadline - reserve` (for example
    `reserve = min(5 min, max_minutes / 4)`), so that the call still returns by `--max-minutes`.
  - Test both points: two short calls with `--checkpoint-every` above their sum push once, and a
    call whose push is due near its end returns by `--max-minutes`.
  - Also have the guide say that a push must fit inside the margin between `--max-minutes` and
    the Bash timeout.
- **Fix (brief, if the tool is left alone):**
  - Name the fallback explicitly: `--max-minutes 7 --checkpoint-every 6`, Bash timeout `600000`.
    The timed push then runs inside the loop with about 3 minutes to spare.
  - Accept that this pushes every call.
  - Also adopt nit 2's faster copy.
- **Scope:** the change is on `claude/x141-c1-cloud` only. Runners on main's copy get the old
  behaviour, which is fine for this brief at 45/50. The harm to other rows starts when this
  branch merges.

### M2. The new attribution rule can call rounding noise "X141 moved the study"

- **Where:** plan section 5, "C1 in the cloud, sharded": "a tolerance of `1e-10` relative", and
  "Equal values (to `1e-12` relative) mean the gap is main's own drift ... different values mean
  X141 moved that study, and 'study moved: none' fails".
- **Failure 1: near-zero values.**
  - `compare_rows` divides by `|committed|`, floored at `1e-300`. Some trial scenarios have a null
    effect, so some `estimate`, `ci_lower` or `ci_upper` values sit within about `1e-5` of zero.
    Over about 95,000 bounds a handful will.
  - A `1e-15` absolute rounding difference there is a `1e-10` relative gap, so the key is
    flagged.
  - The plan refits "the 50 largest gaps". Those are exactly these near-zero values.
  - The baseline test then asks for candidate = `5535a74b` to `1e-12` *relative* on the same
    near-zero value. Any last-bit difference between X141's sparse path and the dense one fails it:
    `_fit_kept`'s refits, `_unit`'s `columns=` path, or a coefficient that C1 itself accepts to
    `1e-8`.
  - The result is a false "X141 moved", the regeneration route, and, for the selective, an ask
    to Eric to re-pin `s6_cv`.
- **Failure 2: the two tolerances disagree.** The baseline test (`1e-12`) is a hundred times
  stricter than the flag (`1e-10`). It is also far stricter than the per-call rule that defines
  "study moved: none". A gap that X141 contributes at `1e-11`, beside main's drift at `1e-9`, is
  attributed wholly to X141.
- **Fix:**
  - Use one mixed tolerance for both steps, scaled to the column:
    `|a - b| <= 1e-10 * max(|b|, s)`, with `s` the key's `std_error`, or the column's median
    absolute value.
  - Attribute to X141 only when `|candidate - baseline|` fails that same test.
  - Select the refitted keys by that scaled gap.
  - If more than 50 keys are flagged, say that the unrefitted keys stay unattributed, and report
    them by count. The verdict is then a 50-key sample.
  - Name the refit command, or the script the selective smoke used, so the row thread does not
    improvise it.

## Minor

1. **The rate check has no run-elapsed time.**
   - `wait_run`'s `elapsed=` is the call's own (at most about 50 minutes). After a restore,
     `progress` also includes the restored lines.
   - A runner that divides `progress` by `elapsed` overstates the rate about threefold at the
     2-hour check, and the check never fires.
   - **Fix:** in step 4, append `date +%s` and the `reusing N` count to `$D/launches`. The rate
     check is then `(progress - N_reused) / (now - last launch)`, and the brief gives the
     one-liner.
2. **A relaunch has no liveness guard.**
   - "After a container restart: steps 1 to 5 again", or a runner that loses its place after a
     compaction, can run step 4 while the first driver is alive in the same container.
   - The second driver's `fit_replicates` runs `_count_kills` at start. That deletes the first
     driver's in-flight `.started` and `.tmp` files and counts kills against them.
   - The first driver's `os.replace(temporary, ...)` then raises `FileNotFoundError`, and the run
     dies. Meanwhile two pools oversubscribe 4 cores.
   - **Fix:** start step 4 with the guard below, and repeat it in step 5's `stopped` path.

     ```bash
     if [ -f $D/pid ] && ps -p $(cat $D/pid) -o args= | grep -q atmle_equivalence; then
       echo "already running"
       exit 0
     fi
     ```

     `ps ... | grep` and not `kill -0`, because a pid in a kept `/tmp` may have been reused.
3. **The mismatch inputs are never pushed.**
   - `$R/mismatch/*.npz`, the inputs that plan section 5's diagnosis reads, are copied by neither
     `push.sh` nor step 6.
   - They are lost at a restart, and deleted at cleanup.
   - **Fix:** in step 6 (and in `push.sh`), add
     `[ -d $R/mismatch ] && cp -a $R/mismatch $W/mismatch`. That is at most 20 files per worker
     process.
4. **A transient fetch failure in step 2 forks the branch from main.**
   - In a successor, a network error in `git fetch origin $B` takes the `else` branch. That
     creates `$B` from `origin/main`, step 3 finds no snapshot, and the shard restarts from zero.
   - The first push is then rejected as non-fast-forward, which gives `ckpt-failed`, and a runner
     may "fix" it with `--force`, destroying the snapshot.
   - **Fix:** first run `git ls-remote --exit-code origin refs/heads/$B`.
     - Exit 0 means fetch and use the branch.
     - Exit 2 means start from main.
     - Anything else means stop and retry.

     Also add to the `ckpt-failed` line: "never force-push".
5. **The C1 bullets of plan section 5 contradict the new paragraph.**
   - The declared bullet at lines 528-534 still says the diff runs "on the venv the committed
     runs used". It also says values that differ "while every C1 call matches are a change that
     predates this row; they are reported to Eric, not attributed to X141".
   - The new paragraph replaces both statements, but the bullet is still the declared rule.
   - **Fix:** amend the bullet to point to the new attribution rule (with M2's tolerance).
6. **Step 2 errors on a same-container restart.**
   - When `/tmp` survived, `git worktree add` prints
     `fatal: '/tmp/x141/ckpt-…' already exists`, and the block still ends with `ok`.
   - That is harmless, but a mechanical runner may stop on it or improvise.
   - **Fix:** wrap the `if git fetch …` part in `if [ ! -d /tmp/x141/ckpt-$S-$I ]; then …; fi`.

## Nits

1. **`push.sh`'s variable check.** `[ -n "$R" ] && [ -n "$O" ] && [ -n "$B" ]` under `set -e`
   exits only if the *last* test fails; bash ignores a failure earlier in an `&&` list.
   - **Fix:** use `: "${R:?}" "${O:?}" "${B:?}" "${W:?}"`.
   - `W` matters most, because of `rm -rf $W`.
2. **The checkpoint copy.** `find … -exec cp --parents {} $W.new/checkpoints/ \;` forks once per
   file: 36 s idle for 23,800 files, more under load.
   - **Fix:** use `-exec cp --parents -t "$W.new/checkpoints" {} +`, which took 0.4 s.
3. **The records gzip.** It writes "file size changed while zipping" into the ckpt log on every
   push (exit 0 on gzip 1.12).
   - **Fix:** use `gzip -1 -n < "$f"`, which avoids the warning and drops the mtime and name from
     the header, so git deltas the growing `.gz` files better.
4. **Broken lines after a restore.** A restored snapshot can end a record file with a torn line,
   so the shard's and the union's `broken_lines` are non-empty although `complete` and `match`
   are true.
   - **Fix:** say in the row-thread section that `broken_lines` is expected after a restore, and
     that `missing_keys` and `unexpected_keys` decide.
5. **Step 6 has no `set -e`.** A failed final push still prints `git rev-parse HEAD`, and that
   commit is reported as if it were on the remote.
   - **Fix:** end the block with `git ls-remote origin $B`, and report the remote's hash.
6. **`shard-start.json` is neither pushed nor restored.** The commit guard therefore does not
   span containers. This is harmless while step 1 pins `5134d28c`, but cheap to close.
   - **Fix:** have `push.sh` copy `$O/shard-start.json` into `$W`, and have step 3 copy it back.
7. **Two small wording points.**
   - Step 1 runs `git fetch` on every restart, while the repository bullet says "never fetch …
     during the run". Say "except step 1's fetch of the frozen branch".
   - `summarize --expected` still bypasses the key and slug checks. It is fine for smokes, but say
     so in the `--expected` help text.

## Cost and pass probability

- **Cost.** Unchanged from review 6: trial 2 runners x about 6 to 8 h, selective 4 x about
  10 h. The fixes cost minutes of brief and tool text.
- **Pass, operationally.**
  - In the 50-minute mode as written: about 85 to 90 %.
  - If a runner falls back to the 9-minute mode with the current tool, M1 makes failed pushes
    likely on the trial shards.
- **Pass, scientifically.** Unchanged (trial about 90 to 95 %, selective about 95 %). M2 bears on
  the end-to-end attribution, which, unfixed, could turn a clean C1 into a false "moved"
  verdict.

## Remediation (2026-12-15)

Code `129134cb` (frozen as `claude/x141-c1-run-6`), brief, plan section 5, `tools/wait_run.py`.

- **Major 1.** The deadline push is gone. `wait_run.py` keeps the last push's wall time in
  `<log>.ckpt.stamp`, so `--checkpoint-every` counts across calls: a 50-minute call with a
  60-minute interval pushes on the second call, and the 9-minute fallback pushes hourly, not every
  call. Pushes happen only inside the wait, never after the deadline. Test
  `test_the_push_interval_counts_across_calls` replaces the deadline test.
- **Major 2.** `compare` measures every gap in the committed row's standard errors and lists the
  keys above `1e-10` of them (`over_tolerance`, largest first). The plan uses the same scaled
  tolerance for the flag and the baseline agreement, names the refit script
  (`rows/X141/c1/refit_keys.py`, run at `5535a74b` and the run commit), and treats 50 refitted
  keys as a sample. Selective smoke: one key at 5e-8 standard errors; refit at the candidate
  reproduces the shard row exactly, and at `5535a74b` it did too.
- **Minors.** Rate check now compares growth between calls; step 4 refuses a second launch while
  the pid lives; mismatch inputs and `shard-start.json` are pushed and restored; step 2 checks the
  branch with `ls-remote --exit-code` and stops on a network error instead of starting from main;
  step 2 skips an existing worktree; the old end-to-end bullet now points to the cloud rule.
- **Nits.** `${VAR:?}` checks, `find ... -exec cp --parents -t ... {} +`, `gzip -n`, `set -e` in
  step 6, torn-line note in the row-thread section, fetch wording, `--expected` help text.
- Dry run: steps 2 and 3 extracted from the brief ran against a local bare remote: push, re-run
  of step 2 on an existing worktree, successor restore (checkpoints, records, mismatch,
  `shard-start.json`).
