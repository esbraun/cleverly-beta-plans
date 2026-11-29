# Runner brief: Fix-18 law H pilot (arms H1 and H3, 50 draws at n = 2,000 and at n = 8,000)

PRIORITY: fix study. Run only: change no code, script, threshold, seed or declared reading, and
do not rerun anything to change a result. Do not run arms H2, H4 or H5, and do not run the
phase `full`.

**Placement: cloud, one runner.** Work: H1 50 fits at about 85 CPU-s (n = 2,000) and 50 at about
300 CPU-s (n = 8,000); H3 the same draws at about 1 to 5 CPU-s. About 5.4 CPU-h, so about 1.5
hours on 4 cores plus about an hour to set up and push.
A local run would wait behind the local Study queue, so the cloud is sooner.

## What to run

- Code: cleverly-tmle branch `claude/fix18-lawh`, commit `b87dbcd5b3819881eea2f37fd07795f0939854fd` exactly, in a fresh
  checkout with its `.venv` (`uv venv --python 3.13 && uv pip install -e ".[dev]"`). Check
  `git rev-parse HEAD` equals that commit and `git status -s` is empty.
- Declaration: cleverly-beta-plans `rows/Fix-18/lawh-study.md` (for reference only).

From the cleverly-tmle checkout, with `P` a directory outside the checkout (for example
`/home/user/lawh-pilot`):

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=/home/user/lawh-pilot; mkdir -p $P
.venv/bin/python -m tests.studies.mtp_ratio_second_order_run check H1 H3 > $P/check.log 2>&1
L=4  # fixed: the lanes' replicate split must survive a restart on a machine of another size
for N in 2000 8000; do
  for i in $(seq 0 $((L-1))); do
    nohup .venv/bin/python -m tests.studies.mtp_ratio_second_order_run run H1 pilot $N $i $L 50 $P/H1_n${N}_$i.jsonl > $P/H1_n${N}_$i.log 2>&1 &
  done
  .venv/bin/python -m tests.studies.mtp_ratio_second_order_run run H3 pilot $N 0 1 50 $P/H3_n$N.jsonl > $P/H3_n$N.log 2>&1
  wait
done
```

The `check` must print two JSON lines and exit 0. If it, or any lane, raises, stop and report the
traceback to the law H thread without changing anything.

**Keep the session active for the whole run.** A cloud runner restarts when its session sits
idle, which kills background jobs. Never end your turn mid-run: poll in the foreground with a
sleep-and-check loop every 3 minutes, printing one short status line (lanes alive, lines written
out of 50 per arm and size, last log line). After any restart, rerun the same lane commands: each skips
the replicates its file already holds, so it resumes from the per-draw checkpoints.

## Budget

About 5.4 CPU-h. If the run passes 9 CPU-h, stop and report.

## When it finishes

1. Check that at each size H1's lane files hold 50 lines in all (replicates 0 to 49) and H3's 50.
2. Copy `check.log`, every `H1_n*_*.jsonl`, both `H3_n*.jsonl` and every log into
   cleverly-beta-plans `rows/Fix-18/lawh/pilot/`. Write `rows/Fix-18/lawh/pilot/run.log`: the
   cleverly-tmle commit, Python and scikit-learn versions, `nproc --all`, wall and CPU time,
   restarts. Run `nproc --all` once and note it there.
3. Commit everything under `rows/Fix-18/lawh/pilot/` (`git add -f` for ignored files) on plans
   branch `claude/fix18-lawh-pilot`, push it, and open a plans PR titled "Fix-18: law H pilot
   results". Do not run the reader. Report the PR, the files and the run facts to the law H
   thread ("Build Fix-18 law H study").
