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

## Tests

The 11 hazard and boundary-node test modules with `X347=drop`: 385 passed and 3 failed. `test_a_held_dose_cell_holds_every_slot` fails because the rule catches its mutation. `test_the_loss_is_weighted_by_omega[False]` and `[True]` raise "the walk's floor is not resolved", also on a clean `e59fdeb8`.
