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
