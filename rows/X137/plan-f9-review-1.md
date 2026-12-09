# X137 part 2a plan, review 1

Reviewer: Opus 5.5, medium effort, on `plan-f9-designs.md` rev 1. Verdict: revise. Attribution,
D1 (read-only sharing, `owned()` at every learner entry) and D2's bit identity (plans assign arm
blocks only; mixed nodes ignore the plan; NaN plan values encode the same way) were confirmed
with file:line evidence.

| # | severity | finding | remediation in rev 2 |
| --- | --- | --- | --- |
| 1 | major | The refactor and "materialising PlanRows" tests compare the new `history_design` with itself. | Frozen copy of today's per-block loop plus a hand-built tiny panel as an independent oracle; estimates pinned to hashes recorded on main 98d183c2. |
| 2 | major | Hazard scope unclear: `hazard.py:1469` already shares its observed design; current-level and slot designs differ. | `PlanRows` is a generic arm-block replacement; plan and current-level designs convert; mixed-node slot designs stay, as a residual. |
| 3 | major | `rows(None)` (single-fold `predict_all`) could write into the shared design. | `rows(None)` copies; witness that the observed design stays byte-equal after `rows(None)` then `rows(test)` on a writable design. |
| 4 | major | Guard recheck covers too few families. | Every family D2 reaches (`ltmle`, `sdr`, `ipsi`, the four hazard families) plus the part D cells against `LEARNER_FACTOR`; `Rp` over-count noted. |
| 5 | minor | Empty arm range: `np.hstack([])` raises. | `arm_blocks` returns `np.zeros((n, 0))`; `PlanRows` not built there. |
| 6 | minor | "Skip the overwrite" mutation can pass. | Plans differ inside the window; two more mutations (observed treatment, column offset). |
| 7 | minor | The read-only witness bites only on one fold. | Pinned `Folds.single`; the transient `owned()` copy stated. |
| 8 | minor | `n_jobs > 1` correctness. | Byte-equal estimates at `n_jobs=2` on the process backend. |
| 9 | minor | Unmentioned sites. | Pooled stacks and policy-node outcome designs listed as residuals. |
| 10-12 | nit | D3 is transient; "IPSI-free" unclear; hazard shape mis-stated. | D3 not credited; estimators named; section 0 corrected. |
