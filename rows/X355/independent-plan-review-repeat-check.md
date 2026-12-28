# X355: check of the repeat of the independent plan review

This checks [the repeat](independent-plan-review-repeat.md) of the independent review against [plan.md](plan.md) rev 6. The library was read at `e5b8b2c1`. Every number below comes from a script that was run for this check, unless it says "read". The fixes were written into a copy of `probes/proto3.py` and `probes/cluster5.py`, and the plan takes both copies.

**Result.** All findings are factually right. Two are overrated, and one is underrated: the tilt formula has a second fault that the report does not name, and it lets a harmful interval through with a correct treatment model. One formula repairs both. It equals the real move of the estimate in every tilt case tried, to the digits shown, except where the first visit's weights add noise.

| finding | their rating | verdict | severity here | evidence |
| --- | --- | --- | --- | --- |
| 3, tilt average | blocker | confirmed, and wider than reported | blocker | their two tilts give .0250 and 0 where rev 6 gives 0 and .0224. If all units that take a level are censored, rev 6 gives $U=0$ on the natural course, the estimate moves by .161, and the interval covers in 48 of 100 while rev 6 shows all 100 |
| T5 text | part of 3 | confirmed | major, text only | line 304 still asks for $U=0$ where the table has .0272 and .0624. The replacement sits in extra columns of line 253 |
| 1a, held cells | major | confirmed for the prototype. The plan's code item 2 is right already | minor for the plan | library: the cell is neither empty nor full. Rev 6's prototype gives $U=0$, the corrected one .243, and the estimate moves by .130 |
| 1b, ratio trim | minor | confirmed. The words of code item 1 also fail on one route | minor | .0067 for a move of .101. The interval is withheld today by `trimmed_ratio_plugin` |
| 7, composed contrasts are not counted | major | confirmed | major for the evidence, no verdict turns | composed contrasts are withheld in 8 samples at 10 clusters and in 2 at 14. The floor of every such contrast is 40 |
| 7, shown-only coverage gate | part of 7 | partly | minor | the arithmetic is right, but this study has no such gate. Its SE ratio does read shown intervals only |
| 2, closed | none | agreed for policies | none | the formula needs one change for a working model over tilts (below) |

## Finding 3: the tilt

### The fault

Rev 6 replaces the treatment that a unit really has by the fitted probabilities. That fails in two ways.

1. **The treatment model does not fit.** This is the report's case, with three or more levels.
2. **A unit at risk holds the level and is censored at the visit.** The level then has no follower, so it counts as empty. But the unit's own prediction enters the term for the treatment model. Rev 6 leaves it out. This needs no third level and no wrong model.

The second case, 1,000 units, 100 samples, two visits, logistic treatment model, everybody who starts late is censored, natural course or a tilt of 2. All intervals read `influence_curve`. The Monte Carlo error of a coverage is at most .05.

| tilt | risk among late starters above the rest | coverage today | shown by rev 6 | shown with the fix |
| --- | --- | --- | --- | --- |
| 1 | 0 | .85 | 100 | 0 |
| 1 | .1 | .77 | 100 | 0 |
| 1 | .2 | .48 | 100 | 0 |
| 2 | .2 | .26 | 0 | 0 |

### The formula

Take visit $k$, a unit $i$ at risk there with positive weight, its treatment history $h_i$, its observed level $A_i$ at the visit, and a level $a$ that no follower holds after $h_i$. $W_{i,k-1}$ is the cumulative weight before any bound or trim. For a fitted tilt with factors $\delta$ and fitted probabilities $\hat\pi$, let $q_{ia}=\delta_a\hat\pi_{ia}/D_i$, $D_i=\sum_b\delta_b\hat\pi_{ib}$ and $r_i=\delta_{A_i}/D_i$. Then

$$s_{ika}=\begin{cases}W_{i,k-1}\,\bigl[\,q_{ia}\,(1-r_i)+1\{A_i=a\}\,r_i\,\bigr] & \text{tilt, fitted treatment model}\\[2pt] W_{i,k-1}\,q_{ia} & \text{policy, rule, label, or tilt with declared probabilities}\end{cases}$$

