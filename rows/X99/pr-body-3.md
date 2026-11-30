## Summary

Extends `BlipProjection` (X99, part 3) to survival, competing-risk and repeated outcomes, with `horizons=` and `eliminate=`. PR 1 refused these as `implementation_gap`; that refusal is removed.

- `longitudinal/blip.py`:
  - A cell is a (level, horizon) pair on a curve outcome. The working-model design is `phi ⊗ 1{horizon = h}` in both blocks, so `alpha` and each `beta` carry one block per horizon and cause, and no coefficient pools horizons.
  - `horizons=` takes nodes counted from one. `None` takes every horizon from each node on. A horizon before a declared node, and `horizons=` on an end-of-study outcome, refuse as `invalid_declaration`, as do malformed entries.
  - `eliminate=` is applied to the prepared panel before any node is fitted. The one-call `blip_projection` takes it too.
  - Names add the horizon and cause through the shipped `_index` infixes: `blip_projection[A2:1.0:L2 @ t=3]`, and `blip_projection[A1:1.0:W, Y @ t=3]` with competing causes. `blip()` and `to_frame()` add `cause` and `horizon` columns, and the summary describes each slot.
- `longitudinal/_prefix.py`:
  - Stage B's scaling range and constant-component rule read the zero target of every unit whose event fell before the node, at any earlier node.
  - The retention fits the competing factor `P(D_s = 0 | H_s, A_s, C_s = 1)` on an eliminated panel, and multiplies it into the censoring factor. `competing_learner` fits it, falling back to `censoring_learner`, then to `treatment_learner`.
  - Stage B on a survival outcome: `F` carries `1{at risk at t}`, so a row whose event fell at `s` is observed after `s` with target zero. The regressions keep those rows, and the targeting and the curve zero them.
- Reports: `nuisance_report`'s `pre_node` records add `competing_learners`, and the assessment's nuisance row reads them. `support_report` and `score_report` cover every cause's fit.

## Tests

`tests/discrete_law_blip.py` adds four laws: V (survival, horizons 2 and 3), R (repeated, horizons 2 and 3), El (an eliminated second cause with node-1 censoring, from `design_numbers.make_el`) and Ec (El with the cause competing). It also adds the curve g-formula, the at-risk stage B, the retention factors, and the M17/M20 gaps (`el_gaps`).

`tests/unit/test_blip_projection_curve.py` (new):

- B1 on V, R, El and Ec, in sample and at five folds. The El truth equals the plan's number.
- B2 on V, R, El and Ec.
- The horizon blocks. Under an initial error that differs by horizon (`1.6 logit + 0.3`) V is exact with a nonzero fluctuation. A design pooled over horizons misses B1 by 0.038.
- M12: keeping the units with an earlier event, with their history filled, fails B1 by 0.0175.
- Stage B on El at a nonzero fluctuation is exact. Dropping the rows whose event fell at the node fails B1.
- M17 and M20. Each law gap is asserted against the 1e-3 floor first. Under branch (ii) each mutated fit misses by exactly the law's gap: +0.0064 and +0.0156 on `A1`. At oracle regressions each moves the curve.
- The competing factor reaches `retention`, `nuisance_report` and the assessment, and falls back to `censoring_learner`.
- El3, El declared at node 3: B1 and B2 with and without events at node 2; with none, at a uniform weight under binomial and Gaussian stage B (the regression for the range fix); the dead-row mutations at node 3 break the curve. Rq (R with censoring at node 1) adds B1 and B2 for a repeated outcome through stage B. The nonzero-fluctuation witnesses run on V, R and Ec (stage A) and El, Ec and El3 (stage B).
- The support key records the outcome kind and the eliminated cause.

`tests/unit/test_blip_subpanel.py` adds B15 on El: the eliminated fit keeps the declared `C1` (`retained`).

`tests/unit/test_blip_projection_refusals.py` replaces the curve-outcome refusals with the horizon refusals, and adds:

- the default horizons per node

`eliminate=` without competing causes raises the shipped `DataError` before any learner, as `LTMLE.fit` does; it is not a `CapabilityError` refusal.

Docs-waiver: docs/technical-reference/longitudinal-tmle.md: no LTMLE behaviour changes; the competing factor reuses the shipped mechanism fit unchanged
Docs-waiver: docs/user-guide/data-design.md: no declaration changes; `eliminate=` and `horizons=` keep their LTMLE meaning
Docs-waiver: docs/user-guide/longitudinal-plans.md: no plan, regimen or LTMLE output changes
Docs-waiver: docs/user-guide/longitudinal.md: no LTMLE behaviour changes; the estimator is in the estimators guide
Docs-waiver: docs/user-guide/results-assessment.md: the blip family's assessment rows are unchanged; only the nuisance payload grows

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4bDttmvjEw1kFXbsUK
