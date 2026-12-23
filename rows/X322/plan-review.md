**Verdict: amend then implement.** The design is right and its texts reproduce. One gate can pass without reading its
evidence, and three kinds of unmeasured fit stay licensed.

- Plan read: rev 1 at plans `44abdbee`. Code: cleverly-tmle `ceddc6a3`.
- Counts: 1 blocker, 3 major, 6 minor, 1 nit.
- Scripts named below are in `probes/review/ (at review time /tmp/x322-review/)` and run with `.venv/bin/python` from the cleverly-tmle root. "Prototype" is
  items 1 to 5, 7 and 8 of the plan, applied by `patch.py` to a scratch copy of `src/cleverly` in
  `probes/review/ (at review time /tmp/x322-review/)src`, since deleted; `measured.py`, `vacuous.py` and finding 9 need that copy and a copy of `tests`. Item 6 was not prototyped.

## Verified plan claims

| claim | result | evidence |
| --- | --- | --- |
| The file:line citations of section 3 | correct; each was opened | `_interpretation.py` 188, 695, 1054, 4220; `policy.py` 1425, 2247, 3145; `msm.py` 665; `causal_data.py` 1424; `missingness.py` 744; `marginal.py` 1671 |
| Section 0 row counts | match | `rows.py`: 87 rows, 6 exact. `weighted` is unset on 47: 6 exact, 8 point, 2 band, 5 `ovb_limit`, 1 `evalue_limit`, 2 `msm_bound_limit`, 17 tilt (13 and 4), 2 refuter, 4 PIT |
| The section 3 target table | matches for PJ1, LJ1, O3, O4, O5, S6 | `measured.py` in the prototype, 3 seeds each: every text equals the table |
| The recorded cells ran no weights | true where a `cells.csv` exists (point, band, OVB, E-value, SH, continuous-time refuter) | the `weighted` column is all `False`; PIT and tilt have no `cells.csv` |
| The text survives `save` and `load` | yes for all six | `saved.py`: live and loaded texts are equal, callable supports and policies included |
| Constant weights equal the unweighted fit | yes on the four cells tried | `const2.py`, `const3.py`: weights of 1 and 3 give the same T1 psi and p-value, the same SH1 and SH2 ends and SEs to every printed digit, and the same tilt table at 6 decimals |

## Findings

**1. Blocker. The containment gate passes `weighted` and `targets` without reading what the cells ran.**
`FitConfiguration.weighted` defaults to `False`, and `target` will default to `None`. Those are the values almost every row will
name. The registry tests build their cells without either field (`test_refuter_calibration_point_registry.py:97`, and the
continuous-time refuter and PIT registries), so a missing record becomes the expected value.
Evidence: `vacuous.py` makes `read_csv` return `weighted=True` for every recorded cell. `check_scope_containment` still returns
`[]` for all 8 point rows and both continuous-time refuter rows. Section 4 says where the record comes from only for coverage rows.
Fix:
- Every registry test passes `weighted` from `cells.csv`, or from a fresh study fit where there is no such file (PIT, tilt, S cells).
- Every one passes `target` from a fresh study fit.
- For each study, a control sets the recorded value to `True`, or to another text, and containment must fail. Mutating the row, as
  T4 does now, does not catch this.

**2. Major. The static plans of a longitudinal contrast stay unrecorded, so other plans still borrow L1, S1, B1 to B3 and SN1.**
This is LJ1's "+0.25 at node 1 only" on a static regimen. The cells ran (1,1) against (0,0). `others.py static` refits S1's SDR:

    {'first': (1, 0), 'never': (0, 0)}   static and static L2 True
    {'always': (1, 1), 'first': (1, 0)}  static and static L2 True
    {'a': (1, 0), 'b': (0, 1)}           static and static L2 True

