# X221 plan review, rev 2

**Verdict: amend then implement.** The rev 1 fixes are right in direction, and the section 3 table agrees
with the artifacts on every line but one entry. The new regimen descriptors are not yet a usable rule: they
misread the natural course of five rows, and they have no reading for plans that Part A rows accept. All
of it is fixed by editing sections 2 to 5.

Read at plans commit `aa8db3b48d29`; code at cleverly-tmle `4940e26b`.
Counts: **1 blocker, 5 majors, 6 minors, 0 nits.**

Scripts ran from the repository root as `PYTHONPATH=. .venv/bin/python <script>`, one process, each under
15 s. The appendix gives their substance.

## Blocker

**B1. The natural course of five rows does not read `natural`.** Section 2 gives `natural` to an "identity
policy". The studies of G61.levels, G61.density, G61.classifier, G61.cross_fitted and G63.held.mtp declare it as
`ModifiedPolicy("natural", pieces=(Piece(-inf, inf),))` (`canonical_hazard_mtp.py:122,127`,
`canonical_hazard_time_varying.py:107`). The library's recognizer, `is_identity_policy`
(`interventions/policy.py:1425`), returns `False` for it: it knows `Shift(0)`, `Scale(1)`, `RiskRatioTilt(1)`
and a `JointPolicy` of these. Script A prints, for each study's own fit:

```
G61.levels      natural ['ModifiedPolicy']          G61.vector  natural ['JointPolicy*ident']
G61.density     natural ['ModifiedPolicy']          G18.policy  natural course ['Shift*ident']
G61.classifier  natural ['ModifiedPolicy']          G18.stochastic natural course ['Shift*ident']
G63.held.mtp    natural ['ModifiedPolicy']
```

So on these rows the natural course reads `mtp`. On G61.cross_fitted its unmeasured level then matches "the
level of mtp" and stays supported, the fault rev 1's B3 named. On all five the measured difference becomes
`mtp` against `mtp`, matches nothing, and loses its support. G61.cross_fitted was not refitted (the primary
does not run it); `FITS` and `regimens()` give it the `gaussian` law of G61.classifier.
*Fix:* define `natural` as: `is_identity_policy`, or a `ModifiedPolicy` whose every piece is the identity map,
or a resolved plan that assigns the observed treatment to every row. The last clause covers `apply=lambda a: a`.
Put it in a support-only helper, because other code reads `is_identity_policy`. Test 2 checks both the levels
and the difference on G61.levels, G61.cross_fitted and G63.held.mtp with the study's own declarations.

## Majors

**M1. The descriptor must read the plan up to the visit, or four measured bands lose their label.** A
target at visit t depends on nodes 1 to t only. The studied rule treats everyone at node 1, so the rule at
visit 1 *is* always at visit 1. Section 3 declares the rule at visit 2 only, so its visit 1 level and
difference turn experimental beside an identical supported estimate. Section 4.4 applies the check before
the bands, and `band_support` combines every member. Script B, study fits with `simultaneous=True`:

```
row G11            reported 10 scored  8  band now: supported  band after the check: experimental
row G13.in_sample  reported 20 scored 16  band now: supported  band after the check: experimental
row G27            reported 15 scored 13  band now: supported  band after the check: experimental
identical (estimate and influence curve): rule @ t=1 == always @ t=1; rule vs never @ t=1 == always vs never @ t=1
```

These are the `all_reported` bands those studies gate and pass. G38.in_sample reports the same two unscored
names and also licenses `band`; the primary fit there reads experimental today, so the change was not
observed on it. Rev 1's "no row with a restricted target list licenses `band`" no longer holds: M3's fix
gave every row a list.
*Fix:* compute the descriptor from nodes 1 to t. The rule at visit 1 then reads `1`, and so does the plan
(1, 0). Add to test 2: the study fits of G11, G13.in_sample, G27 and G38.in_sample, and each other `band` row,
keep a supported band. Add the mutation "read the whole plan at every visit".

**M2. A constant rule regains the label its static twin lost.** `lambda h: 1` is "any other deterministic
known plan: a rule". On G31.three_arm the level of arm 1 and arm 1 against 0 are unmeasured, and rule against 0
is measured. Script C, that row's study law, visit 3:

