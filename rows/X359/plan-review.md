**Verdict: amend then implement.**

Read: plans commit `b06d822ab`, `rows/X359/plan.md` rev 1. Code: cleverly-tmle `6c3037aeb`. Findings: 0 blockers, 3 majors, 9 minors, 1 nit.

The theory of the shift form is right, and a fresh prototype and fresh draws agree with it. The three majors are gaps in the study's machinery, in the hardest inputs tried, and in what the fit says about itself. None needs a new design.

All commands ran with `OMP_NUM_THREADS=1`, two processes, `PYTHONPATH=/home/user/w/tmle` and `/home/user/w/tmle/.venv/bin/python`. The scripts are in `/tmp/x359-review`. `X359/evidence` there is a copy of the plan's scripts with `Pool(2)`. `own.py` was written from section 2 of the plan and not from `fixed.py`. It uses a linear fluctuation, and it gives the plain Wald interval.

## Plan claims checked

| claim | verdict |
| --- | --- |
| `P_0 C = 0` for every `Q_r` that is a function of `W` | right |
| the estimate is asymptotically linear with the reported curve, and no nuisance need be consistent | right under the stated condition (`Q̄*` and `Q_r` cross-fitted or Donsker, with an `L_2` limit). The condition matters in practice: finding 2 |
| `Q*` may depend on `C` | right. `P_0 D*(Q, g_0)` is zero at the true `β` for every `Q`, so a data-dependent target adds no bias |
| under (10) with declared probabilities, `Q̄` moves by order one | right. The score is of order `n^{-1/2}`, the information of order `n^{-1}`, so the coefficient grows as `n^{1/2}` and the covariate shrinks as `n^{-1/2}` |
| truncated denominators keep `P_0 C = 0` | right, but a fit never reaches this case: finding 4 |
| weights that depend on treatment or outcome | right. A declaration beside weights is the mechanism of the weighted law, and the `"sample"` reading refuses a guard (`_check_drtmle`), so the weighted mean of `C` is zero. The plan should say this |
| clusters | right. Each row's term has mean zero, and the curve is summed in clusters |
| one-pass form: consistent when either nuisance is right | right. The point solves (8) at `(Q̄*, g*)`, and each solve moves its fit by `O_P(n^{-1/2})` in `L_2` on the side that is consistent |
| holding the columns of (9) at `ĝ` is second order | right when the mechanism is consistent. With a wrong mechanism and a right `Q̄`, `Q_r` is noise and (9) moves `g` by order one, the mirror of E2. The point stays consistent and the interval is withheld, so nothing shown is wrong |
| `solve_with_reduction`, `reduced_correction_parts`, the score and correction checks work as described | right |
| `_plan_items` (`:1235`) | the method is `_plan_extras`, `drtmle.py:1226`: finding 13 |
| probabilities outside `g_bounds` are "covered" | wrong: finding 4 |
| `solve_submodel` needs no new argument, and thresholds read the reported curve | both cannot hold: finding 5 |
| numbers of 2a against `results.txt` | right, except the tree coverage in finding 11 |
| the decision not to withhold first | supported. In law `strong`, failing fits cover as well as passing ones. In law `two`, continuous, 1,000 rows, passing fits cover 0.951, 0.882, 0.902 and failing ones 0.978, 0.934, 0.890 |
| new cell, control ratio 1.26 | right: 1.235 on 6,000 fresh draws |
| new cell, each arm passes with probability above 0.99 | slightly too high: finding 7 |
| `dr_glm_4k` keeps its gate | right. 1.134 against 1.07 is 10 SDs of the ratio at R = 17,600 |
| under 6 CPU hours | wrong: finding 9 |

Other commands behind the numbers below: `python lib.py` (findings 3, 4, 6 and 8), `python k.py` (6,000 fresh draws, finding 7: ratios 0.9799, 0.9756, 0.9829, spread constants 0.716, 0.708, 0.679, control ratios 1.126, 1.114, 1.235), `python ship.py` (finding 2). Finding 9 is `seconds` times replications over the groups of `projection_methods.py`, with 0.55 s and 5,600 draws for the new group: 25,278 s, and 1,760 s for a 3,200-draw pilot.

