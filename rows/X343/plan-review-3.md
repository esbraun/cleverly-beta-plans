# X343 plan review 3 (repeat, on rev 3)

**Verdict: amend then implement.** The silent part and the rule of three do their job. The netting of nodes has one error: a real early risk of the thin group pays for a silent late node, and the interval is shown with no label. One study cell cannot pass its decision gate. The text of section 2.2 is not yet the rule that the probes ran. All three have a local fix. The blocker needs its probes rerun before the independent challenge.

Read: plan rev 3 at plans main `99f3845f`; code at cleverly-tmle `018cb821`. Findings: 1 blocker, 3 majors, 4 minors, 1 nit.

The rule was run as `share2` of the row's `probes/sim.py`, at the .9 share. "Shown" is what main shows; "withheld" and "kept" split it by $s > .10$. An entry is a count and the coverage of its 95% intervals. The Monte Carlo error (MCE) of a coverage is .05 for 80 fits at .75, .01 for 700 at .93. My scripts were scratch and are deleted; the laws are given in full.

## Findings of review 2

| finding | state | evidence |
| --- | --- | --- |
| 1 silent rows withhold any estimate | closed | reproduced, 300 draws of `many_1000_10_.2_.03`: d 10 of 300 withheld, modifier 22 of 281. On site dummies (below) the average's withheld fits cover .30 to .52 |
| 2 many nodes withheld by chance | closed for the loss; the fix opens finding 1 below | hazard, 20 nodes, 200 fresh runs of the law: 11 withheld, 153 without netting |
| 3 decision gate of the group cells | closed for the cells that were run, **open for `ipsi_dose`, and for the pass probability** | findings 2 and 4 |
| 4 loss gate blind | closed | limits against rates below. The new blind spot is in finding 1 |
| 5 large silent group | closed | 300 of 1,000 rows at risk .5%: 69 of 150 withheld, .942. Section 1 names it |
| 6 rounding | closed for leading sets | 600 rows, lognormal modifier of log SD 1.5: 1 of 138 withheld on a 1 to 5 score, 1 of 137 on a normal outcome of SD 5 in whole numbers, 0 of 137 with two decimals |
| 7 pilot rule of the loss cells | closed | 2,000 pilot fits; the averaged pass is .96 to 1.00 at the probe counts |
| 8 text of the status | closed | code row 11; `_inference_status.py:1647-1653` is the text it leaves alone |
| 9 tests | closed, but see finding 1 | section 4 |

## Verified claims

| claim | verdict |
| --- | --- |
| results, 5: `msm`, yes/no dose, 24 | reproduced: 300: .890, withheld 28: .214, kept 272: .960 |
| results, 4: `IPSI`, yes/no dose and interaction, 24 | reproduced: 31: .226 of 200: .845; 138: .971 of 200: .980 |
| results, 1: `plain@24` | reproduced: 297: .785, withheld 94: .415, kept 203: .956 |
| section 2.3: 1,025 of 1,036 silent, 3,327 of 3,331 varying | the sums are right |
| varying fits are shown | 700 draws each of `k40`, `bdose@24`, `bdose@40`, `big@40`, `big@60`, `lt-dose40`, `lt-late24`, `haz-dose40`: 0 of 3,065 withheld |
| silent fits are withheld | the five one-node laws: 1,045 of 1,045. `lt-dose40` 254 of 256, `haz-dose40` 251 of 256, `lt-late24` 372 of 411. The limit of .85 is safe there: it allows 13.7% misses in 5,500 |
| the silent part is well defined | right. It is the projection of $\Phi g$ on the vectors of the column space that live on rows of one value, so rescaled or recombined terms change nothing |
| an average over many cells | additive site dummies, cost, risk .05, 20 sites, 1,000 rows: 150: .860 today, withheld 25: .520, kept 125: .928. 40 sites, risk .1: 143: .888, 12: .417, 131: .931. d is never withheld |
| loss cells pass above .99 at the probe rates | right. `loss_terms` allows 202 of 2,000, `loss_nodes` 165, `loss_confounded` 9 |
| `one_value_directions` can serve `one_value_rows` | right: `_structural_leverage.py:364-420` holds the map, the eigenvectors and the flags apart |

## Blocker

### 1. A real early risk in the thin group excuses a silent late node

Section 2.2 takes $\sum_t E_t$ off the silent variance. $E_t$ is meant to be chance: more events at one node because fewer fell at another. It is measured against the variance of the whole block. So a thin group whose risk at node 1 is truly higher has a large $E_1$ in every sample. That excess says nothing about node 2. The rule then shows a coefficient whose node 2 has no event, mostly with $s < .01$ and so with no label either.

Law: `LTMLE(msm=)`, survival, two nodes, 1,000 rows, treatment at .5 at each node, never and always, model 1, d, v, identity link, in sample; k thin rows; risk by node in the group / elsewhere. The coefficient of v.

