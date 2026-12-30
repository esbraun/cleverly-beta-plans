# X381 checks at 3447345d2c14550a38615519bbf6ad4a63f2a50f

## 1. Reproduction

Run probes/reproduce.py with tmle/src and tmle first on PYTHONPATH, single BLAS thread.
Python 3.13, NumPy 2.5.5. Seed 0. At 1 and 1e-10 the scope fixture returns
.1077466256 (.05534251787) [-.0007227162,.2162159675] and .0001549798
(.0003089019) [-.0004504568,.0007604165], in the original unit.
Intercept .16333353 becomes .21886206. Rank 2 becomes 1. At 1e10 intercept
9.06e-16, slope .26885246. All three rows and assessment supported.
The fixture suppresses warnings. Unsuppressed there is a generic binary inference
notice at each unit, no warning of lost rank or bad calibration.
Fixing the adjustment B while changing external S alone still gives rank 1 and
.00316105 (.00051914) at 1e-10. At 1e±8 that control retains .1077466256,
unlike refitting with S as input (.10764560 or .09885246).

## 2. Reach

probes/frequency.py uses seeds 0..39 of the same law with adjustment held fixed.
0/80 at .1 or 10 lost rank or moved slope or SE by >1e-8 from unit 1.
80/80 at 1e-12 or 1e12 did both, 75 intervals excluded the unit-1 estimate
(40 small and 35 large). All 160 supported. A paired diagnostic, no estimate
of prevalence among users or of population coverage. S1 stands (plans/external-review/external-follow-up-audit.md:433).

## 3 and 4. First option and truth check

probes/unit.py and probes/oracle.py. Try full inference first. Divide each score by
its positive-row maximum absolute value (unit infinity norm), zero off mass. Keep
raw loss and normalize each log loss pair together before the SVD. Run correction
in calibration coordinates and transform the returned slope, both curves, deciding
combination and offset. No change in nuisance, guard or stopping threshold.

Six exact cells with true g, deliberately wrong Q versus the same fit supplied true Q
(test_score_assessment_tmle.py:298-435). Difference truth (.30666667,-.18571429).
At 1e-12 and 1e12 need .10692833 and 1.81283188 absolute slope correction.
Both trial and oracle deliver it (remaining scores below 9e-15). Trial SE .29095910,
oracle .28075798, each stable, versus .01436599 and .12489554 today.
Log truth (.74413625,-.63291631), today -.35608737 and 3.56698155.
Trial recovers the points but fails the interval check. SE .61481134, .68194370,
.67966588 across small, one, large. Even true Q gives .67055368, .67189110,
.67189543. The raw softplus pair changes span (4,5,5). A one-fit change of
coordinates alone cannot make that calibration invariant.

## 4 continued. Separate calibration

probes/second.py runs log calibration with only both calibration pairs per
score in the alternating solve, correcting their curves separately. Risks keep the
first solve. Same exact law and guards, slope -.63291631 across units,
SE .76245160 with wrong Q and .66753701 with true Q. With a second score in
reciprocal units, wrong Q, log slope SE .77005214, difference .29025674,
each stable. The two-fit log route gives up the documented shared Q* and
moves even the ordinary SE (.68194 to .76245 here). Needs attack before adoption.

## 5. Neighbours and ordinary fits

probes/neighbours.py, units 1e-12, 1e-8, 1e-4, 1, 1e4, 1e8, 1e12.
Targeting curve, 22 first-score point readings with reciprocal compare, largest
change 0. Exact dose law with density divided by u, grid, support, nodes and
bandwidth multiplied by u, wrong Q at physical doses, linear targeting, 10
points and plug-in SEs, max 2.0e-15. No signal in those tests.
Separate row for the raw Gram reciprocal-condition rule (msm.py:210-241,
:1333, effect_modification.py:655-658). Both MSM.linear and the linear
conditional effect over W refuse at 1e±8 and 1e±12. At 1e-12 rcond
4.79e-26 and 3.29e-25. At 1e±4 changes below 3.2e-13. Neither calls
the pooled score basis. Other readers include longitudinal/msm.py:284,
longitudinal/blip.py:733,1564, estimators/_strata.py:586 and msm.py:1388.

