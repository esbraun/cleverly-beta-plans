# X325 Fold-evaluated omitted-variable limits and known-score cluster masses
Rev 2, 2026-12-23

## 0. Sources read

All library anchors refer to cleverly-tmle `b8da26d12e79ef2aeb272c4f4359bf7341aab83f`.
Source paths below start at `src/cleverly/` unless they start with docs or tests.

- [Scope](scope.md) and [reproduction](reproduction.md) with [executable examples](reproduce.py),
  plans commit `f610b0208e51`. At matched levels the clustered ATE lower endpoint was
  0.06973602 versus 0.07004631 for the bound. Independent rows also failed.
  Known-score ATT accepted unequal declared masses and refused equal ones.
- `docs/technical-reference/inference.md:870-879,1242,1414-1417` and
  `cv-tmle.md:659-679` give the variance, reference and refusal contracts.
  `validation-methods.md:1359-1375,1703-1709,1998-2020` gives the sensitivity scale,
  learned-rule convention and measurement limits. The interval code takes precedence
  over the obsolete identity-scale sentence there.
- Code and test locators below supply the finite-sample identities. This is a consistency
  repair to existing procedures. No paper or new asymptotic result is needed.
  Apply `guide/science.md` (natural extensions and linear remainder),
  `guide/studies.md` (reruns and sizing), library `CLAUDE.md:39-49`,
  `docs/roadmap.md` (Eligibility and Definition of done), `docs/architecture-invariants.md`
  (Validation and evidence, Weights, bounds, and sensitivity) and the contributing,
  testing-strategy and method-benchmarking guides in `docs/development/`.

## 1. Scope

For a fold-evaluated estimate with available limits, use its variance operator on the signed
bound curve at every strength. Zero bias then recovers its own marginal interval at
matched levels. Withhold limits at **all** strengths for ordinary median-combined
fold estimates under declared stopping. Preserve their point bounds and point
robustness (§§2–3). Include a known regime on a learned-rule fit when its headline is
fold-evaluated. Its standalone fold-evaluated regime fit also changes, so leaving
the former on pooled variance would break the agreement documented at
`sensitivity/omitted_variable.py:3744-3746`. Preserve the learned value and
contrast's existing fold-norm scale and split rule. No new eligibility, coverage,
level, width or learner claim. Keep existing guards, including the known-score
ATT/ATC bound refusal at :1660-1661 and diagnostic-only limits on withheld estimates.

Separately, compare the actual denominator mass for both conditional targets, including
known-score ATC and every non-reference ATT. Keep the existing `api_redirection` and
stacked alternative. Example for the first ATT witness, before the verbatim alternative
at `estimators/tmle.py:1202-1207`:

> cv_evaluation=True cannot be used with these clusters for att: the sum of the declared treatment probabilities per cluster differs (from 2 to 6 across 30 clusters). With clusters that differ in this sum, giving every fold the same weight can bias the estimate, and the bias is largest when clusters with larger sums have different outcomes.

Use “weighted sum” for observation weights, “control probabilities” for binary ATC
and “probabilities of arm {label}” for a named conditioning arm. Keep the existing
target label and precedence. Keep this guard's refusal code. No change to marginal sensitivity
bounds, which use a separate variance contract.

## 2. Theory

Use the same target population, exchangeability, consistency, positivity on each
required arm, finite moments, independent sampling units (whole clusters with id),
fixed folds and existing nuisance and support conditions. For a contrast a versus b
let tau = Q(a,W) - Q(b,W), with Q the conditional outcome mean. In the complete-data
weighted law the conditional target is E[w h tau]/E[w h], h the indicator of A=c
or the declared g0(c|W), c=a for ATT and c=b for ATC. This equality of population
targets assumes the declaration holds in the target law. The empirical denominators
differ. With g the true mechanism and H = 1(A=a)/g(a|W) - 1(A=b)/g(b|W),
the curve in the fixed-weight model is

    w { g(c|W) H (Y - Q(A,W)) + h (tau - psi) } / E[w h].

