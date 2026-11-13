# Fix-8 runner brief: isotonic-binding (Part G)

PRIORITY: fix study.

Follow `rows/Fix-8/runner-brief.md` for the rules, the environment, the keepalive, the steps before
and after a study, resume and the report, with these differences:

- Declaration commit: `617ac8f` on `claude/project-thread-vd8dst` (or a later commit on that
  branch that only adds registration or results files from the row thread; the run guard needs a
  clean tree with HEAD equal to its pushed upstream). Confirm `git log --oneline -1` shows it.
- Set `PYTHONPATH=.` (repo root) as well as the thread variables; `regenerate.py` imports `tests`:
  `export PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
  and `J=$(nproc --all)`.
- Keepalive as in the main brief: start the study in the background with output redirected to a
  log outside the repo, then poll in the foreground (each check under 10 minutes) until it exits.
  Never end your turn while it runs.
- One study:

| study | command | budget (4 vCPU) |
| --- | --- | --- |
| `isotonic-binding` | `.venv/bin/python tests/canonical/isotonic_binding/regenerate.py --output $OUT --jobs $J > /tmp/fix8-isotonic-binding.log 2>&1 &` | about 0.4 CPU-h, about 10 to 20 minutes wall |

  Budget from the pilot: about 0.07 s per fit (800 pilot fits took 55 s on one core); 8,800 fits
  (1,600 primary, 3,600 on stream `lg2`, 3,600 on stream `lg2_gs2`) are about 0.17 CPU-h of fits,
  about 0.35 CPU-h with the harness. No comparator, no R. A declared run refuses `--cache` and
  `--replicates`; do not pass them. An optional smoke before the declared run, into a scratch
  directory outside the repo: `--replicates 3 --output <scratch>` (then delete the scratch and
  confirm `git status -s` is empty).
- After the run: `git status -s` should list only files under `tests/canonical/isotonic_binding/`
  (the artifacts, `manifest.json`, `run.log`; failure CSVs only if a fit raised). Commit them as
  `Run the isotonic-binding study at 617ac8f` with the harness trailers, then
  `git pull --rebase origin claude/project-thread-vd8dst && git push origin claude/project-thread-vd8dst`
  (server-side "commit_refs" failure: push the files with the GitHub `push_files` tool).
- Design test afterwards: `.venv/bin/python -m pytest -q tests/unit/test_isotonic_binding_design.py`.
  Its `test_no_calibration_cell_reads_an_inadmissible_red` (calibration cells and the primary's
  truth rows through `gating_findings`) and `test_every_red_witness_is_a_shortfall_of_the_row`
  read the committed tables. The second one fails by design if a witness is red, because the
  support row has no shortfall yet; that is for the row thread, not you. Report every failure
  verbatim; do not act on it.
- Resume: as in the main brief (checkpoints under `~/.cache/cleverly/runs/isotonic-binding/`,
  rerun the same command with a new empty `--output`; move untracked primary artifacts out of
  `tests/canonical/isotonic_binding/` before a relaunch; `--fresh` discards checkpoints and is
  not needed for a resume).
- Report: commit SHA of the results, wall time, exit status, the design-test result, and these
  numbers from `tests/canonical/isotonic_binding/properties.csv` (no interpretation):
  `interval_calibration/projected_t1__correctly_specified` coverage, its interval, `se_ratio`
  and its interval, `disagree_share`, `coverage_difference` with its interval, `max_move`;
  `binding_witness/never_t1` and `material_move/never_t1` `coverage` and `coverage_ci_lower`
  (these are the shares); both controls' `passed`; `reported_large_move/projected_t1` coverage,
  `se_ratio`, `coverage_difference`, `max_move`; and `stalled_fits` on the
  `reported_levels/stalled_fits` and `reported_large_move/stalled_fits` rows.