| k; node 1; node 2 | shown today | node 2 silent | withheld by the rule | silent and shown | of these with no label |
| --- | --- | --- | --- | --- | --- |
| 60; .3 / .05; .1 / .1 | 700: .929 | 82: .756 | **1** | **81: .753** | 80: .762 |
| 60; .5 / .1; .1 / .2 | 700: .944 | 146: .877 | 10: .300 | 136: .919 | 119: .924 |
| 80; .4 / .1; .08 / .15 | 700: .947 | 96: .823 | 2: .000 | 94: .840 | 81: .938 |

Without netting all 82, 146 and 96 are withheld. On the first law the rule changes nothing against main, and these are the fits that the row exists for. A group with a high early risk is ordinary: surgery, frail patients. This is finding 4 of the first review again. `late24` and `survival_late` cannot see it, because their group has the pooled risk at node 1. The plan does not name it. It says the opposite: "What counts is silence that the noise of the side's other nodes cannot explain" and "A late node with a large inverse weight still counts". The scope sentence of section 1 (item 1) is false for such a fit.

**Fix.** Give no more credit for an excess than chance can make. One trial caps it at one standard deviation of the noise: replace $\sum E_t + \sqrt{\sum N_t}$ by $\min(\sum E_t, \sqrt{\sum N_t}) + \sqrt{\sum N_t}$, then the floor at 0. 200 draws a law:

| law | today | rule of rev 3 | with the cap | no netting |
| --- | --- | --- | --- | --- |
| 60; .3 / .05; .1 / .1 | 200: .930 | 0 | 15: .533 | 23: .696 |
| 40; .2 / .05; .1 / .1 | 200: .915 | 12: .167 | 32: .656 | 44: .727 |
| 60; .2 / .05; .1 / .1 | 200: .930 | 6: .000 | 14: .500 | 16: .562 |
| `lt-late24` | 198: .909 | 113: .850 | 114: .851 | 123: .862 |
| hazard, 20 nodes, 1,000 rows, v | 200: .995 | 11: .909 | 11: .909 | 153: .993 |
| `LTMLE`, 4 nodes, 24 rows | 200: .910 | 130: .892 | 130: .892 | 191: .906 |
| the same, 80 rows | 200: .935 | 102: .971 | 102: .971 | 144: .938 |
| `mods`, average effect; average mean | 200: .930; .880 | 29: .828; 31: .355 | the same | 64: .906; 66: .697 |

The cap costs nothing on the laws of the probes. On the first three laws the silent fits it still shows covered 8 of 8, 11 of 12 and 2 of 2. Rerun results 3 and 7 with it. Add one of these laws to the probes, a test that fails without the cap, and a study cell, or give node 1 of `survival_late` a group risk above the pooled one. Correct the two sentences.

## Majors

### 2. `ipsi_dose` cannot pass its decision gate, and `gate.py` never ran it

The either-way class of a dose cell drops the lowest quarter of the doses. For `IPSI` the loading is set by the treatment path, not by the dose. At odds .5 and 2 with treatment at .5, $\ell$ for v is 2 on a mixed path and 1.25 on an all-treated or all-untreated one. The leading set leaves out about 4 of the 24 rows, all of unmixed paths. An event only there makes the set silent, while the plan calls the fit varying. The cell's law with equal numbers by path, 1,500 draws, in sample:

| model | silent: withheld | either way: withheld | varies: withheld |
| --- | --- | --- | --- |
| 1, d, v | 107 of 107 | 44 of 102 | **20 of 1,291 (1.5%)** |
| 1, d, v, dv, as in `oth.py` | 107 of 107 | 26 of 102 | **91 of 1,291 (7.0%)**, .407 |

The gate allows 64 of about 8,800 varying fits (upper limit 1%). At 1.5% it passes with probability below $10^{-11}$. In the second model the rule is right to withhold, and the class is wrong. A second red pilot ends the row by 2a (4), so this would stop a sound row.

**Fix.** For `ipsi_dose`, state the either-way class from the declared treatment probabilities: also either way when a set is silent without the quarter of its rows whose known path weight for the coefficient is smallest. Or judge silence within the paths. Write down the model of the cell. Run it through `gate.py`, and `sdr_dose`, `clustered_dose` and `weighted_dose` as well, which were not run either.

### 3. Section 2.2 does not define the rule that was run

Three differences between the text and `one` in `sim.py`:

- *Double count.* The text adds a silent leading set and the silent parts of a side. The code leaves the entries of a silent set out of the parts (`used`, lines 135-151). By the text a silent group counts twice.
- *$m_G$.* The text defines it by $\ell$ for both kinds. For parts the code uses $\eta^s$, the part with its weights.
- *Side.* The code puts a part on the side of its own sign, not that of $\ell$. The text does not say.

I ran the text with its literal $m_G$ and without the exclusion, 150 draws of `mods`. The average effect is withheld in 12 fits in place of 21, the average mean in 21 in place of 24. On five other laws no decision count moved. An implementer who follows the text would not reproduce results 2 and 7, and the hand test of $\hat V^s$ in section 4 would fix the wrong numbers.

