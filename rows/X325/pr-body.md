## What this changes

Start with `src/cleverly/sensitivity/omitted_variable.py`. For a fold-evaluated
estimate the limits apply the estimate's variance rule to the estimate curve
plus the signed bias curve on each draw. At zero strength a one-sided level
of 0.975 recovers the corresponding endpoint of a two-sided 0.95 interval.
Ordinary repeated fold estimates widened by a declared stopping rule retain
point bounds and point robustness only. The central draw's residual can be
smaller than the protection needed as the draws change order.

In `src/cleverly/estimators/tmle.py`, clustered fold estimates check the
denominator the fit uses. Known-score ATT and ATC read the declared probability
of each conditioning arm with observation weights. Arm means still read observed
assignments. A failed known-score check redirects to the stacked report.

## Evidence

The clustered regression example previously returned (0.07004631, 0.21328702)
instead of (0.06973602, 0.21359731). Both endpoints now agree within 1e-12
for clusters and independent rows. The mass controls reverse the agreement
of observed counts and declared sums and check both directions, including
fractional masses, zero weights, a nonfirst reference and retargeting.

The learned-rule endpoint check exposed a last-bit difference in the
independent-row sum. Partitioned draws now reconstruct the fold curve and
sum its second moments by fold, matching the original learned-rule arithmetic.
The check still requires exact agreement. Split means retain their direct sum.

Registered studies are unaffected. No artifacts moved or needed regeneration.

- `omitted-variable-bound-se`, `omitted-variable-bound-plugin-se` and
  `ovb-limit-coverage` use in-sample or stacked fits. `learned-rule-ovb-limits`
  retains the learned value and contrast calculation and measures no standalone
  known regime with a changed rule. The ovb-limit-default-level study uses the same
  in-sample and learned fits at additional strengths and levels.
- `known-score-att` uses unclustered in-sample or stacked fits.
  `few-cluster-point-estimands` uses arm means even in its equal-cluster
  declared-mechanism cells. `few-cluster-fold-variance`,
  `few-cluster-floor-tmle`, `few-cluster-arm-means` and
  `clustered-unequal-cv-tmle` keep their ATE or arm-mean reports.
  `fold-evaluated-cvtmle` and `missingness-tilt-inference` retain the default
  conditional form. No comparator changes.

Shared tests in `test_fold_evaluated_cluster_refusal.py` gain controls for
the declared form and its alternatives. Existing exact-message checks now distinguish potential amplification from residual pooled ratio bias. The shared stopping test in
	est_rule_widened_interval.py constructs the full draw before switching off
only its widening flag. It still forces the applied margin to zero and requires
the unchanged endpoint assertion to fail. Both focused checks passed.
No allowance, threshold or floor changes.

## Docs

The CV and point TMLE references, inference, refusal and validation pages
and the sensitivity guide now distinguish the two mass rules and explain
the variance and stopping behavior.

## Checks

- [x] Ruff lint and format passed on the full tree.
- [x] mypy passed on 374 source files.
- [x] Targeted pytest passed all 2,501 cases on GCP, including the sweep,
  plot matrix, cluster refusal, sensitivity and shared part G tests at
  aa493a50c859. The later arithmetic repair passed seven focused cases.
  CI checks the full PR test matrix on the final revision.
- [x] Documentation impact passed without waivers.
- [x] Prose has zero undecided findings.
- [x] Strict GCP documentation build passed after two cross-page fixes.
  Clean CI then caught two same-page links to the same unindexed subsection.
  The revision names the subsection directly. The clean build passed.
- [ ] Full PR test shards, build and package checks run in CI.

No new roadmap item, supported route or study artifact was added.