**Rerun of the feasibility check.** `fixed.py 200 0 two continuous cubic 1000,4000`: the shift form covers 0.955, 0.925, 0.905 and 0.965, 0.925, 0.970, with spreads of 0.852, 0.910, 0.823 and 0.915, 0.893, 0.770 of the TMLE projection's. This agrees with the plan within Monte Carlo error (0.015).
`WHICH=tmle,shift fixed.py 8000 100000 two continuous cubic 4000`, fresh seeds: coverage 0.947, 0.942, 0.945 (TMLE projection 0.947, 0.940, 0.942), SE over spread 0.990, 0.970, 0.976, spread 0.874, 0.877, 0.801.

**Own inputs.** `own.py 2000 <n> <law> <learner>`, 2,000 draws a row, Monte Carlo error 0.005 at 0.95:

| input | TMLE projection: coverage | shift form: coverage | shift form: SE over spread |
| --- | --- | --- | --- |
| confounded, 1,000 rows, trees with 5 rows a leaf | 0.946, 0.932, 0.933 | **0.897, 0.898, 0.900** | 0.838, 0.850, 0.856 |
| the same, 4,000 rows | 0.944, 0.941, 0.941 | **0.905, 0.891, 0.893** | 0.850, 0.837, 0.863 |
| 1,000 rows, one nearest row | 0.946, 0.932, 0.933 | **0.684, 0.660, 0.689** | 0.517, 0.497, 0.525 |
| 1,000 rows, trees with 40 rows a leaf | 0.946, 0.932, 0.933 | 0.943, 0.933, 0.929 | 0.958, 0.959, 0.949 |
| confounded, 100 rows, cubic | 0.925, 0.846, 0.864 | **0.876, 0.782, 0.854** | 0.757, 0.589, 0.729 |
| 1:9 trial, 200 rows | 0.865, 0.823, 0.825 | 0.863, 0.817, 0.821 | 0.777, 0.752, 0.755 |
| 1:9 trial, 1,000 rows | 0.936, 0.913, 0.916 | 0.936, 0.912, 0.916 | 0.954, 0.916, 0.919 |
| 1:1 trial, 100 rows | 0.943, 0.925, 0.923 | 0.943, 0.921, 0.921 | 0.972, 0.922, 0.949 |

I did not simulate weights, clusters or a pair of three arms. I checked those by the argument above only.

## Major

**1. The rerun of `projection-methods` stops at its own check, and the plan does not say so.**
Evidence: `study.check_rows` calls `tests/canonical/projection_methods/first_run.py`, `check`. It compares the primary and the rows of `dr_known_4k`, `dr_both_4k` and `ctmle_points_4k` with the run at `c566a4c2`, and raises `RuntimeError` above a relative difference of 1e-9, "nothing publishes". This row changes the first two groups and the primary on purpose. The plan only says that the C-TMLE group must reproduce.
The design test also refits one replicate of three probes against committed rows at 1e-9 (`test_a_probe_replicate_refits_to_its_committed_row`), pins the limit of the declared guard to 1.12 to 1.16 (`test_equation_10_moves_the_conservative_ratio`), derives `PLANNING_RATIO` and the ladder's planning biases from the old probes, and checks that the study page quotes them. The study's docstring and its `d_star_reading` text describe equation (10) for `dr_known_4k`.
Fix: list these edits in section 5. Limit the first-run check to `ctmle_points_4k`, and drop the primary from it. Regenerate `projection_methods_limit.csv` and `projection_methods_probes.parquet` on the new code before the declaration, and add their cost. State which design numbers come from the new probes and which stay as history. Keep the registered sizes.

**2. The hardest input for the shift form was not tried: an in-sample `Q_r` that follows single rows. The interval is then too short at every size.**
Evidence: the table above. With 5 rows a leaf the shift form covers 0.89 to 0.90, the SE is about 0.85 of the spread, and 4,000 rows are no better than 1,000. The TMLE projection covers 0.93 to 0.95 on the same draws. The reason is that `Q_r` at a row then depends on that row's own `A` and `Y`, so `P_0 C = 0` does not apply to it.
The plan tried 40 rows a leaf only, and its texts (2a.1, sections 6 and 7) say that the interval no longer needs a consistent `Q_r`, without the condition. Fitting `Q_r` out of fold cures it: `own_cf.py 2000 1000 conf tree5` gives 0.946, 0.932, 0.933, and at 4,000 rows 0.949, 0.935, 0.941.
The shipped loop is far worse here (`ship.py`, 150 draws: 0.107, 0.153, 0.000 with 5 rows a leaf), so this is no reason against the repair. The in-sample Donsker gate of the support key reads the reduced learners (`_support.py`, `_in_sample_learners`), so such a fit should read `experimental`, but its interval is shown.
Fix: put this input and its numbers in 2a.3. Write the condition (Donsker class, or cross-fitted) beside every sentence that says that `Q_r` need not be consistent: `conditional-effects.md`, the limits of `T49.drtmle.known` and of the new row. Add a test that a tree `Q_r` in sample reads `experimental`. Say in the user guide that a flexible reduced learner needs cross-fitting.

