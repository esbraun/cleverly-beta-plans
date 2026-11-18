# Fix-18 progress

- 2026-11-18: opened from Fix-9's pilot reading (`rows/Fix-9/probes/pilot-read/scale_se.py`, `reread_summary.txt`, `reread/scale_density_on_calibration_{LTMLE,SDR}.jsonl`).
  - Finding: on Fix-9's longitudinal MTP law, the `scale at 2` estimands under the classifier ratio route read an SE ratio of about 0.91 (LTMLE and SDR, 400 pilot draws each). About half is the draw set: the oracle density route on the same seeds reads 0.95 to 0.96. Relative to the density route on the same draws, the classifier's SE is 0.94 to 0.97 on the scale estimands and 1.02 to 1.03 on the shift ("up") estimand. The registered longitudinal-mtp artifact (density route, main) reads 0.97 to 1.04.
  - Not introduced by Fix-9 and not caused by the policy step columns; without steps the scale ATE bias/SD rises from about 0.14 to 0.26 and the relative SE ratio drops to 0.87.
  - Next: a paired 400-draw run, classifier against density route on the same draws, both LTMLE and SDR, on fresh seeds; then locate the variance shortfall (IC of the classifier ratio for a scale policy, missing ratio-estimation term, or finite-sample).
