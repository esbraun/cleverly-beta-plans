# X129 plan review 1 (Opus, medium)

Reviewed plan rev 1 against cleverly-tmle `69f2ff1e7`, with a sweep prototype over
`support_cases.CASES` (497 cases, 267 in sample). Verdict: revise. All findings adopted in rev 2;
finding 2 went to Eric as a decision card (recommended: a measured-failures record).

1. Blocker. The widened allow-list put selecting fits (LassoCV, LogisticRegressionCV, spline
   Pipelines, SuperLearners of them) under `parametric`, which the jackknife
   (`cluster_jackknife.py:323-331`), AdaptiveIPTW `reduced_learner` (`_support.py:939-944`) and the
   `t` tier (`_support.py:851-866`) read; selection keeps Donsker but loses the stacked score.
   Adopted: four-valued reader (`parametric | donsker | known | adaptive`); stacked sites read
   `parametric` as today; `t` tier frozen.
2. Blocker. Two measured failures would read supported: the default-settings cross-fitted
   `HistGradientBoostingClassifier` density (SE about 4x; `point-shift-learned-density.md:258`)
   and the fixed-size booster in G42 (`_support_rows.py:6035-6037`). Adopted pending Eric: a
   `MEASURED_FAILURES` record tied to committed artifacts.
3. Major. "Valid or conservative" holds only for a parametric MLE density; a penalized or tuned
   one with misspecified Q leaves a first-order term. The Donsker argument needs bounded
   coefficients. Adopted.
4. Major. B2's per-family claims were wrong: DRTMLE reduced regressions not read
   (`_support.py:877-881`); C-TMLE selector strategies supply no inference and OAT needs exact
   classes (`ctmle.py:83-86, 712-718`); dose response never supported in sample
   (`dose_response.py:1103-1106`); continuous-time survival omitted and has a defaults-only gate
   (`survival/result.py:475-504`); learned rule would duplicate its reason. Adopted (sections 1.4,
   2.1, 2.4).
5. Major. The churn table cannot come from the sweep: 65 in-sample cases pass no learners while
   their studies fit named ones (`support_cases.py:431-438` against `canonical_tmle.py:241-246`);
   `test_support_rows` asserts rows, not labels. Adopted (2.3).
6. Major. Missing controls: stacked sites against LassoCV and the marker; the PolynomialFeatures
   witness malformed (use SelectKBest); SplineTransformer not in `_fixed_basis_transforms`; the
   SuperLearner rule does not recurse; new module must join `tests/tiers.py`. Adopted.
7. Minor. Sites that keep their own rules (baselines and SNMM `isinstance(GLM)`, OVB limits,
   exposure ranking); baselines take a status, not a refusal; the q_bounds refusal is at
   `tmle.py:4518`. Adopted.
8. Minor. The guard misses internal early-stopping splits; RidgeCV and LassoCV will warn in
   clustered fits; `_summary/_estimates.py:131` and `_summary/vocabulary.py` rewrite the sentence;
   the support-label page unnamed. Adopted.
9. Major. Coordination: freeze the `t` tier for X54 (l); PR 3 after Fix-18; new X75 and X121 rows
   use the new keys; X94 learners read adaptive. Adopted.
