# X88 wave B: accuracy review 1 of the cross-fitting rewrite

Branch `claude/project-thread-ejbx32`, HEAD `e8e9559`, base `origin/main` `b0a533eb`. Reviewer
read the reader's view (`persona1/page.md`), the mechanical report (`report-r1.md`), the key, the
notebook diff, the callback diff, `src/cleverly` (sensitivity, refute, plasmode law, inference
status, `make_clustered`), the technical reference, the probe logs and the two registered
`properties.csv` files.

Scope note: this review is of commit `e8e9559`. While it ran, the working tree gained uncommitted
edits to `docs/examples/cross-fitting.ipynb` (prose changes from At a glance onward) that this
review did not check. In that working tree the quoted text of findings 5, 7, 9 and 12 no longer
appears verbatim, so those may already be addressed; findings 1, 2, 3, 4, 6, 8, 10 and 13 still
match. The next round should review the committed result.

**Verdict: REVISE.** Two main-path statements are false (the team-count rule, and "would need
both strengths that large"), and two Go-deeper readings drop the condition their claim needs.
All are small text edits; no fit needs to change.

## Key and Q7

**Q7: approved with one amendment.** It is page-specific (it needs both of this page's lessons:
the in-sample boosted fit, and declaring teams) and not too easy: At a glance names both traps,
but the "why" (training-row errors look small, and the SE is built from them) and the second half
(one team per fold, SE from team totals, enough teams) need the body cells. The cited cells
support it.

Amend the Q7 answer: "fewer than 10 a point estimate only" is false (finding 1). It should read
"40 or more: the usual interval; 10 to 39: a wider t-based interval; 3 to 9: that t-based interval
marked experimental; fewer than 3: a point estimate only." If finding 6 changes the estimate code
comment, update Q5's "continuous with no known range" clause to match.

The other answers (Q1 to Q6) are right and supported by the cells they cite.

Ledger rows to amend:

- `team-clusters-reading` team-count rule: record that the base table was wrong (it said
  "fewer than 10: point estimate only") and that the rewrite corrects it (finding 1).
- `416596d8` "E-value and RV ... neither tests existence: moved to Go deeper": the rewrite does not
  say this; it says "it is not a bound on the bias" (finding 9). Fix the text or the fate.
- `5d478c62` "confidence-limits line ... silence says nothing: moved to Go deeper": the single-split
  bound is no longer printed, so the fate should be "dropped, the single-split default bound is no
  longer printed" (finding 5).
- `71659ec2` "withheld reason in plain words": the plain version lost its condition (finding 4).
- `dc7bd9d7` "no team intercept": the new sentence is misleading on this law (finding 3).
- `protocol-reading` "a cluster declaration cannot repair interference": the fate says simplified
  into protocol-reading, but no sentence there says it. Either restore it (about eight words) or
  record it as dropped, with the reason that interpret keeps the no-interference condition.

No other claim of the old page is lost without a reason. Every condition the ledger lists as
kept is on the page.

## Outputs: no fit or estimate changed

I compared each code cell's stored output between base and HEAD (script in the reviewer's
scratchpad). `setup`, `repeated-folds`, `repeated-bounds`, `evalue`, `protocol` and `identify`
outputs are byte-identical. Every other changed output prints the same numbers in fewer lines or
adds new prints: estimate 0.15731 / 0.005444 / [0.14664, 0.16798]; in-sample 0.1553 / 0.0040;
teams 0.1237 / 0.1256, SE ratio 1.54; assessment 0.0239, 0.0063, ESS 1137.7/1454.9 (now rounded),
slope 0.9611, in-sample ESS 1235/1491; fold-check -0.16498, 0.09499, 0.2008, 0.0035138 vs
0.0035642; bounded 0.13788, bias -0.07536; plasmode 0.11654, 0.02134, 0.9906, 0.945; surface rows
identical. The only timestamp change is the estimate cell's provenance line. The cell order changed
(`sensitivity` now runs before `repeated-folds`, and its four benchmark refits are new), but every
fit carries `random_state=34` and the downstream outputs are unchanged, so no random draw moved.
The new data-cell prints (arm means, 0.185) read the frame only.

