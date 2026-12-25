# X338: repeat plan review (of plan rev 2)

**Verdict: amend then implement.** Blockers 1, major 6, minor 3, nit 0.

Read at plans commit `ccf57d267de8b1a625bf429ee3395bb5f30e6229`, against cleverly-tmle `482e8188` in `/tmp/w319`. The rule and the code path of section 3 hold. The blocker and three majors are in the study, one is in section 6, one is a wording that would put the wrong loading in the blip, and one is the severity of X340.

The scripts that the findings rest on are in `evidence/` and in `rows/X340/evidence/` (`soft2.py` is `contrast_soft.py`, `ate.py` is `contrast_exact.py`), run with `PYTHONPATH=/tmp/w319/src` and the project's venv. Pilots use 100 to 400 draws, so a coverage has a Monte Carlo error of .01 to .04.

## The earlier findings

| # | finding | state |
| --- | --- | --- |
| 1 | rows that a coefficient reads | closed. `exact.py /tmp/w319/src .08 -.15 .8 12000 160` gives `always:S1` .825, withheld 1.000, and `always:S0` .950, withheld .006 |
| 2 | the retention before a blip's visit | closed for the retention. The loading of source 1 is stated in two ways (finding 5) |
| 3 | the few-cluster status is lost | closed. `floor_status` is complete: the later cluster restamp added nothing on five cluster designs (`clu.py`). The reason given against `design_status` is wrong (finding 8) |
| 4 | gated, red-cell readings | not closed: two readings do not follow (findings 2 and 3) |
| 5 | correct nuisances | not closed for D and for the blip cells (findings 1 and 4) |
| 6 | assessment operations | not closed: one answer is false (finding 6), one is imprecise (finding 9) |
| 7 | anchors and pages | closed |
| 8 | contrast of two withheld coefficients | closed, documented and pinned |
| 9 | the `second` wording | closed |
| 10 | census | closed: the four studies are named and the final rule is used |
| 11 | mode of the blip | closed. `_refit_settings` replaces `g_bounds` by the pair, so the mode must be decided where the pair and the string are both known, as the plan says |

## Findings

### 1. Blocker: the control of cell D passes with no clipping

D gates "as C and W" on law F, at the default bound, with a0 low enough that `always` is rare. No cell measures the same law without clipping. R covers only the settings of C.

At 12,000 rows the default bound is .00486. A history that it clips then holds only a few followers, some cells hold none, and the cell-mean learner falls back to the overall mean. The outcome model is no longer correct, and the interval misses for that reason.

`four.py BOUND A0 0 12000 200 dose` (law F with shift 0, four plans, the dose):

| bound | a0 | empty follower cells of `always` a draw | clipped, `always` | dose: coverage, SE/SD | withheld |
| --- | --- | --- | --- | --- | --- |
| auto | -2.5 | .98 | .070 | .735, .53 | .765 |
| **1e-6** | -2.5 | .98 | 0 | **.830**, .73 | 0 |
| auto | -2.8 | 1.95 | .141 | .625, .43 | .970 |
| **1e-6** | -2.8 | 1.95 | 0 | **.760**, .64 | 0 |

So the gate "upper limit under .90" passes where the bound does nothing. The withheld share also misses its gate of .99 at both values. The rule that the pilot "fixes a0 so that each control shows" selects for this. M, E, B1 and B3 have no unclipped reference either.

**Fix.** Give every control law its own unclipped reference on the same draws, with R's gate, and read a control only where its reference is green. For D, use a law with fewer history cells or more rows. At 48,000 rows and a0 = -2.5 the unclipped dose still covers only .920 (`four.py 1e-6 -2.5 0 48000 200 dose`), so rows alone are a slow remedy. If no law passes its reference, D reports on law G and does not gate.

### 2. Major: cell E is expected to be red on law F

E's pilot value, .942, is from law G. On law F, whose histories are discrete, a small share can be clipped far below the bound. The gate is a lower limit of .925.

| command | fit | clipped, `never` | coverage | kept at or under 5% |
| --- | --- | --- | --- | --- |
| `four.py .095 -.15 .8 12000 400 dose` | dose | .029 | .910 | .907 (343) |
| `four.py .1 -.15 .8 12000 200 dose` | dose | .048 | .870 | .879 (116) |
| `ate.py .095 -.15 .8 12000 400` | contrast of means | | .905 | .904 (343) |
| `ate.py 1e-6 -.15 .8 12000 400` | contrast of means | 0 | .945 | |

With 8,600 kept fits the pass probability is 0.000 at a truth of .907, .21 at .93 and 1.000 at .942 (`join.py`). Section 5 asks for a joint probability of .90 and says that the draws rise if it is not reached. No number of draws reaches it here.

**Fix.** Decide before the pilot. Either E gates only the paired difference from the contrast of means, which is what this row claims, with its margin declared, and its absolute coverage reports with X340 as owner. Or state a law on which E can pass, and give its pilot.

### 3. Major: the reading of a red coverage in S does not follow

