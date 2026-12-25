# X340 plan: withhold an interval by what the bound leaves out of it, not by the rows it clips

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `36e56a91` (main, after PR 1316). `estimator` is `src/cleverly/longitudinal/estimator.py`, `sequential`, `sdr`, `msm`, `hazard`, `hazard_backward` and `blip` are its neighbours.

**In short.** Today an `LTMLE` or `SDR` estimate loses its interval when the cumulative bound clips more than 5% of a visit's scored rows. This row replaces that count with a ratio $R$ that the fit can compute: its standard error, over the error that the same residuals give at the unclipped weights. An estimate with $R<.95$ is withheld. The estimate, its curve and every interval that is still shown keep their values. X338 reads the same ratio for coefficients.

## 0. What was checked, and sources

Numbers, laws and scripts are in [results.md](evidence/results.md).

| # | finding | section there |
| --- | --- | --- |
| 1 | The finding is real, and worse than reported. With 1.8% clipped and a wrong outcome model, a plan mean covers .39 at 16,000 rows (.94 with no clipping), and the 5% line shows every such interval | 2 |
| 2 | The share of rows fails in both directions: .1% clipped covers .78, and 61% clipped covers .95 | 2 |
| 3 | Over 71 configurations, intervals with $R \ge .95$ cover .949, and the unclipped fit covers .950 on the same draws. The intervals that the 5% line shows cover .909 (.948) | 1 |
| 4 | Where the 5% line withholds although $R \ge .95$, 788 intervals cover .951 (.956) | 1 |
| 5 | Under `g_bounds="auto"` the ratio withholds at most .03 of the fits that today's rule shows | 3 |
| 6 | For a working-model coefficient $R$ needs no count of rows read and no loading, and it separates the cases that X338 needed two shares for | 4 |
| 7 | Where a clipped cell holds under about ten followers, $R$ can read near 1 and the interval misses. The unclipped fit misses there too | 5 |

Sources: Tango (1998), Statistics in Medicine 17:891-908, gives the paired interval of the study; the implementer checks the formula against the paper before use. The status, the omitted term and the second trigger are the library's own (`docs/technical-reference/longitudinal-tmle.md`, "Finite-sample choices"; study `cumulative-bound-rate`). No paper was read for this plan. The ratio is a diagnostic derived below from the library's own curve, and the plan claims no published result for it.

## 1. Scope

**Ships.** The first trigger (T1) of `truncated_cumulative_plugin` becomes $R<.95$, for every plan mean, risk and incidence, and every contrast, of `LTMLE`, `SDR` and `SurvivalDRTMLE(guard=())`. It holds on both survival models, with or without folds, fold-average plans, repeats, clusters and weights, under `variance="policy_weighted"`, and in the truncation replay. A new warning names a withheld estimate and its $R$.

**Unchanged.** Estimates, curves and standard errors. The second trigger (T2, `"auto"` only). The `PositivityWarning` at 5% of rows, which speaks of the mechanism. Estimators whose mode is `"off"`. The `experimental` label of a raised fixed bound.

**Out of scope.** Coefficients of `msm=` and `BlipProjection`: X338 applies the ratio to them (section 8). An interval that stays valid when the bound binds: F33.

## 2. Theory

For a plan at a bound $b$, let $g_t$ be the fitted cumulative probability, $g_{b,t}=\max(g_t,b)$, and $e_t=Q^*_{t+1}-Q^*_t$ the residual at visit $t$. The curve that ships is $D_b=\sum_t I_t\,e_t/g_{b,t}+Q^*_1-\psi$. The **omitted curve** is what the bound removes from it, on the clipped rows alone:

$$O=\sum_t I_t\,e_t\left(\frac1{g_t}-\frac1{g_{b,t}}\right).$$

$D_b+O$ is the curve at the raw weights with the same residuals. Two facts make it the right yardstick.

- **Its mean is the omitted term.** $E[O]=E\sum_t(1-g_t/g_{b,t})\,E[e_t\mid H_t, \text{followed}]$ when $g$ is right, with the factor $I_{t-1}/g_{t-1}$ left out for brevity. This is the term $(1-g/g_b)(Q^*-Q_0)$ of the status text, with its sign, so $\bar O$ estimates the bias that the clipping leaves.
- **Its variance is the missing variance.** In a cell with probability $g$ and a correct cell mean as the outcome model, the estimate spreads by $\sigma^2/g$ per row of the cell, and $D_b$ reports $\sigma^2 g/g_b^2$. On the followers $D_b+O$ gives $\sigma^2/g$. A parametric outcome model borrows from other rows, so there $D_b+O$ is too wide and the rule errs toward withholding.

