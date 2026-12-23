# X288 documentation and statistical claim review

Reviewed cleverly-tmle `6a08da3dad9..109c1d350d5` against plan rev 1 and review-plan-1.
No blocking, major, minor or nit findings in the changed claims. Saved notebook output
refresh and final impact check remain pending before opening the PR.

## Evidence and statistical interpretation

- `tests/studies/default_bands.py:57–59,307–319,345–365` identifies seven binary
  estimates and ten pooled folds. `default_band_properties.py:187–198` dispatches
  `ordinary_binary` separately to `canonical_tmle.py:43–49,246–253`, which adds
  ey_obs, par and paf and turns cross-fitting off. The two simultaneous rows in
  `tests/canonical/default_bands/properties.csv` each score 2,400 replicates at
  n = 1,000. Neither measures the expanded pooled band.
- `inference/multiplier.py:745–827` takes a quantile of the draw maxima with a normal
  floor. A permutation preserves each maximum. A different set can change it and its
  quantile even for identical shared coordinates. The guides correctly say “can”.
  Marginal labels cannot establish joint coverage. No new validity theorem, estimator,
  remainder or empirical performance claim appears.
- The two inference guides and the revised SimultaneousBands docstring match the
  returned-key and alpha checks in `estimators/tmle.py` and `_support.py`. The
  ten folds describe the study. The row requires pooled cross-fitting, the seven
  members, alpha 0.05 and the existing options and draw floor. The label is assigned
  after band construction. No registered study changes a scored quantity.
- Experimental point and standalone notes and the interventions prose now state a
  target. Check refreshed outputs for interventions and msm-projections on GCP.
  Longitudinal fit notes retain their separate path. No learner condition enters
  support. The guides direct users to CoverageStudy and nuisance checks, and the
  interventions tutorial describes substituting learners and checking their predictions.

## Page review and gate

The four draft waivers are justified. The development PR and testing strategy pages
still describe the same jobs and tier rule. The technical index links the existing
study. The settings table in point-treatment-tmle concerns the missing-outcome
contract, and numerical construction is unchanged.

The advisory reading-output and results-assessment pages already separate joint
and marginal labels. No estimand or refusal changed. The point-treatment-tmle,
sampling-weights and survey-nonresponse examples have no stale experimental
joint note. The bias tolerance bands there concern assessment.

After fetching origin main, `python -m tests.docs_impact --worktree --body-file ../x288-body.md`
passed with four waivers and the technical inference edit. Keep the waiver lines in
the final template and repeat after the notebook push or any further change. No
test, build, regeneration or study ran in this review.
