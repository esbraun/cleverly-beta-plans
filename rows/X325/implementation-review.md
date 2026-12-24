merge after fixes

Counts by severity — blocker 0, major 0, minor 0, nit 0. No review fixes required.

X325 rev 2 at plans `8311bdb81972`, with plan-review-2, scope and progress.
Reviewed the full library diff `b8da26d12e79...18f8199e37caa07133cea3504516e149a0e13217` on
`codex/x325-folds`. The separate module, sweep, plot matrix and docs impact checks
remain delivery checks. This review does not certify those runs.

## Verified, no finding

- In `estimators/tmle.py:1279-1355,4719-4744,9204-9208,10796-10809`, both
  preflight and retarget compare the same mass as the conditional estimate.
  For eight unit rows per cluster and declared treatment probabilities 0.25
  and 0.75, four observed assignments each give ATT masses 2 and 6. ATC
  reverses them. The weighted witness keeps both sums at 8 despite varying
  scores, excludes the zero-total cluster, then rejects changed weights.
  Each non-reference ATT arm and the ATC reference are checked. A declaration
  alone leaves the observed-arm rule intact. Filtering all targets preserves
  the remaining refusal order and a valid stacked alternative.
- In `sensitivity/omitted_variable.py:1211-1238,1506-1555,3811-3837,3937-3983`,
  the reported rule selects the operator. Each retarget keeps its own folds.
  The signed curve retains the cross term. Under independent sampling the fold
  factors cancel to give the sum of squares over n squared. For clusters the
  inverse scaling acts on both summands before within-fold centring, using the
  conditioning arm for ATT and ATC. The median includes displacement and
  applies leverage once. A single draw supplies its signed reference curve and
  offset-adjusted margin. Reordering a median leaves the central reference
  curve and design df intact. Stacked diagnostics do not select fold variance.
  Learned split means stay one draw. Their clustered composition is refused
  upstream. The known regime follows its own headline.
- At :1616-1659,3758-3800,4034-4047,5070-5083 the widened fold median
  keeps the point root and exits before the limit search. Single draws,
  existing refusals, missing curves and nonfold widening retain precedence
  or behavior. The three-draw witness switches central draw at unit strength.
  I inspected both printed summaries at equal shares 0.05. They give point
  robustness 0.130 and the stopping explanation without a limit. The report
  reads the point range and the robustness item's refusal. The contour marks
  the point only. No new route, plot kind, exemption or support label.
- The finite-support derivative perturbs each cell and renormalizes, with
  both primitive curves nonconstant. The independent variance oracle uses
  cluster sums and denominator shares. I ran `test_signed_fold_limits` and
  `TestDeclaredMass::test_denominator_mutations` with one thread. All nine
  cases passed, including both signs, pooled and rescaled mutants, loss of
  covariance or displacement, wrong split, wrong arm, wrong weight and
  inclusion of zero-total clusters. Three binary outcome warnings.
- Shared-test verdict — necessary and non-gaming. The existing refusal
  module's only removed line is header prose. New tests extend the same
  preflight and retarget contract with independent input sums, full messages
  and a never-fit sentinel. No prior assertion, threshold, floor, allow-list
  or exemption changed. The positional mutations in `test_cluster_centring.py:789`
  and `test_learned_rule_bound_limits.py:270-277` still remove the last
  argument's mass or replace the variance operator respectively.
- The docs distinguish matched levels, stopping, central references, learned
  means and both denominator forms. The example matches the displayed
  interval 1.336 to 1.590. The binary fold ATE fixture uses identity and the
  binary mean checks range logit. Existing `test_interval_reference.py:242-265,354-385`
  covers MOVER transport and omitted-variable limits. No public signature,
  dependency, provenance or interpreter-specific branch changed. Learner
  reads added by the diff are test fixtures only. No learner tracking,
  certification or new nuisance code.
- Study disposition — no rerun or Recorded before entry. The ordinary
  bound, plug-in and coverage studies use in-sample or stacked reports.
  `_learned_rule_ovb_limits_law.py:455-475` measures learned values, contrasts
  and optimal values, including S6 contrasts rather than their standalone
  comparators. Their variance is algebraically unchanged, up to floating-point
  summation order. Known-score ATT study settings omit clustered fold
  evaluation. Estimate-only fold studies do not use the changed limits.
  No X321 study D in the reviewed base. No new calibration or coverage claim.

## Findings

None.

## Follow-up at 29f6e4301360

No implementation findings. The statistical and docs reviews led to the corrections
in their respective tables. Recheck changed refusal message pins, including the
ordinary forms, and confirm no behavior or shared assertion was weakened.