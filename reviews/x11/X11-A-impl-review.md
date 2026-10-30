# X11 PR A implementation review (fold targeting (h), weights (k), clusters (l))

Reviewed: `git diff df13329..0416de2` on `claude/project-thread-6siw1b` against
`X11-plan.md` rev 2.1, section 2.1, and `reviews/x11/X11-plan-review.md`.

## Verdict: APPROVE WITH CHANGES

The engine is correct for all three compositions. A learned-rule fit only supplies a one-hot
`RegimeSet` (`_learned_rule_regimes`), and every lifted path is the shipped regime path:

- fold targeting runs through `TMLE._solve` → `_solve_by_fold`, with `data.weights[test]`;
- the fold-local weight normalisation goes through `_validation_weights` on the pooled solve;
- the fold estimates and the variance come from `_average_over_folds(..., cluster=data.cluster)`;
- the few-cluster reference comes from `ClusterReference.with_fold_evaluated`. I measured
  `reference_df = 25 = min(J-2, J-V)` at J = 30 and V = 5;
- the rule reads the weighted outcome fit through `fit_on_rows(..., weights[rows])`.

`LearnedRuleRecord` is built from `cv_detail`, which is set under fold targeting as well. I ran
the downstream surfaces on weighted, clustered and fold-targeted learned-rule fits (n = 403):
`refute` (`random_common_cause`, `subset`, `bootstrap_stability`), `simulated_confounding` and
`truncation_curve`. All of them run. A clustered fit asks for `latent_level=`, as the shipped
rule says it should. No support row matches any of the new fits (finding 3 below).

The findings below are mostly about places that still describe the old refusals, one remedy that
no longer runs, one public helper that silently returns the wrong thing, and two plan witnesses
that are missing.

### Mutation runs (`tests/unit/test_learned_rule_compositions.py`, patched with a pytest plugin)

| mutation | tests that fail |
| --- | --- |
| global weight normalisation in `_validation_weights` | `test_fold_constant_weights_reproduce_the_unweighted_fit` (W-k3) |
| `_average_over_folds(cluster=None)` (row variance) | `test_the_clustered_variance_exceeds_the_row_variance` (W-l1), `test_clusters_of_one_row_reproduce_the_row_point` (W-l2) |
| pooled ε forced on a learned-rule fit that asked for fold targeting | W-h1 (largest fold score 7.11), W-h2 |
| outcome learner fitted unweighted | `test_the_fit_rule_is_the_weighted_rule_of_each_training_fold` (W-k1) |

Every witness that exists fails when its component is wrong. Targeted runs:
`test_learned_rule_compositions.py` and `test_learned_rule_refusals.py` give 110 passed. The
learned-rule refute, simulated-confounding and Gateaux files, `test_support_label.py`, the
capability sweep (`-k learned`), `test_documentation_prose.py` and
`test_documentation_links.py` all pass. One test fails:
`test_learned_rule_study_harness.py::TestTheSeedRules::test_no_smoke_sample_seed_is_declared`
(135,963 ≠ 64,310). The cause is the uncommitted study files in the working tree
(`tests/canonical/learned_rule_run.py` modified; `tests/studies/learned_rule_compositions*.py`
untracked), not commit 0416de2. Whoever commits the study must update that count.

## Findings

### 1. MAJOR: on a learned-rule fit, the one-cluster-fold refusal offers a remedy that is refused

