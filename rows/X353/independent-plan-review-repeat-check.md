# X353: check of the second round of the plan challenge

Checked by the plan's own session, against cleverly-tmle `3447345d`. The report is [independent-plan-review-repeat.md](independent-plan-review-repeat.md) (`3e94af6d`). Its scripts were read and rerun with the prototype of rev 7. Every finding is confirmed at the reviewer's severity, and none is disputed.

| finding | verdict | what rev 7 does |
| --- | --- | --- |
| Blocker: the added variance lifts a withheld status | **confirmed**. Also on a law of the plan's own pilots: seed 330017, 1 of 1,800 estimates. The rule in question is X355's (unseen treatment histories), not X340's, whose reach reads the influence curve alone | adopted: that rule reads the shipped variance, in the fit and in contrasts built later (2.2, code item 7a, T9). A search of `src/cleverly` for every reader of a finished variance found these two places only. The cells without a follower, which caused the reported case, are gone |
| Its second part: T9, the two band routines, the default matrix | confirmed for rev 6 | obsolete: the same estimates carry a node record as today, so band, matrix and bootstrap do not change. T9 pins that |
| Major: X347's cells lack the new fields | **confirmed**, the `KeyError` is reproduced | the fields default to `None`, which means today's loading. Those intervals are withheld, so a reach there has no reader (2.2, code items 1 and 3, T7). The reviewer's repair, mass and order for the whole node, would also work and needs more code |
| Major: the argument for clusters claims too much | **confirmed**: .0449 against .0361 at a probability of .030 | the condition is stated with the numbers of $m\hat h(m)$ and the example; clipping is outside the claim; $\lvert C_u\rvert$ is defined as a sum of absolute values; the sentence on the row cuts is gone (2.2, T5). The random laws now hold groups of one or two clusters: worst miss .027 in 28,792. The wide envelope of .137 is not taken |
| Major: no gate on the cost | **confirmed** | a ceiling of 2 on the mean standard error over the SD in all six cells with a gain leg, static among them. It rejects the tenfold loading in every resample. All pilots ran again with the statuses of main. X355 withholds 3.8% of the old primary, so the primary has a new law |
| Minor: T5 mixes the row reach with the standard error; one row a cluster | confirmed | both corrected in 2.2 and T5 |
| Minor: reader texts | confirmed | the docstring of `covariance` names its refusal (code item 8). The text on empty paths is not needed any more |

**Simpler than rev 6.** The cell without a follower (item 5 of section 1) is taken out. X355 reached main after rev 6 and withholds most of these estimates. The 27 of the pilots that it shows with a positive unseen share all cover without any added variance.

## Fresh check of the fixes

By a session that wrote neither the plan nor the challenge, on rev 7 at `0ca7290b`. **The blocker is closed, and so are the three majors.** New: 0 blockers, 0 majors, 9 minors, all text or one line for the build.

It followed every reader of a finished variance, standard error or node record in the library. Only the two places that the plan names set a status from it. With the cut-off forced between today's and the new standard error, no status moved on five variance routes when both places read today's variance, and it did when they read the new one. The 79 tests of the unseen-history rule pass under the prototype. It repeated the numbers for clusters and every number of the study table.

| minor | answer |
| --- | --- |
| 1 the prototype left out the second place | patched in `proto7.py` |
| 2 code item 7a could miss linearized replicate weights | item 7a names every branch; T9 runs all routes |
| 3 other readers of the wider standard error | named in section 6 |
| 4 `test_t1_review` would go red: the two algorithms print unequal diagnostics at a limit | an iterated-mean fit whose estimate is 0 or 1 keeps the shipped loading (2.2, code item 4, T7) |
| 5 the ceiling lacked its scale and method | given; it passes at most 1.5 to 3.25 times the added standard error |
| 6 wrong reasons for withheld estimates | corrected: truncation as well as X355, by status |
| 7 the status check of the study could not fail | the driver judges the status again from separately computed loadings |
| 8 the price for the user was out of date | corrected, with `static_late` (4.7 times) |
| 9 stale lines in `row.md`, `progress.md` and a table | corrected |
