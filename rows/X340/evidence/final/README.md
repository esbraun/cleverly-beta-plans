# Replays with the final rule

All use committed draws and the library code of `6952f661`. `f1fe16cf` changes no decision of the rule.

- `census5.py SLUG DRAWS OUT SECONDS` replays a registered study in process; `census7.py` reads only its support-loss and learned-mechanism cells. `sumfinal.py OUT` counts what the rule newly withholds against the former 5% line. `c1auto2.py` reads cell `c1` of `cumulative-bound-rate` under `"auto"`.
- `replay2.py` replays the 30 designs of `few-cluster-longitudinal-designs` at 12, 20 and 39 clusters, and `rpread.py` reads them.

| study | newly withheld |
| --- | --- |
| `cumulative-bound-rate`, `c1` under `"auto"` | 0 of 400, `LTMLE` and `SDR`, in sample and cross-fitted |
| `eliminated-competing-events`, `point-treatment-survival-crossfit`, `longitudinal-repeated-crossfit` | 0 of 100 a cell of the primary phase, 0 of 20 a replayed property cell |
| `weighted-ltmle-crossfit` | 0 of 20 a cell |
| `full-refit-bootstrap-and-derived-contrasts` | 0 of 20; 55 refits that the former line withheld are shown |
| `learner-assessment-longitudinal` | 1 of 20 in `LC` |
| `parametric-gformula`, the `LTMLE` arm | 2 of 20 in `shared_g1`; `shared_g2` withholds all 20, 13 or 14 of them before |
| `survival-ctmle`, the hazard `LTMLE` arms | 2 to 6 of 15 or 16 in six scenarios |
| `long-horizon-ltmle`, support loss, static | 19 of 20 |
| `long-horizon-categorical-ltmle`, support loss, static | 9 of 20, and 9 before |
| `long-horizon-sdr`, support loss, static | binary 20 of 20; categorical 14 of 20, and 5 before |

No gate reads any of these intervals. The runs of `longitudinal-repeated-crossfit`, `survival-ctmle` and `learner-assessment-longitudinal` were stopped by their time budget before every property cell was read.

**Clustered designs.** 5,353 readings at or above a floor. The ratio alone newly withholds over 5% in 195 of them, the final rule only in readings of `stochastic_mean` on two designs, each read again at 1,000 draws:

| design | fit | clusters | newly withheld | coverage, withheld as a miss |
| --- | --- | --- | --- | --- |
| `k3_l3_censored_end` | in sample | 39 equal / unequal | .222 / .216 | .711 / .726 |
| `k3_l3_none_end` | cross-fitted | 20 / 39 equal / 39 unequal | .081 / .098 / .088 | .880 / .852 / .875 |
| `k3_l3_none_end` | in sample | 20 / 39 equal / 39 unequal | .040 / .061 / .048 | .900 / .877 / .905 |

So their floors of 39, 14 and 10 clusters go to 40 (`_longitudinal_floors.ENTRY_RAISES`).

**Read again at 1,000 draws**, because a reading at or above its recorded floor newly lost more than 1% of 100 draws (`rpread.py`, with the recorded floors): `k3_l3_censored_end` in sample at 39 equal and 39 unequal; `k3_l3_none_end` in sample and cross-fitted at 20 equal, 39 equal and 39 unequal; `k3_l3_none_competing` cross-fitted at 39 unequal. These nine are the whole list. The [check of the repeat](../../independent-review-repeat-check.md) then read the three raised floors at 3,000 draws.