The known-score form uses the declaration throughout. The ordinary form retains
the observed arm in the second term. This follows by differentiating Q and then the
ratio of weighted expectations. Existing missingness and other score factors stay
in place. Each fold divides by the sum of w h. For random cluster numerator U and
denominator M the leading iid cluster ratio bias in a fold of Jv clusters is
(psi Var M - Cov(U,M))/(Jv E[M]^2) by second-order expansion. Constant M removes
this term. Equal observed arm counts say nothing about constancy of declared mass.

The bound target on side d in {-1,1} is psi + d k B, k the nonnegative strength
and B the side's existing limit scale. For ordinary B = sqrt(sigma² nu²), the
delta curve is (nu² D_sigma² + sigma² D_nu²)/(2B) on regular positive scales.
Keep existing degenerate-scale handling and side-specific scale selection.
Add d k D_B to the stored full-sample estimate curve **before** taking variance
to retain the cross term. The bias curve already represents a full-sample mean.
For rows, the variance is sum(combined²)/n². For clusters apply the existing
within-fold centring and leverage correction to that same combined representation.
Using the target's denominator shares at nonzero strength is the existing finite-sample
convention, not a new coverage claim. The independent terms of the fold calculation
are the sampling units, not the several random splits of the same data.

Declared stopping creates a constraint independent of variance. For draw points
t_r = psi_r + d k B_r perturbed by residuals of magnitude at most M, monotonicity
and translation equivariance put the new median between median(t) ± M, including
ties and even counts. The bound uses M = max_r |mean D_r| over widened draws
(zero for others), D_r the estimate curve alone. This protects against any
draw becoming central. It bounds numerical shifts, with no coverage claim.
The estimate takes the absolute score of the central draw or averaged central
pair, subtracting the corresponding score offset before taking absolute value
(`inference/influence.py:2744-2760,3153,4593-4600,4723-4758`). Even with
zero offsets this can be strictly smaller, including cancellation.
The witness in §4 rules out a continuous margin that both matches at zero and
retains at least M for every positive strength. Freezing the original central
score fails on reordering. Reselecting it can jump at ties and misses changes
of rank under perturbation. Keep the estimate unchanged and use the scope's
refusal option regardless of observed agreement, convergence or residual size.

The ordinary nuisance remainder uses products of mechanism and outcome error
(with conditional odds for the arm form), plus ratio normalization error.
With a correct declaration the mechanism error vanishes. The ordinary orthogonal
scale additionally needs the squared regression and representer errors negligible
at the inference rate, and a quadratic delta remainder away from zero. A plug-in
norm retains its existing first-order sensitivity to mechanism error. No new
reduced regression on an estimated index, so the guide's linear-remainder H1/H2
restriction is not triggered. Retain existing restrictions including the
consistent-mechanism point-only path (:1206ff). No support lift.

## 3. Implementation

1. In `estimators/tmle.py:1217-1346` keep the early exits and order. For a conditional
   stem obtain `estimator._known_score(data, stem)` (:10762-10776) and call
   `estimators/base.py:2740 conditional_mass(data, arm, known_score=...)` for each
   conditioning arm, as the variance already does (:11534-11578,12018-12032).
   A declaration alone does not select the form. Other stems keep total weight.
   Preserve the third argument (total weight) to `unequal_positive_cluster_mass`
   (`inference/cluster.py:991`), its tolerance, and the original weight scale.
   Carry the triggering form into message construction. Use :1209's decimal mode
   even without weights for a probability sum. If distinct endpoints round to the
   same string, increase precision until distinguishable. Preserve old arm-form text.
2. Pin both preflight (:4694-4710) and retarget (:9161-9174). Keep the
   known-mechanism checks (:4844-4851). The old extra suggestion to drop the
   conditional stems leaves `known_score` without a target. For that form give
   only the valid stacked alternative. After filtering an "all" request, if no
   conditional target remains, retain the first conditional mass refusal
   with the actionable stacked redirect. First respect any
   remaining mass refusal. Keep ordinary "all" filtering and admissible partial
   known-score reports. Never silently change conditional form.
