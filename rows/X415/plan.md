# X415 One invariance battery
Rev 2, 2027-01-01. For amendment review before implementation.

BASE ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. The audit found only partial
coverage in 17 of 140 original cells. Keep audit.md and evidence.md as the rev 1
record. This revision replaces the old matrix, timings and exception policy.
No estimator, refusal, documentation, study, plotting or assessment change.

## One module

Add tests/unit/test_estimator_invariances.py in every. Encode this table and
its reasons in the module as the parameter source, including the extra designs,
issue names and strategy exceptions below. Generate one item per pair except
the grouped X410 check. Reject empty rows, duplicate cells, unexplained gaps
and reasons attached to active cells. The ms column gives pair times in code order. Record X421 on dose Z, X410
on the node shuffle and the three proposed exceptions on their exact cells.
All others must pass. Never skip a row because a helper refuses.

Read the codes left to right. The key below explains omitted cells.

Route | Cells | B container or delegation | Other omissions | ms
---|---|---|---|---
ordinary | BSWZUYA | point | - | 63 60 65 60 58 59 65
ctmle_ordered | SWZUYA | point | - | 300 278 314 285 308 257
drtmle | SWZUA | point | binary | 1399 2124 425 525 1383
iptw | SWZUYA | point | - | 62 63 59 62 67 60
analytic_ate | SWZUA | point | binary | 88 74 109 70 65
direct_ate | SWZUA | point | binary | 76 268 104 281 268
ltmle | BSWZU | panel | regime | 93 86 89 87 85
sdr | SWZU | panel | regime | 307 302 89 330
ipsi | SWZU | panel | regime | 99 102 96 92
gcomp | SWZU | panel | regime | 65 62 56 55
ipw | SWZU | panel | regime | 57 83 51 48
gformula | WZU | panel | regime, histories | 62 56 60
analytic_regimen | SWZ | panel | regime, rule | 112 109 166
survival_drtmle | SU | panel | regime, refuses | 582 878
survival_ctmle | SWZU | panel | regime | 3306 3356 5047 3309
snmm | SWZU | panel | regime | 107 109 154 102
blip_projection | SWZU | panel | regime | 188 187 168 297
atmle | BSUYA | trial | refuses | 145 138 137 137 139
mediation_interventional | BSU | mediation | refuses, mediator | 340 340 360
dose_response | SWZU | point | dose | 236 231 215 229
continuous_survival | BSUT | continuous survival | time | 264 291 263 259
continuous_longitudinal | BST | continuous panel | time, penalized | 4722 4881 4972
curve_projection | SWZU | point | modifier | 82 78 115 75
curve_projection_drtmle | SWZU | point | modifier | 228 226 364 265
curve_projection_ctmle_oat | SWZU | point | modifier | 63 61 58 58
curve_ep | SWZ | point | modifier, domain | 120 138 208
exposure_ranking | SWZU | point | candidates | 195 186 178 170
exposure_ranking_drtmle | SWZU | point | candidates | 1535 993 1952 1556
exposure_ranking_ctmle | SWZU | point | candidates | 173 175 169 163

B runs once per ingestion container on its B row. All other rows delegate to that row.
T applies only to continuous clocks. Rescaling discrete indices changes the visit grid.
The extra cluster, term, score and node designs below run once at their owning interfaces.

- binary omits Y because the outcome must stay binary.
- regime omits Y for binary outcomes/events and A because named strategies act on node codes.
- mediator, dose, modifier and candidates omit Y for binary outcomes and A because these are
  numeric mediation interventions, a continuous exposure, a conditional contrast with fixed codes,
  and candidate indicators also used for adjustment, respectively.
- time omits W/Z (no weight argument), Y (event codes) and A (event regimen indexing).
- refuses omits W/Z because that estimator rejects weights on both sides.
- histories omits S because draws follow positions. Rule and domain omit U because the dynamic
  rule or declared cosine domain reads the original units. Penalized omits U because the
  continuous panel's default fits depend on units.

## Exact designs

Start from `fit_<route>` in tests/unit/_capability_sweep_support.py, using
_riesz_kinds.py for both analytic rows and direct_ate. Copy the public calls
and reuse data helpers with their literal settings, fresh on each side. Pass
the changed frame at the input in probes/check.py seams, directly at SDR.fit
for SDR. Never import plans or suppress warnings. Keep n_jobs=1 and existing
fold floors. Apply probes/check.py run overrides for SDR, curve_projection (five
folds each) and continuous_survival (include restricted horizon 1).

- B uses the first observed {0,1} column in A,A1,Y,X1,W,event order. Cast
  to bool or nullable boolean for missing values. Assert changed dtype, same
  values and masks. Map False/True arm tokens back to 0/1.
