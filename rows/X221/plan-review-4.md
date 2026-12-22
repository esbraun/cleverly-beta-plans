# X221 plan review, rev 4

**Verdict: implement.** All six remediations of review 3 are right and complete, and none broke a section it touched.

Read: `rows/X221/plan.md` at plans commit `6163310359a0`, as the diff from `85aef6ea796a`; code at cleverly-tmle
`4940e26b`. Counts: **0 blockers, 0 majors, 0 minors, 0 nits.** Unchanged text was not reviewed again.

Scripts ran from the cleverly-tmle root as `PYTHONPATH=. .venv/bin/python <script>`, one process, each under 30 s.

## The fixes

| finding of review 3 | judgement | evidence |
| --- | --- | --- |
| M1, rows and nodes read | right and complete | Script A: every held, censored and drawn plan reads as section 3 declares. The row mask is the `reachable` mask of `_resolve_plan` (`regimen.py`), and `n_decisions` is 1 on a held design |
| M2, `stay` | right and complete | Script A gives the two tuples that section 3 declares. Script B: all six `stay` primaries passed, so visit 1 (read as `stochastic`), visit 2 and visit 3 are all measured |
| M3, limits | right and complete | Script B: `limits` is empty on every row that 4.6 lists. 4.6 now adds the text, and test 1 fails when no limit names the plan |
| m1, tilts in test 2 | right | Script C: (2, 0.5, 2) and (2, code 1, code 1) read `x2` at visit 1, with a risk equal to that of x2, and an undeclared tuple from visit 2 |
| m2, mapping factors | right | Script C: `{1: 4, 0: 2}` reads `x2`, with risks equal to those of x2 at all three visits; `{0: 2, 1: 2}` reads `natural` |
| m3, `simulated_rules` | right | It agrees with `regimen_kinds(..., simulated_rules=True)` (`_support.py:2543`), which reads such a plan as `rule` |

## Descriptors against section 3

Script A applies the rev 4 node and combination rules to the plans that each study's own fit resolves (n = 2,000,
seed 1). Each list runs over visits 1 to T. `point_mass` is `Plan.point_mass_nodes`, shown where it is not empty.

```
== G11  n=2000 n_times=2 n_decisions=2
   never                    [0, 0]
   always                   [1, 1]
   treat then continue if l2 positive [1, 'rule']
== G18.stochastic  n=2000 n_times=5 n_decisions=1
   natural course           ['natural', 'natural', 'natural', 'natural', 'natural']
   baseline policy          ['stochastic', 'stochastic', 'stochastic', 'stochastic', 'stochastic']
== G18.policy  n=2000 n_times=5 n_decisions=1
   natural course           ['natural', 'natural', 'natural', 'natural', 'natural']
   baseline minus one       ['mtp', 'mtp', 'mtp', 'mtp', 'mtp']
== G31.three_arm  n=2000 n_times=3 n_decisions=1
   arm0                     [0, 0, 0]
   rule                     ['rule', 'rule', 'rule']
   policy                   ['stochastic', 'stochastic', 'stochastic']
== G34.survival.in_sample  n=2000 n_times=3 n_decisions=3
   odds x0.5                ['x0.5', 'x0.5', 'x0.5']
   natural course           ['natural', 'natural', 'natural']
   odds x2                  ['x2', 'x2', 'x2']
['ltmle_time_varying', 'ltmle_time_varying_crossfit', 'hazard_held_baseline']
== G48 ltmle_time_varying  n=2000 n_times=2 n_decisions=2
   never                    [0, 0]
   always                   [1, 1]
   continue_if_l2           [1, 'rule']
== G48 ltmle_time_varying_crossfit  n=2000 n_times=2 n_decisions=2
   never                    [0, 0]
   always                   [1, 1]
   continue_if_l2           [1, 'rule']
== G48 hazard_held_baseline  n=2000 n_times=3 n_decisions=1
   a0                       [0, 0, 0]
   a1                       [1, 1, 1]
   a2                       [2, 2, 2]
== G61.levels  n=2000 n_times=5 n_decisions=1
   shift                    ['mtp', 'mtp', 'mtp', 'mtp', 'mtp']
   natural                  ['natural', 'natural', 'natural', 'natural', 'natural']
== G62.three_node  n=2000 n_times=3 n_decisions=3
   always                   [1, 1, 1]
   never                    [0, 0, 0]
   rule                     ['rule', 'rule', 'rule']
   policy                   ['stochastic', 'stochastic', 'stochastic']
   stay                     ['stochastic', ('stochastic', 'rule'), ('stochastic', 'rule', 'rule')] point_mass (2, 3)
== G62.four_node  n=2000 n_times=4 n_decisions=4
   always                   [1, 1, 1, 1]
   never                    [0, 0, 0, 0]
   policy                   ['stochastic', 'stochastic', 'stochastic', 'stochastic']
['one_cause', 'competing', 'three_arm']
== G63.held one_cause  n=2000 n_times=5 n_decisions=1
   always                   [1, 1, 1, 1, 1]
   never                    [0, 0, 0, 0, 0]
== G63.held competing  n=2000 n_times=4 n_decisions=1
   always                   [1, 1, 1, 1]
   never                    [0, 0, 0, 0]
== G63.held three_arm  n=2000 n_times=5 n_decisions=1
   up                       ['mtp', 'mtp', 'mtp', 'mtp', 'mtp']
   natural                  ['natural', 'natural', 'natural', 'natural', 'natural']
['multinode']
== G63.multinode.in_sample  n=2000 n_times=3 n_decisions=3
   always                   [1, 1, 1]
   never                    [0, 0, 0]
   rule                     ['rule', 'rule', 'rule']
   policy                   ['stochastic', 'stochastic', 'stochastic']
== G65 iterative_in_sample_right_trim95  n=2000 n_times=3 n_decisions=1
   always                   [1, 1, 1]
   policy                   ['stochastic', 'stochastic', 'stochastic']
   never                    [0, 0, 0]
== G65 one_step_stacked_right_trim95  n=2000 n_times=3 n_decisions=1
   always                   [1, 1, 1]
   policy                   ['stochastic', 'stochastic', 'stochastic']
   never                    [0, 0, 0]
== G49 in_sample causes ?
  config.separable [('sep10', 1, (0, 1), {'relapse': 1, 'death': 0}), ('sep01', 1, (1, 0), {'relapse': 0, 'death': 1})]
   a0 [0, 0, 0]
   a1 [1, 1, 1]
```