**3. The records and the summary would still say that equation (10) was solved, and one record cannot hold the declared form.**
Evidence, by reader:
- `ReducedSet.__post_init__` (`estimators/reduced.py`) refuses an absent regression. Run: "gr2 must be finite for reduction='univariate'". The plan says that the declared form does not fit `g_r1` and `g_r2`, and does not say what the set holds. A placeholder would reach `reduced_correction_parts`, which builds `D*_Q` for every guard, and `_term_rows`, which prints `D*_Q` rows and a `gr1_margin` from it.
- `extra["drtmle"]` (`ReducedFit.guard`) is not in the plan. The summary header, the guard note and `GUARD_SENTENCES["g"]` ("The fit solved the extra equations meant for a wrong treatment model") read it. With the default guard and declared probabilities that sentence becomes false. If the effective guard is stored there instead, `_reduction_configuration_refusal` (`drtmle.py`) sees a changed guard and refuses every truncation curve.
- `group_clipping` (`sensitivity/positivity.py:1262`) reports no clipping count when a reduction record exists, because the mechanism "was targeted". In the declared form it is not moved.
- `_in_sample_learners` adds the two `g_r` learners, with their fallback to `treatment_learner`. An unset learner that is never fitted would keep a declared fit `experimental`.
This is also the answer to the scope question. Dropping (10) is not a change of what the guard protects against, since a declared mechanism cannot be misspecified by a fit. It becomes a silent change if the only trace is a field of an internal record.
Fix: add these four readers to section 3. Let `ReducedSet` say that the two families are absent, and give no `D*_Q` row then. Keep the declared guard in `ReducedFit` and add the effective one beside it. Let the note of the summary say that equation (10) was left out because the probabilities are declared. Test the rendered text at each guard.

## Minor

**4. The route "probabilities outside `g_bounds`" is refused today, not covered.** Run: `g_bounds=(.3, .7)` on law `two` raises `CapabilityError`, "treatment_probabilities has 242 values outside the truncation bounds". The check is in `tmle.py`, before any learner, and the truncation curve refuses such a bound too. So `ḡ = g_0` in every fit. Fix: mark the route refused, and run the mutation "truncated probability in the residual" on `reduced_correction_parts` directly, since no fit can reach it. The simpler form with one probability is enough.

**5. The thresholds under `stopping=` would not read the reported curve.** `_rule_state` (`fluctuation/iterative.py`) forms its contributions from the response it is given, which is `Y − h c`. It does not know `C`, which is of order one. Section 2a.2 says that thresholds read the reported curve, and section 3.4 says that the solver gets no new argument. Fix: pass the curve's extra term to the rule, or say that the threshold reads the shifted score, and test it.

**6. The refusals contradict "`guard=()` unchanged".** `guard=()` with `update_order="benkeser"` and `max_outer=7` fits today (run). Section 1 refuses both options with every `effect_modification=`. Fix: refuse for a non-empty guard only, or list the change.

**7. The new cell is sized at a ratio that its own evidence does not show.** `fixed.py` gives 0.953 for the second coefficient at 4,000 rows, and the plan sizes at 0.985. My 14,000 fresh draws (`fixed.py` and `k.py`) pool to 0.986, 0.972, 0.979, with a spread constant of at most 0.72. At R = 5,600 the arms pass with probability 1.000, 0.979 and 0.998, together 0.977. The size is good enough, the stated probability is not. The stop rule of 2a.4 (outside 0.95 to 1.05 in a 3,200-draw pilot) fires by chance with probability 0.033 on the second arm. Fix: use these ratios, and let the stop rule read the pilot's 99% interval.

