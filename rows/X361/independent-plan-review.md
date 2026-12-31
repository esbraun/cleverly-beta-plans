# X361 independent plan review

**Verdict: amend then implement.** 1 blocker, 1 major, 4 minor. The amendment is a narrower scope, not a new method.

Read: [plan rev 1](plan.md) at plans `f3c12e4e`, against cleverly-tmle `f692d5fe` (main, the plan's own base). Scripts and
outputs: [independent-review](independent-review/). Reviewed on assumption A; the owner has not answered the direction yet.

The defect is real, and the repair is right for fits without cross-fitting. The plan also applies it to cross-fitted
fits, which are the default. It never measured those, and they do not undercover.

## Findings

### 1. Blocker: the rule reaches cross-fitted fits, where the defect does not occur

`DRTMLE()` cross-fits with ten folds and foldwise reductions. Fold k's reductions then train without fold k. The plan's
decision does not read this (§1 "Apply to", §2 "Keep the fixed rule across ... folds"). Every coverage number in the plan is
in sample; its foldwise evidence is single fits compared with the empty guard. [scope.md](scope.md) already said of the
cross-fitted tree fits: "Their coverage was not measured."

**Derivation.** Take a reduction with d free cells, trained on about n rows. Its noise has squared norm of order d/n. The
correction multiplies it by an outcome residual on the same rows, and the fitted noise and that residual share their errors. The
sum of d such products is of order d/n in the estimate, so d/√n in standard errors. The plan's own in-sample grid follows
this (`gr2`, declared, SE over spread):

| d | n | d/√n | d/n | SE/SD |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 1000 | 0.63 | .020 | .944 |
| 50 | 4000 | 0.79 | .0125 | .856 |
| 50 | 1000 | 1.58 | .050 | .639 |
| 100 | 4000 | 1.58 | .025 | .715 |
| 50 | 500 | 2.24 | .100 | .550 |
| 100 | 1000 | 3.16 | .100 | .439 |

With foldwise reductions the noise is independent of the row's own error, so the shared-error term has mean zero.

**Measurement** ([crossfit.py](independent-review/crossfit.py), [output](independent-review/crossfit.txt)). Wrong main-effects outcome
model, correct logistic mechanism, estimated, binary outcome, n = 1000, ten folds. r100 and q100 put 100 pieces in the `gr2` and `qr` slot;
t40 uses trees with 40 rows a leaf in all three. In sample and cross-fitted fits of law `two` share their seeds.

| fit, law | slot | draws | ATE coverage (MC SE) | SE/SD | read `supported` |
| --- | --- | ---: | ---: | ---: | ---: |
| in sample, `two` | r100 | 100 | **.520** (.050) | .391 | 84 |
| in sample, `two` | q100 | 100 | **.770** (.042) | .641 | 84 |
| in sample, `two` | t40 | 100 | **.700** (.046) | .543 | 0 |
| foldwise, `two` | r100 | 110 | .973 (.016) | 1.100 | 109 |
| foldwise, `two` | q100 | 110 | .973 (.016) | 1.078 | 109 |
| foldwise, `two` | t40 | 110 | 1.000 (.010) | 1.289 | 110 |
| foldwise, `strong` | r100 | 60 | .967 (.023) | 1.029 | 60 |
| foldwise, `strong` | t40 | 60 | .967 (.023) | 1.146 | 60 |
| foldwise, `two`, declared | r100 | 60 | .983 (.017) | 1.056 | 0 |
| foldwise, `two`, declared | t40 | 60 | 1.000 (.013) | 1.309 | 0 |

For a coverage near 1 the error shown uses a variance of at least .01. The two arm means cover .917 or more in every cross-fitted cell. This is a screen on two laws at one size, not a
certificate. It is enough to say that the measured S1 is an in-sample defect.

**It also contradicts registered evidence.** `ate__spline_qr` of `drtmle-foldwise` (cross-fitted, 1,200 draws, n = 3000) passes with
coverage .9458 and SE ratio .9774. The plan takes the label from exactly that setting, because its spline has more than four
coefficients, while it draws the line at four so that the registered cubic stays.

**And the library's policy.** `docs/architecture-invariants.md`, "Support labels do not track nuisance learners", allows a label to read
a learner as a theorem's condition, "a Donsker class for an in-sample fit", with its dimension. In sample the width test
is such a condition. Under foldwise reductions no entropy condition of that kind is needed, so the same test would grade the user's learner.
`guide/science.md`, nuisance standard point 2, says the same. The plan does not discuss either.

**Smallest fix tried** ([smallest_fix.py](independent-review/smallest_fix.py)): return "not flexible" when `estimator._foldwise(data)` is true.
The default fit and the registered spline fit then keep their guard and label; in-sample fits switch as planned. No registered label moves.
Keep the known limit that a flexible `gr2` biased the one-wrong ATE in a cross-fitted study cell as text on the method page, where it is now.

`reduced_crossfit="pooled"` needs its own line in the plan. Two flexible settings cover .967 of 60 draws each ([output](independent-review/crossfit.txt)),
which is too few to settle it, and pooled reductions have a measured leak. Exempt it only with at least 200 draws a setting; otherwise keep the rule there and
say it is caution.

### 2. Major: the price leaves out the default fit, and the owner has not been told

`DRTMLE()` with no arguments reads `supported` today with estimated probabilities (row D11): its classification has the same row
and key as the tree fit above, 110 of 110 `supported` ([default_label.py](independent-review/default_label.py)). The default fit itself was not run to the end: one at n = 1000 took more than four minutes. Under rev 1 all three of its slots are
flexible, since an unset slot is the default ensemble. So the default fit would lose `supported` everywhere, and the default fit with declared
probabilities would become plain TMLE. §1 has one sentence on default ensembles and does not draw this conclusion. "167 of 333 labels"
describes a designed menu of in-sample fits.

The question to the owner says "be careful only with flexible ones" and "simple helpers keep today's narrower intervals". It does not
say that the defaults count as flexible. With finding 1 fixed this falls away for cross-fitted fits, and the question should add: only fits without
cross-fitting change; the default does not. If the scope stays as in rev 1, the owner must be asked again with this price.
Fix: state the default's outcome for `cross_fit=True` and `False`, declared and estimated, in §1.

### 3. Minor: four coefficients is acceptable as caution in sample, but the reason needs rewriting

- A fixed number of coefficients is a sound form. Then d/√n goes to zero, and the argument is the ordinary one for a parametric
  regression. The value four is not derived, as the plan says.
- The evidence does not single out four. Over the grid's nine cells a width, hits of 900 for 4, 5, 10, 20, 50 and 100 pieces are 856, 861, 857,
  851, 794, 716 declared and 861, 857, 858, 855, 790, 694 estimated. Say plainly that 5 to 20 pieces lose their label or
  their guard without a measured fault at n of 500 or more.
- §2 rejects 50d ≤ m for the right reason but understates it: the error grows like d/√n, so a d/n rule fails more as n
  grows. The 50-piece `gr2` cell at n = 4000 passes that rule and covers .90, SE/SD .856.
- Simple fits hold on harder inputs of this review ([simple.txt](independent-review/simple.txt), declared, in sample, 200 draws a cell): the cubic covers .930 and
  .960 with an almost constant outcome prediction (n = 500, 1000), .930 and .945 with few treated, .960 and .940 in a 1:1 trial. Plain
  TMLE covers .950 to .975 on the same draws. Monte Carlo SE .015.

**Were the limits fixed before the draws?** The files are consistent with it: `second.md` step 5 states the candidate before the grid, and `grid.py` has cells on
both sides of the line. It cannot be proved, because rule, scripts and results came in one commit. It does not matter here: the grid shows
no difference between 4 and 20, so nobody could have picked four from it. The earlier cubic pilot was known, and the plan says so.

### 4. Minor: one-coefficient learners read as flexible

`Ridge`, `LassoCV` and the dummy learners are in the library's Donsker list and fit at most two coefficients on one column. Test I accepts
exact `LinearRegression`, `LogisticRegression` and `GLM` only, so they fail ([smallest_fix.txt](independent-review/smallest_fix.txt)). Accept every class for which `donsker` and
`design_columns` give an answer without a lower bound, and let Test II decide. That also removes most of the list of allowed settings.

### 5. Minor: much of §3 can go

With foldwise fits out of scope, the pooled sentinel, the foldwise question in `point_fit_floor_family` and the two-floor table matter only for the
fits that still switch. Recheck each, and drop what no longer has a route.

### 6. Minor: tests

Add a cross-fitted control: the default fit, and the registered spline setting, keep guard, arrays and label. A mutation that drops the
foldwise exemption must fail it.

## Claims checked

| claim | verdict |
| --- | --- |
| declared flexible fits go from .906 to .950 | reproduced from the committed draws: 4,079 and 4,275 of 4,500 |
| estimated fits: 4,054 hits, 2,771 supported readings | reproduced |
| ordinary TMLE at n = 500 and 4000 | reproduced: 2,862 of 2,993 and 2,851 of 3,000 |
| the S1 itself | confirmed on fresh seeds, estimated probabilities: 52 of 100 cover with r100 |
| ordinary TMLE is valid with a true declaration and any outcome model | derived independently: P U_a(q) = ψ_a for every fixed q. Agrees with §2 and `theorem.md` |
| joint curves, weights, clusters, strata in §2 | no finding |
| dropping corrections with estimated probabilities has no justification | agree |
| code anchors | about 30 opened, all at the stated place; the rest not opened |
| one study label moves, no number does | right for rev 1 by its mapping. With finding 1 fixed, none moves. The mapping of all 250 studies was not repeated |
| the remaining routes of §2a | outputs read, not rerun |

## Open questions of §9

Four coefficients: accept in sample, as caution. A passed score does not restore a label: agree. A wrong declaration has no protection: agree.