- A maps A from 0,1 to a,b in order. Map arm and reference tokens back,
  retaining canonical ey1/ey0 keys. Y uses 7+4Y. Subtract 7 from means and
  their limits only, divide all points, SEs and limits by 4.
- U maps every present W,W1,W2,W3,L2 to 3+8x. Multiply transformed projection
  slopes, SEs and limits by 8. For blip apply this only to A2:L2 and retain
  A1 intercept unchanged. For U exclude shifted intercepts from interval and
  status equality because zero now refers to another subject. Check base
  intercept point against transformed intercept plus 3 times the sum of the
  transformed slopes. Drop only the aggregate blip status comparison on U
  because A2 intercept changes to sparse_arm_plugin. Check remaining keys
  and subject predictions.
- For U, Z and dose S substitute a LogisticRegression subclass for each
  explicit logistic learner including reduced fits. Set C=np.inf, tol=1e-11,
  max_iter=5000. In fit compute training means and population SD using
  sample_weight, replace SD <=1e-12 by 1, standardize before super().fit,
  propagate weights, and standardize once in decision_function. Leave OLS,
  GLM, Cox and internal algorithms intact. Continuous survival U already
  standardizes internally. Dose Z uses its own recipe below.
- T multiplies time and horizons including restricted horizons by 8 from
  origin zero, start and stop for continuous panels. Divide horizon tokens
  by 8 and all rmst/rmtl values including errors and limits by 8. Keep risks,
  ratios and risk differences unchanged.
- W and Z start with wt_=1.05+0.3*(i mod 3), i zero-based, passed as weights
  in the design or fit. W multiplies by 7. Z appends 60 copied rows via
  sample(60,random_state=1) with zero weights, reset index. Dose overrides
  sampling. On Z use one fold for SDR and blip and cross_fit=False for
  drtmle. For ordered Z use selection_folds=2 and selection_split=i mod 2
  at each size. All other folds stay as declared.

### Follow subjects

Keep original indices as a side array outside the frame. Record every distinct
full-size nontrivial Folds.assignment in construction order on each fit. Use
a scoped observing wrapper on Folds.__post_init__ calling the original first
and copying assignments only. This includes nested selection vectors with
validation sentinels. Check returned plans too. For continuous panels compare at the person level. Do not change split generators or use
forced labels, copied fingerprints or altered solver behavior.

S reverses positions within groups defined jointly by those vectors and all
0/1 columns (missing separate), then resets index. Require movement and
identical assignments by subject after inversion. For continuous survival S
use cross_fit=True, five folds, explicit unscaled logistic C infinite,
tol=1e-11, max_iter=5000 and the same single Cox libraries. Include event
code and estimator._fold_plan.outer in groups. Default inner selection can
move the fit. For continuous panels reverse rows inside id only and match by id.

For Z with splits, make one preliminary padded fit to get its assignments.
Within each joint assignment tuple place original subjects in original order
in matching padded positions, then fill free positions from the extra rows,
visiting tuples lexicographically. Require sufficient slots, a bijection and
unchanged realized assignments on survivors in the final fit. Compare only
the two final results. A failed preliminary fit also fails the test.
This also permits survival_ctmle Z. Matching its selection split leaves
6.3e-15 absolute across the three contrasts.

Direct S fixes DirectRiesz(penalty=0.75). Inner CV deals positions anew
(riesz/min_distance.py:457). With matched outer folds and fractional weights
the selected scales change and S moves 0.259 SE, versus 1.08e-15 SE fixed.
Direct Z has two pairs. Use Additive(*COSINES.values()) from test_riesz_direct
for the passing control and the default dictionary for the strict case.
Set penalty 0.75 then 0.75*sqrt(368/320). This keeps the actual level fixed
at unchanged width since inflation is one (min_distance.py:128). Otherwise
even fixed columns move by 0.000104. The default dictionary also changes ranks.

## Compare

Require equal keyed sets after mapping, never pair by position. Include all
estimates, ranking by candidate and parameter, curve in_sample aligned on
survivors and producing fit estimates when present. EP has no such estimate
mapping. Compare status and inference_status wherever exposed, supplies_inference,
inference, interval_scale and support.label, plus psi and, when supplied, SE
and both CI limits. Require the same withholding reason and CapabilityError
on refused access. Respect supplies_inference even for a plugin suffix.
Compare emitted library warning category multisets and stored fit_warnings
(category,count) multisets separately, never prose. Fail on new nonconvergence.

Under guide/cautions.md sections 1–5 leave today's labels, floors and warnings
in force until X413. No label work or study. When X413 retires fields, replace
only retired comparisons by plain interval, cautioned interval or no interval,
with sorted caution, reason code, count including missing state and affected
column. Preserve withholding. No inference from an old label to a new caution.

