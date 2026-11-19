# X106 J2d acceptance: the longitudinal memory guard

Outcome: every acceptance item passes. Two registered studies, `longitudinal_mtp` and
`longitudinal_sdr`, are predicted above the local per-worker share. Under the plan that stops
the PR for a decision. Eric chose a bins calibration (rev 11c), and that is done. The two studies
are now inside the calibrated range, and their prediction is still 2.2 GiB. The local `--jobs`
question for them goes back to Eric with this packet.

- Baseline: main `8e339be`.
- Candidate: `claude/x106-part-j2d` at `98082ffa5`, which is rev 11b plus rev 11c.
- Plan: `comparison-plan.md`, sections "Rev 11", "Rev 11b" and "Rev 11c" with its three
  amendments.
- Reviews:
  - design: `design-review-j2d-rev11.md`, READY WITH CHANGES;
  - design: `design-review-j2d-rev11c.md`, READY WITH CHANGES, all findings applied in the third
    amendment;
  - implementation: `review-j2d.md`, READY on the second pass.
- Machine: cloud class, 4 cores, 15 GiB, threads at 1.
- Evidence: `evidence/2026-11-20-j2d-accept/` and `evidence/2026-11-19-j2d/rev9/`.

| item | measure | result | limit | verdict |
| --- | --- | --- | --- | --- |
| bitwise | 48 configurations of the J2 harness, base `8e339be` against the candidate (`bitcompare-final.out`; first run on `ac50f857e`, `bitcompare.out`) | 48 of 48 equal; the 2 refusals unchanged | all equal | pass |
| cost | `check_fit` at 100k, median of 5, 8 families (`cost-final.out`) | worst median 0.254 ms; the first call reaches at most 1.19 ms | median ≤ 1 ms | pass |
| registered cells | every registered study whose fits reach `LTMLE`, `SDR` or `IPSI`, with the hook recording each guarded fit (`cells.jsonl`, `cells-final.jsonl`) | 30 studies, 237 fits, 0 refusals | none refuses | pass |
| per-worker share | each study's largest prediction against 4 GiB (cloud, 16 GiB over 4) and 1.5 GiB (local, 24 GiB over 16) | all within 4 GiB; two studies above 1.5 GiB (2.2 GiB) | above the share stops for a decision | decision taken (rev 11c); `--jobs` asked |
| rev 11c fitted cells | continuous families after the refit (`rev9/fit.out`) | 1.35 to 2.19 | ≥ 1.35 and ≤ k 3.5 | pass |
| rev 11c held out | `bins_check` cells: T 8 and F 10 at B 320, n 2,000; B 20 at n 5,000 | 1.38 to 2.08 | ≥ 1.32 | pass |
| floor check | `extbox.py`: checked cells inside a fitted range or box below 1.32 | none | none | pass |
| RSS at B 320 | RSS rise over the traced peak, n 2,000 (`rss11c.jsonl`) | 1.00 | ≤ 1.32 | pass |
| cold workers at high B | B 160 and 320, n 2,000, j 1, 2 and 4 (`coldterm.out`) | 1.48 to 1.94 | ≥ 1 | pass |
| fast tests | `test_longitudinal_memory_guard.py`, the H17 tests, prose | 88, 36 and 25 passed | all pass | pass |

## Registered cells

`cells.sh`, `cells2.sh` and `cells3.sh` ran each study's `regenerate` on the candidate with
`--primary-only --skip-properties --allow-failures`. Studies with a reference prefix ran at 100
replicates. For the long-horizon studies the hook skipped repeats of a recorded fit shape
(`J2D_CELLS_MAX=2`). The hook (`hook/sitecustomize.py`) records each fit's counts and prediction,
then runs the real guard. Some exit codes are non-zero. Each comes from the harness after the
fits, for example a coverage gate on two replicates or a missing parity file. None is a guard
refusal; every `log` was searched. `cells-final.jsonl` holds the two continuous studies, re-run
on `98082ffa5`. The table gives each study's largest prediction.

