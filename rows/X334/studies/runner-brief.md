# Runner brief: the three X334 studies

One runner takes one line of the table. Follow the steps as written. No design judgment is needed.

| runner | study (`SLUG`) | shards | core-hours in all | hours on 4 cores |
| --- | --- | --- | --- | --- |
| C | `correlated-contrast-interval` | 0 to 7 | 3 | about 1 |
| H1, H2 | `hazard-time-varying-multinode` | 0 to 15, 16 to 31 | 28 to 45 | 3.5 to 6 each |
| M1 to M8 | `mtp-policy-variance` | 0 to 15, 16 to 31, 32 to 47, 48 to 63, 64 to 79, 80 to 95, 96 to 111, 112 to 127 | 100 to 264 | 3 to 8.5 each |

- Placement: cloud machines with 4 cores and 16 GB. One fit needs up to .7 GB, and four run at a time. The lower time is by trial fits on such a machine, the upper by the laptop's. Setup takes about 15 minutes.
- Commit: cleverly-tmle `d14599928a623e604ed672e0abc268757b14a1b0`. Every runner of a study uses the same commit and the same package versions, or the shards cannot be joined.
- Reviews: [implementation](../build-review-flag.md) and [design](../design-review-3.md), both closed.
- Your authority: run exactly this, save the shards on your own branch of the plans repository, and report. Never change code, thresholds, seeds, tests or artifacts. Never rerun to change a result. Do not read the results, and do not collect them. Open no PR. Push nothing to cleverly-tmle.

## Steps

1. The checkout. The last command must print nothing.

   ```bash
   cd /home/user/cleverly-tmle
   git fetch origin claude/project-thread-8cr0rq
   git checkout --detach d14599928a623e604ed672e0abc268757b14a1b0
   git status --short
   ```

2. The scripts, on your session's own branch of the plans repository. Run `git fetch` with patience: it can take minutes.

   ```bash
   cd /home/user/cleverly-beta-plans
   git fetch origin main
   git merge --ff-only origin/main || git merge --no-edit origin/main
   ls rows/X334/studies/run.sh
   ```

3. Python 3.13.14 and the exact versions. The last command must print `3.13.14 2.6.0 3.1.2 1.10.0 1.18.1 1.6.0`. If it prints anything else, stop and report.

   ```bash
   cd /home/user/cleverly-tmle
   uv python install 3.13.14
   uv venv --python 3.13.14 /root/x334-venv
   uv pip install -p /root/x334-venv/bin/python -c /home/user/cleverly-beta-plans/rows/X334/studies/constraints.txt -e ".[dev]"
   /root/x334-venv/bin/python -c "import numpy,pandas,sklearn,scipy,joblib,sys;print(sys.version.split()[0],numpy.__version__,pandas.__version__,sklearn.__version__,scipy.__version__,joblib.__version__)"
   git status --short
   ```

4. Write the env file with your line of the table, and source it at the start of every command block.

   ```bash
   cat > /tmp/x334.env <<'EOF'
   export SLUG=hazard-time-varying-multinode FIRST=0 LAST=15
   export S=/home/user/cleverly-beta-plans/rows/X334/studies
   EOF
   ```

5. Start the run.

   ```bash
   . /tmp/x334.env; mkdir -p /tmp/x334-logs
   nohup bash $S/run.sh $SLUG $FIRST $LAST > /tmp/x334-logs/$SLUG.out 2>&1 &
   echo $! > /tmp/x334.pid
   ```

6. Wait with one call each time, Bash timeout `3300000`. It saves the shards once an hour. Call it again while it says `running`. Never end your turn while the run goes. If the long timeout is refused, use `--max-minutes 9` with timeout `600000`.

   ```bash
   . /tmp/x334.env
   python3 /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat /tmp/x334.pid) --log /tmp/x334-logs/$SLUG.out --done-file /tmp/x334-logs/$SLUG.done --checkpoint-cmd "bash $S/push.sh $SLUG $FIRST $LAST" --checkpoint-every 60 --max-minutes 50
   ```

7. If it says `stopped`, repeat step 5. The run resumes from its checkpoints. If the machine was replaced, do steps 1 to 4 first, then unpack each file of `rows/X334/studies/shards/$SLUG/` on your branch into `/tmp/x334/$SLUG/`, and then do step 5. If a shard fails twice, report the last 30 lines of `/tmp/x334-logs/$SLUG-<shard>.log` and go on with the others.

8. When it says `finished`, save once more and check that every shard of your line has a file `<shard>.tar.gz` and none has a `-part` file.

   ```bash
   . /tmp/x334.env
   bash $S/push.sh $SLUG $FIRST $LAST
   ls /home/user/cleverly-beta-plans/rows/X334/studies/shards/$SLUG
   cd /home/user/cleverly-beta-plans; git log -1 --format=%H; git status -sb | head -1
   ```

9. Report once to the row's thread, "Review near-equal contrast repair [X334]": the study and shards, the branch and commit in the plans repository, the hours, and the number of fits that failed (`cat /tmp/x334/$SLUG/*/*-failures.csv 2>/dev/null | grep -vc '^implementation'`). Name nothing else about the results. Then end your turn.

Scratch: `/tmp/x334`, `/tmp/x334-logs`, `/tmp/x334.env`, `/tmp/x334.pid`, `/root/x334-venv`. They go with the machine.