**Fix.** State the three points as the code has them. For the hazard fit say that the part takes the ratio of $\eta$ to $\ell$ and not $w h H$. Add to the hand test a row that is in a silent set and also reads a silent direction.

### 4. The decision gates have no pass probability, and the pilot rule sends back a perfect cell

"The 14 cells pass jointly with probability above .99" counts coverage and control only. Review 2 asked for the decision gate too. The silent gate is the tight one. At the floor of 5% to 6% silent fits there are 550 to 670 of them, and a lower limit of .98 allows 3 to 4 misses. The gate passes with probability .70 to .75 at a true miss rate of .5%.

The pilot has half as many. By the plan's own rule, pass averaged over the pilot's error, a pilot with **no** miss predicts .92 at 275 silent fits and .95 at 335 (Jeffreys prior; .80 and .87 with a uniform one). One miss gives .54 to .76. So `ipsi_dose`, `point_dose`, `clustered_dose` and `weighted_dose`, all with 24 rows at a risk of .11, sit at or below the .95 that they need, by design and not by fault.

**Fix.** Set the number of silent fits and not only of shown ones, for example at least 1,500 in the run and 1,000 in the pilot for the one-node cells. Or lower the limit for silent fits to .95 with its reason. Name the prior. Put both decision gates in the joint probability.

## Minors

5. **Netting also acts inside one node, and the text says it does not.** "The noise of the side's other nodes" and the heading speak of nodes. An average has one node, a leading set that varies and silent parts beside it, and they are netted. This is half of what the rule does for `mods`: 29 withheld against 64 for the average effect. It works, so keep it, but say it and give its reason. The sentence "A group with one node has $E = N = 0$" holds for a silent leading set only.
6. **The cost table leaves out two losses that the probes show.** Four nodes and 80 thin rows: 46% withheld covering .935 (102 of 200 covering .971 in my run, against .898 for the kept). There the rule withholds the better half. Miss (h) names the kept ones only. Two causes with a thin group: 58 of 82 withheld, covering 1.00. Add both to section 1.
7. **The silent part has no condition on size.** The last condition of the leading set, three entries or 5%, does not apply to it. `part` asks for two rows of the value anywhere in the design, so a level with one row is silent under a rounded outcome and not under an unrounded one. Say so in 2.2, or apply the same condition.
8. **Two new tests do not fix their law.** "A normal outcome with one decimal: shown" fails at an SD of .1, where one value holds over a third of the rows, and is on the edge at an SD of 1, where the mode holds 4%. Give the SD. "Silent node last and carrying half of the variance: withheld" passes with rev 3 only if the early nodes show no surplus. Add the reverse case of finding 1.

## Nit

9. Section 1 gives 40% for 40 high doses and an upper end of .88. The hazard fit of `late40` lost 67 of 149 (45%), covering .896.

## Checks with no finding

- **Rule of three:** no harm found beyond what section 1 names. Dose groups of 40 and 60 rows without an event are still all withheld.
- **Size condition:** no large loss on scores and rounded outcomes.
- **Loss cells:** each limit lies between the rule and the mistake it guards against (46% and 75%; 30% without the noise term).
- **Code rows 1, 2, 11 and 12:** no finding. The silent part is linear in $g$, so one matrix per block serves every contrast. $2p + 2$ numbers an entry is right.

Not run: the score route, multi-level treatments, `SDR` in `gate.py`, and the study cells with five folds.

## Remediation in plan rev 4

| finding | answer |
| --- | --- |
| 1 blocker | adopted. The excess is capped at one standard deviation of its noise (2.2). All probes were run again with it. On the two early-risk laws the rule withholds 98 of 146 silent fits and none of 854 varying ones. New study cell `survival_early`, new test, and the miss that is left is named in 2a, 3 (i) |
| 2 major | adopted. The either-way class of `ipsi_dose` goes by treatment path, the model is 1, d, v, and the risk falls from .3 to .05. `gate.py` now runs the law of every gated cell: 0 of 6,668 varying fits withheld |
| 3 major | adopted. 2.2 states the exclusion of a silent set's entries from the parts, $m_G$ for each kind, the side of a part and the factor of the hazard fit. The hand test has a row of both kinds |
| 4 major | adopted. The dose cells have a risk of .05, so at least 16% of the fits are silent: 1,600 in the run, 800 in the pilot. The prior is named, and both decision gates enter the joint probability |
| 5 minor | adopted: 2.2 says that netting acts inside a node too, and why |
| 6 minor | adopted: four nodes and two causes are in the cost table |
| 7 minor | adopted: 2.2 says that the size condition does not apply to the parts, and why |
| 8 minor | adopted: SD 1 with two decimals, and the reverse case of finding 1 |
| 9 nit | adopted: 35% to 46%, up to .90 |

**One change that the review did not ask for.** A larger run of `gate.py` withheld 25 of 1,848 varying fits of `point_group`. The set that holds .9 of the loadings left out the lowest tenth of a group of near-equal rows, and the only event was there. The leading set now takes every entry of at least .8 of its smallest loading (2.2, 2.4, results section 7). It has a test, and the repeat review should read it.
