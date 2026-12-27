# X343 plan review 2 (repeat, on rev 2)

**Verdict: replan.** The leading set does what rev 2 says on the laws of the probes. Two other parts of section 2.2 withhold good intervals on dense data: the silent rows, once the model has about as many terms as events, and the sum over nodes, once there are many nodes. One study cell cannot pass its decision gate. Sections 2.2, 2.3, 4 and 5.1 change. The approach stays.

Read: plan rev 2 at plans main `c60534e8`; code at cleverly-tmle `018cb821`. Findings: 2 blockers, 3 majors, 4 minors, no nit.

The rule was run as `share2` of the row's `probes/sim.py`, at the .9 share. "Shown" is what main shows; "withheld" and "kept" split it by $s > .10$. Each entry is a count and the coverage of its 95% intervals. The Monte Carlo error (MCE) of a coverage near .95 is .015 for 200 fits and .02 for 100. My scripts were scratch and are deleted; the laws are given in full.

## Earlier findings

| finding | state | evidence |
| --- | --- | --- |
| 1 count hides good intervals under confounding | closed on its laws | the loading has no weight; results, 6. The same loss returns on other dense data, findings 1 and 2 |
| 2 dose groups over 30 rows missed | closed | fresh seeds: 120 of 120 one-value fits withheld on `bdose@40`, 320 of 320 on `big@60` |
| 3 hazard covariate | closed | `walk_piece` and `_walk_design` (`hazard.py:4189-4290`) hold what section 2.2 says; row 7 and the sum test follow |
| 4 one node excuses another | closed, but it now overshoots | 619 of 619 withheld on `late24`. Finding 2 is the reverse error |
| 5 `blip_group` | closed | a cost with an effect; .923 today, .964 kept in 193 |
| 6 g-formula | closed | results, 8: the three additive laws give 223 constant fits at .93. X345's text agrees |
| 7 guard at 1% | gone with the count | |
| 8 label predicate | closed | the readers at `base.py:2399`, `_estimates.py:207` and `effect_curves.py:627`, `:652-656` are right |
| 9 variance form | closed | section 2.2; `linearized` exists |
| 10 treatment for `msm_coefficients` | closed | it takes no treatment today; the callers are right |
| 11 studies left out | closed | section 5.2 |
| 12 decision gate by cell | **open for the group cells with X in the model** | finding 3 |
| 13 pass probabilities | closed for coverage and control | recomputed below. The decision gate has none (finding 3), nor has the pilot rule for the loss cell (finding 7) |
| 14 order against X345 | closed | section 8 |

## Verified claims

| claim | verdict |
| --- | --- |
| $\ell$ is invariant to the scale and sign of `a`, to rescaled terms, to the outcome's scale and to row order | right, with ties kept together. A sign change swaps the sides |
| the two formulas for $\ell$, longitudinal and hazard | consistent |
| 559, 880 and 158 (42 withheld) in section 2.3 | the sums of results, 7 are right |
| results, 1: `big@60` | reproduced: 200: .860, withheld 69: .638, kept 131: .977 |
| results, 1: `dose02@24`, first 200 of its 300 draws | consistent: 200: .705, withheld 58: .224, kept 142: .901 |
| results, 3: hazard `late24`, 150 draws | reproduced: 149: .913, withheld 95: .874, kept 54: .981 |
| results, 2: `mods`, first 200 draws | consistent: average effect 75: .907 withheld, average mean 71: .704 |
| gates need 9,461; control at most 9,442 | right |
| coverage gate .964, .9994, above .9999; control .964, .9999 | right |
| pilot limits .952 and .937; sent back 5% at .957, under 1% at .960, 2% for a control at .930 | right: 4.6%, .3%, 2.0% |
| loss gate above .99 at a true .2% | right: at most 9 of 2,000; .992 for one coefficient |
| floor of 5%: `ipsi_dose` 6.1% | right. `point_dose` has the same number |
| budget | plausible: five folds cost 1.4 to 1.7 times one fold, .14 to .18 s for the survival fits |

## Blockers

### 1. The silent rows withhold any estimate once events are about as few as terms

