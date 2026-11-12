# Fix-4 design review (S1 to S5, before the local queue)

Reviewed 2026-11-12 against cleverly-tmle `0596bca` (branch `claude/project-thread-91h5zs`), plan
rev 2 section 5, `plan-review.md`, `impl-review.md` and `progress.md` (decisions 1 to 12, the S2
pilot). Nothing in cleverly-tmle was changed. Probes ran from the repo with `PYTHONPATH=.` and
one thread per library. They fitted about 2,500 small models in total, the largest an 800-draw
extension of the S2 pilot on the pilot stream (4 minutes on 3 processes).

**Verdict: queue after fixes.** Counts: blocker 0, should-fix 5, nit 4. No finding asks for a
change to R, a margin, a ceiling, a law or a seed. Three of them change declaration text
(findings 1, 3 and 4), finding 2 changes the runner commands and one non-hashed driver file,
and finding 5 is a sequencing check.

The equal10 J10 DR-TMLE positive cell is not marginal. Its pilot coverage of 0.9175 was a low
400-draw block. The next 800 draws on the same stream read 0.946, and the 1,200 draws together
read 0.9367. Paired with the stacked `TMLE` on the same draws, the DR-TMLE coverage is higher by
0.004 (SE 0.0055). The run will read the committed `tmle_crossfit` coverage of 0.935, which
reproduces bit for bit, plus that paired difference. That predicts 0.939 ± 0.0055 against a pass
threshold of 0.91225, so the pass probability is about 1. This is finite-sample behaviour shared
by every fit at that size, not a defect and not a design fault (finding 3 and the J10 section).

## Pass probability, control power and smallest cell, per gated cell

