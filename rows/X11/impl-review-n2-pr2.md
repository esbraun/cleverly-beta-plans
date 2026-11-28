# Implementation review: X11 (n2) PR 2, limits (branch `claude/x11-n2-limits`, head f5c4843)

Reviewer: a fresh implementation reviewer. Scope: commits 612a5f8..f5c4843 net of the PR 1 merges
(`git diff claude/x11-n2 claude/x11-n2-limits`), against `plan-n2.md` rev 5 (sections 2.2-2.8,
4.2, 4.3, 4.6), `sources-n2.md` and the draft body `pr-body-n2-limits.md`. The study
`learned-rule-ovb-limits` is out of scope.

Check scripts are in `rows/X11/scripts/review-n2-pr2/`. Run them from the worktree with
`PYTHONPATH=src:.` (and the scripts directory on `PYTHONPATH` for the plugin):

- `zero_fold.py`: a fold norm of 0 on a shipped fixture (finding B1).
- `reversed.py`: the reversed optimal contrast's elements (B1, m3).
- `checks.py`: side selection, the in-sample and known-g notes, the variance rules at zero
  strength, the weight normalisation, the size of the sigma^2 term, and the estimated-scale
  coherence margins on every setting fixture.
- `mutations.py`: a pytest plugin (`REVIEW_MUTATION=<name> pytest -p mutations ...`) that
  mutates the fitted-path bias curves (M1).

Counts: **1 blocker, 2 major, 5 minor, 4 nits.**

## What checks out

- `fold_norm_scale` (`_rule_bound.py:205-270`) matches plan 2.2 exactly. The fold term is
  $\omega_v n w_i(\varphi_v - \hat\nu_v^2)/(W_v\,2\hat\nu_v)$, and the stacked term is
  $n w_i(\hat\nu_{v(i)} - \hat{\bar\nu})/W$, which is $\sum_v \nu_v\,\partial\omega_v/\partial w_i$
  because $\sum_v\omega_v\nu_v = \bar\nu$. The scores are averaged over fold $v$'s validation rows
  only, and $\hat g$ at those rows was trained on $T_v$. The weights are normalised to mean 1
  (`checks.py` §5), so the `(x - x̄)·w` curves elsewhere sit on the same scale as `n w/W`.
- Stratum share: `_restrict_to_stratum` divides $m$ by $p_s^2$, so $\varphi_v = \varphi'_v/p_s^2$.
  The fold term then reads $\partial\sqrt{F_v}/p_s$, and passing `nu_bar / 2` to
  `_conditioning_share_influence` gives $-\bar\nu_s w(1\{S=s\}-p_s)/p_s$ (`omitted_variable.py:2346-2349`).
  This is plan 2.2's term.
- `majorant_weights` (`_rule_bound.py:273-309`) gives $\kappa_a = K(a)^2 + (1-2K(a))^+$ and
  $k_0 = \sum x^+ - \max x^+$, plus 1 for the natural course. The majorant score in
  `_upper_limit_scale` (`:2284-2311`) is $\sum_a 2\kappa_a c_a - \kappa_A\alpha_1^2 - k_0$, the sum of
  known-regime Lemma 3 scores. Its stratum curve, $(1\{S\}h/p^2 - V)w - 2Vw(1\{S\}-p)/p$, is plan
  2.7's formula rewritten. The exact-known branch is reached only when `_estimated_mechanism` is
  false, and learned-rule fits refuse missing outcomes, so $h$ really is a known function.
- `_limit_scales` (`:2352-2390`) applies the delta method correctly to $\sigma\bar\nu$ and to $\sigma\sqrt N$.
- `sup_side` handles the reversed contrast. With comparator minus rule, `sup_side = -1`, so
  `_limit_scale(el, -1)` reads `max_bias_upper_limit` and the upper limit reads the fold-norm
  scale (`checks.py` §1). `_comparator_code` picks the non-rule arm in either order. The robustness
  value now reports the point scale of the solved side under `max_bias` (`:4362`, with `scale`
  from `:4325-4333`). That is the intended fix, and the point root `rv` uses the same scale.
