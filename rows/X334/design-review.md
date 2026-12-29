# X334 study design review: `correlated-contrast-interval`

**Verdict: queue after fixes.** 3 blockers, 3 should-fix, 5 nits. The laws, truths, sizes and controls are sound. The faults are in the gate code and in the runner.

Reviewed at cleverly-tmle `b57e86a0e`. "Module" is `tests/studies/correlated_contrast_interval.py`. Probes used seed 88812345, not the study's seed, and ran the module's own `draw`. The study itself was not run. Scripts: `sim.py`, `read.py`, `truth.py` in the scratch folder.

## Gated cells, with the code as built

Coverage counts lost fits as misses. A cell passes its coverage gate from .931 to .97375. A control fails the floor, as it should, at .93075 or less. A tail passes up to .04825.

Pass chances are normal approximations from the pilot rate, or from the pooled plan and pilot rates for `policy_pair` and `thin_tilt`. They were not simulated jointly. "Over .999" for the cells with 420 draws or fewer leans on the plan's larger pilots, which these draws do not contradict.

| cell | draws here | coverage | below, above | control on the same draws | pass chance | smallest count that decides |
| --- | ---: | ---: | --- | --- | ---: | --- |
| `primary` | 100 | .960 | .000, .040 | none declared | over .999 (same law as `rare_tilt`) | about 9 untreated events |
| `rare_tilt` | 420 | .962 | .014, .024 | MOVER below .121 | over .999 | about 9 untreated events |
| `rare_tilt_down` | 420 | .967 | .014, .017 | MOVER above .088 | over .999 | about 9 untreated events |
| `small_tilt` | 420 | .971 | .017, .012 | MOVER 1.87 times as long | over .999 (plan .951 on 200,000) | about 150 events an arm |
| `thin_tilt` | 3,000 | .966 | .014, .020 | paired: Wald +.031, reversed sign +.023 | about .997 for all gates | 14 treated events |
| `subset_pair` | 420 | .955 | .019, .026 | none | over .999 | 5 events a side in S |
| `policy_pair` | 420 | .971 (pooled with the plan .965) | .014, .014 | none | about .998 | not computed |
| `static_pair` | 420 | .962 | .014, .024 | none | over .999 | not computed |
| `hidden_side` | 1,000 | .999 | .000, .001 | nothing added .845 | over .999 as coded. With B1 fixed, over .999 | 1.8 treated events in S |
| `graded_pair` | 420 | 1.000 | .000, .000 | nothing added .850 | over .999 | 1.8 treated events in S |
| `empty_side` | 1,420 | .996 | .000, .001 | nothing added .463 | over .999 | 2.4 treated rows in S |
| `two_parts` | 1,420 | .996 | .000, .004 | nothing added .852 | over .999 | 6 treated rows in the part of 2% |
| `tied_parts` | 420 | .995 | .000, .005 | nothing added .719 | over .999 | 2 treated rows in the part of .33% |
| `low_correlation` | 3,000 | .996 | .002, .002 | nothing added .911, MOVER .868 | over .999 (.988 if the true control rate is 2 SE higher) | 40 treated rows in S |
| `two_ways` | 1,000 | .956 | .022, .022 | length ratio 1.019 | over .999 | about 2.6 treated events above .98 |
| `two_stochastic` | 420 | 1.000 | .000, .000 | nothing added .679, plain .695 | over .999 | not computed |

**All gates together:** about .99, by summing the misses. That clears the .90 target.

## Blockers

**B1. The length gate of `hidden_side` reads the wrong statistic and cannot fail as designed.** Changes the declaration (gate code).

- Module lines 334 to 336 divide the mean length by the mean length without the supplement. The plan's 1.42, its standard error of .016 and its claim that a reach 1.25 times too large fails all come from the mean of the per-fit ratios (`evidence/pilot_reach.py:77`).
- On 1,000 draws the mean of ratios is 1.423 (SD .97) and the ratio of means is 1.139.
- With the reach 1.25, 1.5 and 2 times too large, the coded statistic is 1.18, 1.23 and 1.32. All pass the limit of 1.5. The mean of ratios is 1.56, 1.70 and 1.98. All fail.
- Fix: `(rows.length / rows.none_length).mean()`, at the same limits. The right rule then passes by about 5 standard errors and 1.25 times fails by about 4.
- `two_ways` is unaffected: both statistics are 1.019, and 1.25 times gives 1.036, over the limit of 1.03.

**B2. The "nothing added" and "plain" controls count a missing value as the control's miss, so five cells can pass when the new rule never ran.** Changes the declaration (gate code).