**The ratio.** For an estimate with the curve $D_b$ and the omitted curve $O$, both linear in the estimate's gradient over plans,

$$R=\frac{\widehat{SE}(D_b)}{\sqrt{\widehat{SE}(D_b+O)^2+\bar O^{\,2}}},$$

with $\widehat{SE}$ the square root of `influence_variance`, over cluster sums when the fit has clusters. $R=1$ exactly when no scored row is clipped. A clipped follower whose raw probability is 0 and whose residual is not 0 gives $R=0$.

**The cut is .95.** If the shortfall is all variance, an interval with ratio $R$ covers $2\Phi(1.96R)-1$. At $R=.95$ that is .9374. If it is all bias, the same $R$ means a bias of .329 standard errors, which also covers .937. The library already requires .935 of the default bound (`cumulative-bound-rate`, absolute line), and .95 is the smallest two-decimal cut that meets it (.94 gives .9346). It was derived from that line, and the pilots agree with it. It does not move after the study's pilot.

**The linear-remainder check.** The omitted term is linear in the error of the outcome regressions and does not vanish where the bound binds. So no valid interval is claimed for a binding bound. Today's rule tolerates the term on up to 5% of the rows and does not measure it. The new rule estimates the term and tolerates it up to about a third of a standard error. That is a stricter condition on the quantity that matters. The estimate needs a consistent mechanism. With the mechanism and the outcome model both wrong, no reading helps, and the unclipped fit is biased too.

**What the ratio cannot see.** It reads followers. If a clipped cell holds almost none, $O$ is near 0 although the cell matters (finding 7). T2 covers part of that under `"auto"`. The docs state it, and the study reports one such cell.

### Rejected alternatives

- **A lower share, such as 1%.** A cell with .1% clipped misses, and one with 4.5% covers.
- **The ratio beside the 5% line.** It would keep withholding intervals that cover (finding 4), and X338 would need its counts of read rows, its loadings and its two shares for nothing.
- **A cut at .91**, which asks for .925. Fits whose true ratio is a little under the cut then show their luckiest draws: on `law5` at the bound .01, the .19 that it shows cover .79. The user's remedy, a lower bound, costs one refit, so the stricter cut is the better one.
- **Report the wider interval** from $D_b+O$. The point estimate keeps the bias $\bar O$, and with flexible learners no theory covers the pair. F33 holds it.
- **Refit at a tiny bound and compare.** It doubles the cost, and the difference of the two estimates has the noise of the raw weights that $O$ already has.
- **Average the missing variance over rows at risk** in place of followers. It would see empty cells, but it needs a model of the outcome variance and loses the bias part.

## 2a. The four questions of the early challenge

The row is outside the trial. The questions are answered because they are cheap.

1. **Can it work at all?** Yes: finding 3, and no configuration was found where many intervals with $R\ge.95$ miss while the unclipped fit covers.
2. **Which routes reach the code?** The table of section 3.
3. **Which input would break it?** Few followers in the clipped cells (law D at 16,000 rows): the .21 of fits that it shows cover .65, and the unclipped fit covers .86. A law just under the cut: an estimate with median $R$ .90 is shown in .30 of the draws, which cover .83 (24 fits). A nearly right parametric model: an estimate that covers .955 is withheld in .56 of the draws (law G, a0 1.0, `always`), and a lower bound gives it an interval.
4. **What ends the row?** A "rule keeps" gate fails, or the census finds a gated cell of a registered study that the ratio withholds and the 5% line shows. The plan then reopens. If no cut separates, the row ends as a documented limit with these numbers.

## 3. Code