$$U=\sum_{k}\ \sum_{h}\ \sum_{a\ \text{empty after}\ h}\ \Bigl|\,\frac1n\sum_{i:\,h_i=h,\ \text{at risk at }k} w_i\,s_{ika}\Bigr| .$$

**Where it comes from.** `IPSI` averages $\sum_b q_bQ_b+r\,(Q_A-\sum_b q_bQ_b)$ with weight $W_{k-1}$, plus residuals of followers (`ipsi.py:230` and `:405`). Move $Q_a$ by one unit. The first part moves by $q_a$, the second by $r(1\{A=a\}-q_a)$. No residual moves, because no follower holds $a$.

**Units censored at the visit** are at risk, so they are in the sum. They do not make a level non-empty. One of them can hold the empty level, and that is what the second term is for.

**What may cancel.** The error of the outcome model is taken as one number for each visit, history and level, of at most $\sigma$. Units of the same history and level are therefore added with their signs. Visits, histories and levels have their own errors, so their absolute values are added. Several empty levels after one history are several terms.

**What this does not cover.** The error can differ between covariate groups inside one history and level. For a policy this does not matter, because all its terms are positive. At a fitted tilt it does. In a law with three groups of $W$ and a constant treatment model, the common error moves the estimate by .0006 per unit, and errors of different sign by .0010. This belongs in section 2.6.

**Rounding.** A mean of at most $10^{-12}$ counts as 0. The natural course otherwise leaves values near $10^{-17}$, and the rule for SE = 0 would read them as positive.

### A coefficient of a working model

Each unit has its own loading $\ell_i=(J^{-1}h_{ic}\varphi_{ic})_j$, which is positive for some baseline groups and negative for others. An error common to all of them would cancel, and the third review showed that it must not. The absolute value of each single term is no answer at a tilt, because there the signs come from the treatment that a unit happens to have. So the units with $\ell_i>0$ and those with $\ell_i<0$ get one error each:

$$\text{shift}_j=\sum_c\sigma_c\sum_k\sum_h\sum_a\Bigl(\Bigl|\frac1n\sum_{\ell_i>0}w_i\ell_is_{ika}\Bigr|+\Bigl|\frac1n\sum_{\ell_i<0}w_i\ell_is_{ika}\Bigr|\Bigr).$$

For a mean ($\ell=1$) this is $U\sigma$. Where every $s$ is positive, which is every plan without a fitted tilt, it is exactly rev 6's $\frac1n\sum_iw_i|\ell_i|u_i$ (checked with a random loading: .187955 both ways).

### Against the real move

The real move is the change of the refitted estimate per unit of error, one level at a time, absolute values added. The $B$ of the last column uses the real move.

**The report's law and variants** (2,000 units, no sampling of treatments)

| case | treatment model | tilt at visit 2 | rev 6's $U$ | $U$ | real move | $B$: rev 6, new, move |
| --- | --- | --- | --- | --- | --- | --- |
| the report's first | constant | 1, 4, 2 | 0 | .02500 | .02500 | 0, .98, .98 |
| the report's second | constant | 1, 4, 1.375 | .02245 | 0 | 0 | .85, 0, 0 |
| natural course | constant | 1, 1, 1 | 0 | 0 | 0 | 0, 0, 0 |
| the first two again | logistic | both | 0 | 0 | 0 | 0, 0, 0 |
| two of three levels empty | constant | 1, 4, 2 | .13322 | .13322 | .13322 (.0727 and .0606) | 5.0 for all |
| | constant | 1, .2, 3 | .07782 | .07782 | .07782 | 2.8 for all |
| another empty level in each history | constant | 1, 4, 2 | .04449 | .01470 | .01470 (-.0080 and .0067) | 1.73, .57, .57 |
| unequal weights, 5% of them 0, first tilt 2 | constant | 1, 4, 2 | .00708 | .00236 | .00236 | .19, .06, .06 |
| | constant | 1, 4, 1.375 | .00989 | .00241 | .00241 | .25, .06, .06 |
| unequal weights, two empty | constant | 1, 4, 2 | .09293 | .09293 | .09293 | 3.4 for all |
| declared probabilities | none | 1, 4, 2 | .20000 | .20000 | .20000 | 7.9 for all |
| | none | 1, 4, 1.375 | .15714 | .15714 | .15714 | 5.9 for all |
| level taken, all censored, binary | logistic | .5 | .0185 | .0960 | .0960 | .77, 4.0, 4.0 |
| | logistic | 1 | 0 | .1610 | .1610 | 0, 7.3, 7.3 |
| | logistic | 3 | .1151 | .2935 | .2935 | 5.2, 13.4, 13.4 |

