# X353 section 5a: check of the independent review

Checked 2026-12-30 by running the reviewer's scripts (`rare`, `inherit`, `alias`, `pilot`) and new ones. All of their outputs come out again, up to the last digits. The [review](independent-review-5a.md) is right in every finding. Rev 9 of [section 5a](plan.md) answered it, and rev 10 narrows the answer to the entries that the change can reach.

| finding | verdict | answer |
| --- | --- | --- |
| 1. Other registered gates read the wider standard error too | confirmed as a gap | each registered study with such fits was run on its own first draws: [below](#which-studies-the-change-reaches) |
| 2. A screen of 100 draws can clear a cell that fails the registered rule | confirmed (`rare.py`) | no screen. The registered rule reads all draws |
| 3. The upper end of the first control clause can rise | confirmed (`rare.py`) | `decide` reads every clause on the new fits |
| 4. The pilot's licences can change | confirmed (`pilot.py`) | the run's gates stay, because the pilot chose them before the run. An estimate that a new pilot could license is read a second time with the clause, and the higher floor ships |
| 5. A replay does not give the run's rows | confirmed, cause found | X337 (merge `15be3f69`), by bisection. At the run's commit, and today with the old outcome limit, every compared estimate is equal. The floors are measured on the shipped code, and no old sum enters a verdict |
| 6. The example at 11 clusters lies under a shipped floor of 13 | confirmed | the example is gone |
| 7. `k1_l2_none_end` must resolve its raises before the coefficients inherit | confirmed, and already so in the code since `06f4f26a` | `inherit.py` now gives (30, 30, 30) |
| 8. Equal early contrasts can carry two floors | confirmed (`alias.py`) | said in the plan and on the page. Each key speaks for itself, and the lower one is measured on its own |
| 9. 28 designs, not 30 | confirmed | corrected |
| on X385: a careful 40 must be replaceable | accepted | an entry marked as not measured may be replaced by a lower number |

## The tools and their checks

| check | result |
| --- | --- |
| `measure.py` against the committed sums, first 100 draws of `k2_l2_censored_end` at 30 clusters, 24 cells | largest difference 0 |
| `measure.py --supported`, the complete key `k2_l2_censored_end` at 39 clusters of equal size | 18 cells pass, as before |
| `endpoint.py`: the new bound against the shipped one on end-of-study designs | 48,492 estimates, 504 with a flagged node, none moved |
| `supported.py`: entries below 40 under which an estimate reads `supported` | 6 of 364 |
| the gates of `measure.py` on all 1,001 keys | no plan is gated in part, the dynamic plans leave every fit |
| `splice.py --check`: 28,166 estimates refitted at the old limit against the run's rows | estimates, both standard errors, shown sets and degrees of freedom all equal |
| `predicate.py`: the draws chosen from the data alone against a refit of every draw, 80 configurations | the same 881 changed estimates |
| `settle.py --same` on 4 configurations with 73 cells | every committed decision and look comes out again |

## Which studies the change reaches

Each study ran its own primary and property loops on its own seeds, first draws of every cell in turn, for 50 seconds each ([`reach.py`](probes/floors/reach.py)). "Asks" counts the fits that ask for the supplement at all. 98 studies ask for none. Three gave no count, because one fit takes too long: `deep-ltmle-stack`, `survival-ctmle` and `survival-dr-tmle`. The two survival studies were replayed for the plan (section 5) with no flagged cell. The floor studies of longitudinal designs, working models and point estimands draw their property rows in another loop: the first is section 5a's subject, and the other two are outside the reach.

| study | cells read | fits that ask | with a flagged node |
| --- | ---: | ---: | ---: |
| `band-t-reference-stochastic` | 2 of 2 | 407 | 0 |
| `band-t-reference` | 12 of 12 | 29 | 0 |
| `boundary-node-ltmle` | 9 of 9 | 1,251 | 782 |
| `canonical-categorical-ltmle-crossfit` | 16 of 16 | 742 | 0 |
| `canonical-categorical-ltmle` | 14 of 14 | 3,563 | 0 |
| `canonical-ltmle-competing-crossfit` | 12 of 12 | 321 | 0 |
| `canonical-ltmle-competing` | 12 of 12 | 454 | 0 |
| `canonical-ltmle-crossfit` | 14 of 14 | 926 | 0 |
| `canonical-ltmle-survival-crossfit` | 14 of 14 | 637 | 0 |
| `canonical-ltmle-survival` | 12 of 12 | 1,048 | 0 |
| `canonical-ltmle` | 12 of 12 | 3,170 | 0 |
| `clustered-cross-fitted-ltmle` | 5 of 5 | 1,639 | 0 |
| `clustered-few-cluster-tmle` | 26 of 26 | 1,080 | 0 |
| `cumulative-bound-omission` | 26 of 26 | 316 | 0 |
| `cumulative-bound-rate` | 4 of 13 | 32 | 0 |
| `default-simultaneous-bands` | 26 of 26 | 28 | 0 |
| `eliminated-competing-events` | 9 of 9 | 334 | 0 |
| `evalue-limit-coverage` | 4 of 4 | 339 | 0 |
| `few-cluster-arm-means-cross-fitted-ltmle` | 37 of 37 | 945 | 1 |
| `few-cluster-cross-fitted-ltmle` | 5 of 5 | 2,145 | 0 |
| `few-cluster-floor-cross-fitted-ltmle` | 65 of 65 | 624 | 0 |
| `few-cluster-floor-tmle` | 187 of 305 | 1,000 | 0 |
| `few-cluster-longitudinal-designs` | 1 of 1 | 346 | 0 |
| `full-refit-bootstrap-and-derived-contrasts` | 9 of 9 | 784 | 0 |
| `hazard-msm` | 16 of 16 | 2 | 0 |
| `hazard-mtp` | 22 of 25 | 40 | 0 |
| `hazard-multinode` | 19 of 19 | 28 | 0 |
| `hazard-time-varying-multinode` | 13 of 13 | 1 | 0 |
| `hazard-time-varying` | 17 of 19 | 1 | 0 |
| `in-sample-design-width-longitudinal` | 58 of 58 | 743 | 0 |
| `inverse-weight-calibration-longitudinal` | 17 of 24 | 2 | 0 |
| `known-node-mechanisms` | 3 of 3 | 2,148 | 0 |
| `long-horizon-categorical-ltmle` | 20 of 27 | 37 | 0 |
| `long-horizon-ltmle` | 20 of 20 | 64 | 0 |
| `longitudinal-calibration` | 11 of 21 | 2 | 0 |
| `longitudinal-mtp` | 5 of 5 | 746 | 0 |
| `longitudinal-repeated-outcome` | 15 of 15 | 428 | 0 |
| `mtp-boundaries` | 15 of 15 | 50 | 0 |
| `mtp-policy-variance` | 21 of 29 | 4 | 0 |
| `mtp-pricing-censored` | 6 of 6 | 215 | 0 |
| `mtp-pricing` | 21 of 21 | 139 | 0 |
| `option-markov-order` | 7 of 7 | 1,345 | 0 |
| `option-ratio-trim-hazard` | 17 of 17 | 326 | 0 |
| `option-ratio-trim` | 15 of 15 | 2,290 | 0 |
| `option-stopping-ltmle` | 4 of 4 | 412 | 0 |
| `outcome-floor-targeting` | 5 of 22 | 1 | 0 |
| `point-survival-curve-crossfit` | 8 of 8 | 68 | 0 |
| `point-survival-curve` | 18 of 18 | 83 | 0 |
| `point-survival-hazard` | 13 of 13 | 203 | 0 |
| `point-treatment-survival-crossfit` | 8 of 8 | 202 | 0 |
| `point-treatment-survival-policies` | 3 of 3 | 157 | 0 |
| `point-treatment-survival` | 16 of 16 | 331 | 0 |
| `refuter-calibration-band` | 3 of 3 | 2 | 0 |
| `refuter-calibration-longitudinal` | 9 of 9 | 277 | 0 |
| `replicate-weight-ltmle` | 4 of 4 | 585 | 0 |
| `riesz-regimen` | 6 of 6 | 256 | 0 |
| `stochastic-categorical-ltmle` | 18 of 18 | 3,099 | 0 |
| `survival-node-bounds` | 4 of 4 | 304 | 0 |
| `vector-mtp` | 14 of 25 | 13 | 0 |
| `weighted-ltmle-crossfit` | 16 of 16 | 873 | 0 |
| `weighted-ltmle` | 16 of 16 | 3,979 | 0 |

`boundary-node-ltmle` is dealt with in section 5. In the flagged fit of `few-cluster-arm-means-cross-fitted-ltmle` all followers of "never" have the event. The estimate is 1, its interval is withheld before and after, and the standard error does not move ([`share.py`](probes/floors/share.py)). This holds for the learners of the registered studies and not for every learner ([second review](independent-review-5a-2.md)). The count read ten studies in part and missed the moving intervals of `outcome-floor-targeting` ([check](independent-review-5a-2-check.md)). An earlier count found 3 such fits of 400 in `few-cluster-floor-cross-fitted-ltmle`.