| row | against section 3 |
| --- | --- |
| G11, G48.in_sample | same: 0, 1 and rule; the rule reads `1` at visit 1, as declared |
| G18.stochastic, G18.policy | same: natural with stochastic, and natural with mtp |
| G31.three_arm | same: rule, stochastic, and 0 as the reference |
| G34.survival | same: natural, x0.5, x2 |
| G49 | same: 0, 1, and the two separable arms. `levels` is (death, relapse), so `sep10` is separable(relapse 1, death 0) |
| G61.levels | same: natural and mtp |
| G62.three_node | same: 0, 1, rule, stochastic, (stochastic, rule) at visit 2, (stochastic, rule, rule) at visit 3 |
| G62.four_node | same: "study plans" are 0, 1 and stochastic; no tuple occurs |
| G63.held.in_sample, .competing, .mtp | same: 0 and 1; 0 and 1; natural and mtp |
| G63.multinode.in_sample | same: "study plans" are 0, 1, rule and stochastic; no tuple occurs |
| G65 (in sample and cross-fitted) | same: 1 and stochastic. The study also fits 0, which section 3 does not declare |

**No descriptor differs from section 3.** G63.held.cross_fitted uses the one-cause law and regimens of
G63.held.in_sample, so it was not run apart.

## Checked, no finding

- **Other plans that test 2 names.** Script B, G11: (1, 0) reads `[1, (1, 0)]` and (0, 1) reads `[0, (0, 1)]`.
  G31.three_arm: arm 1 as a code, a constant rule and a one-hot density each read `[1, 1, 1]`, which that row does
  not declare. All agree with test 2.
- **Overlap in the node table.** A learned or tuned node could also meet an earlier line of the table. No label
  depends on it in Part A. A learned plan has the `learned` family, which only end-of-study rows hold (`G47`,
  `G47.three_node`), and a tuned cap or fitted policy is an option of the support key (`_support.py:554-562`). Such
  fits are experimental before the target check.
- **The list in 4.6.** G13.cross_fitted also has empty limits and also declares `rule`. The list does not name it,
  but the rule "each row that declares" and test 1 cover it.