With three levels and random data (1,500 units, a covariate with three values, a tilt of 2 first, one empty level, two, or one in each history) $U$ and the move agree to five decimals in sample. On five folds they differ by at most .0001 (.1471 and .1472). With a logistic treatment model both are 0.

**The plan's tilt table in 2.2**

| plan | treatment model | $U$ | real move |
| --- | --- | --- | --- |
| tilt 2, then treat all | constant, logistic | .2180, .2722 | .2180, .2723 |
| tilt 2, then a policy | constant, logistic | .1308, .1633 | .1308, .1634 |
| a policy, then tilt 2 | constant, logistic | .0624, 0 | .0624, 0 |
| tilt .5, 1, 2 and 100 at both visits | constant | .0210, 0, .0272, .0053 | -.0210, 0, .0272, .0053 |
| the same | logistic | 0 | 0 |
| tilt .2, then 20, empty by chance, 12 samples | declared, true | .1709, .0833 | .1832, .0868 |
| tilt .2, then 5 | declared, true | .0694, .0116 | .0744, .0130 |
| tilt 1, then 1 | declared, true | .0047, 0 | .0050, 0 |
| tilt 5, then 5 | declared, true | .0042, .0007 | .0045, .0007 |

Every $U$ is the one that rev 6 gives. For two levels without a censored holder of the empty level the two formulas are the same, since all units of a history then have the same level and the sign of $1-r$ is the same for all.
One note on the script: `tiltm.py` shows a move of 0 for "tilt 2, then treat all" when it is run with the `uw.py` of the earlier check. The library drops the constant treatment column there, so the script must also move the history (0,). With that it gives the plan's .2180 and .2723.

**Noise.** Three levels, all possible, empty by chance, 300 units, 12 samples per row, a learner that returns the truth. The observed treatments now enter $U$, and they enter the estimate in the same way.

| factors at visit 2 | rev 6's $U$ | $U$ | real move | withheld: rev 6, new, by the move |
| --- | --- | --- | --- | --- |
| 1, 1, 20 | .0939 | .0939 | .0912 | 12, 12, 12 |
| 1, 6, 2 | .0002 | .0011 | .0015 | 0, 0, 0 |
| 1, .2, 1 | .0007 | .0020 | .0023 | 0, 0, 0 |
| 1, 1, 1 | 0 | 0 | .0010 | 0, 0, 0 |

So the new formula costs no interval here and is closer to the move.

**A working model over tilts.** `IPSI(msm=)` accepts it. Terms: one, $z$ (the regimen), $W$, $z:W$. 1,500 units, constant treatment model. "Common" moves the outcome model equally in both groups of $W$, "opposite" adds the absolute moves of the two groups.

| case | term | shift | common | opposite | absolute value of each unit |
| --- | --- | --- | --- | --- | --- |
| one tilt and the natural course, identity | $z$ | .00232 | .00232 | .00232 | .01728 |
| | $z:W$ | .00351 | .00351 | .00351 | .02535 |
| the same, logit | $z$ | .01492 | .01492 | .01492 | .11091 |
| | $z:W$ | .02036 | .02036 | .02036 | .14790 |
| two empty levels, identity | $z:W$ | .15049 | .04805 | .15049 | .15049 |
| two tilts, identity | $W$ | .07789 | .01418 | .07789 | .11172 |
| | $z:W$ | .08140 | .01770 | .07903 | .13707 |

The shift is the move under opposite errors. In the last row it is a little larger, because two regimens share a history and their parts cancel a little, which the plan already states for contrasts. The absolute value of each unit would overstate the shift by a factor of up to seven. The policy case of the earlier check still agrees (shift .752, move .750, identity link).

