# Re-review: X11 (n2) PR 2, limits (branch `claude/x11-n2-limits`, head fb06cc6)

Reviewer: a fresh, narrow re-reviewer. Scope: whether the fix commits 6e93d0a, 59bc8df and
fb06cc6 (`git diff f5c4843..fb06cc6`) correct the findings of `impl-review-n2-pr2.md`, and any new
defect they introduce. Plan rev 5 sections 2.3 (C6ν) and 4.2 (W8) were read against them.

Check scripts are in `rows/X11/scripts/review-n2-pr2-r2/`. Run them from the worktree with
`PYTHONPATH=src:.`. The first review's `zero_fold.py` and `mutations.py` were re-run
unchanged from `rows/X11/scripts/review-n2-pr2/`.

Counts: **0 blockers, 1 major, 3 minor, 6 nits.**

## What checks out

- **B1 is fixed.** `zero_fold.py` now shows that, on `reference`, `ate_optimal_rule[always 1 vs learned rule]`
  and `ate_learned_rule[always 1 vs learned rule]` refuse `ci_lower`, `ci_upper` and
  `robustness_value_ci` with `CapabilityError` (`inference_gap`, the fold-norm text), and no longer
  hit the `pragma: no cover` defect path. `robustness_value` reports the fold-norm text and no
  `rule_limits`. The summary prints `limits_withheld_fold_norm` and not "none below 1".
- **The B1 witness is non-vacuous.** `np.any(rules.all(axis=0))` holds on both fixtures. Three of five
  fold rules on `reference` treat every row, so fold $\hat\nu_v^2 = 0$ exactly. I ran two mutations
  on a copy of the tree. Deleting the `limit_refusal = _FOLD_NORM_LIMIT_REFUSAL` assignment
  (`omitted_variable.py:2102-2104`) fails 2 of the 3 `TestTheFoldNormFloor` tests. Resetting the
  floor to `<= 0.0` (`_rule_bound.py:272`) fails the synthetic test at 0.5× the floor.
- **M1 is fixed.** I re-ran the first review's `mutations.py` over the five files (249 tests,
  `-n 2`). With no mutation all 249 pass. drop_sigma2 fails 7, upper_no_share 1, fold_share_sign 1,
  upper_curve_x3 5, nu_curve_x3 7 and sanity_nu_value_x2 9, as the remediation table says. Every new
  failure is in `TestTheFittedCurves`. The Gateaux checks do exercise the fitted curves:
  `_reweighted` moves `data.weights` of one row with the stored rules, mechanisms and targeted fits
  held fixed, and `sensitivity_elements` recomputes through the shipped helpers. The stacked
  case monkeypatches `fold_weights` to read $W_v/W$ from the reweighted data. On the unperturbed
  stacked fit the stored report weights equal those masses to 6 decimals
  (0.213088, 0.180697, 0.180738, 0.199655, 0.225821), so the patch replaces a constant by its own
  formula and does not hide a mismatch.
- **M2 is fixed in substance.** "A little wider" is gone. The in-sample optimal note prints no fold
  sentence (`test_the_in_sample_note_names_one_rule_and_the_majorant`). The new claim
  "$z\,\widehat{\rm se}$ is most of the limit's distance from the range" holds on every fixture I
  measured: 55-100% at cf = 0.03 and 0.3 on `fold`, `strata` and `known_regimes`, lower and upper
  (see n3 for the general case). The exact-known note is true under the default
  `nu2_estimator="auto"` (n2 covers the explicit estimator).