Section 2 says that no argument carries a rate across the density ratio, and that ratio changes here. The new axis would also print
"no declared policy, regime or working model" for these fits, which is false. X320 chose the kind `static and static`, but its plan
gives no argument for the other plans.
E4 is not affected, because one binary decision has only two static plans.
Fix: give a static regimen the text of its plan, such as `static (1, 1)`, and list the measured pairs in `targets` for the 11
placebo and negative-control rows with static plans, and `static (1)` for E4. If the coordinator prefers to keep the kind, record that
decision with its reason. In both cases item 1 must say what `declared_target` returns for static, incremental, dynamic and
stochastic regimens. As written, I1 is undefined.

**3. Major. O5 licenses the classifier density ratio, which its cells did not run.**
The O5 fit resolves to the `density` route. The row leaves `ratio_routes` unset. `others.py o5`:

    measured         ey_policy[+1] route density    limit_descriptive False  L2
    classifier route ey_policy[+1] route classifier limit_descriptive False  L2

`targets` does not catch it, because the policy is the same.
Fix: `ratio_routes={"density"}` on O5, a containment check of that axis on every row whose treatment is continuous, and a T1 case.
The dose atoms need nothing: without them the bound already refuses (`o5b.py`).

**4. Major. The O4 text ignores the term names, so a swapped name still borrows the verdict.**
`dataclasses.replace(MSM.linear(modifiers=("W2",)), terms=("(intercept)", "W2", "a", "a:W2"))` keeps the exact `_LinearDesign`
type. Its `msm[W2]` is then the coefficient of `a`. `others.py msm` reads `L2` on it, and its value 0.19977793743 equals `msm[a]` of
the measured fit. This is finding 3 of the plan, a name that licenses another parameter.
Fix: return `UNNAMED` unless `model.terms` equals the terms that `MSM.linear` builds from the same fields. Add the case to T1 and T7.

**5. Minor. Point fits have no axis for the update rule.** `o5b.py` reads `L2` for O1 with `targeting="one_step"`,
`fluctuation="linear"` and `target_weights=True`. The tilt rule already treats these as `targeting_variant` (`missingness.py:752`),
and X320 closed the same gap for longitudinal fits. It is not a declared target, so it can be a separate row.
Fix: name it in "Out of scope" and give it to the coordinator, or record the same test in `procedure` for point fits.

**6. Minor. T2 cannot pass as written.** O2 at `Z = 1` is descriptive on main today. `o2.py`, 12 seeds:
`('cde_z1', 'sparse_arm_plugin', 'L0'): 12`, while `cells.csv` records `influence_curve`. E3 `rr[V=2]` is descriptive too, and the
registry test asserts it. An S6 draw can also miss the event floor (seed 5 has 385 against 390).
Fix: T2 compares each cell with its reading on main, on fixed seeds, and names these two exceptions. Report the O2 drift to the
coordinator.

**7. Minor. The tolerance needs an exact definition.** With no tolerance, every measured fit loses its verdict: `seeds.py` gives
`UNNAMED` on 1,000 of 1,000 PJ1 draws and 1,000 of 1,000 LJ1 draws. "Relative tolerance 1e-9" does not say relative to what, and a
cap near 0 makes a tolerance relative to `U` vanish. The prototype compares sizes at `1e-9 * max(|d|, |a|)` and the held rule at
`1e-9 * max(1, |U|)`. That rule keeps every measured text.
Fix: state the scale, and test doses that sit exactly on the knee.

**8. Minor. Two texts are underspecified.**
- Item 2 gives a regimen's text "at every node", but the LJ1 row says `natural course` without it. State the exception.
- Item 3 reads regimes from `nuisance.regimes.values`. `NaturalCourse` is not in that table (`saved.py`, S6). Read it from
  `extra["learned_rule"].natural_course`, by whole-name comparison.

