# X221 plan review, rev 3

**Verdict: amend then implement.** The rev 2 fixes are right in direction. Read on the decision nodes and on
the rows still in the study, the descriptors match every studied plan I fitted except one, `stay` on
G62.three_node. The plan does not yet say to read them that way, and one disclosure it relies on does not exist.
All fixes are edits to sections 2 to 5.

Read: `rows/X221/plan.md` at plans commit `85aef6ea796a` (diff from `aa8db3b48d29`); code at cleverly-tmle
`4940e26b`. Counts: **0 blockers, 3 majors, 3 minors, 0 nits.**

Scripts ran from the repository root as `PYTHONPATH=. .venv/bin/python <script>`, one process, each under 30 s.
The appendix gives their substance.

## Majors

**M1. "Reads nodes 1 to t" of the resolved assignment is not the plan the fit follows.** `Plan.values` is what the
result holds, and three of its conventions break the text of section 2:

- **Held designs.** At nodes after the first it holds the *observed* decision (`data.py:4530-4534`), not the plan.
- **Rows that left the study.** They hold code 0 (`data.py:4529`), so "every row" is never true of `always`
  after visit 1.
- **Drawn nodes.** Policy, modified-policy and tilt nodes hold the observed arm (`regimen.py`, `Plan` docstring).
  Compared with the data, every such plan "assigns every row its observed treatment", which is the second line of
  the table, before the tilt, stochastic and mtp lines.

Script A computes the descriptor on the studies' own fits. "Corrected" reads nodes 1 to min(t, `n_decisions`) on
rows uncensored and event-free before each node. "As written" reads all rows at nodes 1 to t. In both columns the
kind of a drawn node comes from the declaration.

```
G11                always           corrected [1, 1]                 as written [1, 'rule']
G63.held.in_sample never            corrected [0, 0, 0, 0, 0]        as written [0, 'rule', 'rule', 'rule', 'rule']
G31.three_arm      arm0             corrected [0, 0, 0]              as written [0, 'rule', 'rule']
G18.stochastic     natural course   corrected ['natural'] * 5        as written ['natural', ('natural','rule'), ...]
G65.iterative.in_sample policy      corrected ['stochastic'] * 3     as written ['stochastic', ('stochastic','rule'), ...]
```

As written, the measured targets of the held rows mostly lose support. The section 5 controls would catch
this, but the rule should be right before the code is.
*Fix:* state in section 2 that the descriptor reads decision nodes 1 to min(t, `data.n_decisions`), and only the rows
that `DynamicRegimen.assignment` calls reachable (`uncensored_through(k-1) & event_free_through(k-1)`). Take the
kind of a drawn node from the plan (`is_policy_node`, `is_mtp_node`, `is_tilt_node`). Test "assigns the observed
treatment" only at an mtp node, on `policy_targets` or `mtp_assignments`, never on `values`. Add the mutations
"read all rows" and "read the held nodes".

**M2. `stay` on G62.three_node has two readings, and one loses measured support and a gated band.** `stay` draws at
node 1, then keeps the previous arm. All three nodes are declared `Stochastic`, but the densities at nodes 2 and 3
are one-hot, so `resolve_plans` collapses them to rules (`point_mass_nodes == (2, 3)`). By declaration the plan is
"same kind at every node", `stochastic`. By assignment, which section 4.4 requires, it is a mix. Script A:

```
G62.three_node  stay  ['stochastic', ('stochastic','rule'), ('stochastic','rule','rule')]  point_mass_nodes (2, 3)
```

Section 3 says only "study plans", and section 2 names no studied tuple. The study scored all six names, and all
passed (`performance-tests.csv`, scenario `base`: the `stay` risk and `stay vs never` at visits 1, 2 and 3). The row
cites `base_stay`, and it licenses `band`. If the row declares `0`, `1`, `rule` and `stochastic`, script B gives:

```
band now supported
lost ['risk_regimen[stay @ t=2]', 'risk_regimen[stay @ t=3]', 'ate_regimen[stay vs never @ t=2]', 'ate_regimen[stay vs never @ t=3]']
combine after: experimental
```