- **The refusal follows the repo's conventions.** `MechanismRefusal(key="fold_norm", reason=INFERENCE_GAP,
  roadmap=None)` has the shape of the jackknife and zero-bias refusals, names the point bound as the
  alternative, and maps to its own summary note. `test_refusal_codes.py` allows `INFERENCE_GAP` with
  `roadmap=None` (`test_the_check_passes_a_named_or_forwarded_item`), and the zero-bias refusal is
  the precedent. `inference_gap` is the right code, since the estimate and the point bound exist and
  only the limit's standard error is missing.
- m1, m2, n1, n3 and n4 are fixed as the table says. The unequal-fold zero-strength case pins the
  $Vn_v/n$ rescale.

## Major

### M1. The C6ν floor is a fixed threshold on the doubly robust $\hat\nu_v^2$, so it refuses on estimator noise under a false reason and does not scale with $n$

`src/cleverly/sensitivity/_rule_bound.py:59-67`, `:272`; `omitted_variable.py:2446-2463` (refusal
text); `src/cleverly/_summary/vocabulary.py:4471-4476`; `docs/technical-reference/validation-methods.md:1203-1207`.

$\nu^2$ has no units. It is a Riesz second moment and does not change with the outcome's units or
the weights' normalisation, so a fixed number is not a units error. A floor relative to the point
$\hat\nu^2$ would also be wrong, because C6ν is a condition on each fold. The trouble is the
statistic the floor is applied to and what it is said to mean.

1. **The doubly robust fold estimate goes below the floor through noise, not agreement.** The
   per-row Lemma 3 score of a binary contrast is $2(1/g_1 + 1/g_0) - 1/g_A^2$, which is very
   negative on rows where the received arm has a small $g$. I simulated scores with $g \sim U(0.1, 0.9)$
   and a rule that differs from the comparator on 10% of a fold's 80 rows. The true
   $\nu_v^2 = 0.53$, about 50 times the floor. A fold still falls below 0.01 with probability
   0.077, so about a third of 5-fold fits refuse, and 98% of those folds have at least 3 disagreeing
   rows (`floor_text.py`). At 5% disagreement ($\nu_v^2 = 0.27$) the per-fold rate is 0.12, and 63%
   of those folds have at least 3 disagreeing rows. In those fits the refusal says that the fold's
   rule "agrees with the parameter's comparator on nearly every held-out row", and the note says it
   "matches the comparator on nearly every row". Both statements are false. The alternative, "report
   the contrast with a comparator the learned rule differs from on more rows", is the wrong advice.
   The real cause is a mechanism fit whose Lemma 3 estimate has a large negative remainder, the case
   the point-$\nu^2$ check at `omitted_variable.py:2011` refuses with its own text. The pre-fix
   `<= 0` branch had the same occurrence. The fix gave it a reason, and the reason is wrong.
2. **The stated rationale is wrong.** The constant's docstring says that below the floor "the factor
   $1/(2\hat\nu_v)$ exceeds 5" and the limits would be "read off a curve that blows up". For a score
   concentrated on the share $s$ of disagreeing rows, ${\rm Var}(\varphi)/(4\nu^2)$ stays bounded as
   $s \to 0$. Through `fold_norm_scale` itself, $\sqrt n\,\widehat{\rm se}(\hat{\bar\nu})$ stays at
   0.95-1.0 for $s$ from 0.0024 to 0.1 and $n_v$ from 80 to 100000 (`floor_sim.py`). What fails near
   $\nu_v = 0$ is the normal approximation of a small count. That depends on the expected number of
   disagreeing held-out rows, $n_v s$, and not on $s$ alone.
3. **So the floor is too loose at small $n$ and too strict at large $n$.** At $n_v = 80$ a single
   disagreeing row gives $\hat\nu_v^2 = 0.05$, five times the floor, so the limits ship on one row.
   At $n_v = 100000$ with $s = 0.0024$ (about 240 disagreeing rows per fold), 99.9% of fits refuse,
   although the unrefused delta-method limit is well behaved there. Coverage of the scale's own
   one-sided limit is 0.92 at about 8 disagreeing rows per fold whether or not the floor is set.
4. "Under about 1% of a fold's mass" (constant docstring, validation-methods.md:1206) is loose.
   For a binary contrast $\nu_v^2 = E[1\{d_v \ne K\}(1/g(d_v) + 1/g(K))] \ge 4P(d_v \ne K)$, so a
   population value below 0.01 means under 0.25%.

Fix. Base C6ν on what it is about. Count fold $v$'s validation rows where $d_v \ne K$ (the
weighted, Kish-effective count $(\sum w)^2/\sum w^2$ over those rows). Refuse with the agreement
text when that count is below a declared minimum, for example 10, or when the t-ratio
$\hat\nu_v^2/\widehat{\rm se}(\hat\nu_v^2)$ falls below about 3; for $g = 1/2$ the t-ratio is about
$\sqrt{\text{count}}$. Keep a count of 0 as the exact B1 case. Give a separate refusal, with the
wording of the point-$\nu^2$ check at `:2011`, for a fold estimate that is non-positive or below
its t-ratio while the count passes. Add a test that builds a fold with many disagreeing rows and a
negative $\hat\nu_v^2$ and asserts the mechanism text, not the agreement text. Fix the "about 1%"
sentence and the "blows up" rationale. If the fixed floor stays, at least change the refusal text
so it does not claim agreement ("the doubly robust estimate of a fold norm is below 0.01, either
because the fold rule agrees with the comparator on nearly every held-out row or because the
mechanism fit gives a large negative remainder"), and record in validation-methods.md that the
threshold does not scale with $n$.

## Minor

### m1. The point-scale floor (old m3) is valid but more conservative than needed where the two scales coincide, and the docstring's asymptotic claim is false

`omitted_variable.py:3572-3594` (`_limit_scale` and its docstring);
`docs/technical-reference/validation-methods.md:1181-1182` and the `sup_side` row at `:1329`.

**Validity holds, including at the kink.** Let $U_u = \hat\theta + S\hat B_L + z\,\widehat{\rm se}(\psi_\theta + S\psi_L)$
be the unfloored upper limit for the target $T = \theta + S B_L$, and let
$U_f = U_u + S(\hat B_P - \hat B_L)^+$ be the floored one. Then $U_f \ge U_u$ on every sample, so
$P(U_f \ge T) \ge P(U_u \ge T) \to 1 - \alpha$. The argument never linearises the max. It needs no
differentiability at $B_L = B_P$ and no condition on $\hat B_P$, which only raises the limit. The
same holds for the lower limit, for the median rule over draws (each draw only moves outward), for
the logit-range and MOVER readings (monotone in the centre), and for the limit robustness value,
which can only fall. The limit stays at least as conservative for $\theta + S\sigma\bar\nu$,
and so for the point end $\theta + S\sigma\nu$.

**"Adds nothing asymptotically" is false at the boundary.** The `_limit_scale` docstring says that
where the population scales are equal both estimates converge to the same value, so the floor adds
nothing asymptotically. At $B_L = B_P$, $\sqrt n(\hat B_P - \hat B_L)$ generally has a
nondegenerate normal limit. The floor then adds $S\cdot O_p(n^{-1/2})$, the same order as
$z\,\widehat{\rm se}$, and the limiting coverage is
$P\{Z_\theta + S(Z_P - Z_L)^+ \ge -z s\} > 1 - \alpha$: conservative, not exact. This boundary is
common, not a corner case:
- the majorant with a deterministic binary comparator ($M_K = \nu^2_{\sup}$);
- `exact_known` under an explicit `nu2_estimator="doubly_robust"`, where the range reads the vertex
  score (2.1209) and the limit reads $P_n h$ (2.2096), two estimates of one $\nu^2_{\sup}$;
- the fold-norm scale under any rule learner whose fold rules converge to one rule, since
  Minkowski is an equality for collinear representers.

On the fold-norm side, $\hat B_P$ is the point estimate that reads $V - 1$ rules on rows they were
trained on, with no Donsker condition. The floor imports its in-sample bias into the limit. That
bias is upward, so the limit stays conservative, but it does not vanish at a known rate. On the
fixtures the floor moves a limit by up to 1.3e-3 (strata lower, cf = 0.3) and 6.7e-3
(`known_regimes` `vs always 0` upper, cf = 0.3, about 6% of that limit's distance from the range).

**A better choice is to clamp the limit at its point end, not floor the scale.** Use
$U_c = \max(\hat\theta + S\hat B_P^{\rm side}, U_u)$ and the mirror image for the lower limit.
1. $U_u \le U_c \le U_f$ on every sample, so it is valid for the same target by the same argument.
2. It removes the incoherence m3 was about: a limit never lies inside its point bound.
3. It binds only when $S(\hat B_P - \hat B_L) > z\,\widehat{\rm se}$. Where $B_L > B_P$ that has
   probability tending to 0. At the boundary the probability is small, because $\widehat{\rm se}$
   carries the estimate's own variance. Its excess coverage over nominal is therefore much smaller
   than the floor's.
4. $\hat B_L$ and its curve stay a matched pair, so `max_bias_limit` and `nu2_upper_limit` describe
   what the limit reads.

The limit robustness value still solves a monotone function: the max of two increasing functions
of the strength. Use `brentq` on `side * (max(point_end, limit) - null)`. Not adjusting at all is
asymptotically exact for $T$ and is also valid. The clamp is the smallest change that keeps
coherence. Whichever is kept, correct the docstring: the floor is conservative and not exact where
the population scales coincide.

### m2. The upper-side floor has no witness

`omitted_variable.py:3590`; `tests/unit/test_learned_rule_bound_limits.py:491-513`.

`TestTheFloorAtThePointScale` asserts `upper >= elements.max_bias_upper` on `strata`, where the
majorant already exceeds the plug-in, so the assertion holds without the floor. Replacing `:3590` by
`scale = elements.max_bias_upper_limit` leaves all 214 tests of the four learned-rule limit files
passing (run on a copy of the tree). A shipped fixture does bind the upper floor:
`ate_optimal_rule[learned rule vs always 0]` on `known_regimes`, whose upper limit at cf = 0.3 is
0.4625 floored against 0.4558 unfloored. Fix: assert on that fixture that the upper scale equals
`max_bias_upper` and exceeds `max_bias_upper_limit`. If m1's clamp replaces the floor, assert the
clamp there instead.

### m3. A zero point $\nu^2$ on an optimal-rule contrast still withholds the wide-side limit under a false reason

`omitted_variable.py:2102-2104` (the `elif nu2 > 0.0` branch and its comment), `:385-389`.

The fix sends a zero point $\nu^2$ to the zero-bias refusal on purpose. On `known_regimes_strata`
every fold rule treats every row, so `ate_optimal_rule[learned rule vs always 1]` (and both
strata) has $\hat\nu^2 = 0$ but `max_bias_upper` = 1.007 with a majorant scale 0.99994 and its curve.
The range prints [0.00000, 0.03068]. The summary then warns "the bias scale is zero on this fit",
and `robustness_value`'s `limit_refusal` says "max_bias is zero ... at sigma^2 = 0". Both are false:
$\sigma^2 > 0$, and the upper side's scale is not zero. This is the same false-text class as B1,
and B1 cited it. Fix: route this case through the fold-norm refusal, so a fold rule equal to the
comparator gives the agreement text whatever the point $\nu^2$ is. Alternatively, keep the
`sup_side` limit, which reads the majorant and does not depend on the fold norms, and refuse only
the other side. In either case, reword `_ZERO_BIAS_LIMITS_REFUSAL` so it names $\nu^2 = 0$ as well
as $\sigma^2 = 0$.

## Nits

- n1. `_split_mean_elements` drops `limit_scale` under a refusal (`omitted_variable.py:1138`), but
  no test covers it. Changing it back to `limit_scale=first.limit_scale` passes the three
  learned-rule test files (148 tests), because no repeated fit has a refused fold. One `repeats=2`
  fit on `reference` would pin it.
- n2. `optimal_rule_limits_exact` ("reads the same largest bias as the range",
  `vocabulary.py:4404-4407`) is exact only under `nu2_estimator="auto"`, where `nu2_upper_estimator`
  is `plugin`. Under an explicit `"doubly_robust"` the range reads 2.1209 and the limit 2.2096 on
  `known_g`. "The same largest bias, read exactly from the known treatment probabilities" would be
  true in both cases.
- n3. "$z\,\widehat{\rm se}$, which is most of its distance from the range"
  (validation-methods.md:1183-1184) is a finite-sample statement. When $\bar\nu > \nu$ strictly, the
  scale term $S\sigma(\bar\nu - \nu)$ is fixed while $z\,\widehat{\rm se} \to 0$, so at large $n$ or
  large strengths the scale term dominates. It is already 45% on `strata` at cf = 0.3. Say
  "on moderate samples and strengths", or drop "most".
- n4. Old m4 is partly fixed. The new test calls `cap_by_estimate` with features it supplies, so the
  first review's scenario still passes: `_limit_reading` (`omitted_variable.py:1735-1759`) forwarding
  `("learned_rule",)` for every fit. The remediation table says the fit-level step is not built.
  Keep that open in the PR body.
- n5. The fold-norm refusal also withholds the `sup_side` limit of an optimal-rule contrast, which
  reads the majorant and needs no fold norm. That is conservative and allowed. The refusal text could
  say that both limits are withheld because the pair is published together.
- n6. When the floor binds, `bounds.limit_scale` still reads `fold_norm_mean` (or `majorant`), and
  `elements.max_bias_limit` and `max_bias_upper_limit` hold the unfloored values the limit did not
  use. A reader who rebuilds the limit from the elements gets a different number. m1's clamp would
  remove this. Otherwise, document it next to the `nu_limit` docstring, which already mentions the
  floor.

## Reproduction

- `floor_sim.py`: coverage and $\sqrt n\,\widehat{\rm se}$ of the fold-norm scale's one-sided limit
  through `fold_norm_scale`, with V = 5, $g = 1/2$, $n_v \in \{80, 400, 5000, 100000\}$ and
  $s \in \{0.001, \dots, 0.1\}$, 1000-4000 replicates.
- `floor_text.py`: the probability that one fold's doubly robust $\hat\nu_v^2$ is below the floor,
  and the share of those folds with at least 3 disagreeing rows, for $g \sim U(0.1, 0.9)$ and
  $U(0.05, 0.95)$, 20000 replicates.
- `r2_checks.py` and `r2_most.py`: stacked fold weights against $W_v/W$; the `exact_known` scale
  under both estimators; floored and unfloored limits at cf = 0.03, 0.1 and 0.3 on `fold`,
  `optimal`, `strata`, `known_regimes` and `three_arms`; the scale term's share of each limit's
  distance.
- `kr_strata.py`: the zero-$\nu^2$ optimal contrast on `known_regimes_strata` (m3).
- Mutations ran on a scratch copy of `src/` and `tests/unit/`, with the remaining `tests/`
  directories symlinked. The worktree was not modified.

## Remediation (implementer)

| finding | fix | test or check |
| --- | --- | --- |
| M1 | C6ν now reads the Kish effective count $(\sum w)^2/\sum w^2$ of each fold's validation rows where $m(O, \alpha_v) \ne 0$ (`disagreement_counts`), refused below `FOLD_DISAGREEMENT_MIN = 10` with `fold_norm` and the agreement text. Ten rows give a t-ratio near 3 at $g = 1/2$; the constant's comment records that choice and replaces the "blows up" rationale. A fold that passes the count with $\hat\nu_v^2 \le 0$ refuses with the new `fold_norm_mechanism` (`inference_gap`), worded as the point-$\nu^2$ check, and the summary maps it to `limits_withheld_fold_mechanism`. The "about 1%" sentence is gone from the code and validation-methods.md | `TestTheFoldDisagreementCount`: the Kish count by hand; the `reference` and `known_regimes` agreement fixtures (count 0) give the agreement text on every accessor, the summary and `robustness_value`; a control raises the minimum above the `fold` fit's smallest count and refuses it; tripling each fold representer with `m` kept gives $\hat\nu_v^2 < 0$ at an unchanged count and the mechanism text and note. Fixture survey: every passing parameter has a smallest count of 20 or more, so no shipped limit changed status |
| n5 | Both limits stay withheld under either refusal, which the review allows; the refusal texts now say "The bound publishes its limits as a pair, so both are withheld". Per-side withholding of the `sup_side` limit is not built | text in `_FOLD_NORM_LIMIT_REFUSAL` and `_FOLD_NORM_MECHANISM_REFUSAL` |
| m1, n6 | The floor is gone: `_limit_scale` returns the stored limit scale with its own curve. `_limit` clamps a limit that reads a non-point scale at its point end (`min(limit, point lower end)`, `max(limit, point upper end)`); the limit robustness value solves through `_limit`, so it reads the clamp too. Docstrings (`_limit_scale`, `_limit`, `nu_limit`, module) and validation-methods.md now say the clamp is conservative, not exact, where the population scales coincide | `TestTheClampAtThePointEnd::test_the_scale_is_the_stored_estimate` (strata: scale and curve are `max_bias_limit` and `psi_max_bias_limit`, and the fold-norm estimate is below the point scale somewhere) |
| m2 | No shipped fixture binds the clamp (survey at cf = 0.03, 0.1, 0.3 and up to 0.99 on strata and `known_regimes`). On `known_regimes` `ate_optimal_rule[learned rule vs always 0]` the test asserts `max_bias_upper_limit < max_bias_upper` and that the upper limit reads `max_bias_upper_limit`, then shrinks one side's limit scale tenfold: the clamped limit equals the point end and the unclamped one lies inside the point bound, on each side | `test_the_clamp_holds_a_limit_at_its_point_end[-1.0, 1.0]` |
| m3 | Every learned-rule doubly robust bound now reaches the count check, whatever the point $\nu^2$, so `known_regimes_strata` `ate_optimal_rule[learned rule vs always 1]` (and both strata) refuse with the agreement text instead of the zero-bias one. `_ZERO_BIAS_LIMITS_REFUSAL` now names $\sigma^2 = 0$ or $\nu^2 = 0$ | fixture survey (count 0, key `fold_norm`) |
| n1 | No code change | `TestTheSplitMeanLimitScale`: `repeats=2` on the `reference` setting refuses with `limit_scale` `None` and no `rule_limits`. Its first split refuses, so `first.limit_scale` is already `None` there and the review's mutation passes it; a second test makes only the later splits of the `repeats` fit refuse, and that mutation fails it |
| n2 | `optimal_rule_limits_exact` reads "the same largest bias as the range, read exactly from the known treatment probabilities" | summary tests |
| n3 | validation-methods.md says $z\,\widehat{\rm se}$ is most of the distance on moderate samples and strengths, and that the scale term dominates at large $n$ or strengths when $\bar\nu > \nu$ | prose |
| n4 | The W17 (c) test now calls `ov._limit_reading` with a stub fit whose estimate reads experimental and the `intermediate` features, with `fit_configuration` patched to the O2 configuration. The fit at the study's configuration stays unbuilt, as the PR body says | `test_the_estimate_cap_leaves_the_shipped_intermediate_row_licensed` |

Mutation controls on the fixed tree (each applied to a copy-restored `omitted_variable.py`, sha256
18b41c35...7351 before and after; `test_learned_rule_bound_limits.py` and
`test_sensitivity_limit_coverage_registry.py`, 95 tests): no mutation passes all; deleting the
count check fails 4; restoring the upper floor in `_limit_scale` fails 2; deleting the clamp fails
2; `limit_scale=first.limit_scale` fails 1 (the later-split test); forcing `("learned_rule",)` in
`_limit_reading` fails the W17 (c) test. The first review's `mutations.py`, with
`nu_curve_x3` and `sanity_nu_value_x2` adapted to the three-tuple return of `_fold_norm_limit`,
gives the same counts as before over its five files (206 tests): 7, 1, 1, 5, 7 and 9.
`kr_strata.py` now shows the agreement text on all three `vs always 1` parameters and no
zero-bias text in the summary. `floor_sim.py`, `floor_text.py` and `fixture_folds.py` exercise the
removed floor and were not rerun; a fixture survey through `disagreement_counts` replaces the
last one.
