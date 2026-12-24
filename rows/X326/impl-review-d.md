# X326 implementation review d: the ellipse rule (rev 7)

Scope: `git diff e9bc7c70..HEAD` of cleverly-tmle, head ab1b9a2e. Method: derivations, probes against a dense search, source mutations in a scratch copy, targeted tests.
The placeholder in `inference.md`, `reading.csv` with its test, and the numbers that wait for the running probe are out of scope.

## Verdict

The rule and its code are right. No blocker and no major. Amend, then merge: three test gaps (1 to 3) and four text claims (4 to 7) need a fix, and none changes a number.

## Findings

1. **Minor. The inner-side mutation controls pass with no mutation.** `tests/unit/test_moved_mean_limits.py`, `test_each_mutation_misses_it`.
   The control compares the shipped value, which takes the carried distance, with `by_hand(..., carried=False, **mutation)`. For `outward=-1` the unmutated `carried=False` value already misses by .0054, .0065, .0052 and .0078, against a threshold of 5e-4. So all five inner-side controls pass for any mutation.
   On the outer side the unmutated gap is below 1e-16, and those five are real.
   *Fix:* drop `carried=False`. Each mutation then still misses on both sides (largest gaps .0012 to .030), and the unmutated gap is 0. Assert that the unmutated value matches in the same test.

2. **Minor. No test fails when the cap on the bias term is removed.** `_limits.py`, `pull = np.where(second >= 0.0, ..., -less)`.
   With `-less` changed to the uncapped side, all 105 selected tests pass (closed form, nesting, Theorem 4, several splits). This cap acts only where `side != end`, because on the outer side the inward move of the bias term is already the shorter one. So no reported limit reads it, but the study harnesses read the inner side.
   The only capping test uses the outer side, where the mean's cap acts.
   *Fix:* add a witness: `psi=.5, bias=.05, own=.04, unit=.03`, correlation .9 at `end=-1, side=1`, and -.9 at `end=1, side=-1`. The capped value is .036941 and the uncapped one .030156.

3. **Minor. The cut of an implied correlation below -1 is untested.** `_limits.py`, `min(1.0, max(-1.0, ...))`, and `TestSeveralSplits`.
   A mutant that sets a correlation below -1 to 0 passes the same 105 tests. The class covers only an end error above the sum of the parts. The other case, an end error below `|own - unit|`, has no test.
   The code is right there: at `psi=.5, own=.02, unit=.03, bias=.3`, the half-width is .0207862 for every end error from 0 to .01, and it meets the ellipse continuously at .01.
   *Fix:* test that case. Rename `test_a_correlation_below_minus_one_is_kept` and its `implied` too: they use the sign of the old `r`, so in the rule's own sign that case is a correlation above 1.

4. **Minor. The level claim needs "without a stopping margin".** `_limits.py`, docstring: "On one split the limit moves outward with the level and with the strength". The function has a `margin`, and with one the claim can fail, because the margin's addition shrinks as the level rises on the logit scale.
   In random inputs with a margin up to 1 standard error, 20 of 3,000 outer limits shorten between two of the levels .9, .95, .975 and .99, by up to 4%. Example: `psi=.609, own=.1336, bias=1.004`, relative error .1149, cancelling correlation .9953, margin .1307, upper end gives .1103, .1056, .1066, .1232.
   With a margin up to .3 standard errors, none of 3,000 does.
   *Fix:* say so in the docstring and in plan section 2. `inference.md` does so, but one paragraph later: put its scope sentence before "A higher level ... always".

5. **Minor. "Concave in the strength on the outer side" is wrong for the upper end.** `_limits.py` docstring; also `test_a_stronger_confounder_moves_a_limit_out`, whose docstring says "concave" while its assertion checks a convex outward distance.
   The outward distance `b + half` is convex in the strength at both ends. So the lower limit is concave and the upper limit is convex.
   *Fix:* "its distance from the estimate is convex in the strength".

6. **Minor. The plan's reason for one root is not right as written.** Plan section 2: "on the outer side, both distances move the limit outward with s". The carried part alone need not: near s = 0 it moves inward when the correlation cancels and `d se(b)/(se(psi) b) > 1`.
   The conclusion holds. The ellipse part is strictly outward, with slope at least `b1 exp(-z se(b)/b)`. The carried part starts at the same value and is convex as an outward distance. Where it exceeds the ellipse part it is therefore above its own start, so it rises from there on. The larger of the two is convex and strictly increasing, which gives one root.
   *Fix:* state that argument.