```
ate_regimen[arm1 vs arm0 @ t=3]   psi -0.128669  se 0.026386
ate_regimen[const vs arm0 @ t=3]  psi -0.128669  se 0.026386
```

After the check the first reads experimental and the second supported, for one estimate.
*Fix:* read the resolved assignment. A plan that gives every row one code through visit t takes that code,
however it was declared. Test both declarations, and a one-hot `Stochastic` node.

**M3. A static plan that switches is not covered by a study of one rule.** The argument "a switching
static plan is a rule that ignores the history, so a study of a rule covers it" runs the wrong way: the
study scored one rule, not all of them. It also contradicts the next paragraph, which refuses arm 1 for
arm 0 because the follow-up weights and risk differ. They differ here too. Script D, G11's law, n = 2,000, one
draw, standard error of the visit 2 risk: always 0.01815, the studied rule 0.01868, plan (1, 0) 0.03153, plan
(0, 1) 0.01889. Rev 1's M3 example (`early`, `late` against `never`) stays supported at visit 2.
What does hold is weaker: the estimator, the influence curve and the support key treat both alike
(`regimen_kinds` docstring).
*Fix:* keep the class if wanted, but state it as a class judgement, as for `stochastic` and `mtp`. The row
measured one member. Say so in section 2, in the user guide, and in the row's limit, naming the rule that
was studied. If it is to be evidence of the target, give switching plans a descriptor no row declares.

**M4. Separable arms have no descriptor, so G49 cannot be declared.** The table has no line for `Separable`,
and these plans sit in `config.separable`, not in the `config.regimens` that `_static_arm` searches (script C:
`regimens` holds `a0`, `a1` only). The levels matter: on a G49 fit with `sep20` and `sep21`, which no cell scored,
every estimate reads supported today. Two further points:
- "Visits 1 to 3" is wrong for one entry. The study reports 42 names and scored 41; the missing one is
  `ate_regimen[sep10 vs a0, death @ t=1]`, exactly 0 with standard error 0.
- Section 3 does not say which differences count. All were against `a0`.

*Fix:* descriptor `separable(level of each cause, first cause)`, with causes by position. Declare levels
of 0, 1, sep(relapse 1, death 0) and sep(relapse 0, death 1), and the three differences against 0, both
causes, visits 1 to 3; sep10 against 0 for death from visit 2. Note that under M1's prefix rule the visit 1
entry stays a separate name. Test `sep20` (experimental).

**M5. "Odds tilt: its factor" is undefined when nodes differ.** A plan may hold one tilt per node
(`longitudinal-plans.md:433`) or mix a tilt with static nodes. `regimen_kinds` returns `{tilt}` for both, so they
reach the G34 and G37 rows. Script C, G34.survival.in_sample, both supported today at visit 3: tilt (2, 0.5, 2),
and tilt 2 then static 1, 1. An implementation that reads the first node, or the ratio, keeps both as `x2`. The
same gap holds for any plan that mixes kinds, such as a modified policy at one node and a code at the next.
*Fix:* make the descriptor total. A plan whose nodes through visit t share one descriptor takes it; a plan
that mixes them takes the tuple of node descriptors, which matches only the same declared tuple. Anything
unrecognized (learned, tuned or fitted policies) takes a value that matches nothing. Test the two plans above.

## Minors

**m1. `None` against an empty tuple.** Section 4.3 returns the record unchanged when "the row has no
`targets`". G12.nodes4 declares none, so its value is `()`. A truth test on `row.targets` would leave all 12 of
its estimates supported. *Fix:* say `targets is None`, and add the mutation `if not row.targets`.

**m2. Four curve rows are in neither list.** Test 1 says "every curve row must declare targets", and
section 1 excludes working-model and blip rows. Of 79 registered longitudinal rows with a curve family, the
table omits G60.survival, G60.competing, G62.msm and G66.survival (script E). They are rightly out, but the test
fails on them, and Part B's pinned list is not their place because PR B empties it. *Fix:* limit the test to
rows with the `regimens` family.

