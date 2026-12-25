# X332: design review of `learned-rule-fold-covariance`

Fresh session, cleverly-tmle `12e180de`, before any run. **No blocker.** The review recomputed seven
truths by another route (weights, both strata, clusters, a level, a constant effect, and the
20-covariate linear rule), fitted all 27 settings, checked both controls on 75 draws (the curve alone
covers .80 to .85; the squared-transfer SE is 1.42 times the reported one), and checked that
`PROPERTY_RULES` and the verdicts agree on synthetic rows of all 92 cells.

| finding | severity | answer |
| --- | --- | --- |
| 1. A pilot of 4,000 draws leaves a summed chance to miss of .25 to .36 from its own error | should-fix | the settings nearest the floor take 12,000 draws, the others 8,000, EP 1,500 |
| 2. One failing draw stops the pilot for good; parts of different code would mix | should-fix | failures are counted per cell; every part names the code it ran |
| 3. "More draws by the declared rule" (plan section 5) has no rule | should-fix | no draws are added to a finished run: an SE-ratio interval that straddles its band makes the term wait. Stricter than the plan |
| `clusters_30` has 1,020 rows, not 2,000 | nit | kept, 34 rows a cluster as in `learned-rule-compositions`; the record says so |
| `stacked` equals the fold-evaluated estimate at equal folds | nit | the evidence page says that the stacked fold weights rest on unit tests |
| a reported contrast below the floor costs a support row, and no code lists it | nit | `losing_contrasts` |
| the primary's interval was rebuilt as 1.96 SE | nit | the package's own limits |
| the weighted truth is off by 3e-6 at the jump of the weight | nit | noted in the law |

For the sizing: `contrast()` and the reported contrast nearly repeat each other (148 of 150 readings
agree), so their joint chance is not the sum. The 20-covariate value may need more declared draws or
the conservative reading (its SE ratio read 1.04 to 1.06).
