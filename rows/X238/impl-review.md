Verdict: merge after fixes.
Blocker 0, major 2, minor 3, nit 1.

Reviewed: 4940e26b...e339dfed, against plan rev 5 (sections 1-4, 6). Check 8 skipped, as told.

## Verified, no finding

- (a) Presence. Printed summaries, short and full, state the note once for: in-sample, stacked, fold-evaluated
  (and its pooled/fold reports), repeated, DR-TMLE, strata, weights, Static and known-rule regimes, 3 arms, shift
  policy, LTMLE in-sample/cross-fitted/repeated/repeated-outcome, SDR, longitudinal MSM, and contrasts and ratios of
  point and longitudinal fits. The branch's own passing tests cover structural, blip, effect curve, score, targeting,
  E-value and bootstrap. AdaptiveIPTW withholds its clustered interval, so it prints nothing. Exceptions: finding 3.
- Unclustered: none. Replicate weights: 0 conditions and no count over 3,347 estimate observations (repeats
  included) made by test_replicate_weights.py and test_replicate_weights_longitudinal.py.
- (b) The count reaches no df, floor, label or interval. `reads` is used only by `ClusterReference.sampled`;
  `effective`/`reference_df` read `arms`/`arms_of`. The test's `arms_of` mutation control is part of a passing module.
- (c) Right for strata (15/45/60), zero weight (11 of 14 treated clusters), ATT/ATC (8 of 8/32), three arms, and
  censoring before the last node. Wrong for missing outcomes and last-node censoring: finding 1.
- (d) `1 - .05^(1/J)` is right for absent kinds under independent clusters, and the note says it is not a safe limit.
- (e) pickle, deepcopy, `dumps`/`loads` keep count, support and note; `save`/`load` is in the branch's tests.
- Mutation: forcing `sampled_clusters` to return the total fails 7 tests.
- Passed: test_cluster_population, _replicate_weights, _replicate_weights_longitudinal, _longitudinal_cluster_status,
  _few_cluster_learned_rule, _learned_rule_ep, _clustered_cross_fitted_ltmle, _effective_clusters,
  _cluster_interval_floors, _longitudinal_learned_regimen, _cluster_status, _riesz_support, _longitudinal_policy_msm,
  _sweep_coverage; ruff on the changed files; mypy on cluster.py, _estimand_kinds.py, _support.py.
- Check 7: no new exemption. Check 9: no nuisance read added.

Not settled: test_riesz_longitudinal.py hit my 200 s timeout, so no verdict. Learned rules on clusters were not
fitted by hand. The plot-matrix tests were not run.

## Findings

### 1. major. The count includes clusters with no observed outcome
`src/cleverly/estimators/_estimand_kinds.py` `point_arms_read`; `src/cleverly/longitudinal/estimator.py:5486` `_arms_read`.

Arms are `treatment == code`, whatever `delta` says. `_follow_arms` stops at uncensored through node t-1, so censoring
after the last treatment is also ignored. A cluster with no observed outcome in the arm cannot show its kind.

| fit, 40 clusters | note reads | clusters with an outcome in the arm |
| --- | --- | --- |
| TMLE with `delta`, 15 clusters have no outcome | 40 | 25 |
| TMLE with `delta`, 30 clusters have no treated outcome | 40 for `ate`, `ey1` | 10 |
| LTMLE, 25 clusters censored at the last node | 40 | 15 |
| LTMLE, the same 25 censored at node 1 | 15 | 15 |

In row 2 the note prints 7.2%; the share is 25.9%. The error always understates the risk. Plan section 2 defines
`J` by rows of the arm and does not mention missingness, so this is a gap in the plan too.

Fix: intersect the `reads` masks with `data.observed`, and with `uncensored_through(horizon)` on a longitudinal fit.
Keep `arms_of` unchanged. A continuous treatment then reads `(observed,)`, not no arms. The group words must say
"with an observed outcome" when that is what leaves clusters out. Add the four rows above as tests.

### 2. major. Several changed paths have no test that fails without them
Plan section 4 promises a walk over the public entry points and a retarget check; neither is in
`test_cluster_population.py`. Seven in-memory mutations passed every module I ran them against:

| removed | modules run |
| --- | --- |
| count in `median_estimates` (`influence.py`) | cluster_population, support_surfaces |
| count in `transform_estimate` (`results.py`) | the same |
| condition in `with_sparse_note` (`_arm_leverage.py:1009`) | the same |
| condition in `zipper` | the same |
| condition in `exposure_ranking_support` | those and rank_exposures_max_t |
| `contributors` for longitudinal policies and MSM | cluster_population, longitudinal_cluster_status |
| `sampled_clusters=None` in `with_linearized` (`replicate.py`) | cluster_population |

Only two other test files name the condition (test_support_label, test_outcome_tail_grid); I did not run the mutations
there. By reading, also untested: the quadrature relabel (`tmle.py:5510`), `two_phase._rebuilt`, the truncation curve
and the simulation records. Behaviour was right where I ran it (repeats, MSM, ranking, truncation curve, replicates).

Fix: one parametrized test over repeats, longitudinal MSM and policy, a truncation replay, ranking, zipper and a
replicate fit, asserting the condition count and `sampled_clusters`.

### 3. minor. The condition repeats when records differ
Plan section 4 asks for once in the assessment and the interval plot.

- `assessment.py:5425`: a fit on 60 clusters with strata of 15 and 45 has 5 distinct reasons, and the
  `nuisance_models` item prints the condition 5 times.
- `plotting/_core.py:1833`: the forest and curve notes of the same fit print it 5 times.
- `plotting/_curves.py:169` `_band_note`: an LTMLE risk curve with a band prints it twice, once from
  `_support_notes` and once inside the band's reason. The other `_band_note` callers share the pattern.
- `exposure_ranking.py:1027`: a clustered `max_t` ranking prints it in the adjustment note beside the cluster note.
  The `bh` ranking prints it once.

The binary condition repeats the same way in the assessment (5 times). Fix: print the standing conditions once and
each reason through `additional_support_reason`, as `_support_notes` now does.

### 4. minor. A derived estimate can name the wrong group
`influence.py` `fewest_sampled_clusters` turns any "arm" count into "smallest_arm" when there are two inputs. By
reading: a contrast of `ey1[v=0]` and `ey1[v=1]` reads one arm in two strata, and its note would say "in the smaller
treatment group". Fix: words that hold for both, such as "the smallest group it reads".

### 5. minor. Known counts are dropped for structural, blip and effect-curve notes
`structural.py:2686`, `blip.py:1604` and `_summary/_effect_curve.py:117` print the condition with no number. The plan
allows "arms not known", so this is conformant; the structural regimens and a two-arm effect curve do know their arms.

### 6. nit. "smaller treatment group"
The group is the arm in fewer clusters, which can hold more rows. "The treatment group in fewer clusters" is exact.
