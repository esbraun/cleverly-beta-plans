# X11 PR I, part (f): the value of the optimal rule

Branch `x11-pr-i` (base ff5b09d, which merges G into H). Worktree /home/user/x11-pr-i.

## What was built

- Target `ey_optimal_rule` (group regime, axis learned_rule, not in the default set), named
  `ey_optimal_rule[<label>]`. It is the fixed parameter Psi_{d0}(P0) = E Qbar0(d0(W), W), with
  d0 = argmax_a Qbar0(a, W), ties to the first arm. It is estimated by the shipped CV-TMLE of the
  learned-rule value: same arithmetic, other name. Licence: JCI Sec 7.2, last paragraph
  (van der Laan & Luedtke 2015), with Luedtke & van der Laan (2016) cited for the
  nonregularity.
- Request: `TMLE(learned_rule=..., estimands=["ey_optimal_rule"])` or the study estimand
  `OptimalRuleValue(rule=LearnedRule(...))`, which is exported, on the API page, and has
  `LEARNED_RULE_ESTIMANDS` for the isinstance checks. The default request and `"all"` keep
  the learned-rule value.
- Assumptions text in targets/builtin.py: fixed parameter; C1, C2; C3 with d1 = d0;
  non-exceptional law (JCI condition (5)); regret o_P(n^-1/2) by Lemma 1 (margin (6), Table 1
  rates), none of these involving g; C4; estimated g; C5; C6 (no weights or strata, repeats
  and the Sec 5.1 warning). The docs call the conditions C3f, C7 and C8.
- Estimated g is admitted as experimental (plan decision E2), on the decomposition
  (psi_hat - psi~0n) + (psi~0n - Psi_d0).
- Support: the new family `P12` (`OPTIMAL_RULE_FAMILY`) applies when the axis is learned_rule
  and the estimands name `ey_optimal_rule`. No row declares P12, so every optimal fit reads
  experimental. Keys of learned-rule fits are unchanged; this is pinned (T24 and T42 rows still
  match).
- Refusals with runnable remedies, under the new roadmap residual X11 (f3):
  - interventions=, reference= and contrast targets beside the optimal target;
  - another target name beside it (INVALID_DECLARATION: one fit reports one of the two
    targets);
  - weights (new row 9), strata (row 10), in-sample `cross_fit=False` (row 13);
  - the omitted-variable bound (including `benchmark`) and `simulated_confounding` of an
    optimal fit (`OPTIMAL_RULE_SENSITIVITY_REFUSAL` and the fit-wide rule `optimal_rule`).
    The E-value and the missingness tilt keep their F27 rows, and `refute` runs.
  The refusal table is renumbered to 14 rows (old 9, 10, 11 become 11, 12, 14), and the
  references in point-treatment-tmle.md and cv-tmle.md are updated to match.
- Record: `LearnedRuleRecord.estimand`, a target string for the optimal fit, and
  `_describe_optimal()`, which states the target, C3f/C7/C8 in words, possible under-coverage,
  and the disagreement share. The summary question is
  `OPTIMAL_RULE_QUESTION`.
- New diagnostic `LearnedRuleSplit.rule_disagreement`: the share of rows at which the fold
  rules do not all agree. It is nan for a frozen-rule replay and 0 in sample. It is recorded
  on every learned-rule fit and printed only for the optimal one.
- Docs:
  - point-treatment-tmle.md gains a section, "The value of the optimal rule", with the
    conditions table, the decomposition, repeats/Sec 5.1, compositions, the record and the
    witnesses, plus the refusal rows;
  - scope-and-refusals.md, evidence.md (the target table and the instruments) and index.md
    row 27 are updated;
  - roadmap X11: the (f) row is split into (f2b), the AoS online estimator and the
    exceptional-law inference, and (f3), the refused compositions; a "now ships" paragraph is
    added, and B5 readiness and the F27 row are updated;
  - user-guide/estimands.md and api/estimands.md are updated.
- tests/discrete_law.py: an oracle branch and the truth for `ey_optimal_rule[learned rule]`.

## Deviations from the plan

1. In-sample (`cross_fit=False`) is refused (row 13), not admitted. The source states the
   CV-TMLE, and the full-sample rule's regret enters C5a. This could be admitted later.
2. The sensitivity refusals (OVB, simulated confounding) are filed under (f3). Both hold the
   fold rules fixed, while confounding also moves which rule is optimal.
3. `rule_disagreement` is a new required field on every `LearnedRuleSplit`. This changes the
   record of learned-rule fits; no compatibility is kept.
4. User-guide paragraphs on `OptimalRuleValue` were added.
5. W-f2 uses n = 2,500, not 2,000. At c = 3 the gap is 0.0452 and the variance of d1's curve
   is 0.4741 (SD 0.689), so n = 2,000 gives only 2.94 SE; 3 SE needs n >= 2,085.
