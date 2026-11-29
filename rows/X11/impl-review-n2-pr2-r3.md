# Re-review 3: X11 (n2) PR 2, limits (branch `claude/x11-n2-limits`, head e7d9ad0)

Reviewer: a fresh, narrow re-reviewer. Scope: whether fix commit 5e3416d (`git diff fb06cc6..5e3416d`)
corrects the findings of `impl-review-n2-pr2-r2.md`, any new defect it introduces, and the merge
e7d9ad0 (claude/x11-n2 with main and #884).

Check scripts are in the session scratchpad and are described under Reproduction. Mutations ran on a
scratch copy of the tree (`src/` and `tests/unit/` copied, the other `tests/` entries symlinked,
`tests/conftest.py` copied so its checkout guard resolves). The worktree was not modified.

Counts: **0 blockers, 1 major, 2 minor, 5 nits.**

## What checks out

- **The clamp is valid and is applied to both sides.** `_limit` (`omitted_variable.py:3717-3721`)
  takes `min(limit, point_end)` on the lower side and `max(limit, point_end)` on the upper, with
  `point_end = _edge(draws, signed_strength)`. That is the same median-rule formula that gives
  `bounds.lower` and `bounds.upper` (`:3516-3519`), so the clamped limit equals the published point
  end exactly. Let $U_u$ be the unclamped limit. The clamped one is $\max(U_u, \hat\theta + S\hat B_P) \ge U_u$
  on every sample, so $P(U_c \ge T) \ge P(U_u \ge T)$ for the target $T = \theta + S\sigma\bar\nu$.
  The argument needs no differentiability at $B_L = B_P$. Median over draws, the stopping-rule margin
  and the range-logit or MOVER readings are all applied before the clamp, which only moves a limit
  outward. The clamp applies whenever any draw reads a non-point scale (`_reads_limit_scale`), and
  a limit that reads the point scale already lies outside its point end.
- **The limit robustness value reads the clamp.** `signed_gap` calls `_limit` (`:3768-3769`), so the
  root solves `side * (max(point_end, unclamped) - null)`, which is monotone in the strength when the
  unclamped limit is. The bracket `distance / max(limit scale, point scale)` (`:3795`) is safe because
  the clamped limit reaches the null no later than the point end does, and the doubling loop covers
  the rest. The limit value can no longer exceed the point value.
- **`_limit_scale` returns the stored scale with its own curve**, so `max_bias_limit` and
  `max_bias_upper_limit` describe what the unclamped limit reads (old n6), and the docstrings and
  validation-methods.md:1186-1192 say the clamp is conservative, not exact, at the boundary (old m1).
- **The effective count is defined soundly for the shipped settings.**
  `disagreement_counts` (`_rule_bound.py:221-249`) takes Kish's $(\sum w)^2/\sum w^2$ over the fold's
  validation rows where `m_alpha != 0`, which is scale-free in the weights. Fold rules are
  deterministic `int8` codes (`learned.py:1616`), so for a static or deterministic comparator
  `m_alpha` is exactly 0 where the densities agree (the weight `g*_d - g*_K` is 0) and
  $1/g(d) + 1/g(K) > 0$ elsewhere. A survey through `_bound_rows` confirms it: on `known_regimes`,
  `plan_natural` ("vs offer"), `three_arms` and `intermediate_0`, the rows with `m != 0` are exactly
  the rows with a nonzero Lemma 3 score in every fold. Strata: `_restrict_to_stratum` multiplies
  `m_alpha` by the stratum indicator, so the count is the fold's stratum rows that disagree. The
  intermediate: `m` depends on $W$ only, so every disagreeing row counts. More than two arms: each
  arm other than the comparator gives $1/g(d) + 1/g(k)$. A stochastic comparator makes every row
  informative. That is right for this criterion, because the score is then spread over the fold
  and its t-ratio does not depend on how close $K$ is to $d$. Repeats are checked split by split.
- **The m3 fix holds.** The count runs before `fold_norm_scale` whatever the point $\nu^2$, so a
  zero point $\nu^2$ from a fold rule equal to the comparator gets the agreement text.
  `_ZERO_BIAS_LIMITS_REFUSAL` now names $\nu^2 = 0$.
- **The n5 deviation is acceptable.** `_has_limits` (`:3625-3629`) requires a curve on both sides, and
  `SensitivityBounds` stores the two limits together. Withholding the `sup_side` limit, which needs no
  fold norm, is conservative: it loses information but states nothing false. The refusal texts now
  say so. See n4 for the summary note.
- **The witnesses are non-vacuous.** I ran six mutations over `test_learned_rule_bound_limits.py` and
  `test_sensitivity_limit_coverage_registry.py` (96 tests). With no mutation, all 96 pass.
  | mutation | result |
  | --- | --- |
  | every row informative (`np.ones` for the mask) | 3 fail (both agreement fixtures, the split-mean refusal) |
  | unweighted count (`chosen.size`) in place of Kish | 1 fails (the by-hand Kish test) |
  | clamp at $\hat\psi$ (`_edge(draws, 0.0)`) | 2 fail (both sides of the clamp test) |
  | clamp on the lower side only | 1 fails (`[1.0]`) |
  | `<` changed to `<=` at the minimum | passes (n2) |
  | the robustness value's `_limit` run with the clamp disabled | passes (n2) |

  The clamp test's witness (`max_bias_upper_limit < max_bias_upper` on `known_regimes`) holds. The
  tenfold shrink binds the clamp, and with the clamp disabled the limit lies inside the point bound.
  The mechanism test triples the representer with `m` kept, so the counts are unchanged and the fold
  estimates go negative. Returning the agreement refusal from that branch would fail it.
- **The merge loses no text.** In `learned.py`, `LEARNED_RULE_LIMITS` and `OPTIMAL_RULE_LIMITS` (this
  branch) and main's `OPTIMAL_RULE_REPLAY_*_REFUSAL` are all gone. No reference to them, or to
  `FOLD_NORM_FLOOR`, remains in `src`, `tests` or `docs`, and `_X11_N2` is still used. In
  `point-treatment-tmle.md`, main's replay, placebo and empty-level-cell text (`:2307`, `:2441`,
  `:2593-2605`, `:2615-2616`, `:2759`) sits beside this branch's limits text (`:1640-1645`,
  `:1985`, `:2062`, `:2234`, `:2308`, `:2352`, `:2616`, `:2729-2757`). `scope-and-refusals.md` keeps
  main's empty-level and replay rows and this branch's "bound with its limits" rows. `index.md:27` and
  `learned-rule-stacked.md` no longer say the cross-fitted limits refuse. The user guide
  (`learned-rules.md:200-206`, `:283-289`) keeps both sides. `test_refusal_codes.py` passes
  (73 tests).

