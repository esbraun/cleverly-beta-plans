# X237 part B runner brief: `in-sample-design-width-events`

Status: **ready** at the commit below.

PRIORITY: fix study. Model: Sonnet 5.6, medium. Placement: Claude Cloud, 4 cores, one runner, no shards.

- **Commit:** cleverly-tmle `f264877c61982dc7aa4b7f10d0d639ee2beeff57`, on branch `claude/project-thread-2p7gdd`. The row thread keeps
  working on that branch, so you run on **your own session's cleverly-tmle branch** `<B>`, started at that commit and pushed. The run
  guard needs HEAD equal to its pushed upstream and a clean tree, so push nothing to your branch until the run ends.
- **Estimate:** 120,000 property fits (6 designs at 20,000) and 2,800 primary fits of 0.05 to 0.2 seconds: about an hour on 4
  free cores, with the summaries. Tell the row thread if it projects more than 4 hours. A run this short needs no checkpoints.
- **Authority:** you may commit the files the declared run writes, push them to your branch, and report. You never
  change code, thresholds, seeds, tests or other artifacts, and never rerun to change a result.

## Steps

`<TMLE>` and `<PLANS>` are your two checkouts.

1. Check out the commit and install. Use Python 3.13.

   ```bash
   cd <TMLE> && git fetch -q origin claude/project-thread-2p7gdd
   git checkout -B <B> f264877c61982dc7aa4b7f10d0d639ee2beeff57 && git push -u origin <B>
   uv venv -p 3.13 .venv && uv pip install -p .venv/bin/python -e '.[dev]'
   ```
2. Start the declared run, detached, with its log outside the output folder:

   ```bash
   cd <TMLE> && source .venv/bin/activate
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   mkdir -p /tmp/x237e-out
   nohup python -m tests.canonical.in_sample_design_width_events.regenerate --output /tmp/x237e-out --jobs $(nproc --all) \
     > /tmp/x237e-out.stdout.log 2>&1 & echo $! > /tmp/x237e.pid
   ```
3. Wait with one call, Bash timeout `3300000`, and repeat it until the run ends. If the long timeout is refused, use
   `--max-minutes 9` with timeout `600000`. Never end your turn while the run is alive.

   ```bash
   python <PLANS>/tools/wait_run.py --pid $(cat /tmp/x237e.pid) --log /tmp/x237e-out.stdout.log \
     --done-file /tmp/x237e-out/manifest.json --max-minutes 50
   ```
4. **After a stop on the same machine:** move untracked files out of `tests/canonical/in_sample_design_width_events/`, check that
   `git status -s` is empty, empty `/tmp/x237e-out`, and run step 2 again. It resumes from `~/.cache/cleverly/runs`. Do not pass
   `--fresh`. **On a replaced machine:** check out your own pushed branch, still at the commit above, and start again.
5. When it ends, commit only the files it wrote in `tests/canonical/in_sample_design_width_events/` with the message
   `Record the in-sample design width run on events`, and push them to your cleverly-tmle branch. A run with a red cell also writes
   its record and then exits with an error: commit it all the same.
6. Send the row thread ("Implement longitudinal width limit [X237]") one message: finished or failed, the branch and commit, the
   wall time, and the last 20 lines of the log. Report red cells as numbers. Do not interpret them. Open no pull request.

Scratch: `/tmp/x237e*` and `~/.cache/cleverly/runs/in-sample-design-width-events`. Delete them once the row thread confirms
receipt.