A row is silent when it reads *some* direction that only rows of its value read, and then its whole $\eta$ counts. `one_value_rows` flags a row whose part in that direction is above 1e-6 of its length (`_READS`). When the design rows of the events do not span the $p$ terms, such a direction always exists, and very many rows without an event read it a little. $s$ then says nothing about the estimate at hand, not even for the regimen coefficient, which reads no thin group. Section 2.2 says the rule "finds the thin cells of an average".

Law: two nodes, never and always, treatment at .5; k binary modifiers of prevalence q, drawn apart; a yes/no outcome of one risk for all; model 1, d and the k modifiers, identity link, in sample.

| n, k, q, risk | coefficient | shown today | withheld | kept |
| --- | --- | --- | --- | --- |
| 1,000, 10, .2, 3% | d | 200: .960 | **92 (46%): .978** | 108: .944 |
| the same | first modifier | 194: .964 | 84: .964 | 110: .964 |
| 1,000, 10, .1, 5% | d | 200: .955 | **58 (29%): .983**, and 57 labelled | 142: .944 |
| 2,000, 20, .3, 2% | d | 200: .935 | 141 (70%): .943 | 59: .915 |
| 1,000, 10, .2, 5% | d | 200: .945 | 12: .917 | 188: .947 |

The cause is confirmed. On the first law all 92 withheld fits have event rows of deficient rank, and none of the 108 others has. On the 20-modifier law 98% of the rows are flagged on average in the withheld fits. With the silent rows switched off, the same draws withhold 0 of 200 for d at 10 modifiers, on the 3% law and on the 5% law with q = .1. Point fits have it too, because the design of a projection doubles the terms: `effect_modification` on 8 such modifiers, n = 1,000, risk 3%, withholds 70 of 150, covering .943 (MCE .028). Section 1 names a cost for "an average over many modifiers of a rare outcome" only.

**Fix.** Count the part of the loading that lies in the silent directions, not the whole row. With $Q$ the whitened design, $U$ the directions that one value alone reads and $\ell = \Phi g$ over the cells, that part is $QUU^\top Q^\top \ell$, times the clever weight. One trial:

| law, estimate | withheld now | withheld by the part |
| --- | --- | --- |
| 10, .2, 3%: d | 92: .978 | 20: .900 |
| 10, .1, 5%: d | 58: .983 | 0 |
| `mods`, average mean | 71: .704 | 66: .697 |
| `mods2`, average mean | 23: .783 | 23: .783 |

So it keeps the bad averages out and lets most good ones through. It needs the point and survival routes, and the 20 fits left deserve a look. Add a law with about as many events as terms to the probes, a test that fails when the whole row counts, and a study cell (finding 4).

### 2. With many nodes the rule withholds dense survival fits by chance

Each node is judged alone, and each silent one adds its full pooled variance to $\hat V^s$. With many nodes and few events at each, some sides are silent by chance, while other nodes show more events than their share. The reported variance is right in sum, yet $s$ grows with the share of silent nodes.

Law: hazard fit, one horizon at the last node; treatment at .5 at node 1 and kept with probability .98 (.97 at 12 nodes) at each later node; a binary modifier of prevalence q; the same node risk for all; model 1, d, v; identity link; in sample.

| nodes, n, node risk, q | rows that follow; events in them | coefficient | shown today | withheld | kept |
| --- | --- | --- | --- | --- | --- |
| 20, 1,000, .5%, .3 | 621; 78 | v | 120: .992 | **96 (80%): .990** | 24: 1.000 |
| the same | | d | 120: .950 | 21: .857 | 99: .970 |
| 20, 2,000, .5%, .2 | 1,241; 159 | v | 120: 1.000 | **76 (63%): 1.000** | 44: 1.000 |
| 12, 500, 1%, .5 | 321; 48 | d | 120: .983 | 26: .962 | 94: .989 |
| 20, 1,000, 1%, .3 | 565; 150 | v | 120: .983 | 18: .944 | 102: .990 |

The rows that follow are counted at the last node. The group has hundreds of rows, so section 1's "a survival fit with a thin group or few high doses" does not warn of it. The iterated fit at 10 nodes loses less: 20 of 187 (.700) at 1,000 rows and node risk 1%, and 23 of 193 (.870) at 2,000 rows and .5%. Those withheld ones do undercover. Competing causes add a block for each cause, so they add to it. Repeated outcomes add a block for each horizon; I did not run them.

