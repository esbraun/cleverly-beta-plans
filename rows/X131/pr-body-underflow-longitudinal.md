## Compute an underflowed segment's value without its survival, in the continuous-time longitudinal TMLE

**Claim.** In `ContinuousLongitudinalTMLE`, a node's value is a quotient over the segment's
product-limit survival. Wherever that survival underflowed to zero with every exit factor positive,
the node read the visit value, which has nothing to do with the true conditional risk. Wherever the
survival was subnormal, the quotient lost most of its digits. The engine now computes such a *deep*
cell's value by a backward recurrence that holds no survival. Every other cell keeps its old
expression, bit for bit. Two silent-NaN paths are closed beside it, and `cox._clone` now keeps a
learner's type. This is X131's PR 2, the follow-on of #986. The plan is
`rows/X131/plan-fix-underflow-longitudinal.md` rev 3 (plans repo), after reviews 1 and 2.

**Read first:** `src/cleverly/survival/_longitudinal_targeting.py`: the module docstring,
`underflow_cells`, `_recurrence` and the tail of `node_curves`. Then the new test module
`tests/unit/test_continuous_longitudinal_underflow.py`.

### What changed

**The recurrence** (`_longitudinal_targeting.py`). A cell is *deep* when its survival is below
`SURVIVAL_UNDERFLOW` (1e-250) and no exit factor at or before it is at most
`CERTAIN_EXIT` = 2^-48.

* **Deep cells** take Z(u_m) = g_{m+1} + f_{m+1} Z(u_{m+1}), through `_targeting.tail_ratio`,
  with one call for all targets.
* **Cells after a certain exit** keep the guard Z = v_v. A scheduled visit's factor is exactly 0
  at the initial fit, and the walk's tilt leaves a residue of at most about 1e-14 there.
* **The continuation's bins** take the same rule. They can be deep only with 18 or more target
  times.
* **No consumer divides by S**, so no fit is refused on underflow.

**Refusals** (`longitudinal.py`).

* **An infinite initial cause or visit hazard jump** now raises the baseline engine's
  `DataError` in `_node_base`. Before, its later jumps read inf − inf = NaN, and the walk
  followed them to a NaN fit with no exception.
* **A non-finite initial score while no hazard jump or continuation hazard is NaN** now raises
  a `DataError` that names the regime and the count of node rows. This covers a NaN treatment
  probability and an infinite censoring hazard, which reach the slot weight. Before, the fit
  returned every standard error NaN, `converged=False` and 0 steps, with no exception. A NaN
  hazard jump is still walked, as the baseline engine walks it.

**Record.** A new field, `ContinuousLongitudinalRecord.survival_underflow_share`, also appears in
`to_dict`.

**`cox._clone`.** It used to rebuild any `CoxHazard` as `CoxHazard(terms, penalty)` and any
`StratifiedNelsonAalen` as `StratifiedNelsonAalen(by)`. That silently dropped a user's subclass
and its overrides, in `select_hazard` and in the longitudinal weight seam. It now returns an
unfitted copy of the same type. The `keep_type` workaround in
`test_planned_fits_longitudinal.py` is removed.

### Evidence

**Witnesses.** Each one fails on main. Each asserts its own precondition, and checks a frozen copy
of the old functions against exact `Fraction` values over the survival's own factors.

