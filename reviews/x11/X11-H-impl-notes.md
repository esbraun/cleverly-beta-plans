# X11 PR H, part (d): learned treatment rules with more than two arms

Branch `x11-pr-h` (base 854dac1). Worktree /home/user/x11-pr-h.

## What was built

- Plug-in rule d_nv(w) = argmax_a Qbar_nv(a, w), ties to the lowest arm code (internal codes 0..K-1 index `data.arm_codes`).
  `cleverly.estimators._nuisance.plug_in_arm`; pooled and by-arm fold rules (`_pooled_rule_arm`, `_by_arm_rule_step`, strict `>` running max).
- Fold rules stored as (n, V) int8 arm codes for every fit (plug-in and rule learners); `check_fold_rules(..., n_arms=)` checks dtype, shape, range.
- Regime density one-hot over K arms, shape (n, K, R) (`_learned_rule_regimes(..., n_arms=)`); `realized_arms(regimes)` public helper.
- Targets ey_learned_rule, ey_known_regime, ate_learned_rule no longer require binary treatment; C2 reads "for every arm"; C3 states the top-two-tie-on-a-null-set step.
- Refusals with runnable remedies:
  - X11 (d2): rule learners (blip, weighted_classification) at K>2 -> remedy `LearnedRule()` (plug_in) or a fixed rule.
  - X11 (n2): omitted-variable bound at K>2 -> IMPLEMENTATION_GAP, remedy a known rule.
  - FrozenLearnedRule replay against a refit with other levels, or codes above K-1.
  - `fit_nuisances(fold_plug_in_rules=True)` at more than 128 arms (int8 limit).
- Record: `arm_shares` (per fold, per arm), `gap_quantiles` (top-two gap; |blip| at K=2), `arms` (levels). Summary prints per-arm shares at K>2.
- Support key: K-arm fits key `("arms3",)` etc. and read experimental (every P11 row declares binary); two-arm keys and labels unchanged (pinned in test).
- simulated_confounding on a K-arm learned-rule fit needs `arm_pair=`.

## Deviations from the plan

1. FrozenLearnedRule holds int8 internal codes plus `levels`, not raw arm-code floats.
2. Record fields renamed `treated_shares` -> `arm_shares`, `blip_quantiles` -> `gap_quantiles`; new `arms`. Notebook treatment-rules.ipynb updated and restamped (picked up an upstream question-text change as well).
3. `_combined_rule_regimes` generalized to K arms although the bound still refuses at K>2.
4. C2/C3 assumption text edited in targets/builtin.py.
5. Fixed a pre-existing failure from PR G in test_simulated_confounding_attributable.py (dispositions for ey_known_regime, ate_learned_rule) and test_bounds.py binary_only set.
6. Added an int8 <=128-arm guard (no test: a 129-arm fit is too costly for the fast tier).
7. W-d2 population quadrature covers the stub rule only; learner-limit quadrature is left to the study.

## Witnesses (tests/unit/test_learned_rule_arms.py, 59 tests)

- W-d1 binary bit-identity: psi/variance hex, sha256 of int8 rules, bound robustness pinned from 854dac1 for pooled, by_arm, stacked, in_sample, blip, contrast; plug_in_arm equals blip sign.
- W-d4 argmax rule: stub vs `Rule(known)` under fold-evaluated and stacked, alone and with Static(2); longhand refits pooled/by-arm; contrast identity.
- W-d3 ties: lowest-code tie, by-arm three-way tie, mutation controls.
- W-d2 record: arm shares, quadrature within 4 SE at n=3000 with a roll mutation that fails, gap quantiles, summary line.
- Refusals (remedies run), stored-rule guards, replay surfaces, two-arm label pins, nine experimental three-arm configs.

Library mutations (scratch, by hand), each caught: last-code argmax (4 failures), by-arm `>=` (1), one-hot shift (27), shares rolled (2), gap max-min (1), no bound refusal (1), no d2 refusal (2), no level check (1), combined binary-only (1), frozen codes as bool (2), range check off (1).

## Open questions for the study design (`learned-rule-arms`, not declared)

- Learner-limit arm shares and top-two gap per cell must be computed for the truth.
- Need a correctly specified multinomial g (sklearn LogisticRegression default multinomial).
- SE x 0.8 control pilot still to run.
- `learned_rule_truth` / `make_treatment_rules` are binary-only; the study needs its own K-arm truth.
- Registered rows must declare treatment `arms3` for K-arm fits to read anything but experimental.
- The missing-quadratic cell's limit rule must keep every arm assigned somewhere.
- Whether to build the omitted-variable bound at K>2 later (roadmap X11 (n2)).

## Review fixes (X11-H-impl-review.md)