- Variance rule (`_bound_std_error`, `:3514-3540`): one fold-evaluated split rescales the stored
  curve by $Vn_v/n$ back to the fold curve and calls `cross_validated_variance` with the folds and
  cluster. Repeats read $n^{-2}\sum\phi^2$, and stacked and in-sample fits read
  `influence_variance`. These are the rules of `tmle.py:4111-4114` and `:8786`. The zero-strength
  equality to 1e-12 is not vacuous. On the unclustered fold fit the row rule differs from the CV
  rule by 4.2e-5 in SE (`checks.py` §4), and the clustered mutation control fails as it should.
- Known-regime values keep `influence_variance`. That is the shipped rule for every bound,
  CV-evaluated known-regime fits included, so their bounds stay as they were (see n1).
- The summary-reader edit (`tests/unit/summary_fixtures/_sensitivity_readers.py:98-105`) only
  joins one-cell continuation rows onto the name, and the name must still equal
  `obj.estimand`. A spurious one-cell row would fail that assertion, so the edit cannot hide a
  malformed row. It does not game the test.
- Shared-test edits: every change in `test_learned_rule_bound.py`, `test_learned_rule_contrast.py`,
  `test_learned_rule_in_sample.py`, `test_optimal_rule_sensitivity.py` and
  `test_omitted_variable_refusals.py` replaces a pinned refusal with a positive assertion: the
  limits exist, they lie outside the point bound, and `limit_scale` takes the expected value. The
  in-sample lower limit is pinned equal to the learned-rule limit to 1e-10. None of the edits
  weakens a check on other estimators.

## Blocker

### B1. A fold norm of 0 leaves the limits unstored with no refusal, and the summary then claims the limit never reaches the null

`omitted_variable.py:2094-2096`, `:2343-2344`, `:3134-3140`, `:4341`, `:4348-4359`.

`_fold_norm_limit` returns `(None, None)` when any $\hat\nu_v^2 \le 0$. Its docstring says this
"leaves the limits to the zero-bias refusal", and so do plan 2.3 C6ν and `validation-methods.md:1198`.
But `limit_scale = "fold_norm_mean"` is set regardless (`:2096`), `limit_refusal` stays `None`,
and `max_bias > 0`, so `_limit_reason` returns `None`. The case is reachable on a shipped fixture.
On `_composition_pairs("reference")`, three of five fold rules treat every row, so for
`ate_learned_rule[always 1 vs learned rule]` and `ate_optimal_rule[always 1 vs learned rule]` those
folds have $\hat\nu_v^2 = 0$ exactly. On `known_regimes` the same happens for
`ate_optimal_rule[learned rule vs always 1]` (`zero_fold.py`, `checks.py` §7). The results:

- `bounds.ci_lower` and `ci_upper` raise `"SensitivityBounds.ci_lower was not stored on this bound"`
  with reason `invalid_declaration`. That branch is marked `# pragma: no cover - a derived bound
  always stores its limits`, so it is the package-defect path, not an explanation.
- `bounds.robustness_value_ci` returns `None` without a refusal. The printed summary shows
  `95% limit  none below 1`, a claim that no strength below 1 moves the limit to the null. That
  claim is false and anti-conservative. `_robustness_values`' docstring says callers must "omit
  and refuse that accessor rather than interpreting it as an unreachable limit". The summary also
  prints the "No validation study licenses the one-sided limits" warning and the RVa note for
  limits that do not exist.
- `robustness_value(...)` reports `limit_refusal` = the zero-bias text, "max_bias is zero ... at
  sigma^2 = 0", which is false here ($\sigma^2 > 0$, max_bias 0.272). It also reports
  `rule_limits: True` (`:4341` reads `elements.limit_scale`).

