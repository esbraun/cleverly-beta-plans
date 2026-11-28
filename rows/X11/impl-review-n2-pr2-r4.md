# Re-review 4: X11 (n2) PR 2, limits (branch `claude/x11-n2-limits`, head c485aed)

Reviewer: a fresh, narrow re-reviewer. Scope: whether fix commit 4a487a0 (`git diff e7d9ad0..4a487a0`)
corrects the findings of `impl-review-n2-pr2-r3.md`, and any new defect it introduces. c485aed merges
origin/main with no conflicts and was not re-reviewed beyond running the targeted tests on it.

Checks: `tests/unit/test_learned_rule_bound_limits.py` and `test_omitted_variable_refusals.py`
(191 passed), `test_refusal_codes.py` and `test_sensitivity_limit_coverage_registry.py` (103 passed),
at c485aed with `-n 2`. Scripts are under Reproduction. The worktree was not modified.

Counts: **0 blockers, 0 majors, 3 minors, 6 nits.**

## Recommendation on `FOLD_T_MIN`

**Keep 2.** I find it defensible, but the rationale in the code and the docs is wrong (m1). The
reasons:

1. **The square root does not cost coverage on the side the limits use.** Both limits of the bound
   move outward as $\bar\nu$ grows, so each one needs an *upper* confidence limit for $\nu_v$. The
   delta-method upper limit $\sqrt a + z s/(2\sqrt a)$ is the tangent line of a concave function, so
   it is at least $\sqrt{a + z s}$, the square root of the normal upper limit for $\nu_v^2$. When the
   normal limit for $\nu_v^2$ covers, the delta limit for $\nu_v$ covers too. A small $\hat\nu_v$
   makes the limit wider. It does not make it invalid. The cutoff therefore controls width and the
   normal approximation of the fold mean, and it does not control linearisation. The 1/(2t) figure
   ("25% at t = 2") is the coefficient of variation of $\hat\nu_v$. The second-order term of the
   linearisation is about $1/(8t^2)$, or 3% at t = 2.
2. **Simulated coverage barely depends on the choice between 2 and 3.** I used a true $g$, five folds
   with equal fold norms, $k$ informative rows a fold, and both the contrast score and the value
   score (`tsim.py`, `tsim2.py`, 40,000 replicates a cell, $g_1 \sim U(\ell, 1-\ell)$,
   $\ell \in \{0.02, 0.05, 0.1, 0.2, 0.3\}$, $k$ from 10 to 160). The quantity is the coverage of
   $\bar\nu$'s own one-sided 95% limit among fits that pass. At T = 2 it lies between 0.955 and 1.000
   in every cell. At T = 3 it lies between 0.955 and 1.000. The largest gap is 0.017 (0.978 against
   0.995 at $\ell = 0.2$, $k = 20$). Passing selects folds that missed the score's left tail. Those
   folds overestimate $\nu_v$, so the selection is conservative.
