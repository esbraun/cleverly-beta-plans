# Runner brief: X2 S2 `replicate-weight-ltmle` pilot extension

The first pilot's declared decision (`pilot-decision.csv`, rule `pilot_decision`) reads `extend`:
the (L) centre is 0.971 with SE 0.011, so its predictive G0 pass is 0.88, short of 0.90 only
because the centre is not yet known well enough. The declared extension doubles each part's draws,
once. Everything in `rows/X2/s2-pilot-brief.md` applies, with exactly these changes:

- **Placement:** cloud, one runner. About 0.8 CPU-h (8,000 `linearized` and 800 of each refit
  part; the keys carry the new plan, so the first pilot's checkpoints are not reused). About
  15 minutes on 4 cores, under 1 hour to a pushed result.
- **Code:** the same commit `ab5b8691d08614d759a87172719165e2dc61bbc9`, set up as in section 1.
- **Run (section 2):** `P=/home/user/x2-s2-pilot-ext`, and the command adds exactly
  `--draws 8000 --refit-draws 800`:

```bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=/home/user/x2-s2-pilot-ext; J=$(nproc --all); mkdir -p $P
nohup .venv/bin/python -m tests.studies.replicate_weight_ltmle --pilot $P/out --draws 8000 --refit-draws 800 --jobs $J >> $P/pilot.log 2>&1 &
echo $! > $P/pid; date -u +%FT%TZ >> $P/starts
```

- **Polling, relaunch, stop conditions:** as sections 3, 4 and 6, with `P=/home/user/x2-s2-pilot-ext`
  (a relaunch repeats this command with the same arguments).
- **Commit (section 5):** the files replace the first pilot's on the same branch:

```bash
cd /home/user/cleverly-tmle
P=/home/user/x2-s2-pilot-ext
git fetch origin claude/project-thread-fx9gox-s2-pilot
git checkout -B claude/project-thread-fx9gox-s2-pilot FETCH_HEAD
D=tests/canonical/replicate_weight_ltmle/pilot
rm -f $D/pilot-*.csv $D/pilot-rows.csv.gz
cp $P/out/pilot-*.csv $P/out/pilot-rows.csv.gz $D/
git add -A -f $D
git status -s      # only files under tests/canonical/replicate_weight_ltmle/pilot/
git commit -F - <<'EOF'
Replace the X2 S2 pilot files with the declared extension (8,000 and 800 draws)

Pilot extension run at ab5b8691 on <nproc> cores: <wall time>, <restarts> restarts.

<the commit attribution lines your own session gives you>
EOF
git push -u origin claude/project-thread-fx9gox-s2-pilot
```

- **Report (section 7):** the same items, to the row thread. Do not interpret any number.