Require finite values and equal shapes. Use absolute gaps <=1e-6 baseline
SE per mapped component, no relative-to-point term. For zero or absent SE
and curve predictions use 1e-8*max(1,abs(base)), covering EP Z at 1.8e-10
and OAT U at 1.2e-12. Largest clean scaled gap about 8e-9. Report route,
change, key, field, values, gap and allowance.

### Z arithmetic

For k original, n padded, expected padded SE multiplier is
sqrt(n*(k-1)/(k*(n-1))) for mean-zero curves. For snmm, blip and ordinary
curve_projection use the exact centered SD (ddof=1) of the base influence
curve scaled by n/k and padded with zeros, divided by sqrt(n). This retains
nonzero means. Compare raw padded SE with that prediction.

For identity and skew_t scale distances from psi to each limit by the
predicted SE ratio, except dose below. For range_logit do this on logits
then invert. For mover reproduce inference/influence.py:3381 from the two
base components, implied correlation and arm reference df, scaling both arm
SEs by the multiplier before forming range-logit limits and combining with
mover_ci. Check the reconstruction at multiplier one first. Reject unexpected
scales. X382 uses its own node correction.

## Additional pairs

Use probes/check.py point, fold, node and edges literally except as specified.
Times in ms, including both sides.

- Clustered S random_state=23 whole-frame sample and C stable descending
  cluster sort (514,74), multi_arm sorted high,low,medium to a,b,c (108).
  Point swap A to 1-A (97), negate ATE and reverse negated limits, SE unchanged.
  Do not add the unused integer wt column in point. Matched fold reversal
  only (97), five random_partition folds seed 23, verify by subject.
- X356 cate_projection[v] for 98.2+0.9v (75), X388 msm[V] at unit 1e-6 (68).
  Multiply slopes, SEs and limits by 0.9 and 1e-6 respectively. Use
  test_projection_units.test_rank_boundaries design at origins 49999 and
  50001 multiplying the second column by 1 and 8. Both pass then both
  raise DataError via msm.check_projection_rank (0.21,0.20).
- X381 use test_score_silent_cells.held once (36). Compare calibration[S]
  times 8 at 17 spacings (16), both DataError at 16 spacings (0.17).
  Floor control finite then DataError (7). No comparison of prediction risk.
- X382 and X410 retain their exact threshold weights. For X382 use
  node(39,1.000000001,117) versus extra=0, both recursions (57,70).
  Compare risk_regimen[a @ t=2]. Assert raw SE squared equals node plus
  influence variance to 1e-12, reach for the first boundary of regimen a 1/3 iterated or 5/18 hazard to 1e-8.
  Keep node variance and multiply padded influence variance by
  (584/585)*(468/467), then rebuild 95% logit limits as check.py pair.
- X410 iterated orders cost 31,31,29,31 and hazard 51,52,51,48.
  IPTW scale control costs 79. Default direct Z adds 230 to the table.

### Strict known failures

One item per issue. First check shape, keys, status, warnings and finiteness.
Return on equality. Otherwise assert the full signature normally. Then raise a dedicated KnownGap only for the specified
remaining numerical mismatch. Mark only that item xfail(strict=True, raises=KnownGap,
reason=issue). Equality returns normally and fails CI as strict XPASS. Removing the
exception removes both mark and signature, retaining the full equality check. No broad
exception handling, unconditional xfail or pass-and-report.

X421 S3, dose_response Z. Use X421 evidence/weight_zero_edges.py data(4), fit, and
the 60 interior rows sampled there (random_state=1, A increment 1e-7), replacing wt
by the fractional cycle before sampling. No edge override. Use its unscaled logistic
fits, C infinite, tol 1e-10. Check all three doses. Require the point moves at 1,
2.5 and 4 to have signs minus, minus, plus, maximum absolute standardized move
0.04–0.07, maximum relative corrected SE change 0.005–0.012 and maximum mapped
limit gap below 0.2 SE. Check equality first. On X421 merge remove this entry.
For this skew-t reference make a comparison estimate exactly as dose_response.py:2321
from the base psi and padded base influence curve (n/k times the original then 60 zeros), retaining inference and
support. Compare its SE and both limits against the actual padded fit. An edge-only
diagnostic leaves the points within 2.7e-13 SE. Never patch edges in the test.

X410 S3. Group orders 1–4 for both recursions into one strict item, fresh pairs,
node(32,1.000000000468753) versus order=o. Check risk_regimen[a @ t=2] finite,
risk 1/6 within 1e-9, same categorical fields, and compare SE and limits. Collect
all eight before raising. Require equality except order 4 where either recursion
may show smaller SE and strictly nested limits (SE 0.03142739 within 1e-6).
Require at least one such mismatch to take the exception. All equal is strict XPASS.

