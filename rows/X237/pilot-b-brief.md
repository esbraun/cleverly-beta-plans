# X237 part B runner brief: pilot of `in-sample-design-width-longitudinal`

Status: **ready** at the commit below.

PRIORITY: fix study. Model: Sonnet 5.6, medium. Placement: Claude Cloud, 4 cores, one runner, no shards.
This is a pilot, not a declared run: it writes scratch files only, and no verdict.

- **Commit:** cleverly-tmle `8dc04714` on branch `claude/project-thread-2p7gdd`. The row thread keeps working on that
  branch, so check the commit out detached and push nothing to cleverly-tmle.
- **Estimate:** 57 designs at 4,000 draws, 228,000 fits at about .22 CPU-seconds: 3.5 to 5 hours on 4 cores, in 16 blocks
  of 250 draws. Tell the row thread if the first two blocks project more than 8 hours.
- **Authority:** run the blocks, push their files to your own branch of the plans repository, and report. Change no code,
  seeds, designs or draw counts.

## Steps

`<TMLE>` and `<PLANS>` are your two checkouts, and `<B>` is the branch your session was given in plans.

1. Install. Use Python 3.13.

   ```bash
   cd <TMLE> && git fetch -q origin claude/project-thread-2p7gdd && git checkout --detach 8dc04714
   uv venv -p 3.13 .venv && uv pip install -p .venv/bin/python -e '.[dev]'
   ```
2. Write the driver and start it detached. It skips a block whose file exists, so it resumes after a stop.

   ```bash
   mkdir -p /tmp/x237p
   cat > /tmp/x237p/run.sh <<'EOF'
   cd <TMLE> && source .venv/bin/activate
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
   for start in $(seq 1000 250 4750); do
     f=/tmp/x237p/pilot-$start.parquet; [ -s $f ] && continue
     python -m tests.studies.in_sample_design_width_longitudinal_pilot run \
       --start $start --draws 250 --jobs $(nproc --all) --out $f.tmp > /tmp/x237p/$start.txt 2>&1 || exit 1
     mv $f.tmp $f
   done
   echo finished > /tmp/x237p/done
   EOF
   nohup bash /tmp/x237p/run.sh > /tmp/x237p/driver.log 2>&1 & echo $! > /tmp/x237p/pid
   ```
3. Wait in the foreground until the pid is gone, in calls of at most 50 minutes (`python <PLANS>/tools/wait_run.py --pid
   $(cat /tmp/x237p/pid) --log /tmp/x237p/driver.log --done-file /tmp/x237p/done --max-minutes 50`, Bash timeout `3300000`; if that is
   refused, `--max-minutes 9` and timeout `600000`). Never end your turn while it is alive.
4. After each call, copy the finished `pilot-*.parquet` files to `rows/X237/pilot/longitudinal/study/` in `<PLANS>`, commit
   them on `<B>` and push. Open no pull request. On a replaced machine, copy them back to `/tmp/x237p` before step 2.
5. When it ends, send the row thread one message: finished or failed, the plans branch and commit, the wall time, and the
   output of `python -m tests.studies.in_sample_design_width_longitudinal_pilot summarize /tmp/x237p/pilot-*.parquet && cat
   tests/studies/in_sample_design_width_longitudinal_pilot.csv` (run in `<TMLE>`; do not commit that file). Do not interpret it.

Scratch: `/tmp/x237p`. Delete it once the row thread confirms receipt.
