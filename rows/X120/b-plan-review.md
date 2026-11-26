# Review of X120 (b) plan: `discharge-to-readmission`

Checked against cleverly-tmle `f430d8f1`. My probes are `rv1.py` to `rv7.py` in the session
scratchpad. They exec `base.py` like the plan's probes.

## Findings

1. **Blocker: the RMST reading misstates what +7.75 days measures.** The grid counts each readmission
   at the next check, so it adds days to each plan in proportion to that plan's readmissions. The
   plan's bound ("can exceed the exact-time one by less than 30 days") holds for each plan's mean
   (`survival.md:145`), not for the difference. The difference can move either way, and here it
   moves down. Probe `rv7.py` refits with `grid="continuous"` (4.6 s, default learners): exact-day
   difference **9.95 (7.08 to 12.81)** against the grid's 7.75. Per plan the exact values are 68.28
   and 58.33, and the grid gives 73.53 and 65.78, which are 5.25 and 7.44 days higher. Fix: name the
   quantity as the days counted to the check that found the readmission. Print each plan's RMST.
   Say that the plan with more readmissions gains more from binning, so the grid difference
   understates the gain in days. Either add the exact-time fit as a comparison (D2R-U5): it teaches
   a real distinction here (binning) and reads `experimental`. Or state the direction without
   giving a number.

2. **Blocker: the outcome-model calibration slope is not caused by the team effect.** The generator
   keeps the marginal mean exact: E_u[p + δu·min(p, 1−p)] = p (`readmission.py:37`). Probe `rv1.py`
   draws the same law with `TEAM_DELTA = 0` and gets out-of-fold outcome slopes of 1.25 to 1.28 on
   seeds 23 to 25, the same as with the team effect. Probe `rv2.py` refits with
   `LogisticRegression(C=1e6)` and the slopes fall to 0.98 and 0.97. The estimate moves only from
   -0.1319 to -0.1317. The cause is the default L2 penalty acting on early readmission: all
   `readmitted_30 = 1` rows (16.1% of outcome rows) are readmitted, so that coefficient is separated
   and shrunk, and the predictions come out compressed. Slope > 1 meaning "too compressed" is
   correct. Fix: give the right cause. If the budget allows, add the unpenalized refit as a nonzero
   witness: the estimate stays put because the treatment and censoring models calibrate. That is
   the page's double-robustness condition shown on its own data.

3. **Should-fix: the Kish reading is overstated and tied to the wrong rule.** `kish` is
   n/kurtosis (`user-guide/longitudinal.md:733`). Normally distributed team totals give about
   100/3 ≈ 33, so 27 of 100 means only slightly heavier tails than normal, not "a few teams carry
   much of the uncertainty". The few-cluster rule reads the team count (100 here, normal
   reference), not this count. Fix: read 27 against the roughly 33 of equal, normal teams, and drop
   "which is why the few-cluster rule matters". Print it from `team_result.diagnostics.influence()`
   (`kish`) as the weights lesson does (`example-notebooks.md:323`).

4. **Should-fix: the U8 sentence makes the replay a reading of dropout.** The replay redraws
   censoring at random given the replayed past (`validation-methods.md:1739`), so its latent never
   tilts dropout. Fix: no check on the page tilts dropout. Only the drop-one refits change the
   censoring model, which `sensitivity-reading` already says.

5. **Should-fix: P1 relies on a false premise.** The plan says refutation and sensitivity "already
   open Go deeper". The actual order is method evidence, weights, sensitivity, made-up confounder,
   refutation (`nb.txt` headings 797 to 1150). The guide lets them *open* "Go deeper"
   (`example-notebooks.md:116,132`). Fix: move the sensitivity, made-up-confounder and refutation
   lessons right after method evidence. Put the weights lesson and the two new lessons after them.
   State where each new cell goes.

6. **Should-fix: P2 words are not budgeted.** The main path is at 1,975 of 2,000
   (`render_for_reader_review.py`, measured). P2 adds "say which lines matter" and changes
   `identify-reading` and `team-estimate-reading`, and the plan counts only S1's ~5 words. Fix: put
   the which-lines note in a Details dropdown (not counted), or name what gets trimmed. Re-measure.

