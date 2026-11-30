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