S needs a lower limit of .935 and R one of .925. The plan reads "R green, S red" as proof that section 2 is wrong. A law with a true coverage of .933, clipping or not, gives exactly that: at 6,000 draws R passes with probability .41 and S with .001 (`spower.py`). The pilot value of S is .943, where S passes with .49 at 6,000 draws and .85 at 12,000, so the sizing text's .99 at .95 is not the relevant figure.

**Fix.** Read S against its own unclipped fits on the same draws and the same term. Section 2 is in doubt only when the paired difference excludes zero by a declared margin. If both miss, the law is at fault. Size S at its pilot value.

### 4. Major: the blip cells have no law

The table says "fit on law F", but law F has no censoring, and B3 needs "a fair coin at visit 2 and censoring before it". The plan gives no censoring model, no features, no visit and no gated coefficient for B1 to B3, and no truth. The pilots cited are of other laws, with a normal covariate and GLM learners, and B3's coverage is of the estimates' own mean and not of the truth. So correct nuisances, the point of finding 5 of the first review, are not shown for the blip.

**Fix.** Write a discrete law for B1 to B3: the censoring model, the features, the gated coefficients, and the truth as a finite sum. Pilot each with cell means and its unclipped reference. Cover the retention on rows lost before the visit (source 3) with one coefficient that only it catches, or say that test 13 alone holds it.

### 5. Major: the loading of the blip's first source is stated in two ways

Section 2 gives source 1 the loading $G^{-1}\varphi_i w_i$. Section 3 takes the flags "from the visit's working-model fit". The weight of that fit is $w_i\kappa_i$ with $\kappa = 1/\hat{\bar\pi}_{t-1}$ (`blip.py`, `_fit_node(..., phi, weight * kappa, ...)`), so `loadings()` on it returns a loading with $\kappa$ in it. Its matrix is also the inner one and not the stage's $G$. Zeros agree, but the squared share does not, and it changes the verdict:

`kap.py .05 0.8 4000 150 1.8`, the coefficient of W at visit 2:

| plain share | squared share, $w$ | squared share, $w\kappa$ | coverage of its own mean, SE/SD |
| --- | --- | --- | --- |
| .049 | **.134** | **.008** | .880, .82 (.920, 1.11 with no clipping) |

In the opposite direction, `kap.py .04 0.8 4000 300 -1.0` has .001 with $w$ and .053 with $w\kappa$, and the coefficient covers .937. The formula of section 2 is the right one in both. The loading from the visit's fit would keep the first interval and withhold some of the second. No test of section 4 tells them apart.

**Fix.** Say in section 3 that the loading is built from $G$, $\varphi$ and $w$ without $\kappa$, and that only the clip flags come from the visit's fit. Say why section 2's general definition, the curve's row weight, leaves out the inverse probability $\kappa$ as it leaves out $1/g$. Add a frame like the first to test 13, with the loading of the visit's fit as the control.

### 6. Major: simulated confounding is not refused for a longitudinal working model

Section 6 says that tilts, bounds and simulated confounding are "refused today by the target, before the status is read". The two functions that it cites are not the ones that answer here. `sc2.py` fits `LTMLE(msm=)` on a panel with no time-varying covariate after the first visit and calls `sensitivity.simulated_confounding(estimand="msm_regimen[a]", grid=...)`:

    msm influence_curve
    msm OK SimulatedConfoundingResult

It runs. With a time-varying covariate it is refused because of the panel, not the target. The E-value and the omitted-variable bounds are refused, with the text "no longitudinal sensitivity derivation is registered". So test 14 as written would fail or would pin the wrong refusal, and nothing checks the output of an operation that refits a withheld coefficient.

**Fix.** Give simulated confounding its own line: supported, and what the surface prints for a withheld coefficient (a withheld mean runs today too). Test it. Correct the cited source of the other refusals, and separate the blip, whose refusals have their own texts.

### 7. Major: X340's severity rests on "The miss is .90, not .80", which is false

Another law under the same 5% line misses by more, and more rows do not help. `soft2.py` is `smooth.py` with the design `soft` cut at -.3 in place of 0. Its `MEANS` line is the plain contrast of plan means, with no working model. Slope 1.2, a0 1.0:

| bound | rows | draws | contrast of means: coverage, SE/SD | withheld | coverage of the kept |
| --- | --- | --- | --- | --- | --- |
| .04 | 4,000 | 300 | .757, .63 | .157 | .759 (253) |
| .04 | 16,000 | 100 | .750, .62 | .010 | **.758** (99) |
| 1e-6 | 4,000 | 150 | .880, .92 | 0 | .880 |
| 1e-6 | 16,000 | 100 | .910, .91 | 0 | .910 |

At 16,000 rows the bound takes the contrast from .910 to .750 and the rule keeps nearly every interval. The clipped share there is about 4%. With correct cell means the contrast also loses coverage, from .945 to .905 (finding 2). At the default bound and a0 = 1.8 the kept contrast covers .740 at 4,000 rows, but the law is thin: with no clipping it covers .787. The finding of X340 is supported. Its size is not.

