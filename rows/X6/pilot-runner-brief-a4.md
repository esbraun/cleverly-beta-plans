# X6 PR A: runner brief for the V3 pilot extension of `continuous-survival-variance`

Mechanical brief for a run-only thread. No design judgment: if anything differs from this brief,
stop and report to the X6 thread ("Add continuous-time survival and competing risks").

## What

Eric gated the 500-unit cell `v3_half_n` (2026-11-14 19:10Z). The pilot rerun (aa2c4167) holds it
at 1,000 draws, and three of its first-quartile rows read a plug-in pass below 0.90, so it extends
to 2,000 draws on the same streams, as V1 and V4 did. Fitting code is unchanged by the gating.

- Repo: esbraun/cleverly-tmle, branch `claude/x6-part-a`, commit `aa2c4167` (check out that
  commit even if the branch has moved on; push on top of the branch tip at the end).
- Budget: 1,000 fits at about 2.5 s, about 0.7 CPU-hours, about 15 minutes on 4 cores. Stop and
  report past 1 hour.

## Run

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x6-part-a
git checkout --detach aa2c4167
git status -s   # must be empty
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python -c "from tests.studies import continuous_survival_variance_pilot as p; print(p.draws(p.read(), 'v3_half_n'))"   # must print 1000
nohup .venv/bin/python -m tests.studies.continuous_survival_variance_pilot --jobs "$(nproc --all)" \
  --cells v3_half_n --draws 2000 --resume > /tmp/x6-pilot-v3.log 2>&1 &
```

Keep the session active with foreground polling (`sleep 120; tail -2 /tmp/x6-pilot-v3.log`). After
a restart, rerun the same command (it has `--resume`).

## When it finishes

1. Exit 0, no traceback; V3 holds 2,000 draws, V1 and V4 2,000, V2 and V7 1,000.
2. Print:

   ```bash
   .venv/bin/python - <<'EOF2'
   from tests.studies import continuous_survival_variance_pilot as p
   rows = p.read()
   print("failure shares", p.failure_shares(rows))
   c = p.plug_in_checks(rows, 6000)
   print(c.loc[c["cell"] == "v3_half_n"].to_string())
   print(rows.loc[rows["label"] == "v3_half_n"].groupby("label")["seconds"].median())
   EOF2
   ```

3. Commit only `tests/studies/continuous_survival_variance_pilot.csv.gz` with message "Extend the
   continuous-survival-variance pilot's V3 to 2,000 draws (at aa2c4167)" and the session's
   trailer lines. Then `git fetch origin claude/x6-part-a && git rebase origin/claude/x6-part-a`
   (the csv.gz is the only file you changed; if the rebase conflicts on it, stop and report) and
   `git push origin HEAD:claude/x6-part-a`. If the push fails server-side ("commit_refs"), push the
   file with the GitHub `push_files` tool.
4. Do not change code, seeds, thresholds or tests; do not run the design tests (the gating commit
   is not on the branch yet); no PR; no diagnosis.
5. Report to the X6 thread: the pushed commit, wall time and the printed readings.