## Major

### M1. The `fold_norm_mechanism` refusal fires on sampling noise under a correct treatment model, and its text blames the model

`src/cleverly/sensitivity/omitted_variable.py:2357-2359` (the `nu_bar <= 0.0` branch) and `:2472-2491`
(`_FOLD_NORM_MECHANISM_REFUSAL`); `src/cleverly/_summary/vocabulary.py:4477-4483`
(`limits_withheld_fold_mechanism`); `_rule_bound.py:60-72` (the `FOLD_DISAGREEMENT_MIN` rationale);
`docs/technical-reference/validation-methods.md:1213-1223`.

This is r2's M1 problem in a new place. Ten disagreeing rows give a t-ratio near 3 only at
$g = 1/2$. There the per-row score $2(1/g_1 + 1/g_0) - 1/g_A^2 = 4$ is constant, so all of the
variance comes from which rows disagree. With heterogeneous propensities the score on a disagreeing
row is heavy-tailed. A row whose received arm has $g_A = 0.1$ scores
$2(10 + 1.11) - 100 \approx -78$ against a mean of $1/g_1 + 1/g_0$. So a fold that passes the count
still has a sizeable chance of $\hat\nu_v^2 \le 0$ with the **true** $g$, where the Lemma 3 remainder
is zero. I simulated one fold's sum of scores with the true mechanism, $g_1 \sim U(\ell, 1-\ell)$,
$A \sim {\rm Bernoulli}(g_1)$, and $k$ disagreeing rows (`mech_noise.py`, 200000 replicates):

| $g_1$ range | $k = 10$ | $k = 15$ | $k = 20$ | $k = 40$ |
| --- | --- | --- | --- | --- |
| [0.1, 0.9]: P(fold $\le 0$), P(any of 5) | 0.059, 0.26 | 0.030, 0.14 | 0.017, 0.08 | 0.002, 0.01 |
| [0.05, 0.95] | 0.098, 0.40 | 0.090, 0.38 | 0.082, 0.35 | 0.044, 0.20 |
| [0.02, 0.98] | 0.090, 0.38 | 0.088, 0.37 | 0.088, 0.37 | 0.085, 0.36 |

