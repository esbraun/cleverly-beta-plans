# P1 PR-c implementation review (EP rule learner)

Reviewed: worktree `/home/user/cleverly-tmle-prc`, branch `p1-prc`, diff `e176ae0b..a8c62c1c`
(8 commits), against plan rev 2.6 (1.2 part (c), 1.6, 2.4, 2.6, 3.7, 4.2, 5.5, amendment rev 2.6),
`P1-sources.md` (EPL, arXiv:2402.01972v2), `P1-progress-c.md` and the repo rules. I did not review
the study design. I checked only that its modules import and its design tests pass.

## Verdict

**Approve after the two majors are fixed.** There are no blockers. The rule learner reuses PR-b's
EP core unchanged. Debiasing, signs, weights, final stage, the nesting of the size step and outer
locality are right. Refusals run before any learner, and the SE wording stays within the pilots.
The two majors:

1. The size-selection step (CV over the inner folds) has no witness of its arithmetic. Five
   deliberate source mutations of it survive every test.
2. The C3 / limit text says the wrong class for the default sieve. It also claims double
   robustness for configurations that PR-b's own table says no theorem covers.

Counts: blockers 0, majors 2, minors 8, nits 2.

## What I ran

- `pytest tests/unit/test_learned_rule_ep.py tests/unit/test_learned_rule_ep_design.py
  tests/unit/test_learned_rule_learners.py`: 124 passed.
- `pytest tests/unit/test_documentation_{api,links,prose,examples}.py
  tests/unit/test_study_provenance.py`: 4248 passed. `test_documentation_runtime.py -k estimands`:
  2 passed, so the new user-guide snippet runs. `python -m tests.prose`: exit 0.
- numpydoc `validate` with the `docs/conf.py` checks (GL06, GL07, PR01, PR02, PR04, PR10, RT01) on
  every new or changed object: `ep.{sieve_member,size_refusal,nuisance_pieces,curve_from_pieces,
  refit_seed}`, `_rule_learners.{EPRuleRecord,ep_fold_curve,fit_fold_rule,rule_learner_treat,
  FoldRule,FoldRule.score}`, `learned.{adjustment_columns,check_ep_rule_sieve,learned_rule_treat,
  LearnedRule,refuse_learned_rule_composition}`, `ModifierReader{,.of,.__call__}`. No findings.
- `CausalStudy.identify`: R12 (`OptimalRuleValue`, modifiers `W1` only) and R6 (modifier `Z` not
  in W) both raise `CapabilityError` at identification.
- Every study, pilot and regenerate module imports.
- 13 source mutations, each run against `test_learned_rule_ep.py` and
  `test_learned_rule_learners.py` (107 tests). The script is
  `/tmp/claude-0/-home-user/b1a57f55-acf2-574c-a239-db51ada81161/scratchpad/prc-impl-review/mutate.py`.
  After each run it restores the file and asserts its sha256. Afterwards the hashes were
  `_rule_learners.py 6351dd12…`, `learned.py f5eb6364…` and `_support.py c5c0f092…`, all
  unchanged, and `git status` was clean.

| mutation | caught by |
| --- | --- |
| arm pair swapped in `ep_fold_curve` (`pair = (control, treated)`) | 4 tests (W-c1, harness refit) |
| `threshold` 0.5 for `ep` | 3 tests (W-c1, realized rule) |
| CV picks `argmax` of the risks | `test_the_realized_rule_is_the_ep_curves_rule` (only through its `chosen == argmin(cv_risks)` self-check) |
| `check_ep_rule_sieve` call removed | 5 refusal tests |
| R12 never refuses | 2 tests |
| inner-inner partition ignores clusters | `test_clusters_stay_whole_at_both_inner_levels` |
| weighted-final-learner refusal skipped for `ep` | 2 tests |
| **CV risk unweighted** (`weights[test]` -> `None`, `_rule_learners.py:583`) | **nothing** |
| **CV prediction not divided by `width`** (`:581`) | **nothing** (no `ep` test has a continuous outcome) |
| **sign of D̃ flipped in the CV risk** (`-target[test]`, `:583`) | **nothing** |
| **chosen size refitted on the last inner training fold with its refitted nuisances** (`curve(rows, fitted, chosen)`, `:588`) | **nothing** |
| **CV risk scored on misaligned rows** (`test = test[::-1]` after `held`) | **nothing** |
| in-sample `rule_learner_family` swapped (`_support.py:559`) | nothing (minor m6) |

