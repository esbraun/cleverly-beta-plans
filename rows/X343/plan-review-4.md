# X343 plan review 4 (repeat, on rev 4)

**Verdict: implement.** The blocker of review 3 is closed. The cap brings back the rule in the fits that review 3 named, and the fits it still shows cover about as well as the rest. The new leading set loses no good interval in my runs, and the misses it adds are small. The text of section 2.2 gives the numbers of the code. The minors below are corrections of text, and none needs a new probe or another review.

Read: plan rev 4 at plans main `924eddf4`, with the difference from `99f3845f`; code at cleverly-tmle `018cb821`. Findings: 0 blockers, 0 majors, 5 minors, 1 nit.

The rule was run as `share2` of the row's `probes/sim.py`, at the .9 share. An entry such as 81: .877 is a count of fits and the coverage of their 95% intervals. The Monte Carlo error (MCE) of a coverage is .035 for 80 fits at .88, and .02 for 200 at .93. My scripts were scratch and are deleted; the laws are given in full.

## Findings of review 3

| finding | state | evidence |
| --- | --- | --- |
| 1 blocker, early risk excuses a silent late node | closed | nine early-risk laws below. No varying fit was withheld in 2,761. What remains is a matter of wording (finding 1) |
| 2 major, `ipsi_dose` | closed | the cell's law, 1,500 draws: silent 339 of 339 withheld, varying 0 of 693, either way 0 of 468; kept 1,161: .995 |
| 3 major, text against code | closed | I wrote the rule from section 2.2 alone and ran it beside the code on 334 combinations: end-of-study, many terms, weights, survival, 20 hazard nodes, `IPSI`, blip. The largest difference of $s$ is 6e-17, and no decision differs. One formula can still be misread (finding 3) |
| 4 major, decision gates | closed | recomputed below |
| 5 minor, netting inside a node | closed | 2.2, "Net of what varies" |
| 6 minor, cost table | closed | the two rows agree with results, section 3 |
| 7 minor, size condition for the parts | closed | 2.2 says that it does not apply, and why |
| 8 minor, laws of two tests | closed | SD 1 with two decimals: 0 of 184 withheld on a lognormal modifier of log SD 1.5 |
| 9 nit, 40 high doses | closed | 35% to 46%, up to .90 |

## Verified claims

| claim | verdict |
| --- | --- |
| 2.3: 1,797, 1,000, 645 of 672 and 98 of 146 silent; 3,849, 2,000, 819 and 854 varying | the sums of results, section 7, are right, and so are 3,442 of 3,469 and 6,668 |
| `point_group`, `msm-low5@24`, 1,000 draws | reproduced: 274 of 274 and 0 of 726, .819 today and .999 kept |
| `survival_late`, 1,000 draws | 532 of 579 silent withheld, 0 of 407 varying. Of the 47 silent fits shown, 46 covered |
| 2a, 3 (i): the shown silent fits | 400 draws of each law, whose seeds overlap the plan's: 46 of 67 and 25 of 43 withheld; 19 of 21 and 17 of 18 of the rest covered |
| `clustered_dose` and `weighted_dose` pass, probed only as `LTMLE` | right also as point fits, 1,500 draws each. Pairs of rows with a shared normal effect on the outcome, correlation .2, .5 and .9: today .789, .807, .767; kept .996, .999, .999. Weights of log SD .5: .790 and .974. All 1,630 silent fits withheld, none of 4,370 varying |
| the rule under cross-fitting | five folds, 400 draws: `low@40` 116: .345 withheld, 284: .993 kept; `k40` 152: .770 and 248: .988; no regimen coefficient withheld |
| sections 1, 2.4, 2.5 and 2a against the results | every number I sampled agrees, but for findings 4 and 6 |
| gates: 9,461 and 9,442 of 10,000 | right for the exact two-sided 99% interval: pass .964 at .950 and at .940 |
| silent limit .98 at 1,600; varying limit 1% at 8,500 | 18 and 61 misses allowed. After 2 misses in a pilot of 800 the pass is .993, after 15 in 4,250 it is .996 |
| `survival_early`, limit .45 | about 640 silent fits in 4,000 need 321 withheld. The pass is above .999 at 61 of 88, also averaged over the error of that rate, and below 1e-30 at 12 of 44. So the cell passes with the cap and fails without it |
| the other cells of the joint probability | `loss_terms` 202, `loss_nodes` 165 and `loss_confounded` 9 of 2,000 allowed; each passes above .99 at the probe rates. The 14 coverage and control gates pass jointly above .99 |
| the floor of silent fits | right: 24 doses of mean risk .0625 give 21% to 22%, 40 doses, of which 20 follow a regimen, 27%, `survival_early` 17% in 500 fits |
| budget | right in size: .094 s for a five-fold fit of the group and dose laws, .27 s with ten modifiers |