CLAUDE.md requires that an unsupported composition refuse explicitly and say what is missing.
Here a C6ν failure surfaces as a defect error on one accessor and as a false statement on another.

Fix: add a `MechanismRefusal` for a non-positive fold norm. The text would say that fold $v$'s
rule agrees with the comparator on its held-out rows, so $\hat\nu_v = 0$ and the delta method on
$\sqrt{\cdot}$ has no curve (C6ν), with the point bound still available. Set it as
`limit_refusal` when `_fold_norm_limit` returns `None`. In the same branch set `limit_scale` only
when `nu_limit` is not `None`, and do the same per split in `_split_mean_elements`, where
`_mean_or_none` turns one split's `None` into a missing limit. Base `rule_limits` on `_has_limits`.
Add a test on the `reference` fixture that asserts the refusal on every limit accessor, the
summary without "none below 1", and the refusal text in `robustness_value`. Correct the docstring
at `:2322-2323` and `validation-methods.md:1198`.

## Major

### M1. The bias-curve wiring on the fitted path has no witness; four deliberate mutations pass every targeted test

`tests/unit/test_learned_rule_bound_limits.py:166-233`, `:236-262`; `omitted_variable.py:2284-2390`.

The zero-strength equality multiplies the bias curve by 0, so it is blind to every term of
`psi_max_bias_limit` and `psi_max_bias_upper_limit`. W8's Gateaux check runs only on synthetic
scores fed straight to `fold_norm_scale`. Nothing checks the curves the fit assembles:
`_fold_norm_limit`'s share term, `_upper_limit_scale`'s curve and share term, or the σ² term of
`_limit_scales`. W16's coherence inequality is too weak to see them. With the `mutations.py`
plugin, each of the following leaves all 234 tests of `test_learned_rule_bound_limits.py`,
`test_optimal_rule_sensitivity.py`, `test_learned_rule_bound.py`, `test_learned_rule_contrast.py`
and `test_learned_rule_in_sample.py` passing:

- `drop_sigma2`: drop the $\bar\nu\psi_{\sigma^2}/(2\sigma)$ term. This moves `ci_upper` by 3.1e-4
  on the fold fit and 3.5e-4 on the known-g optimal fit at cf = 0.1 (`checks.py` §6).
- `upper_no_share`: drop the stratum share term of the exact and majorant curves.
- `fold_share_sign`: flip the sign of the fold-norm share term on the fitted path.
- `upper_curve_x3` and `nu_curve_x3`: multiply either fitted curve by 3.

A sanity mutation (`sanity_nu_value_x2`) does fail W7, so the plugin works. Plan 4.2 W8 asks for
more than was built. It asks for the Gateaux check on the fold-evaluated, stacked, split-mean,
stratified, intermediate and three-arm fits, and on the known-mechanism and majorant upper
curves, marginal and per stratum. It also asks for a "drop the σ² term" mutation. None of these
exist. The PR body and `validation-methods.md:1259-1261` say W8 checks "the curve of $\bar B$",
but only the curve of $\bar\nu$ on synthetic input is checked. CLAUDE.md "Scientific changes"
requires a nonzero witness for exactly this kind of term.

Fix: add a fitted-path Gateaux test. Hold the stored scores, rules, $\hat g$ and residuals fixed,
then perturb `data.weights[i]` and recompute $\hat\sigma\hat{\bar\nu}$ and $\hat\sigma\sqrt{\hat M}$
(or the exact $\nu^2_{\sup}$) through the same helpers. Compare with `psi_max_bias_limit` and
`psi_max_bias_upper_limit` at 1e-6 on a stratified fit (`SETTING_PAIRS["strata"]`), a weighted
stacked fit, the known-g optimal fit and the majorant optimal fit. Add the plan's σ²-drop
mutation and an upper-share-drop mutation as failing controls. A cheaper complement is a
nonzero-strength end-to-end check: rebuild
`ci_upper = psi + S·max_bias_limit + z·se(curve + S·psi_bias)` by hand, with `psi_bias` built
independently.

