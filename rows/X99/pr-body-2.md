## Summary

Adds the pre-node stage of `BlipProjection` (X99, part 2). With this stage, a declared node with censoring before it is projected over the law with that censoring prevented. PR 1 refused that case as `implementation_gap`, and that refusal is removed.

- `longitudinal/_prefix.py`:
  - `fit_prefix_retention` fits the full panel's censoring mechanism through the shipped `_retention_factor`, cross-fitted on the outer split and bounded by `g_bounds`.
  - `target_prefix` is the stage-B TMLE of the means of `F = (w phi gamma, vech(w phi phi'))`.
  - Fold-wise initial regressions start from `MSMRegimenFit.fold_first`. They read the unwindowed `full_history_design`, scale by the fold's own training range, and are stitched from the held-out predictions.
  - One pooled stacked logistic fluctuation per earlier node, with loss weight `w_obs / pi_bar_s`, a padded scaling range and clipped initials.
  - The stage-B part of the influence curve.
- `longitudinal/blip.py`:
  - Stage A projects with `kappa = 1 / pi_bar_{t-1}` in the working-model weight only, so its learners never read it.
  - The curve is formed on the full panel.
  - The inner LTMLE takes the full panel's outcome range when it fits in sample.
  - The result carries `prefix_fits` and `retention`.
  - The pre-node estimate of `M_t` takes the shipped rank rule and refuses as `invalid_declaration` naming the node.
- Reports:
  - `score_report` gains a `stage` column and the stage-B scores.
  - `nuisance_report` gives `{"stage_a", "pre_node"}` per node, with clipped shares, the regressed components and the retention and stage-B learner diagnostics.
  - `support_report` adds the smallest retention.
  - The assessment warns on a retention at the `g_bounds` floor and on a failed pre-node Super Learner candidate.
- The sweep gains a censored blip kind. The end-to-end test now fits the censored panel.

## Tests

`tests/unit/test_blip_projection_prefix.py` holds B1/B2 on law Q and the mutations M9-M11, plus:

- B8: the reduction to the sample mean and the shipped curve.
- B11: the pre-node branches, the closed-form remainder with the retention, the stage-B regressions and stage A all wrong and its rate, and the unpadded-clip control.
- A mean-zero curve at a nonzero stage-B fluctuation, with controls that read the curve off the untargeted values.
- M14 and M15, each with its law gap asserted against its floor.
- B18 and M13, with a second control that reads the sub-panel's renormalised weights.
- B19 and M16 on law Mk4.

`tests/unit/test_blip_projection_stack.py` adds:

- B13 stage B: fold purity of the pre-node fits under probability weights with GLMs and under uniform weights with a lasso, a held-out extreme that moves the pooled range but not a fold's fits, and controls M18 and M19.
- The pooled score against fold-local targeting.
- The reports and the assessment rows.

`tests/unit/test_blip_projection_refusals.py` adds the singular pre-node `M_t`.

`tests/discrete_law_blip.py` computes every gap without importing `cleverly`.

Docs-waiver: docs/technical-reference/longitudinal-tmle.md: no LTMLE behaviour changes; the retention reuses the shipped mechanism fit unchanged
Docs-waiver: docs/user-guide/data-design.md: the known-mechanism slice is internal to the sub-panel and changes no declaration
Docs-waiver: docs/user-guide/longitudinal-plans.md: no plan, regimen or LTMLE output changes
Docs-waiver: docs/user-guide/longitudinal.md: no LTMLE behaviour changes; the estimator is in the estimators guide
Docs-waiver: docs/user-guide/results-assessment.md: the reports keep the blip family's assessment rows; only their payloads grow
