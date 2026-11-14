# X54 PR E, S-h `few-cluster-adaptive-learners`: post-pilot redeclaration

Branch `claude/x54-part-e`, pilot commit `3909d6c5` (400 draws per cell, 38 fits, 25,600 rows,
no fit raised, 26.9 CPU-h on the shared 4-core cloud machine). Redeclaration commit `58084fdc`.
Every number below is recomputed by `tests/unit/test_few_cluster_adaptive_design.py` from the
committed `pilot.csv.gz`.

## Readings

| row | coverage (99% CP) | variance ratio (99%) | paired diff to GLM arm (exact 99%) | predictive pass at 4,000 | plug-in |
| --- | --- | --- | --- | --- | --- |
| stacked L1 j10 | 0.922 (0.882, 0.953) | 1.016 (0.84, 1.23) | +0.003 (-0.018, 0.021) | **0.171** | 0.022 |
| stacked L1 j20 | 0.948 | 0.998 | +0.005 | 0.756 | 1.000 |
| stacked L1 j40 | 0.948 | 1.062 | +0.003 | 0.870 | 1.000 |
| stacked L2 j10 | 0.920 (0.879, 0.951) | 1.005 (0.82, 1.23) | -0.008 (-0.021, 0.013) | **0.123** | 0.005 |
| stacked L2 j20 | 0.958 | 1.132 | +0.005 | 0.974 | 1.000 |
| stacked L2 j40 | 0.930 (0.891, 0.959) | 0.933 (0.77, 1.13) | +0.013 (-0.011, 0.026) | **0.239** | 0.313 |
| LTMLE crossfit L3 j20 | 0.950 | 1.126 | +0.003 | 0.924 | 1.000 |

- Paired GLM stacked arms on the same draws: j10 0.920 (L1), 0.928 (L2); L2 j40 0.918 with
  variance ratio 0.90. The committed exact-propensity GLM (`clustered-few-cluster-tmle`,
  `tmle_crossfit__equal10__j10`) reads 0.935 at 4,000 draws.
- In sample (reported): variance ratio 0.68 to 0.88, coverage 0.888 to 0.918, 1.5 to 3.3 points
  below the in-sample GLM arm at every count.
- Stacked control power (exact 99% upper end below 0.90 at 4,000): 0.999, 1.000, 1.000 (L1);
  0.999, 0.989, 1.000 (L2). Coverage 0.81 to 0.85, variance ratio 0.45 to 0.53. Every count has
  power, so no count keeps the stacked caveat for want of a control.
- IID controls: predictive pass 1.000 everywhere.
- Predictive figures now use the exact Jeffreys beta-binomial instead of 400 posterior draws
  (the Monte Carlo version moved the primary figure across 0.95: 0.949 against exact 0.956).

## Diagnosis of stacked departures

None confirmed against the paired GLM arms. Every stacked variance-ratio interval holds 1 and
every paired coverage-difference interval holds 0. The 20-draw hints (L1 j20 VR 0.52, L2 j10
0.54) read 1.00 and 1.01. The j10 deficit (0.92) is shared with the GLM arm on the same draws,
so it belongs to the few-cluster interval, and the 0.92 shown-coverage floor is what sees it.
L2 j40 is low for every arm on the same draws (default 0.930, GLM stacked 0.918, GLM in sample
0.920) while L2 j20 reads 0.95+, so it may be the draw set; it is not a library departure.

## Decisions

1. **Predicted reds** (predictive < 0.50; the plug-in < 0.90 rule names the same three):
   `tmle_stacked__equal10__j10`, `tmle_stacked__nonlinear10__j10`,
   `tmle_stacked__nonlinear10__j40` (`t_reference`). Owner: new roadmap row
   `X54-adaptive-learners` (`PREDICTED_RED_OWNERS`; the design test checks it is in
   `owner_ids()`). Two no-defect readings, decided by the paired all-draw coverage difference to
   the GLM arm (exact 99% lower end against -0.02): `few-cluster or law deficit shared with the
   parametric baseline` and `default-library limit`.
   - j10 reds: the `T11.stacked` shortfall below 20 under either reading (plan 5.8 rows 2 and 3).
   - j40 red: defect suspect first. With no code defect: library reading takes the M3 endpoint
     (`T10.unweighted`, `below=None`); shared reading adds **no** shortfall, the stacked caveat
     stays at that law, the evidence page states both arms and the paired difference.
2. **No 4,800 raise.** At target every clause of every positive passes with probability at least
   0.9993 at 4,000 on the pilot's spreads.
3. **No m3 interim.** The j10 cells still pass with probability 0.12 to 0.17, their reading rests
   on the paired GLM difference (99% half-width about 0.007 at 4,000), the harness has no
   interim rule, and the saving is at most about 40 of their 53 CPU-h.
4. **In-sample cells keep 4,000 draws** (reported only): they share draws with the stacked and
   GLM fits, so their bias over SD and paired GLM difference compare with the stacked rows' at
   equal precision (Remark 3's comparison). Halving them would save about 19 CPU-h.
5. **Primary 1,200** by the arm-pooled predictive rule (smallest multiple of 400, at least
   1,000, family-wise at least 0.95): 0.956 (coverage floor 0.959, SE-ratio band 0.999, bias
   0.997); 0.933 at 1,000.
6. **Failure bound 0.01 per side** (record and property accounting; was 0.05). Policy stays
   `reporting`, declared before the run. Seeds unchanged (20264581, 20264582; pilot 20264583),
   no new seed.

## Declared draws and CPU

R = 4,000 for every property cell (stacked, in sample, L3, controls, GLM), primary 1,200.
Projected at pilot CPU times: stacked 186, in sample 39, L3 40, controls and GLM 5, primary 9,
bootstraps under 1, so **about 279 CPU-h** (plan declared 270). About 17.5 h on the local
16-core queue. Per-fit times are within 1.5 times the plan's (stacked 24.0 to 34.4 s against
17.8 to 23.3; LTMLE 36.2 against 26), so the runner rule does not fire; the queue's smoke
re-measures against the pilot figures.

## For design-review confirmation

- The budget line: 279 against the declared 270 CPU-h (+3%), all in the stacked cells.
- The shared-deficit endpoint for a stacked red at 40 (no shortfall, caveat stays) changes the
  M3 endpoint, which put every no-defect red at 40 on `T10.unweighted`.
- The j10 shortfall labels the default library experimental at 10 to 19 clusters while the
  pilot shows the GLM arm reading the same coverage. That is the plan's B3 asymmetry: the
  parametric evidence was accepted on G1 alone. The shortfall sentence and evidence page should
  say the deficit is shared rather than that the learners fail.
- L2 j40 has plug-in 0.313, below the guide's 0.90 extension trigger, and no confirmed departure.
  I did not extend its pilot: the paired GLM arms read the same deficit, so a stacked-specific
  defect is not indicated, and the declared run reads the cell at 4,000. Confirm, or ask for
  800 more draws of that cell (about 9 CPU-h).
- Not run here: `nox -s docs` (the roadmap gained one owner-table row with code spans only).
