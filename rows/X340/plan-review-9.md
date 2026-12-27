# X340 plan review 9

**Verdict: the plan needs another revision. Its code must not start. The reach is computed with a weight that is too small after the first visit, so the rule shows intervals that never cover. And the study that reopened the plan still loses a gated estimate.**

**Counts: 2 blockers, 5 majors, 6 minors.**

Plan read: rev 11 at `1af18c02c`, against rev 10. Code: `26816f20`. Date: 2026-12-27. The simulations used `cap.py` for the reach, and the library's own fits for $R$, the intervals and the unclipped fit on the same draws. Scripts were scratch under `/tmp/x340-rev11`. "Shown" is the share of draws whose interval is shown.

## Blockers

### 1. The mass $m_t$ uses the bounded weight, but $s_t$ needs the raw one

- **Where.** Section 2, the formula of $m_t$; `cap.py` (`gprev`); test 13.
- **Theory.** Section 2 writes the error with $\omega_{t-1}=I_{t-1}/g_{t-1}$, the raw weight. Three lines later $m_t$ takes $\omega_{b,t-1}=I_{t-1}/g_{b,t-1}$. Two forms of the identity are right, and the plan mixes them.
  - With the raw weight, the error at visit $t$ is that of $Q^*_t$ against the conditional mean of $Q^*_{t+1}$. This is the error that the residual $e_t$ shows.
  - With the true regression $Q_{0,t}$, the exact weight is $I_{t-1}\big(1/g_{b,t-1}-g_t/(g_{t-1}g_{b,t})\big)$. For a static or rule plan it lies between 0 and the weight of $m_t$. But then the error at $t$ also holds the errors of all later visits, and $e_t$ does not show those.
- **What goes wrong.** Take a group that is clipped at visit 1 and stays on treatment. Visit 1 has the mass and a residual near 0, because $Q^*_1$ follows $Q^*_2$. Visit 2 has the residual, and its mass is too small by the factor $g_1/b$.
- **Failing law.** *Stay*: a binary S with P(S=1)=p. A1 has probability g1 where S=1 and .6 elsewhere. A2 has probability .95 after A1=1 and .3 after A1=0. P(Y=1) is .75 where S=1 and .35 elsewhere. The treatment models are cell means. The outcome model is a constant, or cell means ("right model"). The estimate is `always`.

| law and fit | all draws: clipped, unclipped | ratio alone, shown | rev 11, shown: they cover, unclipped on them | 5% line, shown |
| --- | --- | --- | --- | --- |
| p .035, g1 .01, bound .2, 32,000 rows, `LTMLE` in sample (150) | .040, .973 | 0 | **.69: .000, .971** | 1.00 |
| the same, five folds (40) | .050, 1.000 | 0 | **.65: .000, 1.000** | 1.00 |
| the same, `SDR` (40) | .050, 1.000 | 0 | **.68: .000, 1.000** | 1.00 |
| p .025, g1 .02, bound .2, 32,000 rows, right model (200) | .885, .945 | .02: .750, .750 | **.63: .865, .944** | 1.00 |
| p .018, g1 .005, bound .05, 128,000 rows (60) | .033, .983 | 0 | .10: .000, 1.000 | 1.00 |

- **The size of the error.** In the first row the median reach is .28 and the median bias is 3.9 standard errors. With either right form of the formula the reach is 5.6 or 5.9. So "under $C<.329$ the clipped part cannot cost more than that" is false for two visits or more.
- **Why the evidence did not show it.** No law in `table.txt` has a group that is clipped at visit 1 and barely thinned after it.
- **Smallest fix.** Keep the bounded weight, which has little noise, and give each visit the errors of the visits from it on: numerator $\sum_t m_t\sum_{k\ge t}s_k$. The raw weight is also right, but it brings back the noise of the followers. With the fix the first row shows 0 draws and the fourth .02, as the ratio alone does.
- **The fix costs nothing where the reach was needed.** Newly withheld on 200 draws of `k2_l3_censored_end` (30 clusters, five folds): 0 of the `always` against `never` contrasts and .025 of the rule contrasts, the same as before. On the first 276 declared draws of C1 of `cumulative-bound-rate` (`"auto"`, five folds) the largest reach is .31, so none is withheld.
- **Also needed.** Test 13 needs this law as a witness, with the present formula as the control. The study needs it as a C cell (finding 6). A hazard fit has the same bounded weight. There it does less harm, because $s_t=.5$ also stands at visit 1.