## The cap on other laws

`LTMLE(msm=)` or the hazard fit, survival, two nodes, 1,000 rows, never and always, the coefficient of the modifier, as `lt-early` and `haz-early` of the probes. 500 draws; the last two laws 400. The law gives the thin rows, then the node risks in the group / elsewhere.

| law | shown today | silent: withheld | silent and shown | kept in all |
| --- | --- | --- | --- | --- |
| 60; .5 / .1; .1 / .2 | 500: .952 | 87 of 98 | 11: 1.000 | 413: .959 |
| hazard, 40; .3 / .05; .1 / .1 | 500: .958 | 65 of 113 | 48: .979 | 435: .977 |
| hazard, 24; .5 / .1; .15 / .15 | 499: .950 | 73 of 195 | 122: .959 | 426: .955 |
| 24; .3 / .05; .1 / .1 | 498: .908 | 59 of 210 | 151: .947 | 439: .941 |
| 24; .5 / .1; .1 / .1 | 500: .912 | 27 of 270 | 243: .930 | 473: .920 |
| 12; .5 / .1; .1 / .1 | 476: .903 | 18 of 356 | 338: .911 | 458: .919 |
| 100; .3 / .05; .05 / .05 | 500: .948 | 6 of 87 | 81: .877 | 494: .947 |
| 100; .1 / .02; .03 / .03 | 399: .935 | 19 of 96 | 77: .961 | 380: .966 |
| 150; .3 / .05; .03 / .03 | 399: .957 | 0 of 85 | 85: .918 | 399: .957 |

No varying fit was withheld on any of them. On the law that opened the blocker the rule withheld 1 silent fit of 82 in review 3; it now withholds 37 of 58 (plan) and 25 of 43 (here). The fits that remain are those whose early events carry most of the variance, and the interval is near its level for them.

## Minors

1. **Section 2a, 3 (i), gives the rate of its two laws as if it held in general.** "The cap withholds about two thirds of these fits" holds on the two laws named. On the nine above the share runs from 0 to 89%, and it is lowest for a group of 12 (18 of 356) and for groups of 100 and more. The size of the miss follows from the rule. The credit is at most $2D$, so a fit is shown while $S < 2D + .11\,n^2\hat V$. With $m$ equal early events, $D$ is $n^2\hat V/\sqrt m$. The missing share can then reach .44 at 9 events, .34 at 25 and .24 at 100, where a normal interval covers .86, .89 and .91.
   **Fix.** Write that the rate depends on the law, from none to nine tenths, and name the largest share that can go unseen. Put the same sentence in the docs line that (i) promises. Leave the rule alone: without the noise term it withholds 30 of 100 good hazard fits (results, section 7).

2. **The .8 adds a miss that 2a, 3 does not name.** A few rows with slightly smaller loadings and another risk now speak for the group above them. Law: `LTMLE(msm=)`, model 1, d, v, no effect of the regimen, risk .3 elsewhere, 400 draws.

   | thin rows | shown today | withheld by the .9 alone | withheld by rev 4 | first group silent, and shown |
   | --- | --- | --- | --- | --- |
   | 80 at v = 1, risk .03; 14 at .82, risk .5; n = 1,000 | 396: .929 | 45: .867 | 0 | 111: .874 |
   | 40 at 1, risk .05; 6 at .82, risk .5; n = 600 | 373: .981 | 52: .962 | 0 | 104: .952 |
   | 24 at 1, risk .05; 8 at .82, risk .5; n = 600 | 385: .961 | 18: .833 | 0 | 206: .937 |
   | 30 at 1, risk .05; 30 at .75, risk .5; n = 600 | 400: .953 | 0 | 0 | 184: .951 |

   The harm is small, for two reasons. The rows the .8 adds hold less than a tenth of the side's $\sum \ell^2$, so they are few. And when an event falls there, its own variance enters $\hat V$. The .8 stays the better choice, because the .9 alone fails the varying gate of `point_group` (25 of 1,848).
   **Fix.** Add it to 2a, 3 as a named miss, with a test that pins it like the others.

