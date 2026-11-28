# Runner brief: Fix-18 Stage 3 (the rate check)

PRIORITY: fix study. Run only: change no code in cleverly-tmle, and leave the plan and its
declared readings as they are.

## What to run

- Code: cleverly-tmle `main` (`7c2f231a` or later), in a fresh checkout with its `.venv`.
- Script: `rows/Fix-18/stage12/run.py`, arm `stage3`, on cleverly-beta-plans `main`. This is the
  Stage 2 fit (default classifier stack, `CorrectOutcome` and `RichPseudo`) at n = 8,000.
- Plan: `rows/Fix-18/plan.md`, Stage 3.

From the cleverly-tmle checkout:

```bash
export PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/path/to/cleverly-beta-plans/rows/Fix-18/stage12
.venv/bin/python $P/run.py check stage3   # se2_over_curve_var_n must read 1.0
L=$(nproc --all)
for i in $(seq 0 $((L-1))); do
  nohup .venv/bin/python $P/run.py stage3 $i $L 400 $P/stage3_$i.jsonl > $P/stage3_$i.log 2>&1 &
done; wait
```

Poll in the foreground. The script resumes, so rerun the same command if a lane dies.

## Budget

One fit took 146 CPU-s on 2026-11-26. Stage 2 ran 1.35 times its check timing, so expect about 22
CPU-h, roughly 6 hours on 4 cores. If the run passes 35 CPU-h, stop and report.

## When it finishes

1. Merge the lanes into `stage12/stage3.jsonl` (400 lines, replicates 0 to 399), then delete the
   per-lane jsonl files.
2. Append a Stage 3 section to `stage12/run.log` with the commit, Python and library versions,
   `nproc --all`, wall and CPU time, and any restarts.
3. Run `stage12/summarize.py` over the arms, extended to `stage3` if needed, and save the output
   as `stage12/summary.log`.
4. Commit under `rows/Fix-18/stage12/` and open a plans PR titled "Fix-18: Stage 3 results". Do
   not read the plan's table. Report the numbers in your final message.