## Finding 1a: held cells on the hazard paths

The library reads a cell as held from everyone at risk with the observed prefix and positive weight (`_held_cells`, `hazard.py:2834` on). At risk there means uncensored at the visit and without an event before it (`event_indicators`). Rev 6's prototype read the followers of the policy. It also fitted its stand-in survival model on the followers, where the library's hazards use everyone at risk. Both are corrected. Followers now decide only whether a history has support.

| law | rev 6's prototype | corrected | real move |
| --- | --- | --- | --- |
| the report's example, one follower, with an event | $U=0$, $B=0$ | $U=.243$, $B=6.9$ | .130 when both missing levels move, .103 when only A2 = 1 does |
| fourth review, finding 3: all holders have the event, smooth learner | 0 | 0 | 0 |

The interval of the report's example reads `influence_curve` and must go, as the report says. The numbers differ from theirs (.183 and 2.75) because they counted only A2 = 1, and because outcomes were drawn here with another seed.

**Something new, minor.** $U$ is larger than the move there because the plan uses the *initial* hazards. The one follower has a weight of 250, and the targeting pulls the survival of that path down. With 5 and 20 followers who all have the event the initial hazards give .210 and .111, and the move is .002 and 0. The other direction exists on paper: in one law the initial survival gave .013 and the targeted one .128, but the estimate did not move there either. In the ten settings tried, no interval was shown that a move would have withheld. This goes in section 2.6 and needs no change of the rule.

## Finding 1b: ratio trim

Confirmed: with `ratio_trim=.95` $U$ was .0067 for a move of .101. Corrected, seeds 0 to 2:

| fit | $U$ rev 6 | $U$ | real move |
| --- | --- | --- | --- |
| `LTMLE`, interaction in the earlier regression | .0067, .0068, .0051 | .0992, .0992, .0940 | .1007, .0998, .0941 |
| `SDR`, the same | the same | the same | .1000, .1000, .0941 |
| `LTMLE`, main effects | the same | the same | .019, .019, .015 (safe side, as for a bound) |
| five folds, `LTMLE` with the interaction, `SDR` | .0066, .1033 | .1033, .1033 | .1006, .1000 |

**Code item 1 would go wrong on one route.** It corrects the stored clever weight with the ratio of two cumulative products. On a cross-fitted `SDR` fit the stored weight and the stored products are not trimmed alike, and that recipe gave $U=1.62$, which is no share. The safe way does not use the stored weight: followers through $k-1$, times the product of the plan's densities at the observed levels, over the untrimmed cumulative probability of the draw's mechanism. The table uses it.

## Finding 7: the count of the clustered study

`cluster5.py` now goes through `estimands()` of the study, calls `compose()` for a contrast that the fit does not report, and judges each estimate by its own standard error. It adds only the shifts of the regimens that the estimate names.

**100 samples per design, size pattern and number of clusters**, five designs, four fits. One sample can appear in several columns.

| clusters | samples with an empty history, of 1,000 | samples with a withheld mean | contrast against `never` | composed contrast against `always` | largest $B$ of a composed contrast |
| --- | --- | --- | --- | --- | --- |
| 10 | 59 | 11 | 3 | 8 | .88 |
| 14 | 11 | 0 | 0 | 2 | .69 |
| 16 | 9 | 0 | 0 | 0 | .47 |
| 20 | 1 | 0 | 0 | 0 | .27 |

By design, composed contrasts: 10 clusters, `censored_competing` 4 samples, `censored_survival` 2, `censored_end` 1, `none_survival` 1, `none_competing` 0. 14 clusters, unequal: `censored_survival` 1 and `none_survival` 1, both on "stochastic vs always" at horizon 3. So the plan's row "14, 16, 20: none" is wrong at 14. Counted as fits times estimates, 57 are flagged, and 16 of these are withheld today by the truncation status.

**Against the floors.** The floor of `stochastic_contrast` is 40 in all six designs and both estimators (`point-floors.csv`). No withheld contrast is at or above a floor, so none can turn a licensed cell.

