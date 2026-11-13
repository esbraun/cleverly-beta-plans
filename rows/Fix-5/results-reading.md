# Fix-5 results reading (run at cleverly-tmle adc8bb0c, 2026-11-13)

Declared run of `mtp-policy-variance` (declaration a1c62db0), local queue item 58, 6 h 40 m on
16 jobs, exit 0. Every gate passes: 94/94 `properties.csv` rows, 22/22 `performance-tests.csv`
rows, 14/14 `coverage-controls.csv` rows.

## Option rows (policy-weighted variance), gated

| cells | SE ratio (99%) | coverage | reading |
| --- | --- | --- | --- |
| `pricing_{ltmle,sdr}_tau5` option, ey and ate (n 5,000, R 6,000) | 1.113-1.145, lo 1.086-1.120 | 0.980-0.983 | conservative; q1 coverage 0.953-0.958 (nominal clause passes) |
| `pricing_{ltmle,sdr}_tau2` option | 0.992-1.019 | 0.945-0.954 | calibrated |
| `p4_*` option | 1.047-1.054 | 0.965-0.968 | conservative, q1 about 0.958 |
| `boundaries_*_p4` option | 1.06-1.08 | | conservative |
| performance rows `*_tail_policy` (twins, option; reported, not gated) | 1.02-1.07 | 0.957-0.965 | pass |

Default Wald at the same cells (controls, red records): `tau5` coverage 0.911-0.929, q1 coverage
0.69-0.76.

## Twins (default Wald at n >= 2 n_kappa), gated

All pass: `p4_{ltmle,sdr}_tail` (104,400) SE 0.972-1.013, cov 0.945-0.953; `atom_*_tail` (6,400)
0.991-1.009, 0.947-0.951; `pricing_*_tau3_tail` (5,600) 0.983-1.029, 0.945-0.955;
`pricing_*_tau5_tail` (72,800 / 73,600) 0.975-0.982, 0.929-0.945. Coverage-floor controls all
fail as designed (0.78-0.82). The `pricing_ltmle_tau5_tail` ate twin passes the floor but covers
0.929 (0.912, 0.944), wholly below 0.95; under the declared reading no page calls it nominal or
narrates the shortfall without a 3,000-draw confirmation. Labels are unaffected (tau5 Wald stays
experimental).

Calibration twins (gated, all pass): `p4_twin`, `p4_sdr_twin`, `p5_twin`, `p5_sdr_twin`,
`up_oracle_tau5_twin` (table in post-run-review.md). M2: all four `boundaries_*_p4` Wald rows
read "rms: contains 1" (the committed shortfall reads as chance). G24 note: `p4_sdr__wald` at
n 4,000 reads 0.936, SE 0.920 (0.891, 0.950).

The 400-draw `tail_option` rows carry no clause reading and get none.

## Regime contrast (twin minus n = 5,000 Wald control, 99% Newcombe)

| twin | estimand | difference | interval | reading |
| --- | --- | --- | --- | --- |
| ltmle tau5 | ey price_down | +0.029 | (0.010, 0.045) | gain in regime |
| ltmle tau5 | ate | +0.010 | (-0.009, 0.027) | no change detected |
| sdr tau5 | ey | +0.016 | (-0.001, 0.032) | no change detected |
| sdr tau5 | ate | +0.016 | (-0.001, 0.031) | no change detected |

## Reporting cells

- `sdr_default_pseudo` (SuperLearner pseudo, n 4,000, R 1,200): Wald SE 0.948 (0.905, 0.996),
  coverage 0.944 (0.925, 0.960), q1 0.930. **Follow-up trigger not fired** (coverage upper
  0.960 >= 0.95; SE interval not wholly below 0.93). Its SE interval (0.905, 0.996) excludes 1;
  the SDR caveat quotes it. No new Fix row. Option: 1.056, 0.969.
- `up_learned_classifier_tau5_twin` Wald: 0.978, 0.941.
- Learned `tau5` option: coverage 0.97-0.98, SE ratio 1.063-1.098, "departs from the declared
  reading" only because it is below the declared 1.10 (reporting only). Amendment 3.1.2's note
  text ("about 1.4, above the 1.25 cap") is false under d5; the note quotes the measured reading.

## Consequences under plan 7.3

- `mtp-pricing-calibration` closes (Eric 2026-11-12: by the option's gated five-node cells).
- `X40-sdr-heavy-ratios`: conditions (a) and (b) hold; (c) needs Eric's acceptance.
- `wald_policy` licensed on G39 tau5 (conservative limit), G39 tau2 (calibrated), G10.continuous
  and G24.mtp.in_sample (conservative); G39 tau3 stays experimental (screen only).
- No twin is red, so no new `SHORTFALLS` entries; tau3 price_down rows gain the gated-n note.
- The `SparseInfluenceWarning` "available" text lands (4.4).
