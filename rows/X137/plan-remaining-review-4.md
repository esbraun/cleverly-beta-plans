# Review 4 of `plan-remaining.md` (rev 4)

2026-12-24. Plan at plans commit b3994eb6, code at cleverly-tmle eccc61e2. Stage: plan review, narrow repeat. Scope: the
remediation of review 3 (S1, S2, T1, T2, T3) and the text it changed. Nothing else was reviewed. A reading check: nothing
was run.

**Verdict: READY.** 0 blockers, 0 majors, 3 minors. The minors are one-sentence text fixes and need no further review.

## Remediation of review 3

| finding | state | check |
| --- | --- | --- |
| S1 | fixed | `structural_run.py` records each phase's traced peak and, in a separate resident run, the summed peak; `structural_fit.py` fits the constants on the first and the worker share on the second. The plan now does the same. Left over: U1, U2 |
| S2 | fixed | replicates run in each phase with a count above zero, the counts are reported, and the two examples match review 3's counts. Left over: U3 |
| T1 | fixed | `few_cluster_point_estimands` is in `reruns-pending.md`, and `test_a_study_is_never_both_dated_and_pending` excludes a second row |
| T2 | fixed | the permutation is inside each `GLM.fit` call; folds and draws keep their units |
| T3 | fixed | the two sealed cells are the ones named, and each estimator gains a new configuration, listed before any run |

## Minors

- **U1. The identification rule, read literally, fails on harmless constants (2.D2).** "Every constant must be set by a fit
  cell's reading of its own phase" cannot hold for the worker term, which the paragraph above it fits on the resident
  peak. It also fails on a term the linear program sets to zero because another term covers it: the guards that D2
  copies ship such zeros (`DRAW["rows"]`, `DRAW["folds"]`, `BAND["rows"]`, `_structural_memory.py:263-284`). The rule stops
  the part, so nothing passes wrongly. Fix: exempt the worker term (set by a worker cell's resident reading), and say
  that a term with a zero constant is dropped from the model and the fit is run again.
- **U2. The check cells still test only the largest phase (2.D2, section 4).** The fit is now per phase, but the gate reads the
  whole-fit resident peak, which the band sets in a default two-regimen fit at 20k x 50. A check cell there cannot show a
  survival, cause, level or policy term that is too small. Fitting on the phase readings removes most of the risk, so this is
  minor. Each cell is already read in traced mode. Fix: also require that each phase's prediction, before the margin, times
  1.35 is at least that phase's traced peak in every check cell.
- **U3. The new phase rule gives the control no replicates (6).** Replicates run in phases "whose count below is above zero".
  `hazard_multinode` makes no closed-form `_score_block` call (it runs `_path_score_block`), and no `GLM.fit` call was
  found by reading its modules, so the rule selects no phase, while the part E point asks it to be bitwise equal. Fix: say that
  the control runs its ten primary replicates whatever its counts.

No other contradiction was found between the new text and sections 2.D1, 2.D2, 4 and 6.

## Remediation (plan rev 5)

| finding | answer | where |
| --- | --- | --- |
| U1 | adopted | 2.D2 |
| U2 | adopted | 4 |
| U3 | adopted | 6 |
