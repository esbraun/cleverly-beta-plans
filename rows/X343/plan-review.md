# X343 plan review 1

**Verdict: replan.** The defect is real and `s` works. The count `e` does not: it hides good intervals on ordinary confounded fits, and it shows bad ones once a dose group has more than about 30 rows. Sections 2.2, 2.3 and 5.1 change with it.

Read: plan rev 1 at plans main `e8e34f98`; code at cleverly-tmle `018cb821`. Findings: 2 blockers, 4 majors, 8 minors, no nit.

"Kept" and "withheld" are intervals that main shows and that the plan's rule then keeps or withholds. The rule was run as `final()` of the row's own `probes/sim.py`, which results.md section 6 names as the plan's form. Every fit is `LTMLE(msm=)` with two nodes, regimens never and always, model 1, d, v under the identity link, in sample unless noted. A coverage has its Monte Carlo error (MCE) beside it. My scripts were scratch and are deleted; each law is given in full.

## Verified claims

| claim | verdict |
| --- | --- |
| `unestimable_shares` has two readers that compare it with the cut (`leverage:867`, `effect_curves.py:621`) | true. Every other status path reads `deciding_df` |
| line references to `leverage`, `influence`, `msm`, `blip`, `hazard`, `_structural_leverage`, `structural`, `sequential`, `_memory` | right |
| `scored_nodes` gives the rows and the weight for `LTMLE`, `SDR` and `IPSI`, earlier nodes and censoring included | true: `cell_outcomes` (`msm.py:1241`) reads the same fields |
| the same for the hazard fit | **false**, finding 3 |
| units: `J` is a mean over rows, weights have mean 1, the variance is `n^-2` times a sum | consistent. The scale of `a` and of the outcome cancels in `e` and `s` |
| several cells read by one row: loadings add before squaring | right for `e`. For `s` the residual is taken as equal across cells, which is an approximation |
| all outcomes equal: pooled residual variance 0, so the guard skips `e` | harmless: `constant_cells` withholds that fit already |
| linear-remainder verdict: not affected | agree: no reduced regression is fitted |
| nuisance standard | no finding: no learner is shipped or read |
| sources | no finding: no paper is cited for a claim |
| control passes with .96 at a true .940 | right: .964 |
| coverage gate passes with .98 at a true .950 | **wrong**: .964. The gate needs 9,461 of 10,000 |

## Blockers

### 1. `e` withholds many good intervals on dense confounded fits

`e` multiplies the count of equal rows by the share of `v` on events, and `v` holds the squared inverse weight. With ordinary confounding and an uncommon outcome the events sit in rows of low weight, and `e` falls below 1/2 although dozens of rows and events decide the estimate. No probe has confounding: all assign treatment at .5.

Law: X normal; L = .5X + noise; logit P(A1) = bX; logit P(A2) = bL + b(A1 - .5); risk p·exp(.5L), with no effect of treatment; binary modifier v with prevalence .5. Logistic treatment models, default bounds.

| b, risk, n | coefficient | shown today | withheld by the rule | median rows that decide |
| --- | --- | --- | --- | --- |
| 1, 2%, 4,000 | d | 2,000: .941 | 365 (18%): .937, MCE .013 | 55 |
| the same | v | 2,000: .958 | 364 (18%): .975, MCE .008 | 55 |
| the same, five folds | d | 300: .953 | 60 (20%): .967 | 54 |
| 1, 5%, 1,000 | d | 395: .924 | 74 (19%): .919 | 31 |
| 1, 2%, 1,000 | d | 292: .925 | 129 (44%): .915 | 26 |
| 1, 1%, 1,000 | d | 257: .973 | 185 (72%): .989 | 23 |
| 1.5, 2%, 4,000 | d | 200: .940 | 128 (64%): .930 | 22 |
| 1.5, 5%, 1,000 | v | 190: .937 | 104 (55%): .962 | 13 |
| .5, 5%, 1,000 | d | 300: .923 | 0 | 132 |

The withheld intervals cover as well as the kept ones, so `e` separates nothing here. "Changes for a user" does not mention this cost: it names thin groups and averages only. Section 2.5 calls the heavy-row effect a selection effect of a 12-row group.

**Fix.** Take the inverse weight out of the loading that `e` reads: use `h φ'g` over the followers, without `H`. On all these laws that count withholds 0 fits, and on the dose law with 24 rows it withholds the same 65 of 300 as the plan's. Then add confounded laws at risks of 1% to 5% to the probes, with a declared limit on the good intervals lost, and to the study as a gated cell.

### 2. `e` misses a dose group without an event, and the study's own cells fail on it

The rows of low dose have loadings that are small but not 0, and they have events. With k high doses among n rows and risk p elsewhere, a fit with no event at a high dose has `e` near k²p/n. That passes 1/2 at about k = 32 for n = 600 and p = .3. `s` does not help, because no dose row is silent. So the miss grows with the size of the group. The plan lists it as "few high doses with common events", at a cost of .89.

Laws: doses uniform on 0 to .02 and k doses on .9 to 1, assigned in equal numbers, treatment probabilities declared.

