**Verdict: amend then implement.**

# X187 part B plan review 3

Plan rev 3, plans commit `ad05636a`. Code at cleverly-tmle `0ebd1067c`.
Counts: blocker 0, major 2, minor 2, nit 0. Only what the rev 3 diff touched was reviewed.

All 6 fixes are right in substance. The claim that no other reader is left is not: one more test recomputes a
clustered covariance on row mass, and the gate meant to catch such readers cannot see all of them.

## The 6 findings of review 2

| finding | resolved by rev 3 |
| --- | --- |
| 1 marginal-bound test | yes. Test 11 can be written as stated and fails today on every case listed (table below) |
| 2 targeted MNAR tilt | yes. With the reported mass the tilt at 1e-9 equals the report for ATE, ATT and ATC, also weighted with `repeats=3` |
| 3 projection band | yes. One mass per curve is enough, and each `ProjectionDraw` needs its own, as section 5 says |
| 4 repeated fits move | in part. The paragraph names weighted fits and `t` bands only (new finding 4) |
| 5 two stored vectors | yes. Test 13 is sound: chained and direct SE both .0720050, and .0773338 without the slope |
| 6 bit identity | yes. The test compares two functions on the same curves, so no library version can move it |

## New findings

### 1. major: `check_model()` recomputes a weighted clustered covariance on row mass

`StructuralNestedMeanResult.check_model` builds the difference curve of the stamped structural contrasts and an
`LTMLE` fit, then calls `_split_covariance(..., cluster)` (`longitudinal/structural.py:4338`). That calls
`influence_covariance(curves, cluster)` with no centring at `:1186`, `:1187` and `:1188`. The two rank-floor
scales at `:4344` and `:4354` do the same. The contrasts it compares carry the weights as their mass, and
`inference.md` ("Unequal cluster sizes") gives structural coefficients and `LTMLE` the weights. This is B7's
defect, and neither B7 ("three readers") nor section 5 lists it. The remediation swept `make_estimate` calls only.

`p3.py` (900 subjects, 60 clusters, weights uniform on (.3, 2) per cluster, in 5 folds, 5 splits, two contrasts):

| mass | SEs of the two differences | Wald | p | Satterthwaite df |
| --- | --- | --- | --- | --- |
| one per row (the code) | .019208, .035898 | .05401 | .97444 | 25.00 |
| the weights | .019363, .036159 | .05323 | .97477 | 25.82 |

The SEs are 0.7% to 0.8% short, more than the tilt's 0.3% to 0.6%. An unweighted check does not move.

**Fix.** Add the reader to B7 and to section 5: `_split_covariance` takes `centring=`, and `check_model` passes
`data.weights` on a weighted fit to all five calls. Add to test 12: on a weighted clustered fit, `covariance` of a
one-split check equals `influence_covariance` of the difference curves at the weights. That fails today. Add
`check_model` with weights and clusters to the section 4 scan, and `structural-dynamic-effects.md` to section 8.
Say in section 1 that `_satterthwaite_df` keeps its de-meaned term scale, which its docstring already states.

### 2. major: test 14 cannot be written as stated, and misses two of the known defects

The scan lists calls "that pass a cluster and no centring".

- `VarianceOperator.variance` takes only the curve. Its cluster is inside the operator, so none of its calls
  (`marginal.py:1820`, `:1821`, `omitted_variable.py:2140`, `:3756`) matches the condition. An omitted
  `centring=` there falls back to the weights silently, which is exactly B6. The syntax tree also shows only
  `operator.variance`, the same attribute as `ClusterReference.variance` (`influence.py:876`).
- `median_estimates` dropped the mass by building `ParameterEstimate(...)` directly (`influence.py:4436`). The scan
  does not read that constructor.
- `influence_covariance(curve, cluster)` passes the cluster by position. A scan of keywords alone misses finding 1.
- `make_estimate(..., **carried)` hides what it passes, as in `results.py:897`.

A run of the scan on both keyword and positional arguments does list the five calls of finding 1. The allowed
reason "centred on one per row" would still let an implementer enter them as they are.

**Fix.** State the condition per function: a positional or keyword cluster without centring for the four free
functions and `band_scores`; every `variance` or `covariance` call on a `variance_operator(...)` result without
`centring=`; and every direct `ParameterEstimate(...)` that sets `n_clusters` without `centring`. Give a call
with `**` its own entry. Allow three reasons: stamped later (name the stamp), clusters refused (name the
refusal), or a default mass that the entry justifies for weighted fits. "One per row" alone is no reason where
weights are accepted. Add mutation controls: the scan run on a source string that drops `centring=` from an
operator call, and on one with a positional cluster, must each report it.

### 3. minor: the IPTW table fix parts the table from the report on a withheld fit

Section 5 passes "the weights of a weighted fit" to `with_error`. Section 1 keeps the diagnostic SE of a
withheld estimate as built, on row mass, because the stamp skips it. An `AdaptiveIPTW` fit with an estimated
mechanism is always withheld (`estimated_mechanism_plugin`), so there the two agree today and would part.
`p2.py` (60 clusters, weighted):

| mechanism | reported SE of `ey1` before leverage | table today | table after rev 3 |
| --- | --- | --- | --- |
| estimated (withheld) | .0233668 | .0233668 | .0234559 |
| declared, `mechanism_law="target"` | .0238880 | .0237961 | .0238880 |