| where | change |
| --- | --- |
| `sequential`, `RegimenFit` (`:1186`) | a field `omitted_curve_scaled`, `(n,)` or `None` when no scored row is clipped. It carries the factors of `influence_curve_scaled`: the weights, and on a fold-average plan $n w/(V W_k)$ |
| `sequential`, a new `omitted_curve(steps, unbounded, bounded, factor)` | $\sum_t$ `factor * clever * (bounded/unbounded - 1) * (pseudo_outcome - targeted)` on the clipped followers. Called by `_finish_regimen_fit` (`:5243`), `_finish_fold_average` (`:5420`), `sdr._finish` (`:869`), `sdr._fold_average_sdr` and `msm._cell_fit` (`:1286`). `clever` holds a policy's numerator, so the same line serves policies. A raw 0 with a nonzero residual gives `inf` |
| `hazard`, `HazardInputs` (`:647`) | the score terms are linear in `inverse`, so the omitted curve is `_score_terms` at the inputs with `inverse` replaced by $1/g-1/g_b$, times the weights. The builders at `:2049`, `:2088`, `:2307` and `hazard_backward:715`, and the trimmed `weight` of `trimmed_level_weights`, supply that array. It is computed once, after the last walk, and only when a scored row is clipped. `_cell_fits` (`:4899`) and `_regimen_fits` (`hazard_backward`) file it |
| `estimator:5898` `_cumulative_truncation` | returns the second flag only (a scored row under .01) |
| `estimator`, a new `bound_ratio(curve, omitted, cluster)` | $R$. It returns 1 when `omitted` is `None` and 0 when it is not finite. The cut is `_BOUND_RATIO_CUT = 0.95`, beside `_TRUNCATION_WARN_FRACTION`, which stays for the warning |
| `estimator:5932` `_truncation_status` | takes the omitted curve of the estimate in place of the first flags |
| `estimator:6145`, `:6377` and the two status calls of each | a mean passes its fit's omitted curve, a contrast the difference of the two. A contrast still takes the status of a withheld level, because its bounded interval is built from the intervals of its levels (`with_components`) |
| `estimator:11440` `_warn_on_truncation` | the sentence that the estimates take the status goes |
| `estimator`, a new warning after `_estimates` in the fit | one `PositivityWarning` that lists each estimate withheld by the ratio, with $R$, and says to lower `g_bounds`. It fires under 5% clipped too, where today nothing is said. A replay does not warn, as today |
| `_inference_status.py:1400` and `_support_rows.py:10571` | the reason and the `cumulative-bound-rate` note say the new rule. The note's study predates it |

The ratio reads the first-order curve, not the reported SE, for the reason T2 does: an enlarged SE (policy-weighted, node supplement, leverage) is not evidence that the bound left nothing out.

**Routes.**

| route | why it could differ | test |
| --- | --- | --- |
| `LTMLE` in sample, five folds, `SDR` | the out-of-fold mechanism; `SDR` has no fluctuation | 1, 2 |
| fold-average plan | its own row factor | 2 |
| hazard: held design, several nodes, time-varying, competing causes, one-step | four builders of `inverse` | 3 |
| `ratio_trim=` | the raw mechanism is the trimmed one, so only `g_bounds` counts | 3 |
| stochastic and modified policies | the numerator | 2 |
| several horizons | each has its own steps | 2 |
| weights, clusters | the factor, and cluster sums | 4 |
| repeats | the status that comes first over the draws | 5 |
| jackknife, replicate weights | they drop a refit whose estimate has the status (`cluster_jackknife.py`, `replicate.py`). An estimate near the cut can lose its refit variance, as one near 5% does today | 5 |
| truncation curve, `refit`, bootstrap | the curve is rebuilt at each bound; the mode is as today | 6 |
| `policy_weighted` | a second body of the same code | 2 |
| `msm=` cells | the field is filed; no coefficient reads it before X338 | 7 |
| `result.contrast()`, joint tests, exports | they read the status, unchanged | 1 |

## 4. Tests

In `tests/unit/test_longitudinal_bounds.py`. Each control patches the named piece and must fail.

1. A law with .1% clipped and a ratio near .65 is withheld, for `LTMLE` in sample, with folds, and `SDR`. One with 60% clipped and a ratio near .98 is shown. Control: the 5% count. These replace the two frames of `TestClippedShare`.
2. **The omitted curve is the difference of two curves.** `influence_curve_scaled + omitted_curve_scaled` equals the curve rebuilt by hand from the retained steps at the raw weights, for each iterated-mean and `SDR` route of the table, with a weighted fit and a policy node. Controls: drop the weights, the numerator, the fold factor, or one visit.
3. The same on each hazard route, against a direct sum over nodes written in the test. Control: the bounded `inverse` in place of the excess.
4. **Bias part.** A wrong outcome model where $\widehat{SE}(D_b+O)$ alone gives $R\ge.95$ and the bias term takes it under. Control: drop $\bar O$. **Variance part:** a right model where $\bar O$ is near 0. Control: drop the variance of $O$. **Clusters:** a frame where row sums and cluster sums fall on two sides of the cut.
5. Repeats: one draw under the cut withholds. A jackknife fit at a clipping bound keeps the status.
6. A replay at the fitted bound equals the fit, and the curve moves the status with the bound. `save()` and `load()` keep it.
7. With no scored row clipped, every status, estimate and interval equals that of main, bit for bit, on one fit of each engine.
8. A raw probability of 0 on a clipped follower gives $R=0$ and no warning from numpy. A residual of 0 there gives no contribution.
9. The contrast: withheld by its own ratio when both levels are shown, and withheld when a level is. T2 is unchanged: its tests pass as they are.
10. The warning names the estimate and $R$, fires at 2% clipped, and does not fire when nothing is withheld.

