# X6 (a2): runner brief for the `continuous-survival-early-interval` pilot

This is a mechanical brief for a run-only thread. It needs no design judgment. If anything differs from this brief, stop and report to the X6 (a2) thread, "Continue X6 part (a2)".

## What

The pilot of the new study `continuous-survival-early-interval` draws 1,000 fits in each of five cells (`w1_rare_cause1`, `w2_weibull_admin`, `w3_base_4k`, `w4_rare_half_n`, `w5_heavier_weights`) on its own seed stream. It writes `tests/studies/continuous_survival_early_interval_pilot.parquet`. The X6 thread reads it to fill the declaration.

- **Repo:** esbraun/cleverly-tmle at commit `f828fd2e` (branch `claude/project-thread-h3vi15`). Check out that commit even if the branch has moved on.
- **Push target:** a new branch, `claude/x6-a2-pilot`. Never push to `claude/project-thread-h3vi15`.
- **Budget:** median seconds per fit, from a smoke run, are W1 4.4, W2 4.2, W3 43, W4 3.0 and W5 11.4. That is about 66 s per draw across the five cells, so about 18 CPU-hours in all. W3 alone is about 12 CPU-hours.
  - On 16 cores that is about 1.5 hours of wall time; on 4 cores, about 5 hours.
  - Stop and report if the run passes twice the expected wall time for your core count.
- **Memory:** a W3 fit holds 4,000 units. In the smoke run, loky workers died on 4 cores while other jobs were running. Run W3 with half the cores, as shown below.

## Run

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-h3vi15
git checkout --detach f828fd2e
git status -s   # must be empty
git checkout -b claude/x6-a2-pilot
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
N=$(nproc --all); H=$(( N / 2 > 1 ? N / 2 : 1 ))
nohup sh -c ".venv/bin/python -m tests.studies.continuous_survival_early_interval_pilot --jobs $N \
    --cells w1_rare_cause1 w2_weibull_admin w4_rare_half_n w5_heavier_weights --resume && \
  .venv/bin/python -m tests.studies.continuous_survival_early_interval_pilot --jobs $H \
    --cells w3_base_4k --resume" > /tmp/x6-a2-pilot.log 2>&1 &
```

**Keep the session active.** Cloud runner machines restart when a session sits idle, and a restart kills background jobs.
- Poll in the foreground for the whole run: `sleep 240; tail -3 /tmp/x6-a2-pilot.log`.
- Never end your turn while the run is going.

**After a restart** (the log stops growing and no python process is running):
- Run the same `nohup` command again from the checkout.
- `--resume` continues each cell from the first draw the file does not hold.
- If the file is missing after a restart, fetch the checkpoint first: `git fetch origin claude/x6-a2-pilot && git checkout claude/x6-a2-pilot`.

**Checkpoints.** About every 30 minutes, and whenever a cell finishes (the log prints "1000 of 1000 draws written"), push the file:

```bash
git add -f tests/studies/continuous_survival_early_interval_pilot.parquet
git commit -m "X6 (a2) pilot checkpoint" -m "<session trailer lines>"
git push -u origin claude/x6-a2-pilot
```

If a push fails server side ("commit_refs"), push the file with the GitHub `push_files` tool to the same branch.

## When it finishes

1. **Check the run.**
   - Both commands exited 0, and no traceback is in the log. Loky "worker stopped" warnings are fine if the draws were still written.
   - Every cell holds draws 0 to 999.
2. **Print the readings:**

   ```bash
   .venv/bin/python - <<'EOF2'
   import warnings; warnings.simplefilter("ignore")
   from tests.studies import continuous_survival_early_interval_pilot as p
   rows = p.read()
   print(rows.groupby("scenario")["replicate"].nunique())
   print(rows.loc[rows["refusal"].fillna("").ne("")].groupby(["scenario", "refusal"])["replicate"].nunique())
   print(rows.groupby("scenario")["seconds"].median())
   long = p.long_rows(rows)
   print("comparator factor", p.comparator_factor(long))
   print("harm control", p.harm_control(long))
   print("failure refusals at 6000", p.failure_refusals(rows, 6000))
   EOF2
   ```

3. **Commit and push.** Commit only the parquet file, as the final commit "X6 (a2) pilot, 1,000 draws per cell (at f828fd2e)", with the session trailer lines, and push it to `claude/x6-a2-pilot`.
4. **Limits.**
   - Do not change code, seeds, thresholds or tests.
   - Do not run the sizing (`primary_count`) or the design tests. The X6 thread does that.
   - No PR, and no diagnosis.
5. **Report to the X6 (a2) thread:** the pushed commit, the wall time, the core count and the printed readings.
