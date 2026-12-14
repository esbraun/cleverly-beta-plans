# X168 scale: L0 ladders (cheap learner)

Harness tables (`python -m harness table <dir>`), X145 harness on plans main, cleverly-tmle `7fec4e78`, 4 cloud cores, 16 GB, no other load. Route `../probes/survival_route.py`: `TimeToEvent`, 20 intervals, binary treatment, `RegimeContrast` at grid times 5, 10, 15, 20, cross-fitted (the library default). Data family `discrete_survival` with `categorical="codes"`, one cause. Warm medians of 3 fits.

## Iterated mean (the default model)

| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-R0 | completed | 100000 | 100 | L0 | 187.0 | 15.4 | 171.6 | 1.44 | 12.98 | 1200 | 1200 |
| build-n10000 | completed | 10000 | 100 | L0 | 10.7 | 2.1 | 8.6 | 0.41 | 16.15 | 1200 | 1200 |
| build-n100000 | completed | 100000 | 100 | L0 | 174.7 | 13.5 | 161.2 | 1.44 | 13.03 | 1200 | 1200 |
| build-n30000 | completed | 30000 | 100 | L0 | 38.8 | 4.9 | 33.9 | 0.63 | 13.85 | 1200 | 1200 |
| build-n300000 | completed | 300000 | 100 | L0 | 523.4 | 38.6 | 484.8 | 3.38 | 11.16 | 1200 | 1200 |
| build-p100 | completed | 100000 | 100 | L0 | 149.8 | 12.8 | 137.0 | 1.28 | 10.90 | 1200 | 1200 |
| build-p20 | completed | 100000 | 20 | L0 | 49.2 | 11.9 | 37.4 | 0.98 | 39.27 | 1200 | 1200 |
| build-p300 | completed | 100000 | 300 | L0 | 435.1 | 13.3 | 421.8 | 2.38 | 7.40 | 1200 | 1200 |

## Hazard, one-step targeting

| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-R0 | completed | 100000 | 100 | L0 | 178.6 | 8.7 | 169.9 | 1.59 | 14.53 | 400 | 400 |
| build-n10000 | completed | 10000 | 100 | L0 | 14.0 | 1.3 | 12.7 | 0.40 | 16.59 | 400 | 400 |
| build-n100000 | completed | 100000 | 100 | L0 | 177.0 | 8.5 | 168.5 | 1.58 | 14.18 | 400 | 400 |
| build-n30000 | completed | 30000 | 100 | L0 | 51.6 | 3.2 | 48.4 | 0.66 | 14.68 | 400 | 400 |
| build-n300000 | completed | 300000 | 100 | L0 | 601.3 | 24.3 | 577.9 | 4.20 | 14.24 | 400 | 400 |
| build-p100 | completed | 100000 | 100 | L0 | 185.5 | 8.7 | 176.0 | 1.59 | 14.56 | 400 | 400 |
| build-p20 | completed | 100000 | 20 | L0 | 135.3 | 7.9 | 127.4 | 1.49 | 70.32 | 400 | 400 |
| build-p300 | completed | 100000 | 300 | L0 | 286.8 | 9.2 | 277.6 | 2.61 | 8.21 | 400 | 400 |

## Pooled hazards (`hazard_pooling="pooled"`), R0

| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iterated mean, R0 | completed | 100000 | 100 | L0 | 168.7 | 13.5 | 155.2 | 7.08 | 88.06 | 1020 | 1020 |
| hazard one step, R0 | completed | 100000 | 100 | L0 | 230.0 | 9.7 | 220.8 | 9.80 | 122.03 | 30 | 30 |

## Memory guard prediction at R0

Read from the refusal at `max_memory_bytes=1` (status `memory_guarded`): iterated mean 1,497,595,473 bytes and hazard one step 3,267,442,472 bytes, identical with and without pooling ([X168-F6](../../../external-review/library-audit-2026-12-06/findings/X168-F6.md)).

## Exponents of overhead (`harness exponent`)

| route | n slope (local) | p slope (local) |
| --- | --- | --- |
| iterated mean | 1.20 (1.25, 1.29, 1.00) | 0.89 (0.81, 1.02) |
| hazard one step | 1.12 (1.22, 1.04, 1.12) | 0.29 (0.20, 0.42) |

## Guard witness inside the calibrated range: 8 intervals, R0, hazard one step

Node-wise, then pooled. Guard prediction 1,582,736,160 bytes for both (no extrapolation note).

| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| node-wise, R0 | completed | 100000 | 100 | L0 | 57.5 | 4.9 | 52.6 | 1.07 | 8.45 | 160 | 160 |
| pooled, R0 | completed | 100000 | 100 | L0 | 57.1 | 5.0 | 52.0 | 4.30 | 51.34 | 30 | 30 |

## SurvivalDRTMLE (`{"model": "drtmle"}`), 2026-12-07, cleverly-tmle main bcaa3232

| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-n10000 | completed | 10000 | 100 | L0 | 32.0 | 1.9 | 30.1 | 0.42 | 24.05 | 400 | 400 |
| build-n30000 | completed | 30000 | 100 | L0 | 73.3 | 3.9 | 69.1 | 0.77 | 20.77 | 400 | 400 |
| build-n100000 | completed | 100000 | 100 | L0 | 325.9 | 9.9 | 316.6 | 2.00 | 20.40 | 400 | 400 |
| build-n300000 | completed | 300000 | 100 | L0 | 824.4 | 28.2 | 796.4 | 5.36 | 19.51 | 400 | 400 |
| build-p20 | completed | 100000 | 20 | L0 | 187.1 | 9.7 | 177.4 | 1.91 | 99.18 | 400 | 400 |
| build-p100 | completed | 100000 | 100 | L0 | 324.6 | 10.0 | 314.5 | 2.05 | 20.99 | 400 | 400 |
| build-p300 | completed | 100000 | 300 | L0 | 421.3 | 11.0 | 410.1 | 2.60 | 8.27 | 400 | 400 |

Exponents: overhead n 0.99 (local 0.76, 1.26, 0.84), p 0.31; peak above data n 0.95, p 0.06.
A separate R0 cell read 317.6 s wall, 308.0 s overhead and 2.04 GB. Phase split at 30k:
`probes/p22_drift_memory.py`. Finding: X168-F7.