**The means needed a closer look.** The floor of the stochastic mean is 16 for `none_survival` and `none_competing` in sample, and the coverage margin of the tightest passing cell there is only 22 draws of 8,000 (.28%). A hundred samples cannot exclude that. So all 8,000 registered draws were run at 16 clusters, both size patterns:

| design | empty histories, of 16,000 | newly withheld per passing cell, of 8,000 | tightest passing cell it touches: lower end of coverage, before and after (bound .90) |
| --- | --- | --- | --- |
| `none_survival` | 55 | 1 to 3 | .9060 and .9056 |
| `none_competing` | 55 | 1 | .9029 and .9027 |

Every passing cell keeps its verdict on coverage when each loss counts as a miss. The floor of 16 stands at its lowest count. The cells from 15 clusters down for `none_end`, with margins from .14% of the draws on, had no empty history in the plan's samples, and the manifest must run all their draws.

**The shown-only gate.** The arithmetic is right: 1,938 of 2,000 gives [.9576, .9781] and 1,938 of 1,995 gives [.9604, .9802]. But the rule with the band [.92, .98] (`few_cluster_floor.py:754`) chooses between candidate references in other few-cluster studies (`few_cluster_floor_tmle` and `_ltmle`). `few_cluster_longitudinal_designs` decides in `few_cluster_sequential.py` by coverage over all draws, bias over all kept draws, and two ratios of standard errors over the *shown* draws. A withheld interval leaves those ratios. So a count of misses alone does not replay every gate, and that part of the finding stands.

**Wording for section 5:**

> Each registered study is replayed by its own gates. The manifest lists the estimates that the study declares, including those it composes after the fit, and judges each by its own standard error. It takes every registered draw with an empty history, up to the draws at which the cell was decided. The newly withheld intervals are then marked as withheld in the study's rows, and the study's own decision function is run again, so that each gate has its own denominator: coverage over all draws counts them as misses, and gates that read shown intervals only lose them. An interval that is withheld today is not counted again. The row stops, and the coordinator is told, if a verdict, a floor or a licensed cell turns, or if a draw that could turn one cannot be replayed. Otherwise the result stands, with a row in `tests/canonical/recorded-before.md` where any draw changes. New warnings are counted in the same run, on every draw where the study counts unexpected warnings.

## Do other numbers of the plan change?

No. Rev 6's prototype and the corrected one were run on the same fits. The largest difference of $B$ was 0, and no decision changed.

| script | fits compared |
| --- | --- |
| `cost5.py` laws, n = 300, 3 to 5 visits, two policies | 24 iterated mean, 24 hazard |
| `harm5.py`, both laws | 16 iterated mean, 16 hazard |
| `horizon5.py`, three levels, `crossfit_overfitting:k5`, two draws, both arms | 4 |

None of them has a tilt or a trim. In the hazard laws the policy gives both levels a positive chance at the first visit, so there the followers are the units at risk.

## Edits to plan.md

