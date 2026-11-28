# Brief: regenerate continuous-survival-variance under the jump bound (full run)

Kind: **full regeneration**, about 40 CPU-h (the last declared run took 35,811 s wall on 4 jobs).

## Why not a targeted rerun

Under the jump bound as merged-for-review (S1: a cell is bounded only when its sum is at least one),
the bound acts only where the old engine refused, so rerunning just the 8 jump keys in
`tests/canonical/continuous_survival_variance/failures.csv` would be scientifically sound. The
driver does not support it under the declared-run rules, though:
`tests/canonical/declared_run.py` accepts only `--output`, `--jobs` and `--fresh`, refuses every
other flag, has no key or replicate selection, and keeps checkpoints per run. Passing
`--replicates` makes it a smoke run, which skips the property study and cannot publish the record.
The bespoke targeted tools in the tree (`band_rerun.py`, `seed_repair.py`) belong to other plans
and are not declared runs. So the record must come from a full declared run.

## Where and how to run

1. Check out the **pushed head of `claude/x6-jump-bound`** (not a local commit). The tree must be
   clean and `HEAD` must equal its upstream, or the driver refuses to start.
2. `cleverly` must be imported from this tree's `src`. The shared venv's editable install points at
   another checkout, so either reinstall it from this tree (`pip install -e .`) or set
   `PYTHONPATH=<tree>/src:<tree>`. The driver checks this and refuses otherwise.
3. Set every thread variable to 1 and run into an empty scratch directory outside the repository:

   ```bash
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
   python -m tests.canonical.continuous_survival_variance.regenerate \
       --output /path/to/empty/scratch --jobs N
   ```

   Pass `--fresh` if checkpoints from an earlier run of this study exist on the machine, so that no
   fit from the unbounded engine is reused. A crashed run resumes with a new empty `--output`.
4. Do not edit any code during the run. Keep the scratch directory and checkpoints until the PR
   merges, for audit, and record both paths (the driver prints them) in the X6 progress file.

## Expected outcome

From the A/B replay (`tests/studies/continuous_survival_jump_bound_replay.py`, recorded in
`tests/canonical/continuous_survival_bootstrap/pilot-diagnosis.md`):

- `v3_half_n` goes from 5,988 to 5,995 fits. Replicates 657, 1209, 2184, 3179, 4433, 4586 and
  5932 now fit. Replicate 4272 still fails, now on survival underflow after the bound acted
  (the message names the bound). The four "no event of cause 2" failures (1706, 2678, 2978,
  5079) are unchanged. `failures.csv` should then hold 5 rows for that scenario.
- Every replicate that fit before should be identical; `jump_bound_share` and
  `jump_bound_at_risk_share` are 0 on every row except the seven new fits.
- If any inherited fit changes, or the failure count differs, stop and report rather than commit.

## After the run

1. The driver copies the artifacts into `tests/canonical/continuous_survival_variance/`. Recheck
   `floors.csv` and `candidate-readings.csv` against the constants in
   `src/cleverly/survival/result.py`:
   - `MEASURED_N` (500),
   - `MEASURED_REL_SD`, the variance_rel_sd floor (0.24582894675266365),
   - `MEASURED_REL_SD_EARLY` (None),
   - `SHARE_FLOOR_DEFAULT`, the share floor (0.4).

   If a floor moves, update the constant and its comment from the new `floors.csv`, in the same
   commit as the record.
2. Run the gates:

   ```bash
   python -m pytest -q tests/unit/test_continuous_survival_variance_design.py
   python -m pytest -q tests/unit/test_method_evidence.py -k variance
   python -m pytest -q tests/unit/test_study_provenance.py
   ```

3. Regenerate the evidence pages with `python -m tests.studies.evidence.document`, then rewrite
   the paragraph at `docs/technical-reference/method-evidence/continuous-survival-variance.md`
   lines 126-131 (it says the regeneration under the bound is pending) and the X6 entry in
   `docs/roadmap.md`. Follow the prose procedure (`python -m tests.prose`, judge findings,
   `--update`) and build the docs with `-W`.
4. Commit the record and the doc updates, and **push to the same branch**:
   `git push -u origin x6-jump-bound:claude/x6-jump-bound`. Do not force-push.