### M2. Printed notes and reader docs give a false reason why the limits are wider, and the optimal note is false in two shipped configurations

`src/cleverly/_summary/vocabulary.py:4396-4405`; `docs/user-guide/learned-rules.md:203-205`,
`:284-286`; `docs/examples/treatment-rules.ipynb:1155-1163`;
`docs/technical-reference/point-treatment-tmle.md:2718-2719`;
`docs/technical-reference/validation-methods.md:1179`; `docs/development/example-notebooks.md:319`.

The notes say the limits "score each fold's rule only on the rows that rule was not learned from,
so they are a little wider than the bound". The limits are wider than the bound mainly by
$z\cdot\widehat{\rm se}$. The fold-norm scale adds $S\sigma(\bar\nu - \nu)$, which is not
guaranteed positive in a sample (m3) and measured up to +14% at weak laws (plan section 0), so
"a little" is unsupported. The optimal note is wrong in two shipped configurations
(`checks.py` §2, §3):

- On the in-sample optimal fit (`limit_scale == "majorant"`) it says the learned-rules' limit
  "scores each fold's rule only on the rows that rule was not learned from". That fit has one rule
  learned on every row, and its lower limit reads the point scale.
- With a known mechanism (`exact_known`) it says "the other limit reads a larger bias any rule
  can carry". The scale it reads equals the point $\hat\nu^2_{\sup}$ (2.20958 = 2.20958). With an
  estimated mechanism and a deterministic binary comparator the population majorant equals
  $\nu^2_{\sup}$, and its estimate came in 0.15 below the plug-in on `known_regimes` (m3).

The user guide's optimal-value sentence ("are a little wider than the range, because they score
each fold's rule only on the rows it was not learned from") also skips the majorant side.
CLAUDE.md asks that every statistical claim stay accurate.

Fix: state what the limits are. For example: "Each limit adds the sampling uncertainty of the
estimate and of the bias to its end of the range. Under cross-fitting the bias it reads scores
each fold's rule only on rows that rule was not learned from." Give the optimal value separate
notes: an in-sample variant, and variants for `exact_known` (same scale as the range) and
`majorant` (a doubly robust upper bound on that scale), chosen from `limit_scale`. Drop "a little"
everywhere, or tie it to a measured number once the study exists.

## Minor

### m1. Technical-reference claims that the tests do not back

`docs/technical-reference/validation-methods.md:1258-1264` and the same claims in
`pr-body-n2-limits.md` ("Witnesses").

- "$\hat{\bar\nu} \ge \hat\nu$ on every fit" is false. On the strata fixture $\hat{\bar\nu} - \hat\nu$
  is -0.0024, -0.0103 and -0.0036 for the marginal and both strata (`checks.py` §7). Only the
  population inequality holds.
- "mutations that drop the $1/(2\nu_v)$ factor": the test's `factor` mutation
  (`test_learned_rule_bound_limits.py:190-194`) drops $\omega_v n w_i/W_v$, not $1/(2\nu_v)$.
- "Reading fold $v$'s rule on every row in place of its held-out rows moves the limits": the
  test (`:133-141`) shows only that the fold mean moves. It never computes a limit.
- "on random mechanisms and comparators": the majorant grid (`:274-306`) is fixed.

Fix: correct each sentence to what the test does, or add the tests.

### m2. The fold-norm formula sums over the training rows

`docs/technical-reference/validation-methods.md:1174`. $\hat\nu_v^2 = \sum_{i\in T_v}\ldots$, but
`point-treatment-tmle.md:1756-1766` defines $T_v$ as fold $v$'s training rows, and the code
(`_rule_bound.py:254-256`) sums over the validation rows. Fix: sum over fold $v$'s validation rows,
for example $i \in \mathcal V_v$, and define the symbol.

### m3. No guard keeps the estimated limit scale at or above the estimated point scale; "at least the point scale" is a population statement