### 2. `few-cluster-longitudinal-designs` still breaks, on `k3_l3_none_end`

- **Where.** Finding 12 and the stop rule of section 2a.
- **What the plan says.** At 30 clusters both rules withhold about .21 of the contrasts there, and the cell holds no claim. This looks at one estimate only.
- **What it misses.** The committed floor of `stochastic_mean` on this design is 14 clusters with folds and 10 in sample (page, tables of the floors). So the interval is a claim at 30 and at 39 clusters. The 5% line withholds none of these draws. The evidence of the plan itself has the failure: in `k3_l3_none_end_30_right.parquet` the prototype newly withholds .58 of 100 draws with folds and .44 in sample.
- **What I ran.** The property stream, 40 rows a cluster. "Plan formula" holds the policy density $\rho_t$, "prototype" leaves it out.

| `stochastic_mean`, `k3_l3_none_end` | newly withheld: prototype, plan formula (lower 95% limit) | these cover (plan formula) | coverage, withheld as a miss: 5% line, plan formula |
| --- | --- | --- | --- |
| 39 clusters, five folds (300) | .470, **.397 (.34)** | **.950** | .947, **.570** |
| 30 clusters, five folds (300) | .537, .390 (.33) | .915 | .923, .567 |
| 30 clusters, in sample (400) | .405, .298 (.25) | .924 | .922, .648 |

- **What follows.** The first row meets both parts of the stop rule: more than 5% of all draws by the lower limit, and coverage of at least .925. The gate asks for a lower limit of at least .90 with a withheld interval as a miss, and it falls to about .57 to .65. More draws cannot change this.
- **A second case beside it.** `contrast_static` at 39 clusters is newly withheld in .377 of the draws, which cover .929. Its floor is 40, so no gate reads it at 39. At 40 clusters, where its interval is a claim, I measured nothing, because the study's ladder has no such fit.
- **The number .21 is wrong.** For `always` against `never` at 30 clusters the share newly withheld is .42 of the plan's own 100 draws, and .47 of 300.
- **Smallest fix.** Replay every key at its committed floor and at 39 clusters **before** the code and not before the merge, with the repaired reach. Then decide. Either find a rule that keeps this estimate, or accept the loss, change the stop rule openly, and read these floors again. The repair of finding 1 does not help here: it withholds .43 at 30 clusters.

## Majors

### 3. $s_t$ is diluted by rows just under the bound

- **Where.** Section 2, "the larger of two root mean squares" and "What the reach can miss".
- **The gap.** The second root mean square gives every clipped follower the same weight. Rows a little under the bound have many followers and nearly no omitted weight. They hide a few followers far under the bound that carry the bias. So a miss does not need "no clipped follower to show it", as the text says.
- **Failing law.** *Mix*: one visit, three groups. The middle group has probability just under the bound. The small group has probability g2 and a mean that is higher by D. The outcome is normal with standard deviation 1 around the group mean, and its model is a constant.

| law (80 draws, 80,000 rows) | all draws: clipped, unclipped | ratio alone, shown | rev 11, shown: they cover, unclipped on them |
| --- | --- | --- | --- |
| bound .4, middle .05 at .395, small .0007 at .1, D 20 | .438, 1.000 | 0 | .15: .417, 1.000 |
| bound .4, middle .05 at .395, small .0005 at .1, D 30 | .412, 1.000 | 0 | .16: .308, 1.000 |

