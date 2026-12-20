# R · X151-F6 worker preflight

**GO for the excluded pilot only, subject to dispatch checks below. HOLD main and recovery.** Static review at plans f169cff412f7ee04363610fc7d7d4dee1651fcdd, library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. No executed fixtures, fits, numerical analysis or live infrastructure checks. [Assignment](../briefs/R-F6-worker.md) and [design review](R-F6-design.md) govern.

## Dispatch conditions

* The coordinator must verify the **plans** sparse checkout includes the whole audit directory plus at least the following directories at the reviewed SHA before dispatch. The [dispatcher](../briefs/short.sh) configures only the library checkout. An audit-only checkout fails during imports, before the worker can check the source hashes.

  - rows/X151/fixes/F1/d1 including truths.json
  - rows/X151/fixes/F1/screen including rank6.py
  - rows/X151/studies/S1-cluster-mass including _law.py

  Including all of rows/X151 as specified is sufficient. Keep R-primary-main.md in the audit checkout because shared provenance reads it. Check clean pinned sources, empty output stage, no restore variables, fresh private destination, no prior or concurrent launch, live reservation, spend, fleet and remaining setup/cleanup time. If the launcher cannot supply these paths, hold before starting. Only the pilot command in the assignment is eligible for coordinator release.
* [Adapter](../probes/R/f6_worker.py) enforces the two ordered tokens, budget and stage. The [supervisor](../briefs/R_worker.py) schedules one full seven-chunk window per cell with separate verification and summary. The [driver](../probes/R/f6.py) requests a fresh process per singleton pilot task. Only indices 100000 through 100006 per cell qualify. Verify child-inclusive RSS, timing, immutable uploads, environment and exit receipts. The pilot cannot time the full bootstrap or measure steady-state reuse directly. Retain conservative allowances when repricing.

## Reconstruction and measurement

* I accept the separately disclosed [discarded-count reconstruction](../probes/R/f6_sample.py). The pin has n_clusters and estimand_floor, lacks floor_count (src/cleverly/inference/influence.py:1754–1781). [D1](../../../rows/X151/fixes/F1/d1/d1.py#L207-L230) uses the missing attribute solely for lib_J in both branches. [cand5](../../../rows/X151/fixes/F1/screen/cand5.py) never consumes that field. The view selects D1's fallback only after the original attribute failure matches both name and object. It delegates every other read. The single fit returns unchanged, hooks are restored in finally, and subsequent archive failures preserve observed public outputs. Retain the exact exception evidence. Describe this as reconstruction of the named statistic with archived inputs.
* Source checks cover the imported modules, their origins and committed bytes. The independent draw matches the archived RNG order and logistic round trip, compares all input columns and dtypes before fit and verifies the seed and count on read. Both truth integrations, the shared unconditional means and fixed ATT identity are checked. The archived all-row V3 is independently checked against direct cluster sums. The public check reads the issued SE, scale and inference status, uses treated shares for ATT and applies the variance multiplier.
* [Reader](../probes/R/f6_stats.py) separates archive success, issuance and intersections. Invalid values and recorded anomalies hold interpretation. Withholding also holds the affected key, even if the historical statistic exists. Pilot summaries skip empirical ratios and coverage. The fixtures target wrong centring and multiplier, arithmetic averaging, population SD, mask errors, strict tail separation, malformed records, wrong pin, duplicate or missing indices, replacement, restore authentication and selection of missing chunks. Production resampling and SE mutations remain unexercised by the pilot.

## Acceptance gate

Inspect all 14 attempts and 56 key records, including all four expected discarded-count messages per successful attempt. Investigate any departure, even zero adaptations, which the schema permits. Check each summary for holds, archive errors, problems, incomplete metadata, status anomalies and variance disagreements. A zero process exit alone permits none of these to be ignored. Require backup and digest reconciliation, independent pilot acceptance, repricing and a new coordinator release before main. A pilot commit string in the worker is only a format check. The coordinator must authenticate the actual evidence. Keep main inference and any recovery outside this clearance.
