# X334: second review of the three study designs

2026-12-30. Read: the declarations at cleverly-tmle `b1acab7d` (`tests/studies/x334-declarations.md` and the `x334_*` modules), [plan](plan.md) section 5, and the larger pilots of the branch `codex/x334-pilots` at `20f63fd3` (`rows/X334/pilot-extension.md`). Scripts and draws: [evidence-review/design-2/](evidence-review/design-2/).

**Verdict: repair, then clear.** 0 blockers in the laws, limits and floors, and none of them moves. Two points of the design are wrong (1 and 2), one cell gets more replicates (3), and the scope of the third study is settled (4). No study starts before the final declarations are cleared here.

## The 2,000-subject contrast

The low coverage of the pilot, .9205 on 2,000 fits, is chance. Nothing in the library or in this row causes it.

- **The change does not move it.** The first 100 committed seeds of the cell, refitted with the present code, give the same estimate (to 2e-9 SE), the same SE (to 1.5e-12) and the same covered verdict in 200 of 200 rows. This contrast compares two static regimens, so it takes no added variance.
- **The cell is not a law of its own.** On one seed `interval_calibration multinode`, `double_robustness both_correct` and `n_2000` return the same fit. The committed study therefore holds 17,600 fits of this law and size, not 800.
- **2,000 fresh draws**, with their own root (33419791) and the reading fixed as coverage of this cell, cover **.9440**.

| fits of the contrast at 2,000 subjects | count | coverage, 99% limits | SE over SD |
| --- | ---: | --- | ---: |
| committed, calibration | 15,600 | .9437 (.9387 to .9483) | .986 |
| committed, both models correct | 1,200 | .9467 (.9277 to .9620) | .987 |
| committed, the rung | 800 | .9587 (.9371 to .9747) | 1.001 |
| pilot, calibration | 1,000 | .9510 (.9307 to .9669) | 1.038 |
| pilot, both models correct | 2,000 | .9315 (.9156 to .9453) | .968 |
| pilot, the rung | 2,000 | .9205 (.9036 to .9353) | .932 |
| **fresh, the rung** | 2,000 | .9440 (.9294 to .9564) | .966 |
| all | 24,600 | .9417 (.9378 to .9455) | |

So the coverage is about .942 to .945: .008 or less under .95, and known since the study was registered. The .95875 and the .9205 are the two ends of chance around it. The pilot value is an unlucky one (the fresh draws differ from the pilots with p = .048, and from the committed fits with p = .92). At .9417 the floor of the rung, 742 of 800, passes with a chance of .960, and at .9205 with .256.

The diagnosis needs no cloud run.

## What to repair, in this order

1. **Count a lost fit in the slopes as the study does (major).** `x334_design.add_rates` turns every resample with a lost fit into an undefined slope, and an undefined slope into a failed study. The registered reading takes the slope over the fits that survive, then asks of the lost ones whether they could turn the verdict (`property_failures.property_accounting`). With replicate 482, and then with 482 and 7, taken out of the committed 8,000-subject rung, the summary and every leg of that accounting pass, the slopes included ([lost_fit.py](evidence-review/design-2/lost_fit.py)). Compute the slopes over the survivors. In a resample with losses at a rung, also run the accounting or a bound that is at least as strict. A resample without a survivor still fails. No new limit for slopes.
2. **Compute the chance from every fit at hand of the same law (major).** The hazard and mtp first rows read the interval without the added variance, which is the committed one to rounding. So for those rows the committed fits are the best pilot there is: 15,600 fits against 1,000. Pool all fits of one law, size, learner and estimand: committed, pilots, extension, and the 2,000 fresh ones. Leave none out, and list the counts. Resample whole fits. For the rows that need the flag, use the pilots, as only they hold it. Resampled from the committed fits alone, the primaries and the ladder of the hazard study pass together with .956 and the calibration with over .999, against the .159 of the pilots ([chance.py](evidence-review/design-2/chance.py)). At the pooled .9417 the first figure is about .92. The SE ratios of 1.038 and 1.047 that looked close to 1.07 are .976 to .994 on 15,600 fits.
3. **`thin_tilt`: 20,000 replicates, the limit stays .98.** Its true coverage is about .973 (.9738 on 10,000 pilots, .9698 on the 4,000 of the run at `d68f6ab2`). The gate then passes with a chance of .51 to .68 at 4,000 and over .999 at 20,000. Over the uncertainty of the pilots that is .971, and .997 with the earlier run. More replicates sharpen the test and do not favour it: at a true .980 the gate still fails with a chance of at least .995. Only this cell changes. Its two paired gates and its tails keep their limits. The study was not registered before, so the rule of .90 for the whole study binds it.
4. **`mtp-policy-variance` runs complete, as declared.** The committed study passes, and the change moves two pricing contrasts at five decisions. The rest would come out as it is. Still, a targeted rerun needs a design that did not change, and here the rows did. A study read half from old draws and half from new ones has no precedent and would invite doubt. The cost is 264 core-hours, so price it before the launch and keep it under the monthly cap. No further pilots: the first rows come from the committed fits (point 2), the pricing pilots are complete, and for `boundaries_*_p4` use the fits that exist and name their number. There .3% of the fits are flagged, and the mean length is 1.002 against a limit of 1.10. The code asks for exactly 1,000 keys. Let it read the number that the declaration names.
5. **The red test** `test_every_verdict_writer_is_read_by_a_property_module`: a property module must read `x334_gates`. No exemption.
6. **The two repairs of the review**: apply [repair-d1-review.patch](evidence-review/repair-d1-review.patch) with `git am`, merge main, run the static tier, then push once.

## What a fair declaration says

- Laws, learners, limits, floors, seeds and counts as in the plan, with one count changed (point 3), and the reason for it.
- Which fits the chance rests on, by source and number, with the unlucky pilots in the pool and named.
- That the hazard contrast covers about .942 at 2,000 subjects, and that its gate at the rung is a floor of .90 and claims no more.
- That one fit in about 2,800 at 8,000 subjects is refused by the library (`HeldCellError`), and how the study counts it.
- For each study the joint chance. For `correlated-contrast-interval` it must reach .90. The other two are reruns and keep their declared sizes ([studies.md](../../guide/studies.md)), so their joint is printed and does not change a size.
- The seeds of the studies stay unused. The roots 33419291 (pilots) and 33419791 (this review) are spent.

A chance under .90 for `correlated-contrast-interval`, or a gate under .90 in a rerun after points 1 and 2, comes back here before any change.
