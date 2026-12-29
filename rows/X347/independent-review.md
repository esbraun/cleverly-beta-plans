# X347: independent review of the finished change

**Verdict: merge once CI is green. 0 blockers, 0 majors, 4 minors, all fixed on the branch. The hold is lifted.**

Read: `git diff 7a2fd5a9...8ae4f2de` against plan rev 6 and the [build report](build-report.md). The fixes are one commit, `3bea0ad7`. They change no estimate, interval, label or refusal, so no repeat is needed.

## Findings

| severity | finding | fix |
| --- | --- | --- |
| minor | At limit 1 the warning said that a later horizon may give an interval. Nobody is at risk after a full node, so a later horizon is refused. The warning also came once per horizon and regimen without a cap | one warning, at most ten targets, that names an earlier horizon for limit 1 and a later one for limit 0; a test |
| minor | Five planted faults passed the tests that I ran for them: the bound of an earlier node read only at its own horizon, a node with bounds (.002, 1) treated as excluding limit 1, a full cell kept in the plug-in of an excluded limit 0 (it gives no finite value), one held level taken for all followers in the diagnostic cell, and ordinary horizons left out of the projection beside an excluded one | five tests; each fault now fails |
| minor | The user guide, the continuous-time page and the plot message did not say that a bootstrap band can be absent | three sentences |
| minor | `validate()` called a target at a bound "at limit 0, not solved" | the row names the bound |

## The questions of the brief

1. **T15, followers of weight 0 beside the iterated mean.** The change is right as it is. The estimate differs from 1 or 0 by 4e-13 and no interval is shown. The cause is older: `constant_target` reads rows of weight 0 on every sequential fit. There it does matter at a node that is not the last one, for `SDR` above all, so it is the new row X382, not part of this one.
2. **The ruling on weight-0 draws** (plan section 5) is right. Item 7 only adds a refusal, a refit with a positive-weight follower at every node and level cannot reach it, and the smallest refit keeps 125.
3. **Readers of a missing band.** Summary, plots, `to_dict`, saved results and narrowing all handle `None`. Losing the band in a small sample with many early visits is right: the rank falls on a draw whose studentized deviation has no finite value, and leaving such draws out gave joint coverage of .864.
4. **The separate pass** gives today's numbers, reports its own convergence and step count, and runs only when a bound excludes a limit. It can then cost as much as the walk it repeats.
5. **`test_a_held_dose_cell_holds_every_slot`** needed the edit, because the new rule catches the old law. Removing the hold still makes it fail. The band pilot test at 4,000 units is stricter than before: it compares a finite critical value.
6. **Options.** Repeats, isotonic, clusters below the floor, both bootstrap kinds, the multiplier band, weights with zeros, censoring, two causes and two folds were run with limits and with excluded limits. Every such target is withheld. `LTMLE` has no baseline strata.

## Checked with my own code

- An oracle that counts followers from the raw frame ([fuzz.py](evidence-final/fuzz.py), [chk.py](evidence-final/chk.py)) agreed with the fit on all 215 targets and 10 refusals of the last run of random samples, over one to three visits, one or two causes, four kinds of plan, both algorithms, bounds, weights and folds: value, status and refusal.
- 30 of those samples have no limit target. All give bit-identical estimates, standard errors, intervals and labels on `7a2fd5a9` and on the branch.
- With and without the rows of weight 0, the hazard fit gives the same limits and the same refusals ([zero.py](evidence-final/zero.py)).
- 17 planted faults. One that still passes, dropping the weight test in the backward pass, changes nothing, because the clever weight is already 0 there. One more, on a diagnostic cell with two causes, moves no interval and has no test.
- The static tier passes on the fix commit (12,139 tests).
