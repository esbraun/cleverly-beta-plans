# X24 post-run review (commits c0f6aa7f..8d2650b0, PR #264)

Reviewer: post-run review agent, 2026-10-03. Worktree `cleverly-tmle-beta-x24`, HEAD 8d2650b0.
I made no edits and no commits to the repo. Probe script: `_x24_postrun_probe.py`. Log:
`_x24_postrun_probe.log`.

## Verdict

The science is sound. The 3 fold-evaluated bias cells are reading (a): an expected property of the
documented equal-`1/V` fold construction. They are not a defect in X24's cluster code. The 4 DR-TMLE
IID controls are red because of how the control is designed and because the DR-TMLE cluster SE is
conservative at few clusters. The control does have power. One BLOCKER is unrelated to the studies:
**CI fails on Python 3.11** (import error in X24 code). Several documentation and closing-condition
items are MEDIUM or LOW.

## BLOCKER

**B1. `ClusterReference.stratum_of` breaks import on Python 3.11.**
`src/cleverly/inference/influence.py:388`: `stratum_of: Mapping[str, int] = MappingProxyType({})`.
Python 3.11 dataclasses reject an unhashable default. `mappingproxy` became hashable only in 3.12.
PR #264 CI shows `tests (3.11)`, `minimal-install (pandas)` and `minimal-install (polars)` all fail
at conftest import with:
`ValueError: mutable default <class 'mappingproxy'> for field stratum_of is not allowed`.
The line comes from bfd01601, the X24 implementation. The local venv is 3.13, which is why it was not
caught (memory: version-split stdlib errors). Fix:
`stratum_of: Mapping[str, int] = field(default_factory=lambda: MappingProxyType({}))`.
The fix does not change results, so no study moves. Re-check CI on 3.11 to 3.13 after the fix. When I
checked, 3.12 and 3.13 were still pending. Lint, typecheck, docs and package passed. The PR reports
MERGEABLE.

## Key question 1: fold-evaluated bias at informative sizes is (a), not a code defect

Measured in Study B (`tmle_cv_evaluation__unequal_informative`, V = 5):

| J | clusters per fold | bias | bias/SD | stacked bias | in-sample bias |
| --- | --- | --- | --- | --- | --- |
| 10 | 2 | 0.1228 | 0.61 | 0.0257 | 0.0259 |
| 20 | 4 | 0.0583 | 0.43 | 0.0129 | 0.0130 |
| 30 | 6 | 0.0343 | 0.32 | 0.0063 | 0.0062 |

The equal10 law shows no bias for the same fit (-0.002, 0.000, 0.0005).

