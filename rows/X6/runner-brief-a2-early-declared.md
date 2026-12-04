# Brief: declared run of `continuous-survival-early-interval` (X6 (a2)), four cloud shards

**Where it runs:** four cloud runners, one shard each.
- The pilot measured a median of 57 s per draw across the five cells (W1 4.4, W2 3.8, W3 40, W4 2.0, W5 6.9).
- At 6,000 draws per cell that is about 95 CPU-h in all, so about 24 CPU-h per shard. On 4 cores that is about 6 to 7 hours of wall time per shard.
- One runner alone would take over 24 hours, which the guide rules out.

**Kind:** run-only threads. Change no code, threshold, seed, test or artifact. The design passed review three times, including a post-pilot review. At the declared commit, `pilot_refusals()` returns `[]`.

**Machines:** run all four shards on the same cloud machine type (the merge only warns on a mismatch, and rounding can differ between CPU generations).

**Memory:** a W3 fit (4,000 units) peaks at about 1.3 GB per worker, so 4 workers fit in 15 GB.

## Every shard (i = 1, 2, 3, 4)

1. **Check out the commit.** Use esbraun/cleverly-tmle, run branch `claude/x6-a2-run`, at commit **`646e7bc4`**. The X6 thread created that branch at `646e7bc4`, and nothing else pushes to it until the merge.
   - Create a local branch at that commit that tracks `origin/claude/x6-a2-run`, so `HEAD` equals its upstream. The run guard refuses otherwise.
   - Keep the tree clean and don't pull while the shard runs.
   - If the branch moves on origin, stay on `646e7bc4`: the merge refuses shards from different commits. The guard also needs `HEAD` equal to upstream. If origin moves before you start, stop and report.
2. **Install.** Run `pip install -e .` from the tree (or `uv pip install -e .`), and save `pip freeze > /tmp/freeze-<i>.txt`.
3. **Run the shard** into an empty scratch directory outside the repository, with every thread variable set to 1:

   ```bash
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
   nohup .venv/bin/python -m tests.canonical.continuous_survival_early_interval.regenerate \
       --shard <i>/4 --output /tmp/a2-shard-<i> --jobs $(nproc --all) > /tmp/a2-shard-<i>.log 2>&1 &
   ```

4. **Keep the session active.** Cloud runner machines restart when a session sits idle, and a restart kills background jobs.
   - Poll in the foreground for the whole run: `sleep 240; tail -2 /tmp/a2-shard-<i>.log`.
   - Never end your turn while the shard runs.
5. **After a restart:** rerun the same command with the same `--output`. It resumes from the shard's checkpoints. Never pass `--fresh` on a restart.
6. **Checkpoints.** About every hour, pack the output and push it to the shard's own branch, so a lost machine loses at most an hour:

   ```bash
   tar czf /tmp/a2-shard-<i>.tgz -C /tmp a2-shard-<i>
   git worktree add --detach /tmp/a2-push-<i> && cd /tmp/a2-push-<i>
   git checkout --orphan claude/x6-a2-shard-<i> 2>/dev/null || git checkout claude/x6-a2-shard-<i>
   git rm -rf --cached . >/dev/null 2>&1; cp /tmp/a2-shard-<i>.tgz /tmp/freeze-<i>.txt .
   git add -f a2-shard-<i>.tgz freeze-<i>.txt
   git commit -m "X6 (a2) declared run, shard <i> of 4 (checkpoint)" -m "<session trailer lines>"
   git push -f -u origin claude/x6-a2-shard-<i>
   cd /home/user/cleverly-tmle
   ```

   These pushes go to the shard's own new branch, and force-pushing only replaces your own earlier checkpoint. If a push fails server side ("commit_refs"), push the files with the GitHub `push_files` tool.
   - **Restoring on a new machine:** fetch that branch and unpack the tarball to `/tmp`, then rerun step 3.
7. **When it finishes:** when `/tmp/a2-shard-<i>/shard.json` says `"complete": true`, push the final tarball the same way, with the message "X6 (a2) declared run, shard <i> of 4 (complete)".
8. **Report to the X6 (a2) thread** "Continue X6 part (a2)":
   - the shard and the branch;
   - its wall time and cores;
   - the failed fits per cell, from `failures.csv` in the output if present.

## The merge (shard 1's runner, after all four shards report)

1. **Set up the tree.** Return to `646e7bc4` with `HEAD` equal to its upstream and a clean tree. If origin has moved past `646e7bc4`, stop and report.
2. **Fetch the shards.** Fetch `claude/x6-a2-shard-2`, `-3` and `-4`, and unpack each tarball to `/tmp/a2-shard-<i>`.
3. **Compare the freeze files.** If they differ, stop and report the difference.
4. **Run the merge:**

   ```bash
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
   .venv/bin/python -m tests.canonical.continuous_survival_early_interval.regenerate \
       --merge /tmp/a2-shard-1 /tmp/a2-shard-2 /tmp/a2-shard-3 /tmp/a2-shard-4 \
       --output /tmp/a2-merged --jobs 4
   ```

   It fits nothing. It refuses if the commit, key, overlap, gap or completeness doesn't match. If the shards' machines differ it warns; report the warning. The readings' bootstraps take a few minutes.

## Outcomes

- **The run publishes.** The driver copies the artifacts into `tests/canonical/continuous_survival_early_interval/`. This covers a no-ship verdict, which is a valid result.
  - Commit only those files on `claude/x6-a2-run` and push.
  - Open no PR.
  - The ship verdict is in `ship-rule.csv`.
- **A gated red or a void run.** The driver still copies the artifacts and the manifest, then exits with the gate table.
  - Commit the copied files anyway, push, and report the table.
  - Don't rerun, re-draw or change anything. The X6 thread reads every red.
- **A crash or refusal.** Report the message and change nothing.

Put no model name in any commit message.

## Report to the X6 (a2) thread

- the merge commit;
- each shard's wall time and cores;
- the fits lost per cell;
- any machine warning;
- the `ships`, `functionals` and `instrument_ok` rows of `ship-rule.csv`;
- the gate table, or "all gates pass".

Keep the shard branches until PR A2 merges.