**8. The stop rule "1e-8 of a standard error against the prototype" cannot hold for standard errors.** For `guard=()` the library's point equals the prototype to 1e-14 SE, but its standard errors are 1.008, 1.015 and 1.009 times the prototype's, because of the leverage correction. Fix: compare the point and the first-order curve, as the design test does with `_first_order_curves`.

**9. The budget is wrong.** At the registered seconds the DR groups, the primary and the new group take 7.0 CPU hours, and the pilot 0.5 more. The plan says under 6. Finding 1 adds the probes. Fix the number.

**10. Small samples.** At 100 rows with cubic regressions the shift form loses up to 0.064 of coverage against the TMLE projection (0.782 against 0.846). The plan stops at 300 rows, where the loss is 0.013. `few_cluster_point_estimands` runs this estimator at 8 clusters, and the plan gives no probe of it. Fix: add the number to 2a.3, and probe that cell with a few hundred draws before the rerun is declared.

**11. One quoted range is too good.** "Trees: the shift form covers 0.94 to 0.95 at 4,000 rows" holds for laws `two` and `strong`. `results.txt` has 0.939, 0.935, 0.945 for `score` and 0.936, 0.929, 0.963 for `trial`. The TMLE projection reads the same on `trial` (0.928). Fix the sentence.

**12. The order against X356 is right, but the two plans contradict each other.** X356 rev 3, sections 1, 8 and 9, says that X359 comes after it and builds on its canonical columns, and that plan is waiting for its independent review. Building X359 first deletes X356's section 3.4 and most of its record tests. Fix: agree the order in both rows before either starts, and return X356 to planning so that no review is spent on a mapping that will not be built.

## Nit

**13.** `_plan_items` should read `_plan_extras`. That count must also hold the initial fit of the reduced set, which `_nuisances` makes before targeting, so the declared form fits `Q_r` twice.

## The other checks

- **Vanishing components (check 5).** No finding beyond 4. `C` has a nonzero witness and mutations for its sign, for the curve and for the target. Equation (10) has a law where it is nonzero. The denominator of `D_A` is caught by the test of the curve's mean.
- **Studies (check 6).** The rerun is justified under the second reason of the rules: the estimator behind the verdict changes. The red-cell reading is declared. The new control can fail: a fit that drops `C` from both places is the TMLE projection, whose ratio is near 1 and below 1.07.
- **Readers (check 7).** The missing ones are in finding 3. `score.py` skips an absent mechanism and an empty score, `replicate.py:559` skips a fit with a reduction record, the omitted-variable bound refuses a DR-TMLE fit unless the user assumes a consistent mechanism, and `reported_mechanism` returns the declared probabilities.
- **Docs (check 8).** The list relies on `tests.docs_impact` for the rest. Name these too: `dr-tmle/supported-estimands.md`, `scope-and-refusals.md` and `user-guide/settings.md` (the two refusals), `user-guide/methods-learners.md` (`update_order=`, `max_outer=`), `evidence.md` and `method-evidence/validation-grid.md` (the new row).
- **Nuisance standard (check 10).** No finding. No learner is added, and no label reads a learner's class beyond the shipped Donsker gate.
- **X351 and X333 (check 12).** No finding. The span step does not touch (8), so it cannot hide a rank failure that X333 refuses. Step 4 also needs `P_n h hᵀ` to be invertible, which X333's refusal gives.

## Open questions

1. No estimated coefficient for `C`. I agree. It adds estimation where the sample is small, which is where the form is weakest (finding 10).
2. Yes, `guard=("Q",)` may read `supported` through the effective guard, if the equality test of section 4 covers the point, the curve and the interval. The key must use the effective guard only when the fit divides by the declaration. `("g",)` with declared probabilities should then read the ordinary TMLE projection's row, or the plan should say why not.

## Remediation in rev 2

Every finding was taken. The scripts of this review are in [evidence-review](evidence-review/), with the path to the plan's own scripts made relative; run them from that folder.

