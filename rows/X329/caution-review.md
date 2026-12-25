# X329: review of the fixes and the caution

Range: cleverly-tmle `6c2842cc..d73cb5bb`. No blocker, 2 major, 7 minor, 2 nits. The reviewer compared 136 estimates at both commits: no estimate, standard error or interval moved.

| # | finding | severity | answer |
| --- | --- | --- | --- |
| 1 | The warning fires on small samples with a balanced rule (22 of 40 fits at n = 100), because it counts followers and not the share the rule gives | major | fixed: it reads the assigned share, at most 5% |
| 2 | The omitted-variable and robustness summaries do not print the caution | major | fixed; the unreachable E-value branch is gone |
| 3 | The note reads the followers' treatment, not the rule's | minor | fixed with 1 |
| 4 | The direction (too high) comes from S5 alone; the few S4 draws lean the other way | minor | said in the docs |
| 5 | `reading-output.md` omits the new marks | minor | fixed |
| 6 | The docs do not say that contrasts and in-sample fits carry no condition | minor | fixed |
| 7 | Combining two records can drop the rate sentence | minor | fixed, with a test |
| 8 | Five mutations survive the tests | minor | the by-arm code is gone; new tests cover the optimal rule, repeats, strata and weights |
| 9 | No test asserts a label on a fit with unequal small folds | minor | not added: the parity test fails when the caller drops the weights, and the count is tested by hand |
| 10, 11 | wording | nit | fixed |