AdaptiveIPTW uses tol=1e-12, max_iter=1000 on Y. Add a passing 4Y control with
those settings. The affine discrepancy persists. A shift adds a multiple of 1/g
to the covariate Q/g (estimators/iptw.py:1615), changing the tilt direction.
Do not infer bias or silently drop Y. See the proposed issue below.

### Proposed separate rows

All S3, finite-sample differences. No claim of inconsistency. Replay with
probes/amend.py (plain tight logistic on Z also reproduces the results).
The following are provisional issue names pending assignment. Register each separately
before merge, substitute its row ID in the strict item, and keep the equality test
after resolution. X415 repairs none. Differences below are changed minus base.
Only the named numeric fields may differ. Check equality before these signatures.

- IPTW origin, iptw Y alone. ATE gap +0.000313135, both arm means change,
  no supplied intervals. Require mapped (ate, ey1, ey0) gaps within 2e-6 absolute
  of (0.000313135, 0.000026541, -0.000286595). See the tilt explanation above.
- DR stopping, drtmle Z. With 240 to 300 rows ATE moves +9.563e-6, about
  0.000134 SE, and the corrected SE and limits move by less than 0.001 SE.
  Require point gap in (8e-6, 11e-6) and that bound. The absolute stopping bar
  1e-3/n reads all rows (estimators/targeting.py:207,2906). Holding it at
  1e-3/240 in a diagnostic leaves 3.6e-14 absolute. The three-fold point fit
  also moved (0.0016 SE). The ranking and curve witnesses stayed within tolerance.
- Direct dictionary, direct_ate Z with default dictionary and matched penalty level.
  Require point gap between -0.021 and -0.016 SE and mapped SE and limit gaps
  below 0.03 SE. The training mask includes zero rows in empirical ranks
  (riesz/direct.py:273 and dictionary.py:213,556). The fixed dictionary control
  closes to 2.8e-16 absolute. Holding only the training knots at base values
  with matched level leaves 4.33e-15 SE. Other Riesz targets remain unchecked.

### Coverage

Pin method and result per route from test_sweep_coverage.covered on the BASE
builder. Check both sides, compare the unions exactly with universe() filtered
to method: and result:. Use literal tags in the table, check observed tags per item, and take unions
from declarations so collection order and sharding cannot affect the guard.
Pin all 29 route names independently, including both
survival builders and direct_ate, and public classes with callable fit in
estimators, longitudinal and survival __all__ except the two hazard learners
CoxHazard and StratifiedNelsonAalen. Inspect classes, not helper functions.
Pin engine: suffixes tmle, drtmle, drtmle/univariate, adaptive_iptw, riesz_tmle,
sdr, ipsi, gcomp, ipw, parametric_gformula, snmm, blip_tmle and collaborative_tmle/
with ordered/None and greedy. Require the following exact set difference
required engines minus covered engines, all prefixed collaborative_tmle/ and owned here by X415.

- derivative/None runs inside ranking but the wrapper exposes no engine tag.
- oat/per_arm runs inside the curve but its wrapper likewise hides the engine.
- discrete/None, greedy/None, lasso/None and learners/None vary candidate search.
  Only ordered represents point selection. Survival greedy has a distinct tag.
- oat/shared and oat/per_arm/parametric_stack vary design sharing and stacking.
  Only the simple per-arm curve represents outcome adaptation.

These are explicit coverage limits. Fail on new or stale tags. Derive actual
tags for the declarations once from S (W for gformula). Never generate expectations at runtime.

## Acceptance and cost

Locked Python 3.13.5, one numerical thread, single observations. Timed 121
table pairs (58.374 s), 23 extra pairs plus held setup and guard (1.671 s
including 48 ms guard), plus default direct Z separately (0.230 s). Total
60.275 s for 145 pairs with setup. First process excluding survival Z and default direct Z, including imports, 61.309 s
wall, 61.277 CPU. Prototype timing includes fold observation and preliminary
fits, uses positional pairing for mapped keys and excludes pytest overhead.
Slowest pair 5.047 s versus tests/ci-budget.json unit_seconds 1500 per item.
Keep every, ungrouped apart from X410. No growth allowance or budget edit.

At build run the module on locked 3.13 and the supported CI matrix. Check
guard failure on dropping iptw and adding a fictitious method. Perturb a
limit by twice its allowance, drop a warning and flip a status separately.
Verify equality fails each strict entry as XPASS and unrelated errors fail.
Repeat each isolated reversion in evidence.md against the module in a fresh
source copy. Require X382 deletion, X388 term and X356 basis failures by
name. Block merge on surviving mutations, stale exceptions or unowned gaps.
Report further mismatches separately with severity and a minimal replay.
