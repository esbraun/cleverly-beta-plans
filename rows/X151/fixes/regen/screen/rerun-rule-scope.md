# R3: the consolidated re-run under the rerun rule

2026-12-21. Applies the rule (plans `guide/studies.md`; cleverly-tmle `method-benchmarking.md`, "When a study
reruns") to the consolidated re-run (`rows/X151/fixes/regen/screen/plan.md`, dry pass
`dry/combined-classified.json`: 126 of 204 studies "rerun"). A byte that differs on replay is no
longer a reason, so the replay no longer selects the run.

| set (screen plan / inventory) | class | why |
| --- | --- | --- |
| `MUST` red-key studies of `CLAIMS["X151-F5"]` (few-cluster-point-estimands, few-cluster-arm-means, few-cluster-floor-tmle, few-cluster-floor-stacked, few-cluster-fold-variance, canonical-stratified-drtmle, both case-control-known-prevalence, clustered-unequal-cvtmle, ctmle-oat-per-arm-parametric, learner-assessment-point, learner-assessment-reassignment, stacked-mar-arm-indexed-cvtmle, adaptive-iptw-pairing), about 1,260 core-h | rerun (fix) | X151 F5 is chosen to fix their red keys |
| main's pending rows `two_phase_tmle`, `ltmle_few_cluster` | rerun (invalidated) | the leverage and cluster corrections are first-order in the regime they gate (RERUN-RULE R3 for #1232, plans #1885, archived) |
| X151 F1-only few-cluster studies (`few_cluster_floor_ltmle`, `few_cluster_arm_means_ltmle`, `few_cluster_crossfit_ltmle`, `few-cluster-confirm`) and `continuous_time_longitudinal` (its pending row is gone from main; X151 dropped it, `../rerun-9.md`) | rerun if X151 names a red key or a first-order move it fixes; otherwise stands | X151 decides in its library PR, under the rule |
| `few_cluster_adaptive_learners` (376 core-h) | stands | `reporting`, licenses no label |
| `omitted_variable_bound`, `omitted_variable_bound_plugin`, `riesz_weak_overlap`, `riesz_point` ("unconditional") | stands, unless X151 shows a verdict at risk | the OVB replay at K = 2 was equal; the Riesz SE moves are not shown to threaten a verdict. "Unconditional" is not a reason |
| the other X151 directories (about 60, about 390 core-h; e.g. `lmtp_clustered_ltmle` SE 0.040561 to 0.040641) | stands | can-move only. X151 may promote a study whose committed margin is thin enough that a probe projects a fail |
| about 57 interval-scale and S2/S2b studies stale at main | stands | RERUN-RULE R3 for #1232 (plans #1885, archived) |
| S2b/S3 replay failures (`canonical-ctmle-sequences`, `ctmle-oat-per-arm*` KeyError, timeouts) | unaffected | replay-tool or schema issues, not evidence about a verdict |
| audit rows X184-X309 (M and C classes of `audit-map.md`) | each row classifies its own studies under the rule in its PR | M means "can move", which is no longer a reason |

What goes away: the final replay at C, the `hunks` audit, the A/A replay and the controls of
screen plan section 3, and the wait for every M row before the run. The run is the `rerun pending`
rows plus the fix targets above, about 1,300-1,500 core-h, and it can start once X151's library
PR merges. Rows that land later with a reason to rerun own their own reruns, or join a later
wave.