## Correct against the paper and PR-b (no action)

- **Shared core.** `nuisance_pieces` / `curve_from_pieces` / `sieve_member` / `size_refusal` /
  `refit_seed` are pure extractions. `EPEstimator` calls them, and the PR-b EP tests still pass.
  `_pieces(fit)` passes the same arguments as before. With `missingness_bound=None`, the rule
  path reads no observation mechanism. That is right, because learned rules refuse missing
  outcomes (row 5, F27).
- **Debiasing and final stage.** Inside `T_v` the curve is EPL Algorithm 2, Method 1, on the
  difference scale. It is the offset-logistic fit along `(1{A=t} - 1{A=r}) phi_k(V)` with offset
  `logit Qbar` shrunk by the fit's `alpha`. The weight is `w / g_bounded`, and the inner
  nuisances come from the shipped `fit_inner` of `T_v`. The final stage is Algorithm 3, weighted
  least squares of `Q*_t - Q*_r` on `phi_k`, times `b - a`, clipped to `±(b - a)`. Clipping
  cannot move a sign. `pair = (treated, control)` from `nuisance.outcome.levels` follows the same
  convention as `pseudo_outcome`. The rule is `margin > 0`, `threshold = 0`, and a tie goes to
  control, as `RULE_CLASS` says.
- **Size step (structure).** The inner folds `folds` are the split `fit_inner` used. So `D̃` at
  inner fold `j` comes from nuisances trained on `T_v \ j`. The curve scored at `j` is fitted on
  `T_v \ j`, with nuisances refitted by a further 5-fold cross-fit of those rows (clusters kept
  whole, support refusal applied). The risk `theta^2 - 2 theta D̃` on the scaled outcome is EPL
  Algorithm 4 with PR-b's leakage remedy, one level down. The final refit at the chosen size uses
  all of `T_v` with its inner nuisances. That matches plan 3.7 and finding 27. W-c3 and its
  mutation pin the inner locality.
- **Outer locality.** `fit_fold_rule` reads only `data.subset(train)`. `ModifierReader.of(data)`
  reads the covariate layout and encodings, not any value. W-c2 and its mutation pin it.
- **W-c1** is a real nonzero witness. It uses a wrong-blip regression whose plug-in sign is wrong
  at `V = 0`, a known `g`, row weights and clusters. The no-debias, unit-`1/g`, no-row-weight,
  unweighted-final and unsigned-feature mutations each break it.
- **Value and SE.** The fold rule enters only through `treat` (and `margin` for the record). The
  outer CV-TMLE, its fluctuation and its SE are unchanged code. The docs (technical reference,
  roadmap, user guide) say what the pilots show. The SE ratio is 0.970 at 4k, and the oracle-SE
  ratio is the same, so the reported SE is the fixed-rule SE and rule learning adds about 6.5%
  variance. At 16k the ratio is 0.997. Every fit reads experimental. No sentence claims
  calibration at any n. See minors m4 and m5.
- **Refusals before any learner.** The declaration refusals fire at `LearnedRule` construction.
  R6, R10 (d2 and j2 texts), R12, the weighted final learner and the sieve check (R3, a domain, a
  level, a collinear member, a size or schedule above the family) all fire in
  `refuse_learned_rule_composition` before the nuisance fit. Each has a `NeverFit` test, and the
  mutations confirm them.
- **Weights and clusters.** The spies confirm that all 150 inner and inner-inner fits per nuisance
  and the declared final learner receive the row weights. The debiasing and the final stage carry
  `rows`, which W-c1 pins. Clusters stay whole at both inner levels. The one weight use left
  unpinned is in the CV risk (major 1).