probes/ordinary.py 12, first 12 pilot seeds at n=4000. Maximum absolute
point/SE changes for single log .003178/.002108 and paired .007439/.009112.
No label change there. Mean base CPU .521/.625 seconds per fit, incremental
two solves and corrections .134/.316 (retains the same fitted nuisances).

### Stop at the second rule

probes/limits.py and probes/loss.py. In 20 paired three-fold binary log
fits at each n, all 40 supported at base, one at 240 and none at 800 lost
to nonconvergence. Seed 4, n=240, S in [-.096,.399], Z in [.080,.319].
Base rank 8 of 8, score norm 5.78e-17, seven supported intervals including
S slope -.034285 (1.310087) [-2.602009,2.533439]. First solve keeps this
at unit 1 but gives -.02302049 and -.03718034 with reciprocal units at
the two extremes, rank 7. Separate solve fails after 27 rounds at relative
shift .062 at all three units. Keep the stopping tests. Two rules failed,
including a loss of ordinary inference. No plan and no third trial.

Other limit. A binary column 1 + 1e-8 B is mathematically full rank. After
unit scaling the raw normal equations still lose the contrast. At unit one
the slope times 1e-8 reads -.00083663 (.00042972) supported instead of
.10774663 (.05534252). A numerically singular Gram and an SVD dropping a
column are different failures. A score of 1 everywhere has no unique slope.
Changing a zero-weight score from 0 to 1e18 stops today's fit, while masking
before scaling keeps .11843926 (.06216933).

probes/routes.py across nine units. On the iid difference fixture, max
error 3.70e-17 for calibration points, SE and endpoints after conversion,
4.45e-16 for slope curve, 1.80e-17 for score/offset, 7.59e-19 for
intercept + .5 slope, its SE and covariance quadratic form. The latter
variance is .000765699. Same-version pickle round trip before comparison,
public dumps rejects ScoreAssessment. Other probes include unequal weights
(the unpatched parent assessment fails first, isolated above), missing Y,
40 clusters and 3 folds with reciprocal units, JK1, silent cells, empty arm
in one cell and a constant arm for a cost. JK1 difference slope SE .05601453,
max curve change 2.99e-12. Empty-cell slope few_deciding_units_plugin, constant
binary cell both coefficients constant_arm_cell_plugin, cost sparse_arm_plugin.
On log the separate calibration checks read its columns alone. The original
constant-cell log call stops for separation. Repeats, bootstrap, refit variance,
declared stopping and target weights refused. No saved-result migration.
No change proposed to X343 at effect_curves.py:2710-2730,2849-2867,2917-2943
or X345 at :2748-2752,3020-3040 (X345 plan rev 8, code item 11).

## 6. Evidence footprint at the stop

probes/studies.py from the same root. Scanned call sites and matched to
registered() (248 entries). The descriptions text also names the call.
Counted the committed parquet rows by group, including controls reading
fitted estimates and excluding the 12,000 untargeted bias controls. All
five studies present. These are rows reached, including multiple readings
of a draw. Only the smoke compares numerical changes, on property replicate
0 of each group, attempt 0 where the study can redraw.

| study | primary | property cells | property rows | smoke max absolute difference-scale point / plug-in SE change |
| --- | ---: | ---: | ---: | --- |
| score_assessment | 2,000 | 43 | 560,200 | 1.52e-14 / 6.94e-16 |
| score_assessment_compositions | 2,400 | 38 | 228,000 | 2.56e-15 / 1.12e-16 |
| conditional_projection | 0 | 3 | 14,400 | 3.34e-16 / 1.12e-16 |
| working_model_few_events | 0 | 4 | 40,000 | 2.92e-16 / 1.81e-16 |
| replicate_thin_projections | 4,000 | 6 | 1,440,000 | 0 / 0 |

