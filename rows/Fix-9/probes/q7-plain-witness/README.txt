Refit witness for the plain-form longitudinal-mtp regeneration (cleverly-tmle PR #748, band_rerun.PLAIN_FORM).
Run from a clean worktree at 58538bfa:
  PYTHONPATH=<wt>/src:<wt> OMP_NUM_THREADS=1 python witness_q7.py <committed property-replicates.parquet from fix9/regen-longitudinal-mtp b87304ee>
Output (Linux, 4 cores, 2026-11-25): 40 keys, 48 rows matched; estimate max rel diff 0.0107 (only the two
crossfit_overfitting/in_sample_control rows, 0.067 and 0.007 SE); every other row within ~1e-13 SE; covered equal 48/48.
