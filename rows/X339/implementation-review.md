# X339 implementation review

Verdict: ready to merge after small fixes. No blocker, no major. Check C holds up.

Counts: 0 blockers, 0 majors, 4 minors, 2 nits. Reviewed: 581e1a3a...555522f0.

## Verified, no finding

- Check C against the shipped longitudinal check, 6,000 random designs (6 to 39 clusters of 1 to 11 rows, zero-weight rows, binary, count, site and nearly collinear columns, scales 1e-3 to 1e3, shifts to 50). Of the 3,072 designs with a Gram condition number below 1e10, the two agree on 3,070. On the other 2 the new one fires and the old one does not. The new check never lost a direction that the old one found.
- Shifts: by-row W stays quiet to 9e8. A shifted site term fires to 3e8 and is missed at 9e8, where the 1e-9 spread cut drops the column. A shift of 1e4 already gives a condition number near 1e17, which the fit refuses.
- W + 3e-5 S fires at shifts to 1e7. Column scales from 1e-12 to 1e9 change nothing.
- Arms: a site difference between arms fires from 1e-7 to .1 of W, and is a copy at 2e-8 and below. By-row differences, one arm in float32, and terms that vanish in one arm give the right answer.
- Small clusters: one row per cluster fires, two or three rows with ordinary covariates do not. 30 clusters of 32 rows and three covariates fires, which is right: two dimensions lie within clusters.
- Cost: .36 s for C and .60 s for D at a million rows, one read per retarget.
- The call in `_retarget_detailed`: the composite route replaces data and nuisances together, so arrays and data match. No family and no clusters use `unread()`; strata forward the scope.
- Mutations: 21 run, 13 killed. Killed: C per arm, `_COPY` 1e-4 and 1e-19, within share 1e-4 and 1e-2, zero-weight rows in C, T, A, D dropped, `<` to `<=`, no family guard, no cluster guard, no sparse sentence. One survivor is equivalent (`data` for `prepared`). Two concern the spread filter; I found no accepted fit that they change. `_COPY` 1e-14 also survives; I found no accepted fit that it changes. The other four are m2 to m4.
- ruff, format, mypy, docs_impact with the body, the floor snapshot and the beta-quantile test pass. No Python 3.11 problem seen by reading; only the repo's interpreter was run.
- Not checked: the full suite, the docs build, the census of 1,746 tests and the author's list of 22 mutations.

## Findings

**m1. minor. The "up to 8% of draws, most at 9 clusters" claim is wrong for the recorded study.**
`docs/technical-reference/method-evidence/few-cluster-point-estimands.md:17`, `tests/canonical/reruns-pending.md:31`, the PR body (Evidence), and "92% to 100%" in `src/cleverly/_inference_status.py:544`.
The pilots start at 9 clusters, but the study's `msm_*` and `projection_*` cells also ran at 6, 7 and 8. On the unequal-size laws, `V` and `aV` fall below .75 on these shares of 4,000 draws (SE about .0045):

| clusters | 6 | 7 | 8 | 9 | 10 | 39 |
| --- | --- | --- | --- | --- | --- | --- |
| share | .090 | .084 | .084 | .072 | .071 | .012 |

A second set of 3,000 draws gave .088 at 6 and .085 at 9. So the most is about 9%, at the lowest counts. No verdict moves.
Fix: write "about 9% of draws at most, at the lowest counts" in the three texts, and "about 91% to 100%" in the comment. Script: `/tmp/rev339/six2.py`.

**m2. minor. No test holds the rule that `LTMLE` reads one plan at a time.**
`src/cleverly/longitudinal/_estimand_kinds.py:220`. `inference.md` and the plan state it. Passing all plans side by side, as the point builder does, leaves the 101 selected tests green. That edit would take entries from `LTMLE` models without notice.
Fix: one longitudinal case with a term `W1 + .1 * plan * S` that keeps its entry.

**m3. minor. No test holds the observation weights in check D of a point fit.**
`src/cleverly/estimators/_estimand_kinds.py:345`. Replacing `observation` by ones in `cluster_shares` passes every selected test. The docs say that the share is measured against the observation weights. On one weighted fit the share of the intercept is 1.18 with them and .89 without.
Fix: one weighted design whose share crosses .75 only when the weights are read.

**m4. minor. Two branches of the summary change are untested, and the PR body describes the change too narrowly.**
`src/cleverly/_summary/_estimates.py:224` and `:234`.
- The sentence is also added under `few_cluster_estimand_plugin`, so a coefficient of the study's own model below its entry prints a new sentence (seen with an entry of 35 at 32 clusters of 10 rows). Restricting the code to the unmeasured status passes every selected test. The body speaks of "the new status" only.
- Returning nothing for the `SPARSE_ARM_UNCOUNTED` case also passes.

Fix: add a case with an entry above 32 to `test_the_floor_status_hides_no_sparse_warning`; test the uncounted branch, or remove it if no coefficient can reach it; and say in the body that both floor statuses gain the sentence.

**n1. nit.** `src/cleverly/_model_scope.py:20`. The comment on `_COPY` explains the cut by the fit's condition number. That bounds a direction within one arm. Between arms no such bound exists, so a site difference of 1e-7 of W fires C on a fit that it cannot affect. Fix: one clause in the comment.

**n2. nit.** `src/cleverly/_model_scope.py:101`. `_loadings` scales each column by its largest entry over all rows, those of weight zero too. A value of 1e7 or more on such a row of a projection fit moves `V` (six of 32 clusters) from 40 to its entry. The interval is withheld there anyway (`few_deciding_units_plugin`), and a working model refuses the design. The arithmetic is older than this change. Fix, if wanted: scale over the rows of positive weight.

## Sibling pattern

`LTMLE` misses a site difference between plans, the gap that the point check closes by reading both arms. The plan leaves it so on purpose and `inference.md` says that the check reads one plan at a time. No finding.

## Remediation

All fixed in cleverly-tmle `9f92801b`. No fix touched the theory, a study or an estimate, so no repeat is due.

| finding | fix |
| --- | --- |
| m1 | "about 9% of draws at most, at the lowest counts" on the page, in the ledger and in the PR body; 91% in the comment |
| m2 | `test_the_terms_are_read_one_plan_at_a_time` |
| m3 | `test_the_share_reads_the_observation_weights` |
| m4 | `test_a_coefficient_below_its_entry_keeps_the_sparse_warning`, and the PR body names both statuses |
| n1 | one clause in the comment |
| n2 | the loadings scale over the rows of positive weight, `test_a_row_of_no_weight_sets_no_scale` |

Five more mutations, one for each of m2 to m4 (two) and n2, fail their test.