In those fits the refusal says the fold's "treatment mechanism fit is further from the truth than
its representer is large", the summary says the result "points to a treatment model too far from
the truth", and the alternative is "refit with a better-specified treatment model". All three are
false when the mechanism is correct, and the advice cannot help. The point-$\nu^2$ check at `:2011`
makes the same inference, but over all $n$ rows, where noise alone rarely makes the estimate
negative. On a fold of 10 to 40 informative rows it often does. When the count passes and the
estimate comes out small but positive, the limits ship. The curve then divides by a $2\hat\nu_v$ that
noise has shrunk, so those limits are wide rather than wrong. The rationale sentence "10 rows give
a t-ratio near 3" is scoped to $g = 1/2$ in the constant's comment and in validation-methods.md, but
the PR body (`pr-body-n2-limits.md:49`) and the threshold's design read it as general. No shipped
fixture reaches this case: the smallest passing count is 20, and no fixture refuses with the
mechanism key.

Fix. Add the t-ratio criterion that r2 proposed, which the remediation did not adopt. Compute each
fold's weighted standard error $\widehat{\rm se}_v$ of $\hat\nu_v^2$ from its held-out scores.
- When $\hat\nu_v^2 / \widehat{\rm se}_v < 3$ (or $\hat\nu_v^2 \le 0$ with $|\hat\nu_v^2| \le z\,\widehat{\rm se}_v$),
  refuse with a neutral key and text, for example "the fold norm is not estimated precisely enough
  for a normal limit: its estimate is within sampling error of 0".
- Keep `fold_norm_mechanism` and its model-misfit wording only for $\hat\nu_v^2 < -z\,\widehat{\rm se}_v$,
  where noise is an unlikely explanation. Even there, "points to" is the right strength and "is
  further from the truth" is not.
- Add a witness: a synthetic fold with the true $g$, at least 10 disagreeing rows and a noise-negative
  sum. Assert the neutral text, and assert that the tripled-representer case keeps the mechanism text.
- Reword the constant's rationale so that 10 rows is a necessary floor and the t-ratio the operative
  check.

If the t-ratio is not built, at least reword `_FOLD_NORM_MECHANISM_REFUSAL` and
`limits_withheld_fold_mechanism` so they say the estimate "is not positive, from sampling noise on
few rows or from a treatment-model fit the derivation does not cover". Also drop "refit with a
better-specified treatment model" as the only alternative.

## Minor

### m1. The count is a row count on clustered fits

`_rule_bound.py:243-248`; `omitted_variable.py:2351-2354`.

The rationale is that the fold mean must be carried by enough independent units for a normal
limit. On a fit with `id=`, the variance rule is cluster-robust (`cross_validated_variance` with
clusters), so the unit is the cluster. Ten disagreeing rows in two clusters pass the count, yet the
fold mean then rests on two independent units. On the shipped `clustered` fixture, each fold's
informative rows fall in 23 or 24 clusters across 73 to 88 rows, about 3.5 rows per cluster
(`cluster_count.py`). A contrast there with 10 to 30 disagreeing rows a fold would rest on 3 to 9
clusters. Fix: when `data.cluster` is set, take the Kish count over cluster totals of the weights of
the informative rows, $(\sum_c W_c)^2 / \sum_c W_c^2$, and add a test with a clustered fit whose
informative rows sit in few clusters.

### m2. A value, or a small stratum, refused by the count gets the agreement text

`omitted_variable.py:2453-2470` (`_FOLD_NORM_LIMIT_REFUSAL`); `vocabulary.py:4471-4476`;
`_rule_bound.py:72` ("A value differs from no comparator, so every row counts").

For a value the count is the Kish count of all the fold's rows, or of the fold's stratum rows for a
stratum value. It can fall below 10 when a stratum has fewer than about $10V$ rows, or when the
weights concentrate (Kish over lognormal weights is about $e^{-\sigma^2} n_v$). The refusal then
says "a fold rule agrees with the comparator", and the summary says "the learned rule differs from
the comparator on too few of the rows". A value has no comparator, so both statements are false.
The cause is a small stratum or a concentrated weighting. `_FOLD_NORM_MECHANISM_REFUSAL` has the same
wording ("differs from the comparator on enough rows"). Fix: word both texts by the rows that carry
the fold norm: "fewer than 10 effective held-out rows carry the fold norm: the rows where the rule
differs from the comparator, or for a value the fold's rows in the parameter's population". The
alternative is to pick the text from `parameter.versus is None`. Add a test that raises the minimum on a
stratum value and checks the text.

