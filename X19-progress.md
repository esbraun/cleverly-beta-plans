# X19 progress (cloud thread 790g2z)

Repo branch: esbraun/cleverly-tmle `claude/project-thread-790g2z`, stacked on X4's SDR commits
(fc5f8780..8b9ba864, not yet on main). Base origin/main 287a1fb5 at start.
Bring main in with a merge commit once X4 and X14 merge. Never rebase.

## Facts and decisions

- A3: the plan is reviewed. PLAN-SCREEN-LINEAR-REMAINDER.md lists X19 as "no exposure". The
  one-step IPSI estimator is linear in the EIF; no targeting step, so no linear-remainder issue.
- Stacked on X4 to reuse `fit_fold_mechanisms` and the training-fold recursion pattern of `sdr.py`.
- Deviation: `IPSI` and `ipsi` are exported from `cleverly.longitudinal` only, not top-level
  `cleverly`, because `LTMLE` and `SDR` are not top-level either.

## Log

- [x] Engine (commit 2eb755b5): regimen.py tilt nodes (`Plan.tilt_deltas`, `with_tilts`,
  `refuse_multi_arm_tilt_node`, `tilt_mix_message`), ipsi.py (weights, recursion, fold jobs,
  `_finish`), estimator.py `IPSI` class + `ipsi()`, LTMLE translation of known tilts (R1 refusal
  otherwise), SDR R2 refusal, methods.py refusal texts R1/R2/R5/R8, msm.py ipsi R7 text.
  Smoke on make_longitudinal n=400 in sample and 3 folds works.

## Open follow-ups

- describe() line for tilt plans ('o' = odds tilt), not 'd'/"followed it throughout".
- truncation_curve `_consumed_prefixes` counts the tilt-node g; replay only bounded factors.
- preflight_known_mechanisms / _refuse_unidentified_regimens: skip tilt nodes for IPSI.
- Plan 2.7 diagnostics.
- R8 texts in interventions/base.py `_ESTIMATED_DENSITY`, policy.py:172, and
  test_longitudinal_policy_plumbing.py::test_r8_an_estimated_policy_names_x19: point to IPSI.
- scope-and-refusals.md and longitudinal-tmle.md X19 links.
- C (exact laws, T1-T18, M1-M18), D (npcausal adapter, studies S1/S2, queue), F (docs), H (checks, PR).
