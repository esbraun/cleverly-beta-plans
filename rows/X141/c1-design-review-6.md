# X141 C1 study design review 6 (cloud, sharded)

**Verdict: amend.** The design is sound. The shard path fits the declared run's own calls, the
controls ride inside the primary loop and are recorded, and the union check is right in
principle. But the brief as written would run 6 runners for 8 to 10 h each with **no
checkpoint push while a run is alive**. A successor container would also **not restore**, and
the copy order of the push script can **lose a replicate's record forever** while its
checkpoint survives. All three fixes are a few lines of brief text, and one guard is a few
lines of code. No review run is needed after the fixes. A re-smoke of one shard's push,
restore and relaunch cycle (minutes) is advisable.

- **Read:**
  - Plans `claude/x141-c1-cloud` at `a4e5d2d8`: `brief-c1-cloud.md`, plan section 5 ("C1 in the
    cloud, sharded" and the C1 paragraphs).
  - Plans `guide/studies.md` ("Runner briefs", "Where a study runs", "Scratch and caches"),
    `guide/environment.md` ("Cloud sessions", "Traps"), `tools/wait_run.py` (same as main).
  - Code at `dbe86679`: `tests/canonical/atmle_equivalence.py` (all of it), the new tests, and
    `tests/studies/adaptive_tmle_trial.py` (`_primary`, `_sample`, `draw_and_fit`,
    `controls_table`).
  - Also `adaptive_tmle_selective.py`, `adaptive_tmle_trial_properties.py`, and
    `replication.fit_primary`, `fit_replicates`, `_run`, `_work` and `_count_kills`.
  - Also `regenerate._python_phase` and `_arguments`, and `git diff ddd8f329 dbe86679`
    (874e935c differs from ddd8f329 only in a test).
  - Also `git diff 65a9ed7f 5535a74b` on the learner and inference paths, the X148-F11 brief,
    main's committed `run.log`s, and the laptop trial `summary.json` and records.
- **Tests:** `pytest -q tests/unit/test_atmle_equivalence_hook.py` at `dbe86679`: 17 passed, 3.4 s.
- **Counts:** blocker 2, major 3, minor 7, nit 3.

## What holds (the next reviewer need not re-derive)

1. **The shard fits the declared run's calls.**
   - **Keys.** The declared run calls `study.draw_and_fit(replicates=PRIMARY_REPLICATES,
     n=PRIMARY_N, n_jobs=J)` (`regenerate._python_phase`), with the module's own `STUDY` and,
     for the selective, `cells=CELLS`. `_shard` calls the same function with `STUDY.replicates`
     and `STUDY.n`, which equal those constants (trial 2,800 x n 4,000 with `LADDER_N`;
     selective 2,400 x 3,200). So `record.sizes(n)` yields the same per-scenario sizes and the
     same keys `(scenario, replicate, n)`.
   - **Per-key inputs.** Each one is a function of the key alone:
     - the draw is `replicate_seed(record, scenario, replicate)`;
     - the fold seed is `stream_seed(record, "fold_partition", scenario, replicate)`;
     - the cells are `CELLS[scenario]`;
     - the checkpoint ident is `_ident(implementation, "primary", cell, replicate)`.
   - **Position.** Nothing reads it beyond scheduling. `position` feeds only a `Collector`,
     which `fit_primary` does not pass. `SYSTEMATIC_PREFIX` only orders the first 20 keys per
     cell and stops the run if all 20 fail. `_RowCheck(None)` is per value.
   - **The patch reaches the workers.** `draw_and_fit` looks up `_primary` as a module global
     at call time, so the `HookedPrimary` patch reaches `partial(_primary, ...)`. The workers
     unpickle it by reference and call their own, unpatched `_primary`.
2. **No C1 evidence lies outside the primary loop.**
   - `adaptive_tmle_trial_properties` returns an empty table; there is no property cell.
   - Every control (K1 to K6, the ladder, the efficiency contrast) is fitted inside
     `fit_cell` -> `_control`, under `HookedPrimary`. `controls_table` only bootstraps rows.
   - So the laptop's 47,600 = 2,800 x 17 lines are all the declared run ever records. The shard
     records exactly those calls.
   - The plan's sentence "the properties and controls of a declared run record nothing" is wrong
     about controls (nit 1) but harmless.
3. **The union is right in principle.**
   - The shards are disjoint and cover the run: `replicate % k`, every scenario.
   - The record key is `(slug, scenario, replicate, n)`. Per-shard record directories make pid
     collisions across machines harmless. A pid reused within one shard appends to the same
     file, and the leading `\n` isolates a torn line.
   - Duplicates resolve by `written_ns`, and verdict conflicts are listed.
4. **The trial rerun is required and enough.**
   - The merge (`f20cafb1`) leaves the selection and dictionary code alone apart from
     refusal wording. But it changes the nuisance path (`_nuisance.py`, the
     `_sklearn_logistic` wrappers, `carried_threads`), so every selection input differs from
     874e935c's.
   - The plan's rule ("any later change of library code reruns C1") therefore applies, and
     a rerun at `dbe86679` covers the final code.
5. **The placement fits the 24 h limit.**
   - Trial: main's own run on 4 cloud cores (X148-F11 at 65a9ed7f) took 28,336 s for all
     47,600 replicates without the hook. The laptop's hook reference added about 38 % (135,972
     reference-seconds of about 143 core-hours). Two shards are then about 5.5 to 7.5 h each,
     consistent with the brief.
   - Selective: X148-F11's cloud smoke (8 keys in 331 s on 4 cores, imports included) agrees
     with the brief's 235 s a pair. Four shards are then about 10 to 12 h each.