3. **Two points of 2.2 can still be read in more than one way.** (a) For the hazard fit $\eta^s$ is "the part times $\eta/\ell$", but the part is defined just before as a term "times $w_i h_{ic} H_{ic}$". Read so, the weights enter twice. The code sums $h$ times the projected term over the cells, and divides by the same sum with the whole term. (b) $\sigma_G^2$ holds an average over the entries of another value. A survival or hazard node without any event has no such entry, and the text gives no value. The code takes $\hat\sigma_t^2$ (`vb` in `sim.py`).
   **Fix.** (a) Write $\eta^s = \eta \cdot \sum_c h_{ic}H_{ic}\,\tilde\varphi_{ic} / \sum_c h_{ic}H_{ic}\,\varphi_{ic}^\top g$, with $\tilde\varphi_{ic}$ the silent part of $\varphi_{ic}^\top g$. (b) Add "or $\hat\sigma_t^2$ alone when the block has one value". Give the hand test of section 4 a block with one value.

4. **The last row of 2.5 is too wide.** It says that with 24 rows and more, on the other laws, the kept intervals cover .93 to 1.00. Results, section 3, has .898 (98 fits, four nodes, 80 rows) and 4 of 7 (hazard, eight nodes, 24 rows). Section 6 has .914 (81 fits, 200 rows of risk .5%). The first is named in section 1 and in 2a, the second only by its withheld part.
   **Fix.** Name the three as exceptions in the row.

5. **`clustered_dose` does not state the size of its outcome effect.** The table says "12 clusters that share an outcome effect", and no probe had one: `low@24-cl` pairs rows with independent outcomes. The cell passes at every correlation I tried, so this is a gap in the law's definition and no risk to the run.
   **Fix.** State it, for example a normal effect with correlation .5 on the scale of the outcome's threshold, which leaves the risks as they are.

## Nit

6. Three small numbers. Results, section 3, gives .575 for 7 fits, which should be .571. The figures 25 of 1,848 and "20% of the dose fits whose only event sits in the lowest quarter" of 2.4 are not in the results file. In 2.3 and 2a, 3 (e) the either-way fits read as fits where only unmixed paths have an event. The 336 of the table also hold fits that vary only in the lowest quarter of the doses. All 53 that were withheld come from the model with the interaction, and none of 468 in the model of the study cell.

## Checks with no finding

- **The .8 and good intervals:** a rounded normal outcome on a lognormal modifier of log SD 1.5, 200 draws. SD 1 in whole numbers: 6 of 185 withheld, 7 with the .9 alone. SD 3 in whole numbers: 2 and 2. SD 1 with one decimal, log SD 1: 0 and 0.
- **The .8 on treatment paths, blips and hazards:** no varying fit was withheld and no silent one-node fit was shown on the study laws.
- **Order of the sides:** turning the sign of the combination changes no share.
- **Can each gate fail when its part of the rule is wrong?** Yes for the cap (`survival_early`), the .8 (`point_group`, varying gate: 25 of 1,848 is above the limit), the parts (`loss_terms`), the netting (`loss_nodes`) and the weights in the loading (`loss_confounded`). The rates for the last three are those of the plan and its results, not rerun here.

Not run: the score route, two causes with a high early risk, the study cells with declared treatment probabilities, and `loss_*` with five folds.

## Remediation in plan rev 5

All six are adopted as text. No rule, cut, law or gate moved, so no further repeat is due.

| finding | answer |
| --- | --- |
| 1 | 2a, 3 (i) gives the range over laws and the largest share that can go unseen |
| 2 | 2a, 3 (j), with a pinning test |
| 3 | 2.2 has the formula of the silent part and the case of a block with one value; the hand test has such a block |
| 4 | 2.5 names the three exceptions |
| 5 | `clustered_dose` states a normal effect with correlation .5 on the threshold scale |
| 6 | the .571, the two figures in the results file, and the either-way class are corrected |
