# X330 part B: implementation review

2026-12-25, in a fresh context, of `tests/unit/test_support_scope_sources.py`. Verdict: changes requested. No blocker, 2 major,
7 minor, 4 nits. The reviewer checked every value of `KNOWN` against the studies, and all are true.

| finding | severity | what | answer |
| --- | --- | --- | --- |
| 1 | major | the ratio check chose its rows by the `derived` kind, so a row that loses the kind went unseen | the rows come from their outcome and interval. A test removes the kind from `T08` |
| 2 | major | a ratio cell counted for every row that its fits read | when a fit reads several rows, the cell counts for the rows that name it |
| 3 | minor | the bootstrap check read only the studies that a bootstrap row cites | it reads every cited study |
| 4 | minor | the restricted-mean check did not tell a level from a difference, or a Wald interval from a percentile one | it compares row, interval and statistic |
| 5 | minor | a red ratio cell passed with no check | its row must state a limit |
| 6 | minor | the longitudinal `derived` kind is not compared, and nothing said so | the docstring says so. A longitudinal ratio is a target, and `test_measured_target_inventory.py` compares targets |
| 7 | minor | the policy-map check chose its rows by the table under test | the rows come from the rule of `test_policy_map_label.py` |
| 8 | minor | the second pass over a study hid its error, and no test reached it | no study needs a second pass, so it is gone. A missing cell now shows the study's own error |
| 9 | minor | rows with no declared targets were skipped in silence | the three rows are named, and any other fails |
| 10 to 13 | nit | wording, and what other tests check | adopted |