## Blockers

### B1. No checkpoint is ever pushed while a shard runs

- **Where:** brief step 5's `wait_run.py` call, which has `--max-minutes 50` and no
  `--checkpoint-every`. The tool's default is 60 minutes.
- **Failure:** `wait_run.main` sets `next_ckpt = start + 60 min` and `deadline = start + 50 min`
  at every call. The loop returns at the deadline, before `next_ckpt`, and the timer restarts
  with the next call.
  - So `--checkpoint-cmd` runs only when the process has ended (finished or stopped), never
    mid-run.
  - A container restart at hour 9 of a 10 h selective shard leaves the branch empty. The
    successor starts from zero, and two restarts can push a shard past 24 h.
  - The fallback `--max-minutes 9` has the same defect.
- **Fix:** add `--checkpoint-every 45` (any value below `--max-minutes`) to the step 5 call.
- **Same defect elsewhere (outside X141):** the same pairing, `--checkpoint-every 60
  --max-minutes 50`, is in these briefs:
  - `external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/regen/brief-cloud-dose-response.md`, `brief-cloud-dose-response-2.md`
    and `brief-msm-parts.md`;
  - `external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/runner-brief.md` and `external-review/library-audit-2026-12-06/evidence/X158/fixes/F2/brief.md`;
  - `rows/X138/brief-calibrate-b.md`, `brief-calibrate-c.md` and `brief-calibrate-f.md`;
  - X169-F2's `brief-regen.md` and `brief-moves.md` (archived with X169: `archive/INDEX.md` gives the commit).

  None of those runners pushed mid-run. The durable fix belongs in `tools/wait_run.py`:
  - run the checkpoint command at the deadline too, or keep the last push time in
    `<log>.ckpt.stamp` across calls;
  - also make `guide/studies.md` say that `--checkpoint-every` must be below `--max-minutes`.

### B2. The push copies records before checkpoints, so a restore can lose a replicate

- **Where:** the push script, which runs `cp -a $R $W/records` and then
  `cp -a $O/checkpoints $W/checkpoints`.
- **Why the order matters:** in a worker, `HookedPrimary` fsyncs the record line in its
  `finally`, and only then does `_work` write and rename the checkpoint. So a local checkpoint
  always implies a complete record.
- **Failure:**
  1. A replicate finishes between the two `cp`s. The trial completes about one replicate a
     second on 4 cores, and copying 20,000+ small checkpoint files takes seconds.
  2. The snapshot then holds its checkpoint without its record line, or with that line torn.
  3. A successor restores the snapshot, `_load` reuses the checkpoint, and the replicate is
     never fitted, and so never recorded, again.
  4. `summarize` reports `complete: false`. Under "Do not interpret, rerun or change
     anything", that is a dead end needing manual surgery in the row thread.
