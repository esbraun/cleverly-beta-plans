Queue after fixes. 1 blocker, 0 should-fix, 0 nits.

| Gated cells touched | Pass probability | Control power | Minimum count | Joint pass probability |
| --- | --- | --- | --- | --- |
| None | N/A | N/A | N/A | N/A |

### Blocker 1. A successful sizing search prevents terminal verification

At library 970ca1e5a8f, drtmle_sparse_support_sizing.py:277-299 returns two projections, at_target and plugin. The first_400_step field holds the first qualifying integer from 800 through 20,000 in increments of 400, or null if none qualifies. In plans 518b0c8f169d, pilot_records.py:207-211 treats every non-null step as a third projection. A synthetic power object passed with null, failed with 4400 ("incomplete summary fields") and passed with a projection substituted for the integer. All 49 possible successful steps would fail. test_pilot_records.py:169,181 uses that incorrect object shape.

Validate first_400_step separately as null or a plain integer in range(800, 20001, 400). Check projection fields only for at_target and plugin. Exercise a valid integer and reject a projection and an off-grid integer. Move the nested L/ATE omission to either real projection. This changes no declaration, draw or threshold.

### Scope and evidence

Reviewed only the summary remediation in 7299b7892778..518b0c8f169d. Compared metrics.py:151-274,329-411 and sizing.py:35-49,85-231,263 onward with the verifier. Both targets, nine groups, arm keys, empty, constant and unresolved scales, W without widths or coverage, Dnegative, DA, sparse diagnostics and the 21 cells per projection otherwise match. The synthetic nested test passed all 11 omission cases. Separate synthetic checks accepted all ten cell shapes at both smoke and pilot sizes. No cloud calls, fits, study runs or draws.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| 1 | Adopted | 98e9318ffde0 verifies a null or in-grid integer for first_400_step. Four offline tests pass, including all 49 allowed numbers and rejection of wrong types and off-grid numbers. No scientific design change. |
