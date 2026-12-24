# X319: fixes of the Codex findings

Source: `external-review/codex-cross-review/X319-verdict.md` (review of `f419db36`). All seven accepted. Fixed in `7afc3a49`.

| # | severity | fix | test that fails without it |
| --- | --- | --- | --- |
| 1 | major | On a saturated projection the cells without a row of a contrasted arm join `DecidingDesign.unread` (`_projection_leverage.empty_cells`), so coefficients, contrasts, curve points and the joint test all read them. The limit in the docs now says that no check exists on another basis. | `test_an_empty_cell_of_a_saturated_projection_withholds_what_reads_it` (six fits, either arm, and a control with both arms) |
| 2 | major | `_joint_reference` whitens and draws over every fitted coefficient, applies the root there and then selects the tested terms. | three new sized designs with a cluster-level factor and an untested intercept; `test_a_reference_of_the_tested_terms_alone_rejects_too_often` holds the old rule as the mutation |
| 3 | minor | Docs state the `n/(n-1)` on rows and the recentring on clusters. | - |
| 4 | minor | A withheld estimate keeps the status it had in `design_status`, and a contrast reads that. | the `turned` coding at 24 clusters, one split and three |
| 5 | major | `_with_score_verdict` no longer labels draws. The report is labelled after the median, as on the default route. | `test_three_draws_of_an_unsolved_score_report_one_label_of_few_rows` |
| 6 | minor | The docs state the condition: `phi / (g_1 g_0)` not in the span of the basis. | - |
| 7 | nit | The dense width test uses 2,000 rows, compares widths and holds 0.5%. | itself |

Design choice 13 of `progress.md` is replaced by fix 1.

For fix 1 the share rule of the other unread directions applies: a combination is withheld when more than 1% of its squared weight over the cells lies on an empty one.