- **Location:** `src/cleverly/estimators/tmle.py`, the per-fold cluster check (around lines
  3815–3860, `stacked = "the stacked report (cv_evaluation=False, ...)"`), and
  `docs/technical-reference/cv-tmle.md` (the row "`cv_evaluation=True` or
  `targeting_scheme="fold"` with `id=`, and a validation fold that holds 1 cluster").
- **Problem:** before this PR, `id=` never reached a learned-rule fit, so this refusal could not
  fire there. Now `TMLE(learned_rule=LearnedRule()).fit(..., id='c')` with 6 clusters in 5 folds
  raises: "... Request at most 3 folds (CrossFitting(n_folds=...)), or use the stacked report
  (cv_evaluation=False, CrossFitting(fold_evaluation=False))." The second remedy then meets the
  learned-rule X11 (e) row. That breaks the rule that every remedy runs as written, which the
  learned-rule refusals otherwise keep with `LEARNED_RULE_REMEDY` and `_in_sample_offer`.
- **Evidence:** I reproduced it with both `targeting_scheme="pooled"` and `targeting_scheme="fold"`.
- **Fix:** when `self.learned_rule is not None`, drop the stacked clause (or replace it with the
  learned-rule clause), as `_in_sample_offer` does for the in-sample offer. Add a learned-rule
  clause to the cv-tmle.md row. Add a test that the refusal names no forbidden route, and that
  the fold-count remedy fits (n_folds=3 on 6 clusters).

### 2. MAJOR: other places still say these compositions are refused

- **Locations and fixes:**
  - `src/cleverly/estimators/tmle.py:714-722`, the `learned_rule` parameter docstring: "The fit
    needs ... `targeting_scheme="pooled"` ..." and "It also refuses ... `weights=`, `id=` and
    `strata=`". Drop `targeting_scheme="pooled"`. Replace `weights=` and `id=` with
    "estimated weights (`weights_estimated=True`)".
  - `docs/technical-reference/scope-and-refusals.md:101`: lists `weights=` and `id=` as
    `implementation_gap`, and says "X11 parts (i) to (n) hold the repeats, the intermediate
    variable, weights, clusters, strata ...". Change this to estimated weights and part (k2).
    Also fold-targeted, weighted and clustered fits now exist, under the experimental label.
  - `docs/architecture-invariants.md:373`: the rule "one pooled fluctuation | `cv_evaluation=True`
    with `targeting_scheme="pooled"`; every other scheme refuses before any learner" is now false.
    Restate it as "one fluctuation per fit (pooled) or per validation fold
    (`targeting_scheme="fold"`)". Keep the fold-evaluated requirement.
  - `docs/technical-reference/hard-stop-review.md:152`: "F27 | 7 `weights=`; 8 `id=`; 9
    `strata=`". This uses numeric row references and names lifted rows. Update it to the
    remaining strata row, cite (k2) for estimated weights, and remove the numbers (plan section 1).
    Line 178 ("X11 (i) to (n) ... Part (l) uses the few-cluster rules") should drop (l).
  - `src/cleverly/estimators/ctmle.py:2302` ("Row 1 of the learned-rule refusal table"): this is
    still correct, but it is a numeric prose reference that the plan said PR A removes. NIT
    severity.

### 3. MAJOR: the equal/unequal cluster-size label rule has nothing to implement it with

- **Location:** `docs/technical-reference/point-treatment-tmle.md`, "Fold targeting, weights and
  clusters": "Equal cluster sizes keep the fold-evaluated point free of the ratio bias ... A fit
  with unequal sizes therefore carries the experimental label." Relevant code:
  `src/cleverly/_support.py:point_key`.
- **Problem:** `SupportKey` has no cluster-size axis. `dependence` is
  iid/clustered/t/below_floor, and `qualifiers` holds only `strata` and `known_mechanism`. Once
  the study registers a clustered learned-rule row (J = 200 of size 10), that row will match
  unequal-size fits too. The plan's decision 2 cannot be carried out as written. Today every
  `id=` learned-rule fit is experimental. I checked equal sizes (nearest row
  T10.fold_evaluated, "differing on family"), unequal sizes, weighted, fold-targeted, and
  weights with clusters. Fold targeting is nearest T04, weights nearest T24 "differing on
  weighting", and none matches T24. So the doc sentence is true only by accident, and it implies
  that equal sizes are supported now.
- **Fix:**
  - Now: reword the docs. Every fit with `id=`, `weights=` or `targeting_scheme="fold"` carries
    the experimental label until the `learned-rule-compositions` study registers its rows.
  - Before registration: add a key qualifier (for example `unequal_clusters`, set from the
    realized cluster sizes) to `point_key`, or register the clustered cell with a row that
    cannot match unequal sizes. Raise this with the plan owner and the study design reviewer.
  - Add a label test (finding 8).

### 4. MAJOR: the plan's W-k4 Gateaux witness is missing

- **Location:** `tests/unit/test_learned_rule_compositions.py`. The plan, section 2.1 (k),
  lists W-k4.
- **Problem:** the weighted-curve longhand test proves that the code computes
  `(w/ w̄_v)(H(Y - Q*) + Q*(d) - ψ_v)`. It does not prove that this is the derivative of the
  frozen-rule weighted functional. That is the theory check the plan asked for, because the
  tilted-law target is new for this axis.
- **Fix:** add a numerical Gateaux check of the frozen-rule weighted value on a discrete law,
  following `tests/unit/test_influence_gateaux_learned_rule.py`. Use a nonconstant weight that
  depends on W and, as a witness, on A. Add a mutation that drops the weight factor or
  normalises globally, and must fail.

### 5. MAJOR: `cleverly.datasets.learned_rule_truth` returns the unweighted truth for a weighted fit

- **Location:** `src/cleverly/datasets/treatment_rules.py:223-282`.
- **Problem:** the helper refits each fold's rule with `data.weights`, so the rule check passes.
  It then averages `treatment_rule_value(rule)`, which is the value in the untilted population.
  A weighted learned-rule fit targets the tilted-law value. Before this PR a weighted fit could
  not reach this helper. Now it silently returns a truth for a different estimand, which
  CLAUDE.md ("Refuse unsupported but well-posed compositions explicitly") forbids.
- **Fix:** raise `ValueError` when `result.data.is_weighted`, saying the helper integrates the
  unweighted population, and add a one-line test. Clustered and fold-targeted fits are fine as
  they are.

### 6. MINOR: W-k1 has no declared share, and W-k5 is missing

- **Location:** `TestWeights.test_the_weighted_and_unweighted_limits_differ`.
- **Problem:** the plan says the disagreement share is "declared from the projections before any
  run (computed ... by population quadrature)". The test fits on a 400,000-row draw and asserts
  the loose band `0.005 < d < 0.05`. W-k5 is absent: fitting the rule unweighted with a weighted
  fluctuation should move the treated share by at least the declared share minus a tolerance,
  at 400,000 rows or at the population level.
  `test_the_fit_rule_is_the_weighted_rule_of_each_training_fold` asserts only `differs > 0`.
- **Fix:** compute the two projections by quadrature in a helper, declare the share (about 1.7%),
  and assert it within a stated tolerance. Add W-k5 as a fit-level comparison at 400,000 rows,
  or state in the plan that the per-fold mutation replaces it.

### 7. MINOR: W-l1's factor is not tied to a declared intra-cluster correlation

- **Location:** `TestClusters.test_the_clustered_variance_exceeds_the_row_variance`.
- **Problem:** the factor 1.2 at a random-effect SD of 1.5 is not derived. The plan wants the
  intra-cluster correlation declared on the influence-curve scale, computed by quadrature.
- **Fix:** compute the curve-scale correlation ρ for the witness law and assert that the ratio
  exceeds a declared fraction of `sqrt(1 + (m-1)ρ)`. Alternatively, record in the docstring why
  1.2 is safe.

### 8. MINOR: no test pins the experimental label or the few-cluster reference on these fits

- **Problem:** nothing checks that a weighted, clustered or fold-targeted learned-rule fit reads
  `experimental`, or that T24 does not match it. Nothing checks
  `reference_df == min(J-2, J-V)` on a clustered learned-rule fit with fewer than 40 clusters.
- **Fix:** add both checks to `test_learned_rule_compositions.py`. The label test needs
  inverting when the study registers its rows, and that is the intended signal.

### 9. MINOR: the remedies of the new (k2) row are not run in a test

- **Location:** `tests/unit/test_learned_rule_refusals.py`, `TestEachRemedyRunsAsWritten`.
- **Problem:** the refusal names two remedies: declare the weights known, or use
  `TMLE(interventions=[Rule(..., rule_kind='known')])`, "which takes estimated weights". I ran
  both by hand and both fit. No test keeps them working.
- **Fix:** add `test_the_estimated_weights_remedies_fit`.

### 10. MINOR: gaps in the contract text against the plan

- **Location:** `point-treatment-tmle.md`, C6 and the new subsection.
- **Fixes:**
  - C6 omits $J \to \infty$, a fixed number of folds, at least 2 clusters in every validation
    fold, and *bounded* weights. The plan states all four.
  - The plan's note is missing: a marginalised cluster random effect makes a main-terms
    $\bar Q$ learner misspecified, so inference then rests on the C4 / Corollary 3 route with
    $g$ correct.
  - Under `weights=`, $\psi^*_{nv}$ is the *weighted* mean of $\bar Q^*_{nv}(d_i, W_i)$, but the
    step table says "the mean". Say so in the weights row.
  - The ratio-bias sentence holds for unweighted fits only. With weights, each fold mean is a
    ratio of weighted sums whatever the cluster sizes are. Qualify it, or tie it to finding 3.

### 11. MINOR: roadmap wording for X11 (k2) and the delivered parts

- **Location:** `docs/roadmap.md`, X11.
- **Problems and fixes:**
  - (k2) sits under "The hard-stop review adds the parts below ... its refusal cites the part",
    but PR A added it, not the hard-stop review. Move it, or add "PR A adds (k2)".
  - The closing line "now also ships with fold-specific targeting, known observation weights and
    clusters" should say that these run under the experimental label until the
    `learned-rule-compositions` study registers. Otherwise the line contradicts the section's
    own "needs ... a registered study before it ships".
  - The plan says PR A also edits `technical-reference/index.md` row 27. It is untouched, which
    is acceptable if registration does it.

### 12. NIT: W-k3 triggers the counts warning

`TestFoldLocalWeightNormalisation` uses weights `1 + index`, which are whole numbers averaging 3,
so `WeightingWarning` "looks like counts" fires. Use `1 + 0.5 * index`, or filter the warning
explicitly.

### 13. NIT: the record reports row shares on a weighted fit

`LearnedRuleRecord.treated_shares` and `describe()` report the unweighted share of rows ("Share of
units the rules treat"). On a weighted fit the target population is the tilted one. Say "rows",
or add the weighted share.

### 14. NIT: an unrelated test change rides along

The `tests/unit/test_support_label.py` change (string columns compared exactly under pytest 9) is
unrelated to X11. Name it in the PR body, or split it out.

## Plan witness checklist

| witness | status |
| --- | --- |
| W-h1 per-fold score solved; pooled leaves one unsolved | present; the mutation fails it |
| W-h2 stub with blip sign = sign(W1) vs fold-targeted known `Rule` | present; same folds, rule not "treat all" (0.2 < share < 0.8) |
| W-k1 weighted vs unweighted limits; fit rule = weighted refit rule | present; share band not declared (finding 6) |
| W-k2 constant weights smoke | present |
| W-k3 fold-local normalisation with injected nuisances | present; the mutation fails it |
| W-k4 Gateaux | **missing** (finding 4) |
| W-k5 unweighted-rule mutation at 400,000 rows | **missing**; partly covered (finding 6) |
| weighted curve longhand | present; the weightless-curve contrast is nonzero |
| W-l1 clustered > row variance | present; factor not derived (finding 7) |
| W-l2 clusters of one row | present; rebuilt from pieces; point equals the row point |
| W-l3 fold locality | present |
| W-l4 row-variance under-coverage | study-side (not in this commit) |
| strata + fold targeting keeps X61 (b); learned rule meets X11 (m) | present |
| estimated weights refuse before any learner, citing X11 (k2) | present (engine and `CausalStudy.identify`) |

## Refusal order and remedies

The order is now 1–2 configuration, 3–8 data (estimated weights before strata), and 9–12
settings. That keeps the RM24 rule that a refusal with no setting to repair it comes first.
`LEARNED_RULE_CONFIGURATION` no longer names `targeting_scheme`. The engine and method remedy
tests run it as written and pass. The cv-tmle.md row matches it. The one remedy that no longer
runs as written is the shared one-cluster-fold remedy (finding 1).