The fast tier (`-k cross`, 5 passed) and the slow tier
(`pytest tests/unit/test_documentation_runtime.py -k cross -m slow`, 1 passed in 139 s) pass on the
working tree, which holds an uncommitted fix to the callback (finding 16).

## Word budget and dropdowns

Main path 1,993 of 2,000. The seven dropdowns hold formulas (the cap, the Donsker and rate
conditions, the team variance), exact definitions (`cf_y`, `cf_d`, `rho`, Remark 8), and probe
numbers. None holds a main-path explanation: the failure-mode dropdown's "they do not repair a slow
learner, poor overlap, or confounding" is an exact condition, and the team dropdown's misspecified
outcome model is the condition the team estimate relies on. The fixes below are budget-neutral on
the main path if the suggested cuts are taken; rerun the mechanical report after the edit.

## Findings

### 1. Team-count rule is false below 10 teams (blocking, main path)

- Cell: `team-clusters-reading`.
- Text: "with 10 to 39, a wider one based on the $t$ distribution; with fewer than 10, a point
  estimate only."
- Wrong: from 3 to 9 clusters the fit still reports a $t_{J-2}$ interval, labelled experimental.
  Only below 3 does it report a point estimate only. The base page's table had the same error.
- Evidence: `src/cleverly/_inference_status.py` (`MINIMUM_INTERVAL_CLUSTERS = 10`: "From
  MINIMUM_T_REFERENCE_CLUSTERS to one below it the fit takes "few_cluster_plugin", which shows a
  labelled interval on t(J - 2)"; `MINIMUM_T_REFERENCE_CLUSTERS = 3`: "A fit that reads fewer ...
  reports its point estimate only"). `docs/technical-reference/inference.md`, Clusters: "From 3 to
  9 clusters ... the fit takes "few_cluster_plugin" and shows its interval on $t_{J-2}$ under the
  experimental label."
- Fix: "With 40 or more teams, as here, the fit reports the usual interval; with 10 to 39, a wider
  one based on the $t$ distribution; with 3 to 9, that wider one marked experimental; with fewer
  than 3, a point estimate only." (+7 words.) Cut to pay for it: `estimate-reading` "In the full
  summary above, `psi` is the estimate." (−9; the bottom prints carry the answer and the reading
  already quotes them). Amend the Q7 answer.

### 2. "would need both strengths that large" is false (blocking, main path)

- Cell: `sensitivity-reading`.
- Text: "The robustness value is 0.419 (0.398 for the interval's lower limit): a confounder would
  need both strengths that large to erase the effect."
- Wrong: the robustness value is the smallest *equal* strength that erases the effect. A
  confounder with both strengths below it cannot erase the effect, but one with unequal strengths
  can do it with one side below it. The page's own next paragraph shows this: at `cf_y = 1`, a
  weight-side strength of 0.208, below 0.398, pulls the lower limit to zero. For the point
  estimate, at `cf_y = 1`, `cf_d` of about 0.232 suffices (bias $=\sqrt{c_y c_d/(1-c_d)}\cdot
  0.28648 = 0.15731$).
- Evidence: `robustness_value` and `omitted_variable_bounds` in
  `src/cleverly/sensitivity/omitted_variable.py`; stored `sensitivity` output (0.208); repeated
  bounds summary "a confounder with cf_y = cf_d = 41.3% ... would move the estimate to 0".
- Fix (same length): "...: a confounder with both strengths below that cannot erase the effect."
  The next paragraph then reads as the unequal case. Add a callback witness:
  `assert namespace["tipping_cf_d"] < robustness["rva"]`, which fails if the sentence ever becomes
  true in the "both" sense. The merged pilot (`point-treatment-tmle.ipynb`,
  `sensitivity-reading`) carries the same sentence; it needs a follow-up outside this change.

### 3. The team plasmode tests the team interval only for independent teammates (should fix)