The tuple also changes with the visit, so one `MeasuredTarget` with `visits=(1, 3)` cannot declare it. The
interpolation rule, which needs "the same regimens", cannot bracket it.
*Fix:* say that kinds are read after point-mass collapse. Give G62.three_node its own line: levels of 0, 1, rule and
stochastic, each against 0, visits 1 to 3; (stochastic, rule) at visit 2 and (stochastic, rule, rule) at visit 3,
level and against 0. State that a tuple target is declared one visit at a time and is never interpolated. Name
`stay` in test 2, and G62.three_node beside G11, G13.in_sample and G27 as a named band.
The same line settles the other overlap in the table: a plan of `Shift(0)` then `Shift(1)` is both "same kind" (mtp)
and "a mix". No Part A row reaches it, because the rows with an mtp kind are G18.*, G61.* and G63.held.mtp,
which have one decision. Part B may. Let node descriptors decide, not kinds: equal ones collapse, others form a tuple.

**M3. "The row's limits name the plan that was studied" is not true, and no step makes it true.** Section 2 rests
the class judgement for `rule`, `stochastic` and `mtp` on this disclosure (rev 2's M3). Script C prints `limits`:

```
G11 ()   G12 ()   G13.in_sample ()   G18.stochastic ()   G18.policy ()   G24.survival.in_sample ()   G27 ()   G31.three_arm ()
```

G37.in_sample and G38.in_sample have limits that name no rule. So a user's own rule on G11 reads `supported` with
nothing to say that one rule was scored. Section 4.6 declares only section 3, and section 8 promises only the user guide.
*Fix:* add to section 4.6: each row that declares `rule`, `stochastic` or `mtp` gets a limit naming the studied
plan (for G11: "treat at node 1, then continue if L2 is positive"). Test 1 fails when such a row's limits are empty.
List the limit text among the changed outputs.

## Minors

**m1. Test 2 contradicts the prefix rule for tilts.** It expects G34.survival with "tilts (2, 0.5, 2) and a tilt
followed by codes (all experimental)". At visit 1 both read `x2`, which that row measured at visits 1 to 3. Script B:

```
G34.survival.in_sample  (2, 0.5, 2)  ['x2', ('x2','x0.5'), ('x2','x0.5','x2')]
risk at t=1 equal to that of x2: True
```

A correct implementation fails this test. *Fix:* "experimental from visit 2 when the first tilt is a scored factor",
as the plan already says for (1, 0). x1.5 stays experimental at every visit.

**m2. "The factor of the tilt" is undefined for a mapping.** `Incremental({1: 4, 0: 2})` is the same tilt as
`Incremental(2)`: the class docstring calls the family scale free, and `{0: 2, 1: 2}` is the natural course.
*Fix:* on two levels the factor is `tilt_factors(k)[1] / tilt_factors(k)[0]`, compared with a rounding tolerance.
With more levels, use the factors divided by the first. Test one mapping.

**m3. Reading the fitted rows must not carry over to simulated rules in Part B.** The parametric g-formula evaluates a
rule on simulated histories (`regimen_kinds`, `simulated_rules`), so a rule that is constant on the observed rows
need not be the static plan there. No Part A row is affected: of the g-formula rows, only G66.survival has a curve,
and it has no `regimens` family. *Fix:* one sentence in section 1, Part B: under `simulated_rules` a plan with a
rule node stays `rule`.

## Answers to the four questions

1. **Total, unambiguous, computable?** Total, because of the last line. Not unambiguous: M1, M2, m2. Computable:
   yes, from `config.separable`, `data` and `repeats[0].replay_recipe.plans`.
   - *After save and load:* script B reads the same descriptors from a loaded G62.three_node fit,
     `[1, 0, 'rule', 'stochastic', ('stochastic', 'rule', 'rule')]`, and `['mtp', 'natural']` from G63.held.mtp.
   - *Repeated fits:* script D, two draws, gives the same descriptors and `draws share assignment: True`.
   - *Truncation replay:* it returns a `_BoundReplay` with the fields `estimates`, `fits`, `msm_fits` and
     `contributors`, not a result. It copies the fitted label (`estimator.py:14503`), so nothing is recomputed. No finding.
   - *G62, G63, G65:* right under the corrected reading, except `stay`.
2. **Section 3 lines.** Under the corrected reading these match their studied plans: G11, G13.in_sample, G27,
   G38.in_sample (rule reads `1` at visit 1), G62.four_node, G63.multinode.in_sample, G63.held.in_sample, G63.held.mtp,
   G18.stochastic, G18.policy, G34.survival.*, G61.levels, G61.vector, G65.iterative.in_sample and G31.three_arm. The
   one loss is M2. G49's new line agrees with `performance-tests.csv`, which holds `sep10 vs a0, death` at visits 2 and 3
   only. No G49 row licenses `band`, so the unscored entry costs no band. I did not refit the other rows.
3. **A rule constant in the sample.** Sound. The fit reads only the assigned codes. Script B, G11's law, a constant rule
   against `always`: the risks are equal at visits 1 and 2. If the rule differs on histories of probability p that the
   sample missed, the two targets differ by at most p, and the sample misses them with probability (1 - p)^n. The
   product is at most about 1/(en) = 0.00018 at n = 2,000, against a standard error of 0.018. No finding for
   Part A; see m3 for Part B.
4. **Contradictions.** M1 (nodes 1 to t against held designs), M2 (assignment against declared kind), M3 (limits)
   and m1 (test 2 against the prefix rule).

## Appendix: the scripts

- **A.** For each plan of `result.repeats[0].replay_recipe.plans`, at each node: a drawn node gives `natural`
  (`is_identity_policy`, all-identity pieces, or factor 1), its factor ratio, `mtp` or `stochastic`; any other node
  gives its one code, or `rule` when `np.unique(values[rows, k-1])` has more than one. Equal nodes collapse;
  codes and rules together give `rule`; otherwise a tuple. Fits: `draw_from_seed(scenario, n, 1)` and the fit
  function of `canonical_ltmle_survival`, `canonical_ltmle_competing` (n = 2,000), `canonical_ltmle_repeated`
  (4,000), `canonical_sdr_repeated` (8,000), `canonical_hazard_multinode`, `canonical_hazard_time_varying`,
  `canonical_hazard_time_varying_multinode`, `canonical_hazard_mtp`, `canonical_point_survival_policies`,
  `canonical_longitudinal_incremental_dropout` (3,000 each), `_option_trim_hazard_law` (2,000), and
  `point_survival_curve_properties.fit_label("rule_t3", ...)` (2,000).
- **B.** `canonical_hazard_multinode.fit("base", frame, simultaneous=True)`, n = 3,000: `combine_support` over the
  estimates' records, with the four `stay` names set to experimental; then `loads(dumps(result))`. The
  `survival_folds_1` fit with plans (1, 1, 1), (2, 0.5, 2) and (2, 2, 2). `canonical_ltmle_survival` with an added
  `DynamicRegimen("const", (lambda h: np.ones(len(h), int),) * 2, rule_kind="known")`.
- **C.** `registered_rows()`: `r.limits`; `r.kinds` for rows that hold `band`; and the curve rows without the
  `regimens` family, which prints `['G60.survival', 'G60.competing', 'G62.msm', 'G66.survival']` of 79, as section 4.1 says.
- **D.** G11's law, n = 1,000, `LTMLE(..., n_folds=2, repeats=2)`: the descriptors of each draw, and
  `np.array_equal` of the two draws' `values`.

## Remediation, plan rev 4

| finding | answer | where |
| --- | --- | --- |
| M1 | adopted: decision nodes only, rows still in the study only, kind of a drawn node from the plan; both mutations added | section 2, test 5 |
| M2 | adopted: nodes are described after point-mass collapse and then combined; `stay` has its own declaration, one visit at a time | sections 2 and 3, test 2 |
| M3 | adopted: a limit names the studied plan on each such row, and test 1 gates it | sections 2 and 4.6, test 1 |
| m1, m2, m3 | adopted | test 2; section 2; section 1 |
