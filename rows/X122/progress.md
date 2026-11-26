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
- 2026-11-26: part (f) learned rule over two decisions, cloud thread "Deliver X122 part (f)". Plan `plan-f.md` rev 2 after Opus medium review (`plan-f-review.md`, all findings adopted). Implementation: `docs/examples/two-decision-rules.ipynb` on the exact `learned-regimen-ltmle` law (n=2,000, 10 folds, declared learners), `cleverly.datasets.two_decisions` (`make_two_decision_rules`, `TWO_DECISION_COLUMNS`, `two_decision_rules_protocol`, `learned_regimen_truth`), tests and callback. Implementation review (`impl-review-f.md`) and reader review (`reader-review-f.md`: accuracy review two rounds, three persona rounds, quiz correct each round; open flags are method limits, reported with a recommendation to accept). cleverly-tmle #856 opened.
- 2026-11-26: part (c) sampling-weights tutorial: plan (`plan-c.md`, rev 1-3), plan review (`plan-review-c.md`), reader key (`reader-key-c.md`), implementation and accuracy reviews with remediation (`impl-review-c.md`), reader rounds 2-3 passed. Code: cleverly-tmle #857.
- 2026-11-26: part (b) subgroup-effects tutorial, cloud thread "Deliver next docs review rows": plan `plan-b.md`, plan review (`reviews/plan-b-review.md`, B1-B3 applied: seed 100 pinned, sweep log, direct-effect gap), implementation review (`reviews/impl-b-review.md`, three blocking statements fixed). Code: cleverly-tmle #861 merged (new `docs/examples/subgroup-effects.ipynb`, `cleverly.datasets.make_home_support`, and held-out curve checks now run on a text group column). Part (b) DONE.
