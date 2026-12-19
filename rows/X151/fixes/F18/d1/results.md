# D-F18-2 results: k_min = 20

Development selection of `PROPENSITY_CALIBRATION_MIN_TREATED` (plan step 4). It is not gated and
registers nothing.

## Provenance

- **Library:** cleverly-tmle `claude/x151-f18-calibrated-g` at `RUN` = `26f467c0`.
- **Script:** `d1_select.py`, run at `D1_REV` = `b6d96c59`.
- **Reads:**
  - Rule version `1`, fixed before any draw was read. On 2026-12-19 at 23:50Z Eric chose
    "Read each bar with its SE".
  - A reading-only fix at plans `claude/x151-f18-d1-read`. It drops the two `scale_IS` readings
    from the aggregates for every candidate alike, because every fit there is labelled, so they
    have no supported fits.
- **Runs:** two Sonnet runners, both exiting 0 with no relaunches. Shard 0 is on plans
  `claude/x151-f18-d1-out-0` at `b49b1822`; shard 1 is on `claude/x151-f18-d1-out-1` at
  `bb684010`.
  - 37 cells, 600 draws a cell per block.
  - The `dev` block uses seeds `[18, 5, ...]`; the `held` block uses `[18, 6, ...]`.
  - Both runners used scikit-learn 1.10.0.
- **Replay check:** the `raw` variant reproduced main bit for bit on 8 draws (psi, interval and
  status). `psi_gap` is 0 on every draw, so no variant moved the estimate.
- **Output files:**
  - `select.json`: every reading, from the dev block.
  - `d7.json`: D7's rule at k = 20, over both blocks.
  - `forecast.json`: the held-out readings at k = 20.

## Selection (dev block only)

The rule reads 45 bar readings:

- the study's calibration and coverage readings;
- the ATT pool's ATT readings;
- EY1 and the ATE on the five scale cells.

A cell fails coverage only when the one-sided 95% upper bound of its coverage is below 0.940. It
fails SE/SD only when the point estimate plus 1.28 SE is below 0.97. Aggregates read the 35
readings that every candidate reads.

| k | cell failures | pooled coverage | mean SE/SD | unaffected median rise |
| --- | --- | --- | --- | --- |
| 1 | 0 | 0.9574 | 1.027 | 0.029 |
| 5 | 0 | 0.9565 | 1.025 | 0.027 |
| 10 | 0 | 0.9564 | 1.022 | 0.024 |
| 20 | 0 | 0.9560 | 1.020 | 0.018 |

Every candidate passes, and 20 gives the narrowest valid interval, so the rule chooses 20.
Larger k is also more stable:

- The 95th percentile of the largest calibrated weight over the auto ceiling falls from about
  1.75 at k = 5 to about 1.37 at k = 20 on the scale cells.
- Some cells' 5th-percentile treated count is below 20, so 20 is read there as a straddle
  witness only. Those cells are L0.01_noid (q05 9), L0.02_id (17) and ATT30_0.9_noid (19).

F18's own cells, EY1, as coverage / SE/SD:

| cell | raw (today) | known g | k = 5 | k = 20 |
| --- | --- | --- | --- | --- |
| scale_L0.0065_noid | 0.928 / 0.86 | 0.953 / 1.00 | 0.962 / 1.03 | 0.960 / 1.02 |
| scale_L0.0065_id | 0.918 / 0.87 | 0.950 / 1.02 | 0.960 / 1.05 | 0.958 / 1.04 |
| scale_noise30 | 0.916 / 0.86 | 0.946 / 1.00 | 0.968 / 1.02 | 0.970 / 1.02 |
| scale_rigidQ | 0.927 / 0.88 | 0.957 / 0.99 | 0.962 / 1.04 | 0.963 / 1.05 |
| L0.02_noid | 0.948 / 0.89 | 0.958 / 1.00 | 0.969 / 0.99 | 0.972 / 1.01 |

## D7 (k = 20, dev and held)

The rule does not fire. No witness has calibrated coverage below 0.935 together with a paired gap
to the raw replay above 2 SE.

The lowest witness is ATT6_0.9_noid's ATT, at 0.938 against 0.964 raw. It has only 48 jointly
supported fits, and the label changed on 36 fits. It is a filed X151-F15 family.

## Held-out forecast (k = 20)

`forecast.json` holds 137 readings. The lowest well-populated readings sit at 0.93 to 0.95:

- IS_S0.03_3's ATT reads 0.931 over 594 fits.
- ATT30_0.6_noid's EY0 reads 0.932 over 600 fits.

Step 6 files the forecast from these readings.

## Next

Step 5 is F5's 0.2.12 multiplier selection on the calibrated SE. The k rule is re-read at the
final multiplier on these same dev draws.

Before step 6, settle design-review finding M5: which reading the step-6 and step-7 gates use.