- **No backward-compatibility code.** `_inner_seed` was renamed to `refit_seed` with no alias, and
  no `__setstate__`, shim or deprecated name was added.

## Majors

### M1. The CV size step has no witness of its arithmetic

`src/cleverly/interventions/_rule_learners.py:565-588` (the loop in `ep_fold_curve`) duplicates
`EPEstimator._cross_validate` (`ep.py:1073-1100`) and has no exact check. The only CV assertion is
`record.chosen == record.sizes[argmin(record.cv_risks)]` (`test_learned_rule_ep.py:519`), which
reads the code's own numbers back. Five mutations survive:

- unweighted risk;
- no `/ width`;
- `D̃` sign flipped, which picks the size that fits `-tau`;
- risk rows misaligned;
- the chosen size refitted on the last inner training fold with that fold's refitted nuisances,
  instead of on all of `T_v` with the inner nuisances.

The harness refit (L4) runs the same code, so the study cannot catch any of them. The default
sieve is `size="cv"`, so every default fit goes through this loop.

Fix:

1. Add an independent recomputation test on a weighted fit with a continuous outcome and
   `q_bounds=(a, b)`, `b - a ≠ 1`. For each inner fold `j`, rebuild `inner.subset(train_j)`, its
   5-fold split with `refit_seed(seed, j)` and its nuisances. Fit the curve through
   `ep_module.nuisance_pieces` and `curve_from_pieces` at each size. Compute the weighted
   `Σ w (θ² − 2θD̃) / Σ w` by hand, with `D̃` from `pseudo_outcome` at the inner nuisances, and
   assert `record.cv_risks` to 1e-12.
2. Add a test that the CV fold curve's margin equals, bit for bit, the margin of a refit with
   `Sieve(family, size=record.chosen)` at the same seed. This catches the last-fold refit.
3. Alternatively, share one CV loop between `EPEstimator` and `ep_fold_curve`, so that the PR-b
   fixes for its identical surviving mutations (PR-b review, five CV/weight mutations) cover both.
   Even then, keep test 2.

### M2. The limit class and the double-robustness claim are misstated

`Sieve.default` caps the family at `max_size=6` (`bases.py:1703`), and CV picks among sizes 1 to
6. So the limit of the default fold curve is the projection onto the span of the 6-cosine
additive member plus the indicators. It is not "the additive functions of the modifiers". At RM30
I projected `tau` onto that member with the package's own basis
(`/tmp/claude-0/-home-user/b1a57f55-acf2-574c-a239-db51ada81161/scratchpad/prc-impl-review/cos6.py`).
It differs from the stated additive projection by up to 0.008 (`non_exceptional`) and 0.016
(`misspecified_limit`). The sign-change thresholds move from -0.0797/-0.1203 to about
-0.0775/-0.1165, and from 0.2900/0.2662 to about 0.284/0.260. So the 1.0% disagreement and the
2.5e-5 regret quoted in the docs are computed for a limit the fit does not have.

Separately, the text asserts that "theta_1 is that projection when either the inner outcome fit or
the inner treatment fit is consistent" for every configuration. PR-b's conditional-effects table
(`docs/technical-reference/conditional-effects.md:178-185`) says EPL proves no theorem for
`size="cv"` or a declared `final_learner`. Over a fixed finite nested family the CV-selected limit
is a short argument of the package's own, and it should be labelled that way. For a declared
`final_learner` there is no claim.

Places:

