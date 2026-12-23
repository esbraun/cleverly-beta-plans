**Verdict: amend then implement.** The blocker of review 1 is closed in substance, and the new texts reproduce. Item 10
contradicts item 9 on 11 rows, and measured point rows still license settings that no cell ran.

- Plan read: rev 2 at plans `7366b247`. Code: cleverly-tmle `ceddc6a3`.
- Counts: 0 blocker, 2 major, 7 minor, 0 nit.
- All numbers come from scratch scripts run with `.venv/bin/python` from the cleverly-tmle root, deleted afterwards. Each finding
  states the calls and the output. "Licensed" is
  `resolve("placebo", "t", replace(fit_configuration(r, name), replicates=20, placebo_draw=...))` on main. The policy text was
  evaluated with `probes/review/proto.py`. The full plan was not prototyped, and no test suite was run.

## The findings of review 1

| finding | status | note |
| --- | --- | --- |
| 1 blocker, defaults stand in for records | resolved, wording open | the builder rule is right. The record mutation must act before the builder: finding 5. The same defect returns on the continuous-time rows: finding 1 |
| 2 static plans | resolved | the texts equal the row table on all seven fits (check 2). Label order: finding 4 |
| 3 O5 density route | resolved, two gaps | the measured fit reads `density` and the classifier fit mismatches. Record and plain text: finding 7 |
| 4 swapped `terms` | resolved | the terms rebuilt by `MSM.linear` equal those of the O4 fit (`True`), and not the swapped ones (`False`) |
| 5 update rule of a point fit | partly | every measured cell reads `None`. Findings 2 and 3 |
| 6 T2 against main | resolved | rows are missing from its list: finding 6 |
| 7 tolerance | resolved | 100 draws each: PJ1, LJ1 (three nodes) and O5 keep one text. `Shift(.5, cap=0.)` with 200 doses on the knee reads `shift +0.5 capped at 0` |
| 8 two texts | resolved | items 2 and 4 state both |
| 9 test files | resolved | |
| 10 docs | resolved | rev 2 adds more pages: finding 9 |
| 11 guarded `max_iter=100` | resolved | item 7 says so |

## Findings

**1. Major. Item 10 checks `procedures` on every row, but item 9 leaves it unset on 11 rows, and `{None}` there would be an empty claim.**
I listed the non-exact rows whose `scope.procedures` is `None` and that item 9 does not name. The output is 11: the placebo and
subset rows of `ContinuousSurvivalTMLE`, its 4 PIT rows, and the 5 path rows of `ContinuousLongitudinalTMLE`. Their containment tests
would fail with "axis procedures is unrestricted".
T4 suggests `{None}` for them. But `continuous_survival_configuration`, `censored_pit_configuration` and the
continuous-time branch of `path_calibration_configuration` never set `procedure`. The default would again be the record, which is
the blocker of review 1. The estimator does have such settings (`max_iter=500`, `tol`, `step_size`, `norm`). On
`draw_from_seed("size", 1000, 5)`, with the attribute set on the study's estimator, estimand `cause1 @ t=1.12`:

    {}               psi -0.07606  se 0.03535  procedure None  licensed True L2
    {'max_iter': 1}  psi -0.08272  se 0.03528  procedure None  licensed True L2
    {'tol': 0.1}     psi -0.07358  se 0.03532  procedure None  licensed True L2

One iteration moves the estimate by 0.19 SE and keeps the verdict. This is finding 7 of the plan on another engine.
Fix:
- Record `looser targeting` for `max_iter` below 500 or a looser `tol` in `continuous_survival_configuration`. Then set
  `procedures={None}` on the placebo and subset rows, and add the case to T1.
- The PIT and path rows read hazards before targeting. Exempt them from the `procedures` check by estimand kind, with that reason in
  the code, or set `{None}` and state in the row that no setting applies.

**2. Major. Other settings of a point fit still borrow a measured verdict, and one of them is already recorded.**
The title says "targeting settings". `FitConfiguration.targeting` holds the point targeting scheme, but the point, band, omitted-variable,
stratum, marginal and tilt rows leave `targeting_schemes` unset. Rev 2 does not mention it. Fits of the study's T1 and D2 draws
(`_draw(name, 0)`, seed 3) with one constructor argument changed. `refute(tests=("placebo",), n_replicates=20)` returns `L2`,
`passed=True` for every changed fit:

    T1 measured                       psi 1.042951  se 0.047662
    T1 targeting_scheme="fold"        psi 1.040291  se 0.047526   recorded as 'fold', still L2
    T1 cv_evaluation=True             psi 1.042951  se 0.047656   not recorded
    T1 repeats=3                      psi 1.045086  se 0.047674   records 'folds=5', as one split does
    T1 outcome_by_arm=True            psi 1.041670  se 0.047482   not recorded
    D2 measured (reduced_crossfit="pooled")  psi 0.046864  se 0.012819
    D2 reduced_crossfit="foldwise"    psi 0.048246  se 0.012891   not recorded; this is today's default
    D2 guard=("Q",)                   psi 0.047785  se 0.013082   not recorded
    D2 repeats=3                      psi 0.043753  se 0.012933   records 'folds=5'