- **Joint band of G62.three_node.** With `stay` declared at each visit, all 27 primaries of `base` are declared
  and passed (script B), so no member loses the label that its band reads. I inferred this and did not run the band fit.

## Appendix: the scripts

**A.** `cleverly.longitudinal.estimator.resolve_plans` is replaced by a wrapper that keeps the plans and the prepared
data and stops the fit; G49 is a full fit, read from `config.separable` and `repeats[0].replay_recipe.plans`. The
descriptor at visit t is `comb([node(plan, data, k) for k in 1..min(t, data.n_decisions)])`:

```python
def pieces_id(p):
    ps=getattr(p,"pieces",None)
    return bool(ps) and all(getattr(q,"shift",0)==0 and getattr(q,"scale",1)==1 and getattr(q,"value",None) is None for q in ps)
def node(plan,data,k):
    rows=data.uncensored_through(k-1)&data.event_free_through(k-1)
    if getattr(plan.regimen,"learned",False): return "NOMATCH"
    if plan.is_tilt_node(k):
        f=plan.tilt_factors(k)/plan.tilt_factors(k)[0]
        if np.allclose(f,1): return "natural"
        return f"x{f[1]:.6g}" if len(f)==2 else tuple(np.round(f,9))
    if plan.is_mtp_node(k):
        r=plan.regimen; pol=r.plan[k-1] if hasattr(r,"plan") else None
        if is_identity_policy(pol) or pieces_id(pol): return "natural"
        obs=data.node_codes(k)
        if plan.policy_targets and plan.policy_targets[k-1] is not None:
            return "mtp"
        br=plan.mtp_assignments[k-1]
        o=np.nan_to_num(obs).astype(int)
        if all((c[np.arange(data.n),o]==o)[rows].all() for _,c in br): return "natural"
        return "mtp"
    if plan.is_policy_node(k): return "stochastic"
    v=np.unique(plan.values[rows,k-1])
    return int(v[0]) if len(v)==1 else "rule"
def comb(ns):
    if len(set(ns))==1: return ns[0]
    if all(isinstance(n,int) or n=="rule" for n in ns): return "rule" if "rule" in ns else tuple(ns)
    return tuple(ns)
```

Fits: `fit_cleverly` of `canonical_ltmle_survival`; `fit` of `canonical_point_survival_policies`,
`canonical_longitudinal_incremental_dropout`, `eliminated_competing_events`, `canonical_hazard_mtp`,
`canonical_hazard_multinode`, `canonical_hazard_time_varying`, `canonical_hazard_time_varying_multinode`,
`_option_trim_hazard_law` and `separable_effects`; `fit_label("rule_t3", ...)` of `point_survival_curve_properties`.

**B.** The same wrapper with plans added to the study's own. Then the `passed` column of
`performance-tests.csv`, and `len(r.limits)` over `registered_rows()`. Output:

```
G11          p10     [1, (1, 0)]
G11          p01     [0, (0, 1)]
G31          c1      [1, 1, 1]
G31          const   [1, 1, 1]
G31          onehot  [1, 1, 1]  point_mass (1,)
hazard_multinode, stay: risk and difference against never, t = 1, 2, 3: passed True, 1 each (6 of 6)
hazard_multinode: base 27 of 27, four 20 of 20; hazard_time_varying_multinode: 21 of 21
limits, 0 entries: G11 G12 G13.in_sample G13.cross_fitted G18.stochastic G18.policy G24.survival.in_sample G27 G31.three_arm
```

**C.** `canonical_longitudinal_incremental_dropout.fit(frame, "survival_folds_1")`, n = 2,000, seed 1, one plan added
at a time; the last column is its risk minus that of x2 at visits 1, 2 and 3:

```
x1.5             ['x1.5', 'x1.5', 'x1.5']                    3.90e-03   6.05e-03   3.89e-04
2, 0.5, 2        ['x2', ('x2', 'x0.5'), ('x2', 'x0.5', 'x2')] 0.00e+00   1.57e-02  -2.26e-04
2, code 1, 1     ['x2', ('x2', 1), ('x2', 1, 1)]             0.00e+00  -1.34e-02   8.30e-03
{1: 4, 0: 2}     ['x2', 'x2', 'x2']                          0.00e+00   0.00e+00   0.00e+00
{0: 2, 1: 2}     ['natural', 'natural', 'natural']           9.09e-03   1.43e-02   2.20e-03
```