`omitted_variable.py:101-105` (module docstring), `docs/roadmap.md:1096-1097`,
`SensitivityElements.nu_limit` docstring (`:870-875`). Estimated $\hat{\bar\nu}$ fell below
$\hat\nu$ on the strata fixture. The majorant estimate fell below the plug-in $\hat\nu^2_{\sup}$ by
0.15 on `ate_optimal_rule[learned rule vs always 0]` (`known_regimes`), and on the reversed
`reference` contrast `max_bias_upper_limit` is 0.9957 against `max_bias_upper` 1.0143. W16 holds
on the grid only because $z\cdot{\rm se}$ is larger than the gap. At larger strengths or larger
$n$ a limit can lie inside its point bound. Plan r1-12 adopted W16 as the guard, which is a test
on fixed frames. Fix: say "in the population" wherever the docs claim the ordering. Then either
record the possible incoherence, or clamp each limit at its point end and state the clamp.

### m4. The cap's scope control (W17 (c)) is missing

`tests/unit/test_learned_rule_bound_limits.py:375-420`. Plan 4.6 W17 (c) asks that O2's estimate
read experimental at its covered configuration and that the shipped O2 row still print licensed,
so that a cap widened to every reading fails a test. Only the registry-free
`test_other_readings_are_unchanged` exists. A change to `_limit_reading` that passes `("learned_rule",)`
for every fit would still pass. W17 (a) and (d) cannot run before the study's rows exist, but (c)
can. Fix: add the O2 control now, in `test_sensitivity_limit_coverage_registry.py` as planned.

### m5. A tiny positive fold norm gives an unbounded curve

`_rule_bound.py:259-269`. A fold rule that differs from the comparator on a handful of rows
passes the `<= 0` check, and its $1/(2\hat\nu_v)$ factor makes the limits arbitrarily wide. That
is the near-failure of C6ν the plan names. Fix: treat $\hat\nu_v^2$ below a small threshold as
C6ν failing (the B1 refusal), or document the behaviour beside C6ν.

## Nits

- n1. Known-regime values in a fold-evaluated learned-rule fit keep `influence_variance`
  (`omitted_variable.py:3514-3528`), so their zero-strength limits differ from their own CV
  interval by about 1e-4 relative. This matches the shipped regime-fit bound, as the implementer
  intended, and is consistent. A sentence in `validation-methods.md` near "At zero strength the
  limits equal the estimate's interval exactly" would stop a reader extending that claim to the
  known values of the same fit.
- n2. `ESTIMATE_CAP_SENTENCE` says "reads experimental", but `cap_by_estimate` also caps when
  `support` is unreadable (`None`, `omitted_variable.py:1751-1755`). That is harmless, because the
  labels are binary.
- n3. The fold-evaluated rescale $Vn_v/n$ in `_bound_std_error` (`:3536-3538`) is exercised only
  with equal folds (n = 400, V = 5), so dropping it passes every test. One unequal-fold fit in the
  zero-strength test would pin it.
- n4. `_limit_scale` returns `elements.max_bias_upper_limit or 0.0` (`:3551`), which turns a
  legitimate 0.0 and `None` into the same value. Only the curve is read downstream, so nothing
  breaks, but an explicit `None` check reads better.

## Remediation (claude/x11-n2-limits, commits 6e93d0a, 59bc8df, fb06cc6)

