# X159 scale evidence (conditional effects and the EP learner)

From the X159 audit at cleverly-tmle `main` 4e57880a, harness at plans
`external-review/library-audit-2026-12-06/harness/`, route `b70b0fd6e:rows/X159/probes/routes.py` (`build`; X159 closed, restore with `git show`)
(point design, binary outcome, `ConditionalContrast`, curve + band + heterogeneity test in the
report stage). L0 learners, `n_jobs=1`, warm medians of 3 repeats. "loaded" marks a cell timed
while other processes used half a core or more; every loaded cell passes with room, and the
unloaded reruns read the same.

## R0 (n = 100,000, p = 100, L0)

| cell | wall s | learner s | overhead s | peak GB | above data GB | fits / planned |
| --- | --- | --- | --- | --- | --- | --- |
| projection TMLE, `Linear` on 5 | 14.5 | 1.0 | 13.5 | 1.34 | 0.63 | 30 / 30 exact |
| projection TMLE, `Linear` on 70 | 20.8 | 0.9 | 19.8 | 1.48 | 0.70 | 30 / 30 exact |
| projection TMLE, additive cosines on 10, size 6 | 20.8 | 1.0 | 19.8 | 1.45 | 0.70 | 30 / 30 exact |
| projection TMLE, tensor of two cosines (size 4) | 15.8 | 0.9 | 14.9 | 1.33 | 0.65 | 30 / 30 exact |
| projection TMLE, `interactions` of 30, order 2 (466 terms) | 63.9 | 0.9 | 62.9 | 4.47 | 3.35 | 30 / 30 exact (X159-F5) |
| projection TMLE, `interactions` of 70, order 2 (2,486 terms) | killed | - | - | > 14 | - | memory budget in the first fit (X159-F5) |
| EP, ep-cate schedule (capped at the family's 6), 5 modifiers | 10.1 | 1.0 | 9.0 | 1.31 | 0.66 | 30 / 30 exact |
| EP, schedule, 70 modifiers | 28.7 | 1.0 | 27.7 | 2.37 | 1.70 | 30 / 30 exact |
| EP, size by cross-validation, 5 modifiers | 50.0 | 5.1 | 45.0 | 1.33 | 0.22 | 180 / 180 exact |

Every overhead is under the 2 min line. Every peak is under 3 GB except the two `interactions` cells
([X159-F5](../../external-review/library-audit-2026-12-06/findings/X159-F5.md)). The uncapped schedule at
100k (k = 9) is refused before any learner, naming `Sieve.default(..., max_size=...)`: a correct
refusal, not a finding.

## R1 and R2, projection TMLE (L1 CatBoost, `Linear` on 5, n = 100,000; runner A, plans #1469, `b70b0fd6e:rows/X159/scale/ladder-A/`)

| cell | p | wall s | learner s | overhead s | peak GB | above data, designs | fits / planned |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | 100 | 226.2 | 213.3 | 12.9 | 1.49 | 2.00 | 30 / 30 |
| 4 threads per learner | 100 | 221.6 | 210.2 | 11.8 | 1.47 | 3.03 | 30 / 30 |
| `n_jobs=4` | 100 | 198.8 | 190.4 | 8.3 | 3.54 | 10.84 | 30 / 30 |
| R2 | 300 | 502.8 | 477.3 | 25.5 | 3.54 | 2.78 | 30 / 30 |
| default library | 100 | timed out at 5 h, in the first fit | - | - | 1.59 | - | - |

The same reading as EP: overhead 5 to 6% of learner time, `n_jobs=4` is X150-F8, and the default
library is X138's.

## R1 and R2, EP (L1 CatBoost, n = 100,000; runner B, plans #1467, `b70b0fd6e:rows/X159/scale/ladder-B/`)

| cell | p | wall s | learner s | overhead s | peak GB | above data, designs | fits / planned |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EP, ep-cate schedule, 5 modifiers, R1 | 100 | 195.1 | 186.5 | 8.6 | 1.53 | 3.04 | 30 / 30 |
| same, 4 threads per learner | 100 | 192.6 | 184.4 | 8.0 | 1.51 | 2.99 | 30 / 30 |
| same, `n_jobs=4` | 100 | 163.1 | 159.0 | 4.2 | 3.50 | 10.67 | 30 / 30 |
| same, R2 | 300 | 407.7 | 386.5 | 21.2 | 3.56 | 2.80 | 30 / 30 |
| same, default library | 100 | timed out at 5 h, in the first fit | - | - | 1.63 | - | - |

Overheads are 2 to 5% of learner time. The `n_jobs=4` cell crosses 3 GB at 10.7 designs above
data, which is X150-F8 (`n_jobs=4` holds about 10.5 designs; owner X136), not a new finding. The
default library is recorded and not judged (audit README, "Learners"; X138 owns its cost).

## Ladders (L0)

| route | axis | points | overhead s | fitted exponent | peak above data GB |
| --- | --- | --- | --- | --- | --- |
| projection `Linear` 5 | n | 10k, 30k, 100k, 300k | 0.7, 2.9, 13.4, 42.0 | 1.20 (top three 1.17) | 0.06, 0.15, 0.36, 1.81 |
| EP schedule 5 | n | 10k, 30k, 100k, 300k | 0.7, 2.1, 10.1, 29.9 | 1.14 (top three 1.16) | 0.08, 0.21, 0.60, 1.76 |
| projection `Linear` 5 | p | 20, 100, 300 | 7.7, 14.7, 30.6 | 0.50 | 0.07, 0.34, 0.81 |
| EP schedule 5 | p | 20, 100, 300 | 2.8, 9.6, 27.1 | 0.83 | 0.14, 0.60, 1.71 |

Growth with n is under 1.3 and with p under 1.5. Peak above the data stays within 1 to 3 copies of
the design. The linear extrapolation of peak above data from the last two n points reads 6.9 GB
(projection) and 5.8 GB (EP) at n = 1M, p = 100, under the 8 GB line; the projection's 100k to
300k step is the steeper one (0.36 to 1.81 GB, though the fit's own increment over the build
peak grows 0.37 to 0.97 GB, close to linear), so it is the chokepoint to watch if X141 measures
1M directly.

## CatBoost cells

R1, R2, threads and default ran by runner brief `b70b0fd6e:rows/X159/brief-scale-L1.md`; both ladders
are read and summarized in the two R1/R2 tables above (X159 coverage C6 complete). The default
library's 5 h timeout is X138's; the `n_jobs=4` memory step is X150-F8; X159-F5 (interaction
sieve at R0) is X141's.
