# X340: answers to plan review 4

Findings of [plan-review-4.md](plan-review-4.md), answered in [plan.md](plan.md) rev 6. The prototype is on the cleverly-tmle branch `claude/project-thread-qairtg`.

| finding | answer | where |
| --- | --- | --- |
| 1, blocker: the pooled share can hide a thin cell | A 0 is read as the smaller of the pooled share and the prediction of the same learner fitted on every row. The learner alone, as the review tried it, fails with deep trees: it shows 110 of 160 draws, which cover .755 against .927 | section 2, rejected alternatives, section 5a |
| 2, major: Z1 is blind and underpowered | Z1a and Z1b read the paired difference to the in-sample unclipped fit, with their pass probabilities. Z2 is the law of the review | section 5 |
| 3, major: numbers that speak against the share | All configurations are in one table, with every reading, the unclipped fit on the same draws, and the shown raw-0 draws alone | section 5a |
| 4, major: the evidence for the model check | The claim is corrected. The biased law was measured: 7 of 760 true models rejected at 5%. The condition stays, and the docs page states the limit | finding 11, section 3 |
| 5, minor: what "withheld" counts | Two counts in the table, and the note that the rows are not independent | section 5a |
| 6, minor: the list of study modules | Each module that raised in the census logs now reads the plug-in interval | section 5, code |
| 7, minor: missing tests | Two cells in one pool, a 0 at a second visit, an off-plan 0, a 0 after the event, a trimmed fit, a mixed node on the density route | section 4, test 8, code |