**Fix.** Net the nodes on each side of the loading. Take from the silent sum the excess that the varying leading sets of that side show, $\sum \eta^2 (y - \bar y)^2 - \hat\sigma^2 \sum \eta^2$, floored at 0. One trial, as it stands:

| law | withheld now | withheld with the net |
| --- | --- | --- |
| 20 nodes, 1,000 rows, v | 96: .990 | 24: .958 |
| 20 nodes, 2,000 rows, v | 76: 1.000 | 24: 1.000 |
| 20 nodes, 1,000 rows, d | 21: .857 | 2 |
| hazard `late24` | 95: .874 | 94: .872 |
| hazard `dose40` | 62: .742 | 62: .742 |

It keeps what finding 4 of the first review asked for. It is not finished: 20% are still lost on the first law. The next revision needs probes with 10 to 20 nodes, with two causes, and with several horizons, and a limit on the good intervals lost there.

## Majors

### 3. `point_group` cannot pass its decision gate, and no gate probability covers it

The gate says that in a group cell every fit whose thin rows vary is shown, with no exception. That needs equal loadings in the group. With X in the working model they differ, so the leading set leaves out the tenth of the group with the smallest loadings. A lone event there makes the set silent. Fresh seeds, the cell's own law (24 thin rows, risk .1 against .5), in sample:

| law | one value: withheld | varies: withheld | coverage of all that vary |
| --- | --- | --- | --- |
| `point_group` | 58 of 58 | **22 of 942**, $s$ .72 to .88 | .968 |
| `projection_group`, risks .5 and .1 by arm | 278 of 278 | **4 of 722** | .958 |
| projection, .1 in the group and .5 elsewhere | 495 of 495 | 3 of 505 | .992 |
| `k40`, no X in the model | 438 of 438 | 0 of 762 | .979 |

In 10,000 shown fits that is about 230 failures where the gate allows none. `blip_group` has a continuous feature too. Section 2.3, "separates exactly", holds only without other terms, and `gate.py` ran no point, projection or blip law.

The section also gives no pass probability for the decision gate. Its evidence is 0 failures in 559 fits, which allows a true rate of .5%; a gate of 1,000 such fits would then pass with probability .007.

**Fix.** Give the group cells with a further term the same "either way" class as the dose cells, stated without the rule: a fit whose thin rows vary only through the lowest quarter of their distance from the rest after X is taken out. Or set a small limit on exceptions, with its reason. Run every gated cell through `gate.py`, with at least 1,000 fits, and count this gate in the joint probability. Correct section 2.3 and miss (e) of 2a (3), which names the dose case only.

### 4. The loss gate cannot see a loss of the kind found here

The study has one dense cell, `confounded`: three terms, two nodes, about 80 events among 4,000 rows. It guards against a weight left in $\ell$ and nothing else. On the plan as written it passes, while findings 1 and 2 withhold 46% and 80% of good intervals. The two criteria of 2a (4) have the same blind spot: `hazard-msm`, the registered study nearest to this, has five nodes and a node risk near .1.

**Fix.** Add two loss cells: one with 8 to 10 modifiers and about as many events in the followers as terms to twice that, and one hazard fit with 15 to 20 nodes. Set their limits from the revised rule before the pilot, and add both to 2a (4).

### 5. A large group without an event is withheld whatever its size, and the plan does not say so

$\hat\sigma^2$ is pooled, so $s$ does not fall as the silent set grows. The set itself bounds the missing variance: with m rows and no event the risk is below about 3/m. Law: a cost, half of the sample in a group with a risk near 0, the others at .3; model 1, d, v; two nodes at .5.

| n, prevalence, risk in the group | shown today | withheld | kept |
| --- | --- | --- | --- |
| 1,000, .5, .2% | 200: .930 | 125 (62%): .920 | 75: .947 |
| 2,000, .5, .05% | 200: .950 | 155 (78%): .955 | 45: .933 |
| 1,000, .2, .5% | 200: .935 | 122 (61%): .934 | 78: .936 |

The withheld intervals cover as the kept ones do. In the second law the silent set has about 500 rows, and $\hat V^s$ claims a missing variance some hundred times the true one. Section 1 names thin groups only. Main already withholds this for a yes/no outcome, so the choice can be defended, but section 2.2 cannot call $\hat V^s$ "about" the variance left out.

