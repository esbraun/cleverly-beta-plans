# X330 part B: implementation review

2026-12-25, in a fresh context, of `tests/unit/test_support_scope_sources.py`. Verdict: changes requested. No blocker, 2 major,
7 minor, 4 nits. The reviewer checked every value of `KNOWN` against the studies, and all are true.

| finding | severity | what | answer |
| --- | --- | --- | --- |
| 1 | major | the ratio check chose its rows by the `derived` kind, so a row that loses the kind went unseen | the rows come from their outcome and interval. A test removes the kind from `T08` and still finds what its study measured |
| 2 | major | a ratio cell counted for every row that its fits read | when a fit reads several rows, the cell counts for the rows that name it |
| 3 | minor | the bootstrap check read only the studies that a bootstrap row cites | it reads every cited study |
| 4 | minor | the restricted-mean check did not tell a level from a difference, or a Wald interval from a percentile one | it compares row, interval and statistic |
| 5 | minor | a red ratio cell passed with no check | `test_support_dispositions.py` already requires the exact limit in the row, and the docstring says so |
| 6 | minor | the longitudinal `derived` kind is not compared, and nothing said so | the docstring says so. A longitudinal ratio is a target, and `test_measured_target_inventory.py` compares targets |
| 7 | minor | the policy-map check chose its rows by the table under test | the rows come from the rule of `test_policy_map_label.py` |
| 8 | minor | the second pass over a study hid its error, and no test reached it | no study needs a second pass, so it is gone. A missing cell now shows the study's own error |
| 9 | minor | rows with no declared targets were skipped in silence | the three rows are named, and any other fails |
| 10 to 13 | nit | wording, and what other tests check | adopted |

## Repeat review of the fixes

2026-12-25, in a fresh context. Verdict: ready after listed fixes. No blocker, no major. Every attribution of a ratio cell to a
row was printed and is right.

| finding | severity | what | answer |
| --- | --- | --- | --- |
| 1 | minor | the test of the lost `derived` kind also passed with the old choice of rows | the test changes the registry that the check reads. It fails with the old choice |
| 2 | minor | the check that a red ratio's row has a limit accepted any limit | removed, see finding 5 above |
| 3 | minor | X342 gave `G08.cross_fitted` an effect that it does not have | corrected in [the findings](../X342/findings.md) |
| 4 | nit | a ratio cell whose fit reads no row was dropped in silence | the 8 cells are named, and any other fails |
| 5 | nit | the three rows with no targets could go stale | the test fails when one of them declares targets |
| 6 | nit | the effects of `C11.binary` and `T12` were uncertain | settled by fits, and recorded in X342 |
