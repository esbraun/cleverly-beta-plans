# X356: independent review of the finished change

**Verdict: merge after the reading of one repair.** Change read: `e49b9c95...c584185d` on `codex/x356`, against [plan](plan.md) rev 5 and the [build report](build-report.md). 0 blockers, 0 majors, 2 minors. Both minors are repaired on cleverly-tmle `claude/project-thread-2l6mc1` at `c9936ea6`, which also has main `edd7cb45` merged in.

## Findings

1. **Minor, repaired (`c9936ea6`). Already on main since X359, found by the hand computation of this review.** `estimators/reduced.py`, declared projection with `reduced_crossfit="pooled"`: the index of every row was moved to its nearest training value before the fits, so fold `k` trained on indices that had been moved for the other folds. X359's rule (section 2) and the technical reference train at each row's own index and move only the index that is read. The moved training index also depends on which held-out rows took the arm. Size, main's form against the repair, 36 draws of 700 rows ([size.py](evidence-review/build/size.py)): linear reduction, median 0.002 and at most 0.016 standard errors; tree, median 0.03 and at most 0.19. Foldwise fits, the default, do not move. In-sample fits with rows of weight zero could move at `c9936ea6`, as the [reading of the repair](repair-reading.md) found, and do not since `ec56c6b3`. These pooled fits read `experimental`, and no registered study uses them. Repair: the fit gets its own design beside the one it predicts at. Test: `test_hand_computed`, whose two pooled cases fail without the repair.
2. **Minor, repaired in the merge.** The two ledger rows of `recorded-before.md` joined X380 and X356 with "and" where each change has its own entry, separated by a semicolon.

## Checked, no finding

- **The rule, against an own implementation** ([own.py](evidence-review/build/own.py), [output](evidence-review/build/own.txt); Gram-Schmidt in long double, own trees, own nearest index, constant declared third, an interaction, weights with zeros, a modifier at 0 ± 1 and at 140 ± 4). In sample, `Q_r` agrees to 2e-15 and the point to 1.2e-12 standard errors. `test_hand_computed` does the same in sample, pooled and foldwise. On the user's columns the same points would move by 0.1 to 1.7 standard errors.
- **Invariance** on 36 fits (declared and estimated, in sample, pooled, foldwise, weighted or not): point within 2.2e-11 standard errors, curve within 3.2e-10.
- **Rank.** `EffectModificationSet.evaluate` refuses a Gram matrix below 1e-10 reciprocal condition, so a design that reaches the transform is far above its cutoff near 1e-11 for the square root. The new `ValueError` is for direct calls.
- **Mutations.** All 11 of the builder fail as required. So do three added here: scales dropped, `gr2` left on the user's columns, and training at the moved index.
- **Registered studies.** An own comparison with main on other draws ([probe.py](evidence-review/build/probe.py)): 177 fits, 1,407 estimates, largest move 1.8e-13 standard errors, no label, status or exit changed.
- **Docs.** The promise, its limits and the condition for the interval match section 1 and 2 of the plan.

## Answers to the builder's points

- *Table 2a.2 names three routes that are refused.* The refusals are right and stay: the delete-one-cluster jackknife, refitted replicates and simulated confounding. The table was wrong. The plan makes no claim that needs them.
- *`qr` reads the bounded index in the estimated form.* Right. X359's merged code does so for a reason stated there, and this row changes only the targets.
- *The probe has 20 draws a cell in place of 200.* Enough. For a reduction that is linear in its target the transform cancels in exact arithmetic, so the probe looks for a missed route or a rounding problem, not for a rate. Every one of the 154 configurations ran, the largest move is six orders below the bar, and 177 fits on other draws agree. More draws would repeat the same identity. No study reruns.

## Checks run

Static tier 12,339 passed. 1,760 related tests passed. Ruff, format, mypy, docs build with warnings as errors, and docs impact are clean.

## The reading of the repair

[repair-reading.md](repair-reading.md): may merge, 0 blockers, 0 majors, 2 minors, both taken in `ec56c6b3`. In sample the fit trains at the index it is read at, as before. `test_training_index` covers both branches and fails without the in-sample one. The docstring no longer promises that pooled fits are unchanged. Only that branch and its test changed, so no further reading is needed, and the hold is lifted.