The pass probability is P(the cell's declared rule passes at the declared R). "Re-read" marks a
cell whose rows reproduce bit for bit at the shipped code. Its verdict under the new rule is
computed from the committed rows, so it is known before the run. Reproduction was checked here on
6 S2 replicates across `tmle_cv_evaluation`, `tmle_in_sample`, `ltmle_in_sample` and
`tmle_crossfit` (largest difference 5.6e-17), on S1 replicate 17 of every retained family
(difference 0), on S3 replicate 3 of every family (difference 0), and for S5 by the plan's two
replicates. Control power is the probability that the control shows the failure it claims. Its
targeted failure (no cluster effect, or an inert cluster aggregation) gives a paired or IID ratio
near 1, which fails with probability about 1 under every ceiling here.

### Cells whose outcome is not known in advance

| study | cell | pass probability at declared R | control power | smallest cell |
| --- | --- | --- | --- | --- |
| S1 | `cluster_robust_fold_evaluated_cluster_covariate` (pos) | 0.998 at the Jensen ratio 0.9917; 0.976 at the committed 0.981; 0.971 at 0.98. Predictive, over the committed ratio's own uncertainty: 0.89 (SE clause) times 0.98 (coverage clause). The coverage clause alone: 0.999 at 0.9425, 0.855 at 0.935 | n/a | 40 clusters of 30 rows, 10 folds: 4 clusters (120 rows) per validation fold, 36 clusters (1,080 rows) per training set |
| S1 | `iid_control_fold_evaluated_cluster_covariate` (ctl) | about 1: committed IID SE ratio 0.345, upper 0.358, ceiling 0.80; coverage gain about 0.44, floor 0.03 | about 1 | as above |
| S2 | `drtmle_crossfit__equal10__j10__t_reference` | about 1. Realized coverage = committed TMLE 0.935 + paired difference (+0.0042 ± 0.0055), threshold 0.91225. Plug-in at the 1,200-draw coverage 0.9367: 1.000; predictive 0.9985. Pilot alone: plug-in 0.891 exact (0.9075 resampled), predictive 0.635 | n/a | 2 clusters (20 rows) per validation fold; foldwise leave-two-out complements of 6 clusters (60 rows) |
| S2 | `drtmle_crossfit__equal10__j10__iid_t_control` | clause 1: 0.9975 at the 1,200-draw paired ratio 0.7732 (pilot alone 0.91); clause 2: 1.000 (SE ratio 1.016 on 1,200 draws) | about 1 | as above |
| S2 | `drtmle_crossfit__equal10__j20__t_reference` | predictive 0.999 (pilot 0.955) | n/a | 4 clusters (40 rows) per validation fold |
| S2 | `drtmle_crossfit__equal10__j20__iid_t_control` | clause 1: 1.000 (0.7318); clause 2: 0.994 (SE ratio 1.062, the highest) | about 1 | as above |
| S2 | `drtmle_crossfit__equal10__j30__t_reference` | 1.000 (pilot 0.9675) | n/a | 6 clusters (60 rows) per validation fold |
| S2 | `drtmle_crossfit__equal10__j30__iid_t_control` | clause 1: 1.000; clause 2: 0.9998 | about 1 | as above |
| S2 | `drtmle_crossfit__unequal_informative__j10__t_reference` | 0.97. Realized coverage = committed TMLE 0.931 + paired difference (0.000 ± 0.010, 400 pilot pairs). Pilot alone: predictive 0.891 | n/a | 2 clusters (about 20 rows) per validation fold |
| S2 | `drtmle_crossfit__unequal_informative__j10__iid_t_control` | clause 1: 1.000 (0.6748); clause 2: 1.000 | about 1 | as above |
| S2 | `drtmle_crossfit__unequal_informative__j20__t_reference` | predictive 0.997 | n/a | 4 clusters per validation fold |
| S2 | `drtmle_crossfit__unequal_informative__j20__iid_t_control` | 1.000 / 1.000 | about 1 | as above |
| S2 | `drtmle_crossfit__unequal_informative__j30__t_reference` | predictive 0.998 | n/a | 6 clusters per validation fold |
| S2 | `drtmle_crossfit__unequal_informative__j30__iid_t_control` | 1.000 / 1.000 | about 1 | as above |

"Predictive" means: average the exact binomial or normal pass probability over the pilot's own
uncertainty about the true value. For coverage, that is a Jeffreys posterior. For a ratio, it is
a normal with variance equal to the pilot's bootstrap variance plus the variance at R = 4,000.
The pilot's own resampling (`s2_pilot_power.py`) is a plug-in estimate: it resamples 4,000 of 400
fits and so treats the pilot's 400 draws as the population (finding 3).

### Re-read cells (rows reproduce; verdict computed from the committed rows under the new rule)

| study | cell | pass probability at declared R | control power | smallest cell |
| --- | --- | --- | --- | --- |
| S1 | `clustered_inference/cluster_robust` | 1 (re-read; SE CI [0.962, 1.036], cov CI [0.942, 0.964]) | n/a | 200 clusters, 5 folds (40 per fold) |
| S1 | `clustered_inference/iid_control` | 1 (re-read; IID SE ratio 0.586, upper 0.608 vs 0.80) | about 1 | as above |
| S1 | `clustered_inference/cluster_robust_drtmle` | 1 (re-read; SE CI [0.958, 1.033], cov CI [0.934, 0.958]) | n/a | as above |
| S1 | `clustered_inference/iid_control_drtmle` | 1 (re-read; upper 0.610 vs 0.80) | about 1 | as above |
| S1 | `estimand_weighting/individual_average` | 1 (re-read; CP lower 0.938) | n/a | as above |
| S1 | `estimand_weighting/cluster_average_weights` | 1 (re-read; CP lower 0.941) | n/a | as above |
| S1 | `estimand_weighting/cluster_average_truth` | 1 (re-read; CP upper 0.0022 vs 0.50) | about 1 | as above |
| S1 | `estimand_weighting/individual_average_truth` | 1 (re-read; CP upper 0.0022 vs 0.50) | about 1 | as above |
| S2 | `ltmle_in_sample__equal10__j20__iid_t_control` | 1 (re-read: paired upper 0.718 < 0.80; positive SE upper 1.022 <= 1.20) | about 1 | 20 clusters, 200 rows (in sample) |
| S2 | `ltmle_in_sample__equal10__j20__t_reference` | 1 (re-read; coverage 0.9410, CP lower 0.9307 vs 0.90) | n/a | 20 clusters, 200 rows (in sample) |
| S2 | `ltmle_in_sample__equal10__j30__iid_t_control` | 1 (re-read: paired upper 0.718 < 0.80; positive SE upper 1.023 <= 1.20) | about 1 | 30 clusters, 300 rows (in sample) |
| S2 | `ltmle_in_sample__equal10__j30__t_reference` | 1 (re-read; coverage 0.9493, CP lower 0.9396 vs 0.90) | n/a | 30 clusters, 300 rows (in sample) |
| S2 | `ltmle_in_sample__unequal_informative__j20__iid_t_control` | 1 (re-read: paired upper 0.593 < 0.80; positive SE upper 0.992 <= 1.20) | about 1 | 20 clusters, 200 rows (in sample) |
| S2 | `ltmle_in_sample__unequal_informative__j20__t_reference` | 1 (re-read; coverage 0.9430, CP lower 0.9329 vs 0.90) | n/a | 20 clusters, 200 rows (in sample) |
| S2 | `ltmle_in_sample__unequal_informative__j30__iid_t_control` | 1 (re-read: paired upper 0.591 < 0.80; positive SE upper 1.013 <= 1.20) | about 1 | 30 clusters, 300 rows (in sample) |
| S2 | `ltmle_in_sample__unequal_informative__j30__t_reference` | 1 (re-read; coverage 0.9448, CP lower 0.9348 vs 0.90) | n/a | 30 clusters, 300 rows (in sample) |
| S2 | `tmle_crossfit__equal10__j10__iid_t_control` | 1 (re-read: paired upper 0.740 < 0.80; positive SE upper 1.014 <= 1.20) | about 1 | 2 clusters (20 rows) per validation fold |
| S2 | `tmle_crossfit__equal10__j10__t_reference` | 1 (re-read; coverage 0.9350, CP lower 0.9243 vs 0.90) | n/a | 2 clusters (20 rows) per validation fold |
| S2 | `tmle_crossfit__equal10__j20__iid_t_control` | 1 (re-read: paired upper 0.727 < 0.80; positive SE upper 1.036 <= 1.20) | about 1 | 4 clusters (40 rows) per validation fold |
| S2 | `tmle_crossfit__equal10__j20__t_reference` | 1 (re-read; coverage 0.9425, CP lower 0.9324 vs 0.90) | n/a | 4 clusters (40 rows) per validation fold |
| S2 | `tmle_crossfit__equal10__j30__iid_t_control` | 1 (re-read: paired upper 0.723 < 0.80; positive SE upper 1.031 <= 1.20) | about 1 | 6 clusters (60 rows) per validation fold |
| S2 | `tmle_crossfit__equal10__j30__t_reference` | 1 (re-read; coverage 0.9518, CP lower 0.9423 vs 0.90) | n/a | 6 clusters (60 rows) per validation fold |
| S2 | `tmle_crossfit__unequal_informative__j10__iid_t_control` | 1 (re-read: paired upper 0.616 < 0.80; positive SE upper 0.957 <= 1.20) | about 1 | 2 clusters (20 rows) per validation fold |
| S2 | `tmle_crossfit__unequal_informative__j10__t_reference` | 1 (re-read; coverage 0.9310, CP lower 0.9200 vs 0.90) | n/a | 2 clusters (20 rows) per validation fold |
| S2 | `tmle_crossfit__unequal_informative__j20__iid_t_control` | 1 (re-read: paired upper 0.597 < 0.80; positive SE upper 1.005 <= 1.20) | about 1 | 4 clusters (40 rows) per validation fold |
| S2 | `tmle_crossfit__unequal_informative__j20__t_reference` | 1 (re-read; coverage 0.9453, CP lower 0.9353 vs 0.90) | n/a | 4 clusters (40 rows) per validation fold |
| S2 | `tmle_crossfit__unequal_informative__j30__iid_t_control` | 1 (re-read: paired upper 0.593 < 0.80; positive SE upper 1.023 <= 1.20) | about 1 | 6 clusters (60 rows) per validation fold |
| S2 | `tmle_crossfit__unequal_informative__j30__t_reference` | 1 (re-read; coverage 0.9470, CP lower 0.9372 vs 0.90) | n/a | 6 clusters (60 rows) per validation fold |
| S2 | `tmle_cv_evaluation__equal10__j10__iid_t_control` | 1 (re-read: paired upper 0.767 < 0.80; positive SE upper 1.003 <= 1.20) | about 1 | 2 clusters (20 rows) per validation fold |
| S2 | `tmle_cv_evaluation__equal10__j10__t_reference` | 1 (re-read; coverage 0.9405, CP lower 0.9302 vs 0.90) | n/a | 2 clusters (20 rows) per validation fold |
| S2 | `tmle_cv_evaluation__equal10__j20__iid_t_control` | 1 (re-read: paired upper 0.739 < 0.80; positive SE upper 1.032 <= 1.20) | about 1 | 4 clusters (40 rows) per validation fold |
| S2 | `tmle_cv_evaluation__equal10__j20__t_reference` | 1 (re-read; coverage 0.9450, CP lower 0.9350 vs 0.90) | n/a | 4 clusters (40 rows) per validation fold |
| S2 | `tmle_cv_evaluation__equal10__j30__iid_t_control` | 1 (re-read: paired upper 0.731 < 0.80; positive SE upper 1.029 <= 1.20) | about 1 | 6 clusters (60 rows) per validation fold |
| S2 | `tmle_cv_evaluation__equal10__j30__t_reference` | 1 (re-read; coverage 0.9510, CP lower 0.9415 vs 0.90) | n/a | 6 clusters (60 rows) per validation fold |
| S2 | `tmle_in_sample__equal10__j10__iid_t_control` | 1 (re-read: paired upper 0.723 < 0.80; positive SE upper 0.985 <= 1.20) | about 1 | 10 clusters, 100 rows (in sample) |
| S2 | `tmle_in_sample__equal10__j10__t_reference` | 1 (re-read; coverage 0.9303, CP lower 0.9192 vs 0.90) | n/a | 10 clusters, 100 rows (in sample) |
| S2 | `tmle_in_sample__equal10__j20__iid_t_control` | 1 (re-read: paired upper 0.718 < 0.80; positive SE upper 1.021 <= 1.20) | about 1 | 20 clusters, 200 rows (in sample) |
| S2 | `tmle_in_sample__equal10__j20__t_reference` | 1 (re-read; coverage 0.9400, CP lower 0.9297 vs 0.90) | n/a | 20 clusters, 200 rows (in sample) |
| S2 | `tmle_in_sample__equal10__j30__iid_t_control` | 1 (re-read: paired upper 0.718 < 0.80; positive SE upper 1.022 <= 1.20) | about 1 | 30 clusters, 300 rows (in sample) |
| S2 | `tmle_in_sample__equal10__j30__t_reference` | 1 (re-read; coverage 0.9500, CP lower 0.9404 vs 0.90) | n/a | 30 clusters, 300 rows (in sample) |
| S2 | `tmle_in_sample__unequal_informative__j10__iid_t_control` | 1 (re-read: paired upper 0.607 < 0.80; positive SE upper 0.929 <= 1.20) | about 1 | 10 clusters, 100 rows (in sample) |
| S2 | `tmle_in_sample__unequal_informative__j10__t_reference` | 1 (re-read; coverage 0.9240, CP lower 0.9126 vs 0.90, the smallest margin of S2) | n/a | 10 clusters, 100 rows (in sample) |
| S2 | `tmle_in_sample__unequal_informative__j20__iid_t_control` | 1 (re-read: paired upper 0.593 < 0.80; positive SE upper 0.992 <= 1.20) | about 1 | 20 clusters, 200 rows (in sample) |
| S2 | `tmle_in_sample__unequal_informative__j20__t_reference` | 1 (re-read; coverage 0.9433, CP lower 0.9332 vs 0.90) | n/a | 20 clusters, 200 rows (in sample) |
| S2 | `tmle_in_sample__unequal_informative__j30__iid_t_control` | 1 (re-read: paired upper 0.591 < 0.80; positive SE upper 1.013 <= 1.20) | about 1 | 30 clusters, 300 rows (in sample) |
| S2 | `tmle_in_sample__unequal_informative__j30__t_reference` | 1 (re-read; coverage 0.9448, CP lower 0.9348 vs 0.90) | n/a | 30 clusters, 300 rows (in sample) |
| S5 | `ltmle_crossfit__equal40__j20__iid_t_control` | 1 (re-read; paired upper 0.658, positive SE upper 1.014) | about 1 | 4 clusters per validation fold |
| S5 | `ltmle_crossfit__equal40__j20__t_reference` | 1 (re-read; CP lower 0.9372) | n/a | 4 clusters per validation fold |
| S5 | `ltmle_crossfit__equal40__j30__iid_t_control` | 1 (re-read; paired upper 0.654, positive SE upper 1.038) | about 1 | 6 clusters per validation fold |
| S5 | `ltmle_crossfit__equal40__j30__t_reference` | 1 (re-read; CP lower 0.9402) | n/a | 6 clusters per validation fold |
| S5 | `ltmle_crossfit__unequal40__j20__iid_t_control` | 1 (re-read; paired upper 0.637, positive SE upper 1.001) | about 1 | 4 clusters per validation fold |
| S5 | `ltmle_crossfit__unequal40__j20__t_reference` | 1 (re-read; CP lower 0.9286) | n/a | 4 clusters per validation fold |
| S5 | `ltmle_crossfit__unequal40__j30__iid_t_control` | 1 (re-read; paired upper 0.626, positive SE upper 1.014) | about 1 | 6 clusters per validation fold |
| S5 | `ltmle_crossfit__unequal40__j30__t_reference` | 1 (re-read; CP lower 0.9324) | n/a | 6 clusters per validation fold |
| S3 (gated) | `interval_calibration/clustered__declared` | 1 (re-read, coverage +0.001 at t190; SE ratio CI [0.972, 1.011], cov CI [0.938, 0.951]) | n/a | 200 clusters, 10 folds (20 per fold) |
| S3 (gated) | `interval_calibration/clustered__noise_control` | 1 (re-read; SE ratio CI [0.698, 0.727], cov CI [0.827, 0.848]) | about 1 | 200 clusters, 10 folds (20 per fold) |
| S3 (gated) | `interval_calibration/clustered__row_variance_control` | 1 (re-read; SE ratio CI [0.644, 0.670], cov CI [0.792, 0.815]) | about 1 | 200 clusters, 10 folds (20 per fold) |
| S3 (gated) | `interval_calibration/clustered__shrunken_se_control` | 1 (re-read; SE ratio CI [0.680, 0.708], cov CI [0.816, 0.838]) | about 1 | 200 clusters, 10 folds (20 per fold) |
| S3 (gated) | `interval_calibration/clustered_few__declared` | 1 (re-read; df already J - V = 20; SE ratio CI [0.969, 1.009], cov CI [0.940, 0.953]) | n/a | 30 clusters of 34, 10 folds (3 per fold) |
| S3 (gated) | `interval_calibration/clustered_few__noise_control` | 1 (re-read; SE ratio CI [0.691, 0.719], cov CI [0.842, 0.862]) | about 1 | 30 clusters of 34, 10 folds (3 per fold) |
| S3 (gated) | `interval_calibration/clustered_few__shrunken_se_control` | 1 (re-read; SE ratio CI [0.678, 0.706], cov CI [0.831, 0.852]) | about 1 | 30 clusters of 34, 10 folds (3 per fold) |
| S3 (gated) | `interval_calibration/fold_targeted__declared` | 1 (re-read; SE ratio CI [0.974, 1.012], cov CI [0.943, 0.955]) | n/a | n = 2,000, 10 folds |
| S3 (gated) | `interval_calibration/fold_targeted__noise_control` | 1 (re-read; SE ratio CI [0.693, 0.720], cov CI [0.823, 0.844]) | about 1 | n = 2,000, 10 folds |
| S3 (gated) | `interval_calibration/fold_targeted__shrunken_se_control` | 1 (re-read; SE ratio CI [0.681, 0.708], cov CI [0.815, 0.837]) | about 1 | n = 2,000, 10 folds |
| S3 (gated) | `interval_calibration/weighted__declared` | 1 (re-read; SE ratio CI [0.950, 0.989], cov CI [0.934, 0.948]) | n/a | n = 2,000, 10 folds |
| S3 (gated) | `interval_calibration/weighted__noise_control` | 1 (re-read; SE ratio CI [0.687, 0.716], cov CI [0.822, 0.843]) | about 1 | n = 2,000, 10 folds |
| S3 (gated) | `interval_calibration/weighted__shrunken_se_control` | 1 (re-read; SE ratio CI [0.665, 0.692], cov CI [0.802, 0.824]) | about 1 | n = 2,000, 10 folds |
| S3 (gated) | `targeting_necessity/fold_targeted__targeted` | 1 (re-read; cov CI lower 0.904, the smallest margin of S3; unclustered, so (d) does not touch it) | n/a | n = 2,000, 10 folds |
| S3 (gated) | `targeting_necessity/fold_targeted__untargeted` | 1 (re-read; cov CI lower 0.749) | about 1 | n = 2,000, 10 folds |
| S4 (gated) | `interval_calibration/clustered__declared` | 1 (re-read; stacked, normal at 200 clusters, unchanged; SE ratio CI [0.968, 1.007], cov CI [0.937, 0.949]) | n/a | 200 clusters, 10 folds (20 per fold) |
| S4 (gated) | `interval_calibration/clustered__noise_control` | 1 (re-read; SE ratio CI [0.693, 0.721], cov CI [0.819, 0.840]) | about 1 | 200 clusters, 10 folds (20 per fold) |
| S4 (gated) | `interval_calibration/clustered__row_variance_control` | 1 (re-read; SE ratio CI [0.748, 0.777], cov CI [0.853, 0.872]) | about 1 | 200 clusters, 10 folds (20 per fold) |
| S4 (gated) | `interval_calibration/clustered__shrunken_se_control` | 1 (re-read; SE ratio CI [0.774, 0.805], cov CI [0.865, 0.883]) | about 1 | 200 clusters, 10 folds (20 per fold) |
| S4 (gated) | `interval_calibration/rows__declared` | 1 (re-read; SE ratio CI [0.974, 1.013], cov CI [0.940, 0.952]) | n/a | n = 2,000, 10 folds |
| S4 (gated) | `interval_calibration/rows__noise_control` | 1 (re-read; SE ratio CI [0.698, 0.725], cov CI [0.826, 0.847]) | about 1 | n = 2,000, 10 folds |
| S4 (gated) | `interval_calibration/rows__shrunken_se_control` | 1 (re-read; SE ratio CI [0.779, 0.811], cov CI [0.870, 0.888]) | about 1 | n = 2,000, 10 folds |
| S4 (gated) | `interval_calibration/weighted__declared` | 1 (re-read; SE ratio CI [0.967, 1.004], cov CI [0.943, 0.955]) | n/a | n = 2,000, 10 folds |
| S4 (gated) | `interval_calibration/weighted__noise_control` | 1 (re-read; SE ratio CI [0.689, 0.715], cov CI [0.814, 0.835]) | about 1 | n = 2,000, 10 folds |
| S4 (gated) | `interval_calibration/weighted__shrunken_se_control` | 1 (re-read; SE ratio CI [0.773, 0.804], cov CI [0.868, 0.886]) | about 1 | n = 2,000, 10 folds |

S4's only moved row is the reported `fold_evaluated_reporting/clustered__fold_evaluated`
(diagnostic, coverage 0.9433 to 0.9451 at t190). Its `paired_error_difference` reads errors, not
intervals, so the `UNEQUAL_CLUSTERS_RULE` clause it feeds does not move.

### Family-wise chance of at least one false red, per study

| study | gated cells | known in advance | plug-in | predictive |
| --- | --- | --- | --- | --- |
| S1 | 10 | 8 re-read, all pass | 0.024 (covariate positive at 0.981) | about 0.13 (the SE clause's 0.89 times the coverage clause's 0.98) |
| S2 | 50 | 38 re-read, all pass | under 0.01 | about 0.045: the product over the 12 DR-TMLE cells above, mostly unequal J10 positive (0.97) and equal J20 clause 2 (0.994) |
| S3 (gated) | 15 | all, coverage +0.001 on one | about 0 | about 0 (rows reproduce on a stack other than the L7 declared stack too) |
| S4 (gated) | 10 | all | 0 | 0 |
| S5 | 8 | all | 0 | 0 |

S1's predictive figure assumes that the true SE ratio is uncertain around the committed 0.981
(SD 0.0144). The guide's sizing rule (pass probability at least 0.90 under perfect calibration)
holds: 0.998 at the Jensen ratio and 0.971 at 0.98 (`test_clustered_unequal_study.py:182-260`).

## Check by check

1. **Law.** Every estimand is well defined. I recomputed two truths independently:
   - Covariate `ey1` by a 200-node 2-D Gauss-Hermite tensor gives 0.5450244186897326, equal to
     `laws.covariate_truth()["ey1"]` (difference 0.0).
   - The equal10 and informative ATEs by 4e6-row Monte Carlo of `informative_mean` give 0.10422
     and -0.12148, against the module's 0.104049 and -0.121327. The differences are 1.7e-4 and
     -1.5e-4, about one Monte Carlo SE.
   - Positivity holds. The few-cluster propensity is `expit(0.3 W1 + 0.6 W2)`, which reaches the
     DR-TMLE bounds (0.01, 0.99) only beyond 6.9 SD. The covariate law uses
     `expit(0.3 W1 + 0.3 W2)`.
   - Rows per fold are adequate. The thinnest cell is J = 10 in 5 folds: 2 clusters (20 rows) per
     validation fold, and 6-cluster leave-two-out complements for the foldwise slabs. No fit
     failed in 3,200 shipped-code DR-TMLE fits (2,400 pilot, 800 extension).
2. **Controls.** Clause 1 fails whenever the true paired ratio exceeds about 0.792 at R = 4,000.
   A law without a cluster effect, or an inert aggregation, reads about 1, so the power to show
   that failure is about 1. Clause 2 fails when the positive SE ratio times the inflation exceeds
   about 1.17 (the 1.20 ceiling less 2.576 bootstrap SDs). Power is about 1 for the plan's ×2
   mutation, and about 1 for any inflation above 1.15 on the DR-TMLE cells. The margins are
   smallest at DR-TMLE equal J10 for clause 1 (0.773 against 0.792) and at equal J20 for clause 2
   (1.062 against about 1.17). The S1 covariate control sits at 0.345 against 0.80, and its gain
   is about 0.44 against 0.03.
3. **Ladder.** The smallest counts are adequate (check 1). 10 clusters is the package floor, and
   the pilot found no lost fit.
4. **Pass probabilities.** They are in the tables above. Every gated cell is at least 0.97 under
   the best available estimate, and every calibration cell meets the 0.90 rule under perfect
   calibration.
5. **Something to measure.**
   - No gated check is vacuous.
   - The (d) reference is exercised. S1 asserts df 30 per fit (`clustered_unequal_properties.py:216-217`).
     S2 checks `expected_reference_df` per fit. In S3 and S4, a probe of the learned-rule
     fold-evaluated fit at 200 clusters in 10 folds reads `reference_df` 190, and the stacked fit
     reads `None`.
   - The size of the (d) effect is not published anywhere, though (finding 4).
   - The DR-TMLE linear-remainder exposure is correctly out of scope. The cells pass
     `OracleTreatment(ExactPropensity())` (`clustered_unequal_cvtmle.py:215`), so `g_n = g_0`
     and the audit's `R_3` term is identically zero (H2). The g-wrong branch cannot occur.
6. **Comparator.** The R `ltmle` primary pairs the in-sample `LTMLE` at 20 clusters, which
   reproduces bit for bit, so it still pairs. The Dockerfile hash matches. The `run_study.R` and
   `study_harness.R` hash differences are declared result-neutral in
   `tests/canonical/provenance-revisions.md:43` and `:64`. The regenerated manifest records the
   current bytes.
7. **Declaration and commands.** See findings 1 and 2, and the runner commands below. The design
   and description tests pass: 121 passed for `test_clustered_unequal_study.py`,
   `test_clustered_cross_fitted_ltmle.py`, the two learned-rule design tests and
   `test_few_cluster_control.py`, and 7 for `test_study_provenance.py` on these studies. Every
   declared cell of S1, S2 and S5 has a description, and no S1 or S2 pilot seed meets a study
   seed.

## Findings

### 1. should-fix: S3 and S4 are gated, not reporting (declaration text changes)

Evidence: `tests/studies/learned_rule_compositions.py:104` and `tests/studies/learned_rule_stacked.py:164`
both declare `publication_policy="gated"`. Plan section 5 says "Each study keeps its `reporting`
policy", and the review context repeats it. Under `gated`, a red verdict publishes the run and
then stops with the driver's error (`declared_run.py` module docstring), and the fast tier then
fails. The risk is small here: every S3 and S4 gated cell is a re-read (table), and the smallest
margin, S3 `targeting_necessity` at CP lower 0.904, is unclustered and untouched by (d).

Fix: correct plan 5 and 5.3 to "S1, S2 and S5 `reporting`; S3 and S4 keep `gated`", and put the
same words in the queue items. No code change.

### 2. should-fix: the queue's command form is refused, and S5 has no declared run form (runner brief changes; one non-hashed file)

Evidence:
- `tests/canonical/declared_run.py:159-166` accepts `--output`, `--jobs` and `--fresh` only. I
  ran `ltmle_few_cluster/regenerate.py --output ... --jobs 16 --reference-jobs 8 --cache ...`,
  and it printed "refused: a declared run takes --output, --jobs and --fresh only". The same
  happens for `learned_rule_stacked/regenerate.py` (rule L11). `guide/studies.md` ("The local
  Study queue") asks for `--jobs`, `--reference-jobs` and `--cache` in every queue item. S1 to S4
  use the declared form. S2's R `ltmle` phase runs inside the same declared invocation, with
  `--reference-jobs` defaulting to `--jobs` (`regenerate.py:1076-1082`). So plan 5.5's separate
  "S2 R phase" is one command, and `--skip-reference` is refused too.
- `tests/canonical/few_cluster_crossfit_ltmle/regenerate.py` calls `regenerate.main` directly.
  It writes into the study directory during the run, so the relaunch trap applies. It has no
  thread-variable or clean-tree guard and no `run.log`. Its committed manifest records
  `cleverly_worktree_clean: false` and the folder has no `run.log`.
- `write_manifest` reads `git status` when each run finishes. Two declared runs started together
  would mark each other's copied artifacts as a dirty tree.

Fix: change S5's `regenerate.py` to the same 10 lines as `clustered_unequal_cvtmle/regenerate.py`
(`from tests.canonical.declared_run import run`). It is not in S5's hashed module list, and S5
regenerates anyway. In the brief: run the studies one at a time, and commit and push each
study's artifacts before the next starts, because the guard needs HEAD equal to upstream and a
clean tree. Pass `--output <new empty dir outside the repo> --jobs 16` and nothing else. Add a
note to the guide's queue format that declared runs take no `--cache` or `--reference-jobs`.

### 3. should-fix: the pilot's pass probabilities are plug-in, and equal10 J10 was read on a low block (design-test constants change; R and margins do not)

Evidence:
- `s2_pilot_power.py` resamples 4,000 of the 400 pilot fits, so its probabilities treat the
  pilot as the population. With the pilot's own uncertainty, the pilot alone predicts 0.635 for
  equal10 J10 positive, 0.891 for unequal J10 positive and 0.91 for equal10 J10 clause 1 (table
  note). Those do not clear 0.90.
- The extension fixes this without touching the study. I ran 800 more draws on the same pilot
  stream (`stream_seed(STUDY, "pilot", "equal10/J10", r)`, r = 400 to 1199, none of them a study
  seed) and fitted `drtmle_crossfit` and `tmle_crossfit` on each draw. I also fitted
  `tmle_crossfit` on the 400 pilot draws of equal10 J10 and unequal J10. Those draws reproduce
  the committed pilot rows exactly.

| draws | DR-TMLE coverage | TMLE coverage | DR - TMLE paired | DR SE ratio | paired IID/cluster |
| --- | --- | --- | --- | --- | --- |
| equal10 J10, 0 to 399 (pilot) | 0.9175 | 0.9300 | -0.0125 (SE 0.0109) | 0.994 | 0.7776 |
| equal10 J10, 400 to 1199 | 0.9463 | 0.9337 | +0.0125 (SE 0.0061) | 1.027 | 0.7711 |
| equal10 J10, all 1,200 | 0.9367 | 0.9325 | +0.0042 (SE 0.0055) | 1.016 | 0.7732 |
| unequal J10, 0 to 399 | 0.9300 | 0.9300 | 0.0000 (SE 0.0100) | 0.976 | 0.6748 |

All fits of one draw share the sample, and the non-DR rows reproduce. So the run's DR-TMLE
coverage is the committed `tmle_crossfit` coverage on the same 4,000 draws (0.935 equal, 0.931
unequal) plus the paired difference. Against the threshold 0.91225 (the smallest k with CP 99%
lower bound at least 0.90 is 3,649 of 4,000), that predicts about 1.0 for equal J10 and 0.97 for
unequal J10. Clause 1 at equal J10 moves from 0.91 to 0.9975.

Fix: record the 1,200-draw extension and the paired predictions in `progress.md`. Optionally,
update `FEW_CLUSTER_PILOT` and `MARGINAL_PILOT_CELLS` (`test_clustered_unequal_study.py:282-295`)
before the declaration commit, with a predictive rather than plug-in column. This extends a
pilot on the pilot stream before any study outcome exists. It changes no R, margin, law or seed,
so it is not buying replications. Report all 1,200 draws, not only the extension. The probe
script is below.

### 4. should-fix: S1 measures that t30 is adequate, not what it buys over the normal (declaration changes if adopted)

Evidence: the only clause the quantile moves is the coverage band [0.92, 0.98]. If the fit still
used the normal quantile (committed re-score 0.9325), that clause would pass with probability
0.66 (`_coverage_pass(0.9325, 4000, (0.92, 0.98))`), and the joint rule with probability about
0.65. So the gate cannot show the normal would fail. The AssertionError at
`clustered_unequal_properties.py:217` guarantees that the fits read t30, so the gate cannot pass
on the wrong reference. But the registered rows publish no paired reading of the change. S3 and
S4 move only 0.6% in the quantile and cannot measure it either.

Fix, either one:
- (a) Add a reported diagnostic arm `normal_reference_fold_evaluated_cluster_covariate` on the
  same fits, a `control_row` with `CRITICAL` and the role `DIAGNOSTIC_ROLE`. It costs no fit and
  publishes the paired coverage under both references on the fresh stream, as S2's
  `t_j_minus_2_reference` already does. This changes the declaration: one new cell, its
  description and `PUBLISHED_CELLS`.
- (b) State in the declaration and on the evidence page that the cell establishes calibration
  under $t_{J-V}$. The need for the rule then rests on the exact normal-theory result and the
  pre-declaration re-score.

### 5. should-fix: confirm that no open row moves a DR-TMLE foldwise input before S2 runs (no declaration change)

Evidence: `guide/studies.md` says to run a long regeneration once, last, after every row that
could move its inputs. TRACKER row 50 (Fix-6, DR-TMLE single-nuisance bias, plan rev 2.1, in
implementation) adds foldwise records and support rows D12 and D13. If it ships any change to
the foldwise estimator, S2's DR-TMLE cells go stale again, the way Finding 1 made them stale
before. The plans clone here was not pulled, so check the current TRACKER.

Fix: before queuing S2, get a one-line confirmation from the Fix-6 thread that it changes no
`DRTMLE` estimator or variance code. Otherwise, order S2 after it.

### 6. nit: the 200-cluster S3 controls keep the normal critical value, and the plan expects them to move

Evidence: `learned_rule_compositions_properties.py:176` (row-variance control) and
`calibration_controls(..., critical=base.CRITICAL)` at `:258-268` use 1.959964 for the
`clustered` label. The positive arm now reads t190 from the fit. So plan 5.3's "its three controls
rise by 0.002 to 0.003" is wrong: those rows will not change. The few-cluster label already uses
the fit's own critical value (`:98-101`), and that comment still says `min(J - 2, J - V)`, which
is still the right value, 20.

Fix: correct the plan's expectation. Optionally, before the run, word the `:98` comment as
`J - V`. S3 regenerates, so the edit to the hashed module costs nothing.

### 7. nit: S3 and S4 do not assert the df they now measure

Evidence: neither study checks `reference_df` (grep shows none). My probe reads 190, but a later
change to the learned-rule path could silently return the normal reference.

Fix: add a budget-1 unit check to `test_learned_rule_compositions_design.py` and
`test_learned_rule_stacked_design.py` that the clustered fold-evaluated estimate reads 190. This
changes no hashed module.

### 8. nit: the S1 covariate IID control uses the normal quantile while the positive uses t30

Evidence: `clustered_unequal_properties.py:68` and `:277`. The coverage gain credits about 0.01
to the quantile, which is immaterial at a gain of about 0.44 against a floor of 0.03. Leave it, or
note it in the cell description. No declaration change is needed.

### 9. nit: pre-declare the yardstick for a low SE-ratio red on the S1 covariate positive

Evidence: the expected statistic under perfect calibration is below 1 (Jensen 0.9917, and the
design test's kurtosis ratio above 0.98). A red on the low side has ratio_hat below 0.9588, so its
99% interval tops out below about 0.988 and excludes 1. Under the guide's rule, such a red is
always a defect suspect. That is consistent with the rule, but the diagnosis should be known in
advance.

Fix: add one sentence to the declared reading. The first diagnosis of a low SE-ratio red compares
the interval with the design test's ρ_κ and with the committed 0.981. The route is still the
guide's.

## The equal10 J10 DR-TMLE cell

The question was why the pilot reads 0.9175 when the old run read 0.95275 (mean SE ratio 1.19)
and the plan's diagnostic read the SE at about 1.10 times the SD.

1. **The 1.10 and the pilot's 0.994 are both noisy readings of about 1.02.** `g_diag.py` divided
   by its own 369-draw SD (0.145). The pilot divided by its 400-draw SD (0.157). On 1,200
   shipped-code draws, the DR-TMLE point SD is 0.155, and `tmle_crossfit` on the same draws gives
   0.153. The mean SE agrees across all three sources (about 0.158, 0.156 and 0.1575). An SD from
   about 400 draws has an SE of about 3.5%, so the ratio is about 1.016, not 1.10 or 0.99.
2. **The old 0.953 came from an inflated SE tail.** The old code's mean SE ratio was 1.19, but
   its median was 1.00 and its RMS 2.43. The inflated draws always cover. The old code's
   lowest-SE quintile covered 0.82, against 0.74 now.
3. **Coverage below 0.95 at J = 10 belongs to the law, and every fit shows it.** With binary
   outcomes, a draw with an extreme estimate also gets a small variance. In the lowest-SE quintile,
   the RMS error is 0.19 (against 0.13 to 0.15 in the others) and coverage is 0.74 for DR-TMLE
   and 0.76 for `TMLE`. The t_8 quantile ignores that dependence. The committed reproduced cells
   read 0.935 for `tmle_crossfit`, 0.930 for `tmle_in_sample` and 0.9405 for `tmle_cv_evaluation`
   (t_5). An independence model with the pilot's own SEs would predict 0.95 to 0.96.
4. **Skewed SEs are not the cause.** The DR-TMLE SE has a long right tail (max 7.3 SD) that only
   over-covers. Its bulk is barely more variable than `TMLE`'s: robust log-SE spread 0.235 against
   0.218. Bias is small (+0.06 SD in the pilot, +0.004 coverage in the pairing).
5. **The pilot's 0.9175 was a low block.** The next 800 draws read 0.946. The difference between
   the blocks, 0.029, is 1.8 times its SE.

Reading: finite-sample behaviour of every t_8 interval on this law, with no DR-TMLE defect and no
design fault. The cell meets the 0.90 rule: the predicted pass probability is about 1.0
(0.939 ± 0.0055 against 0.91225).

## Runner brief: commands, flags and wall time

Every run needs the following:
- a clean tree with HEAD equal to its pushed upstream;
- `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and
  `NUMEXPR_NUM_THREADS` set to 1;
- `--jobs` equal to `nproc --all` (16);
- an empty `--output` outside the repository, new for each study;
- one study at a time, with each study's artifacts committed and pushed before the next starts.

A declared run takes no `--cache` and no `--reference-jobs` (refused, finding 2). The scratch and
checkpoints go to the default host scratch (`~/.cache/cleverly/runs/<slug>/<key>/`, or
`%LOCALAPPDATA%\cleverly\runs\...` on Windows) and are kept until the PR merges. To resume after a
stop, run the same command again with a new empty `--output`, and `run.log` records what it
reused. `--fresh` discards the cache.

| order | study | command (repo root) | estimated wall time on 16 cores |
| --- | --- | --- | --- |
| 1 | S1 `clustered-unequal-cvtmle` | `python tests/canonical/clustered_unequal_cvtmle/regenerate.py --output <scratch>/s1 --jobs 16` | 8 to 12 min. The last run took 764 s on 4 cores. The covariate pair rises to 4,000 fits at 0.08 s each, and the informative fold-evaluated pair (2,400 fits) leaves |
| 2 | S3 `learned-rule-compositions` (gated) | `python tests/canonical/learned_rule_compositions/regenerate.py --output <scratch>/s3 --jobs 16` | 12 to 15 min (2,179 s on 4 cores) |
| 3 | S4 `learned-rule-stacked` (gated) | `python tests/canonical/learned_rule_stacked/regenerate.py --output <scratch>/s4 --jobs 16` | 20 to 25 min (3,947 s on 4 cores) |
| 4 | S5 `few-cluster-cross-fitted-ltmle` | after finding 2's fix: `python tests/canonical/few_cluster_crossfit_ltmle/regenerate.py --output <scratch>/s5 --jobs 16`. As the file stands, it is `python -m tests.canonical.few_cluster_crossfit_ltmle.regenerate --jobs 16 --cache <dir>` (README line 16). That writes into the tree, so move the untracked artifacts out before any relaunch | 3 to 6 min (17,000 fits at about 0.07 s, plus summaries) |
| 5 | S2 `clustered-few-cluster-tmle`, Python and R `ltmle` in one run | `python tests/canonical/ltmle_few_cluster/regenerate.py --output <scratch>/s2 --jobs 16` (needs Docker with `cleverly-ltmle-reference:1.3-0`, built from `tests/canonical/ltmle` if missing) | 40 to 50 min. The last run took 2,657 s including R. 24,000 DR-TMLE fits at 0.83 s each are about 21 min of that, and 12,000 cheap cells leave |

Total: about 1.5 to 2 hours of wall time, within the plan's 24.5 CPU-h. Plan 5.5 orders S2's
Python phases before its R phase. Under the declared form they share one invocation, so put S2
last. A red verdict in S3 or S4 (gated) publishes the run and then exits with an error. The
runner commits what the declared run wrote and reports; it does not rerun.

## Probe scripts (scratch, for the row thread to rerun)

The extension and the pairing used this loop. Its arguments are the size law, J, the first and
last replicate, the output file and the fit list. It ran as three processes over r = 400 to 1199
with `drtmle_crossfit,tmle_crossfit`, and over r = 0 to 399 with `tmle_crossfit` for the two J10
size laws.

```python
import sys, warnings
import pandas as pd
warnings.simplefilter("ignore")
from tests.studies import clustered_few_cluster_properties as props
from tests.studies.clustered_few_cluster_tmle import STUDY
from tests.studies.evidence.seeds import stream_seed
sizes, J, lo, hi, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
rows = []
for r in range(lo, hi):
    frame = props.draw(sizes, J, stream_seed(STUDY, "pilot", f"{sizes}/J{J}", r))
    for fit in sys.argv[6].split(","):
        rows.extend(props._cell_rows((sizes, J, r, fit, 400), frame))
pd.DataFrame(rows).to_parquet(out)
```

Each DR-TMLE fit takes about 0.8 s and each `tmle_crossfit` fit about 0.02 s. The first five
pilot replicates reproduced the committed `diag/pilot/equal10_J10.parquet` rows exactly (estimate
and SE difference 0.0).