## 5. Study `cumulative-bound-omission`

A new registered Python study, **gated**, declared after a pilot and its design review.

**The claim it gates.** Where the ratio is under .95, the shown interval would miss because of the clipping, and it is withheld. Where the ratio is .95 or more, the interval is shown and covers as the unclipped fit does. The 5% line fails both.

**Laws.** *Law D* (`cellp.py`): a binary covariate S with P(S=1)=p, both visits treated with probability g when S=1 and .6 when S=0, a binary covariate at visit 2, a binary outcome. *Law F* (`exactp.py`): W on -1, 0 and 1. On both, every nuisance is a cell mean, so each model is right. *Law G* (`probe.py`): normal covariates and GLM learners, with `q` times a squared covariate that the outcome model leaves out. The truth is a finite sum on D and F and an integral on G. The pilot adds *law K*, a two-visit survival version of D, for the hazard route.

Every configuration is fitted twice on the same draws, at its bound and at $10^{-6}$, with the same seeds. The second fit is its reference. Both read `plugin_interval`.

| cell | fit | estimate | probe: coverage, unclipped, withheld |
| --- | --- | --- | --- |
| C1, C2, C3 | law D, p .05, g .1, bound .05, 64,000 rows: `LTMLE` in sample, five folds, `SDR` | `always` | .783, .933, 1.00; .817, .933, 1.00; .825, .938, 1.00 |
| C4 | law F, bound .25, 4,000 rows | contrast | .833, .953, 1.00 |
| C5 | law G, q .5, a0 .4, slope .8, bound .04, 16,000 rows: bias | `never` | .388, .938, 1.00 |
| C6 | law K, hazard fit | `always` | to be piloted |
| K1 | law D, p .2, g .7, bound .37, 12,000 rows: the 5% line withholds | `always` | at 4,000 rows .947, .950, .09 (by the 5% line .95) |
| K2 | law F, bound .08, 4,000 rows | contrast | .955, .960, 0 |
| K3 | law K at a bound just above its largest cell | `always` | to be piloted |

| gate | on | statement |
| --- | --- | --- |
| reference | C, K | the unclipped fit covers at least .925 by its lower 99% limit |
| control | C | the clipped fit covers under .90 by its upper 99% limit, and at least .03 less than its reference by the paired 99% limit |
| rule withholds | C | the share withheld is at least .99 |
| the old line fails | C1, C2, C3, C5; K1 | the 5% line shows at least .99 of C; it withholds at least .90 of K1 |
| rule keeps | K | the share shown is at least .95 |
| shown intervals | K | they cover at least .925 by the lower 99% limit, and at most .015 less than the reference on the same draws by the paired 99% limit |

A 99% limit of a coverage is an end of the two-sided exact interval. A paired limit is an end of Tango's score interval.

**Reported, not gated.** Law F at .12 and .15, whose ratios sit on the cut and under it, with the coverage of the minority shown; law D at 16,000 rows, with few followers; law G with q 0; `law5` and `law5_nv` of `cumulative-bound-rate` under `auto` and .01, so that the numbers of that study's floor are read again under the new rule.

**Reading a red cell, declared now.** *Reference:* the law is thin; it gets more rows, and the pilot, review and declaration repeat with new seeds. *Control:* the cell cannot test the rule; back to the design review. *Rule withholds*, *rule keeps* or *shown intervals:* the rule is wrong, the change does not ship and the plan reopens. *Old line fails:* the cell does not show the difference, and its claim is dropped from the page. No gate moves after the pilot.