| study | fits | family | n | T | plans | folds | MiB | in range |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `categorical_ltmle` | 2 | ltmle | 2,000 | 2 | 5 | 1 | 4.4 | no |
| `categorical_ltmle_crossfit` | 2 | ltmle | 2,000 | 2 | 5 | 5 | 4.9 | no |
| `few_cluster_crossfit_ltmle` | 2 | ltmle | 800 | 2 | 3 | 5 | 1.5 | no |
| `ipsi_repeated` | 4 | ipsi | 8,000 | 3 | 3 | 5 | 47.9 | no |
| `known_node_mechanisms` | 4 | ltmle | 2,000 | 2 | 2 | 1 | 2.1 | no |
| `lmtp_clustered_ltmle` | 2 | ltmle | 4,000 | 2 | 3 | 5 | 5.9 | no |
| `lmtp_ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 5 | 3.2 | no |
| `lmtp_ltmle_competing` | 2 | ltmle | 4,000 | 2 | 3 | 1 | 12.1 | no |
| `lmtp_ltmle_competing_crossfit` | 2 | ltmle | 4,000 | 2 | 3 | 5 | 12.6 | no |
| `lmtp_ltmle_msm` | 2 | ltmle | 2,500 | 2 | 4 | 5 | 5.2 | no |
| `lmtp_ltmle_survival` | 2 | ltmle | 2,000 | 2 | 3 | 5 | 4.3 | no |
| `long_horizon_categorical_ltmle` | 47 | ltmle | 128,000 | 4 | 5 | 1 | 812.5 | no |
| `long_horizon_ltmle` | 24 | ltmle | 76,000 | 5 | 6 | 1 | 592.8 | no |
| `long_horizon_sdr` | 48 | sdr | 116,000 | 5 | 4 | 1 | 1,244.9 | no |
| `longitudinal_incremental_dropout` | 8 | ipsi | 80,000 | 3 | 3 | 5 | 462.2 | no |
| `longitudinal_mtp` | 8 | ltmle_continuous | 2,000 | 2 | 4 | 5 | 2,220.7 | yes |
| `longitudinal_repeated_crossfit` | 10 | sdr | 8,000 | 2 | 3 | 5 | 59.2 | no |
| `longitudinal_sdr` | 10 | sdr_continuous | 2,000 | 2 | 4 | 1 | 2,207.6 | yes |
| `ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 1 | 2.9 | no |
| `ltmle_msm` | 2 | ltmle | 2,500 | 2 | 4 | 1 | 4.8 | no |
| `ltmle_repeated` | 2 | ltmle | 3,000 | 3 | 3 | 1 | 8.9 | no |
| `ltmle_survival` | 2 | ltmle | 2,000 | 2 | 3 | 1 | 4.0 | no |
| `npcausal_longitudinal_incremental` | 4 | ipsi | 96,000 | 3 | 3 | 5 | 388.2 | yes |
| `option_ratio_trim` | 2 | ltmle | 2,000 | 2 | 1 | 1 | 1.5 | no |
| `refuter_calibration_longitudinal` | 4 | sdr | 1,000 | 2 | 2 | 5 | 3.1 | no |
| `sdr_repeated` | 4 | sdr | 12,000 | 3 | 3 | 5 | 64.4 | no |
| `stochastic_categorical_ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 1 | 3.1 | no |
| `survival_ctmle` | 28 | hazard_one_node | 2,000 | 2 | 2 | 1 | 3.6 | no |
| `weighted_lmtp_ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 5 | 3.2 | no |
| `weighted_ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 1 | 2.9 | no |
Most studies are outside the calibrated range only because n is below 5,000, the fitted floor of
every family except the two continuous ones. Outside the range the prediction still applies; the
refusal and the preview add one clause saying so.

## The two studies above the local share

Both studies fit continuous treatments with the study's oracle density bins: 320 at n 2,000
(`ceil(320 (n / 2000)^(2/3))`). The traced peak is 1.6 GiB per fit on both main and the
candidate (`bins.out`). Its source is a single transient of about 8 · n · B² bytes in the
density step. The guard predicts 2.2 GiB, which is 1.38 times that peak. A local run of either
study at 16 workers already needs more than 1.5 GiB per worker. With the guard, a fit that
starts while less than 2.2 GiB is free is refused rather than run. The fix that lowers the figure
would be in the density step, outside J2d.

## Rev 11c

Rev 11c measured 238 new continuous cells:

- `bins`: n 2,000 and 5,000, B 40 to 320, with T, R, F and width 4 to 9;
- `bins_low`: n 2,000, B 5 and 20, T up to 8, F up to 10;
- `bins_check`: six held-out cells.

It refit only `ltmle_continuous` and `sdr_continuous`. The other seven families' constants are
byte-identical to rev 11b, and every rev 11b extension box is unchanged.

The first refit, with the rev 9 objective (sum of predictions), read 3.99 on a 3.8 MiB cell,
above k (`fit11c-sum.out`). The second amendment switched the two families to minimise the sum of
prediction over peak. That objective was chosen after the data. The design review accepted it
because the guarantee on fitted cells comes from the constraint and MARGIN, not from the
objective. The packet records what the switch cost: the acceptance cell at B 20 read 1.39 under
the sum objective and 1.26 under the relative one, before `bins_low` fitted that corner.

The continuous families' fitted bounds are now n 2,000 to 100,000, width 4 to 17 and B 5 to
320, and both registered studies are in range. The rev 11b constants under-covered one interior
cell, `sdr_mtp` F 5 B 40 at 1.20. It now reads 1.46, and a fast test fails on the old constants.
The reviewer's leave-one-shape-out refit found interior shapes in other families reading 1.19 to
1.29, never below 1. The technical reference records this as a limitation of the box predicate.

The default-library cells (`gap`) of the continuous families read 0.94 (`ltmle_continuous`) and
0.97 (`sdr_continuous`). The documented default-library range stays 0.94 to 1.40.

## Not done

- `nox -s docs` was not run in the cloud. The `docs` CI job builds with `-W` on the PR.
- The default-library nuisance fit at 20k and 100k stays as rev 10 recorded it. No rerun.
