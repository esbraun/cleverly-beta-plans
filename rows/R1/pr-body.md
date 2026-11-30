R1 stage C6: persistence, assessment, plots and docs of `method="riesz_tmle"`.

Claim: every assessment, sensitivity and plot call on a `riesz_tmle` fit either runs on the
quantity the fit stored or refuses with a record that names why, and a direct fit, which has no
treatment model, never reads or reconstructs a propensity. Saved fits round-trip.

Read first: `src/cleverly/riesz/assessment.py`, then `src/cleverly/plotting/_riesz.py`.

- Assessment: refusal records per strategy; the doubly robust second moment on direct fits
  (the plug-in one refused); representer balance; a benchmark refusal when the dropped
  covariates are in a declared dictionary; the bootstrap refused (R-O1).
- Plots: `weights()` draws `|omega|` stage by stage with the Kish effective sample size;
  `overlap()` and the propensity readers refuse a direct fit.
- Bugs: `summary()` of a direct missing-outcome fit crashed in the clipping line and named
  models the fit never fitted.
- Planned fits count the direct penalty solves; the LTMLE no-follower message no longer advises
  an in-sample fit a Riesz fit refuses.
- `cleverly.riesz.Component` is exported.
- Docs: new technical page `riesz-tmle.md`, the Riesz section of scope and refusals and of
  validation methods, roadmap R1 moved to delivered, references pinned to Balkus et al. v2 and
  RieszCML 892c9b0.

Checks: ruff, mypy, the Riesz unit tests, test_sweep_coverage, the plot result matrix,
test_capability_row_sweep -k riesz, tests.prose, nox -s docs.

Studies: the riesz-point, riesz-direct, riesz-regimen and riesz-weak-overlap studies are drafted
separately. No change here moves a fitted number: the edits to `riesz/_refusals.py` and
`riesz/longitudinal.py` change refusal texts, a message and the planned-fit preview only.

Docs-waiver: README.md: the new exports are listed on the API methods page and object index
Docs-waiver: docs/technical-reference/cv-tmle.md: the nuisance container gains a Riesz slot no CV-TMLE fit reads
Docs-waiver: docs/technical-reference/longitudinal-tmle.md: the LTMLE recursion is factored into a hook with identical numbers
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: the TMLE and policy edits add Riesz hooks only; TMLE fits are unchanged
Docs-waiver: docs/user-guide/data-design.md: study.py only replaces the riesz_tmle placeholder refusal with its availability
Docs-waiver: docs/user-guide/estimands.md: the policy edit lets the direct engine evaluate doses without a density
Docs-waiver: docs/user-guide/longitudinal-estimators.md: shipped longitudinal estimators keep their numbers, summaries and plots
Docs-waiver: docs/user-guide/longitudinal-plans.md: shipped longitudinal estimators keep their numbers, summaries and plots
Docs-waiver: docs/user-guide/longitudinal.md: shipped longitudinal estimators keep their numbers; riesz_tmle is covered in capabilities.md
Docs-waiver: docs/user-guide/policies.md: policies keep their meaning; only the direct engine skips the density
