# X4 progress (cloud session mn6xf7)

Work branch: `claude/project-thread-mn6xf7` in both repos. Plan: `X4-plan.md` rev 2 (Section 6 binding).

## Done

| step | result | evidence |
| --- | --- | --- |
| SDR engine | `cleverly.longitudinal.SDR`, training-fold recursion (`SDR_TRAINING_FOLD_RECURSION`) | `src/cleverly/longitudinal/` |
| mutation controls | M1 to M12 all caught | `tests/unit/test_sdr_*.py` |
| T10 | every LTMLE study row replays bit-identical to main | replay run in this session |
| linear-remainder screen | not exposed | `PLAN-SCREEN-LINEAR-REMAINDER.md` |
| primary scenarios, lmtp adapter, gates G1 and G2 | pushed at cleverly-tmle 994edb1 | `tests/canonical/longitudinal_sdr/` |
| SDR family law | quarter-grid search; control limits 4.535 and 4.578 at n = 2,000 (floor 3) | `tests/discrete_law_longitudinal_sdr.py` |
| property families and design test | pushed at cleverly-tmle 8b9ba86 | `tests/studies/longitudinal_sdr_properties.py`, `tests/unit/test_longitudinal_sdr_design.py` |
| implementation review (Opus high) | remediated at cleverly-tmle 1c8eede: per-row binding counts over held-out rows, a fold classifier-ratio witness, SDR on declared SMART factors, the missing descriptions and study modules, a red-cell route test | `tests/unit/test_sdr_construction.py`, `tests/unit/test_sdr_known_mechanisms.py`, `tests/unit/test_longitudinal_sdr_design.py` |
| merge of main | 68843fe; pinned root API set fixed at a397901 | PR #284; CI fails only on the missing `longitudinal-sdr` artifacts |
| failure probe, streams 0 to 1,999 | zero failures in every declared fit set (unchanged sets on a snapshot; `msm_logit`, `selection_weighted` and both clustered sets on their new streams) | `FAILURE_PROBE` in the design test |

## Engine defect found by the design probe

A five-fold SDR fit on the continuous-dose law read an empirical root-n spread of 1.42 against
a bound of 0.39. Cause: each fold mechanism (`fit_rows=`) binned its density on its training rows,
while the out-of-fold fit bins on every row at risk. The fold numerators then disagreed with the
out-of-fold model at the held-out rows (correlation about 0.5). Fix: the fold fit reads the
out-of-fold bin edges (`sequential.py`, `_continuous_node_ratios`). Witness:
`test_a_fold_density_is_the_out_of_fold_density_at_its_held_out_rows` fails without the fix.
Re-probe: spread 0.416, SE ratio 0.957, coverage 0.925 (120 draws).

## Deviations from the plan text (declared before any run)

| item | plan | declared | reason |
| --- | --- | --- | --- |
| MSM calibration label | identity and logit designs (3.5) | both, `msm_identity` and `msm_logit` (review remediation) | the failure probe found no logit refusal in 2,000 draws |
| weighted calibration | separate family, 1,000 | own family `weighted_calibration`, 4,000 at n = 2,000, derived shrunken and noise controls | the generic per-row band test applies the efficiency band to every `interval_calibration` label; the weighted bound is not exact |
| survival, competing, policy, MTP calibration | separate families, 1,000 each | labels of `interval_calibration`, 4,000 each at n = 2,000 | one harness rule with exact-bound efficiency columns; 4,000 resolves the SE-ratio band of (0.93, 1.07) |
| MTP calibration | one fold | five folds | the study claims the cross-fitted fit; the probe above found the defect there |
| clustered labels | inside `interval_calibration` | own family `clustered_calibration`, positive cell `known_ratio` | GLM outcome regressions are not the law's, so "correctly_specified" would be false; no efficiency claim |

## Design probe (streams 100,000 and above, disjoint from the declared streams)

| cell | draws | SE ratio | coverage |
| --- | ---: | ---: | ---: |
| static | 2,000 | 0.989 | 0.944 |
| dynamic | 2,000 | 1.022 | 0.949 |
| survival_h2 | 400 | 1.011 | 0.963 |
| competing_h2 | 400 | 1.023 | 0.965 |
| policy_mix | 400 | 0.987 | 0.950 |
| mtp_up | 120 | 0.957 | 0.925 |
| msm_identity | 400 | 1.014 | 0.950 |
| msm_logit | 400 | 1.049 | 0.960 |
| selection_weighted | 1,500 | 0.964 | 0.933 |
| clusters_200 | 400 | 1.016 | 0.950 |
| clusters_20 | 400 | 1.043 | 0.958 |

Overfitting (400 draws): cross-fit SE ratio 1.019, coverage 0.95; in-sample 0.366, 0.488;
stitched 1.001. Band pointwise joint control p0 0.685. Power 0.9698. Budget about 9.5 CPU-h.

## Open

- Study queue item 6 done (9da84016, PR #292). 180/180 gates, 60/60 truth, 30/30 paired, 54/56 cells.
- Red: `both_correct__n_2000` (coverage 0.911; LTMLE 0.903 on the same fresh draws; n = 8,000 covers
  0.950) under the new owner `X4-finite-sample`; the six-regimen band (0.925; oracle 0.931 at
  c* 2.693) under `band-finite-sample`.
- Evidence page, grid, index and evidence rows merged in cleverly-tmle PR #293 (dc2061de), which
  superseded #292. X4 is done.