| finding | where fixed in [plan.md](plan.md) |
| --- | --- |
| 1 first-run check, probes, pinned tests | section 5, "The study's own checks change first" |
| 2 in-sample `Q_r` that follows single rows | the condition in section 2, the numbers in 2a.3, the label test in section 4, texts in sections 6 and 7 |
| 3 four readers | section 1, "The guard in force"; section 3, items 9 and 10; the summary test in section 4 |
| 4 `g_bounds` | route marked refused; mutation moved to `reduced_correction_parts` |
| 5 `stopping=` | section 3.4, and a test |
| 6 `guard=()` | the refusals need a guard |
| 7, 8 sizing and stop rules | sections 5 and 2a.4 |
| 9 budget | section 5 |
| 10 small samples | 2a.3, and a probe with a declared consequence in section 5 |
| 11 tree range | 2a.1 |
| 12 order with X356 | section 8; X356 is paused |
| 13 `_plan_extras` | section 3.8 |
| other checks | weights and the wrong-mechanism remark in section 2, pages in section 7 |
| open questions | section 9 |

## Repeat review of rev 2

**Verdict: amend then implement.** Read: plans commit `4d08b65f6`, code cleverly-tmle `6c3037aeb`, the changed text only. 11 of 13 findings are closed and 2 are closed in part. New: 0 blockers, 1 major, 4 minors. Each fix is a few lines of text and changes no theory. A check of those lines is enough, without a third review.

| finding | state |
| --- | --- |
| 1 the study's own checks | closed in part. The run no longer stops at the first-run check. New findings 15, 16 and 17 are about the same table |
| 2 in-sample `Q_r` that follows single rows | closed. The condition stands beside the claim in sections 2, 6 and 7, and the numbers and the label test are there |
| 3 the four readers | closed for those four. Other readers of the guard remain: new finding 14 |
| 4 `g_bounds` | closed |
| 5 `stopping=` | closed in part. The term as written does not give the right threshold: see below |
| 6 `guard=()` | closed |
| 7 sizing of the new cell | closed |
| 8 comparison with the prototype | closed |
| 9 budget | closed |
| 10 small samples | closed as an evidence gap. The new probe rule needs work: new finding 18 |
| 11 tree range | closed. One detail: the `strong` tree run in `results.txt` is the cross-fitted one, so say so |
| 12 order against X356 | closed |
| 13 `_plan_extras` | closed |

**What is left of finding 5 (minor).** Three points of section 3.4 do not match `_rule_state` and `rule_contributions`.
- The solver receives only the shifted response `Y − h c`, so it cannot "form its contributions from the observed response".
- For a projection a contribution is the score column `h (Y − Q̄)`. It leaves out the plug-in part `φ(τ − φᵀβ)`, so it is not the reported curve, today or after the change.
- `stopping="sample_size"` has the threshold `1/n` and reads no curve, so the mutation "`C` left out of the rule" cannot fail there.

Fix: let the optional term be `w (C − h hᵀc)`, one row by `p` columns on the scaled outcome, multiplied by `span`, and subtract it from the contributions at the shifted response. That equals `w (h (Y − Q̄) − C)`. `StopContext.restrict` must slice it. Write "the score column less `C`" instead of "the reported curve" in 2a.2, 3.4 and 4, and run the mutation under `scaled_var` only.

### New findings

**14. Major. The guard in force does not reach every reader, and the registered row would stop matching.**
- *The support row.* Section 3.10 puts the guard in force in the key, so a declared fit has `guard=("Q",)`. Section 6 says that `T49.drtmle.known` "keeps its key". That row takes `guard=("Q", "g")` from `default_options` (`_support_families/_build.py:77`), and rows with different guards are different rows (`_support_families/_drtmle.py:140-145`). As written, every declared projection would lose `supported`.
- *`("g",)` against `guard=()`.* Section 4 asks for the same label. These readers use the declared guard: `_foldwise()` sets `reduced_crossfit` in the key (`_support.py:2817`), and it also fits the leave-two-out designs and refuses fewer than three folds. `_uses_corrections()` sets `solved_corrections`, which `assessment.py:1523` and `:1824`, `positivity.py:1478` and `_tilt_targeting.py:423` read. `_inference_status` withholds the interval under weights declared estimated.
- *The fit record.* `validation/_fit_record.py:493` prints "guard Q and g".

Fix: add one method on `DRTMLE`, `guard_in_force(data)`, and use it in all of these for projections. `_foldwise` and `_uses_corrections` take no data today, so say how they get it. Give `T49.drtmle.known` and `T49.drtmle.known.continuous` the option `guard=("Q",)`, and correct section 6. Run the equality test of `("g",)` and `guard=()` cross-fitted, with two folds, and with estimated weights too.

