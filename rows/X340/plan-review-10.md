# X340 plan review 10

**Verdict: amend before the code. The reach of rev 12 is right and holds against every law that I tried. But the rule meets the plan's own stop condition on one gated estimate, and the plan says that it does not. The study would also reopen the plan by itself, through the pilot rule for B1.**

**Counts: 1 blocker, 2 majors, 6 minors.**

Plan read: rev 12 at `c0218665f`, the changes since rev 11 only. Code: `26816f20`, not changed. Date: 2026-12-27. Runs: `cap3.py` with the library's fits, and an exact calculation from cell counts for one visit. One process of mine at a time. Scripts were scratch under `/tmp/x340-rev11`.

## Are the findings of review 9 closed?

| finding | verdict |
| --- | --- |
| 1, blocker: the weight of the mass | **closed.** *Stay* shows 0 of its draws again |
| 2, blocker: the few-cluster study | **open**, see finding 1 |
| 3, major: diluted $s_t$ | closed |
| 4, major: policy nodes | closed. `cap3.py` computes the sum over arms and the earlier numerator |
| 5, major: K4 | closed |
| 6, major: Q1 | closed by S1 and B1, apart from finding 3 |
| 7, major: text of rev 10 | closed where it would give wrong code. One place is left, see minor 1 |

## Blocker

### 1. The stop condition is met on `stochastic_mean` of `k3_l3_censored_end`

- **Where.** Finding 12, "Neither meets the stop rule"; section 2a.
- **What the plan has.** 100 draws at 39 clusters in sample, the estimate's floor: .19 newly withheld, which cover .79. That is 15 of 19 draws. The stop rule asks for at least 1,000 draws.
- **What I ran.** The same property stream, estimated mechanism, `cap3.py`, the cut .65. A draw counts when it reads no raw 0 and the 5% line shows it.

| design, fit, sizes, 39 clusters | draws | newly withheld (lower 95% limit) | these cover | coverage, withheld as a miss: 5% line, rev 12 |
| --- | --- | --- | --- | --- |
| `k3_l3_censored_end`, in sample, equal | 4,125 | **.212 (.200)** | **.933** (817 of 876) | .923, **.725** |
| the same, unequal | 1,334 | **.193 (.172)** | **.926** (238 of 257) | .915, **.737** |
| `k3_l3_none_end`, five folds, equal | 941 | .094 (.076) | .909 (80 of 88) | .943, .858 |
| `k3_l3_none_end`, in sample, equal | 1,062 | .054 (.041) | .912 (52 of 57) | .931, .882 |

- **What follows.** The first two rows meet both parts of the rule: more than 5% by the lower limit, and coverage of at least .925. The last two rows do not. But their coverage with a withheld interval as a miss is under .90, so their gate fails at 39 clusters too, far above their floors of 14 and 10.
- The plan's sentence "a key that then fails at its floor gets that floor read again" covers the gate. It does not cover the stop rule, which ends the row or reopens the plan.
- **How far it goes.** It is one kind of estimate on two designs with three visits and three arms. The plan's replay has finished, with all 120 settings. Among its 1,313 readings at or above a floor no other key loses more than .05.
- **Smallest fix.** Decide this now and write it down. I recommend to accept the loss, because no cut separates these draws: at .75 the first cell still loses .13 (`v3/table.txt`). Then three things are needed.
  1. The stop rule names these keys as an accepted cost, with the numbers above and the reason.
  2. The three floors (39, 14 and 10) are read again before the merge. The text says that they will probably read 40.
  3. The page of the study says that the rule, and not the number of clusters, withholds here. A floor of 40 alone would promise the interval from 40 clusters on, and the rule will keep withholding there.

## Majors

### 2. Two claims about the coverage of the shown intervals are too strong

- **Where.** Section 2, "Why .65"; section 5, "The claim it gates".
- **The derivation.** The numbers are right: .652 for .90, .464 for .925, and $s/\sqrt2$ when the error is no larger than the outcome's standard deviation. The sum over later visits does not weaken it, because each visit's error keeps its own $s_k$ and the parts add. It needs a right standard error and a well-measured $C$, and a group with few followers gives neither.
- **Evidence.** I computed 2,118 settings of one visit: 1,000 to 100,000 rows, bounds .1 to .5, a thin group and a constant outcome model, binary and normal outcomes. In 1,229 of them the reach adds at least .15 of the draws while the unclipped fit covers at least .93 on them. The draws that the reach adds then cover .923 at the median and .907 at the 5% point.