3. In `sensitivity/omitted_variable.py:1193,1443-1521` carry each actual estimate's
   `covariance_rule`, validation indices and fold mass with its private `_Draw`,
   including each retargeted draw. Default the added private metadata for the
   curve-free path at :1437. Use that draw's nuisance folds for one ordinary
   split or each ordinary repeat. Read the reported rule, not the presence of
   `cv_tmle`, fold targeting or a learned feature (:9563-9582,9711 of tmle.py).
   Include the iid stratum mixture (`estimators/_strata.py:934-941`).
   Keep the split-mean fit branch distinct (:1473, tmle.py:6283-6313).
4. Do not assume `estimate.centring` is populated. The fold builder
   (`estimators/tmle.py:12106-12126`) stores cluster terms, and the restamp
   (`inference/influence.py:970-1014`) skips this rule. For clusters use the
   stored mass when present, otherwise recover the fold builder's mass once
   from the resolved `ArmParameter.conditions_on` (`sensitivity/_parameters.py:100`),
   calling `conditional_mass` for the conditional arm, otherwise taking data
   weights, ones if unweighted. No known-score conditional bound reaches this
   branch. Preserve the existing learned fit's mass. Keep nonfold handling intact.
5. Pass this draw context into `_bound_std_error` (:3729-3769) from
   `_clamped_limit` (:3865-3917). Keep the current learned split-mean rule on
   the mean curve. For each fold-evaluated draw undo n/(V n_v) on the **combined**
   curve within each held-out block and use `cross_validated_variance`
   (`inference/cluster.py:416-542`) with its mass. Equivalently the iid branch
   needs only the uncentred sum of squares over n². Reuse the existing learned
   single-split calculation. Never route an ordinary repeated fit to the learned
   mean. Retain the median of within-draw variances plus squared displacements
   (:1548-1559, `inference/influence.py:4733-4748`), leverage once,
   `sensitivity/_limits.py:23 bound_limits` and clamp. On a single fold
   draw use the headline's `residual_margin` throughout, respecting score
   offsets. Bias has no targeting residual. Keep the nonfold operator
   including replicates and nonfold maximum widening. Exercise the same
   calculation from :3920 and :4866 for limit robustness values.
6. Preserve reference separately from variance (:3895-3911,
   `inference/influence.py:3856-3866,3947-4002`). One draw supplies its
   combined curve, including a learned split mean represented as one draw.
   On admitted ordinary repeats pass `influence_curve=None` as today. With
   endpoint and spread supplied this retains the headline's original central
   curve (average for an even pair) for curve-dependent df and skew. The
   reference uses the replaced point and variance where applicable. Keep the
   headline design df (minimum across repeats at median construction, subject
   to fit restamping and leverage cap) and transported MOVER multiples.
   Never sum df over splits. This convention avoids jumps from reranking
   the reference during root finding. It does not identify the headline
   curve as the influence curve of a shifted median.
7. In `_combined_elements` (:1562ff), after existing refusals and missing
   curves, withhold otherwise available limits when len(draws) > 1, the
   headline covariance rule is `fold_evaluated` and its `rule_widened`
   is true (any widened draw at median construction). Pass headline metadata
   from callers as needed. This excludes split means by construction. Use
   `MechanismRefusal` with a distinct key, existing `INFERENCE_GAP` and
   point alternative as at :1218. Explain that the estimate widens by its
   central score and bounds need protection across draws as strength changes.
   Clear combined limit curves, retaining per-draw elements and point scales.
   Ensure `_has_limits` is false and :3975 exits after the point root and
   before any limit evaluation. Keep validation and prior status precedence.
   Skip both limit readings at :3718ff for this refusal. No clamping, stored
   limit, licensed limit statement or numeric diagnostic. Use existing
   accessor and serialization paths (:3283ff,4992ff).

## 4. Tests