7. **Minor. The diagnostic states its result before its reading exists, and leaves out the closest competitor.** `tests/diagnostics/x326_moved_mean_limits/run.py`, "`shipped` has the highest lowest coverage".
   - The stored comparison supports it as a minimum over all cells. It does not hold law by law. At .95, `normal` is higher than the shipped rule in the arm with few events: .900 against .861 (`10v1n`, `ey0`), .930 against .859 (`10v1`, `ey0`) and .931 against .911 (`25v2`, `ey0`).
   - The root with the carried floor is not among the six rules. It covers more in `10v1n` `ey1` (.885 against .874) and in `100v5` `ey1` (.897 against .877). It was rejected because it is not nested, not for its coverage.
   - The plan's table shows neither the `normal` rule nor the `ey0` rows of the unequal laws, and its sentence "No rule covers an arm with about 1 outcome" hides that `normal` reaches .90 to .93 there.

   *Fix:* check the sentence against the final file, say "over all the laws together", and name the floored root and why it was not taken. Add the `normal` column and those rows to the plan's table.

8. **Nit. The diagnostic's text on withheld draws and on the direction of the cancellation.** `events` is a mean over the draws that report, so in the last law `ey0` reads higher than the law's own mean count: draws with none are dropped (5 of 25 in a small run). Say "over these draws", and give the withheld share where a doc table quotes coverage in such an arm.
   "Nearly cancel at the lower end" is also wrong for `Law(2.0, 2.4, ...)`: there the rarer value is 0, and the two parts cancel at the upper end of `ey0`.

9. **Nit. Wording left from the root rule.** `test_a_withheld_interval_keeps_its_diagnostic_limits`: "has none to join". The class docstring of `TestSeveralSplits` speaks of `r`, which the rule no longer defines.

10. **Nit. The range width is untested.** Dropping `width *` from the mean's move passes the same tests, since every test uses bounds (0, 1). An estimate with `range_interval` and other finite bounds reads this path if a bound ever reaches it. *Fix:* one test that a rescaled mean gives a rescaled half-width, or drop the general width.

## Checked and right

- **First-order equality.** The ellipse part of a linear move is `z sqrt(se_psi^2 + 2 rho se_psi se_b + se_b^2) = z se_end`, and the cap and the tangent change only second-order terms. The carried part is `z se_end (1 + O(se))`. For all four end/side pairs at correlations -.95 and .95 with errors of 1e-5, the ratio to `z se_end` lies within 1.5e-4 of 1.
- **Sign of the correlation.** The covariance of the moves toward `side` is `side^2 end cov(psi, b)`, so it depends on the end alone, and `se_end^2 - se_psi^2 - se_b^2` has that sign. A flipped sign fails 19 tests.
- **No bias term.** Both parts equal the estimate's own limit; at zero strength `ci` is reproduced to 1e-12, with t reference, leverage, repeats and a margin.
- **Nesting in the level, without a margin.** Each part's capped move is monotone, so the maximum lies on the edge of a region that grows with z. No violation in 1,500 inner-side inputs; the committed test covers the outer side.
- **Strength.** 1,500 random inputs on a grid from .001 to 1,000: no inward step and no loss of convexity.
- **No jump at 0 or 1.** The half-width does not read the end's position, and it is continuous in the strength on one split.
- **The offset cap.** It can only lengthen the limit, it keeps monotonicity, it is continuous, and it vanishes to first order.
- **The search.** Against a dense search with points clustered geometrically at every kink: 8,000 ordinary inputs, largest shortfall 1e-12; 8,000 extreme ones (share to 1e-4 of an edge, correlation to 1e-10 of 1 in size, relative error of the bias term 1e-4 to 1e4), largest shortfall 1.3e-6, all others below 4e-9. No NaN, no warning and no exception, with warnings as errors.
  Only inputs outside any real fit fail: a bias of 1e-320 gives infinity, and an error of 1e200 overflows. An estimate at exactly 0 or 1 divides by zero in the function, but its status is `out_of_range_plugin` and the caller does not send it there. One call takes .6 ms.
- **Several splits.** The growth by the ratio gives `z se_end` to first order when the end's error exceeds the sum. The cut on the other side is conservative. The half-width is continuous and does not fall as the end's error grows. A tiny error of the bias term causes no harmful cancellation.
- **Callers and harnesses.** `_clamped_limit` passes all three errors under one variance rule and one leverage factor. `end_interval` (used by `ovb_limit_coverage`, `ovb_limit_default_level` and the X26 diagnostic) passes end and side separately and right. So do the learned-rule harness and the refit recorder.
- **Independence of the tests.** `farthest_move` shares no code with `_limits.py`: another parameter, scipy's logit, another optimizer. `test_a_value_worked_by_hand` is right. Mutants of the sign, the side, `toward`, the mean's cap, the carried distance, the growth ratio, the tangent and the depth of the search all fail.
- **The diagnostic.** `truth` agrees with a Monte Carlo of 2,000,000 rows for all seven laws. Its `shipped` column gives the package's reported limit to 4e-16 on 25 fits a law. It leaves out exactly the estimates whose status withholds the interval, counts the rest in `draws`, and keeps `sparse_arm_plugin` fits, which do report one.
- **Tests run.** 142 passed in `test_moved_mean_limits.py` and the selected tests of `test_asymmetric_audit.py`. The fast suite was not run.