| place | edit |
| --- | --- |
| head | Rev 7, with one sentence on this check |
| 2.2, "The missing mass of a unit" | $u_i$ is kept for plans without a fitted tilt. Say that $U$ sums over visits, histories and empty levels, and refer to $s_{ika}$ |
| 2.2, line 91 | "A trimmed ratio is undone in the same way" becomes "On a fit with `ratio_trim=` the weight is formed again from the plan's densities and the untrimmed probabilities" |
| 2.2, "A coefficient of a working model" | the formula with the two signs of the loading. "Without a fitted tilt this is the mean of $\lvert\ell_i\rvert u_i$" |
| 2.2, table of visits | "tilt node, fitted treatment model: $s_{ika}$ below, which reads the unit's own level" |
| 2.2, "What a tilt visit adds" | replace the formula and the sentence in brackets by the formula of this check, with the paragraphs "Where it comes from", "Units censored at the visit" and "What may cancel". Add to the table the report's two rows, the row with two empty levels and the row "level taken, all censored" |
| 2.6 | three limits: an error that differs between covariate groups inside one history at a fitted tilt; the initial hazards when few followers have large weights; and that $U$ of a tilt reads the observed treatments |
| 2a, line 253 | cut the row "rule node after a draw" back to two columns: "in the history like a drawn node: T5". Move the rest to T5 |
| 3, code item 1 | returns for each visit the history key of each unit and one signed column per empty level (one summed column where all terms are positive). One function forms the sum with a loading and drops means of at most $10^{-12}$. With a trim the weight is followers times densities over the untrimmed cumulative probability of the draw's mechanism, not the stored clever weight. "`cells_steps`, `raw`, `tilt_signed` and `shift` are the model" |
| 3, code item 2 | add: "`empty` and `full` count everyone at risk with the observed prefix. Followers decide only whether a history has holders" |
| 3, code items 4 and 5 | the array by history and level lives until the working model's shifts are formed. "Its absolute value times the unit's missing mass" becomes the sum over the two signs of the loading |
| 4 | the tests below |
| 5 | the stopping rule and the manifest in the wording above. The table row at 14 clusters: 2 samples lose a composed contrast. The last paragraph: floors of 40 for contrasts, and the 8,000 draws at 16 clusters |
| 13 and 14, tilt rows | "replaced in rev 7, see section 15" |
| new 15 | the table of this check with the answers |
| probes | replace `proto3.py` and `cluster5.py` by the corrected copies, add the comparison scripts of this check, and update `results.md` |

**Tests**

| test | content | mutation that must fail |
| --- | --- | --- |
| T2, add | `ratio_trim=.95` that binds, in sample and on five folds, `LTMLE` and `SDR`: $U$ near .10, against the move, and the status stays `trimmed_ratio_plugin` by its precedence as decided in code 5 | the stored cumulative product; the stored clever weight on five folds |
| T2, add | the report's law with one follower who has the event: the cell flags equal `HazardInputs.empty` and `full`, and the interval is withheld | count the followers for the held cells |
| T5, replace | keep the first three cases and the mixed node. Then every row of the tilt table against the move, the report's two tilts with $U=.0250$ (withheld) and $U=0$ (shown), two of three levels empty, another empty level in each history, unequal weights, declared probabilities, and the level whose holders are all censored on the natural course ($U=.161$). The natural course with every holder uncensored: 0. Delete "Tilts at every visit ... and a policy followed by a tilt: $U=0$" | the fitted probabilities in place of the observed level; leave out $1\{A_i=a\}r_i$; the absolute value of each unit; one absolute value over all histories or levels; the net term for declared probabilities; and the present ones |
| T8a, add | `IPSI(msm=)`, one tilt and the natural course, two groups of $W$: the shift of $z:W$ is .00351, and .150 with two empty levels, against refits with an error in one group at a time | the absolute value of each unit (.025); one sum over both signs of the loading (.048) |

The precedence in T2 needs one word from the author: code item 5 places the new status just before `truncated_cumulative_plugin`. If that is also before `trimmed_ratio_plugin`, the new reason shows. Both withhold the interval, so either order is sound, and the test must name the one chosen.

## Statement

**On the substance nothing is open once these edits are taken unchanged.** The formula, the held cells, the weight under a trim and the count were run here against refitted estimates and the study's own draws, and not only proposed. No blocker or major would be left.

**By the project's own rules one short repeat is still due, and the hold stays until it is done.** `guide/early-challenge.md` asks for a repeat when a fix changes the theory or a label, and `guide/process.md` asks that it runs in a session that did not write the fix. The tilt formula changes both, it was written here, and nobody else has read it. The repeat is narrow: the formula and its working-model form, code item 1, T5 and the wording of section 5, with a rerun of the comparison scripts. It does not reopen anything else. If it finds no blocker, that session deletes the hold and code can start. The independent review of the finished change stays as planned.

A formula that differs from the one above, or a manifest in which a verdict, a floor or a licensed cell turns, needs more than that.

## Not checked

No test suite was run and no study was regenerated. The production code does not exist. The hazard prototype uses a stand-in survival model. At 16 clusters only the coverage gate was replayed, for the two designs named. Repeats, imputations and `isotonic=True` were not run with a tilt.