| witness | main | fix |
| --- | --- | --- |
| W1: 42 bounded cells (factor 1e-8), S = 0 from column 81 | off by > 0.01 (0.52 in the plan's probe) | exact at rtol 1e-12 |
| W1s: S = 1e-319 with every factor in (2^-48, 1] | relative error > 1e-6 (4.8e-4 in the plan's probe) | exact at rtol 1e-12 |
| W2: score parts and exit direction at followed, at-risk deep cells | off by > 0.01 | rtol 1e-10 |
| W1b: 24 bins of factor 2^-46, S_bin = 0 from bin 23 | `rest` reads 0 where the truth is about 0.3 | exact at rtol 1e-12 |
| W3: an engine fit, a clonable hazard wrapper of 1e8 per day after day 5 at L = 1 | old values off by > 0.01 at deep cells of followed, at-risk rows | share > 0, finite, exact on deep rows, old bytes elsewhere |
| §4(g): infinite cause and visit hazards | silent NaN | `DataError` |
| §4(f): NaN treatment probability, infinite censoring hazard | silent NaN standard errors | `DataError` |
| `_clone`: `CoxHazard` and `StratifiedNelsonAalen` subclasses, the weight seam | a plain base class, or a `TypeError` at the seam | fitted as the subclass |

**Controls.**

* W1c: rows with a scheduled column (factor exactly 0) and with 22 positive residues compounding
  below 1e-250 keep the old bytes.
* E1: six random ordinary nodes are byte-identical in `node_curves` and `node_direction`, and a
  sentinel on `tail_ratio` never fires.
* E2: the deep path, forced by patching `SURVIVAL_UNDERFLOW` in the module, agrees with the
  quotient at rtol 1e-12, and the sentinel did fire. The factor `tail_ratio` gathers equals
  `1 - exits.sum(axis=0)` bit for bit.

**Mutation controls.** Each fails a named test. They were run by scripts in the plan's scratch
directory.

| control | mutation | tests that fail |
| --- | --- | --- |
| M1a | factor set to 1 | W1, W1s, W2, W1b, E2 |
| M1b | no shift | W1, W1s, W2, W1b, E2 |
| M1c | deaths only | W1, W1s, W2, E2 |
| M1d | no τ mask | W1, W1s, W2, E2 |
| M1e | deep rows from S[0] | W1, W1s, W2, W1b, `underflow_cells` |
| M2a | `f <= 0` | W1c, `underflow_cells` |
| M2b | no certain mask | W1c, E1, E2, `underflow_cells`, `test_survival_guard` |
| M2c | mask not accumulated | W1c, E1, E2, `underflow_cells` |
| M4 | chained indexing | W1, W1s, W2 |
| M5 | stacked targets mis-tiled | W1, W1s, W2, E2 |
| M6 | finite check deleted | both §4(f) tests |
| M7 | death check deleted | infinite-cause test |
| M7b | visit check deleted | infinite-visit test |
| M8 | old `_clone` rebuild | 4 of 5 clone tests |
| M9 | copy keeps fitted state | fitted-copy test |

**Studies.** `continuous_time_longitudinal` is the only registered study that fits this engine.

* **Before the replay.** A probe of four fits (`day_cf` r0-r2, `cont_cf` r0) over 4,274
  node evaluations found 0 deep cells, with a smallest survival of 4.2e-4. A node's survival
  runs over one segment, so the margin is structural. The committed rows hold no non-finite
  estimate or standard error from this engine. The 254 non-finite `std_error` values in
  `secondary-rows.csv.gz` are all `ltmle_daily` (X70) rows with `interval_refused = 1`.
* **A/B replay at rtol 0**, `tests/studies/continuous_longitudinal_underflow_replay.py`. The base
  side ran from an export of `628f41347` with the module copied in. Its keys are 40 replicates
  spread over each primary cell, plus `mechanism_correct`, `outcome_correct` and `both_wrong` in
  10 `day_cf` replicates each, for 110 fits. Result: REPLAY_RESULT. Committed output:
  `tests/studies/continuous_longitudinal_underflow_replay/` (`rows.csv`, `probe.csv`, `meta.json`
  per side).
* **Expected and observed:** no committed key moves, so no study is regenerated and no hash is
  rewritten.

The `_clone` change cannot move a study either: no study or library code subclasses either learner.
The study wrappers `CoxWithout` and `ConcreteCoxHazard` are `BaseEstimator`s. A plain learner's
copy carries the same settings and fits the same.

### Checks run

TEST_RESULTS

