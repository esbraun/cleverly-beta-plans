# X237 runner brief: `in-sample-design-width`

Status: **draft. Do not start** until the header names a commit.

PRIORITY: fix study. Model: Sonnet 5.6, medium. Placement: Claude Cloud, 4 cores, one runner, no shards.

- **Repository and commit:** cleverly-tmle, branch `claude/project-thread-ci8r2m`, commit `PENDING`. The run guard needs
  HEAD equal to its pushed upstream and a clean tree.
- **Estimate:** 512,000 property fits (22 designs at 20,000, 9 at 8,000) and 2,800 primary fits, about 1 s per set of
  designs on 4 cores in the pilot: about 6 hours with the summaries. Tell the row thread if the first checkpoint projects
  more than 9 hours.
- **Authority:** you may commit the files the declared run writes, push them to the results branch, and report. You never
  change code, thresholds, seeds, tests or other artifacts, and never rerun to change a result.

## Steps

1. In the clone: `git fetch origin claude/project-thread-ci8r2m`, check out that branch at the commit above, and install as
   `README.md` says (`pip install -e '.[dev]'` in a `.venv`).
2. Write `/tmp/x237.env` and source it at the start of every command block:

   ```bash
   cd <the cleverly-tmle checkout>
   source .venv/bin/activate
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export O=/tmp/x237-out
   ```
   Write the checkpoint script. It pushes the replicates finished since the last call, about 30 MB an hour, to the plans
   branch that your own session was given (`BRANCH` below), from a second worktree. Give that name to the row thread in one
   message when the run starts.

   ```bash
   export PLANS=<the plans checkout> BRANCH=<your session's plans branch>
   git -C $PLANS fetch -q origin main
   git -C $PLANS worktree add -q --no-track -B x237-ckpt /tmp/x237-ckpt origin/main
   cat > /tmp/x237-ckpt.sh <<EOF
   set -e
   R=\$HOME/.cache/cleverly/runs; N=\$(date -u +%Y%m%dT%H%M%S); L=/tmp/x237-ckpt.last
   mkdir -p /tmp/x237-ckpt/ckpt/x237
   touch /tmp/x237-ckpt.now
   cd \$R
   if [ -e \$L ]; then NEWER="-newer \$L"; else NEWER=""; fi
   find in-sample-design-width -type f ! -name '*.partial' ! -name '*.tmp' \$NEWER -print0 > /tmp/x237-ckpt.list
   [ -s /tmp/x237-ckpt.list ] || exit 0
   tar --null -T /tmp/x237-ckpt.list -cf - | split -b 45M - /tmp/x237-ckpt/ckpt/x237/\$N.tar.
   cd /tmp/x237-ckpt
   git add -f --sparse ckpt/x237
   git commit -qm "X237 run checkpoint \$N"
   git push -q origin HEAD:refs/heads/$BRANCH
   mv /tmp/x237-ckpt.now \$L
   EOF
   ```

   If your session has no plans branch, tell the row thread before you start.
3. Start the declared run, detached, with its log outside `$O`:

   ```bash
   mkdir -p $O
   nohup python -m tests.canonical.in_sample_design_width.regenerate --output $O --jobs $(nproc --all) \
     > /tmp/x237-out.stdout.log 2>&1 & echo $! > /tmp/x237.pid
   ```
4. Wait with one call of `python <plans checkout>/tools/wait_run.py --pid $(cat /tmp/x237.pid) --log /tmp/x237-out.stdout.log
   --done-file $O/manifest.json --checkpoint-cmd "bash /tmp/x237-ckpt.sh" --max-minutes 50`, Bash timeout `3300000`. If the long timeout is refused, use
   `--max-minutes 9` with timeout `600000`. Never end your turn while the run is alive.
5. **After a stop:** move untracked files out of `tests/canonical/in_sample_design_width/`, check that `git status -s` is
   empty, empty `$O`, and run step 3 again. It resumes from its checkpoints in `~/.cache/cleverly/runs`. Do not pass `--fresh`.
   If the machine was replaced, first restore the checkpoints. In a checkout of the checkpoint branch, for each time stamp
   `T` in `ckpt/x237`, oldest first: `cat ckpt/x237/T.tar.* | tar -xf - -C ~/.cache/cleverly/runs`. The log then says how
   many replicates it reuses.
6. When it ends, commit only the files it wrote in `tests/canonical/in_sample_design_width/` with the message
   `Record the in-sample design width run`, and push them to the same branch.
7. Send the row thread one message: finished or failed, the commit, the wall time, and the last 20 lines of the log.
   Report red cells as numbers. Do not read them.

Scratch: `/tmp/x237-out`, `/tmp/x237-out.stdout.log`, `/tmp/x237.pid`, `/tmp/x237.env`, `/tmp/x237-ckpt*`,
`~/.cache/cleverly/runs/in-sample-design-width`. Delete all but the last once the row thread confirms receipt. The last stays
until the PR merges.
