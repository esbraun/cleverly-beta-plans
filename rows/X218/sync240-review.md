Merge after gates. No integration fixes required.

0 blockers, 0 majors, 0 minors, 0 nits.

Independent integration review of 6b030320ab9 against X218 170908ce93e and main abde7b74b1a (X240 and X264).

## Verified, no finding

- Compared ordered added and removed lines per file from dc95503af3f to each parent and from the other parent to the merge. Of 30 X218 and 28 incoming paths, six overlap. Both sides independently passed estimand=name to attach_bootstrap's support_for call. It occurs once at inference/results.py:2261. The only other difference was the sole remerge conflict at _support.py:4056. The resolved parameter description covers within-family restrictions across kinds and the T21 contrasts. Both parent diffs pass git diff --check.
- Classification keeps density_gaps, t21_targets, derivative_estimands and a fresh arm_aliases mapping. Both production constructors and all eight direct test constructors use at most the first five positional fields. classify builds binary case-control aliases by replacement after key lookup. The derivative and shift paths likewise preserve unrelated fields. The T21 check uses the estimate name before the case-control lookup, whose shortfall is inactive for other weighting.
- For a known in-sample fit with 20 intact core bins, only the named +0.5 shift capped at 3 against natural or its reversal qualifies under both-correct Python property evidence. Means and unnamed targets fail. At 320 both listed shifts and their means and natural mean remain eligible. Replay uses the saved reference and requested comparisons. estimators/base.py:2243 passes every draw for the two density rows. Band reconstruction retains new gaps and avoids repeating a member's failure. test_policy_map_label.py covers reversals, changed requests, later draws, bootstrap, rebuilt bands and the separate explicit 40-bin stacked route.
- _support_rows.py restricts both case-control designs to ey1, ey0, ate and rr. Derived ratios carry arm identity independently of display names through bootstrap. The shared outcome-tail grid checks both named and unnamed targets with unchanged counts. The ratio test now passes the selected kind and separately checks the OR failure. Labelled arms, sparse arms and cluster limits have direct witnesses. Both shared technical reference pages retain the separate grid and case-control claims. The three incoming design I calibration failures name X315-calibrated-variance. The small-study exemption still licenses no row.
- The PJ1/LJ1 placebo check matches method, estimand and draw before requiring a resolved classifier ratio on the parent and each contributing refit. Density and missing routes withhold that decision. This reads the method, never a learner class. Registry, checkpoint, subset and structural placebo tests distinguish these paths. No classifier requirement entered T21, no new exemption or lowered threshold.

Static and Git checks only. Runtime and CI gates remain with the parent. No study ran.

## Findings

None.