| one setting: outcome, rows, bound, treatment and size of the group, its mean | followers expected | added by the reach: they cover, unclipped |
| --- | --- | --- |
| normal, 1,000, .3, .09, .0215, 3 | 1.9 | .175: .870, .961 |
| normal, 20,000, .5, .05, .0027, 3 | 2.7 | .190: .868, .958 |
| normal, 5,000, .5, .15, .007, 3 | 5.2 | .235: .883, .959 |
| normal, 5,000, .5, .15, .0053, 3 | 3.9 | .566: .912, .961 |
| normal, 100,000, .5, .05, .0009, 3 | 4.5 | .592: .906, .958 |

- So "an interval still covers at least .90" is off by up to .03 where the group has one to seven followers. I found nothing worse, so the cut stands as a choice.
- **The claim of the study is false as written.** It says that elsewhere the interval "is shown and covers as the unclipped fit does". On B1, the study's own cell, the shown intervals cover .916 and the unclipped fit .957 on the same draws.
- **Smallest fix.** Section 2: "about .90, and down to .87 with a few followers". Section 5: with $R\ge.95$ the interval covers as the unclipped fit does. With $R<.95$ and a reach under .65 it covers at least .90. The page and the docs of section 7 state the same price.

### 3. The pilot reopens the plan on B1 by design

- **Where.** Section 5, pilot rule (c): the plan reopens when the shown intervals of a K or E cell cover less than .92. The text calls B1 a cell like E1 and E2 and gives it their draws. It gives B1 its own gate of .90 and no pilot line.
- **Evidence.** The plan expects .923 from 104 shown draws. With 2,500 draws of the library fit the shown intervals cover **.916** (.957 unclipped, .38 shown). The exact calculation for the same law without its group of .001 gives .914 (200,000 draws). A pilot of 6,000 draws shows about 2,300, so it reads under .92 with a probability of about .75 to .85. The declared gate itself has power: about 11,500 shown draws put the lower 99% limit near .908.
- **Smallest fix.** Name a role for B1. Its pilot line is .90 in rule (c). Write its gate, and those of K4, in the gate table. Correct the row of B1 to .894, .964 and .62 withheld.

## Minors

1. **Section 1, "Ships",** still says that the first trigger becomes $R<.95$. The new sentence of section 3 overrides only the tables of section 3. Name both conditions here, and `omission_reach` beside `bound_ratio`.
2. **The row of E2** still gives .46 withheld. With the reach, 4,000 new draws show .809: they cover .939, against .947 for the unclipped fit. All its gates pass, but .809 is near the upper end of .85, and .27 of the draws come from the reach. So E2 is no longer a cell of the ratio alone.
3. **S1 is missing from the row "the old line fails"**, which lists its cells by name. The 5% line shows all of its draws.
4. **"20 laws ... cover at least .89 in each"** agrees with `sim3.txt`. Add the laws of finding 2, or say that the number holds for these 20.
5. **The limit of $v_t$ is stated for static and rule plans only.** It holds for a categorical policy node too, with the numerator in the weight and the sum over the arms, because $g_t/g_{b,t}$ never rises from one visit to the next. One sentence closes this.
6. **Sizing and cost** still give .997 and the CPU-hours of the study without S1, K4 and B1. The text says that the design test computes the probability again. Say the same for the cost.

**A correction to review 9.** My exact numbers for law Q had a mistake in the ratio. The square of the mean was not multiplied by the number of rows. The right shares withheld at 8,000 rows are .9991 and .9986 in place of .9987 and .9981. At 4,000 rows they are .964 and .931. The conclusion does not change.

## Checked, no finding

- **The identity.** I derived $v_t$ again. For a static or rule plan with a right mechanism it is exact, its sign is right, and both limits hold. For a thin group beside a larger one that is clipped later, the numerator is still an upper limit, because the omitted weights of the root mean square and the masses match.
- **`cap3.py`** computes the text on iterated-mean fits: the mass over the rows at risk, the bounded weight with the policy's numerator, the sum over arms with the observed retention, the density ratio at a continuous dose, the omitted weight, the raw zeros alone when there are any, and the sum over later visits.
- **Laws built against the reach, by the library.** Two and three visits with a group that stays on treatment, five folds, 1,000 to 5,000 rows, rare binary outcomes and a lognormal outcome, 150 to 700 draws each. Where the reach adds at least 30 draws they cover .905 to .973. The lowest is the lognormal law with 5,000 rows: .32 added, .905 against .989 for the unclipped fit. On *Stay* with five folds and 4,000 rows .114 are added, and they cover .912 (.950).
- **S1.** Well defined, with power in each gate: control .03, reference .98, no draw shown. The formula of rev 11 shows .69 and makes it red.
- **K4.** Its lines .90 and .915 fit a coverage of .935. The ratio alone makes its share gate red.
- **Hazard fits.** Section 2 now states the limit of .5. C6 and K3 will read it. There is still no hazard prototype.

## Not checked

Hazard, separable and trimmed fits with the reach, continuous doses, and a harmful law with clusters.