- A rare binary outcome (.002, and .95 in a group of .0008, bound .2, 100,000 rows) does the same: the ratio alone shows .05 and rev 11 .12, which cover 0. The unclipped fit covers .57 of them.
- **Smallest fix.** Weight the second root mean square by the omitted weight $1/g_t-1/g_{b,t}$, and let a raw 0 dominate it. The two laws of the table then show 0, and the binary one .05, as the ratio alone does. On the 200 draws of `k2_l3_censored_end` the shares of finding 1 do not move.

### 4. The formula at a policy node is not the one that was measured, and it is not complete

- **Where.** Section 2, $m_t$; finding 12, "stochastic contrast"; `cap.py`, which leaves $\rho_t$ out (its README says so).
- **Evidence.** The plan reports .023 newly withheld for the stochastic contrast of `k2_l3_censored_end`. On the first 200 draws the prototype gives .025. The plan's formula gives **.055**, and .040 against 0 for `stochastic_mean`.
- **Incomplete.** $\omega_{b,t-1}$ is $I_{t-1}/g_{b,t-1}$. After an earlier policy node it must also hold the policy's numerator (`cumulative_numerator`), as the clever weight does. Without it a plan with three arms at two policy nodes gets a weight that is several times too large.
- **Noisy.** $\rho_t$ divides by the raw probability of the observed arm. So two clipped rows can again decide, which is what the reach was made to avoid.
- **Wrong sentence in section 3.** `cumulative_with_unbounded` gives the plan's arm on every row at static and rule nodes only. At a policy node it gives the observed arm.
- **Smallest fix.** At a categorical policy node, sum over the arms at each row at risk: $\sum_a \pi(a\mid H)\,(1-g_t(a)/g_{b,t}(a))_+$. `Mechanism.treatment_observed` holds the probabilities of all arms. Keep $\rho_t$ for continuous doses only. Add the earlier numerator. Measure the stochastic rows again.

### 5. K4 cannot pass the pilot rules

- **Where.** Section 5, "Pilot rules" (a) and "Q1 is a C cell and K4 a K cell in every gate".
- **Evidence.** Rule (a) sends a cell back when its unclipped fit covers less than .938, with *more rows* as the remedy. The plan gives .937 for K4, and the pooled table row gives .932 of 600. So the cell goes back about half the time or more. More rows a cluster change little, and more clusters make it another cell.
- **Smallest fix.** Give K4 its own pilot line that fits its gate of .90. Write its draws in the sizing paragraph, and put its lines in the gate table.

### 6. Q1 does not test what it is for, and no cell tests the reach over two visits

- **Where.** Section 5, Q1.
- **Evidence.** I computed law Q from its cell counts, 400,000 draws a size. At 8,000 rows the rule withholds .9987. A rule that reads only the first root mean square withholds .9981. Both pass the gate of .99, so Q1 stays green when the second root mean square is removed. At 4,000 rows the shares are .960 and .927, and at 2,000 rows .785 and .607. There the two differ, but neither reaches .99.
- Q1 is well defined and has power as a C cell. It only cannot support the text "a wrong model that the overall residual hides".
- **No other cell helps.** No C cell has a small reach by a wrong formula. The defect of finding 1 would pass the whole study.
- **Smallest fix.** Add the law of finding 1 as a C cell, with the pilot's draws that show the present formula red. Hold law Q at 2,000 rows in a unit test on fixed draws, or drop its claim. Say also that no cell sits on the cut of the reach, as E1 and E2 sit on that of the ratio, or add one.

### 7. Sentences of rev 10 that now give wrong code or a wrong claim