The fix is right for the declared case only. Test 12 ("the forms read the weights") passes on the new mismatch.

**Fix.** Give the table the mass the report uses: the weights where the fit's status supplies inference, one per row
where it is withheld. `_record` runs before the status is computed (`iptw.py`, `_record` then
`_inference_status`), so the order must change or the table must be filled after the stamp. State test 12 as: the
row of the reported form equals the reported estimate's `plugin_std_error` before the leverage factor, for a declared
and for an estimated mechanism.

### 4. minor: "repeated weighted fits" leaves out two cases that move

`median_estimates` drops every mass, not only the weights.

- **Unweighted ATT and ATC.** Their draws carry the arm's mass, and the median carries none. `p1.py` (unweighted, 60
  clusters, `repeats=3`): `nu` of `att` goes from 12.913 to 13.046 and of `atc` from 15.700 to 15.604, and their `t`
  critical values from 2.3913 to 2.3885 and from 2.3419 to 2.3432. Section 1 calls these two-arm marginal
  estimates unchanged "except through B7 and the repeated weighted case".
- **`rank_exposures(adjustment="max_t")`.** `_row_correlation` (`exposure_ranking.py:1175`) calls
  `estimate_covariance` on the reported median estimates, so it reads row mass on a repeated clustered fit. With
  weights, 160 clusters and `repeats=3` the correlation of two rows goes from -.218372 to -.218256. The
  adjusted p-values read it, so more than `nu_j` moves.

Both new values are the right ones. No code change is needed beyond the one planned.

**Fix.** Rename the paragraph "Repeated fits". Say that the case is any estimate whose draws carry a mass: a weighted fit, or
an ATT or ATC of an unweighted one. Name the max-T correlation and its adjusted p-values beside the `t` band. Correct
the exception in section 1. Add an unweighted repeated ATT to test 7, and add both to the section 4 scan.

## Checks with no finding

- **Test 11.** Omitted-variable limits of a clustered ATT at zero strength (`level=.975`, one-sided each side) with the
  ATT's mass: (.0449186, .1900259) for one draw and (.0463110, .1910980) for `repeats=3`, both equal to `ci`. The
  code gives (.0448494, .1900951) and (.0462297, .1911793), so the test fails today. For the marginal bound,
  `lower_std_error**2 / multiplier` against `influence_variance` of the end's curve:

  | target | code | own mass |
  | --- | --- | --- |
  | `ate[Sc=0]`, reported or not | .00129461 | .00134721 |
  | `rr[Sc=0]`, reported or not | .00453647 | .00472368 |
  | `att` | .000844933 | .000845126 |

  The ATT gap is a relative 2e-4, so that case needs a tolerance well below it.
- **Test 12, tilt.** With the reported mass, SE at 1e-9 against the report: .045192 and .045192 (ATT, unweighted; the code
  gives .045259), .045525 and .045525 (ATE, weighted; the code gives .045333). `repeats=3`, weighted: .045550 for both.
- **Tilt on a fold-evaluated report.** `finish` runs on fold rows there, so a full-length mass would raise. It does
  not arise: `_restamped_variance` leaves `centring` at `None` for that rule.
- **Projection.** `multiplier_critical_value` takes one `(n,)` mass for all grid columns. The band is refused for a withheld fit,
  so its mass is always a stamped one.
- **Test 8** compares the same arithmetic on stored arrays, so exact equality is a fair demand when every cluster is read.
- **Other readers cleared.** `dose_response.py:2059` (clusters refused at `:1117`); `two_phase.py:1415` (the two-phase route passes
  no cluster, the unmatched case-control design refuses clusters, the matched one returns the stamped report);
  `effect_curves.py:2192`, `blip.py:1585` and `structural.py:2634` (restamped with the weights);
  `riesz` (its later stamp changes statuses and keeps the mass); `mediation.py`, both `survival` results and `atmle`
  (no clusters); `ctmle.py:6320`, `incidence_total` and `validation/nuisance.py:1827`, `:1876` (pass the weights);
  `targeting_curves.py` (half-sample draws, no curve variance); `interventions/learned.py:1741` (repeats with clusters refused);
  the BCa acceleration, `influence_row` and the concentration plot (de-meaned cluster sums, a shape measure and not a variance).

## Commands

`.venv/bin/python <script>` from the repository, each under a minute, at most two at once. The scripts were scratch and are
deleted. Data law of `p1`, `p2` and the tilt, limit and marginal runs: `rng(3)`, 60 clusters of 4 to 29 rows (160 for the ranking), a
cluster effect in treatment and outcome, logistic nuisances, weights uniform on (.3, 2) per cluster. The fixed code was emulated by
patching the reader to the mass named. The projection numbers of review 2 were not rerun.

## Remediation (plan rev 4)

All 4 adopted, none rejected.

| finding | section changed |
| --- | --- |
| 1 | 0 (B7), 1 (Satterthwaite df), 3, 4, 5, 6 (test 12), 8 |
| 2 | 6 (test 14: a condition per function, three reasons, three controls) |
| 3 | 5 (`iptw.py`), 6 (test 12) |
| 4 | 1, 3 ("Repeated fits"), 4 (scan), 6 (test 7) |
