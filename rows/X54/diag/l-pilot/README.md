# X54 (l) plan pilots (2026-11-29, cleverly-tmle 69f2ff1e7)

Run from the cleverly-tmle root with `PYTHONPATH=. .venv/bin/python <script>`, two processes at most.

- `probe.py`, `probe_l2.py`, `probe_l4.py`: which estimates each clustered floor family computes at
  8 clusters, with each estimate's status (plan section 1.1). Every computed estimate other than the
  measured contrast read `few_cluster_estimand_plugin`; the refusals are listed in the plan.
- `pilot_point.py` (law `C=3, M=0`) and `pilot_m8.py` (law `C=-4, M=8`): the treated-share law of plan
  5.1 with a cluster covariate V, 1,000 and 800 draws per cell at 6, 8, 10 (and 6, 10) clusters,
  in-sample TMLE with the exact propensity and stacked TMLE with a GLM at `g_bounds="auto"`.
  Summaries: `share-c3-m0-summary.txt`, `share-c-4-m8-summary.txt` (`read_pilot.py`). 63 and 35
  CPU-s per 500 and 400 draws.
- `time_l.py`, `msm1.py`: CPU seconds per LTMLE fit at 10 clusters of 40 rows, one process:
  cross-fitted end-of-study 0.071, in-sample two-node 0.038, cross-fitted survival 0.061,
  cross-fitted competing 0.080, cross-fitted MSM over three regimens 0.210.

## Rev 2 additions (2026-11-30, same base)

Run as above, with `OMP_NUM_THREADS=1` for the timings. Each script's output is the `.txt` beside it.

- `probe.py`: its point loop now runs (it was `for fit in ():`, review 1 m3); `probe.txt`.
- `probe_scope.py`: every other point target of the four point families at 8 clusters (ey_obs, par,
  paf, regimes, IPSI, tilt, learned rule, projections, three arms, strata), with status or refusal
  (plan 1.1).
- `probe_ltmle_stochastic.py`: a known stochastic node regimen on both clustered `LTMLE` families.
- `time_rev2.py`: known against estimated mechanisms and MSM fits, cross-fitted and in sample, at
  4, 10 and 39 clusters (`time_rev2_threads.txt`, multithreaded BLAS) and at 10 with one thread
  (`time_rev2_one_thread.txt`).
- `hazard_range.py`, `end_range.py`: the rev 2 panel law's risks, cause incidences and end-of-study
  means by regimen and horizon (2e6 draws), plan 5.2.
- `key_power.py`: per-cell and per-key G1 and G2 pass probabilities by R (plan 5.0, M4).
- `budget_rev2.py`: the CPU-h projections of plan 5.1 to 5.3.
- `read_pilot.py` takes the CSV glob as its second argument (default `pilot_*.csv`). The rev 1 pilot
  CSVs are gone; the step-3 pilots on the declared laws keep theirs here.