**Fix.** Triage X340 again with these numbers. By the reasoning that made X338 S2 (a wide miss that a warning does not prevent), S2 is the candidate, and the remaining argument for S3 is the `experimental` label alone. Correct the sentence in its scope, and in this plan the text of finding 12 and of section 2a, 3(c), which give .90 as the size of the miss for means. This does not block X338, whose rule follows the means.

### 8. Minor: a control of test 9 cannot fail, and the reason in section 3 is wrong

Section 3 says that a contrast "would lose the withholding" if `design_status` held the earlier status. It would not. `_status_before_deciding` reads `design_status` only when the shared status is `few_deciding_units_plugin`, and the truncation status comes before that one in `STATUS_RECORDS`. `ds.py`, a contrast of a truncated coefficient and one that few units decide:

    design_status None            | contrast: truncated_cumulative_plugin
    design_status influence_curve | contrast: truncated_cumulative_plugin

So the control "the earlier status stored in `design_status`" passes. Keeping `floor_status` is still sound.

**Fix.** Correct the reason. Replace the control with one that breaks something, for example a status order with the two swapped, or a coefficient whose truncation status is dropped.

### 9. Minor: `refute()` on a blip coefficient

The line says "supported where it takes the coefficient today". For a blip it never does: `op3.py` returns "no refutation reference is derived for a blip projection", with a pointer to `node_fit(t).refute(...)`. The section says that each answer holds for both kinds unless the line names one.

**Fix.** Name it: refused for a blip, unchanged. Say what `node_fit(t)` now shows, because its inner coefficients take the status too.

### 10. Minor: X340's variance expression needs its unit

The two variances are right for a history cell: at g = .02 and bound .05 the cell mean's variance times n is 12.82, against $\sigma^2/g$ = 12.5, while the curve reports $\sigma^2 g/g_b^2$ = 2.0 (`var.py`). But they are averages over all rows of the history. "Over the clipped rows" in this library means the scored rows, which followed the plan, and there each row stands for $1/g$ rows. The sum over them needs $\ell^2\sigma^2(1/g^2 - 1/g_b^2)$. The expression also drops $\sigma^2$ as if it were constant.

**Fix.** State the unit and both forms, and that $\sigma^2$ varies by history.

## Checks with no finding

- **The rule.** For a contrast of two plans under the identity link and equal projection weights the loading is constant within a plan, so both shares equal the plan mean's. For a stratum term they equal the share on that stratum's rows at the fit's own mechanism and bound. The row-by-row argument holds because the loading reads baseline values only. The larger of the two shares withheld every fit of the worst term in both `soft2.py` runs at the bound .04.
- **The blip's sources.** They match the divisors in `target_prefix` (`retention.through(s)`, rows from `_observed_after(s)`), `kappa` and the cells of the visit. The competing factor is inside `factors`. The cost of source 3 is stated correctly: it can only withhold more.
- **Section 3.** `_with_deciding_rows` and the restamp both return a withheld estimate as built, so `design_status` stays `None`. `reported_status` lets a truncated coefficient stand beside others. `SurvivalDRTMLE` keeps its own `_truncation_mode`.
- **Study cells C, W and R.** With five folds `always:S1` covers .850 at .08 and .970 at 1e-6, and with `SDR` .830 and .960 (`exact_cf.py`, `exact_sdr.py`, 100 draws each). It is withheld in every clipped fit. `always:S0` covers .950 in all four.
- **Cell M.** It can be built: at the bound .14 the mean of `never` covers .840 and is always withheld, and that of `second` covers .947 and never is (`means.py .14 -.15 .8 12000 300 both`). The plan should name `second` as the unread dummy, and use dummies with no intercept: with a reference dummy, every dummy reads `never`.
- **Tests 4, 12, 13 and 15**, by reading, since no code exists: each named control would fail when its component is wrong. Test 9 is finding 8, and test 14 is finding 6.
- **Section 7.** The cited lines are right at `482e8188`.

## Remediation (plan rev 3)

| # | severity | outcome |
| --- | --- | --- |
| 1 | blocker | Fixed, section 5. Every gated configuration is fitted on the same draws at its bound and at 1e-6, the reference has its own gate, and a control must also fall below its reference. D no longer gates, for the reason given here |
| 2 | major | Fixed, section 5. E reports with X340 as owner. The study says what it gates, and the 5% line is not in it |
| 3 | major | Fixed, section 5. S reads the paired difference from its own unclipped fits |
| 4 | major | Fixed, section 5. Law H for the blip, with its truth as a finite sum and pilots with references. Source 3 rests on test 13 alone |
| 5 | major | Fixed, sections 2 and 3, and test 13 with the loading of the visit's fit as its control |
| 6 | major | Fixed, section 6 and test 14 |
| 7 | major | Fixed: X340 is S2, with these numbers. Finding 12 and section 2a, 3(c), here |
| 8 | minor | Fixed, section 3 and test 9 |
| 9 | minor | Fixed, section 6 |
| 10 | minor | Fixed in X340's scope |

The note on cell M is taken too: the dummies have no intercept, and `second` is the unread one.