**Sizing.** 6,000 draws a cell. A true coverage of .945 clears .925 with probability above .999, .94 with .98, .935 with .66. The probes put the references of C1 to C3 at .933 to .938 on 60 to 120 draws, so the pilot of 2,000 draws decides their rows. A reference under .943 there gets more rows. The controls pass with near certainty at .86 or less. The design test computes the joint pass probability, which must reach .90.

**Cost.** Law D at 64,000 rows takes about 3 CPU-seconds a pair in sample and more with folds, the others about .5 to 2. With the pilot about 50 CPU-hours, placed by `guide/studies.md`.

**Comparator.** None. No package ships such a rule.

**Registered studies.** *Unaffected* where no scored row clips, by test 7. The implementer first runs a census: 20 draws of each cell of every study that fits `LTMLE`, `SDR` or `SurvivalDRTMLE(guard=())` (`grep -l` for them under `tests/studies`), listing the cells with a clipped scored row and the status under both rules. A gated cell that reads a shown interval and loses it comes back to this plan. `cumulative-bound-rate` stands: its gates on estimates, SE ratios and bias read numbers that do not move. Its gates on the status (the floor and the trigger) measured the 5% line, which no longer ships. Its page says so in a **Recorded before** note, with a row in `recorded-before.md`, and the new study takes over the claim. Its module keeps its own copy of the 5% line (`TAU_CLIP`).

**Support rows.** None is added and no label moves: a status withholds beside any label.

**Nuisances.** The rule reads no learner class or setting. The study's cell means and GLMs are study learners.

## 6. Plots and assessment

No estimator, engine, target, option or status is added, so no kind joins `KINDS` or the plot matrix. Every operation reads the status as it does today, and only which estimates carry it changes. So each line is *unchanged*, with one test on a fit that the ratio withholds at 2% clipped, to show that the operation takes the status without a 5% share behind it.

| operation | answer |
| --- | --- |
| forest, effect and curve plots | unchanged: the point with no interval |
| overlap, weight, nuisance, influence and diagnostic plots | unchanged: they read the mechanism or the plug-in SE |
| `summary()`, `to_frame()`, `assess()` | unchanged code; the status text is new |
| `refute()`, simulation-based validation, simulated confounding | unchanged: a withheld estimate gets the point readings only |
| truncation curve | supported: the status moves with the bound by the new rule. Test 6 |
| E-values, omitted-variable bounds | unchanged: refused for these estimators |

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md:158-172`: the rule, the ratio, its derivation, the cut, and the limits of section 2 ("what the ratio cannot see", and the parametric model).
- `docs/technical-reference/inference.md:1511`: the row of the status.
- `docs/user-guide/longitudinal-estimators.md`: a withheld estimate can have few clipped rows; lower the bound.
- `docs/technical-reference/method-evidence/cumulative-bound-rate.md`: the note. A new evidence page, the validation grid and the index.
- `docs/roadmap.md`, F33: its last row names the condition of the status.
- Release notes. `python -m tests.docs_impact` lists the rest. `blip-projections.md` and the `msm=` sentence change in X338.

## 8. Order of work, and X338

1. Wait for cleverly-tmle PR 1318 (X54), which edits `estimator.py`, `msm.py` and `hazard.py`. PRs 1320 (X140, `hazard.py`) and 1321 (X326, `estimator.py`) touch other functions of the same files. They need no wait, only a merge of main.
2. The census, before any library code.
3. Code and tests 1 to 10, the implementation review, then one independent review of the finished change.
4. Pilot, design review, declaration, run, registration, docs review, PR.

**X338 comes after this row.** Its rule becomes: a coefficient is withheld when its own $R$ is under .95. By linearity its omitted curve is $M^{-1}\sum_c h_c\varphi_c O_c$ over the cells' `omitted_curve_scaled`. That replaces its counts of read rows, its loadings and the larger of two shares. For a blip, $O$ is the curve at the raw retention and the raw cell probabilities minus the shown one, which covers its sources 2 and 3 and leaves no question about $\kappa$. A coefficient that equals a contrast has the contrast's own ratio. The two statuses can differ in one case: a contrast also takes the status of a withheld level. X338's plan needs a revision and a repeat review for this. Its laws and its study cells still serve.

## 9. Open questions

None needs an answer before the code. One choice is worth stating: replacing the 5% line shows some intervals that are withheld today. Recommended: accept it, because they cover as the unclipped fit does (finding 4) and K1 gates it.