- Turn both public examples into targeted unit tests. Check endpoints to rounding
  at 1-alpha/2 for an estimate with two-sided 1-alpha, including a second alpha.
  An unmatched level must change the limit. Check iid unequal folds, 30 equal
  clusters in three folds (t with 27 df), weighted equal masses with unequal row
  counts, equal conditional mass with varying total weight for ATT and ATC,
  a stratified iid marginal and stratum, and multiple ordinary splits with
  differing held-out sets and centers. Check ordinary repeated clustered draws
  wherever admitted. Positive limit checks on ordinary repeats use no
  declared stopping. Check a binary mean and bounded difference on their own
  scales. Preserve guarded and point-only paths. A stacked headline with fold
  diagnostics must still give the pooled result.
- Reuse the [review witness](plan-review.md) with three repeats, step bound
  0.01 and sample_size stopping. Check residual margin about 0.00193045
  versus maximum 0.00285520. In draw order the observed (psi, B) are about
  (0.154027, 0.991616), (0.135652, 0.970471), (0.129147, 0.971961).
  Assert the lower median switches from draw two at zero to draw one by k=1
  (rho=1, cf_y=cf_d=(sqrt(5)-1)/2). Check refusal at zero, near zero and
  after the switch on both sides and in both robustness APIs. Independently
  verify median point ends and the point root. Fail on any limit solver
  call. Include even repeats, equal residuals, clustered repeats where
  admitted and prior refusals. Pin working single widened draws at zero
  and positive strength, unwidened repeats, learned split means and unchanged
  nonfold maximum widening. For admitted repeats check reference inputs
  against the headline even after reordering, including a curve-sensitive
  reference where admitted, and clustered design df separately. For one
  draw check the signed reference curve. Distinguish reference from variance.
- Independent finite-support oracle for both signs at positive strength. Choose
  nonconstant W, overlapping treatment, interior binary outcome probabilities
  and nonzero variance and representer curves. Check the ordinary scale derivative
  by perturbing one support probability with compensating normalization. For an
  ATE with saturated nuisances use sigma² = E[Q(1-Q)] over observed (A,W) and
  nu² = E[1/g + 1/(1-g)] over W. For the variance test use unequal held-out
  counts, nonzero fold sums and nonorthogonal estimate and bias curves. On
  full-sample-scaled sums S_j within each fold with m read clusters and shares
  s_j, sum (m-1)/m times [(S_j - s_j sum S)/(1-s_j)]² over clusters and
  folds, divide by n² (`inference/cluster.py:273-306`). Exclude a cluster only
  if its mass and all its curve entries vanish. Use iid squares for rows.
  Hand-combine repeats and check the public limits and a limit robustness root.
  Mutants for pooling, losing the cross term, wrong sign, scaling only one
  summand, using total instead of conditional mass, recycling split one, averaging
  repeats, and dropping displacement must each miss a named witness. Unscaled
  and rescaled iid formulas are algebraically equivalent when applied correctly,
  so test the failure of double scaling, not their equivalence as a mutation.
- In `tests/unit/test_fold_evaluated_cluster_refusal.py:244-357` add the two
  reversed decisions, plus ATC, fractional unweighted sums, weighted target-law
  declarations with unequal weights and nonconstant scores, a zero-weight cluster
  and a three-arm nonfirst reference. E.g. alternate (0.2,0.3,0.5) and
  (0.4,0.3,0.3) with arm two (middle column) as reference, fixed counts and
  equal sizes. Only ATT triggers. Permute columns to vary reference mass.
  Compute expected sums from the input table. Patch back indicators, omit weights,
  select the wrong column and include zero-total clusters separately. Pin full
  messages, never-fit sentinel, "all" with some and no conditional targets left,
  retarget following a weight change, and successful stacked redirects. Preserve
  arm-mean with a declaration, estimated mechanism restrictions, unclustered
  and learned-rule behavior. Compare admitted fold denominators and points to
  hand sums of weighted targeted contrasts.
- Keep `test_cluster_centring.py:780-791,1320` and
  `test_learned_rule_bound_limits.py:253-280` mutation checks effective when
  changing the private signature. Add matching learned known-regime and standalone
  fold fits, including nonzero limits. Check learned split means and stacked
  regimes separately. No exemption or floor change. Review any shared test
  adaptation explicitly in the implementation review and PR.

## 5. Studies