- `src/cleverly/targets/builtin.py:175-179`, the C3 sentence;
- `docs/technical-reference/point-treatment-tmle.md:1483-1487` ("Under the default sieve the class
  is the additive functions of the modifiers");
- `docs/user-guide/estimands.md:243-246` ("the curve still approaches the average effect at each
  value of those covariates … approaches the closest such sum");
- `tests/studies/_learned_rule_ep_law.py:24-31` and `limit_scores` (`:233-239`), together with
  `tests/canonical/learned_rule_ep/README.md:14` (pass to the study reviewer: the per-replicate L4
  truth does not use the limit, so no verdict moves, but the C3, threshold and regret readings
  do).

Fix:

1. State the limit as the projection onto the span of the default family's largest member (6
   cosines of each continuous modifier plus indicators). For a declared fixed size, use the span
   of `phi_k`. For a schedule, use the closure under the user-judged EPL conditions.
2. Confine the DR sentence to least squares on the sieve at a fixed size or over the finite CV
   family, and say that the CV case is the package's step. Say that a declared `final_learner`
   carries no limit claim.
3. In the user guide, replace "approaches the average effect" with the closest curve the default
   basis can draw, keeping the condition that the treatment model is right.
4. Recompute `limit_scores` by projecting onto the member, or declare a larger `max_size` if the
   additive limit is meant.

## Minors

- **m1. A schedule is checked at `n`, but the fold uses `size_at(|T_v|)`.**
  `learned.py` `check_ep_rule_sieve` (about `:2396-2412`) checks the size and the rank at
  `data.n`. `ep_fold_curve` reads `size_at(inner.n)` (`_rule_learners.py:557-562`). A
  non-monotone schedule, or a member that is collinear only at the fold's size, refuses or fails
  after the learners. Check `size_at` at each outer training size, since the fold sizes are known
  before any fit.
- **m2. A sparse categorical level fails mid-fit with an opaque error.** With a declared level
  held by 4 of 600 rows, both the CV and the fixed-size fits raise
  `DataError: EP debiasing regression: the information matrix is numerically singular …`, after
  the learners and without naming the fold or the level (`edge.py` in scratch). The whole-sample
  rank check passes. Fix one of two ways. Add a per-`T_v` (and per inner-training) level-support
  check beside `inner_support_refusal`. Or catch the error in `ep_fold_curve` and re-raise it
  naming the fold and the modifier, with the remedy (merge the level, or drop the modifier).
- **m3. The fold's `EPRuleRecord` is not surfaced.** `FoldRule.ep` (chosen size, CV risks, seeds)
  is never copied into `result.extra["learned_rule"]`, so a user sees a fold's size only by
  refitting it. The PR-b curve records its `SieveRecord`. Add `chosen` (and the risks) to
  `LearnedRuleSplit`, or say in the docs that it is not recorded.
- **m4. The docs state no reading below n = 4,000.** The 2k primary pilot read an SE ratio of
  0.943 and coverage 0.930 (300 draws, `learned_rule_ep_pilot.csv`).
  `point-treatment-tmle.md:1508-1514` reports only 4k and 16k. Add the 2k reading, so that nobody
  reads the 4k deficit as the worst case.
- **m5. "within 1%" is stronger than the measurement.** `point-treatment-tmle.md:1513`. The
  measured variance ratio is 0.993 with SE 0.015, so give the number and its SE.
- **m6. The in-sample rule family is unpinned.** `_support.py:555-559` reads
  `"adaptive"`/`"parametric"` for an EP rule without a learner. The swap mutation survives. Add a
  key test for both sieve modes.
- **m7. `LearnedRuleSplit.score_quantiles` lacks an `ep` entry.**
  `learned.py:973-978` still lists only the blip and the classifier. For `ep` the score is the EP
  curve on the outcome's own scale, not the scaled blip.
- **m8. The roadmap keeps P1 after PR-c.** Plan 1.6 says "P1 leaves the roadmap" at PR-c, but
  `docs/roadmap.md` keeps P1 with its remaining compositions and the pending `learned-rule-ep`
  run. That is defensible, because the refusals still route there and the studies have not run.
  Record the deviation in the progress log or a plan amendment.

## Nits

- `tests/unit/test_learned_rule_ep.py:12`: "Four mutations each break it" lists five.
- `vocabulary.py:458` reads "an EP rule learner", where plan 3.7 has "a rule learner". This is
  harmless, but it is the only qualifier text that differs from its siblings.