- `none_*`, `reverse_*` and `plain_*` exist only when the fit takes the skew-widened t (module line 300). On any other fit they are NaN, and line 317 sums them as not covered. The control then "fails the floor" as required.
- Witness: rows in which all but one fit take MOVER, at MOVER's coverage. `graded_pair`, `empty_side`, `two_parts`, `tied_parts` and `two_stochastic` pass every gate. Only `hidden_side` (its length gate) and, by its MOVER gate, `low_correlation` would show the fault. If no fit of a cell takes the new rule, the column is absent and `gates` stops with a `KeyError`.
- Lost fits have the same effect: they help a control fail. The pilots lose at most .3%, so this does not decide a cell today.
- Fix: store `interval_scale`; raise when a kept fit of a control cell is not `skew_t`; count a lost fit as covered in a control.

**B3. The run would not leave a study that can be registered, so it would have to be repeated.** Changes the declaration (structure, not laws or gates).

- `run` (module lines 356 to 371) writes one Parquet file a cell and raises on a red gate. It writes no manifest, summary, verdict or failure file, and the gate values are lost.
- The rows lack `n`, `ci_lower`, `ci_upper`, `inference_scale`, `implementation`, `scenario` and `estimand` of the shared schema. The interval limits cannot be recovered exactly.
- The module has no `draw_and_fit` hook, `properties_module` falls back to `canonical_properties`, `property_cells` is empty, and there is no `tests/canonical/correlated_contrast_interval/regenerate.py`. The shared driver cannot run it. The record is not in `registered()`.
- With no property cells and no reference, a gated study earns no grid row (`method-benchmarking.md`, "Adding a method row").
- It runs in one process, about 80 minutes, with no checkpoints. A stopped run starts again.
- Fix: follow `asymmetric_wald`. Make `primary` the one registered scenario and the other 15 property cells with their controls. Fit through `replication.fit_primary` and `fit_properties`, add `regenerate.py` with `declared_run.run`, and publish each gate in `properties.csv`. Take seeds from the shared helpers.

## Should-fix

**S1. Every exception becomes a lost fit, and the declared loss bound of 1% is never read.** Changes the declaration.

- Module line 364 catches `Exception`. The rules record only named numerical errors and stop on the rest. `failure_bound` (line 75) is not used by `gates`.
- In the seven floor-only cells coverage is near .996, so about 6% of fits could crash and the cell would still pass. A test with 5% lost passes.
- Fix: the shared fit helpers of B3 do both. Record a withheld interval as a kept row that misses, as `asymmetric_wald` does, and only a failed fit against the bound.

**S2. The tail gates do not count a lost fit, although the plan and the page say that lost fits are misses.** Changes the declaration.

- `below` and `above` are NaN on a lost fit, and line 317 drops them.
- Fix: add the lost count to each side, one side at a time. No pilot verdict moves (`rare_tilt_down` loses .2%).

**S3. No cell exercises the cuts by full weight (set 2 of the rule).** Page text only.

- With set 2 removed, coverage does not move in any floor-only cell, `two_stochastic` included (1.000 either way). The plan's own pilots show laws where it lifts coverage from .80 or .89 to .99.
- Fix: say on the page that set 2, and the order by the chance before its bound, rest on unit tests and the plan's pilots. No new cell is needed for the present claims.

## Nits

1. `primary` and `rare_tilt` are one law on two streams, and only `rare_tilt` has a control. As two scenarios the second adds little. After B3 the pair is justified: one is the registered primary, the other the property cell.
2. The plan's predictions of .963 and .983 "with the withheld fits as misses" are out of date. Those fits read `sparse_arm_plugin` and now show an interval (3.4% at `two_parts`, 1.1% at `low_correlation`).
3. `policy_pair` and `two_stochastic` read `experimental` on every fit, `rare_tilt_down` on 25% and `low_correlation` on 23%. Store the label and say so on the page.
4. No design test computes the pass chances, which `guide/studies.md`, "Sizing", asks for.
5. The red-cell reading is in plan section 2a.4 only. Repeat it in `regenerate.py`.

## Checks that found nothing

- **Truths.** `policy_pair`: .0315026 by the module, the same by a separate Gauss-Hermite and Gauss-Legendre rule, and .031497 (SE .0000094) by 20 million draws. `two_stochastic`: .000126 by hand sum and by the module. Mean errors of all cells are within noise, so the sign handling is right.
- **`tied_parts` and the third set.** The cell does catch its absence. Without the order by prediction, coverage falls from .995 to .764 and the floor gate fails. No separate gate is needed.
- **Other parts of the rule.** Without the case of no followers, `empty_side` falls to .909 and fails. Reading each group only as a whole gives .850 at `graded_pair`, .852 at `two_parts` and .679 at `two_stochastic`, and all fail.
- **Paired gates.** Lost fits enter as 0, which is neutral. The margins hold at about 3 standard errors beyond the 99% limit.
- **Linear remainder.** No nuisance or index changes, so the check does not apply. `policy_pair` has a wrong node 1 regression with a correct treatment model, as declared.
- **Learners and comparator.** No gate reads a learner. No comparator is claimed.
