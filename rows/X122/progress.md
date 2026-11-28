# X122 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: overlap with part (b) taken into X121 (c) (`conditional-effects` notebook, see `rows/X121/plan-c.md` (archived; at plans commit `f3802104`) decision 6): that page now ships, under its Go deeper, the TMLE projection coefficients with intervals (cosine on the coupon data, `Additive` with a linear spend term, linear log-ratio on the trial), the heterogeneity test, the band, `modifier_stability`, `assess_score` and the paired `compare=` targeting curve. Part (b) keeps the indicator (categorical) modifier, the logit link if it has one, and the controlled-direct-effect curve, and links `conditional-effects.ipynb` for the rest.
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
- 2026-11-26: part (e) plan (`plan-e.md` rev 3) after two Opus plan reviews (`plan-e-review.md`, `plan-e-review-2.md`); the screening lesson was redesigned around the curved confounders (review 1 B1/R1), and the lasso fix gained a scalar `C_` read (B2).
- 2026-11-26: part (e) implemented on cleverly-tmle branch `claude/project-thread-mx4cit`: `docs/examples/learner-choice.ipynb`, its callback, a 200-draw probe (`reviews/notebook-review/probes/learner-choice/`), and the default lasso's scikit-learn 1.9 FutureWarning fix. Implementation review (`impl-review-e.md`): 0 blockers, 0 majors, 4 minors (all fixed: version-guarded `use_legacy_attributes`, `l1_ratio_` recorded, callback checks candidate classes and `clip`, the dropdown says the drop counts come from the all-rows screen).
- 2026-11-26: part (e) reader review, three rounds (`reader-review-e.md`, accuracy reviews 1 to 3): mechanical report passes (1,983 words), quiz correct every round, accuracy ends with no open finding; flags retained after three rounds are listed with reasons in the review record and the PR body.
- 2026-11-26: part (e) PR cleverly-tmle #862 opened after #859 (index counts) merged.
- 2026-11-26: part (e) cleverly-tmle #862 merged (19:06Z); main CI watched after the merge.
- 2026-11-28: part (a) exact event times tutorial, thread "Write X122 exact-time tutorial". Plan
  `plan-a.md` rev 2 after Opus medium review (`plan-a-review.md`, 2/5/9/4, all adopted).
  Implemented: `docs/examples/exact-event-times.ipynb`, `cleverly.datasets.exact_times` (the
  `plots` law moved into a generator with quadrature truths), callback, a 100-draw probe, and a fix
  found on the way: continuous-time study fits now record provenance, the protocol fingerprint and
  `run_id`. Implementation review (12 findings) and reader review (`answer-key-a.md`: two accuracy
  rounds, three persona rounds, quiz correct in rounds 2 and 3; round 3's flags and the final
  accuracy findings fixed in the final build, see the ledger notes). The bootstrap lesson waits on
  the X6 (d) studies (hook in the callback and in roadmap X6 (d)). With (a) in, every part of X122
  is delivered and X122 moves to the delivered roadmap. Code PR cleverly-tmle #879.