Across 15 difference fits, 81/89 returned rows differ in a point or SE bit,
largest absolute curve change 9.95e-13. The last study has V in {0,1} and
unit maximum already (replicate_thin_projections_law.py:115-127,240-257).
Four studies move in the smoke. If limited to those rounding changes, the
evidence stands with Recorded before notes. No reason to rerun for drift.
Study readers in tests/studies are score_assessment.py:715-753,849-874,
score_assessment_properties.py:81-163, score_assessment_compositions.py:329-350,
conditional_projection.py:899-901, working_model_few_events_law.py:410-428.
The replicate study also reads corrected curves and deciding combinations
(replicate_thin_projections.py:260-308). The study auxiliary at
effect_curves.py:2309-2402 was unchanged.

Only score_assessment reads log here. 45,600 single and 106,400 paired
calibration-group readings, plus 6,000 risk bias readings. Property draw
0 maximum point/SE deltas across returned rows .000921/.000667 single,
.006669/.003843 paired and .112405/.03458 on the deliberate-error law.
The latter group's gated bias rows read risks, not slopes. The ungated
comparison also reads the calibration. No inference about gate passage from
one draw. No new claim, study, shard or rerun on a stopped change (0 CPU-h).
For scale only, the 24-draw pilot smoke above used .00532 CPU-h in timed
regions. Replaying the two 15,200-draw log calibration groups at base plus
both trial solves costs about 6.74 CPU-h, 2.77 and 3.97 by group, each
within 10 h even serially. Excludes summaries, bias group and retries.
This is no launch recommendation. A different log estimator would need a
fresh evidence decision before inheriting the label.

## Reading the failure

Relative SVD cutoff 1e-10 on raw columns (_pooled_targeting.py:40-69,
effect_curves.py:2138-2144). Relative stopping already acts on the retained
basis. A tiny span score can coexist with a large missing slope equation.
The log loss pair at effect_curves.py:2071-2072 changes shape under scaling,
even after dividing both arms by one number. The projection at :2089-2101
also reads an absolute step. Retry and refusal at :2212-2272 use the
calibrated predictor shift and the original numerator checks. The failure
at .062 is far above 1e-6 (estimators/targeting.py:165).

For m=max |s| on positive weight, z=s/m, the tried calibration design
is (1,z), including the projection, both arm loadings, Jacobian, Newton
steps and correction (effect_curves.py:2520-2539,2559-2578,2818-2890).
The reported intercept is unchanged. Divide slope, both slope influence
curves and its deciding vector by m before making the final estimate and
replicate variance. Thus covariance transforms as D V D' with D diagonal,
1/m per slope, 1 elsewhere, for a fixed internal fit. Recompute the offset
as corrected minus first-order mean in reported units. The reported score
is the first-order mean (inference/influence.py:3770-3778), while span
score_norm remains in basis coordinates. Raw risk and pair stay on the
user's scale. This algebra cannot fix a change in the fit itself.
Separate targeting would also lose the shared deciding design of mixed
contrasts (inference/_projection_leverage.py:963-985) and the single Q*
property (docs/technical-reference/conditional-effects.md:411-446).
No reduced regression on an estimated index is involved.

Entry points are study.py:7524-7560,7679-7769 and direct score_assessment
at effect_curves.py:2421. Refusals at study.py:5924-5942. No change to the
saved type gate at estimators/serialize.py:98-101 or parent fits. Targeting
curves use fractional-rank columns at targeting_curves.py:1241-1264.
Dose check follows tests/unit/test_dose_response.py:807-878.
The archive links to X343 were read at plans revision 3ce9e23. No external
paper or inaccessible source supplies a premise.

**Owner decision.** Keep S1 open. Recommend a separate decision on the log
contract before another trial. A difference-only scope would retain the
shared fit but still needs the narrow-spread witness above. Keeping one
joint log fit means accepting real changes under rescaling of the risk
argument. Requiring equal calibration would need another design with
evidence for convergence, mixed contrasts and ordinary support. Neither
prototype is ready.
