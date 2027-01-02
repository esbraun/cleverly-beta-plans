# X443 | Keep a risk interval beside very small time differences
Rev 1, 2027-01-02

## 0. Sources
BASE e9dd2343b114f6516d24765e1da883bfac8f36c6. Below, inference files are under
`src/cleverly/inference/`. X438 signed ordering is in results.py:1352–1382,1572–1666.
influence.py:3049–3057,3245–3336 defines restoration and subsequent loss.
tests/unit/test_level_bound.py:568–673 supplies the grid and veto controls.
X443 scope, X438 plan and build reports, and the planning, science, challenge,
study and caution guides inform the checks. No external statistical claim.

## 1. Scope
S3. Repair the numerical failure of a constant-level pair in small units.
No new refusal, option, field, matcher, callback evaluation or label.
Document the other cases in §7. Do not change precedence across arbitrary mappings.

## 2. Rule and derivation
In ParameterEstimate._carrying_curve, immediately after carrying_rows(curve)
and before the covariance branches (influence.py:3445–3451), set t = np.finfo(float).tiny.
If and only if _level_loss is not None, components is not None, 0 < _unit < 1,
variance >= t and _unit**2 >= t, rebind the local curve to curve / _unit.
Keep the original mask, fold centring and all stored quantities. Leave every
subsequent check in place. A failed unit conversion no longer poisons its siblings.
A genuine bare refusal has no _level_loss and never enters this branch.

For identified risks a,b of the same population under the original assumptions,
D = s(a−b), IC = s(ICa−ICb), R = s(Ra−Rb) for fixed signed s.
No new conditioning or linear nuisance remainder. The sign is already in the curve.
Both centring operations are linear. Dividing by |s| cancels in the cubic over
second moment to power 3/2 and in squared sum of squares over fourth-order spread
(influence.py:1875–1880,1921–1929). The variance and allowance still scale by s².
Thus the interval is the ordered image of the unit limits, including reversal.
The guards exclude subnormal raw variance or squared spacing.

## 2a. Early challenge
1. Needed two missing intervals and both risk orders back at 1e-150.
   Oracle uses the same fit at unit spacing with all safeguards. Across seven
   spacings all 14 signed intervals and 14 risk reads passed after reload.
   Maximum endpoint error in risk units was 2.78e-17 (evidence/plan/oracle.txt).
2. attack.py and paths.py cover weights including zero, reversal, five folds,
   replay, saves, mapping order and both signs. Clusters and three repeats stayed
   withheld, all-zero Y failed before inference. Empty and unsolved cells keep
   their status checks. No change to targeting, refits, bootstrap draws or bands.
3. Hardest inputs from records.txt, unguarded.txt, limit.txt and public.txt
   - At 1e-150 both siblings retained _level_loss and unit variance 0.000508873
     but had NaN acceleration and infinite df. Restored df is 157.124.
   - At 1e-160 unguarded scaling showed [−0.197044,−0.106097] in risk units
     with variance 5e-324 and zero allowance. Both normal-range guards stay.
   - At shares 0.5/0.5 the real refusal has no loss record. Direct D=0 stays
     withheld. Identity copies in a mapping show ±0.00675709 on BASE.
4. Stop if a valid interval disappears, a genuine veto clears, the guard lets
   that subnormal case through or normalized limits fail the oracle.

## 3. Code
Only influence.py:3449. Both readers are at 3462–3476. Keep _resolve_level,
_apply_bound (3413–3425) and results.py:1588–1656 unchanged. A failed restoration
still vetoes. A bare constant refusal alone still blocks recomputation.
The scope's competing sibling uses private replacement. A public near subtraction
with weights 1+5.01e-10 and −1+5.01e-10 also has components but no loss record.
Giving every such record priority would suppress the valid exact difference.

## 4. Tests
Extend tests/unit/test_level_bound.py:612 alongside the existing grid test.
Check both signs, both APIs, reload, replay, reversed mapping, 1e-90 and 1e-150.
Compare psi/d, SE/d, endpoints/d, addition/d², signed acceleration and df to
unit truth at rtol 2e-12, atol 1e-14. Require positive addition 5.9642242e-5
in risk units. Removing rescaling must fail. Removing both guards must fail
at 1e-160. Keep the record, diagnostic, separation and disagreement tests
at 652 and 701, the hazard tests in test_constant_level.py:2083–2199 and
the no-level, clustered, fold, repeated and zero-weight controls from paths.py.
Check prior interval availability, support and warnings separately from rounding.

## 5. Studies
studies.py scanned 882 modules and 264 manifests. No identified move, fix target
or invalidated verdict (docs/development/method-benchmarking.md:745–776).
Unit differences, multi-visit sums and continuous-time calls miss the branch.
No new pairing, statistic or default. No screen, study or rerun. Budget 0 CPU-h.

## 6. Plots and assessment
No capability, kind, target or support key added. Existing readers see corrected
limits and availability. Keep all band, refutation, validation and sensitivity rules.

## 7. Documentation
In docs/technical-reference/inference.md after line 447 add these sentences.
“Small time differences restored for constant levels use risk units for the skew correction when the variance
and squared spacing are in the normal floating-point range. Use the original
risks from one fit for subtraction. Rebuilding them through identity contrasts
can lose a refusal, and mixing derived pairs can give conflicting decisions.
Near subtraction, a tiny shift or unequal weights can be rounded away or cause
withholding, and a nonlinear function with the same local value and slopes
can inherit the subtraction interval.”
No X443 entry in docs/roadmap.md. No removal.

## 8. Order and dependencies
Independent challenge, red tests, local change, controls, docs, independent review.
Retain X385 record checks (3b1640ed6). X396 adaptive pairs use _adaptive_pair
(results.py:1832–1851), outside this change. At X413 integration check inherited
thin_data/few_events and heavy_tail once per finding. No threshold or label work.

## 9. Decisions for review
Close the mapping and callable cases with §7. Identity copies lose bounds and
records. Local agreement cannot prove identity, even with a gradient. Reusing
parent inference or vetoing every near match would each misclassify valid calls.
Prefer the narrow arithmetic repair. No new provenance protocol.

## Build revision at 2552e5e6c
The three adopted review findings supersede §§2, 4 and 7. After computing
the row mask in _carrying_curve, scale the local curve of a level pair with
components and 0 < _unit < 1 by np.ldexp(curve, -math.frexp(self._unit)[1]).
Require variance >= np.finfo(float).tiny as the sole range guard. Test both
removal of scaling and removal of this guard. Compare ordinary results exactly.
Keep only the contrast advice in §7. No study, label or caution change.
