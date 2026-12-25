# X338: second repeat plan review (of plan rev 3)

**Verdict: amend then implement.** Blockers 0, major 2, minor 5, nit 1.

Read at plans commit `43a3f3569ca10856256e1fca09f72044bc4b8807`, against cleverly-tmle `482e8188` in `/tmp/w319`. Both majors are bounded edits of sections 3, 5 and 6. They do not change the rule, and neither needs another full plan review.

Commands ran with `PYTHONPATH=/tmp/w319/src` and the project's venv. Small runs: at 60 to 80 draws a coverage has a Monte Carlo error of .03 to .05, at 300 to 450 draws about .01 to .015.

## The earlier findings

| # | finding | state |
| --- | --- | --- |
| 1 | cell D passes with no clipping | closed. Every control has a reference with its own gate, and D is not gated. The claim should say so (finding 5) |
| 2 | cell E is expected to be red | closed. E reports, and the claim leaves out the 5% line |
| 3 | reading of a red S | closed as written, but the paired gate that replaced it cannot go red (finding 1) |
| 4 | the blip cells have no law | closed. Law H's truth is the parameter (checks below) |
| 5 | the loading of source 1 | closed for the blip coefficient, not for the same coefficient in `node_fit(t)` (finding 2) |
| 6 | simulated confounding | closed, and true on a real fit |
| 7 | severity of X340 | closed |
| 8 | control of test 9 | closed. `_status_before_deciding` reads `design_status` only when the shared status is the few-deciding one |
| 9 | `refute()` on a blip | closed for the refusal. The sentence on the inner coefficients is finding 2 |
| 10 | X340's variance expression | closed, and right |

## Findings

### 1. Major: the "kept interval" gate cannot fail, so it supports nothing

The gate compares the clipped and the unclipped fit of S1 to S4, N1 and N2. In these cells the two fits are the same fit for the gated terms. S and N read no clipped row, each plan (or plan by stratum) has its own column in the fluctuation, and the treatment model is a saturated cell mean.

A script fitted each draw of `exact.py` at the cell's bound and at 1e-6, with the same seed. Largest differences over the draws, in standard errors:

| setting | term | estimate | SE | discordant draws |
| --- | --- | --- | --- | --- |
| C1, in sample, 80 draws | `always:S0` | 0 | 3e-3 | 0 |
| C2, five folds, 80 draws | `always:S0` | 4e-3 | 3e-3 | 0 |
| C4, in sample, 80 draws | `second` | 0 | 2e-11 | 0 |
| C4, in sample, 80 draws | `always` | 0 | 1e-14 | 0 |
| C4, five folds, 60 draws | `second`, `always` | under 2e-10 | under 3e-8 | 0 |

For contrast, `always:S1` had 9 discordant draws of 80. On law H at the default bound nothing is clipped, so N2 compares a fit with itself.

The gate therefore passes by construction. Its red reading, "section 2 is wrong and the plan reopens", cannot occur. The claim that a kept interval "is as good as with no clipping" would be reported as measured when it is an identity here. The one part of section 2 that is not an identity is never exercised: the pooled fluctuation moves every plan's $Q^*$ together, and the read rows are still not harmed.

That part does hold where I tried it. Three plans with a score of -1 (`second`), 0 (`never`) and 1 (`always`) give the slope a loading of 0 on `never`, while all three share both fluctuation coordinates. Law F, a0 = .4, bound .12, 6,000 rows:

| learners | draws | coverage at .12 and at 1e-6 | largest move of the estimate, in SE | discordant |
| --- | --- | --- | --- | --- |
| cell means, in sample | 300 | .950, .950 | 1e-10 | 0 |
| cell means, five folds | 240 | .963, .963 | 2e-3 | 0 |
| logistic treatment model, constant outcome model | 300 | .957, .957 | 1e-2 | 0 |

**Fix.** Do not present the gate as evidence. Either:

- move it to a unit test (a coefficient that reads no clipped row equals its unclipped fit to a small tolerance), and drop its red reading. S and N then keep the reference gate and the "rule keeps" gate, and the claim says "is the interval of the unclipped fit"; or
- keep it, call it an identity check in the study, and add one configuration in which the fluctuation is shared and the outcome model is wrong, as in the last row above.

In both cases add the three-plan score to test 3, as a coefficient that shares the fluctuation with a clipped plan that it does not read. The control is a rule that flags every plan of the model.

### 2. Major: `node_fit(t)` would show the coefficient that the blip withholds