6. The discrete_law oracle takes the argmax on the real part (the law carries complex
   perturbation directions).
7. The nearest support row in the experimental reason is T03/T02, not T24. The test asserts
   that only the family differs, not a row name.
8. test_simulated_confounding_attributable.py gives `ey_optimal_rule` a refused disposition.
9. Pre-existing and not fixed here: test_registry fails for `ey_known_regime` and
   `ate_learned_rule` (from PR G), which have no discrete_law oracle branch and no evidence
   row.

## Witnesses (tests/unit/test_learned_rule_optimal.py, 44 test functions; see the commit report for parametrized counts)

- W-f1 identity: across seven compositions (fold-evaluated, stacked, repeats=3, fold
  targeting, a blip learner, clusters, known g), on law_frame(203, 1) with the misspecified
  learner, the point, variance, interval, curve and record all equal the learned-rule fit's,
  bit for bit. A nonzero-epsilon check confirms the fluctuation actually moves. The study path
  is checked too (random_state=0).
- Exact law (Gateaux):
  - at oracle nuisances every fold learns d0, and each fold's curve is the Gateaux derivative
    of Psi_{d0};
  - control: the value of the worst arm fails that check;
  - nonregularity: at a law with a zero blip in one cell, the one-sided slopes differ.
- W-f2 wrong limit, by quadrature: with blip 3(W1^2 - 0.5) and a main-terms logistic learner,
  the limit rule treats nobody. The gap is 0.045, more than the 0.04 floor and more than
  3 SE at n = 2,500. The non_exceptional law gives a gap < 1e-4, c = 1 would need more than
  5,000 rows, and a fit at n = 2,000 treats under 2%.
- W-f3 known g: the score is solved at the supplied probabilities; the estimated-g mutation
  moves the point by more than 0.01; the key reads known_mechanism.
- Disagreement: a longhand recomputation matches; at n = 4,000 (seed 0) the exceptional law
  gives 0.284 and the non_exceptional law 0.052 (asserted > 0.2 and < 0.1); in sample 0,
  frozen nan.
- Refusals, support key, record and summary, assessments: see the test classes.

Library mutations (by hand, in scratch, then reverted): see "Mutation results" below.

## Open questions for the study design (not declared)

- Gated cell: the non_exceptional law with known g at n = 2,000.
- Control law: c = 3 needs n >= 2,100; use n = 2,500 or c >= 3. c = 1 needs about 16,400 rows,
  and c = 2 about 4,300.
- The SE x 0.8 noise control still needs a pilot.
- Reporting cell for a partially exceptional law, e.g. blip c(W1 - 0.2)_+.
- Regret column: Psi_{d0} - Psi_{dn}, from the refit truth via learned_rule_truth or
  rule_value.
- The registered row must declare family P12, or every fit reads experimental.
- Whether to admit in sample (deviation 1).
- Whether to report rule_disagreement as a column. The exceptional-law draws are noisy
  (0 to 0.85 across seeds), so no threshold is proposed.
- The W-f2 quadrature helpers (`_limit_blip`, `_value`, `_gap`) could move into a study law
  module.

## Mutation results

Each mutation was applied to the library, tests/unit/test_learned_rule_optimal.py (56 collected)
was run, and the file was then restored. Every mutation was caught:

| mutation | caught by |
| --- | --- |
| M1 build names the learned stem | 27 failed, 7 errors |
| M2 no P12 family | 3 failed |
| M3 no weights refusal | 2 failed |
| M4 no strata refusal | 2 failed |
| M5 no in-sample refusal | 2 failed |
| M6 no optimal-rule OVB refusal | 1 failed |
| M7 disagreement read from one fold | 2 failed |
| M8 no configuration refusal | 5 failed |
| M9 estimands not narrowed to ey_optimal_rule | 27 failed, 7 errors |

## Review fixes (X11-I-impl-review.md)

Should-fix:

1. g-dependence of the pseudo-outcome rule learners. The regret assumption, the estimated-g
   assumption and `dr_condition` in `targets/builtin.py`, the C8 row and the E2 paragraph of
   point-treatment-tmle.md, and the roadmap "now ships" paragraph now say: for the plug-in rule
   the conditions read only the outcome regression; for a pseudo-outcome rule learner the blip
   estimate is built with g_n (or the known g), so its rate, and with it C8, also depends on
   g_n. The admission stays experimental. The registry test asserts the new phrases.
2. K arms. C8 (contract and docs) adds the margin on the top-two gap,
   P0(0 < Qbar0(d0(W), W) - max_{a != d0(W)} Qbar0(a, W) <= t) <= C t^alpha, as the package's
   step beside the C7 step, since Lemma 1 is a two-arm result. `PAIRS` gains `three_arms`
   (the PR H arms law, `_learned_rule_arms_law.draw(300, 0)` with its declared `ArmLogistic`
   learner, plug-in rule), so the W-f1 identity, the record and the P12 family are pinned at
   K = 3. At more than two arms the record line reads "the best arm ties with another for
   almost no unit" (and "for a share of units" in the under-coverage sentence); a new test
   asserts it. The `OptimalRuleValue` docstring names the K-arm reading as the package's step.