**9. Minor. More tests break than the plan lists.** In the prototype these fail only because synthetic rows, cells or word lists lack
the two fields: 4 in `test_refutation_gate.py`, 2 in `test_censored_pit.py`, 2 in
`test_learner_assessment_reassignment_design.py`, 8 in the band registry, 6 in the sensitivity-limit registry, and the cases of
`test_check_summaries.py` that read `AXIS_WORDS`. No measured configuration failed for another reason. The witness `own > panel`
in `test_longitudinal_verdict_scope.py` fails (7 against 13), as the plan foresaw.
Fix: add the PIT and reassignment files to the list in section 4.

**10. Minor. Docs miss two readers.** `docs/user-guide/refutation.md` says that weighted rows put a longitudinal fit outside its
study, and says nothing for a point or band fit. `sequential-pricing.ipynb` refutes a dose-policy contrast on the band placebo. Its
stored table already reads `descriptive`, but its reasons can change.
Fix: add both to section 7.

**11. Nit.** Item 6 leaves a guarded `SurvivalDRTMLE(max_iter=100)` reading "looser targeting", the first small point of the scope.
That is defensible, because 200 is its own default and no row covers the class. Say so in the plan.

## Checks

| check | answer |
| --- | --- |
| 1 code claims | no finding |
| 2 theory | no finding. The exact rows hold the design fixed, weights included, and `plasmode` refuses a named weights column |
| 4 scope | O3, O4, O5 and S6 belong here: each reproduced the defect or holds a user name. What is left out: findings 2, 3 and 5. The learned-rule rows need nothing more, because `plug_in` refuses a learner, modifiers and a sieve |
| 5 tests | findings 1, 4, 6, 7 |
| 6 studies | "none" is right. No fit, draw, statistic or threshold changes |
| 7 plots and assessment | no finding |
| 8 docs | finding 10 |
| 9 open questions | Both choices are right. A separate axis is needed because point fits have no regimens. Evaluating the map on the recorded doses is the only reading that a name cannot fake |
| a prototype | Table matches. Over 1,000 draws each, PJ1, LJ1 (all three nodes) and O5 keep one text. Held share: PJ1 0.147 to 0.204, LJ1 0.046 to 0.090 per node. One draw of 2,000,000 (PJ1) and one of 1,000,000 (LJ1), and 9,000 doses put on the knee or the band top, also keep it. Finding 7 |
| b stored fields | Everything is on the live and the loaded result, except the natural course of S6 (finding 8) |
| c same text, other policy | A tighter cap, a subgroup shift and a scale read `UNNAMED`, and +1.5 reads its own size. The held share is not in the text, but the dose law fixes it once the cap is the band top. O4 terms: finding 4 |
| d the name `LTMLE` | No finding. With `guard=()` at `max_iter` 200, 100, 20 and 5 the estimate and SE equal the LTMLE fit exactly. Of the rows that hold `LTMLE`, only E4 can newly cover it: L1 needs `iterated_mean`, LJ1 will need no survival model, and the path rows use that name already. In `validation/` and `sensitivity/`, only the scope comparison and `_band_design` test `fit.method` |
| e `is_weighted` | No number changes. At both lines the feature enters only the registry rule. |
| f counts | no finding |
| g containment | findings 1 and 9 |

## Remediation (plan rev 2)

All eleven findings are adopted.

| finding | section changed |
| --- | --- |
| 1 | 4: T4 mutates the record per study; every cell builder passes the three fields explicitly |
| 2 | 0 (finding 5), 3.3, 3.9: static plans and tilts have a text, and rules and densities read `unnamed`. E4 holds both arms, by the sign symmetry of the log ratio |
| 3 | 0 (finding 6), 3.9, 3.10: `ratio_routes` on O5, checked on every continuous-treatment row |
| 4 | 3.5, T7: `terms` must equal what `MSM.linear` builds |
| 5 | 0 (finding 7), 3.8: fixed here, not deferred, on the `procedures` axis of point fits |
| 6 | T2 compares with main and names the two exceptions |
| 7 | 3.2: the scales of both tolerances; T6 has doses on the knee and a cap at 0 |
| 8 | 3.2, 3.4 |
| 9 | 4: the extra test files |
| 10 | 7 |
| 11 | 3.7 |