| law | shown today | withheld | kept | no event at a high dose, and kept |
| --- | --- | --- | --- | --- |
| `ltmle_dose` of section 5.1: k = 40, n = 600, risk .3 to .1 | 1,500: .888 | 122 | 1,378: .966 | 29 of 151, covering .000 |
| k = 60, n = 600, risk .3 to .05 | 1,500: .897 | 0 | 1,500: .897, MCE .008 | 209 of 209, covering .373 |
| k = 80, n = 600, risk .3 to .03 | 400: .958 | 0 | 400: .958 | 57 of 57, covering .772 |
| `survival_dose`: k = 40, n = 1,000, node risk .25 to .05 as in `surv.py`, treatment model fitted | 1,200: .892 | 0 | 1,200: .892, MCE .009 | see finding 4 |

Consequences for the study, before any run:

- **`ltmle_dose` cannot pass its decision gate.** That gate needs every fit without an event to be withheld. In 4,000 draws of the weights alone, `e` is .459 at the median and at least .5 in 20% of the fits without an event. `sdr_dose` uses the same law.
- **`survival_dose` cannot pass its coverage gate.** Kept coverage is .892 against a limit of .94. By section 2a (4) that ends the row.

**Fix.** Count events among the rows that decide, not over all rows. One trial, not a finished rule: at each node take the largest loadings (without `H`) that hold 90% of `v`, and call the node silent when they hold under half an event. Withhold when silent nodes hold more than 10% of the pooled outcome variance.

| law | trial withholds | trial keeps |
| --- | --- | --- |
| k = 24, n = 600 | 91 of 91 without an event, no other | 309: .994 |
| k = 40, n = 600 | 39 of 39, no other | 361: .983 |
| k = 60, n = 600 | 58 of 58, no other | 342: .971 |
| `survival_dose` | 262: .748 | 438: .989 |
| finding 1, b = 1, 2%, 4,000 | 0 | 400: .963 and .953 |

It was not tried on averages, thin groups, `SDR`, `IPSI`, blips or point fits. The next revision must do that, and must rerun X327's laws if the shared helper changes.

## Majors

### 3. For a hazard fit, `scored_nodes` does not hold the clever covariate

Section 2.2 and code row 7 take `H` from `scored_nodes`, "for the hazard fit too". On a hazard fit that field is `hazard_clever`, which is only q/(g·G) (`sequential.py:1275`, `hazard.py:5010-5023`). The solved covariate is `P(k) - A(k)` of `_walk_design` (`hazard.py:4189`): it also holds the survival ratio from the node to the horizon, and with competing risks the residuals of every other cause. One fit with four nodes at hazard .25 gives solved covariate over plan covariate of .43, .58, .80 and 1.00 at nodes 1 to 4, so `v` at node 1 is 5 times too large against node 4. `steps` is empty on a hazard cell, so the residuals for the pooled variance are not there either.

The probe hides this. `hazone` in `oth.py` reads `walk_piece`, the right covariate, and never computes `s` (`surv.py` sets it to 0). So no hazard number supports the specified form.

**Fix.** Build the hazard entries from `walk_piece`'s design and residuals. Say what the entries of one cause's coefficient are when another cause's residual enters with its own covariate. Add a test that `η r` summed over the entries equals the outcome part of the shipped curve, for each estimator, with two causes and three nodes. Measure `s` on hazard fits.

### 4. One node's events excuse a silent node

`e` sums counts over nodes, and each count is free of the node's share of the variance. Events at an early node therefore hide a later node that carries much of the variance and has none.

| law: 1,000 rows, k doses, node risks at the high dose, .15 elsewhere | kept by the rule | of these, no event at node 2 among the high doses |
| --- | --- | --- |
| k = 40, .10 and .10 | 899: .929 | 126: .651, MCE .042 |
| k = 24, .15 and .10 | 895: .920 | 290: .759, MCE .025 |

The rule withholds 1 and 5 fits of 900 here. The same sum runs over the horizons of a repeated outcome. The miss is not in 2a (3); its (b) is a different case.

**Fix.** Decide each node, and weigh it by its share of the pooled variance, as in the trial of finding 2. Add this law as a test and as a study cell.

### 5. `blip_group` cannot show the defect

The cell has a yes/no outcome. `constant_cells` already finds separated sets for two values, with a continuous feature too (`leverage:1800`, the second case). In 400 fits a cell on the plan's design (risk .05 to .50 in the group by treatment, .3 to .5 elsewhere), main showed 0 of 157 constant fits with 40 thin rows and 0 of 206 with 24. Its shown coverage was .971 (243) and .933 (194). So at the declared 40 rows the control is not below .95 and would read red. The plan's probe says the same: "binary: 123: 1.000, withheld 0".

**Fix.** Use a cost with an effect in the group, which the probe covers at .895 today, and size it from a pilot of main.

### 6. A defect that X345 hands to this row is dropped

X345 (sections 1 and 8) gives this row the parametric g-formula when only one regimen's followers are constant: "X343 gets this case". The plan marks the g-formula "no working model; untouched". After both rows merge, nobody owns it.