**15. Minor. Regenerating the probe files deletes the history that the plan keeps.** `PLANNING_RATIO`, `pooled_ratio()`, `planning_rungs()`, the spread constant and the page's quotes are all read from the two files that section 5 regenerates. After that, `pooled_ratio()` would pool the first run of the old estimator with probes of the new one, and the tests that pin 1.108 and 0.681 fail. Fix: keep the old blocks under their own names with their commit, write the new probes as new blocks, and say which test reads which.

**16. Minor. The new band of `test_equation_10_moves_the_conservative_ratio` comes from a number of another kind.** 1.134 is a Monte Carlo ratio at 4,000 rows. The test reads the mean of two fits at 200,000 rows, each the reported SD of the curve over its SD without the mechanism scores. The one-pass prototype on that construction gives 1.141, 1.135, 1.182 and 1.171 on four draws, so single fits differ by up to 0.05. E2 stays in this form, so the limit is random.
Command, 200,000 rows a draw: `python lim.py <plans>/rows/X356/evidence <plans>/rows/X359/evidence` in `/tmp/x359-review`.
Fix: set the band from this construction, and assert what the test is for: the mean lies above 1.07 and below the 1.189 of the guard `("Q",)`.

**17. Minor. One more test of the study fails and is not in the table.** `test_the_d_star_reading_adds_back_a_live_correction` asserts that the mean of `D*` alone is zero to 1e-6 on `dr_known_4k`. In the shift form that mean is `M⁻¹ P_n C` by step 4, which is not zero. Fix: add it to the table. It should assert that the mean equals `M⁻¹` times the stored `shift`, on the outcome's scale. That is also a good witness of `C`.

**18. Minor. The few-cluster probe rule is not yet a rule.**
- *Which reading.* "Its 8-cluster cell" is 14 cells: seven laws and two coefficients (`properties.csv`, `drtmle_known-projection_difference-*__j8__t_reference`). The rule does not say whether one failing cell is enough.
- *Noise.* At 400 draws one coverage has an error of 0.011. A true loss of 0.03 passes half of the time in a cell, whatever the pairing.
- *Consequence.* The count at which the label changes is a floor in the package. Below 8 clusters the snapshot reads `few_cluster_plugin`, and at 8 and 9 `few_cluster_estimand_plugin`. "Smaller counts read `experimental`" therefore needs a change of that floor for this fit and of the study's ladder, which contradicts the size "registered".

Fix: name the 14 cells. Use the same draws for both fits, and enough of them that the upper 99% limit of the paired loss can fall below 0.03 when there is no loss, computed from the first 400. A count fails when any cell's limit is above 0.03 after that. Name the floor and the ladder entry that move if it fails.

## Remediation in rev 3

| finding | where fixed in [plan.md](plan.md) |
| --- | --- |
| 5, remainder | section 3.4 with the term given here; the mutation runs under `scaled_var` only |
| 11, detail | 2a.1 says that the `strong` run is cross-fitted |
| 14 guard in force | section 3.10, one method and its readers; section 6, the option of both support rows; section 4, the wider equality test |
| 15, 16, 17 | section 5, the table of the study's own checks |
| 18 few-cluster probe | section 5, "The few-cluster probe": 14 cells, a rule on the 99% limit of the paired loss, at 20 clusters, where this fit's projection interval is first shown, and the floor that moves |

## Check of rev 3

Read: plans commit `4edc64665`, the changed lines only, against cleverly-tmle `6c3037aeb`. No simulation was run. **Findings 5, 15, 16 and 17 are closed. 14 is closed with two corrections. 18 stays open for its consequence: three sentences are false about the package or the study.** With the text below, both close.

| finding | state |
| --- | --- |
| 5, remainder | closed. `h (Y − hᵀc − Q̄) − (C − h hᵀc) = h (Y − Q̄) − C`. For the implementer: `StopContext.restrict` returns `self` at once when `units` is `None` (`_score.py:400`), so the new term must also be sliced in that case. The restricted test must include data without clusters |
| 14 guard in force | closed in design. Corrections A and B |
| 15 old blocks kept | closed |
| 16 band of the equation (10) test | closed. The four ratios have mean 1.157, and every pair of them lies between 1.07 and 1.189 |
| 17 mean of `D*` | closed |
| 18 few-cluster probe | the rule is closed: 14 cells, 20 clusters, 2,000 paired draws. `2.576 · sqrt(0.05 / 2000)` is 0.013, and `7 · 2000 · 2 · 0.5 s` is 3.9 CPU hours. The consequence is open. Correction C |