3. Simulated-confounding order. `optimal_rule` now runs before `learned_rule_splits` in
   `_FIT_WIDE_RULES`; the order test in test_simulated_confounding.py is updated, and
   `TestTheAssessments.test_simulated_confounding_refuses` asserts that a `repeats=3` optimal
   fit receives the optimal refusal.
4. Frozen replay. `LearnedRuleRecord.target` reads the new `OPTIMAL_REPLAY_TARGET_KIND`
   ("replay of the frozen fold rules of a fit of the value of the optimal rule") and
   `_describe_optimal` says "Target: a replay of the frozen fold rules of a fit of the value of
   the optimal rule", without the C3f/C7/C8 sentence, when any split's `rule_disagreement` is
   nan. The name `ey_optimal_rule[...]` is kept so `refute` matches estimates.
   `test_in_sample_and_frozen_fits` builds a replay of an optimal fit and asserts both. The
   docs record paragraph says so.

Notes:

5. The tautological line is replaced by the share computed from two fold columns only, asserted
   to differ from `split.rule_disagreement` (a real deliberate-mutation control).
6. C8 (contract and docs) says that under `id=` the regret condition is read with clusters as
   units, the package's step.
7. The weights refusal (learned.py, docs table, scope-and-refusals.md, roadmap (f3)) now leads
   with "no source or witness covers the regret of the fold rules under weights", and says a
   weighted fit would target "the optimum over the weighted population, as a weighted fit does
   for every other estimand". The refusal stays.
8. `_continuous_dose_refusal` names the estimand's type (`f"{name} over a continuous
   treatment ..."`). Through `identify` the learned-rule composition rows refuse first, so the
   branch is tested directly for both `OptimalRuleValue` and `LearnedRuleValue`.
9. `cleverly.OptimalRuleValue` is in `EXAMPLE_TARGETS`; its docstring already had Examples and
   See Also with descriptions. `LearnedRuleValue`'s See Also now lists `OptimalRuleValue`.
10. Deviation 5 now says variance 0.4741 (SD 0.689).

User-guide (review, deviation 4): "the outcome model (or the rule learner) can learn the true
pattern of benefit".

Not done: the optional `0 <= rule_disagreement <= 1 or nan` check (deviation 3), and the two
known test_registry failures from G.

### Study-design recommendations (from the review, for `learned-rule-optimal-value`)

1. Gated cell: `non_exceptional`, known g, n = 2,000, the declared outcome learner (d1 = d0,
   alpha = 1, regret O_P(1/n)); coverage of Psi_d0 by quadrature. Add estimated g at the same n
   as a reporting (ungated) cell, so E2 has a measured number.
2. Wrong-limit control: c = 3 at n = 2,500, known g. Expected coverage about
   Phi(-3.29 + 1.96), roughly 9%, a strong must-fail. Known g because the variance at the
   learner limit equals the quadrature value (0.47413). Not c = 1 or 2 (more than 4,000 rows).
3. SE x 0.8 noise control: nominal coverage falls to P(|Z| < 1.568) = 0.883. A 200-draw pilot
   should confirm the gated cell's empirical SE ratio is near 1 before declaring the band.
4. Partially exceptional reporting cell: blip c (W1 - 0.2)_+ with c about 1; report coverage and
   regret, ungated. 40% of the mass has zero blip, so expect under-coverage.
5. Regret column: Psi_d0 - psi~0n from the refit truth via the RM30 laws' `rule_value` path; do
   not generalise `learned_rule_truth`.
6. The registered row declares `families=("P12",)` and the known-g qualifier; a second row for
   estimated g waits for its measured cell.
7. In sample stays refused.
8. Report `rule_disagreement` as a descriptive column (mean and range per cell), no threshold.
9. Move `_limit_blip`, `_value` and `_gap` into `tests/studies/_learned_rule_optimal_law.py`
   and import them in the unit test, so the declared control and W-f2 share one computation.

### Checks after the review fixes

- test_learned_rule_optimal.py: 59 passed.
- All test_learned_rule*.py, test_refusal*.py, test_support_key.py, test_support_rows.py,
  test_simulated_confounding.py, test_simulated_confounding_attributable.py,
  test_simulated_confounding_learned_rule.py, test_bounds.py,
  test_omitted_variable_refusals.py, test_refute_learned_rule.py: 2240 passed, 1 skipped.
- test_documentation_api/links/prose.py and test_study_provenance.py: 4024 passed.
- test_capability_row_sweep.py -k learned: 11 passed.
- ruff check, ruff format --check, mypy: clean. sphinx -W: only intersphinx warnings
  (inventories unreachable). `python -m tests.prose --update` left the ledger unchanged.