3. **T = 3 costs real limits.** On the 203-row fixtures, `reference` and `known_regimes` have
   smallest value fold t-ratios of 2.35, and `intermediate_0` has 2.80 (`survey2.py`, which confirms
   the implementer's figures). Under T = 3 these lose limits that point 1 says are valid.

**Remaining coverage risk just above t = 2.** The risk comes from a dip, not from the cutoff. Suppose
the population fold t-ratio is high, around 5, and one fold draws low to between 2 and 2.5. That fold
then underestimates $\nu_v$ by a factor of about $\sqrt{2.25/5} \approx 0.67$, and the $1/(2\hat\nu_v)$
inflation does not make up for it. Conditional on that band, $\bar\nu$'s limit covers 0.91 to 0.93.
In the rarer case of a population t of 7 to 10 it covers 0.54 to 0.58, but such a draw has
probability 0.3% or less. T = 3 moves the band and does not remove it: coverage in (3, 3.5] is 0.76
to 0.78 under the same high-t laws. This dip pattern appears on the fixtures. `reference` and
`known_regimes` show it on the value, with one fold at 2.35 and the others at 5.7 to 9.4.
`intermediate_1` shows it at 1.16 against 4.1 to 8.1, and that case is refused. In the full limit
the variance of $\hat\theta$ and the Minkowski slack $\bar\nu \ge \nu$ dilute this undercoverage of the
$\bar\nu$ component, so the bound's limit loses less. My simulation does not quantify that dilution.
The `learned-rule-ovb-limits` study (plan section 5) should include a law whose fold t-ratios sit
between 2 and 4. It should report coverage conditional on the smallest fold t-ratio, or on the
spread of fold t-ratios, and not only the marginal coverage. No change in this PR is needed for
that.

## What checks out

- **r3 M1 is fixed, and the mechanism text no longer fires on noise.** I simulated one fold under the
  true $g$ (`mech.py`, 100,000 replicates a cell, value and contrast scores,
  $\ell \in \{0.02, 0.05, 0.1\}$, $k$ from 10 to 80). P($\hat\nu_v^2 < -2\,\widehat{\rm se}_v$) was 0 in
  every cell. The self-normalised mean of a left-skewed sum cannot reach −2: the row that drags the
  mean down also dominates the standard error, which holds t near −1. The noise cases that r3 found
  now refuse with `fold_norm_precision`. A single fold refuses that way with probability 0.02 to 0.54
  depending on the law, so limits are often withheld on small fits with heterogeneous propensities.
  That is the honest outcome, and the docs state it.
- **`c6nu_failure`** (`_rule_bound.py:329-356`) runs in the right order: the count floor first, then
  the mechanism branch strictly below −2 SE, then the precision branch at or below 2 SE. With a zero
  error and a positive mean the fit passes. A fold with no informative rows has error 0 and mean 0
  without a division warning, and the count refuses it first. `assert nu_bar > 0.0`
  (`omitted_variable.py:2369`) is sound because every fold mean is above 2 SE ≥ 0 by then. The
  inclusive count (≥ 10) and the inclusive t check (≤ 2 refuses) match their tests.
- **The cluster count** (`disagreement_counts`, `_rule_bound.py:246-284`) takes Kish over each
  cluster's total weight on the informative rows. `np.bincount` over codes from `np.unique` of the full
  label array, with zero totals dropped, is correct. Rows are counted when `clusters is None`. On
  the `clustered` fixture (n = 400) the folds share no cluster with their training rows
  (`clus.py`), so a fold's clusters are whole and the fold-local cluster sum is the right unit.
  `composite_view` keeps the data's `cluster`.
- **The refusal texts and notes.** `_FOLD_NORM_LIMIT_REFUSAL` no longer claims a comparator for a
  value, and it names clusters. The mechanism text says "points to" and offers "check the treatment
  model's fit". All three notes end with "withheld as a pair". `_limits_withheld` maps the new key,
  and `_C6NU_REFUSALS` is keyed by each refusal's own key, so the mapping cannot drift.
- **`limit_clamped`** is set from `_clamped_limit` with a strict test (`side * (point_end - limit) > 0`).
  It is `(False, False)` whenever the limits are not computed. `dataclasses.replace` carries it,
  and the public-signature pin is updated. The robustness value still reads `_limit`, which wraps
  `_clamped_limit`, so the r3 n2 witness covers both.
- The fixture survey agrees with the PR body. Only the `intermediate_1` value (smallest fold t 1.16)
  is newly refused. Apart from `intermediate_0` (2.80) and `intermediate_1`, every fixture of 300 or
  400 rows has a smallest fold t of at least 3.28.

## Minor

### m1. The stated rationale for `FOLD_T_MIN` is a false statistical claim, and the true one is missing

`src/cleverly/sensitivity/_rule_bound.py:84-88`; `docs/technical-reference/validation-methods.md:1227-1228`;
`omitted_variable.py:2489-2491` (`_FOLD_NORM_PRECISION_REFUSAL`: "so the square root has no usable
normal limit").

The comment says the linearisation of $\sqrt{\hat\nu_v^2}$ "has a relative error of about half the
inverse t-ratio … about 25%". $1/(2t)$ is the relative standard error of $\hat\nu_v$, not a
linearisation error. The second-order remainder relative to $\nu_v$ is about $1/(8t^2)$, or 3% at
t = 2. The technical reference repeats the claim to a statistician reader. The refusal text says the
square root has "no usable normal limit", but the delta upper limit is conservative near 0, by
recommendation point 1. Failure scenario: a reader or a later contributor tunes the cutoff to the
wrong quantity, for example by raising it to cut a "linearisation error" that does not threaten
coverage, and refuses valid limits.

Fix. Replace the sentence in both places with the correct rationale. Both limits need an upper
limit for $\nu_v$. The tangent-line upper limit is at least $\sqrt{\hat\nu_v^2 + z\,\widehat{\rm se}_v}$,
so it covers whenever the normal limit for $\nu_v^2$ covers. The cutoff guards the normal
approximation of a heavy-tailed fold mean and keeps the $1/(2\hat\nu_v)$ width finite. Keep the "2%
of the mass below 0" sentence. In the refusal text, say "too close to 0, given its standard error,
for a normal limit of the fold mean", or reuse the note's "too close to zero, given its sampling
error".

### m2. The cluster standard error on the fitted path has no witness, and one is easy

`omitted_variable.py:2359-2361`; `tests/unit/test_learned_rule_bound_limits.py:613-630`.

The implementer reports that the "row standard error on a clustered fit" mutation fails only the
synthetic `test_the_fold_standard_error_reads_cluster_sums`. `test_a_clustered_fit_counts_clusters`
checks the count, not the error. The clustering also travels through
`getattr(rows.data, "cluster", None)`, so a rename of the attribute, or a call site that drops
`clusters` from `fold_norm_precision` only, would silently fall back to row errors. No test would
notice that, because the count test passes `clusters` through a separate argument. On the
`clustered` fixture the two errors give clearly different fold t-ratios (`clus.py`):

| fold | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| t, cluster sums | 9.97 | 11.16 | 10.65 | 7.36 | 11.47 |
| t, rows | 10.11 | 8.68 | 10.59 | 6.70 | 9.97 |

Fix. In `test_a_clustered_fit_counts_clusters`, or in a sibling, spy on `fold_norm_precision`. Compute
the smallest fold t-ratio both ways at runtime, assert that they differ by more than a margin, and
set `rule_bound.FOLD_T_MIN` to their midpoint, which is near 7.0. Assert that the fit passes, which
shows it reads the cluster error. Then set the same threshold with `clusters=None` forced through
the spy, and assert `fold_norm_precision`. Computing the midpoint at runtime keeps the test tolerant
of library rounding. Also read `rows.data.cluster` directly. `CausalData` always has the attribute,
and the `getattr` default only hides a rename.

### m3. The fold standard error drops the small-sample factor the estimate's own variance uses

`_rule_bound.py:323-325` (`fold_norm_precision`).

`influence_variance` (`inference/cluster.py:157-165`) uses `ddof=1` on rows, and
$G \cdot {\rm var}(\text{sums}, {\rm ddof}=1)/n^2$ on clusters, which is the $G/(G-1)$ correction.
`fold_norm_precision` takes $\sqrt{\sum_c s_c^2}/W$, the `ddof=0` form. At the floor of 10 units the
error is understated by $\sqrt{9/10}$, about 5%, so the effective cutoff is about 1.9 rather than 2. A
fold with 10 units and t between 2.0 and 2.1 passes, and it would refuse under the package's own
convention. The effect is small, but it pushes in the less conservative direction exactly at the
floor, and it differs from the convention of the curve the limits then use. Fix: multiply by
$\sqrt{G_v/(G_v-1)}$, with $G_v$ the number of units of the fold (rows, or clusters with a nonzero
weight). Adjust `test_the_fold_standard_error_reads_cluster_sums`, whose expected value is the
`ddof=0` figure.

## Nits

- n1. "Below `FOLD_T_MIN` (2) the limits refuse" (`validation-methods.md:1226`; `pr-body-n2-limits.md:51`)
  and "lies less than 2 standard errors above 0" (`omitted_variable.py:2489-2490`) describe a strict
  check. The code refuses at exactly 2 (`means <= FOLD_T_MIN * errors`), and the test asserts that
  the check is inclusive. Say "at or below" or "not more than".
- n2. The `FOLD_T_MIN` comment (`_rule_bound.py:87-88`) says fold t-ratios "run from about 1 to 4 on
  the package's fixtures". The survey finds fold t-ratios from 1.16 to 22.7. The *smallest* fold
  t-ratio of a fit runs from 1.16 to 7.8. Say "whose smallest fold t-ratios run from about 1 to 8,
  and lie between 2.3 and 2.8 on the 203-row value fits", which is the figure the docs and the PR
  body use.
- n3. `point-treatment-tmle.md:2733-2734` still describes the count only as "a fold rule that differs
  from a contrast's comparator on fewer than 10 effective held-out rows". It leaves out a value's
  rows in its population, clusters, and the mechanism branch. The reader then has no trigger for
  the value refusal that `test_a_small_stratum_value_reads_no_comparator` exercises. Say "fewer than
  10 effective held-out units carry a fold norm (rows or clusters …), or a fold norm estimate is not
  more than two standard errors above 0", and link the validation-methods paragraph for the rest.
- n4. `SensitivityBounds.to_dict` (`omitted_variable.py:3287-3345`) says it returns "every reported
  field", but it carries neither `limit_clamped` nor `limit_scale`. A clamped limit then exports as a
  `ci_upper` equal to `upper` with nothing to explain why. Add `limit_clamped` when either flag is
  true, beside the derived limits. Optionally add a short summary clause such as "the upper limit is
  the end of the bound". That would finish r3 n3, which offered a flag or a clause. The flag alone
  is acceptable.
- n5. The `limit_clamped` docstring (`omitted_variable.py:3070-3072`) reads "Whether the lower and the
  upper limit is the end of the point bound". Say "Whether the lower limit and whether the upper limit
  were moved to their end of the point bound, because the limit read from `limit_scale` fell inside
  it". The current sentence suggests one flag for the pair.
- n6. `test_a_clustered_fit_counts_clusters` (`test_learned_rule_bound_limits.py:613-630`) compares the
  count with the distinct-cluster count at `rel=0.5`. At equal weights on a value, the count is
  exactly Kish over each fold's cluster sizes, $(\sum n_c)^2/\sum n_c^2$. Assert that value at
  `rel=1e-9` and drop the loose bound. The test then pins the formula on the fitted path and not
  just its order of magnitude.

## Reproduction

The scripts are in `/tmp/claude-0/-home-user/29cbd1d7-040c-5eb2-854c-e5b7734d535d/scratchpad/r4/`.
Run the fixture scripts from the worktree with `PYTHONPATH=src:.`.

- `tsim.py`, `tsim2.py`: the coverage of $\bar\nu$'s one-sided 95% limit, conditional on passing at
  T = 2, 2.5 and 3 and on bands of the smallest fold t, under the true $g$ with five equal folds.
- `mech.py`: P(fold t < −2) and P(|fold t| ≤ 2) for one fold under the true $g$.
- `clus.py`: the fold t-ratios with cluster and with row errors on the `clustered` fixture, and the
  clusters a fold shares with its training rows.
- `survey.py`, `survey2.py`: the count and the fold t-ratios of each learned-rule and optimal-rule
  parameter on the limits fixtures and on `SETTING_PAIRS`.

## Remediation (implementer)

`FOLD_T_MIN` stays at 2.

| finding | fix | test or check |
| --- | --- | --- |
| m1 | The `FOLD_T_MIN` comment and validation-methods.md now give the review's rationale. Both limits need an upper limit for $\nu_v$, and the tangent-line delta limit is at least $\sqrt{\hat\nu_v^2 + z\,\widehat{\rm se}_v}$. So the cutoff guards the normal approximation of a heavy-tailed fold mean and keeps the $1/(2\hat\nu_v)$ width finite. The false "linearisation error near 25%" sentence is gone, and "2% of the mass below 0" stays. The precision refusal now reads "too close to 0, given its standard error, for a normal limit of the fold mean" | prose |
| m2 | `_fold_norm_limit` reads `rows.data.cluster` directly | `test_a_clustered_fit_reads_the_cluster_standard_error`: on the `clustered` fit it computes the smallest fold t-ratio with cluster sums and with rows at runtime and asserts that they differ by more than 0.1. With `FOLD_T_MIN` at their midpoint the fit passes, and with row errors forced through the call site it refuses with `fold_norm_precision` |
| m3 | `fold_norm_precision` multiplies by $G_v/(G_v-1)$, with $G_v$ the fold's rows, or clusters, of nonzero weight. A fold of one unit gets an infinite error, so it never passes | `test_the_fold_standard_error_reads_cluster_sums` now expects the corrected value, checks that the squared error equals `influence_variance` of the same scores, and checks the single-unit case. The fixture survey is unchanged: 53 pass, 16 `fold_norm`, and 2 `fold_norm_precision` (the `intermediate_1` value) |
| n1 | validation-methods.md, the PR body and the precision text say "at or below" or "no more than" 2 standard errors | — |
| n2 | The comment now says the smallest fold t-ratio of a fit runs from about 1 to 8 on the fixtures, and lies between 2.3 and 2.8 on the 203-row value fits | — |
| n3 | point-treatment-tmle.md now names units as rows or clusters, includes a value's rows in its population and the t-ratio branch, and links the validation-methods section | docs build |
| n4 | `SensitivityBounds.to_dict` carries `limit_scale` where the limits read a non-point scale, and `limit_clamped` as `[lower, upper]` where the clamp moved either limit. Its docstring names both. There is no summary clause | the clamp test checks both keys on the clamped bound, and checks that `limit_clamped` is absent unclamped |
| n5 | The `limit_clamped` docstring now says "Whether the lower limit, and whether the upper limit, was moved to its end of the point bound" | — |
| n6 | The clustered count test asserts Kish over each fold's cluster sizes at `rel=1e-9` | `test_a_clustered_fit_counts_clusters` |

The mutation controls are runtime patches over `test_learned_rule_bound_limits.py` and `test_sensitivity_limit_coverage_registry.py` (108 tests). With no mutation, all 108 pass. Each mutation fails tests:

| mutation | failed |
| --- | --- |
| no $G/(G-1)$ factor | 1 |
| row errors forced at the fitted call site | 1 |
| row errors in the helper | 2 |
| `to_dict` without `limit_clamped` | 2 |
| robustness value without the clamp | 2 |
| `limit_clamped` always false | 2 |
| count floor made inclusive | 5 |
| mechanism branch removed | 2 |
| precision check made strict | 2 |
| rows in place of clusters in the count | 2 |

Nothing changed beyond these items. The one behavioural change outside the docs and tests is m3's factor, which raises every fold error by $\sqrt{G_v/(G_v-1)}$, about 1% at 40 units. It moves no fixture's refusal.
