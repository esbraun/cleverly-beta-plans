# X347 probe results

2026-12-27, on cleverly-tmle `e59fdeb8` with [prototype.patch](prototype.patch). The environment variable `X347` picks the variant: `off` is the shipped code, `drop` the rule of the plan, `node` and `prefix` two rejected ones. Run with the patched tree on `PYTHONPATH`. Paths in the scripts are the author's scratch paths.

## One data set

`a.py`: 4,000 rows, one visit, rule "treat if W = 1", 20% events off the rule and none on it.

| fit | rule risk | interval | converged | seconds |
| --- | --- | --- | --- | --- |
| hazard, iterative | .0005 | .000485 to .000516 | no | .4 |
| hazard, one step | .0005 | .000485 to .000516 | no | 24 |
| hazard, `drop`, both | 0 (plug-in SE .0009614) | withheld | yes | .1 |
| iterated mean | 0 (plug-in SE .0009614) | withheld | yes | |

`routes.py`, `routes2.py`, `routes3.py`: the same defect with every follower failing (.9997, SE 9e-6), a cause absent among followers (.00044, .00042 to .00047), treatment at several nodes, a modified policy (.0005; one step 19 s), `node_bounds` from 0 (.00025) and from .001 (.00125, .00118 to .00132), clusters, weights, repeats, isotonic, and `rmst` (1.9995, SE 1.4e-5). With `drop` all are withheld at 0, 1 or 2.0, except a lower bound above 0, which the prototype flags as a separated score. With `drop` the control equals the fit without the rule (.105661 both).

## Simulation

`sim.py`, summarized by `off0.py`: 4 visits, horizons 1, 2 and 4, rule "treat if W = 1" against "never", mostly 400 rows, a tree or a logistic learner.

| law | targets with no follower event | shown and covered | withheld today |
| --- | --- | --- | --- |
| `lev` | 6 | 0 | 0 |
| `rare`, first batch | 174 | 4 | 0 |
| `rare`, second batch | 228 | 4 | 0 |
| `early`, almost no event in visits 1 and 2 | 278 | 133 | 136 |

In `early` whole treatment levels are often empty too, so the shipped rule already holds them and adds a very wide supplement.

`drop` against `off`, second batch and `early`:

- 7,122 estimates with a follower event: the same estimates bit for bit, and standard errors within 2e-16.
- 506 control estimates beside an empty rule: convergence .27 becomes 1.00. The estimate moves by .08 standard errors on average and .89 at most.

Rejected variants: when only one level or some nodes are empty of follower events, `off` covers .92 to 1.0. `node` makes intervals 1.2 to 13 times wider, and `prefix` widens later horizons (.080 to .280 on one data set).

## One-step walk

`onestep.sh`: `rare`, 400 rows, 738 estimates paired with the iterated mean. Targets with no follower event are withheld in both. 22% of the estimates sit in a walk that did not converge, because a combination of targets has no joint solution. Those cover .98 (162 with an interval) and differ from the iterated mean by .089 standard errors on average, against .093 for the 576 converged ones.

## Contrasts whose discordant followers have no event

`disc.py`, `disc2.py`: 86 of 86 intervals of the difference cover, on the hazard and the iterated-mean route.

## After the first review

The prototype was changed for the review's findings and measured again. `f1.py`, `e1.py`, `e3.py`, `e7.py`, `e8.py`, `e8i.py`, `e9.py`, `e10.py`, `e12.py` and `e16.py`; most take a law of 600 to 800 rows.

| case | shipped | prototype |
| --- | --- | --- |
| lower bound .002 at two nodes, rule without events, horizon 2 | .004493 (.00418 to .00483) | .003996, `separated_score_plugin` |
| the control beside it, horizon 2 | .07396, unconverged | .07136, converged, as in the fit without the rule |
| 30 such data sets | 0 converged, shift .21 SE on average and .48 at most (excluded target kept in the step) | 30 converged, shift 0 |
| full node 2 for a rule, bound on the partial node 1 only | .99969 (.9997 to .9997) | 1, `out_of_range_plugin` |
| full node 2 for a rule, node 2 bounded by .6 | .955 (.951 to .959) | .719, `separated_score_plugin`. The upper bound is below the control's data too, so that walk does not converge with or without the rule |
| 60 weighted static arms with a full last node | 24 show an interval | 0 do. The iterated mean: 0 |
| stochastic regimen, limit 0 and limit 1 | .001 and .9997 with tight intervals | 0 and 1, withheld, as the iterated mean |
| restricted mean whose first visit alone has no event | 2.8707 (2.8416 to 2.8998) | withheld |

Working models (`e10.py`, 200 rows, regimens rule, never and always): with one term per regimen the rule's coefficient is `few_deciding_units_plugin`, and the other two show ordinary intervals (SE .028 and .026) from a step that did not converge. A linear trend across the three converges with ordinary intervals on the identity and logit links.

On 40 new data sets of `rare` the changed prototype again gives the same estimate and standard error in all 312 targets with a follower event, and withholds all 16 without.

## After the second review

The prototype no longer skips any target, and covers covariates after baseline.

| case | shipped | prototype |
| --- | --- | --- |
| rule assigns treatment 1 to units who never take it, 800 rows (`g1.py skip`), true risk about .1 | .0059 (.0024 to .0144) | 0, withheld, as the iterated mean. Plug-in SE .00269; iterated mean .00452 |
| the same with a covariate after baseline (`h1.py`) | .0066, withheld | 0, withheld |
| the mirror (`h2.py`) | .867, withheld | 1, withheld |
| static arm without events, and the control beside it (`f1.py zero`) | 0, SE .0049803 and .0070432 | the same digits |
| covariates after baseline, horizon 1 excluded by a bound, horizon 2 beside it (`g2.py`, `g2d.py`, seeds 1 to 5) | horizon 2 never converged, and showed its interval. Shift .04 SE at most | converged in all (6 seeds), shift 0 |
| the excluded target itself there, lower bound .002 (`e7d.py`) | .0020 | .081 from the masked pass, withheld. So the plan takes it from a second pass, which the prototype lacks |
| weight-0 followers who survive a full node (`g5.py`) | .99999975 (1 to 1) | 1, withheld |
| bounded limit 1 after a partial node (`g1.py lim1`) | .973 iterative, .782 one step | .698 and .720, withheld |

## Tests

Nine hazard and boundary-node test modules with the final prototype: 344 passed and 3 failed. The two modules on covariates after baseline: 113 passed. The 11 modules with the first one: 385 passed and the same 3 failed. `test_a_held_dose_cell_holds_every_slot` fails because the rule catches its mutation. `test_the_loss_is_weighted_by_omega[False]` and `[True]` raise "the walk's floor is not resolved", also on a clean `e59fdeb8`.