**Fix.** Run the case once. Then take it in, or list it as out of scope with a named owner, and correct X345's text.

## Minors

7. **The guard sits at 1%.** By section 2.2 a missing share up to 10% keeps its interval, but `e` withholds when the whole outcome part is as small as 1% of the variance. Read `e` only when that part is above 10%.
8. **Label and count share one predicate.** If `DecidingDesign.sparse` also covers `s` between .01 and .10, then `sparse_rows_note` writes "About 400 rows decide it (floor 40)" and `effect_curves.py:656` gives `SPARSE_ROWS_REASON`. Keep a separate predicate, and name its other readers: `estimators/base.py:2399` and `_summary/_estimates.py:207`.
9. **The variance form under replicate weights is not specified.** `correct` receives `replicates`, and the reported variance is then `replicate_covariance` of the curve, not one over clusters. With clusters it needs the centring mass. A jackknife or replicate refit has its variance only later, so say that the form of the corrected curve stands in.
10. **`msm_coefficients` does not receive the treatment** (`influence:6495`), which the design at the received arm needs. Add the callers at `targets/base.py:651` and `:665` to the code table.
11. **Studies left out of 5.2:** `score_assessment` and `score_assessment_compositions`. The row changes calibration coefficients, so both need a judgement and the census.
12. **The decision gate needs a definition for each cell.** In `projection_group` the rule withholds when either arm is constant (175 of 175 in 600 fits), while the 24 thin rows together often vary. If "deciding rows" means all of them, the gate is red. The definition can be stated without the rule: the thin rows of each arm for a projection, of each node for a survival fit.
13. **Pass probabilities.** At a true .950 a cell passes with .964, so ten such cells pass together with .69. The pilot rule returns a cell with a true .950 in 7% of pilots, and a control with a true .935 in 17%. Recompute after the new pilot. `survival_dose` can also miss the floor of 5% constant fits: 60 entries at risk .05 have no event with probability .046.
14. **The order against X345 is incomplete.** X345 also waits for X337, and it edits `calibration` in `effect_curves.py`, beside code row 10. Name that meeting point.

## Checks with no finding

- **Point fits with 24 rows and equal assignment** (600 fits each): `point_group` keeps 554 at .982 and withholds 46 at .000. `point_dose` keeps 561 at .970 and withholds 39 at .000. `projection_group` keeps 425 at .958 and withholds 175 at .863. Today they cover .907, .907 and .930, so these three controls have power.
- **Silent rows (`s`)** withheld few dense fits: at most 6 of 294 at a risk of 2% and n = 1,000. At a risk of .5% to 1% it withheld more, up to 50 of 151, and those covered 1.000. The next revision should name that cost.
- **X338 and X340:** the stated order holds. They meet this row only in the callers.
- **Plots and assessment:** the answers follow from the existing status.
- **Open questions:** covering point fits is right. Keeping X327's cuts is right for `s`; for `e` see findings 1 and 2.

## Section 2a

1. *Can it work?* Answered for thin groups and small dose groups only. 2. *Routes:* the g-formula (finding 6) and the hazard form (3) are missing. 3. *Inputs:* confounded treatment, larger dose groups and a silent later node are missing (1, 2, 4). 4. *What ends the row?* Good criteria. Finding 2 meets the first one.

## Remediation, plan rev 2

| finding | answer |
| --- | --- |
| 1, 2, 4 | Accepted. The count `e` is gone. In its place: at each node, and on each side of the loading, the rows with the largest loadings that hold .9 of the squares are silent when their outcomes are one value. The loading leaves out the inverse weight and the survey weight. Silent rows then weigh by their share of the variance, node by node (section 2.2). On the laws of finding 1 it withholds 0 at 2% and 5%, bar 1 of 196, and 7% at 1% and 1,000 rows; on findings 2 and 4 it withholds every fit whose thin rows have one value at a node (results, 1, 3, 6, 7). The study gains `confounded` with a loss gate, `ltmle_large_dose` and `survival_late` |
| 3 | Accepted. The hazard record comes from the solved design of `walk_piece`, one block for each node and cause. The test on the sum of $\eta r$ covers every route, with three nodes and two causes. The share is measured on hazard fits (results, 3) |
| 5 | Accepted. `blip_group` is a cost with an effect and 20 thin rows: .923 today, .964 kept in the probe |
| 6 | Accepted. The g-formula case was run (results, 8). It needs no rule; both plans say so |
| 7 | Gone with `e`. The share itself is compared with the whole variance |
| 8 | Accepted: a predicate `silent_label` of its own, with its three readers (code row 5) |
| 9 | Accepted: section 2.2, "Clusters and replicate weights", and a test for each design |
| 10 | Accepted: code row 9 |
| 11 | Accepted: section 5.2 |
| 12 | Accepted: the deciding rows are defined for each cell without the rule (5.1), and checked on eight laws (results, 7) |
| 13 | Accepted: pass probabilities, the pilot rule and the floor of 5% are computed again (5.1) |
| 14 | Accepted: section 8 |
| cost of `s` at a risk of .5% to 1% | Named in section 1, "Changes for a user" |
