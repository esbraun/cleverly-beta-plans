# Audit evidence from X167 (Deep LTMLE) for X137

Row X167 of the 2026-12-06 library audit, scale cells (plan section 4) on the audit harness.
Route X167's `probes/deep_route.py:build` (archived with X167, `archive/INDEX.md`): `LTMLE({"always": 1, "never": 0},
joint_learner=TDTransformer(...)).fit(frame, ...)` (the study API refuses `joint_learner=`), every
other setting at its default (10 folds; 5 nodes, 100 baseline covariates plus 10 time-varying per
node, binary end-of-study outcome, censoring, moderate overlap, categoricals one-hot unless
stated). cleverly-tmle `4b50873d`, 4 cloud cores, `n_jobs=1`, one cold fit per cell. "tiny" is
`d_model=8, n_heads=2, n_layers=1, d_ff=16, max_epochs=1` (memory and overhead only); "default" is
`TDTransformer()`. The harness counts the network's training as overhead (it is not a fold
learner). "Designs" is the widest history design, 8 x n x 411 bytes. Records in
X167's `scale/` folder (archived).

| cell | n | p | network | wall s | peak GB | above data GB | designs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| n2k | 2,000 | 100 | tiny | 20.6 | 1.31 | 0.83 | 126 |
| n5000 | 5,000 | 100 | tiny | 53.2 | 2.52 | 2.01 | 122 |
| n10000 | 10,000 | 100 | tiny | 112.3 | 4.50 | 3.95 | 120 |
| n30k | 30,000 | 100 | tiny | 300.1 | 12.23 | 11.69 | 118 |
| codes10k | 10,000 | 100 (codes) | tiny | 46.4 | 1.69 | 1.18 | 94 |
| default-n2k | 2,000 | 100 | default | 218.3 (loaded) | 1.34 | 0.85 | 130 |

Overhead exponent in n 0.98. R0 and R1 not run: linear extrapolation gives about 39 GB at R0
(blocker X167-F1, out of memory on 15 GB). The memory guard predicts the shipped fit's arrays
(65.7 MiB at 2k against a 1,019 MiB measured peak, `probes/p07_memory_guard.py`). Rerun the n
ladder, R0, R1 and the p ladder after the X167-F1 fix.
