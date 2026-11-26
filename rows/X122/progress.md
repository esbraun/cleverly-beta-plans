# X122 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: overlap with part (b) taken into X121 (c) (`conditional-effects` notebook, see `rows/X121/plan-c.md` decision 6): that page now ships, under its Go deeper, the TMLE projection coefficients with intervals (cosine on the coupon data, `Additive` with a linear spend term, linear log-ratio on the trial), the heterogeneity test, the band, `modifier_stability`, `assess_score` and the paired `compare=` targeting curve. Part (b) keeps the indicator (categorical) modifier, the logit link if it has one, and the controlled-direct-effect curve, and links `conditional-effects.ipynb` for the rest.
- 2026-11-26: part (d) (`ranking-exposures` tutorial, thread "Write exposure ranking tutorial"):
  plan `plan-d.md` rev 1, Opus review `plan-d-review.md` (0/4/10), rev 2 adopted all. Implemented on
  cleverly-tmle `claude/project-thread-sqe2db`: new law `cleverly.datasets.make_discharge_practices`
  (quadrature truths, 30 tests), the notebook and callback, a 400-draw page probe, docs links.
  Implementation review `impl-d-review.md` (0/3/10) and reader review (answer key
  `answer-key-d.md`, three persona rounds; round 3's flags fixed in the final build, see the
  ledger notes) addressed. Note for X123: `variable_importance` takes no
  `StudyProtocol`, so a ranking records no study description. Code PR cleverly-tmle #855.
