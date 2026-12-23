# X322: review of plan rev 5 (fixes of review 4 only)

**Verdict: implement.** Implementation can start. Both open findings are one clause each in item 8, and neither blocks the start.

- Plan read: rev 5 at plans `ea4d03e58c277f66266547d0692fb35b4d8d9b45`, against rev 4 at `9dddaf6b`. Code: cleverly-tmle `ceddc6a3`.
- Counts: 0 blocker, 0 major, 1 minor, 1 nit.
- All numbers come from scratch scripts run as `.venv/bin/python <script>` from the cleverly-tmle root and deleted afterwards. Each check says what its script fits. Fits are
  the studies' own `fit` functions with one estimator attribute changed. Fit seed 3 where the function takes one. No test suite was run.

## The findings of review 4

| finding | status | note |
| --- | --- | --- |
| 1 blocker, the bounds rule | resolved | the declaration is recorded, the clip test is gone, and finding 9 holds the calibrated-propensity case, so T1 runs it. Checks 1 and 2 |
| 2 major, `horizons` | resolved | `3 target times` on the refuter rows, finding 11 in T1, a tolerance in T11, the cost in section 1. Check 3 |
| 3 minor, the exemption from `procedures` | resolved | by method and kind in item 8; items 10, T4 and T5 agree. Check 4 |
| 4 minor, the optional bounds text | resolved | every O1 to O5 and E3 cell now records it. Check 2 |
| 5 minor, containment and the optional texts | resolved | item 9 names the registry tests, T4 has the ledger control. Check 5 |

## Findings

**1. Minor. Item 8 does not say where the bounds text goes on the longitudinal classes, and one natural place withdraws verdicts for no reason.**
A longitudinal fit builds `procedure` from two helpers. `_longitudinal_procedure` also feeds the path readings. `_targeting_settings` does not, because those readings take the hazards before
targeting. `SequentialIPW` already writes `declared bounds` in the first helper. If the new text joins it there, a hazard `LTMLE` fit with a declared bound loses its path verdicts, although
the bound cannot move them. Script: cell LF1 of `longitudinal_calibration`, one draw of 2,000, `local_calibration`:

    g_bounds="auto"     survival p 0.7895538934408153   censoring p 0.9776831509739823   path procedure ['hazards by node']
    g_bounds=(.4, 1.0)  survival p 0.7895538934408153   censoring p 0.9776831509739823   path procedure ['hazards by node']

No test in the plan catches it: T5's equal p-values are for the continuous-time classes, and T11 accepts "recorded on a named axis". The error is on the safe side.
Also, a `SequentialIPW` fit would read both `declared bounds` and `propensity bounds (0.2, 1)`. `test_longitudinal_verdict_scope.py:360` asserts the old text.
Fix: add to item 8 that the bounds text goes in `_targeting_settings`, that it replaces `declared bounds` of `SequentialIPW`, and that the assertion changes with it. Add one `LTMLE` path fit with a declared bound to T5:
it keeps its p-values and its verdict.

**2. Nit. Two words of the bounds rule are not exact.**
- `ContinuousSurvivalTMLE` takes one number, not a pair, and its result has no `config`. "The resolved pair" has no source there. Print the number (`propensity bound 0.2`).
- The nuisance bound is also read on a fit with `treatment_delta=` alone. There `nuisance.missingness` is `None` and the factor is `nuisance.treatment_observation`. On an O3 draw with a missing treatment,
  `nuisance_bound=.45` gives an SE x0.788 with the status `influence_curve`. No verdict is borrowed today: `omitted_variable_bounds` on that fit reads `L0` at either bound, the tilt gives no interval on a fit with a missing treatment,
  and the scopes of the other point rows refuse incomplete data. For the record to be right, test all three arrays, and correct G2 of `settings.md`, which names `delta=` and `intermediate=` only.

## Checks

**1. Can the declaration be read on every class?** Yes. Script: each cell's own fit, then the same fit with a numeric bound; for the point classes `(.02, .98)`, for the longitudinal ones `(.2, 1)`, for `ContinuousSurvivalTMLE` `.2`.

| class (cells) | default reads | declared reads |
| --- | --- | --- |
| `TMLE` (T1, T2), `CTMLE` (C1), `DRTMLE` (D1, D2) | `estimator.g_bounds` = `auto` | `(0.02, 0.98)`; `config.g_bounds` is the same pair |
| `LTMLE`, `SDR`, `IPSI`, `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` (L1, S1, I1, B1, B2, B3) | `config.g_bounds_spec` = `auto` | `(0.2, 1.0)` where the interval stands. S1 at this bound reports no standard error, so its inference status withholds the verdict already |
| `StructuralNestedMean` (SN1) | no `g_bounds` parameter, attribute or `g_bounds_spec` field | nothing to record. It has its own builder |
| `ContinuousSurvivalTMLE` | `estimator.g_bounds` = `auto` | `0.2` |