**A. The two-fold case (14, section 3.10).** The three-fold minimum is asked in the constructor too (`_validate_drtmle_settings`, `drtmle.py:1022`), where there are no data. `DRTMLE(guard=("g",), n_folds=2, cross_fit=True)` raises there and `guard=()` does not, so the two-fold test of section 4 cannot pass by an argument `data` alone. Guard `("Q",)` still needs three folds at the default `reduced_crossfit="foldwise"`. Add after the table of 3.10:

> The constructor has no data, so with `effect_modification=` set it leaves the three-fold minimum to the fit (`_check_drtmle`), which asks it with the guard in force. `_uses_corrections` changes its signature on `TMLE`, `AdaptiveIPTW` and `DRTMLE`.

In section 4, replace "cross-fitted with five folds and with two" by:

> cross-fitted with five folds, and with two (`("Q", "g")` against `("Q",)` with `reduced_crossfit="pooled"`, since the default refuses both)

**B. Two more readers (14, section 3.10).** `_reduction_configuration_refusal` compares declared guards at `:962`, but `:974` compares `_foldwise()` with the stored inner designs, and it receives no data. `_nuisances` asks `refuse_untrainable_stratum_folds` whenever `self.guard` is not empty (`:1092`). Replace "`_reduction_configuration_refusal` keeps comparing declared guards." by:

> `_reduction_configuration_refusal` keeps comparing declared guards, and gains `data` for its comparison of `reduced_crossfit`, which reads `_foldwise`. The branches on `self.guard` in `_nuisances` read the guard in force, the refusal of untrainable stratum folds included.

**C. The consequence of the few-cluster probe (18, section 5).** The floor of 20 is right (`_inference_status.py:659`, and both `point-floors.csv` and `point-floors-registered.csv`). My finding 18 took 8 from the snapshot test, which runs on older tables. That was my error. These three statements are false:

- *"the floor from which this fit's projection interval is shown".* Below 20 the interval is still shown, under the experimental label `few_cluster_estimand_plugin` (`interval="shown"`). From 20 it has no few-cluster label.
- *"the default floor does if none passes".* The default floor is `DEFAULT_POINT_INTERVAL_CLUSTERS`, 10. That would lower the floor from 20 to 10 after a failure. The study's own rule goes to `FEW_CLUSTER_THRESHOLD`, 40, when the top count fails (`kind_floor`).
- *"declared as readings of a withheld interval, as its 8, 9, 10 and 15 are today".* The study declares no cell by the floor. Its 14 `t_reference` cells are gated positives at each of the seven counts, and all pass. At 8 clusters 111,880 of 112,000 requested intervals were shown. The floor is read from the results afterwards (`kind_floor`), and a red below it is held under `X54-estimand-floor`. The 20 comes from the control cells, not from low coverage.

Also, "never lower it" is not automatic. `kind_floor` can return a smaller count. The package table is held to `point-floors-registered.csv` by `test_the_package_tables_are_the_registered_floors`, so that file has to move with the floor.

In the first paragraph, replace "the floor from which this fit's projection interval is shown" by "the floor from which this fit's projection interval has no few-cluster label". Replace the second paragraph up to "never lower it." by:

> If it does not, the study's next counts, 30 and 39, are probed in turn. The first that passes becomes that floor, and 40 (`FEW_CLUSTER_THRESHOLD`) does if none passes. The new floor goes into `POINT_ESTIMAND_FLOORS` and into the study's `point-floors-registered.csv`, which a test holds equal, with the reason. Below it the interval is still shown, under the experimental label `few_cluster_estimand_plugin`. The study's cells do not change: every count keeps its gated `t_reference` cells and its controls, and a red below the floor that the run reads is held under `X54-estimand-floor`, as today. That is a stricter label, set before the run and named in the declaration. After the run the floor is the largest of 20, the probe's count and the count that the study's own rule (`kind_floor`) reads, so the run can raise it and never lower it.

In the table row of that study, "registered, unless the probe moves the floor" becomes "registered; the probe can move the floor, not the cells".

**Taken as written after this check:** A, B and C, and the note on `StopContext.restrict`, in rev 3.