The longitudinal axis already writes `folds=k,repeats=R`, and no row covers it.
Fix:
- Set `targeting_schemes={"pooled"}` on every point-treatment row and check it in item 10. The point, band, omitted-variable, E-value and
  marginal `cells.csv` files already record `pooled`, and every measured fit I read has it.
- Write the point cross-fitting axis with `_cross_fitting_axis(folds, repeats)`.
- Put `cv_evaluation`, `outcome_by_arm`, and the guard and reduced cross-fitting of `DRTMLE` on the `procedures` axis. The tilt and
  learned-rule cells do run `cv_evaluation`, so read each value from the study fit. Otherwise name each setting under
  "Out of scope" with an owner.
- The D1 and D2 rows ran the pooled construction, so the shipped default `DRTMLE` would lose its verdict. Tell the coordinator before
  the PR. That is the honest reading, unless an argument carries the size across.

**3. Minor. A point result has no `converged`, and T1 has no step-bound case.**
Item 8 takes the rule of `_targeting_settings`, which reads `result.converged`. `hasattr(r, "converged")` is `False` on every point fit
tried. The flag is on each `Fluctuation` in `r.fluctuations`. In the tilt and marginal limits an `AttributeError` is caught, so the fit would
read descriptive without its reason. "`iterate` and `step_search` reach the same solution" is true only for a walk that converged:

    step_bound=.05                                       converged True   psi 1.0429508387
    step_bound=.0001                                     converged True   psi 1.0429508386
    iterate="best"                                       converged True   psi 1.0429508386
    step_bound=.05, step_search=False                    converged False  psi 1.0212836064   main: L2, passed=True
    step_bound=.05, step_search=False, iterate="best"    converged False  psi 1.0196193790

Fix: define convergence as every fluctuation of every split converged, say "when the walk converged", and add the fourth line to T1.

**4. Minor. "A user's labels do not matter" is false when the nodes' labels sort differently.**
Codes follow the sorted labels of each node. The S1 law refitted with string labels, "always" against "never":

    no/yes at both nodes                static (0, 0) and static (1, 1)   psi 1.1943833553159413
    placebo/active at both nodes        static (0, 0) and static (1, 1)   psi 1.1943833553159413
    none/drug at node 1, no/yes at 2    static (0, 1) and static (1, 0)   psi 1.1943833553159413

The third fit is the measured one and loses its verdict. With those labels, (none, yes) against (drug, no) reads
`static (0, 0) and static (1, 1)` and keeps a verdict that finding 5 of the plan refuses under 0/1 labels.
The three estimates are equal, so the fit does not depend on the coding of a two-level node. The property that does not depend on it is
that the two plans differ at every decision.
Fix: either let the text say that the two plans differ at every decision (then (1, 0) against (0, 1) is covered too, by recoding one
node), or keep the codes, delete the sentence, and state the loss. Add the third line to T7.

**5. Minor. T4 does not say where the record is mutated, and E4 cannot equal its record.**
- With a builder that omits `weighted`, as the point registry test does today, I compared the T1 row restricted to `{False}` with its cells.
  Mutating the built cell reports two problems. Setting the `weighted` column of `cells.csv` to `True` reports none. Only the second
  detects the omitted field.
  Fix: mutate the `cells.csv` column, or the return value of the study's fit, before the cell is built.
- The study records E4 at its numerator only, which is `static (1)`. T4 asks that the row equal its record, and the row holds
  `static (0)` too. Fix: T4 reads the same fit at both risks and asserts that the two E-value limits are equal.

**6. Minor. T2 omits rows that rev 2 edits.** The two continuous-time refuter rows, the 4 PIT rows, the 9 path rows and the 9
reassignment rows all gain an axis. The reassignment cells come from `cell_configuration`, which is written by hand, and the tests build the
continuous-time ones from literals, so containment cannot show that a real fit still reads its row.
Fix: add one real fit of each to T2.

**7. Minor. O5's route is not on T4's list, and its plain text does not name the condition.** O5 is a coverage row, so
`check_scope_containment` never reads it, and T4 names only `weighted`, `targets` and `procedures`. No `cells.csv` records a route.
With `ratio_routes={"density"}` the classifier fit gives `density ratio method 'classifier'`, but `plain_mismatches` gives
`an unverified density ratio method`. T1 asks for the condition in both texts.
Fix: add `ratio_routes` to T4, read from a fresh O5 fit, and name the classifier in the plain text.