A scalar and its pair give one text: `resolve_g_bounds(.01, 2000)` and `resolve_g_bounds((.01, .99), 2000)` are both `(0.01, 0.99)`; `"auto"` is `(0.0147, 0.9853)`.
On I1, B1 and B3 the bound moves nothing (0.0000 SE, SE x1.0000), and the fit loses its verdict all the same. Section 1 says so.

The blocker's case, drawn again with another generator (law of T1, `A` redrawn with probability 0.03 and 0.45, `LogisticRegression(C=.001)`):

    auto         raw g 0.2002 to 0.7998   ate -0.0849   SE 0.0791   influence_curve
    (.15, .85)   raw g 0.2002 to 0.7998   ate -0.0849   SE 0.0518   influence_curve      SE ratio 0.655

Review 4 measured 0.698 on its draw. The rule of rev 5 records the second fit and not the first.

**2. Does every measured cell read the text of item 9?** Yes. Script: one fit per cell (n = 2,000; marginal and tilt cells 1,000), with the texts of item 8 for bounds, `fit` arguments and `cv evaluation`, and
`_support._calibrates_variance_of` for "would calibrate":

    T1 T2 T3                    None                                                would calibrate
    C1 D1 D2 PJ1 LJ1 E4         None                                                -        (D1 and D2 add their DRTMLE settings)
    O1                          propensity bounds (0.01, 0.99)                      would calibrate
    O2                          propensity bounds (0.01, 0.99), intermediate held   -
    O3 O4 O5                    propensity bounds (0.01, 0.99)                      -
    E3                          propensity bounds (0.01, 0.99), baseline strata     would calibrate
    SH1 SH2                     None                                                would calibrate
    tilt, 5 scenarios           None                                                would calibrate
    tilt cv_evaluation          cv evaluation                                       would calibrate
    S1 S3 S6 S7                 cv evaluation                                       -
    S2                          None                                                -
    S4                          baseline strata, cv evaluation                      -
    S5                          intermediate held, cv evaluation                    -

Every point fit read `targeting_scheme="pooled"` and a converged walk. The calibrating cells are the ones that item 9 lists for the raw text. The reassignment cells were not refitted here.

The optional pair: O1 to O5 and E3 on draws 5, 6 and 7, declared pair against `"auto"`, largest absolute difference of any estimate or SE:

    O1 0   O2 0   O3 0   O4 0   O5 0   E3 0

**3. The number of target times.** `result.horizons` and `result.restricted_horizons` hold it. The study's one estimator uses `law.TIMES = (0.46, 1.12, 2.32)` in its size and power trials alike, and none is restricted. Script:
`law.sample(1000, 5)`, the study's fit against the changed one, risk differences at 1.12:

    default           horizons (0.46, 1.12, 2.32)   restricted ()   converged True
    horizons=(1.12,)  read (1.12,)   converged True   cause1 +0.0404 SE   cause2 -0.2865 SE
    g_bounds=.2       read 0.2       converged True   cause1 SE x0.783    cause2 SE x0.639

These agree with findings 9 and 11 of the plan (0.78 and 0.29 SE).

**4. The exemption.** The registry holds 4 PIT rows of `ContinuousSurvivalTMLE`, 5 path rows of `ContinuousLongitudinalTMLE` and 4 path rows of `LTMLE`; the last four name `{"hazards by node"}`. This is what items 8 and 10, T4 and T5 say.
The two refuter rows of `ContinuousSurvivalTMLE` have the kind `continuous:ate_regimen`, so the exemption by method and kind does not reach them. T5's equality holds on the PIT reading, `law.sample(1000, 5)`:

    default, max_iter=1, tol=.5, norm="identity", step_size=.03, g_bounds=.2:   survival p 0.10838448934392572   censoring p 0.9702423260629545   (all six equal)

**5. The ledger control.** `tests/canonical/recorded_before.py` parses the ledger, and its `change` field names F18 for all five studies: `refuter_calibration_point`, `evalue_limit_coverage`, `ovb_limit_coverage`, `marginal_bound_limit_coverage`,
`missingness_tilt_inference`. A registry test can therefore read the entry, and a removed entry can fail it. The bounds text needs no second cell: its rows are coverage rows, which `check_scope_containment` does not read.

**6. The changed tests.** T1 is red on main for the two new cases: review 4 measured `L2` on both. T4 can fail through each control that it names: a dropped target count or bound leaves `None` against the row's text. T5 loses only cases that cannot exist.
T11 can pass now, because each entry states its tolerance, and `g_bounds` relabelled fails on the witness above. Sections 1 and 7 agree with items 8 to 10.
The notebooks that declare a bound beside a refutation (`twins-causal-inference`, `sequential-offers`) print `descriptive` for those tests today, so the new rule changes none of those outputs.

## Remediation (rev 5.1)

Both findings adopted: item 8 names the helper, the text it replaces, the single number and the third factor; T5 has the `LTMLE` path case; G2 of `settings.md` is corrected.
