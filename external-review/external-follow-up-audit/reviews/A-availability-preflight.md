# A availability preflight

**HOLD the combined dispatch** at plans `83307ce065439604534a84f0b0062186da42979a` against library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Static review only.

## Required correction

In probes/A/availability.py, visit_data assigns independent Y1 and Y2 to the two rows of one person, and panel declares LongPanel(outcome="Y"). The pinned longitudinal/panel.py unit-level reader rejects conflicting observed values for one person. This would produce an outer declaration error instead of the intended panel comparison. Use the same Y2 on both visits or leave Y missing at the first visit and supply Y2 at the second. Keep the varying L and A. The separate wide repeated-outcome cases already exercise Y1 and Y2. Recheck the corrected revision before launch.

## Remaining checks

- The 28 runtime cases separate construction, normalization and planning, including invalid budget and unchanged-axis controls. The map has 68 declarations plus nine other cases. Check 30 and 79 JSON lines per installation. An expected negative declaration needs its specific reason inspected even if caught successfully.
- The twelve names agree with study.py's constructor map. MethodAvailabilities exposes method, available, only, reason_code and reason. The contextual refusal prefix, five codes, plan rows and counts, ranking planner without keep_fits and 14 chart exports match pinned source. Refusal field perturbations matter only after the original agrees. A typed default refusal alone cannot validate an only restriction. Read the condition and remedy plan. Signatures and the static registry cannot establish fitted behavior.
- Existing narration identities have different study.py and methods.py hashes but matching riesz/adapters.py and the same reported version. Compare to each installation's own identity and resolve dependency differences. The pinned guides establish pin scope only. The runtime contrast cannot establish a released documentation promise or actual resource enforcement.
- The dispatcher includes the guide subtree, separate interpreters, isolated mode, single-thread limits, group cleanup and 3 GiB stop. The 120 and 480 second limits per pair member fit the 20-minute nominal total. The profile sentinel and stop path cover named Python entries on the calling thread. Status 2 with an end record permits collecting independent packets but fails final acceptance. Review nested errors, mutations, controls and packet integrity regardless of status.

## Corrected revision

**GO for a-availability at `08a3a838885d75a27ee31491f15b45b8c9bc92cc`.** Static recheck confirmed that both visits use the same person's Y2, preserving the distinct treatment and covariate histories. This resolves the initial hold. The brief and availability dispatch are unchanged. All checks above still apply.