**8. Minor. Item 1 misses the structural reader.** `StructuralNestedMean` goes through `structural_configuration`
(`_structural_refute.py:248`), which `fit_configuration` returns early. Set only where item 1 says, the two SN1 rows would lose
their verdict. The plans must come from `result.static_regimens`: `result.config.regimens` holds plain tuples there.
Fix: name the third call site and the source. T2 would catch the omission.

**9. Minor. Section 7 does not cover what rev 2 added.**
- `validation-methods.md` describes `FitConfiguration.procedure` as an axis of longitudinal rows. It now also restricts point rows.
- `learned-rule-ovb-limits.md`, `learner-assessment-reassignment.md` and `refuter-calibration-continuous-survival.md` describe rows
  that gain an axis. The last one lists its scope near line 115 without weights.
- `evalue-limit-coverage.md` line 71 states the E4 scope. It should say that `SurvivalDRTMLE(guard=())` is the same fit.
- `ovb-limit-coverage.md` is listed, but for the names only. It also needs the density route.
- The docstring of `FitConfiguration.procedure` says "a longitudinal method".

## Checks

| check | answer |
| --- | --- |
| 1 review 1 | table above; findings 1, 2, 3 and 5 |
| 2 item 3 | The texts equal the row table. L1, S1, B1, B2, B3 and SN1 read `static (0, 0) and static (1, 1)`. I1 reads `incremental x1 and incremental x2`. E4 (5 nodes, 1 decision, so also the held design) reads `static (1)` and `static (0)`. The seven longitudinal fits read the same after `save` and `load`. A `DynamicRegimen` of constants reads static. On SN1 the blips and `ey_reference` read `None`. String labels: finding 4 |
| 3 E4 both ways | No finding on the claim. See below |
| 4 item 8 | `None` on all of T1, T2, T3, C1, D1, D2, PJ1, O1 to O5, E3, SH1, SH2, S1 to S10, the 6 tilt scenarios, and the reassignment fits P-qg, P-ok2, P-ok3, P-ok4 and P-mis. Only E3 differs from the defaults (`max_iter=100`). `CTMLE`, `DRTMLE` and `AdaptiveIPTW` inherit `targeting_spec()` from `TMLE` with equal defaults, and the stored spec equals the estimator's. No code outside `_interpretation.py` reads the `procedure` of a fit. Same solution: finding 3 |
| 5 item 10 | `ratio_routes`: three rows have a continuous treatment. PJ1 and LJ1 hold `classifier`, and O5 gets `density`, which is what its fit resolves to. No finding on the values. `procedures`: finding 1 |
| 6 T2 and section 7 | findings 6 and 9 |

**Check 3 in detail.** `_limit_reading` reads `fit_configuration(result, selection.source)`, and the source is the numerator, so the
denominator is never read. The branch allows only a pair of static arms, and the row fixes two arms and one decision, so the other arm follows.
`evalue` on the E4 fit (n = 2,000, seed 5):

    arm1 / arm0  rr 0.774831  ci (0.699679, 0.858055)  limit 1.6045067671379276  L2  reads the upper end
    arm0 / arm1  rr 1.290604  ci (1.165426, 1.429227)  limit 1.6045067671379276  L2  reads the lower end

The reversed interval is (1/upper, 1/lower) of the first. It covers the reversed ratio exactly when the first covers the ratio, so the
two-sided coverage carries over. The reversed pair reads the other end by name, but it is the same end of the same interval, the one
nearest 1, and the reported limit is equal. No one-sided coverage has to be borrowed.

## Remediation (plan rev 3)

All nine findings are adopted.

| finding | section changed |
| --- | --- |
| 1 | 3.8, 3.9, 3.10: the continuous-time refuter rows record solver settings; PIT and path rows are exempt, with the reason in code |
| 2 | 0 (finding 7), 1, 3.8, 3.9: scheme, repeats, `cv_evaluation`, `outcome_by_arm` and the `DRTMLE` settings. The default `DRTMLE` loses its verdict, stated in section 1. T11 makes the list of settings complete by test |
| 3 | 3.8: convergence of a point fit; T1 takes the case through finding 7 |
| 4 | 3.3: the text says at how many decisions the plans differ, not the codes; T7 |
| 5 | T4 mutates before the cell is built. E4 names one static plan, so its record equals its row |
| 6 | T2 |
| 7 | T4, 3.10 |
| 8 | 3.6 |
| 9 | 7 |