**Mechanism.** `_average_over_folds` (`tmle.py:4615`) takes the unweighted `1/V` average of the fold
plug-ins. The docstring and the `cv_evaluation` docs say so ("normalises observation weights inside
each fold before taking the original construction's equal 1/V average"). Each fold's estimate is a
ratio of sums over J/V clusters of informative size. Its ratio bias is O(V/J), which is V times the
O(1/J) ratio bias of the stacked and in-sample fits. The measured ratios cv/stacked are 4.8, 4.5
and 5.4, close to V = 5. Under equal sizes, `1/V` equals `n_v/n` and the bias disappears, which is
what the equal10 cells show. As J/V grows, each fold mean converges to mu_I. So this is a
finite-sample bias of the construction, not a different estimand.

**Oracle witness, no fitting** (part 1 of the probe). Each row carries the exact m_1(N) - m_0(N) of
the law. I compared the pooled row mean with the `1/V` average of the per-fold row means over
20,000 draws:

| J | pooled bias | 1/V-average bias | Study B measured |
| --- | --- | --- | --- |
| 10 | 0.0192 | 0.1194 | 0.1228 |
| 20 | 0.0089 | 0.0534 | 0.0583 |
| 30 | 0.0070 | 0.0356 | 0.0343 |
| 200 | 0.0008 | 0.0048 | Study A `cluster_robust_fold_evaluated`: 0.0051 (0.13 SD, passes) |

The law alone reproduces the full bias, with no learner, fluctuation or variance code involved.

**Fitted check** (part 2, 400 draws per J, single process). The shipped `cv_evaluation=True` fit
reads +0.116 ± 0.011, +0.054 ± 0.007 and +0.036 ± 0.005, which agrees with the study and the
oracle. Re-weighting the same fold estimates by `n_v/n` does not remove it (+0.136, +0.066,
+0.043). The common fluctuation is itself fit under the `1/(V n_v)` row weights, so the whole
fold-evaluated pipeline is a `1/V`-weighted estimator. Only the stacked construction (+0.023,
+0.006, +0.007) avoids it.

**Centring fix.** The per-fold centring (`cross_validated_variance`, cluster branch) acts only on
the variance. The bias is in the point, so the centring fix cannot cause it. The variance behaves
as expected: SE ratio 0.86, 0.93 and 0.97. The `min(J-2, J-V)` rule lifts coverage from 0.875 to
0.907 at J = 10. The remaining under-coverage is the bias.

**Page reading.** `clustered-few-cluster-tmle.md`, "Readings of the red cells", is correct
("averages one ratio estimate per validation fold ... a ratio of means over few clusters carries a
bias"). It cites no artifact for the mechanism. See M2.

## Key question 2: why the DR-TMLE IID controls are red

The rule is that the IID-arm SE-ratio upper bound (IID SE / empirical SD) must be below 0.80. Red at
equal10 J = 10, 20, 30 and unequal J = 10.

| fit, law | cluster-robust SE ratio | IID SE ratio | IID/CR SE |
| --- | --- | --- | --- |
| DR-TMLE equal10 J=10/20/30 | 1.19 / 1.14 / 1.12 | 0.92 / 0.85 / 0.83 | 0.77 / 0.75 / 0.74 |
| stacked TMLE equal10 J=10/20/30 | 0.98 / 1.00 / 1.00 | 0.72 / 0.73 / 0.72 | 0.73 / 0.72 / 0.72 |
| DR-TMLE unequal J=10 | 1.04 | 0.75 (upper 0.82) | 0.72 |

- The control does separate the two variances. The IID SE is 23 to 26% below the cluster-robust SE,
  the same as the TMLE fits. Replication count is not the problem: with 4,000 replications per cell
  the intervals are tight.
- The cells are red because the control's ceiling is absolute against the empirical SD. The
  DR-TMLE cluster-robust SE is conservative at 10 to 30 equal clusters: the SE-ratio CI lower
  bounds are 1.07 to 1.11, above 1. The IID SE from the same inflated curve rises with it. At the
  equal10 law the design effect is mild (IID/CR about 0.72), so the 0.80 ceiling leaves about 10%
  headroom, and a 12 to 19% over-estimate pushes the control over it.
- This is a design issue in the control, plus a real reading: **the DR-TMLE cluster SE is
  conservative at few clusters.** The positive arms pass, with coverage 0.953 to 0.954 below the
  0.99 ceiling. The same pair is calibrated at J = 200 in Study A (0.996) and at large n in the IID
  DR-TMLE studies (0.96 to 1.03). I did not probe the cause. Small-n noise in the reduced-regression
  terms of the DR-TMLE curve is the likely candidate.
- The page reading "The control does not separate the two variances on these fits" is inaccurate.
  See M1.
- Future design: gate a control on IID/CR, or on the paired coverage gain as Study A's
  `_paired_cell_verdicts` does, not on an absolute SE/SD ceiling, which a conservative positive
  arm fails automatically.

## Git order of policy changes against runs (verified from commit and log timestamps)

| time | event |
| --- | --- |
| before c0f6aa7f | Study A route declared in X24-plan 3.3 (gated, then diagnose, then fix or switch to reporting before one re-run). Study B `publication_policy="reporting"` already in c0f6aa7f |
| ~18:52-19:00:55 | A1 (first full run), red: DR-TMLE pair SE ratio 5.37, fold-evaluated covariate pair coverage lower bound 0.918 |
| 19:02:35 | 3e348a96: DR-TMLE g_bounds 1e-9 to (0.01, 0.99) in both studies, and A to reporting with F28 |
| 19:02:37-19:11:23 | A2, the one re-run: 1 red, the covariate pair |
| 19:11:36-20:05:58 | B1 aborted in summary on lost replications (LTMLE J=10, 1 of 4,000 per law). No verdict was produced |
| 20:06:51 | 0f44326a publishes A2 |
| 20:11:13 | 1531d93a: J=10 LTMLE dropped, LTMLE floor 20 (orchestrator decision recorded before the re-run) |
| ~20:11 | B2 started and was killed during the primary phase (no verdicts) |
| 20:12:04 | 1cd6f2c9: declared run form |
| 20:12:13-20:18:09 | A3 re-executes A2 under the run form, byte-identical result files (manifest commit 1cd6f2c9, clean) |
| 20:18:26-21:02:45 | B3, the one run (manifest commit 6b704f53, clean) |
| 21:04 / 21:36 | 525cd8a7 publish, 8d2650b0 F28 ledger |

I found no policy, margin, budget, law or learner change after a verdict was seen.
`git diff 1cd6f2c9..HEAD -- src tests/studies` touches only `tests/studies/evidence/red_cells.py`,
so the manifests describe the code that ran.

**Study A setup fix: legitimate.** The declared route allowed "if a defect is found, fix it and
regenerate". The fix is a numerical guard on a fitted reduced treatment regression, matching
`canonical_drtmle.G_BOUNDS`. It does not change the law's estimand: the true propensity
expit(0.3 W1 + 0.6 W2) reaches 0.01 or 0.99 only at about 6.8 SD of its logit. Two outlier fits
(curve entries 4.7e5) caused the SE ratio of 5.37, while the bias was fine.
- LOW L1: the commit, the module docstring and the plan justify the fix by "the plan's 'reduced
  learners as in the canonical DR-TMLE study'". Bounds are not learners. State the justification as
  "the canonical DR-TMLE study's bound convention for a fitted treatment regression; the true
  propensity never reaches 0.01".

**Study B grid change.** Plan 3.4 says "Choose before the full run and never after it". Dropping
the J = 10 LTMLE cells after B1 contradicts that literally. It is acceptable for three reasons: B1
produced no verdict, the orchestrator recorded the decision before the re-run, and the package
floor rose to 20, so no shipped interval lacks a measurement. Seeds are per `(sizes, J)` stream,
so the remaining cells are unchanged. LOW L2: say "after a full run that produced no verdict" in
the PR body, not only "pre-verdict".

## MEDIUM

**M1. The F28 closing conditions do not fit 7 of the 9 cells, and F28 has no DR-TMLE row.**
The owner-row acceptance (`roadmap.md:265`) asks for "a published small-sample correction or
reference for the cluster-summed TMLE curve, and a registered study whose listed cells pass". A
variance or reference correction cannot remove a point bias, so the 3 bias cells cannot close that
way. The 4 DR-TMLE controls need either a calibrated (less conservative) DR-TMLE cluster variance or
a redesigned control. The F28 section table has no row for the DR-TMLE controls or for the
conservative DR-TMLE SE at 10 to 30 clusters. Add:
- (a) bias cells: close with a fold-evaluated point construction whose ratio bias at 2 to 6
  clusters per fold is inside 0.25 SD, or as a standing recorded reading (the RM18 / X8 owner form).
  The plan's declared owner text already had a "recorded finite-sample reading" clause for J = 4.
- (b) DR-TMLE controls: a row stating the measured over-estimate (SE ratio 1.12 to 1.19 at equal10),
  IID/CR 0.74 to 0.77, and closing by a calibrated DR-TMLE cluster variance or a recorded reading.
- Fix the page reading "does not separate the two variances". The IID SE is 23 to 26% below the
  cluster SE. The ceiling fails because both SEs are inflated.

**M2. No user-facing caution and no witness for the fold-evaluated ratio bias.**
`cv-tmle.md` and `inference.md#clusters` say nothing about the `1/V` point bias with `id=` at
outcome-related sizes. Meanwhile the shipped fit stamps a t interval at 10 to 39 clusters, where
the registered cells read coverage lower bounds of 0.894 and 0.908, and 0.13 SD bias even at
J = 200, V = 5. Add one sentence to `cv-tmle.md` (clusters) with the measured numbers and the
remedy, which is the stacked report (the default). Add a cheap witness, for example a fast unit
test or diagnostic that reproduces the oracle table above (pure law, about 1 s per J at a few
thousand draws), so the page's mechanism claim names an artifact (CLAUDE.md: evidence for each
material claim). The orchestrator should decide whether `cv_evaluation=True` with `id=` at few
clusters per fold should stay inferential. The red cells are reporting, so this is a policy call,
not a defect.

## LOW

- L1 and L2: above.
- L3: the F28 section says "where the stacked fit reads 0.14". That holds only at 10 clusters
  (0.10 and 0.06 at 20 and 30). Give all three or say "at 10 clusters".
- L4, provenance: `tests/studies/canonical_tmle.py` is missing from both `StudyRecord.modules`
  lists. That is a registration omission, not a gap opened by a result-neutral refactor, which is
  what the ledger route is for. The two `provenance-revisions.md` rows are factually right and the
  test passes. But because `modules` still omits the file, the next regeneration will not close
  the rows ("Remove the row when you regenerate"). Add the module to both records so it will.
- L5: the B3 log has thousands of sklearn `LinAlgWarning` lines (ill-conditioned Hessian, lbfgs
  fallback) from the unpenalized logistic at 10 clusters. No failed replication resulted. This is
  noise only.

## Checks performed

- LF and hashes: every result file in both manifests matches its sha256. The text files are `i/lf
  w/lf`. Both manifests record `cleverly_worktree_clean: True`. B records `ltmle_source_commit
  338c029`.
- `pytest -n 8` on test_clustered_unequal_study, test_few_cluster_reference, test_study_provenance,
  test_method_evidence, test_longitudinal_cluster_status and test_inference_status_registry: 2918
  passed, 230 skipped.
- Red-cell ledger: `red_cells.CLAIMS["F28"]` lists exactly the 9 red rows. `red-cells.md` shows 9.
- Page numbers I checked against `properties.csv`: 0.61, 0.43 and 0.32 SD; 0.875 to 0.907; stacked,
  in-sample and DR-TMLE 0.14, 0.14 and 0.17 at J = 10; covariate pair 0.9325 (0.918). All correct.