- **Fix:**
  - **Brief:** copy `checkpoints` first and `records` second. Any checkpoint in the snapshot
    then had its record fsynced before the records copy began.
  - **Code (belt and braces):** in `_shard`, before `draw_and_fit`, delete each checkpoint of
    the shard whose key has no decodable record line. Use
    `replication.checkpoint_file(STUDY.implementation, "primary", scenario, replicate)` against
    `records(record_dir)` to find them, and print how many were dropped. The replicate is then
    refitted and recorded.
  - **Code, check at the end:** `_shard` should run `summarize(record_dir, expected=len(mine))`.
    It should write `complete`, `match` and the missing keys into `shard.json`, so an
    incomplete shard is visible at the runner and not first at the union.

## Major

### M1. Step 3 never restores in a successor container

- **Failure:** step 1 runs `mkdir -p $D`, and step 3 restores only "if … exists and `$D` does
  not". Read literally, a successor never restores.
  1. It starts from zero.
  2. Its first push runs `rm -rf $W/records $W/checkpoints` and replaces the predecessor's
     snapshot at the branch tip.
- **Fix:** make the condition "`$O/checkpoints` does not exist", and spell out the commands:

  ```bash
  W=/tmp/x141/ckpt-$S-$I/x141-c1/$S/s$I
  if [ -d $W/checkpoints ] && [ ! -e $O/checkpoints ]; then
    mkdir -p $O && cp -a $W/checkpoints $O/checkpoints && cp -a $W/records $R
    find $O/checkpoints \( -name '*.started' -o -name '*.tmp' \) -delete
  fi
  ```

  Without the `find`, every in-flight replicate in the snapshot counts as a kill. Each then
  runs alone (`_run` gives a task with a kill count its own pool), which costs about 4 x 235 s
  of near-idle machine on the selective.

  Also add `git worktree prune` before step 2's `worktree add`. Suppose a restart clears
  `/tmp` but keeps `/home/user`. `git worktree add /tmp/x141/ckpt-…` then fails with
  "missing but already registered worktree", or "`$B` is already used by worktree". The `||`
  branch fails the same way.

### M2. Shell state does not persist between the runner's Bash calls

- **Failure:** the runner's Bash tool keeps `cd` (inside the working dirs) but no variables or
  exports between calls. The brief sets `S I K N D R O B PY` and the five thread variables in
  step 1, then uses them in later code blocks. A mechanical runner that issues each block as
  its own call gets the following:
  - step 4 runs `nohup -m tests…` (an empty `$PY`) or is refused for unset `OMP_NUM_THREADS`;
  - the push script's unquoted heredoc expands `$R`, `$O` and `$B` to empty strings at write
    time, giving a script that fails (`ckpt-failed`) or pushes to `HEAD:`;
  - the `--progress-cmd` reads `/*.jsonl`.

  Each failure is visible, but each costs turns and invites improvisation.
