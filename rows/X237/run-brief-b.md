# X237 part B runner brief: `in-sample-design-width-longitudinal`

Status: **ready** at the commit below.

PRIORITY: fix study. Model: Sonnet 5.6, medium. Placement: Claude Cloud, 4 cores, one runner, no shards (the driver has none).

- **Commit:** cleverly-tmle `04bc4e2e5251be05604d6ba138943ffd202c4fa8`, on branch `claude/project-thread-2p7gdd`. The row thread keeps
  working on that branch, so you run on **your own session's cleverly-tmle branch**, started at that commit and pushed. The run
  guard needs HEAD equal to its pushed upstream and a clean tree, so push nothing to your branch until the run ends.
- **Estimate:** 1,432,000 property fits (28 designs at 20,000, 20 at 40,000, 9 at 8,000) and 2,800
  primary fits. The pilot did 14,250 fits in 9.6 minutes on 4 cores, so about 16 hours, and up to 20 with the summaries and
  checkpoints. Tell the row thread if the first checkpoint projects more than 24 hours: it then moves the run.
- **Authority:** you may commit the files the declared run writes, push them to your branch, and report. You never
  change code, thresholds, seeds, tests or other artifacts, and never rerun to change a result.

## Steps

`<TMLE>` and `<PLANS>` are your two checkouts, and `<B>` is the branch your session was given in each. If your session has
no branch in one of them, tell the row thread before you start.

1. Check out the commit and install. Use Python 3.13.

   ```bash
   cd <TMLE> && git fetch -q origin claude/project-thread-2p7gdd
   git checkout -B <B> 04bc4e2e5251be05604d6ba138943ffd202c4fa8 && git push -u origin <B>
   uv venv -p 3.13 .venv && uv pip install -p .venv/bin/python -e '.[dev]'
   uv pip freeze -p .venv/bin/python --exclude-editable > /tmp/x237b-freeze.txt
   ```
2. Write `/tmp/x237b.env` and source it at the start of every command block. Then set up the checkpoints. The script pushes the
   replicates finished since its last call, about 40 MB an hour, to `<B>` of plans, from a second worktree.

   ```bash
   cat > /tmp/x237b.env <<'EOF'
   cd <TMLE> && source .venv/bin/activate
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export O=/tmp/x237b-out PLANS=<PLANS> BRANCH=<B>
   EOF
   source /tmp/x237b.env
   git -C $PLANS fetch -q origin claude/project-thread-2p7gdd
   for f in setup restore; do git -C $PLANS show FETCH_HEAD:rows/X237/checkpoint-b-$f.sh > /tmp/x237b-$f.sh; done
   source /tmp/x237b-setup.sh
   ```
3. Start the declared run, detached, with its log outside `$O`:

   ```bash
   source /tmp/x237b.env; mkdir -p $O
   nohup python -m tests.canonical.in_sample_design_width_longitudinal.regenerate --output $O --jobs $(nproc --all) \
     > /tmp/x237b-out.stdout.log 2>&1 & echo $! > /tmp/x237b.pid
   ```

   Send the row thread one message with both branch names and the log's `run scratch:` line.
4. Wait with one call, Bash timeout `3300000`. Repeat it until the run ends. If the long timeout is refused, use
   `--max-minutes 9` with timeout `600000`. Never end your turn while the run is alive.

   ```bash
   source /tmp/x237b.env
   python $PLANS/tools/wait_run.py --pid $(cat /tmp/x237b.pid) --log /tmp/x237b-out.stdout.log \
     --done-file $O/manifest.json --checkpoint-cmd "bash /tmp/x237b-ckpt.sh" --max-minutes 50
   ```
5. **After a stop on the same machine:** move untracked files out of `tests/canonical/in_sample_design_width_longitudinal/`, check that
   `git status -s` is empty, empty `$O`, and run step 3 again. It resumes from `~/.cache/cleverly/runs`. Do not pass
   `--fresh`.
6. **On a replaced machine:** repeat step 1 without its `checkout`, `push` and `freeze` commands: fetch and check out your own pushed
   branch, which must still be at the commit above. Take `/tmp/x237b-freeze.txt` from `ckpt/x237b/freeze.txt` on `<B>` of plans
   and run `uv pip install -p .venv/bin/python -r /tmp/x237b-freeze.txt`. Run step 2, then `source /tmp/x237b-restore.sh`, then step 3.
   The log must name the same `run scratch:` folder that the restore printed, and must say how many replicates it reuses.
   If the folder differs, stop the run and tell the row thread: it would start from zero.
7. When it ends, commit only the files it wrote in `tests/canonical/in_sample_design_width_longitudinal/` with the message
   `Record the longitudinal in-sample design width run`, and push them to your cleverly-tmle branch. A run with a red cell also writes its
   record and then exits with an error: commit it all the same.
8. Send the row thread one message: finished or failed, the branch and commit, the wall time, and the last 20 lines of the log.
   Report red cells as numbers. Do not interpret them. Open no pull request.

Scratch: `/tmp/x237b*`, `~/.cache/cleverly/runs/in-sample-design-width-longitudinal`, and the plans worktree `/tmp/x237b-ckpt`
(`git worktree remove`). Delete all but the run folder once the row thread confirms receipt. The run folder and the checkpoint
branch stay until the PR merges.