Section 2 shows that the squared share with $\kappa$ in the loading keeps an interval that covers .88, and section 3 therefore builds the blip's loading without $\kappa$. Section 6 then says that the inner coefficients of `node_fit(t)` "take the status by this rule". Their projection weight is `weight * kappa`, so `loadings()` gives them the rejected loading. The inner coefficient `msm_regimen[1.0:W]` is the same number as the blip's.

On the law of `kap.py .05 0.8 4000 300 1.8`, with the rule applied to the inner fit:

| `W` at visit 2 | value |
| --- | --- |
| correlation of the blip and the inner estimate | .9995 |
| coverage of its own mean: blip, inner | .877, .880 |
| withheld by the rule: blip, inner | 1.000, .453 |
| blip withheld and inner shown | .547 |
| coverage of the inner intervals that are shown | .909 (164) |

So a public fit would show an interval for a number that the result above it withholds, and the refusal of `refute()` sends the user there. Where the retention clips (C7's setting, `blip_exact.py` at .35, -1, coin, 150 draws) the inner `W` is shown in .513 of the fits that withhold the blip. There the inner interval covers .920, so that case is an inconsistency more than a miss.

**Fix.** Decide it in section 3. Simplest: the inner fit of a blip takes source 1's flags computed without $\kappa$, for example by a scale that `loadings()` divides out. Say in section 6 whether the inner coefficients also take sources 2 and 3, and why. Extend the `kap.py` frame of test 13 to require that the inner coefficient is withheld whenever the blip's is withheld through source 1.

### 3. Minor: the paired design is not complete enough to code

- The plan says "on the same draws" but not with the same split and learner seeds. C2, C3, C6 and C7 use folds. With different splits, the paired difference also holds the noise of the split.
- It names no paired interval. A Wald interval of the difference is degenerate at 0 discordant draws, which finding 1 shows is the usual case.
- It does not say whether a limit is one-sided. The sizing text matches the end of a two-sided 99% exact interval: I get .978 at .94 and .655 at .935, against .989 and .745 one-sided.
- A withheld coefficient has no `ci`, so the study must read `plugin_interval`. Both fits must take it from the same curve. `_msm_estimates` and the blip's `_estimates` switch the leverage correction off when the fit's status withholds. If the new status did the same, the clipped fit would lose the correction and its reference would keep it. The effect is small on law F (the largest SE ratio of corrected to first-order that I saw is 1.011).

**Fix.** State the four points. In section 3, say that a coefficient with the truncation status keeps the corrected curve.

### 4. Minor: two evidence scripts do not run

`sc2.py` and `ds.py` both read `evidence/op.py`, which is not in the folder:

    FileNotFoundError: [Errno 2] No such file or directory: '/home/user/cleverly-beta-plans/rows/X338/evidence/op.py'

Section 6 cites `sc2.py` for its line on simulated confounding. I reproduced that result with a script of my own.

**Fix.** Add the lines they need to each script, or add `op.py`.

### 5. Minor: the claim does not say that its controls use raised fixed bounds

C1 to C7 use bounds of .08 to .35. The default bound at 12,000 rows is .00486, and no gated cell shows a miss or a withheld interval there. The plan gives the reason, but the claim reads as if it covered any bound. The reason given is also too general: "on a discrete law it clips only histories that are nearly empty" was seen on law F, whose visit-2 histories are 12 cells a plan. It was not shown for a coarser law.

**Fix.** Add to the claim, and to the evidence page: gated at fixed bounds; at the default bound the 5% branch is the same code, the evidence is law G's reported cell, and test 11 holds the second trigger. Write "on law F" in the reason.

### 6. Minor: C4 leaves out the coefficient that the rule splits

The fit of C4 has four dummies. `never` is gated as a control, `second` and `always` as kept. The plan never says what happens to `first`, which results section 10 shows withheld in .450 of the fits. My run agrees (`means.py .12 .4 0 6000 60 both`): clipped share .080, withheld .483, coverage .967. A reader of the study must see that a term was left out, and that the rule withholds it about half the time although it covers.

**Fix.** List `first` as reported, not gated, with its withheld share and coverage, and X340 as owner.

### 7. Minor: X340's acceptance cannot be met on its own second law

The criterion asks that shown intervals cover at least .925 "on laws with strong dependence on a covariate". The second law covers .880 and .910 with no clipping at all, so no clipping rule can reach .925 there. The severity argument is not affected: the bound takes the contrast from .910 to .750 at 16,000 rows. In the first table, the default-bound rows (a0 = -.5 and -1) are also compared with an unclipped coverage measured at a0 = .4.

**Fix.** State the criterion against the unclipped fit on the same draws, with .925 only where that fit reaches it. Say that the .930 is from another a0, or measure the right one.

### 8. Nit: the dose does not read every plan

`four.py` and `means.py` count the dose as reading all four plans. With doses 0, 1, 1, 2 and equal weights its loading is -.5, 0, 0, .5, so by section 2 it reads `never` and `always` only. The numbers do not move: at `.095 -.15 .8 12000 120 dose` both ways give .208 withheld and .884 (95) for the kept. Correct the scripts, so that the study code does not copy them.

## Checks with no finding

- **Law H's truth.** The estimand is $M_t^{-1}E^\ast[w\varphi\gamma_t]$ with treatment natural before $t$ and censoring before $t$ prevented (`blip.py`, module docstring; `blip-projections.md`, "The estimand"). `truth()` sums over W, A1 as a fair coin, and L given W and A1, without the stay probability. Visit 2 is the last visit, so there is no later reference level. It gives (.0975, .1095). The estimates agree: bias/SD between -.07 and +.09 in the three unclipped runs below.
- **The control and reference cells.** Reruns, coverage and SE/SD of `W`:

| command | coverage, SE/SD | withheld |
| --- | --- | --- |
| `blip_exact.py /tmp/w319/src .35 1.5 -1 6000 60` | .750, .619 | 1.000 |
| `blip_exact.py /tmp/w319/src 1e-6 1.5 -1 6000 400` | .930, .953 | 0 |
| `blip_exact.py /tmp/w319/src 1e-6 1.5 -1 12000 300` | .943, .981 | 0 |
| `blip_exact.py /tmp/w319/src 1e-6 -1 coin 6000 400` | .943, .998 | 0 |

  C6 needs more rows, as the plan expects, and 12,000 rows look enough for the gated term.
- **C1 and S1.** `exact.py /tmp/w319/src .08 -.15 .8 12000 450`: `always:S1` .829, SE/SD .709, withheld 1.000; `always:S0` .940, .966, withheld .002. A true withheld share of .005 passes the .99 gate with probability 1.000, and one of .0075 with .987.
- **C4 and C5.** `means.py .12 .4 0 6000 60 both`: `never` .867 and the dose .867, both withheld 1.000; `second` .983 and `always` .933, never withheld.
- **Controls.** With the reference gate and the paired margin, a control cannot pass because the law is thin.
- **Sizing and cost.** The control gate passes with probability 1.000 at a true .87 and .991 at .88. One fit took .40 to .75 CPU-seconds on laws F and H, folds and `SDR` included, so 30 to 45 CPU-hours is enough.
- **Kappa.** `kap.py .05 0.8 4000 150 1.8` gives plain .049, squared .134 without and .008 with $\kappa$, coverage .880, SE/SD .822, as cited. Sections 2 and 3 agree for the blip coefficient, and `gram`, `phi` and `weight` are the right pieces in `_read_node`.
- **Simulated confounding.** On a panel with no time-varying covariate it runs on a withheld mean and on a coefficient, with the same 12 columns and no interval column. With `L2` at visit 2 it raises `CapabilityError` on both, and the text names the panel. The E-value and omitted-variable refusals carry the cited text (`evalue.py:874`, `omitted_variable.py:341`), and the blip has its own records.
- **X340.** `contrast_soft.py /tmp/w319/src soft .04 1.0 1.2 4000 120` gives .717, SE/SD .621, withheld .192, kept .722 (97), in line with .757 and .759 at 300 draws. `contrast_exact.py .095 -.15 .8 12000 120` gives .883, kept .884 (95), in line with .905 at 400. S2 is supported. Both forms of the variance expression are right: averaged over the scored rows, which are a share $g$ of the cell, the second form gives $1/g - g/g_b^2$, the difference of the first two. The fit raises no `PositivityWarning` at or under 5% (`_TRUNCATION_WARN_FRACTION`).

## Remediation (plan rev 4)

| # | severity | outcome |
| --- | --- | --- |
| 1 | major | Fixed, section 5. The gate is an identity check with a code defect as its reading. The claim says what a kept interval is. The three-plan score is in test 3 with its control |
| 2 | major | Fixed, sections 2, 3 and 6. The inner coefficients take sources 1 and 2 with the loading without kappa. They leave out source 3, which concerns rows that they do not average over. Test 13 covers both sources |
| 3 | minor | Fixed, sections 3 and 5: seeds, `plugin_interval`, the corrected curve, two-sided limits, a score interval for the paired difference |
| 4 | minor | Fixed: `evidence/op.py` |
| 5 | minor | Fixed, section 5 |
| 6 | minor | Fixed, section 5, cell S4 |
| 7 | minor | Fixed in X340's scope |
| 8 | nit | Fixed in `four.py` and `means.py` |