- Cells: `plasmode-heading` ("The team fit gets a stronger version of this check, which also
  tests its interval") and `plasmode-reading` ("The simulated outcomes carry the teams only
  through the resampled characteristics and offers, with no extra team effect, because `cleverly`
  adds one only for a continuous outcome.").
- Wrong: in `make_clustered` the two recorded characteristics are drawn independently for each
  patient; only the unrecorded latent is shared within a team. The plasmode redraws each offer from
  a logistic model in those characteristics and each outcome from a Bernoulli model with no team
  term. So the simulated outcomes carry no team dependence at all. The passing standard-error
  ratio (0.9906) and coverage (0.945) show that the team-level SE is right when teammates are
  independent; they do not show that it captures the within-team dependence the earlier comparison
  measured. "carry the teams only through the resampled characteristics" reads as some team
  dependence remaining. The plasmode description itself (whole teams resampled, offers from an
  unpenalized logistic model fitted once, clipped) is accurate.
- Evidence: `clustered_dgp` in `src/cleverly/datasets/synthetic.py` (covariates `W1`, `W2`;
  shared latent is `w[:, 2]`, hidden); `DGP` latent sharing at `synthetic.py:375-378` (only the
  last latent is shared); `PlasmodeLaw.fit` in `src/cleverly/validation/_point_generated.py`
  (`LogisticRegression(C=np.inf)`, clipped; `cluster_sd` intercept only for Gaussian).
- Fix (Go deeper, no budget): heading "...which also tests its interval, though only for
  teammates whose outcomes are independent." Reading: "In these data the characteristics do not
  depend on the team, so the simulated outcomes have no team effect at all (`cleverly` adds one
  only for a continuous outcome). The pass shows that the team-level standard error is not too
  wide when teammates are independent, not that it captures the dependence shown earlier."

### 4. The withheld standard-error ratio lost its condition (should fix)

- Cell: `bounded-reading`.
- Text: "The refits keep the same patients, so their spread leaves out the part of the standard
  error that comes from sampling new patients, and the check does not print a standard-error ratio
  or coverage for this fit."
- Wrong: holding the patients is not enough by itself. `refute` withholds the two readings only
  when the covariate part of the curve is nonzero on the generated law, that is, when the simulated
  effect varies with the characteristics. With an effect that is the same for every patient, a
  held-design refit prints both. As written, the reader learns a false general rule.
- Evidence: `src/cleverly/validation/refute.py:3986-3992` ("The held design reads the SE ratio and
  coverage only where the covariate part of the curve is identically 0 on this law");
  `PointTarget.covariate_part_vanishes` in `_point_generated.py`; the `generated_outcome`
  `se_ratio_band` row in `_interpretation.py` (X82 plan 5.5.1); base output "withheld (covariate
  part of the curve)".
- Fix (Go deeper): "The simulated effect differs from patient to patient, and the refits keep the
  same patients, so their spread leaves out the part of the standard error that comes from drawing
  new patients. The check therefore prints no standard-error ratio or coverage for this fit." A
  callback witness is optional: the target's `covariate_part_vanishes` is false here.

### 5. The single-split silence refers to an output the page no longer prints (should fix)

- Cell: `repeated-bounds-reading`.
- Text: "The single-split bound prints no such line, and that silence says nothing either way
  about its calibration."
- Wrong: the base page printed `bounds.summary()` in the sensitivity cell; the rewrite prints only
  the robustness values and the benchmark table, so there is no single-split bound summary to
  compare. The callback assertion `"confidence limits:" not in stored_output(NOTEBOOK,
  "sensitivity")` (in both `_check_sensitivity` and `_check_refutation`) is now vacuous: the cell
  never calls `summary()`, so it cannot fail.
- Fix: delete the sentence and both assertions, or print the default single-split summary and keep
  them. Deleting is simpler; record the ledger fate as dropped.

### 6. The unbounded-outcome advice points to the failure the page warns about (should fix)

- Cell: `estimate`, code comment.
- Text: "A continuous outcome with no known range cannot use out-of-fold predictions in cleverly,
  so fit it with CrossFitting(enabled=False)."
- The refusal is real (`TMLE._refuse_unbounded_cross_fitted_scale`, `cv-tmle.md` "The refusals a
  caller can meet"). But the bare remedy sends the reader to an in-sample fit with the same
  boosted learners, which the next section shows gives an interval that misses one time in four.
- Fix (code comment, outside the budget): "... so fit it in sample with
  CrossFitting(enabled=False), and then use models that cannot memorize their rows, such as a
  linear model: the in-sample section below shows what boosted models do there." Update Q5.

### 7. The verdict reason is wrong for `random_common_cause` (minor)

- Cell: `refutation-reading`.
- Text: "`cleverly` gives a pass or fail only when a simulation study backs the check for this
  kind of fit, and none covers boosted models."
- Wrong: no study backs `random_common_cause` for any fit (it is always `L0`; `_POINT_READINGS`
  in `src/cleverly/validation/_interpretation.py` lists placebo, subset and negative control
  only). For `subset`, the nearest row differs on the learner and on the refit count (5 against
  20).
- Fix (shorter): "The `verdict` column reads `descriptive`: no simulation study backs
  `random_common_cause` for any fit, or `subset` for boosted models and 5 refits." The callback
  comment "no registry row covers a TMLE with boosters" needs the same correction.

### 8. The conclusion's "about twice" needs "at least" and a target (minor, main path)

- Cell: `interpret`.
- Text: "a missing confounder would need about twice the weight-side strength of any recorded
  characteristic to overturn the result."
- The 0.208 is computed at `cf_y = 1`, the largest score-side strength, and `rho = 1`, so it is the
  least weight-side strength that does it; and "overturn" here means pulling the lower 95% limit to
  zero. As written it is true but vague.
- Fix: "...would need at least about twice the weight-side strength of any recorded
  characteristic to pull the interval's lower limit to zero." (+6.) Cut: At a glance "Two traps
  lie on the way:" to "Two traps:" (−4), and finding 7's shorter sentence (−4).

### 9. The E-value reading changed a claim and repeats finding 2's pattern (minor, Go deeper)

- Cell: `evalue-reading`.
- Text: "A missing confounder would need a risk ratio of 3.09 with both the offer and the score
  ... and a weaker link to one can be offset by a stronger link to the other." and "it is not a
  bound on the bias."
- The first sentence states the "both" reading and then retracts it. The second replaced the
  ledger's claim (neither the E-value nor the robustness value shows whether such a confounder
  exists).
- Fix: "If both links were equally strong, each would need a risk ratio of 3.09 ...; a weaker link
  to one can be offset by a stronger link to the other." End with "Neither the E-value nor the
  robustness value shows whether such a confounder exists."

### 10. "rises by a gain of 1.4480" (minor, dropdown)

- Cell: `sensitivity-reading` Details.
- `gain_y` is $\sigma^2_{short}/\sigma^2_{long} - 1$ (`BenchmarkResult.gain_y`), so the remaining
  variance rises by 145%, to 2.45 times its value. Fix: "rises by 145% (a gain of 1.4480)".

### 11. The team-variance formula drops its scale (minor, dropdown)

- Cell: `team-clusters-reading` Details.
- Text: "The team variance is the variance of the team totals of each patient's contribution, times
  $m/(m-1)$ for $m$ teams."
- `inference.md` Clusters: $\widehat{\mathrm{Var}}(\hat\psi) = \frac{m}{n^2}\cdot\frac{1}{m-1}
  \sum_c (S_c-\bar S)^2$. Fix: give that formula (dropdowns hold formulas), or say "the estimate's
  variance is $m/n^2$ times the sample variance of the team totals, with divisor $m-1$".

### 12. "removes the dependence on one split" (minor, Go deeper)

- Cell: `repeated-folds-reading`. The median of three splits still depends on which three were
  drawn. Fix: "reduces".

### 13. "only because" overstates (minor)

- Cell: `assessment-reading`: "The in-sample fit looks better (0.90 for the treated) only because
  overfit probabilities hug the observed offers." The probe shows the in-sample ratio is higher on
  all 200 draws, not that overfitting is the only cause. Fix: "looks better (0.90 for the treated)
  because overfit probabilities hug the observed offers, which is no reason to prefer it."
  (Budget: +5; take it only with another cut, or keep "only because" and drop "only".)

### 14. Callback: the benchmark ordering checks have no nonzero witness

- `_check_sensitivity`: `min(bounds, key=...ci_lower) == "discharge_risk"` and
  `max(bounds, key=...bias) == "discharge_risk"`. `discharge_risk` is the first key, so if
  `omitted_confounding(benchmark=record)` ignored the record and used the default 0.03 strengths,
  all four bounds would tie and both assertions would still pass (ties return the first key), as
  would `all(ci_lower > 0)`.
- Fix: for each record assert `(bound.cf_y, bound.cf_d) == (record.cf_y, record.cf_d)`, recompute
  `bias == sqrt(cf_y * cf_d / (1 - cf_d)) * sqrt(sigma2 * nu2)` to 1e-9, and assert the four biases
  are distinct. The bisection check from both sides (`tipping ± 1e-3`) is a good witness and should
  stay; add the `tipping < rva` assertion from finding 2.

### 15. Callback: the robustness-value checks left the fast tier

- `sensitivity` is now a refit cell (its `benchmark` calls refit), so the fast tier skips it, and
  every robustness-value assertion (RV in 0.40 to 0.45, the law's $\nu^2$, the 0.409
  recomputation, `at_rv`) moved from `check` into `_check_sensitivity`, which only `check_refits`
  (slow gate) calls. The prose decimals are still compared with stored outputs, but the seeded
  relations no longer run on every pull request.
- Fix: split the cell into `sensitivity` (RV and $\nu^2$, no refit; its RV checks back in `check`)
  and `sensitivity-benchmarks` (the refit table and the bisection, in `check_refits`). Update
  `EXPECTED_REFIT_CELLS`. The stored outputs are already two blocks, so the page reads the same.

### 16. Callback: HEAD's exact float equality; commit the working-tree fix

- HEAD has `record.cf_y == record.gain_y < 1.0`. The two are computed by different formulas
  (`(r2_long - r2_short) / (1 - r2_long)` against `sigma2_short / sigma2_long - 1`) and need not be
  bitwise equal. The working tree holds an uncommitted change to
  `np.isclose(record.cf_y, record.gain_y, rtol=1e-12, atol=0.0) and record.cf_y < 1.0`; the slow
  gate passes with it. Commit it.
- Nit: six comment lines in the callback exceed the 100-column limit (lines 80, 94, 146, 158, 188,
  211); ruff does not flag them, but rewrap them.

### Checked and correct

- Plasmode description (whole teams resampled; offers from an unpenalized logistic model in the
  characteristics, fitted once and clipped; Bernoulli outcome with a declared effect): matches
  `PlasmodeLaw.fit`.
- Sensitivity sides: `cf_y` (share of the score's remaining variation) and `cf_d` (share of the
  weights' second moment that only the confounder adds); benchmarks with `rho = 1` (asserted);
  `discharge_risk` gain 1.448 clipped to 1; largest shift 0.0621 reproduces as
  $\sqrt{0.0449/0.9551}\cdot 0.28648$; lowest limit 0.0860; strongest weight side
  `prior_utilization` 0.1058; tipping 0.208, ratio 1.97 ("about twice"), both sides checked.
- Continuous outcome with no known range refused under cross-fitting: correct
  (`TMLE._refuse_unbounded_cross_fitted_scale`), apart from finding 6's advice.
- `seed_spread` (fresh-seed refits with no noise column; noise refits reuse the fit's seed) and
  `subset` (70% refits against the subsample reference): correct.
- Probe numbers: 153/188 of 200, SE/SD 0.70/0.93, bias −0.0024/0.0003, ratio 0.68 to 0.73, slope
  0.90 to 1.01, 196 of 200, 1.9%, $\nu^2$ 4.83 and mean 4.50, RV 0.409, 46% of teams, 400-refit
  bounded probe (2,071 s, −0.03615 in (−0.1341, 0.06185), passed): all match the logs.
- Registered studies: `crossfit_overfitting` n = 500, 400 replicates, coverage 0.5225 and 0.945,
  truth 0.16286 (this law); `clustered_inference` n = 2000, 2400 replicates, coverage 0.84125 and
  0.9475, truth 0.10405 (the binary team law, teams of 10).
- Default `HistGradientBoostingClassifier` below 10,000 rows giving too extreme probabilities:
  matches `docs/development/example-notebooks.md` rules for code cells.