| finding | fix | commit |
| --- | --- | --- |
| B1 | A fold norm below `FOLD_NORM_FLOOR` (0.01) fails C6ν. `_elements_for` then sets `limit_refusal = _FOLD_NORM_LIMIT_REFUSAL`: key `fold_norm`, `inference_gap`, with text naming C6ν and the point bound that stays available. `limit_scale` is set only when `nu_limit` exists. The split-mean elements drop `limit_scale` under a refusal. `rule_limits` is reported only when `_has_limits`. The summary gains the note `limits_withheld_fold_norm`. `TestTheFoldNormFloor` covers the floor on synthetic folds (0.5× and 2× the floor) and, on `reference` and `known_regimes`, asserts the refusal on `ci_lower`, `ci_upper` and `robustness_value_ci`, a summary without "none below 1", and the refusal text in `robustness_value`. The witness asserts that some fold rule treats every row. The `_fold_norm_limit` docstring and validation-methods.md C6ν are corrected | 6e93d0a, fb06cc6 |
| M1 | `TestTheFittedCurves`: the curves of `max_bias_limit` and `max_bias_upper_limit` equal their finite-difference Gateaux derivatives in one row's weight, with nuisances held fixed, on a weighted stacked fit (with the stacked fold weights read from the reweighted data), repeats, majorant, known g, strata, three arms and intermediate_0. Its controls drop the σ² term and the upper share term on strata and must miss. Re-running the review's `mutations.py` over the five files: drop_sigma2 7 failed, upper_no_share 1, fold_share_sign 1, upper_curve_x3 5, nu_curve_x3 7, sanity 9 | 59bc8df |
| M2 | The notes now state what the limits are: `rule_limits` ("Each one-sided limit adds the sampling uncertainty of the estimate and of the bias to its end of the range"), plus `rule_limits_fold` under cross-fitting only, `optimal_rule_limits_exact` (same scale as the range, exact by the known probabilities) and `optimal_rule_limits_majorant`, chosen from `limit_scale`. The in-sample optimal fit prints no fold sentence (`test_the_in_sample_note_names_one_rule_and_the_majorant`), and known g prints the exact variant. "A little wider" is removed from the vocabulary, the guide, the notebook markdown, point-treatment-tmle.md, validation-methods.md and example-notebooks.md | 6e93d0a, fb06cc6 |
| m1 | validation-methods.md and the PR body now say what each test does: the validation-row average and its mutation, the `ω_v n w_i/W_v` factor, a grid of mechanisms and comparators, the fitted Gateaux checks, and the floor witness. The "on every fit" ordering claim is removed | fb06cc6 |
| m2 | The formula sums over $\mathcal V_v$, fold $v$'s validation rows, defined in the sentence before it | fb06cc6 |
| m3 | `_limit_scale` floors each limit scale at its point scale and keeps the limit scale's curve. In the population ν̄ ≥ ν and M_K ≥ ν²_sup, so the floor only moves a limit outward and each one-sided limit stays at least as conservative for its target. Where the population scales are equal, both estimates converge to the same value, so the floor adds nothing asymptotically. A smooth curve was preferred to a clamp of the limits themselves. `TestTheFloorAtThePointScale` shows the floor binds on the strata fixture. "In the population" is added in the module docstring, the `nu_limit` docstring, the roadmap and validation-methods.md | 6e93d0a, fb06cc6 |
| m4 | `test_the_estimate_cap_leaves_the_shipped_intermediate_row_licensed` (in `test_sensitivity_limit_coverage_registry.py`): the O2 row resolves licensed at its study's configuration, and `cap_by_estimate` with an experimental support returns it unchanged. With `_CAPPED_FEATURES` widened to `intermediate`, the same row is withdrawn with `ESTIMATE_CAP_SENTENCE`. The plan's step that O2's estimate reads experimental would need a fit at the study's configuration and is not built | 59bc8df |
| m5 | Covered by the B1 floor: the curve factor 1/(2ν̂_v) is at most 5 where the limits run | 6e93d0a |
| n1 | validation-methods.md states that known-regime values keep `influence_variance` and differ from their CV interval by about 1e-4 relative | fb06cc6 |
| n2 | Not changed: support labels are binary, and an unreadable support reads as not supported | none |
| n3 | The zero-strength test gains `unequal_folds` (403 rows, five folds). Dropping the `V n_v/n` rescale fails it (source mutated on a sha-checked copy and restored) | 59bc8df |
| n4 | `_limit_scale` checks `max_bias_upper_limit is None` explicitly | 6e93d0a |
