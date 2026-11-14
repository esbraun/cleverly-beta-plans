# X11 PR 3 (f3) implementation notes

Branch `x11-pr3` in `/home/user/x11-pr3`, from 68f8ff4. Not pushed.

## What ships

- Omitted-variable bound of `ey_optimal_rule`: asymmetric point bound.
  - lower = learned-rule lower point bound, bit for bit (combined representer g*/g).
  - upper = psi + S * sqrt(sigma2 * nu2_sup), nu2_sup = weighted mean of max_a 1/g(a|W), read
    from a regime submodel rebuilt with density 1 at every arm (same bounded g as the representer).
  - New fields: `SensitivityElements.nu2_upper`, `.max_bias_upper`; `SensitivityBounds.max_bias_upper`
    (`bias` reads the upper scale); `robustness_value()` dict gains `max_bias_upper`.
  - Robustness value: the side facing the null, with that side's scale (`_side_scale`, `_edge`).
  - Contour: `bound="upper"` reads the upper scale; contour `max_bias`/`nu2` name the side.
  - `nu2_estimator="doubly_robust"` refuses (`OPTIMAL_RULE_DOUBLY_ROBUST_NU2`, inference_gap);
    `"auto"` = DR lower, plug-in upper.
  - Limits refuse for every optimal fit, in-sample included (`MechanismRefusal` key `optimal_rule`).
  - `benchmark()` refuses (`OPTIMAL_RULE_BENCHMARK_REFUSAL`, X11 (n2)).
  - (n2) settings (intermediate, >2 arms, repeats>1, strata, stacked) wrap the learned reason with
    the plan's sentence; known regimes refuse with their own (n2) text.
- `simulated_confounding` of `ey_optimal_rule`: relearning replay, stored estimator, frozen folds of
  every repeat, fit seed; `validate_optimal_rule_replay` branches before the frozen validator;
  `LEARNED_RULE_TARGETS` unchanged. Refuses known regimes, strata, intermediate. Splits refusal
  skips optimal fits (repeats > 1 run).
- Summary notes `optimal_rule_bound`, `optimal_rule_reading`; text `limits_withheld_optimal_rule`.

## Deviations from plan rev 2

1. W-ovb1 uses two exact laws, not one. The upper mutation needs theta > theta_s and the lower
   mutation needs theta < theta_s, so no single law carries both (hill-climb search confirmed the
   joint margin is <= 0). Laws found by search (`scratchpad/search*.py`), margins 0.052 and 0.032;
   tests assert 0.04 and 0.025.
2. Replay strata refusal is new text: the shipped replay does not refuse strata for every fit
   (plan's simulated_confounding.py:1782-1785 reading was stale). Intermediate replay refusal also
   has optimal-specific text (the shipped one says "freeze"), citing (j4).
3. The replay refusals (known regimes, strata) cite a new roadmap part **(f4)** instead of (f3),
   because (f3) leaves the roadmap as delivered; (j4) row extended to the optimal value.
4. W-sc2 mutation margin: original mechanism moves a flipped cell by 8.7e-4 at repeats=1; asserted
   > 5e-4.
5. W-ovb2 mutation is a nonzero-gap witness (value at fitted rules > 0.5 below nu2_sup), not a
   monkeypatched code mutation.
6. Plan's pinned-test list (test_learned_rule_refusals.py:179/928, test_learned_rule_compositions.py:292)
   is stale; those files do not pin the optimal sensitivity refusal. Changed instead:
   test_learned_rule_optimal.py, test_learned_rule_optimal_compositions.py,
   test_simulated_confounding_attributable.py (disposition table).

## Sweep

- `optimal_rule`, `optimal_rule+weights`, `optimal_rule+in_sample`: must_run += `_PLUGIN_BOUND`.
- M8 fails_on += those three (benchmark row; signature already matched).

## Docs

validation-methods (new "The point bound of the value of the optimal rule" + replay paragraph),
point-treatment-tmle (table rows, refusal paragraph), scope-and-refusals row, hard-stop-review X11
row, user-guide/estimands, roadmap (X11 loses (f3), gains (f4), (n2)/(j4) extended),
roadmap-delivered (row linking 68f8ff4, which is pushed as claude/project-thread-n5dquw; it states
the compositions stay experimental until PR 2's declared study is run and registered). Prose
ledger unchanged (two new 7-sentence paragraphs were shortened instead).

No study (plan: PR 3 has none).

## Implementation review fixes (impl-review-pr3.md, on top of 8591bcd)

- M1: `robustness_value()` records `side` (the side facing the null) on the optimal bound, and
  `max_bias` / `nu2_estimator` / `nu2_correction` are that side's (upper: `max_bias_upper`,
  `"plugin"`, `None`); the `max_bias_upper` key is gone. Summary settings line names the upper
  scale (m4). `_check_robustness` refuses a value whose `side` differs from the contour's bound
  (the null check usually fires first; both point to `bound='upper'`). Test draws the upper value
  on the upper contour; the lower contour refuses it.
- M2: `_fit_repeat_seeds` passes `frozen_seeds` to the replay refit when the root seed is the
  fit's own (or the fit was unseeded). Note: the surface's zero cell is the stored estimate with
  no refit, so the witness reruns the cell refit's captured keywords on the unperturbed table
  (unseeded RandomForest outcome learner): equal to psi exactly; without `frozen_seeds` it moves
  by > 1e-4. Mutation (frozen_seeds forced None in src) fails the test. Docs say "folds and
  repeat seeds", and that a seeded fit with another explicit `random_state` redraws them.
- M3: `TestTheUpperScaleReadsTheFitsMechanism`: weights pair (weighted vs plain mean gap 0.032,
  asserted > 0.01); `g_bounds=(0.42, 0.58)` (bounded vs unbounded gap 0.019, > 0.01, with the
  PositivityWarning asserted); missing outcomes checked on `_sup_rule_nu2` of an in-sample
  known-rule fit with `delta=` because learned-rule fits refuse missing outcomes (F27) (gap 1.03,
  > 0.5).
- m1: "conservative up to the regret of psi-hat for theta_s, which the fit's own conditions make
  negligible". m2: estimands.md links scope-and-refusals#not-written-yet. m3: medians in
  `_combined_elements` via `_median_or_none`. m5: public-path refusals for known regimes (f4) and
  the method-path intermediate fit (j4), each with `forbid_draw_and_refit`.
- Found while checking: sphinx -W failed on 8591bcd because `myst_heading_anchors = 3` does not
  anchor the level-4 heading "The point bound of the value of the optimal rule" that five pages
  link. Added an explicit `(the-point-bound-of-the-value-of-the-optimal-rule)=` target.
