# X325 Fold-evaluated omitted-variable limits and known-score cluster masses
Rev 1, 2026-12-23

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

For an admitted fold-evaluated estimate, use its variance operator on the signed
bound curve at every strength. Zero bias then recovers its own marginal interval at
matched levels. Include a known regime on a learned-rule fit when its headline is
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
target label and precedence. No new refusal reason. No change to marginal sensitivity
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
   (:1548-1559, `inference/influence.py:4733-4748`), leverage once, widening,
   `sensitivity/_limits.py:23 bound_limits`, clamp and reference. Keep the
   nonfold variance operator including replicates. Exercise the same calculation
   from :3920 and :4866 for limit robustness values. No zero-only shortcut.

## 4. Tests

- Turn both public examples into targeted unit tests. Check endpoints to rounding
  at 1-alpha/2 for an estimate with two-sided 1-alpha, including a second alpha.
  An unmatched level must change the limit. Check iid unequal folds, 30 equal
  clusters in three folds (t with 27 df), weighted equal masses with unequal row
  counts, equal conditional mass with varying total weight for ATT and ATC,
  a stratified iid marginal and stratum, and multiple ordinary splits with
  differing held-out sets and centers. Check ordinary repeated clustered draws
  wherever admitted. Check a binary mean and bounded difference on their own
  scales. Preserve guarded and point-only paths. A stacked headline with fold
  diagnostics must still give the pooled result.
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

No new method, calibration claim, comparator or evidence row. The two decisions
are exact finite-sample identities, tested above. Zero study CPU-hours, no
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
The point bound, benchmark, point contour, other sensitivity, validation,
refutation and fit plots keep their inputs on admitted fits. Any refit reaching
the guard gets the same decision. Retain existing known-score reader and plot
checks (`tests/unit/test_known_score_att.py:688-705`).

## 7. Documentation

Update `estimators/tmle.py:1223-1257,1552-1558`, the bound docstring at
`sensitivity/omitted_variable.py:3736-3754` and the refusal test module header.
In `docs/technical-reference/` update `cv-tmle.md:659-679` (including the
cluster-randomized example and "all"), `inference.md:1450`,
`point-treatment-tmle.md:702`, and `scope-and-refusals.md:168` with the two
forms and valid alternatives. In `validation-methods.md:1366-1371,1703-1709`
replace both stale exceptions with the signed-curve rule, matched levels,
interval scales and the distinction between ordinary median and learned mean.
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

None required. Use the common variance calculation at positive strength and
match the one-sided level explicitly. Suppressing useful existing diagnostics
or special-casing only the zero point would leave inconsistent limits as the
strength tends to zero.