| place | what it says | what is needed |
| --- | --- | --- |
| section 1, "Ships" | the first trigger becomes $R<.95$ | both conditions |
| section 2, "Its mean is the omitted term" | a shown interval is centred within .329 standard errors of the one-step estimate at the raw weights, "the main argument for the rule" | this holds only for $R\ge.95$. The draws that the reach shows need their own argument |
| section 2, "The linear-remainder check" | the rule tolerates the term up to about a third of a standard error | the same |
| section 2a, stop rule | counts draws that "the ratio withholds" | that the rule withholds |
| section 2a, question 1 | no configuration was found that breaks it | the laws of findings 1 and 3 |
| section 3, `ParameterEstimate` and test 5 | a repeated fit takes the smallest `bound_ratio`, "because the worst draw decides the status" | the later table differs: the withheld draw with the smallest ratio. One of the two must go |
| section 3, `smooth_contrast` and `_truncation_status` | apply the cut of the ratio | call `bound_hides` |
| tests 1, 9 and 11 | withheld by the ratio alone | each frame must also have its reach at .329 or more, asserted first |
| section 5, "The claim it gates" | under .95 the interval would miss, and it is withheld | the claim must name both conditions. K4 is a cell with $R<.95$ that covers and is shown |
| section 5, sizing | the probability .997 that all gates pass | does not include K4 and Q1 |
| section 5, R4; section 5a, finding 10 and the list of cells | shares withheld by the ratio alone | shares by the rule of rev 11, because the "Recorded before" notes print them. No run gives them yet |

## Minors

1. **The sign.** In section 2 the error has a minus sign. For one visit $\hat\psi-\psi=E[(1-g/g_b)(Q^*-Q_0)]$, with a plus.
2. **$s_t=.5$ is not a limit on the error of a hazard fit.** The error of a risk can be near 1, so the reach can be too small by a factor of 2. For a rare event .5 is several times the standard deviation, and there the rule is nearly the ratio alone. Say both. No hazard fit was measured with the reach, and `cap.py` returns 0 on one.
3. **The numbers of law Q are not in the evidence.** The text gives .38 and .49, .21 and .13, .20 and .09 at 2,000 rows. `table.txt` holds 200 draws with .35 and .50, .18 and .08, .17 and .06. My exact run gives .39 and .43, .215 and .087, .206 and .051. The conclusion stands. Commit the run that the text cites.
4. **"The cost falls with the reach"** for raw zeros has one law behind it (D:.05:.1, .48 to .67 shown). The three registered cells were not replayed with the reach.
5. **`clipped_mass` needs three more rules in the text.** A direct Riesz fit has no mechanism and gives `nan`, which must count as no clipping. A trimmed fit gives the implied probability on followers and the raw one on other rows. A separable target needs one mass for each static arm that it reads, not one for "the plan's arm".
6. **X338's own plan** still withholds a coefficient by $R$ alone. Section 8 states the new rule, but that plan needs the repaired reach. The bound of a coefficient there uses the cells' `omission_reach_scaled`, which is enough after the repair.

## Checked, no finding

- **One visit.** Apart from finding 3 the reach held. I tried a normal covariate with a logistic treatment model and a steep tail that the linear outcome model misses, 2,000 to 64,000 rows, and the same with a rare binary outcome. In six of eight settings rev 11 shows the same draws as the ratio alone. In the other two it adds 19 draws. Of these 17 cover, and 18 with the unclipped fit.
- **The missing variance** when the reach is small and $s_t$ is right: in a clipped group with $k$ followers it is at most about $C^2/k$ of the reported variance, .11 for one follower. This needs no change of the rule.
- **The sum over a contrast** with the absolute slopes is a valid upper limit.
- **Routes.** The named functions, fields and arrays exist at `26816f20`, except those that the plan adds. `cumulative_with_unbounded` serves the static and rule plans of the iterated-mean, `SDR`, hazard, backward, learned and working-model routes. The routes with a gap are in finding 4 and minor 5. I read this code and ran only `LTMLE` and `SDR`.
- **The table of finding 12** for `k2_l3_censored_end` and `k2_l3_none_end`, apart from the stochastic row, and **the table of harmful laws** agree with the files.
- **K4's share gate** has power: the ratio alone shows about .77 against the line of .95.

## Not checked

Clusters with a harmful law, continuous doses, separable and trimmed fits with the reach, hazard fits with the reach, and the other 27 designs of the few-cluster study. The two shares named under "A lower cut for the ratio alone" were not rerun.
