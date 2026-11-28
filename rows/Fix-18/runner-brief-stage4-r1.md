# Runner brief: Fix-18 Stage 4, runner 1 of 2 (the remedy arms 4e 4g 4d 4b 4a)

PRIORITY: fix study. Run only: change no code in cleverly-tmle, no script, threshold, seed or
declared reading, and do not rerun anything to change a result.

## What to run

- Code: cleverly-tmle `main` (`454e38a` or later), in a fresh checkout with its `.venv`
  (`uv venv --python 3.13 && uv pip install -e ".[dev]"`).
- Script: `rows/Fix-18/stage4/run4.py` on cleverly-beta-plans `main` (after the Fix-18 Stage 4
  plans PR merges). It imports `rows/Fix-18/stage12/run.py` from the same checkout.
- Plan: `rows/Fix-18/plan.md`, Stage 4. Arms for this runner, in this order: 4e 4g 4d 4b 4a.

From the cleverly-tmle checkout:

```bash
export PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/path/to/cleverly-beta-plans/rows/Fix-18/stage4
.venv/bin/python $P/run4.py check 4e 4g 4d 4b 4a   # every line: se2_over_curve_var_n 1.0, ratio_at_max 1
L=$(nproc --all)
for ARM in 4e 4g 4d 4b 4a; do
  for i in $(seq 0 $((L-1))); do
    nohup .venv/bin/python $P/run4.py $ARM $i $L 400 $P/${ARM}_$i.jsonl > $P/${ARM}_$i.log 2>&1 &
  done; wait
done
```

**Keep the session active for the whole run.** A cloud runner restarts when its session sits
idle, which kills background jobs. Never end your turn mid-run: poll in the foreground with a
sleep-and-check loop every few minutes (count lines in the lane files, check the lanes are
alive). After any restart, rerun the same loop: the script skips replicates already written, so
it resumes from the per-draw checkpoints.

Stop and report to the Fix-18 thread, without changing anything, if a check line shows
`se2_over_curve_var_n` other than 1.0 or `ratio_at_max` above 5, or if any fit raises.

## Budget

About 21 CPU-h (check timings: 4a 148 s, 4b 41 s, 4c 67 s, 4f 161 s per fit; 4d, 4e, 4g under
2 s), 6 to 7 hours on 4 cores. If the run passes 32 CPU-h, stop and report.

## When it finishes

1. Per arm, merge the lanes into `stage4/<arm>.jsonl` (400 lines, replicates 0 to 399), then
   delete the per-lane jsonl files. Keep the lane logs.
2. Append your section to `stage4/run.log` (create it if missing): runner 1, arms, the
   cleverly-tmle commit, Python and library versions, `nproc --all`, wall and CPU time, restarts.
3. Commit everything under `rows/Fix-18/stage4/` (`git add -f` for ignored files) on branch
   `claude/fix18-stage4-r1`, push it, and open a plans PR titled "Fix-18: Stage 4 results,
   runner 1". Do not run `summarize4.py` or read the plan's table. Report the files and run
   facts to the Fix-18 thread.
