# X237 implementation review 1

Fresh context, Opus 5.6 at medium. Reviewed cleverly-tmle `0417da32` against `4940e26b` and [plan](plan.md) rev 6.

**Verdict:** the rule follows the plan. No blocker. No matched fit with a wrong label, and no registered gated cell that
moves beyond the one the plan names. One major, seven minors, two nits.

| finding | severity | what | remedy |
| --- | --- | --- | --- |
| F1 | major | The check that rows keep their label was mostly vacuous: a captured support case never read its width, and only 8 of 133 cases did. With both limits at 1e-9, 676 of 683 tests of `test_support_rows.py` passed. | `support_cases.capture` records the width and `classification` reads it. `test_design_width_studies.py` fits one replicate of each primary (two slow studies through their rows' cases) and every row's own case, and requires `past` to be false except on `T59`. The `C11` cases draw their study's 1,500 rows. Named checks for `T33`, the full-refit study and the bootstrap intervals of `T49` and `T50`. |
| F2 | minor, gates the merge | The 3-on-40 pair rests on cell 19, which has not run. | The comment names the cell. The PR waits for cell 19 to pass and for its design test to recompute the pair, or the pair is dropped. The learned-rule design now reads its studies' `n`. |
| F3 | minor | The width note replaced the advice that a flexible mechanism still needs. | Both notes print when another learner is not parametric. |
| F4 | minor | The note claimed too many columns for an unread width, and "no validation study" for `T59`. | An unread width has its own text. The other says that the support label does not extend to the interval. |
| F5 | minor | An undeclared learned-rule learner read experimental without its reason. | The text says that the class does not declare its width. |
| F6 | minor | "33.7 clusters" on a sample with 40. | "effective clusters" and "effective rows". |
| F7 | minor | Products of two arm indicators, and their powers, were counted. They are zero or repeats. | Left out when the data has arms. The spline bases of an indicator count one. The count test compares ranks at 2, 3 and 5 arms. |
| F8 | minor | The `T59` text and the refit variance were thinly tested. | Both are read from classified fits. No test reads a fitted BCa interval, because a point fit refuses one. |
| F9 | nit | The jackknife branch is unreachable: every in-sample class refuses it. | Removed. |
| F10 | nit | `moved-labels.md` understated the range of `T59` units. | Corrected to 24 to 100. |

**Checked and found sound** by the reviewer: every branch that `donsker` accepts, all units, the governing ratio, every
route, failure modes, the 14 mutations, each shared-test edit.

# Implementation review 2 (repeat)

Fresh context, Opus 5.6 at medium, on `ba6e4d0a`. F1 and F3 to F10 are fixed; F2 is done apart from its gate. No blocker, no
major, so the loop ends here ([process](../../guide/process.md#repeating-a-review)).

| finding | severity | what | remedy |
| --- | --- | --- | --- |
| G1 | minor | After a `StandardScaler` or a spline, the arm-indicator rule could count below the rank. | A product step after a basis counts the full polynomial of its top degree. After a scaler, it does so when it leaves out low degrees. A second spline counts all its bases. |
| G2 | minor, older | A coarse spline followed by pairwise products counted below its rank (6 against 7). | The same rule. The tests hold five chained pipelines at or above their rank, for a dose, two arms and five arms. |
| G3 | nit | The study check passed silently for eight studies that read no width. | They are pinned by name. |
| G4 | nit | No test that the flexible-learner note is absent when the outcome alone is flexible. | Added. |

# Final review (registration, docs and merged code)

2026-12-23, fresh context, on the head that registered the study. Verdict: merge after fixes. No blocker, one major, six
minor, nits. The reviewer confirmed the numbers against the CSV, the red-cell reading, the shared-test edits (none
weakened), the merge resolution and the behavior. Not checked: papers, the docs build, the fast suite.

| # | finding | remediation |
| --- | --- | --- |
| M1 | five places still said another n or learner of an in-sample learned rule reads supported | `T43`, `T57`, the two study pages and `point-treatment-tmle.md` state the size: fewer than 2,000 rows or more than 6 columns is experimental |
| m1 | `learned-rules.md` called a 10-column example supported | says that it passes the learner check and reads experimental, and why |
| m2 | the study "sets" the limits | it checks them; .02 is from the formula |
| m3 | "22 designs at a limit" | 22 inside or at a limit, 19 at or near one, from 800 rows |
| m4 | the label sentence covered every gated design | 15 designs, and the five that always read experimental are named with the reason |
| m5 | unmeasured uses incomplete | adds a misspecified outcome regression; the two row limits give the .20 cap |
| m6 | a comment said a band states the width once | the comment says when members can each state it |
| nits | a garbled docstring, a missing mechanism, a test comment, long lines | fixed |