## Nits

- n1. The natural-course comparator does not fit the mask's description.
  `disagreement_counts`' docstring says "the rows where the fold rule's density differs from the
  comparator's", and the constant says the score "is zero elsewhere". For `vs natural course`,
  `m = (1 - 1{A = d})/g(d)` is 0 on rows with $A = d(W)$, while the score there is
  $-(1/g(d) - 1)^2 \ne 0$. On `plan_natural`, `m != 0` on 30 to 41 of about 81 rows, and every row has
  a nonzero score. The rows with $m = 0$ carry 20 to 35% of $\sum|\text{score}|$. The count, which is
  the rows where the observed arm differs from the rule, is still a reasonable proxy for this
  criterion, because it is the rows with $A \ne d$ that carry the mean. Say so in the docstring and in
  validation-methods.md:1214-1216 ("for the natural course, the rows whose received arm differs from
  the rule") rather than claiming that the score vanishes.
- n2. Two pieces have no witness. Running the robustness value's `_limit` with the clamp disabled
  passes all 96 tests, so nothing checks that `robustness_value_ci` reads the clamp. Changing `<` to
  `<=` at `FOLD_DISAGREEMENT_MIN` also passes. In
  `test_the_clamp_holds_a_limit_at_its_point_end`, assert that the shrunk fit's limit robustness value
  equals the point robustness value on the clamped side. Add a test that sets the minimum to the
  fit's smallest count exactly and asserts no refusal.
- n3. When the clamp binds, `bounds.limit_scale` still reads `fold_norm_mean` (or `majorant`) and
  nothing records that the limit is the point end. That is documented (validation-methods.md:1191-1192)
  and conservative. A flag or a summary clause would let a reader tell a clamped limit from a computed
  one.
- n4. The note `limits_withheld_fold_norm` (`vocabulary.py:4471-4476`) says "the bias scale the
  limits read has no usable standard error". On an optimal-rule contrast the `sup_side` limit reads
  the exact or majorant scale, which has one. The refusal texts carry the "published as a pair"
  sentence, and the note should too.
- n5. "It binds only when the point scale exceeds the limit scale by more than $z\,\widehat{\rm se}$"
  (`_limit` docstring, validation-methods.md:1189-1190) is exact on the identity scale only. Under the
  range-logit and MOVER readings the margin is the transformed one. Say "by more than the limit's
  sampling margin".

## Reproduction

The scripts are in `/tmp/claude-0/-home-user/29cbd1d7-040c-5eb2-854c-e5b7734d535d/scratchpad/r3/`.
Run them from the worktree with `PYTHONPATH=src:.`.

- `mask_survey.py`, `mask_survey2.py`: per fold, the rows with `m != 0`, the rows with a nonzero
  score, the share of $\sum|\text{score}|$ on rows with $m = 0$, and $\hat\nu_v^2$, for every rule
  parameter on `known_regimes`, `plan_natural`, `three_arms` and `intermediate_0`.
- `mech_noise.py`: P($\hat\nu_v^2 \le 0$) for one fold under the true $g$ (M1).
- `cluster_count.py`: informative rows against distinct clusters on the `clustered` fixture (m1).
- The mutation runs used a scratch tree (`tree/`) with the six `sed` edits listed above, each
  restored from a saved copy after its run.

## Remediation (implementer)

| finding | fix | test or check |
| --- | --- | --- |
| M1 | C6ν is now two steps, decided by `c6nu_failure` in `_rule_bound.py`. The count (`FOLD_DISAGREEMENT_MIN = 10`) is a necessary floor. The operative check is each fold's t-ratio $\hat\nu_v^2/\widehat{\rm se}_v$ from `fold_norm_precision` (cluster sums on a clustered fit) against `FOLD_T_MIN = 2`. An estimate more than 2 standard errors below 0 refuses with `fold_norm_mechanism`, now worded "points to a treatment mechanism fit", with "check the treatment model's fit" as its alternative. Any other estimate at or below 2 standard errors refuses with the new neutral `fold_norm_precision` ("not distinguishable from 0 at this sample size"), with its own summary note. The constant's rationale now names 10 a floor and the t-ratio the operative check. **Threshold choice: 2, not 3.** On the package's test fits of 203 rows over five folds, the smallest fold t-ratio of a value lies between 2.3 and 2.8 (`reference`, `known_regimes`, `weights`, `repeats`, `stacked`, `intermediate_0`). A threshold of 3 would refuse the value limits there, the main use of the limits. At 2 the normal approximation puts about 2% of its mass below 0 and the linearisation of the square root has a relative error near 25%. A fixture survey through the shipped code shows only `intermediate_1`'s value (smallest fold t-ratio 1.16) newly refused, with `fold_norm_precision`. The coordinator may prefer 3 | `test_each_branch_of_the_check` (five cases at the edges of the count and t-ratio); `test_noise_under_the_true_mechanism_reads_as_precision` (a synthetic fold with the true $g \sim U(0.05, 0.95)$, 15 informative rows and a noise-negative sum gives `fold_norm_precision`); `test_a_rescaled_representer_reads_its_branch` (on `known_regimes`, scaling each fold representer by $\sqrt 2$ with `m` kept gives precision, and by 3 gives mechanism; neither text mentions a comparator) |
| m1 | `disagreement_counts` takes the fit's cluster labels and computes Kish over each cluster's total weight on the informative rows. `fold_norm_precision` sums deviations within clusters | `test_a_clustered_count_reads_cluster_totals` (20 rows in 2 clusters count 2; weighted totals 30 and 10 give 1.6); `test_the_fold_standard_error_reads_cluster_sums`; `test_a_clustered_fit_counts_clusters` (on the `clustered` fit each fold's count is below its row count and near its cluster count) |
| m2 | `_FOLD_NORM_LIMIT_REFUSAL` is now "a fold norm rests on too few held-out rows" and names the rows that carry it: those where the rule differs from the comparator, a value's rows in its population, and clusters on a clustered fit. Its alternative names a larger sample or stratum as well as the comparator. The summary note says the same | `test_a_small_stratum_value_reads_no_comparator` (the `strata` value `[W2=1.0]` with the minimum raised) |
| n1 | The constant's comment, the `disagreement_counts` docstring, the `_fold_norm_limit` comment and validation-methods.md now describe the natural course's mask as the rows whose received arm differs from the rule. They say the score is not zero on the other rows, but these rows drive its mean | — |
| n2 | — | The clamp test now checks that the shrunk fit's limit robustness value equals the point robustness value on the clamped side, against a null 0.3 away, and that without the clamp it exceeds the point value. `test_the_minimum_reads_the_count` checks that the minimum set exactly at the fit's smallest count passes. `test_the_minimum_t_ratio_reads_each_fold` checks that the t-ratio check is inclusive |
| n3 | `SensitivityBounds.limit_clamped` is `(lower, upper)` booleans set by `_clamped_limit` (documented under Parameters; the public-signature pin in `test_omitted_variable_refusals.py` is updated). There is no summary clause | the clamp test asserts the flag on each side, and asserts `(False, False)` unshrunk and unclamped |
| n4 | All three notes end with "Both limits are withheld as a pair". The count note no longer claims that the scale has no usable standard error in general | `test_a_rule_equal_to_the_comparator_in_a_fold_refuses`, `test_a_rescaled_representer_reads_its_branch` |
| n5 | `_limit`'s docstring and validation-methods.md say the clamp binds when the point scale's lead exceeds the limit's sampling margin, "$z\,\widehat{\rm se}$ on the identity scale, its transformed counterpart under the range-logit and MOVER readings" | — |

The mutation controls are runtime patches from a pytest plugin over `test_learned_rule_bound_limits.py` and `test_sensitivity_limit_coverage_registry.py` (107 tests). With no mutation, all pass. Each mutation fails tests:

| mutation | failed |
| --- | --- |
| count floor made inclusive | 5 |
| mechanism branch removed | 2 |
| mechanism text on any non-positive estimate | 3 |
| precision check made strict | 2 |
| rows in place of clusters in the count | 2 |
| row standard error on a clustered fit | 1 (the synthetic test only; the fitted path has no witness of the cluster standard error) |
| robustness value run with the clamp disabled | 2 |
| `limit_clamped` always false | 2 |

The first review's `mutations.py` (adapted to the three-value return) over its five files (259 tests) gives the same counts as before: 7, 1, 1, 5, 7 and 9.
