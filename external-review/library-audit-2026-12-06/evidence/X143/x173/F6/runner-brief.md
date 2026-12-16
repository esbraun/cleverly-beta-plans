# X173-F6 runner brief: level study of the generated-outcome readings

Run-only. Model: Sonnet 5.5, medium effort. Six runners, numbered 1 to 6; each runner runs only its
own row of the assignment table. Report back to the X173 thread ("Deliver audit row X173"). Do not
change code, the law, cells, seeds, bands or thresholds; do not rerun a finished cell to change a
result. The design is declared in `external-review/library-audit-2026-12-06/evidence/X143/x173/F6/plan.md` (reviewed twice by Opus).

Scratch: `/tmp/x173-f6-<N>` (`<N>` = your runner number). Delete it once your results are pushed
and your report is sent.

## Assignment

Primary = 3,200 runs; nested = 40 designs (each 20 refutes on one fit). Core-hours from smoke
timings; on 4 cores each runner takes about 7 hours.

| runner | jobs, in this order | core-h |
| --- | --- | --- |
| 1 | `A0_sim_gauss primary 3200`, then the anchor check below, `A0_sim_gauss nested 40`, `G1_dummy_binary primary 3200`, `G1_dummy_binary nested 40`, `G2_dummy_binary_n4000 primary 3200` | about 24 (+5 if the spare runs) |
| 2 | `H1_sim_bounded_cf_flat primary 3200`, `H1_sim_bounded_cf_flat nested 40`, `K1_sim_binary_flat primary 3200`, `K1_sim_binary_flat nested 40` | about 26 |
| 3 | `J1_dummy_bounded_cf primary 3200`, `J1_dummy_bounded_cf nested 40`, `P1_plasmode_binary primary 3200`, `P1_plasmode_binary nested 40` | about 27 |
| 4 | `B1_plasmode_bounded_cf primary 3200`, `B1_plasmode_bounded_cf nested 40`, `G3_dummy_binary_rare primary 3200` | about 27 |
| 5 | `H2_sim_bounded_cf_flat_n4000 primary 3200`, `R1_dummy_binary_rr primary 3200` | about 27 |
| 6 | `G4_dummy_binary_cf primary 3200`, `T1_dummy_binary_att primary 3200` | about 25 |

**Anchor check (runner 1 only).** After `A0_sim_gauss primary 3200` finishes, run
`$PY -I f6_analyze.py $SCRATCH/out` and read the `Anchor:` line. If it says
`meets ... : False`, run `A0_sim_gauss spare 3200` next, then analyze again. If the spare also
misses the band, stop, push, and report to the X173 thread at once (the other runners carry on;
the row thread decides). Otherwise carry on with the rest of row 1.

## Setup

```bash
N=<your runner number>
cd /home/user/cleverly-tmle && git fetch origin && git checkout --detach 0af2a366
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install "scikit-learn<1.10"
cd /home/user/cleverly-beta-plans && git fetch origin main && git checkout --detach FETCH_HEAD
git checkout -b claude/x173-f6-run-$N
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/x173-f6-$N
F6=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X143/x173/F6
mkdir -p $SCRATCH/out $F6/out
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 F6_OUT=$SCRATCH/out
W=$(nproc --all)
$PY -c "import sklearn, cleverly; print(sklearn.__version__)"   # must print 1.9.x
```

The scripts are on plans main (merged with this brief). Run them from `$F6` with `python -I`.

## Commands

Run your jobs one after another in one background loop (example for runner 2; put your own jobs in
the list, in table order, each as `CELL:MODE:N`):

```bash
cd $F6
nohup sh -c 'for j in H1_sim_bounded_cf_flat:primary:3200 H1_sim_bounded_cf_flat:nested:40 \
                      K1_sim_binary_flat:primary:3200 K1_sim_binary_flat:nested:40; do
  IFS=: read c m n <<EOF
$j
EOF
  '"$PY"' -I f6_level.py $c $m $n '"$W"' || exit 1
done; echo ALL-DONE' > $SCRATCH/run.log 2>&1 &
```

Runner 1 runs `A0_sim_gauss:primary:3200` alone first, does the anchor check, then starts the loop
with the rest of its row (with the spare first if the check calls for it).

Keep the session active with **foreground** sleep-and-check polling every 5 minutes
(`sleep 290; tail -3 $SCRATCH/run.log; wc -l $SCRATCH/out/*.jsonl`) until `ALL-DONE` prints. Never
end the turn mid-run: an idle cloud session restarts and kills background jobs.

**Resume after a restart.** Each job appends one JSON line per run and skips the keys already
written, so restarting the same loop resumes it. Before restarting:
1. If `$SCRATCH/out` is gone, restore it from your branch: `for f in $F6/out/*.jsonl.gz; do gunzip -c $f > $SCRATCH/out/$(basename $f .gz); done`.
2. Drop a truncated last line from each file: `for f in $SCRATCH/out/*.jsonl; do sed -i '$ {/}$/!d}' $f; done`.
3. Rerun the loop with the same job list (finished jobs finish instantly).

A record holding `"error"` is a result, not a crash: do not delete it or rerun it. Nothing else may
run on the machine during the jobs.

## Checkpoints

At least hourly, and after each job finishes, copy the outputs to the branch and push:

```bash
cd $F6 && for f in $SCRATCH/out/*.jsonl; do gzip -c $f > out/$(basename $f).gz; done
git add -f out && git commit -m "X173-F6 runner $N: checkpoint" && git push -u origin claude/x173-f6-run-$N
```

Do not open a PR: the X173 thread merges the six branches' outputs into its registration PR.

## Report

When `ALL-DONE` prints (or a job fails, or runner 1's spare misses the band), push a final
checkpoint, then run `$PY -I f6_analyze.py $SCRATCH/out > out/analysis-run-$N.md`, commit and push
it, with the summary the analyzer writes: `cp $SCRATCH/out/f6_summary.json out/f6_summary-run-$N.json`.
Message the X173 thread **once** with: your runner number, each job's final printed line (runs,
fails, errors), the analysis tables, any errors or not-L2 runs, wall time per job, and the branch
and commit. Then delete `$SCRATCH`.
