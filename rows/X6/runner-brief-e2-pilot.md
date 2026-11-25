# Brief: run the continuous-time-longitudinal pilot (X6 part (e), E2), second pilot

Revision 2026-11-25 (second pilot). The first pilot (a6b630d2) found a defect in the default
treatment model; the engine is fixed and the pilot's primary rows were reset at **8af58a2b**. Run the
same command again from that commit; the steps below are otherwise unchanged.

Kind: **pilot run** (not a declared run), about 16 to 23 cloud CPU-h (the first pilot took 5.75 h on 4 cores).
Allow up to 30 CPU-h before stopping to report. Cloud, run-only thread. Change no code.

## Where and how to run

1. Check out the pushed head of **`claude/x6-part-e2`** in esbraun/cleverly-tmle (commit
   **8af58a2b** or later). Keep the tree clean.
2. Import `cleverly` from this tree: `pip install -e .`, or `PYTHONPATH=<tree>/src:<tree>`. Check with
   `python -c "import cleverly; print(cleverly.__file__)"`.
3. Set every thread variable to 1 and use all cores:

   ```bash
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
   python -m tests.studies.continuous_time_longitudinal_pilot --jobs $(nproc --all) --kinds primary --resume
   ```

   **Pass `--kinds primary`.** The committed pilot file already holds the truth, capped, panel,
   feasibility and plug-in rows; `--resume` keeps them and adds only the 400 primary draws of each of
   the four cells. Without `--kinds` the driver reruns those truth rows first (about 7 minutes and
   6 GB more). Resume keys are cell and replicate, not HEAD, so a restart with the same command
   resumes safely.
4. Peak memory is about 2.1 GB per `cont_cf` worker. If the machine has less than
   2.2 GB × `--jobs` free, lower `--jobs` to fit.

## Outcomes

- **Completed.** Commit only `tests/studies/continuous_time_longitudinal_pilot.csv.gz`
  (`git add -f` if ignored) on `claude/x6-part-e2`, message "Rerun the continuous-time-longitudinal
  pilot on the stratified treatment default", and push. Open no PR.
- **A crash.** Report the traceback; change nothing; resume with the same command if the cause was
  the machine.

## Report to the X6 thread

The commit, wall time, cores, failed fits per cell, and the output of:

```bash
python - <<'PY'
from tests.canonical.continuous_time_longitudinal import regenerate as r
print(r.pilot_refusals())
PY
```

Do not edit the study modules, the declared counts, or the docs. The X6 thread reads the pilot.
