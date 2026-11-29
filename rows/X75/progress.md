# X75 progress

## Current state

Plan rev 5 at `rows/X75/plan.md`. Implementation on cleverly-tmle branch `claude/project-thread-8g37jr` at `d9066e9`; implementation review clean at round 2 (`impl-review-2.md`). S1 is being declared in its own thread on its own branch; S2 is being declared in this thread.

## Entries

One dated entry per step, newest last.

- 2026-11-29: row opened.
- 2026-11-29: source audit and plan rev 1 (thread "Plan X75 data-tuned policy extensions"). Probes on cleverly-tmle `197a7f5c`: a missing continuous treatment is refused upstream as not identified, so part (c) narrows to the missing outcome; the point fold-average already accepts the targeting options; `repeats` above 1 on a longitudinal tuned fit names X75 and joins as part (g).
- 2026-11-29: plan review of rev 1 (`plan-review.md`): amend then implement, 1 blocker (R-b3 hides the atom term on a one-atom law), 6 major. Rev 2 adopts every blocker and major.
- 2026-11-29: repeat review of rev 2 (`plan-review-2.md`): amend then implement, 1 blocker (DoseQuantile term 2 had a zero bandwidth and a self-check), 3 major (fold-average truth-control power, the FittedPolicy caller list, component-atom witnesses). Rev 3 adopts every item; probes found that `simulated_confounding` errors on the shipped tuned fit, which rev 3 fixes in scope.
- 2026-11-29: repeat review of rev 3 (`plan-review-3.md`): amend then implement, 0 blocker, 2 major (the regimen gate and point preview kept tuner-only; post-fit readers had no stored fold maps). Rev 4 adopts every item, storing fold maps on `PolicySet.fold_policies`.
- 2026-11-29: repeat review of rev 4 (`plan-review-4.md`): implement, 0 blocker, 0 major, 5 minor, 3 nit; rev 5 folds in all of them. Plan review done.
- 2026-11-29: implementation on cleverly-tmle `claude/project-thread-8g37jr` (`3d249d5`, `4ff557b`, `7e70a6d`, `4acd4a9`): parts (a) to (g), FittedPolicy, ten sweep kinds, plot matrix, docs. Deviation: `simulated_confounding` on a dose with declared atoms refuses a moved treatment before work (X66 part (m), new), because the latent shift spreads each atom's mass and every such cell failed.
- 2026-11-29: implementation review 1 (`impl-review.md`): 12 findings, all fixed in `63e771e`. Round 2 (`impl-review-2.md`): clean, 0 blocker, 0 major, 1 minor (IR2-1, the missing-outcome confounding cell not pinned to a refit), fixed in `d9066e9`. Out of scope, noted for the coordinator: the longitudinal support key ignores declared atoms at an untuned node, as it did for declared caps before X75.