1. Finding 1 (attribution). `tests/unit/test_simulated_confounding_attributable.py` is now
   byte-identical to PR G's commit 3d6978e (`git checkout 3d6978e -- <file>`; H changed nothing
   else in it), so the later merge of G into H is clean. Deviation 5 corrected: the
   attributable-disposition fix is G's defect and lives in G; the `test_bounds.py` change
   (`binary_only == {"mean", "mtp"}`) is H's own consequence of dropping
   `requires_binary_treatment` from the learned-rule targets, and stays in H only.
2. Finding 2 (int8 guard). Kept the guard in `fit_nuisances`, reworded as a defect check naming
   `MAX_TREATMENT_LEVELS`. Added `test_the_treatment_level_cap_fits_the_int8_fold_rule_store`
   (`MAX_TREATMENT_LEVELS <= iinfo(int8).max + 1`). Deviation 6 corrected: the guard is
   unreachable because the data layer caps a treatment at 20 levels; the invariant test covers it.
3. Finding 3. `check_fold_rules` now says "outside 0 to {n_arms - 1}", or "a negative arm code"
   when `n_arms` is None; the test matches "outside 0 to 2".
4. Finding 4. `point-treatment-tmle.md` "More than two arms" and the evidence row now say the
   estimates, curves, stored fold rules and bound are bit for bit, and that the record's
   `gap_quantiles` holds the absolute blip at two arms. Roadmap sentence (about the rule) kept.
5. Note 5. `realized_arms(None)` raises `ValueError` (documented under Raises, tested).
6. Note 6. The per-arm longhand test is parametrized over a three- and a four-arm frame
   (`four_arms_frame`, n = 800, all four arms appear), covering the step with an index into a
   non-last arm.
7. Note 7. User guide: "column `a` is `1.0` for the option at position `a` of `record.arms`, and
   `realized_arms` returns those positions".
8. Note 8. C3 reads "tie only on a set of probability zero (its best arm is unique almost
   surely)" in `targets/builtin.py` and both places in `point-treatment-tmle.md`.
9. Note 9 (arm labels "0.0"). Not changed: `record.arms` matches the shipped "Arm shares: 0.0="
   summary header, and changing both is outside (d).
10. Note 10. Notebook restamp left as is.
11. Note 11. The split `:attr:` role in `learned_rule_record`'s docstring is on one line.

## Study-design recommendations (from the review, for `learned-rule-arms`)

1. Learner limit per cell: correct-outcome cell limit is Qbar0; compute per-arm shares and the
   top-two gap distribution by quadrature (fine W1 grid x the two W2 values). Missing-quadratic
   cell: solve the declared logistic learner's population score equations by the same
   quadrature with A weighted by g0 (exact for a GLM); cross-check with a fit at n = 1e6 (as
   wave-1 W-k1). Declare each arm's share, the gap quantiles and P(gap < c) for
   c in {0.005, 0.01, 0.02}. Gate a cell when every arm's share >= 0.10 and P(gap < 0.01)
   <~ 0.02; otherwise it reports. The harness checks stored `fold_rules` against a longhand
   refit (rule L4) on every replicate.
2. Correct multinomial g: `LogisticRegression(penalty=None, max_iter=5000)` (default C=1 is a
   ridge, not the MLE Corollary 3 needs), on exactly g0's linear-score covariates; mark it
   parametric so `learner_family` does not read a Pipeline as adaptive (plan Q4).
3. SE x 0.8 control: nominal coverage ~0.883; at R = 1,000 (coverage SE ~0.010) a lower gate
   near 0.925 rejects with power ~1. Pilot first that the cell's real coverage is near nominal.
4. K-arm truth: new `tests/studies/_learned_rule_arms_law.py`; do not generalise
   `learned_rule_truth` / `make_treatment_rules`. Per fold, refit on training rows and
   integrate Qbar0(d_v(w), w) over W by quadrature, weights 1/V; reuse the strata/contrast
   law's L4 check.
5. Registered rows declare `treatment=("arms3",)`; four or more arms stay experimental
   (`arms4` is a different key); weights, clusters, strata, fold targeting, repeats, the
   stacked report and contrasts stay experimental as planned.
6. Missing-quadratic cell: put the omitted quadratic in one arm's blip, e.g. arm 2 gets
   -0.8 (W1^2 - 1/3); size it so the limit keeps every arm at share >= 0.10 and the limit rule
   differs from the Qbar0 rule on a declared share >= 0.05. Check both by quadrature first.
7. Omitted-variable bound at K > 2 stays in (n2); the combined representer is written, so a
   later PR needs only the exact-law bias witness of an argmax rule against g*. Not blocking.
8. Bias control: with W1 dropped the limit rule is constant in W1 (possibly one arm, whose value
   is then the refit truth). Pilot whether the untargeted plug-in's bias is several SEs at
   n = 2,000; if not, strengthen W1 in g0 rather than in Qbar0.