**m3. Tilts between measured factors lose their label, and the plan does not say so.** `Incremental(1.5)`
reads supported on G34.survival today, through `tilt_ratio` at most 2 (script C). It becomes experimental.
`policies.md:264` tells readers the studies "reach 2 for a two-level treatment". The outcome fits section 2, but
the plan interpolates over visits and not over factors without a reason. *Fix:* state the choice, add
`policies.md` to section 8, and test x1.5.

**m4. `contrast()` has no call site in section 4.5.** `LongitudinalResult.contrast` calls `smooth_contrast`
and `with_derived_bootstrap`, not one of the three listed functions. With checked labels alone, the measured
percentile risks at visits 2 and 4 still combine to `supported` (script F). `linear_functional` also delegates to
`smooth_contrast`, so the new argument must pass through it. *Fix:* name both sites. Give test 4's "`contrast()`
rebuilding a measured difference" its expected label, experimental.

**m5. The `point` reading needs its caller.** Section 4.3 takes `interval`, and section 4.4 names only
`"percentile"`. *Fix:* say that the Wald call passes `"point"` when the estimate's status supplies no interval.
State the one visible effect: on G11.nodes4 the arm 1 risk at visits 2 to 4 reads experimental with a Wald
interval and supported when that interval is withheld, because only the percentile cells scored it. That is
right, since the claim is weaker, but it needs a sentence in the docs and a test.

**m6. The key does not limit a known stochastic policy.** Section 2 says the row's key "limits the policy
inside the class" for `stochastic` and `mtp`. For `mtp` some rows have a policy-map condition. For `stochastic` the
key holds only the kind, so any known density matches. *Fix:* say that nothing limits it, with M3's disclosure.

## Section 3, checked line by line

Read from `performance-tests.csv` and the positive cells of `properties.csv`, and from the study declarations.

| rows | verdict |
| --- | --- |
| G11, G12, G13.*, G24.survival.in_sample, G48.in_sample, G48.cross_fitted | correct as scored; visit 1 of the rule, M1 |
| G27, G37.*, G38.* | correct, G37.bounded and G38.continuous included: every plan and difference has a visit 3 `__continuous` cell |
| G14.survival, G17.survival, G30.survival, G32.survival | correct: visits 1, 3 and 5 scored. G31.survival, G63.held.in_sample: all five scored |
| G44.law_s, G48.hazard, G34.survival.* | correct |
| **G49.*** | **one entry not scored, M4** |
| G61.*, G63.held.mtp, G18.* | names and visits correct; descriptor of natural, B1 |
| G62.three_node, G62.four_node, G63.multinode.in_sample | correct: the rule and the policies are scored from visit 1 |
| G14.competing, G30.competing, G63.held.competing | correct |
| G45.*, G51.* | correct |
| G68 | correct: visits 3 and 5 scored. 3 of 6 primaries and 3 of 12 stacked cells are red, and the row's limits state the shortfalls |
| G24.survival.cross_fitted, G24.competing, G34.competing | correct |
| G15, G16, G31.*, G32.*, G14.three_arm, G14.continuous_time, G14.end_of_study | correct (`LABELS`, `ESTIMAND`) |
| G17.three_arm | correct: arm 1's level was not scored |
| G55.*, G61.cross_fitted, G63.*.cross_fitted | correct; the sample-size risk cell has role `diagnostic` |
| G11.nodes4, G12.nodes4 | correct |
| G29.g3 | correct: relapse is the first cause; cells at relapse visits 2 and 4, death visit 4, relapse difference visit 4 |
| G50.* | correct: all seven scenarios score arm 1 and the difference at visit 2 |
| G65.* | correct: always and the known policy at visit 3, all four fits |

## Rev 1 findings

| finding | state in rev 2 |
| --- | --- |
| B1, B2, M1, M4, M6, m1, m2, m3, m4, m5, m6, m7, m8 | fixed |
| B3 | not complete: B1, M4 and M5 above |
| M2 | fixed in outcome; call sites, m4 above |
| M3 | not complete: M1, M2 and M3 above |
| M5 | fixed; the caller, m5 above |

## Checks with no finding

- **Each pair needs its own evidence.** Sound. The variance of a difference reads the covariance of its two
  levels. `early` against `late` is rule against rule and reads experimental. Reversal is harmless.