7. **Should-fix: a fourth full summary.** `evalue` prints the whole `bound.summary()` (about 25
   lines). R12 allows one full summary per page. Fix: print the risk ratio, the two E-values, the
   warning and note [4], which are the lines `evalue-reading` uses.

8. **Should-fix: the wording of the hazard comparison.** "Cannot dip" holds for `one_step` only. An
   iterative hazard fit can dip (`survival.md:694-695`), so tie the guarantee to the one-step
   correction. The default dips because it corrects each horizon on its own (`survival.md:668`),
   not specifically "with few events". "Agree within 0.0004 *because* the curve already rises"
   gives the wrong reason: both fits estimate the same risks. The probe confirms the numbers
   (`rv3.py`: max gap 0.0004, label `experimental`, reason "No registered study covers this
   configuration"). "isotonic moves nothing" needs either a printed value or the derivation: the
   projection leaves a rising curve unchanged, as the printed increments show.

9. **Should-fix: refit-rule exposure.** New cells placed after `refute-generated` become refit cells
   if they read a name a refit cell binds: `contrast_fit`, `day90_name`, `columns` (rebound in
   `refute`), `calibration`, `report`, `test`, `name`. Then `check` cannot pin them
   (`tutorial_semantics/__init__.py:33-40,463-484`). Fix: use fresh names, state that
   `REFIT_CELLS` stays unchanged, or move those pins to `check_refits`.

10. **Should-fix: a malformed dropdown, found while checking.** The `assessment-reading` source ends
    with `:::{dropdown} Details: warning signs in the weights \`cleverly\` flags the fit when more
    than 5% of any group sit at the floor at a check. :::`, all on one line. The sentence became the
    title and the fence never closes. Fix it while editing the section; it adds no main-path words.

11. **Nit: S1 pins.** The 2- and 3-team refits need `n_folds=min(5, J)` (`probe9.py`: 2 teams, SE
    refused; 3, experimental; 4, supported G07; 40, G05.cross_fitted). Pin
    `CLUSTER_INTERVAL_FLOORS["ltmle_cross_fitted"] == 4` and `MINIMUM_T_REFERENCE_CLUSTERS == 3`
    too, beside `FEW_CLUSTER_THRESHOLD == 40`.

12. **Nit: the first fit's in-sample slope.** The figure note says "unpenalized ... 1 by
    construction", but the page's learners use C = 1. Say "close to 1".

13. **Nit: pair the balance figure with its values.** The figure draws each covariate at each check.
    The cell prints only the maximum for each diagnostic. Print the values drawn: 2 covariates × 4
    checks.

14. **Nit: the EC-47 reasoning.** `ModelSpec` does separate `pseudo_learner` (earlier nodes) from
    `outcome_learner` (last node). The real obstacles are two. Learners receive unnamed arrays
    (`rv4.py`: 2, 3 and 4 columns). The only covariate the nodes read asymmetrically is
    `lives_alone`, which is absent from the call model and weak (dropping it moves the estimate
    0.22 SE), so any SDR/LTMLE gap would fall inside the noise. The conclusion stands. The EC-34
    reasoning is sound: the distinction is a property of repeated samples, and the probe shows
    differences of 0.001.

15. **Nit: the ratio is already on the page.** `evalue` prints 0.714 and 0.784, so the new cell adds
    only 0.650. Read it as the ratio the E-value uses, without repeating the reading.

## Re-checks confirmed

S1 (floors), S2, S3, S4 (team evidence at the default R: "binary, a learner outside those studied
and 100 clusters", `rv5.py`), S5, P3 and the U8 ledger rows (`missingness` and `tipping_gamma`
unavailable, F16) all match current main. The labels and reasons for RMST, the ratio and the
hazard fit match the plan. Keeping refutation under "Go deeper" is allowed once finding 5 is
fixed.

**Verdict: implement after fixes**