No new method, calibration claim, comparator or evidence row. The mass and variance
identities and limit exclusion are deterministic checks above. Zero study CPU-hours, no
replications, calibration cells, gates or red-cell decisions. Under the rerun rule
the following registered paths are unaffected:

- `tests/studies/omitted_variable_bound.py:163` uses in-sample fits and
  `omitted_variable_bound_plugin.py:625-639,1005-1024` uses in-sample or stacked
  fits. `ovb_limit_coverage.py:274` uses in-sample fits.
- `learned_rule_ovb_limits.py:314-325` and `_learned_rule_ovb_limits_law.py:557-583`
  retain their learned-value/contrast scale and variance. Verify their measured
  names remain on that branch. No measured ordinary fold limit is inferred from them.
- `known_score_att_law.py:406-414,433-480` uses in-sample and stacked settings.
  Existing fold variance and few-cluster studies of the estimate itself do not
  use a changed variance or the declared conditional guard.

Recheck against the implementation base, including X321 study D if present.
Record classifications in the PR. A newly identified changed result that stands
needs the Recorded before entry. If a verdict depends on a defective measured
path, review the design and rerun in this row through a separate authorized runner
before the library PR. No study is authorized by this plan alone.

## 6. Plots and assessment

No new result class, fitted method, engine, target family, estimand, option,
feature, support key, sweep kind, plot matrix entry or exemption. Existing
omitted-variable limits, limit robustness values and their summaries, figures
and combined report must consume the corrected output without relabelling.
Check one end-to-end fit against the direct bound and displayed limit reading.
For §3.7 test the bound and standalone robustness mapping, summary, figure
and combined report end to end. State the refusal reason, omit limit fields,
bands and limit robustness under every name (including plug-in aliases),
and never describe unavailable inference as an unreachable threshold.
Limit-only reads must refuse explicitly. Retain point-only displays.
The point bound, benchmark, point contour, other sensitivity, validation,
refutation and fit plots keep their inputs on admitted fits. Any refit reaching
the guard gets the same decision. Retain existing known-score reader and plot
checks (`tests/unit/test_known_score_att.py:688-705`).

## 7. Documentation

Update `estimators/tmle.py:1223-1257,1552-1558`, the bound and robustness public
docstrings, `_bound_std_error` and `_limit` at
`sensitivity/omitted_variable.py:3736-3754,3824-3864` and the refusal test module header.
In `docs/technical-reference/` update `cv-tmle.md:659-679` (including the
cluster-randomized example and "all"), `inference.md:1450`,
`point-treatment-tmle.md:702`, and `scope-and-refusals.md:168` with the two
forms and valid alternatives. In `validation-methods.md:1366-1371,1703-1709`
replace both stale exceptions with the signed-curve rule, matched levels,
interval scales and the distinction between ordinary median and learned mean.
Explain the single versus repeated reference curve and df (§3.6), the
declared-stopping conflict, all-strength exclusion and available point
outputs in the technical reference, user guide and affected docstrings.
Restrict the maximum-margin description to the remaining multi-draw route.
Leave the marginal sensitivity text at :3677 alone. Give the matched-level
example by `docs/user-guide/sensitivity.md:158`. X325 is absent from this
base's public roadmap. Remove an open X325 entry only if added before delivery.

## 8. Order and dependencies

1. Evidence is committed. Review this plan on branch. Coordinate overlapping
   documentation and `omitted_variable.py` edits with X321 and X326. X321 owns
   width and measured levels, X326 plain-limit eligibility after X321. No
   dependency on a new registry decision for this numerical repair. Integrate
   on the current predecessor if edits overlap. Keep unseen cells unlicensed.
2. Pin failing witnesses, implement mass and limits in independently reviewable
   commits with their tests, then docs. Push each step and keep handoff current.
3. Run focused refusal, known-score, cluster centring, learned-rule, sensitivity
   limit and few-cluster tests, lint, types, prose and docs impact. Full suite in
   CI only. Review the implementation and resolve findings before opening a
   merge-ready PR. Keep study and shared-test dispositions visible there.

## 9. Open questions

None required. Apply the same eligibility at every strength, including
the entire limit robustness search.
