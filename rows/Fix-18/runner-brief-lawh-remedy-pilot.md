# Runner brief: Fix-18 law H remedy pilot (arms H2, H4 and H5, 50 draws at n = 2,000 and at n = 8,000)

PRIORITY: fix study. Run only. Change no code, script, threshold, seed or declared reading, and
do not rerun anything to change a result. Do not run arms H1 or H3, and do not run the phase
`full`.

**Placement: cloud, one runner.** Work: H2 and H4 each take 50 fits at about 85 CPU-s
(n = 2,000) and 50 at about 300 CPU-s (n = 8,000). H5 is seconds. In all that is about
11 CPU-h, so about 3 hours on 4 cores, plus about an hour to set up and push.

## What to run

- Code: cleverly-tmle branch `claude/fix18-lawh`, commit `6b99917885475f3cff91cac8f66a101fdeecf651`
  exactly, in a fresh checkout with its `.venv` (`uv venv --python 3.13 && uv pip install -e ".[dev]"`).
  Check that `git rev-parse HEAD` equals that commit and that `git status -s` is empty.
- Declaration: cleverly-beta-plans `rows/Fix-18/lawh-study.md`, "Remedy pilot" (for reference
  only).

From the cleverly-tmle checkout, with `P` a directory outside the checkout:

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=/home/user/lawh-remedy; mkdir -p $P
cat > $P/run.sh <<'SH'
set -u
P=/home/user/lawh-remedy
L=4  # fixed: the lanes' replicate split must survive a restart on a machine of another size
for N in 2000 8000; do
  for ARM in H2 H4; do
    for i in $(seq 0 $((L-1))); do
      nohup .venv/bin/python -m tests.studies.mtp_ratio_second_order_run run $ARM pilot $N $i $L 50 $P/${ARM}_n${N}_$i.jsonl > $P/${ARM}_n${N}_$i.log 2>&1 &
    done
    wait
  done
  .venv/bin/python -m tests.studies.mtp_ratio_second_order_run run H5 pilot $N 0 1 50 $P/H5_n$N.jsonl > $P/H5_n$N.log 2>&1
done
SH
.venv/bin/python -m tests.studies.mtp_ratio_second_order_run check H2 H4 H5 > $P/check.log 2>&1 \
  && nohup bash $P/run.sh > $P/run_sh.log 2>&1 &   # detached, and only if check succeeds
```

The `check` must exit 0 and print three JSON lines (count only the lines of `check.log` that
start with `{`; warnings go there too). Start `run.sh` only after it does. If it, or any lane, raises, stop and report
the traceback to the law H thread without changing anything.

**Keep the session active for the whole run.** A cloud runner restarts when its session sits
idle, which kills background jobs. Never end your turn mid-run. Poll in the foreground with a
sleep-and-check loop every 3 minutes, and print one short status line each time: lanes alive,
lines written out of 50 per arm and size, and the last log line. After any restart, check with
`pgrep -f mtp_ratio_second_order_run` that no lane is alive, then export the same thread
variables and start `run.sh` again from the checkout (two copies of a lane would write a replicate
twice). Each lane skips the replicates its file already holds, so it resumes from the
per-draw checkpoints. Never print or head a `.jsonl` file; count lines with `wc -l`.

## Budget

About 11 CPU-h. If the run passes 16 CPU-h, stop and report.

## When it finishes

1. Check that at each size H2's and H4's lane files hold 50 lines in all (replicates 0 to 49),
   and that H5's file holds 50.
2. Copy `check.log`, every `H2_n*_*.jsonl`, `H4_n*_*.jsonl`, both `H5_n*.jsonl` and every log into
   cleverly-beta-plans `rows/Fix-18/lawh/remedy-pilot/`. Write `rows/Fix-18/lawh/remedy-pilot/run.log`
   with the cleverly-tmle commit, the Python and scikit-learn versions, `nproc --all`, the wall
   time, the CPU time (sum of `/usr/bin/time` or `ps` times if you can, otherwise the upper
   bound) and any restarts.
3. Commit everything under `rows/Fix-18/lawh/remedy-pilot/` (`git add -f` for ignored files) on
   plans branch `claude/fix18-lawh-remedy-pilot`, push it, and open a plans PR titled "Fix-18:
   law H remedy pilot results". Do not run the reader. Report the PR, the files and the run
   facts to the law H thread ("Build Fix-18 law H study").