- **Fix:**
  - Write the names once to `/tmp/x141/env-$S-$I.sh`, with the exports, `PY`, `B` and
    `export PYTHONPATH=/home/user/cleverly-tmle` (as X148-F11's brief did).
  - Start every later block with `source /tmp/x141/env-<S>-<I>.sh && cd /home/user/cleverly-tmle`,
    literal values in the brief's example.
  - Steps 4 and 6 need the `cd` too: `python -m tests.…` fails from `/home/user`, which is where
    the shell returns after step 6's `cd /tmp/x141/ckpt-…` or any call outside the working
    dirs.
  - Have the push script `set -u` and check `[ -n "$R" ]`.

### M3. The end-to-end `compare` cannot attribute a gap

- **Where:** plan section 5 says "a gap with every call matching predates this row".
- **Why that is unsound:**
  1. **The hook covers only part of X141.** It compares only `select_working_model` and
     `WorkingDictionary.fit`. X141 also changes code downstream of selection:
     - `_fit_kept` (+272 lines: the guard and the refits at the selected widths);
     - `_unit`, which now reads `phi(w, selected)` and `psi(w, a, selected)`, a `columns=`
       path the hook checks only on every other column;
     - the streamed `_Columns` inputs.

     A gap with every call matching can therefore be X141's.
  2. **Main has moved since its parquet.** The committed parquet is from main at `65a9ed7f`.
     The merged main is `5535a74b`, and between them the learner and inference paths changed:
     the `_sklearn_logistic` wrappers, `DefaultLibrary` with `threads_per_fit`, and
     `_nuisance`. So a gap can equally be main's own drift.
  3. **The selective comparison is unverified.** The trial smoke matched to 3e-14, but the brief
     reports no selective smoke compare.
- **Fix:**
  - **Before launch:** run `compare` on the selective smoke rows now. They are 4 keys, and the
    run is free.
  - **In the plan:** state a tolerance. `identical` will be false at 3e-14, so give a number,
    for example `1e-10` relative on `estimate`, `ci_lower` and `ci_upper`, and say what a gap
    above it triggers.
  - **Attribute any key above the tolerance with a baseline:** refit those keys at `5535a74b`
    (merged main, no X141) and at `dbe86679`, both without the hook, on one machine.
    - If they agree, the gap is main's drift since 65a9ed7f.
    - If they differ, it is X141's, and "study moved: none" fails for that study.

    Drop the sentence "a gap with every call matching predates this row".

## Minor

1. **The first-checkpoint rate check and a stop rule are missing.**
   - The guide requires a rate check at the first checkpoint, and the brief has none. The
     selective's 10 h rests on 4 keys from 2 replicates.
   - Add: "at the first check after 2 h, compare `progress` with N x elapsed / estimate. If it
     projects a finish beyond 20 h, report to the row thread."
   - Add a relaunch limit: "if a relaunch stops with the same error twice, report and stop". A
     deterministic `SystematicFailure` or `KilledReplicate` otherwise loops.
2. **The stack floats per container.**
   - `uv pip install -e ".[dev]"` resolves at install time, so six containers installed over a
     day can differ. C1's per-call rule does not care, but `compare` does.
   - Use `UV_PROJECT_ENVIRONMENT=/tmp/x141/venv uv sync --locked --extra dev`. The lock has
     scikit-learn 1.9.1, which matches main's X148-F11 stack.
   - In the row-thread step, check that every `shard.json` has the same `commit`,
     `installed_distributions` digest and `modules`.
3. **`summarize` checks a count, not the key set.**
   - Foreign lines can make up the count of a run with a missing key: a smoke at another `n`,
     the other study's records, or a wrong `--expected`. The positional `study` is only used for
     the default count, and the lines' `study` slug is never checked.
   - Add `--shard i/k` (and a default of the whole run). Build the declared key set from
     `STUDY.sizes(STUDY.n)` and report `missing_keys` and `unexpected_keys`. Make `complete`
     mean that both are empty and every line's slug is the study's.
4. **The shard command does not record its commit at the start.**
   - `_shard` reads `git rev-parse HEAD` only at the end. A resume on a different checkout
     would mix two codes under one `shard.json`.
   - At the start, write `shard-start.json` with the commit, `git status --porcelain` and the
     module hashes. Refuse a resume whose checkpoints were made under a different commit, or
     under a dirty tree.
5. **`compare_rows` assumes unique keys.**
   - A `rows.parquet` passed twice doubles `joined` silently.
   - Use `merge(..., validate="one_to_one")`, or assert that the keys are unique on both
     sides, and include `n` in the key.
6. **No test reaches `_shard` or the study's key layout.**
   - The partition test uses synthetic keys. Nothing pins that `key[1]` is the replicate in
     `draw_and_fit`'s keys, or that `_shard` restores `replication.fit_primary` and passes the
     filtered list.
   - Add a test that patches `replication.fit_primary` to capture the keys of
     `adaptive_tmle_selective.draw_and_fit(replicates=4, n=...)`, under each shard of 2. It
     should assert that the union equals the unsharded list and that each shard holds every
     scenario.
7. **The push copies scratch, and the trial records are large.**
   - The push copies `*.started` and `*.tmp`. Exclude them, for example
     `rsync -a --exclude '*.started' --exclude '*.tmp'`.
   - A trial shard's records reach about 150 MB raw: about 6.4 KB a replicate from the laptop
     records, or about 38 MB per worker file at 4 workers. That is under GitHub's 100 MB
     per-file limit only while there are 4 or more workers.
   - Either gzip the copies (`gzip -1`, with the restore gunzipping), or state the
     `nproc >= 4` assumption.

## Nits

1. Plan section 5: replace "the properties and controls of a declared run record nothing" with
   "there is no property cell, and every control is fitted inside `_primary`, so the shards
   record every call a declared run records".
2. `in_shard` and `parse_shard` duplicate `replication.in_shard` and
   `primary_shards.parse_shard`. Use `replication.in_shard(key[1], (i, k))`, keeping `1/1` for
   smokes.
3. The checkpoint branch name `claude/x141-c1-$S-s$I` departs from the guide's
   `<run branch>-ckpt`. Either is fine; say so in the brief. Cleanup should wait for the row
   thread to confirm receipt, as the guide says.

## Cost and pass probability

- **Cost:**
  - Trial: 2 runners x about 6 to 8 h.
  - Selective: 4 runners x about 10 to 12 h.
  - About 6 x 1 h of setup and pushes, about 12 runner turns each at a 50-minute check.
  - The added cost of the fixes is negligible.
- **Pass, by study:**
  - **Trial.** The laptop run's smallest risk gap was 4.4e-12, with coefficients agreeing to
    4e-12. The new inputs (another platform, the merged nuisances) are a fresh draw of about
    400,000 selection calls, so a rounding-level index flip is possible but unlikely. I put a
    clean trial at about 90 to 95 %.
  - **Selective.** Its smallest gap so far is 2.4e-9. I put it at about 95 %.
  - **If a flip occurs,** the near-tie diagnosis of plan section 5 applies, and the row is not
    lost.
- **Pass, operationally:** with B1, B2, M1 and M2 fixed, the chance that all six shards finish
  cleanly is about 85 to 90 %. As written, a single container restart wastes a shard (B1, M1)
  or can make C1 uncompletable (B2).
- **Compare:** the trial is likely to show 1e-14-level gaps. The selective is unknown until
  M3's smoke compare.

## Remediation (2026-12-15)

Code `5134d28c` (frozen as `claude/x141-c1-run-5`), brief `brief-c1-cloud.md`, plan section 5,
plans `tools/wait_run.py`.

- **B1.** `tools/wait_run.py` now pushes once at `--max-minutes` when it has not pushed in that
  call, so every brief with `--checkpoint-every` at or above `--max-minutes` pushes again (new
  test in `tools/test_wait_run.py`). The brief also passes `--checkpoint-every 45`.
- **B2.** The push script copies checkpoints before records. `_shard` deletes each checkpoint
  whose replicate has no record line before fitting (prints the count, `dropped_checkpoints` in
  `shard.json`) and writes the shard's own `complete`, `match` and `missing_keys` into
  `shard.json`. Smoke: one record file removed, relaunch refitted that replicate, shard complete
  and matching. Test `test_a_checkpoint_without_its_record_is_dropped`.
- **M1.** Step 3 restores when `$W/checkpoints` exists and `$O/checkpoints` does not, with exact
  commands; only `*.pkl.gz` checkpoints are copied (the driver writes them atomically, so no
  `*.started` or `*.tmp` reaches a snapshot); `git worktree prune` precedes `worktree add`.
  The push, successor restore and summary were dry-run end to end against a local bare remote.
- **M2.** Step 1 writes `/tmp/x141/env.sh` (names, `PY`, `PYTHONPATH`, thread variables); every
  later block starts with `source /tmp/x141/env.sh && cd ...`; the push script uses `set -eu`
  and checks its variables.
- **M3.** Plan section 5 now sets a `1e-10` relative tolerance and attributes any key over it
  by refitting at `5535a74b` (merged main, no X141) and at the run commit; the sentence that a
  gap "predates this row" is gone. Selective smoke: `(s6_cv, 0)` is 3e-9 from main's parquet;
  the baseline refit at `5535a74b` equals the candidate in all printed digits, so that gap is
  main's drift. Trial smoke: 3e-14.
- **Minors.** 1: rate check after 2 h and a twice-same-error stop rule. 2: `uv sync --locked
  --extra dev` (checked: 12 s, scikit-learn 1.9.1); the row thread checks every `shard.json`'s
  stack. 3: `summarize` checks the declared key set and slug (`--shard i/k`), reporting
  `missing_keys` and `unexpected_keys`; test added. 4: `shard-start.json` records the commit;
  a relaunch on another commit, shard or dirty tree is refused. 5: `compare` joins on `n` and
  refuses repeated keys. 6: test pins the study's key layout under each shard of 2. 7: records
  are pushed gzipped.
- **Nits.** 1: plan sentence replaced. 2: `in_shard` delegates to `replication.in_shard`;
  `parse_shard` stays local because it accepts `1/1`-style smoke counts the shared one refuses.
  3: the brief names the per-shard branch choice; cleanup waits for the row thread's receipt.