- **`row_record` (4.2).** It gives the outcomes of section 5. Script F: inputs with visit 1 experimental
  combine to `experimental`; their `row_record`s to `supported`; with one replayed past its bound, to
  `experimental`. So the percentile restricted mean of G11.nodes4 is kept and a truncated one is not.
- **Ratios.** The `row_record`s of the two unmeasured Wald risks combine to supported, and the ratio's own target
  then decides. The percentile ratio has no target and reads experimental.
- **E-value.** On a curve it reads `ratio()`, as section 4.5 now says.
- **`point` on G15, G50, G65.** G15's arm risk reads experimental whether or not its interval is withheld. G50 and
  G65 license `point` only, so no Wald claim follows from their targets.
- **Withheld rows with a red Wald cell.** `support_for` reads shortfalls by kind, unchanged.
- **Linear remainder and studies.** Still not applicable, and none needed.

## Appendix: the scripts

- **A.** Wrap `LTMLE.fit`, run `draw_and_fit(replicates=1, n=2000, n_jobs=1)` of `canonical_point_survival_policies`,
  `canonical_hazard_mtp`, `canonical_hazard_time_varying`, `canonical_hazard_multinode` and
  `canonical_hazard_time_varying_multinode`; for each `result.config.regimens` print
  `type(node).__name__` and `is_identity_policy(node)`.
- **B.** `draw_from_seed(scenario, n, 1)` and `fit_cleverly` with `simultaneous=True` of `canonical_ltmle_survival`
  (n = 2,000), `canonical_ltmle_competing` (2,000), `canonical_ltmle_repeated` (4,000) and `canonical_sdr_repeated`
  (8,000). "Scored" is the `estimand` column of `performance-tests.csv`. "After the check" is
  `combine_support([band.support, *records])` with an experimental record for each unscored name.
- **C.** `point_survival_curve_properties.draw("rule_t3", 2000, 1)` and `fit_label("rule_t3", ...)` with regimens
  `{"arm0": 0, "arm1": 1, "const": DynamicRegimen("const", (lambda h: np.ones(len(h), int),), rule_kind="known")}`;
  the `survival_folds_1` fit of `canonical_longitudinal_incremental_dropout` (n = 8,000, seed 1) with `Incremental`
  plans x1.5, (2, 0.5, 2) and (2, 1, 1); `separable_effects.fit(sample(16000, 1), "in_sample")` with the study's plans
  and with `Separable(arms={"relapse": 2, "death": 0 or 1}, first="death")`.
- **D.** `canonical_ltmle_survival`, n = 2,000, seed 1, with regimens (1,1), (0,0), (1,0), (0,1), and with its own.
  Output `plugin_std_error` of `risk_regimen[... @ t=2]`.
- **E.** `registered_rows()` with kind `longitudinal` and a family among `survival`, `competing`, `repeated`, against the
  first column of section 3: `79 curve rows; not in section 3: G60.survival, G60.competing, G62.msm, G66.survival`.
- **F.** `combine_support([...], kind="derived")` on records of row G11.nodes4: `[experimental, ok, ok, ok]` gives
  `experimental`, `[ok] * 4` gives `supported`, `[replay_support(ok, "Truncated."), ok, ok, ok]` gives `experimental`,
  `[ok, ok]` gives `supported`.

## Remediation, plan rev 3

| finding | answer | where |
| --- | --- | --- |
| B1 | adopted: `natural` reads the assignment and all-identity pieces; tested on the studies' declarations | section 2, test 2 |
| M1 | adopted: the descriptor reads nodes 1 to t; every banded row's study fit is a control | section 2, tests 2 and 5 |
| M2 | adopted: a plan that assigns one code takes the code, however declared | section 2, test 2 |
| M3 | adopted, second option: (1, 0) reads as its tuple of codes, which no row declares. The `rule` class is stated as a judgement and named in the row's limits | section 2, section 8 |
| M4 | adopted, with the visit 1 death entry left out | sections 2 and 3, test 2 |
| M5 | adopted: total descriptor, tuples for mixed plans, no match for the rest | section 2, test 2 |
| m1 to m6 | adopted | sections 2, 4, 5 and 8 |
