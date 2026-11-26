# Runner brief: Fix-18 Stages 1b and 2

PRIORITY: fix study (low). This is a run-only task: do not change code in cleverly-tmle, and do
not change the plan or its declared readings.

## What to run

- Code: cleverly-tmle `main` at `e735eed9` or later. Use a fresh checkout and its `.venv`
  (`uv sync --extra dev` if the venv is missing).
- Script: `rows/Fix-18/stage12/run.py` on cleverly-beta-plans `main`, after plans #866 merges.
- Plan: `rows/Fix-18/plan.md`, sections Stage 1b and Stage 2. The declared readings are in the
  joint table under Stage 2.

From the cleverly-tmle checkout, set the environment first:

```bash
export PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/path/to/cleverly-beta-plans/rows/Fix-18/stage12
.venv/bin/python $P/run.py check            # one-draw checks; both lines must show se2_over_curve_var_n = 1.0
L=$(nproc --all)
for i in $(seq 0 $((L-1))); do
  nohup .venv/bin/python $P/run.py stage1b $i $L 400 $P/stage1b_$i.jsonl > $P/stage1b_$i.log 2>&1 &
done; wait
for i in $(seq 0 $((L-1))); do
  nohup .venv/bin/python $P/run.py stage2 $i $L 400 $P/stage2_$i.jsonl > $P/stage2_$i.log 2>&1 &
done; wait
```

Watch the run in the foreground, and do not start a polling loop in another turn. The script
resumes: if a lane dies, rerun the same command and it skips replicates already written.

## Budget

On 2026-11-26 in a 4-core cloud container, one fit took 0.4 CPU-s for stage1b and 41 CPU-s for
stage2. 400 draws per arm comes to about 3 CPU-min for stage1b and 4.6 CPU-h for stage2, or
about 70 minutes on 4 cores. Stop and report if stage2 passes 8 CPU-h.

## When it finishes

1. Merge the lanes into `stage12/stage1b.jsonl` and `stage12/stage2.jsonl` (400 lines each,
   replicates 0 to 399), and delete the per-lane files.
2. Write `stage12/run.log` with the cleverly-tmle commit, `python --version`, the numpy, scipy,
   scikit-learn and pandas versions, `nproc --all`, wall and CPU time per arm, and any lane
   restarts.
3. Compute, per arm, with V the empirical variance of the estimates and R_n = estimate - truth -
   pn_d0:
   - Var(R_n)/V, 2Cov(pn_d0, R_n)/V and mean(R_n)/sqrt(V);
   - the SE ratio, mean(se)/sqrt(V);
   - the median of curve_var/var_d0;
   - coverage, recorded but not used to read.

   Save the script that computes these as `stage12/summarize.py` and its output as
   `stage12/summary.log`.
4. Commit everything under `rows/Fix-18/stage12/` (use `git add -f` for any ignored file) on a
   plans branch, and open a plans PR titled "Fix-18: Stage 1b and 2 results". Do not read the
   joint table yourself. Report the numbers in your final message, and the owner thread will read
   them.