**Fix.** Either bound the variance of a silent set by its size, for example with a rate of 3/m in place of the pooled share of the other values when that is smaller, and rerun the thin laws; or keep the rule, add this row to "Changes for a user" and to the docs, and correct the sentence on $\hat V^s$. I did not run the bound.

## Minors

6. **The two-entry condition depends on rounding.** A normal outcome recorded with two decimals has values that two entries share. On a lognormal modifier of log SD 1.5 with a slope by regimen (600 rows), the slope is withheld in 5 of 182 fits with two decimals, 9 of 182 with one and 0 with none. The 5 cover 1.000. So the sentence in 5.2 that a normal outcome "has no value that two entries hold" is true of unrounded data only. Name it as a known miss, with a test, or require two entries of the *leading set* when the outcome has many values.
7. **The pilot rule for `confounded` is missing.** The .95 rule is worked out for coverage and control only. A pilot of 500 with one withheld fit gives the loss gate a predicted pass of .79 to .89, by how the pilot's error is modelled, so the cell goes back. At the true .2% that the plan accepts, 63% of pilots show at least one. Use 2,000 pilot fits, or state another rule.
8. **Code row 11 would publish a false sentence.** The text at `_inference_status.py:1646` gives the event count of X327 as the first of its two cases. Naming projections there says that they use the count, which section 2.4 rejects. Write a sentence of their own.
9. **Tests miss both blockers.** Add: a regimen coefficient in a model with more terms than events, shown; a hazard fit of 15 nodes in which chance leaves some silent, shown; a thin group with X in the model and its one event in the row of smallest loading, asserted as it is; a large silent group, asserted as decided under finding 5. State also the tolerance for ties and for "one value", which the text leaves out and `leading` sets at 1e-9 and 1e-14.

## Checks with no finding

- **A normal modifier with an ordinary risk**, slope by regimen, curve points at 1 and 2. At 5% and 1,000 rows: 0 of 200 withheld for each of four estimates. At 5% and 500 rows: 6 to 17 of 198, covering .33 to .77. At 2% and 1,000 rows: 14 to 31 of 197, covering .57 to .80. The rule does its work here.
- **Constant deciding groups shown:** none. All 2,781 one-value fits of nine laws were withheld, with $s$ at least .186.
- **Blocks and causes for hazard fits:** one loading for each cause and residual is well defined, and matches the design of `walk_piece`.
- **Clusters and replicate designs:** the variance form is defined for each case.
- **Section 5.1, laws, controls and the coverage gate:** no finding beyond 3 and 4.

Not checked by a run: multi-level treatments, repeated outcomes with several horizons, competing causes, and the score route.

## Remediation, plan rev 3

| finding | answer |
| --- | --- |
| 1 | Accepted, by the fix proposed: only the part of the loading in a silent direction counts (2.2). On 500 draws of the first law it withholds 18 (d) and 34 (modifier) in place of 46%, and on the law at 5% 0 and 2. It also separates averages better: those of `mods` that it withholds cover .45 to .82 (results, 2) |
| 2 | Accepted, by the fix proposed, with one change: one standard deviation of the varying nodes' noise is taken off as well. The hazard fit with 20 nodes and 1,000 rows loses 16 of 300, with 2,000 rows 8 of 100. `late24` is almost unchanged. Two causes and up to 8 horizons were run (results, 3). Each part was switched off alone (results, 7) |
| 3 | Accepted. Group cells with X in the model get the either-way class, stated without the rule. The gate allows 1% exceptions among varying fits and 2% among silent ones, 15% where nodes are netted. `gate.py` has the point, projection and blip cells: 4 of 2,344 varying point fits are withheld. Section 2.3 and miss (e) are corrected |
| 4 | Accepted: `loss_terms` and `loss_nodes`, with limits set from the probes, and in 2a (4) |
| 5 | Accepted, by the bound: the rule of three. A group of 500 of 1,000 rows is no longer withheld. A group of 200 with a risk of .5% still is, in 60% of fits, and section 1 says so. The text on $\hat V^s$ calls it a cautious figure |
| 6 | Accepted: a set needs three entries, or a value that 5% of the block holds. A test with one and two decimals |
| 7 | Accepted: 2,000 pilot fits in each loss cell, and the same rule on the averaged pass probability |
| 8 | Accepted: code row 11 |
| 9 | Accepted: section 4, and the tolerances in 2.2 |
