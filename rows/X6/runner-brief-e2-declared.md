# Brief: declared run of `continuous-time-longitudinal` (X6 part (e), E2), three cloud shards

Kind: **declared run**, split across **three cloud runners**, one shard each. Each shard is about
53 cloud CPU-h, roughly 13 to 18 hours on 4 cores. Run-only threads: change no code, threshold,
seed, test or artifact. The design passed review and re-check (plans
`rows/X6/design-review-e2.md`), and `pilot_refusals()` returns `[]` at the declared commit.

## Every shard

1. Check out **`claude/x6-part-e2` at 8cead461** in esbraun/cleverly-tmle. Create a local branch at
   that commit that tracks `origin/claude/x6-part-e2`, so `HEAD` equals its upstream: the run guard
   refuses otherwise. Keep the tree clean, and don't pull while the shard runs. If the branch moves
   on origin, stay on 8cead461: the merge refuses shards from different commits.
2. `pip install -e .` from the tree, at the same time as the other two shards, so the library
   versions match (the resume key includes them). Save `pip freeze > /tmp/freeze-<i>.txt`.
3. Set every thread variable to 1 and run your shard into an empty scratch directory outside the
   repository:

   ```bash
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
   python -m tests.canonical.continuous_time_longitudinal.regenerate \
       --shard <i>/3 --output /tmp/e2-shard-<i> --jobs $(nproc --all)
   ```

   Peak memory is about 2.1 GB per worker. If free RAM is below 2.2 GB × jobs, lower `--jobs`. A
   crashed or restarted shard resumes when run again with the same command and the same `--output`.
   Never pass `--fresh` on a restart.
4. When `shard.json` says `"complete": true`, pack the output and push it to its own branch
   (pickled checkpoints, written by this run):

   ```bash
   tar czf e2-shard-<i>.tgz -C /tmp e2-shard-<i>
   git checkout --orphan claude/x6-e2-shard-<i>
   git rm -rf --cached . >/dev/null
   git add -f e2-shard-<i>.tgz /tmp/freeze-<i>.txt  # copy the freeze file in first
   git commit -m "E2 declared run, shard <i> of 3"
   git push -u origin claude/x6-e2-shard-<i>
   ```

   (Copy `/tmp/freeze-<i>.txt` into the repository root before `git add`.) Report to the X6 thread:
   the shard, its wall time, cores, failed fits, and the branch.

## The merge (shard 1's runner, after all three shards report)

1. Return to `claude/x6-part-e2` at 8cead461 in the same environment that ran shard 1, with
   `HEAD` equal to upstream and a clean tree. If origin has moved past 8cead461, stop and report.
2. Fetch `claude/x6-e2-shard-2` and `-3`, and unpack each tarball to `/tmp/e2-shard-<i>`.
   Compare the three freeze files. If they differ, stop and report the difference.
3. Run, with the same thread variables:

   ```bash
   python -m tests.canonical.continuous_time_longitudinal.regenerate \
       --merge /tmp/e2-shard-1 /tmp/e2-shard-2 /tmp/e2-shard-3 --output /tmp/e2-merged --jobs 4
   ```

   It fits nothing. It refuses on a commit, key, overlap, gap or incompleteness mismatch, and it
   warns if the shards' machines differ (report the warning).

## Outcomes

- **Pass.** The driver copies the artifacts into `tests/canonical/continuous_time_longitudinal/`.
  Commit only those files on `claude/x6-part-e2` and push. Open no PR.
- **A gated red.** The driver still copies the artifacts and the manifest, then exits with the
  gate table. Commit the copied files anyway, push, and report the table. Don't rerun, re-draw or
  change anything. A bias-only red on one of the five declared exposed rows takes its declared
  route (`exposed-rows.csv`). The X6 thread reads every red.
- **A crash or refusal.** Report the message and change nothing.

Commit trailers: put no model name in any commit message.

## Report to the X6 thread

The merge commit, each shard's wall time and cores, fits lost per cell, any machine warning, and
the gate table or "all gates pass". Keep the shard branches until the registration PR merges.
