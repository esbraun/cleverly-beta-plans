# X359 check of the independent plan review

No finding is a blocker after the check. Eight are major: 1, 6, 9, 11, 12, 13, 14, 15.

## Findings 1 to 8

Plan rev 3, library at `3e2fe8ff7`. Scripts are in [evidence-check](evidence-check/); the long outputs are in [results-1-8.txt](evidence-check/results-1-8.txt). All eight findings hold at least in part. None is a blocker after the check. Two are major.

| finding | verdict | checked severity | one line |
| --- | --- | --- | --- |
| 1 | confirmed, wrong cause and partial remedy | **major** | the shifted (8) can have no root. The cause is `Q_r` extrapolated into a site with one arm missing. A root check alone leaves coverage at 0.89 and 0.91; bounding `Q_r` repairs it |
| 2 | confirmed | minor | a direct `estimator.retarget` call skips the bound check. Today's behaviour, for every estimator |
| 3 | confirmed | minor | "can only narrow" is false for a pair of three arms. The interval stays valid |
| 4 | confirmed in the library | minor | today's guard `g` does repair a false declaration. The docs promise no such thing. The plan must say that this goes |
| 5 | partly | minor | the plan states convergence once and drops it where it restates the condition |
| 6 | confirmed, end to end | **major** | a 100-step `Q_r` reads `supported` today and covers 0.78 to 0.84 at 1,000 rows. The plan keeps the label |
| 7 | confirmed | minor | needs a condition on `Q_r` in the estimated form. Wording only: no interval is shown there |
| 8 | partly | minor | the bound on fitted values is false; the bound on the score is true. Several sub-points fall |

**Recommendation.** Two changes, which are separate:

1. Bound `Q_r` by its own training targets. This is needed for every form.
2. Replace the second fluctuation by the additive correction `β = β_TMLE − M⁻¹P_n C`. It covers as well or slightly better in the measured laws, always exists, and removes the shifted solve and its patches. If the shift form is kept, change 1 and the rule for an unsolved (8) below are enough.

### 1. An impossible shift

*Reproduced.* `site.py` gives the same counts: 344 of 1,000 at 300 rows and 46 of 1,000 at 1,000, cubic only. The proposed response `Y − h c` gives zero separated rows.

*In the plan's own form.* [additive.py](evidence-check/additive.py) solves (8) and the shifted (8) from a fitted outcome regression, with the outcome scaling of `fixed.py`. A linear program confirms each unsolved case.

| design | rows | no root, cubic | no root, linear |
| --- | --- | --- | --- |
| the five laws of `measure.py`, binary and continuous, 1,000 draws a cell | 100, 300, 1,000 | 1 in 30,000 (law `strong`, 100 rows) | 0 in 30,000 |
| four sites with 40, 30, 20 and 10% of the rows, outcome 30% or 8%, 2,000 draws a cell | 300, 1,000 | 0 in 8,000 | 0 in 8,000 |
| the review's trial: a 4:1 site with 1% of the rows | 300 | 661 in 2,000 | 0 in 2,000 |
| the same | 1,000 | 111 in 2,000 | 0 in 2,000 |

So it does not occur on ordinary designs. It needs a site so small that one arm is nearly or wholly absent, and a cubic index.

*The real cause is wider than the missing root.* The cubic is fitted without that arm's rows, or with one of them, and then read at that site. Its value there is arbitrary. The review's trial at 1,000 rows, 2,000 draws:

| form | coverage, all draws | coverage, draws with a root | spread over the TMLE's |
| --- | --- | --- | --- |
| TMLE projection | 0.946, 0.943 | 0.944, 0.943 | 1 |
| shift, as planned | **0.851, 0.894** | **0.891, 0.906** | 3.44, 2.24 |
| additive | 0.851, 0.854 | 0.892, 0.903 | 3.47, 3.59 |
| shift, `Q_r` bounded | 0.946, 0.941 | the same: no draw without a root | 1.00, 1.02 |
| additive, `Q_r` bounded | 0.946, 0.941 | the same | 1.00, 1.02 |

Today's library does not have this fault: guard `("Q",)` covers 0.923, 0.937 there with spread 1.00, 1.01, and `("Q", "g")` 0.927, 0.923 with 1.01, 1.04 (300 draws, [site_library.py](evidence-check/site_library.py)). As planned, the shift would be a step back on this trial.

*The bound.* `Q_r,j,a` is a mean of `φ_j (Y − Q̄¹)` in arm `a`, so it lies between the smallest and the largest value of that target in the training rows of arm `a`. Clip the prediction to that range. The clipped `Q_r` is still a function of `W`, so `P_0 C = 0` holds, and clipping between two constants keeps a Donsker class Donsker. It leaves no draw without a root in any run above. It costs nothing in law `two` (the same coverage within 0.001) and helps at 100 rows with cubic regressions: worst loss of coverage 0.049 against 0.064.

*The reviewer's remedy.* A hull or interior check is correct, but it finds only the 111 draws and leaves the rest at 0.891 and 0.906. The linear program is also not needed. A finite coefficient whose score is solved to tolerance is itself the proof of a root. A shifted target outside the range leaves a score that does not go to zero, unlike ordinary separation. In all 772 failures of the review's trial the score was above the bar of `score_check` (at least 2 times at 300 rows, 6 times at 1,000; 65 times in law `strong`). So the planned check on the solved record sees each one. It does not withhold the interval: only a separation record does that (`SEPARATED_SCORE_STATUS`), and `separated_rows` flags none of them.

*Severity.* Major, not blocker. The method and its theorem stand, ordinary designs are not touched, and the repair is one line. It must be in the plan before code, because the interval would be shown.

*Plan change.*
- Section 2, step 2: "Clip `Q_r,j,a` to the range of its training targets in arm `a` (of the training folds when cross-fitted)." Apply it in both forms.
- Section 2a.3: replace "which can fail in a tiny or separated sample … with today's failure and label" by the table above.
- If the shift form stays: an unsolved shifted (8) withholds the interval, decided by the attained score and never by `separated_rows` on the pseudo-response. With the additive form this rule has nothing to do.
- Section 4: the four-site trial, with a site that lacks one arm. Mutation: no clip.

*Shift form against additive correction.* The additive form keeps `Q̄¹`, reports `β_add = β_TMLE − M⁻¹P_n C` and the curve `M⁻¹(D* − C)` with `D*` taken at `(Q̄¹, β_add)`, whose mean is exactly zero. The argument of section 2 holds word for word, since `P_0 C = 0` and `P_0 D*(Q̄, g_0) = 0` for every `Q̄`. `linear` is a linear second step along `h`; it always exists too. `Q_r` cubic. 4,000 draws a cell for law `two` and law P (paired; error of a coverage 0.004).

| law, rows | form | coverage | spread over the TMLE's |
| --- | --- | --- | --- |
| `two`, continuous, 1,000 | TMLE | 0.944, 0.928, 0.927 | 1 |
| | shift | 0.939, 0.922, 0.933 | 0.883, 0.894, 0.817 |
| | additive | 0.938, 0.928, 0.935 | 0.877, 0.882, 0.812 |
| | linear | 0.939, 0.920, 0.933 | 0.884, 0.900, 0.818 |
| `two`, continuous, 4,000 | TMLE | 0.951, 0.941, 0.940 | 1 |
| | shift | 0.949, 0.942, 0.941 | 0.878, 0.873, 0.806 |
| | additive | 0.948, 0.944, 0.941 | 0.876, 0.872, 0.801 |
| | linear | 0.949, 0.942, 0.941 | 0.878, 0.875, 0.806 |
| registered law P, 4,000 | shift | 0.956, 0.942 | 0.960, 0.947 |
| | additive | 0.955, 0.941 | 0.959, 0.946 |

Loss of coverage against the TMLE projection over the five laws and both outcomes (30 coefficients, 1,000 draws a cell):

| rows, cubic | shift: mean, worst | additive: mean, worst | linear: mean, worst |
| --- | --- | --- | --- |
| 100 | 0.019, 0.064 | 0.013, 0.046 | 0.023, 0.081 |
| 100, `Q_r` bounded | 0.015, 0.049 | 0.012, 0.045 | 0.016, 0.053 |
| 300, `Q_r` bounded | 0.004, 0.020 | 0.005, 0.023 | 0.005, 0.025 |
| 1,000, `Q_r` bounded | 0.002, 0.017 | 0.001, 0.012 | 0.002, 0.018 |

With linear regressions the mean loss is at most 0.004 for each form.

The statistical gain of the additive form is small: a little less spread at 100 and 1,000 rows, none at 4,000. The gain in code is larger. It needs no second solve, no pseudo-response, no new `StopContext` term, no `scaled_var` change, no unsolved shifted (8), and no second move of the slabs. The score row of (8) stays as it is. The cost: `β` is no longer the projection of the targeted contrast `τ*`, so each reader that rebuilds `β` from `Q̄*` must add the stored term. That cost is not measured. The linear step is the weakest and should not be used. The numbers of section 2a must be rerun for the form chosen. Not measured for the additive form: clusters, weights, and the few-cluster cells.

### 2. Direct retarget and the bounds

`direct.py` reproduces: 223 rows leave [0.3, 0.7], the fit refuses, a direct `estimator.retarget` returns numbers (0.894, 0.493, 0.960 on this commit). The drift formula is right: `(1 − 0.2/0.3) · 0.15 = 0.05`. The fit checks in `tmle.py:5235-5266`, and `truncation_curve` checks in `sensitivity/positivity.py:1711-1735`. `retarget` takes the nuisance record itself and is not in the user guide.

This is today's behaviour for `TMLE` too. The caller asked for that truncation. No fit and no public sweep reaches it. Minor.

*Plan change.* In section 2, "refused in every fit and truncation curve; a direct `estimator.retarget` does not ask". One check at the top of the declared form, with the existing refusal, and one test. The refusals of `update_order=` and `max_outer=` stay at the fit, since those are settings of the estimator.

### 3. Precision for a pair of three arms

The exact sums agree ([small.py](evidence-check/small.py)): `Var C` 0.01667, `Cov(D, C)` −0.01333, so subtracting `C` adds 0.04333 to a treatment part of 0.16667. The reason: the two arms have different indices, and `C` treats each arm alone. With two arms the indices are complements, and the claim of the plan is right. `P_0 C = 0` holds in both cases, so only the claim on width falls.

*Plan change.* In "What `C` buys", put "with two arms" before "`C` is the projection", and add: "For a pair of a treatment with more arms the interval is valid, and it can be wider." The table row of 2a.2 stays.

### 4. Protection against a false declaration

The derivation is right: with exact reduced regressions `g_r2/g_r1 = 2 − 1/g_0`, and (8) less (10) gives the score at the true probabilities. It is also real in today's library. True probability `0.5 ± 0.25`, declared 0.5, outcome error 0.1, 4,000 rows, 60 draws, truth 0:

| guard | mean contrast | SE |
| --- | --- | --- |
| `()` or `("Q",)` | −0.100 | 0.007 |
| `("g",)` or `("Q", "g")` | −0.001 | 0.007 |

After the plan each guard gives −0.100. What the docs say today: `theorem.md:106-112` takes `g = g_0` "by declaration", and `dr-tmle/index.md:98` presents DR-TMLE as "adding no protection there". A declaration is a statement of fact, and `guard=()` relies on it in the same way. So the user loses nothing that was promised. But the plan's sentence "`g` has nothing to guard against" is true only if the declaration is true, and the default guard changes a point estimate for a user whose column is wrong. Minor.

*Plan change.* Sections 1 and 3.9: "if the declared column is wrong, no equation repairs it; leave it out when the probabilities are not known by design, and the interval is then withheld". The same sentence in the guard note, the user guide and the PR body. No code changes.

### 5. Conditions for cross-fitting

*Already in the plan.* "`Q̄*` and `Q_r` converging in `L_2` to any limits, and either cross-fitted or in a Donsker class". Cross-fitted fits stay `experimental`.

*Missing.* The bold paragraph and section 6 restate the condition as "cross-fitted, or in a Donsker class" and drop the convergence. The two-fold example is right: variance 1.636 by simulation against 1 + 2/π = 1.637, with a `Q_r` that is cross-fitted and has no limit. The pooled scheme is out of fold in its fit but not in its targets, which `targeting.md:232-258` already says; the plan calls it "covered". The shared second fluctuation gives the same leak through its coefficient, of low order for smooth `Q_r`. The additive form has one shared step fewer.

It is a gap in wording. The shipped claim (in sample, fixed polynomial) meets the condition. Minor.

*Plan change.* Say each time: "converging to some limit, and cross-fitted or in a Donsker class". In 2a.2 split the row: foldwise "covered by the argument, `experimental`"; pooled "runs, `experimental`, no argument for flexible `Q_r`". Do not add the proof the reviewer asks for.

### 6. The Donsker gate

`bins.py` reproduces to the last digit. The library shows it end to end on the registered law with a 100-step function of the index ([label.py](evidence-check/label.py), 200 draws, 1,000 rows, error 0.015 to 0.03):

| `Q_r`, guard | label | coverage |
| --- | --- | --- |
| cubic, `("Q", "g")` | `supported` | 0.930, 0.925 |
| 100 steps, `("Q", "g")` | `supported` by `T49.drtmle.known` | **0.815, 0.780** |
| 100 steps, `("Q",)` | not read | 0.830, 0.835 |

The forms of the plan do better but not well enough (4,000 draws, [study_forms.py](evidence-check/study_forms.py)): 0.926, 0.910 for the shift and 0.927, 0.914 for the additive form, against 0.950, 0.938 for the TMLE projection. Bounding `Q_r` does not help. Five steps give 0.952, 0.938.

*What the plan states.* It knows this input for trees and relies on the gate. The gate misses it: `_donsker_basis` admits `SplineTransformer` at any number of knots (`_support.py:1891-1902`). So section 2a.3, "reads `experimental` through the Donsker gate", is false for this learner. Major: a `supported` interval that covers too little is what the label must prevent, and this row rewrites that label's limits.

*Plan change.* For a guarded projection, the reduced outcome learner is `supported` only when it is linear, a class that declares itself, or a pipeline of `_fixed_basis_transforms()`, the list without splines that already exists. A spline pipeline reads `experimental` in sample. Section 4 gets a test with 100 steps beside the tree. The limits text names low-degree polynomials of the index. A polynomial of high degree still passes; the limits text covers it. No count of effective columns is needed now.

### 7. Consistency of the estimated form

`point.py` reproduces: −0.03737 and −0.20213 with zero final scores, truth 0. The example is valid. It needs a learner that knows which arm its training row was in, and columns scaled to unit size, so that a direction of size `1/n` still counts. It is the same input as in section 2a.3, in the form that shows no interval. When the direction is a function of `W` alone, its coefficient tends to zero and the point is consistent, as the plan says.

Minor, wording. A solved (8) alone does not prove "consistent when either nuisance is".

*Plan change.* After "it is consistent when either nuisance is, as before" add: "provided that the reduced regressions, scaled as the solve scales them, do not follow the row's own `A` and `Y` (cross-fitted, or in a Donsker class). An in-sample tree can break the point too." Say that (9) and (10) are solved with their columns held at the values of the one pass. No change of code or claim.

### 8. The singular value cutoff

*Right.* With columns 1 and `1 + 10⁻¹⁰ z` the ratio is 5e-11, and the dropped direction carries event rates of 0.75 and 0.25 against a fitted 0.5. So "changes the fitted values by at most that share" is false. The dropped score is 2.5e-11, so the bound on the score is true by Cauchy-Schwarz. The score is what the expansion reads, so no result changes. Minor.

*Not right, or no action.*
- The change of the least-norm coefficients under scaling: a nit. The plan may say "least norm in the scaled columns".
- "Preserve (8) first": not needed. The bound holds for the columns of (8) in the joint solve too, and section 3 already recomputes the scores in the original columns. A rank failure of (8) is refused before (X333).
- `target_weights=True`: a guarded projection with two terms is refused with it today, because each row loads two columns (run in `small.py`). The span step adds nothing.
- Columns for a pair of three arms: the code builds (10) for all arms, so 8 is right for K = 3 and p = 2 as the code stands. The third arm's columns touch only rows and predictions of that arm, so 6 give the same pair. The plan must say which arms it keeps.

*Plan change.* Replace the sentence by: "A dropped direction leaves a score of at most 1e-9 times the residual norm. It can still separate fitted values, which is accepted: a direction this thin is rounding noise." Add: "one span map for each arm's tilt when there are more than two arms, and zero columns drop out". Add a test of the original scores after the map.

## Findings 9 to 16

Checked on current main (`3e2fe8ff7`). The plan read `6c3037aeb`. Scripts are in [evidence-check](evidence-check). To run them, copy them into one folder with the files of `evidence/`, and export `PYTHONPATH=<cleverly-tmle> OMP_NUM_THREADS=1`. `cells.py` and `ctm.py` also need committed study rows, written out with `git show`. All eight findings are confirmed in substance. Four rank lower than the review gave, or are narrower.

| finding | verdict | checked severity | in one line |
| --- | --- | --- | --- |
| 9 | confirmed, and wider | major | A right build fails the 1e-8 stop. The reference clips after the solve. It also uses its own first outcome fit, which fails the same test on every binary law. |
| 10 | confirmed | minor | The planned rule term would not be read. A simpler design needs no term: solve the shifted equation to tolerance. |
| 11 | confirmed | major | Two learner checks still stop declared fits that would not use the learner. |
| 12 | confirmed | major | Section 3 lacks the full construction of `Q_r` alone, the count by term, the index path and the readers of a shift. |
| 13 | confirmed | major | The control adds back what the fit recorded. It can pass when the fit is plain TMLE, and it has the wrong units for a continuous outcome. |
| 14 | confirmed | major | X32a's rule asks for 10,800 at the plan's ratios, not 5,600, and a 3,200-draw pilot is too small. The cost is low. |
| 15 | confirmed | major | Fix 6 is done. No rerun is due by itself. A paired probe and a longer `recorded-before` row are enough. |
| 16 | confirmed, and wider | minor | Tests are missing from the list. The bit-for-bit check of the C-TMLE group already fails on main. |

### 9. The reference of the first stop

**Evidence.**

- `tilt.py` reproduces: 116 of 200, 99 of 197 and 37 of 200 draws have a score above 1e-8. The largest gap in probability is 0.078.
- I built the reference that the library will match: `Q_r` trained on the untruncated `ĝ`, and the tilt from `solve_bounded_mechanism` on the reduced columns ([ref9.py](evidence-check/ref9.py), 60 draws a cell).

  | law, regressions | draws where the point moves by more than 1e-8 SE | largest move, SE |
  | --- | --- | --- |
  | `score`, cubic | 20 | 0.1 |
  | `score`, linear | 5 | 1e-3 |
  | `two`, wrong mechanism, cubic | 24 | 0.1 |
  | `two`, wrong mechanism, linear | 0 | none |
  | `strong`, trees | 4 | 1e-2 |

- **A second cause, not in the review.** The prototype fits its own first outcome GLM. On every binary law its plain TMLE differs from the library's by 2.5e-4 to 1.2e-3 SE. So the 1e-8 stop fails there for the declared form too. With the library's initial arrays the gap is at most 3.5e-11 SE ([ref9c.py](evidence-check/ref9c.py)). Continuous laws agree at 1e-13.
- **The quoted numbers.** Two cells of the stability table change in the last digit: the top of the `two` cubic error goes from 1.43 to 1.42, and of the tree error from 1.07 to 1.06. The moves keep their order of size. On the registered laws at 4,000 rows the point moves by at most 0.04 SE and the mean SE by under 1e-4, so 1.134, 1.026 and the rest stand ([ref9b.py](evidence-check/ref9b.py)).
- "The leverage correction adds 0.8% to 1.5% at 1,000 rows" is not general. Prototype SE over library SE goes down to 0.956 at 1,000 rows.

**Severity.** Major. The stop cannot be met by a right build. It fails loudly, so it is not a blocker.

**Plan change.**

- 2a.4 and section 4: "The reference is a second prototype. It starts from the library's initial `Q̄` and `ĝ` arrays (`nuisance.outcome.arms`, `nuisance.propensity`). It trains `Q_r` on the untruncated `ĝ`. It solves the bounded score, not the raw score followed by a clip."
- "Five draws a law" in both places. Section 4 says two today.
- Add one draw where the bound is active after the tilt and one where it is not.
- Say "standard errors are not compared, because the library adds a leverage correction", without the range.
- `solve_bounded_mechanism` reached its 1e-12 tolerance in 59 of 60 cubic draws. The other had a score of 1e-12. Judge the reference by its score, not by its flag.

### 10. The stopping rule of the shifted solve

**Evidence.**

- The library's rule functions give the review's numbers ([c10_13.py](evidence-check/c10_13.py)). With the pseudo-response: SD 1.155, threshold 0.4165, joint ratio 0.60, rule met. With `C` subtracted by row: SD 0.577, threshold 0.2082, joint ratio 1.20, rule not met. The score is −0.25 in both.
- Main gives a projection `free_basis=True` once the DR override (`targeting.py:1975-1991`) goes. The solvers then call `basis.rule` and not `_rule_state`.
- A per-row term would have to enter here:

  | place | what it needs |
  | --- | --- |
  | `_basis.py:226`, `FreeBasis.rule` | twice: in `rule_contributions` (thresholds), and in the array `whitened` (joint ratio), mapped by the same `_information_rows` or `_gram_rows` transform |
  | `iterative.py:1014, 1041` | the ruled Newton solve |
  | `iterative.py:1397` | the bounded walk |
  | `_rule_state`, `iterative.py:876` | only a solve without a basis |
  | `StopContext.restrict`, `_score.py:655` | slice the term, also on the early return without clusters |
  | `validation/score.py`, `_rule_bar` and `_ratio_bar` | the same numbers read again |

**Simpler design.** Do not add the term. `stopping=`, `step_bound=` and `iterate=` govern the first solve of (8). The shifted solve runs with the default stop at `min(tol, RULE_TOL)` and no step bound. It is one convex problem in `p` columns. `FreeBasis.rule` already takes the smaller of the joint ratio and `statistic / RULE_TOL`, so a solved equation meets every rule. A user who sets a loose rule gets a tighter solve, never a looser one. Refusing `stopping=` would take away a route that fits today, for no gain.

**Severity.** Minor. The default stop reads no per-row spread, so no default number is wrong. Only a declared rule is judged against a wrong bar.

**Plan change.** Replace item 3.4 with the design above. Record `rule_ratio` as the statistic over `RULE_TOL`, and the thresholds as the scores that this tolerance allows. Replace the *Thresholds* test: under `scaled_var`, `sample_size` and a step bound, the shifted score is solved to `RULE_TOL`, and the point equals the default fit when the first solve is also tight. Mutation: pass the declared rule to the second solve.

### 11. The learner checks

**Evidence** ([c11_12.py](evidence-check/c11_12.py), a declared law with a binary outcome):

| guard | learners left unset | today |
| --- | --- | --- |
| `("Q","g")` | `reduced_mechanism_residual_learner` | `CapabilityError`: a classifier cannot fit `g_r2` |
| `("g",)` | both regression slots | `CapabilityError`: a classifier cannot fit `Q_r` |
| `("g",)` | none | fits |

`_refuse_classifier_regression_slots` (`drtmle.py:1882`) runs from `_check_drtmle` before any training. It reads no guard and no data. Section 3 does not name it.

**Severity.** Major. After the change these fits need no such learner, and the library would still refuse them. The refusal also contradicts the plan's "the declared form has no `g_r` slot".

**Plan change.** Add to 3.8: "One function returns the reduced families that a fit trains, from the data, the guard in force and the reduction. A declared projection gives `("qr",)` with `("Q",)` in force and `()` with nothing in force. `_refuse_classifier_regression_slots`, the learner resolution in `_fit_reduced` (`drtmle.py:1627`), `_plan_extras` (`:1247`), `kept_roles` and `_in_sample_learners` read it." Test both rows above without the unused learners. Test that an estimated mechanism keeps both refusals.

### 12. The missing paths

**Evidence.**

- *Construction.* `fit_reduced(families=("qr",))` with no previous set raises `ValueError: a partial reduced-regression refit needs nuisance.reduced` (run). The full branch then reads `gr1` and `gr2` for the rows and for each inner slab (`reduced.py` 898 to 1000).
- *Count.* In sample, two arms, three terms, one round: the fit makes 12 `Q_r` fits and 12 `g_r2` fits. `one_pass` loops over arms only, so it counts 4 of each. The count is wrong for projections on main already.
- *Index.* With `ĝ` 0.4, `g*` 0.5, `I` 1 and `Q_r` 0.2, `D_A` is 0.20 today, 0.25 as the plan intends, and 0.30 if the index also enters the residual.
- *Shift.* The record has `p` numbers and `_term_rows` has one row for each arm and term. Only the signed pair `mean(C, arm 1) − mean(C, arm 0)` equals the shift. A row with `solved=True` fails, since its mean is not zero. A row with `solved=False` says that the curve does not subtract the term, which is false.
- *Rank.* `_term_rows` reads `pK` stored scores. A solve on reduced columns stores fewer.

**Severity.** Major. Each part would stop the build or print a false sentence. None changes the theory.

**Replacement for items 3.5 to 3.10.** Item 3.4 is replaced under finding 10.

| item | text |
| --- | --- |
| 3.5 records | Keep the plan's table. Scores and thresholds of (9) and (10) are recomputed in the original `pK` columns after the solve on reduced columns. The record never holds a score of a reduced column. |
| 3.5 set | `ReducedSet` holds `qr` alone as a full construction of its own, not as a partial refit. `fit_reduced` gets the families that the fit trains. "Partial" means fewer than those. The branches for the rows and the slabs, `_replace_families`, `__post_init__` and `bounded_gr1` accept the absent pair. |
| 3.6 curve | `mechanism_index` is a new argument of `reduced_correction_parts` (`influence.py:6444`), passed by `tmle.correction_parts` (`tmle.py:12486`), which every reader calls. It enters the denominator of `D_A` only. The residual reads `reported_mechanism`: `g*` in the estimated form, the raw declared `g0` in the declared form. `bounded_gr1` is called only when the pair exists. |
| 3.7 checks | A third state beside solved and unsolved: *shifted*. Its arm rows report means as `diagnostic`. One identity row a term and draw compares the signed pair with `shift`. The score row, its norm, `_ratio_bar` and the rule rows subtract `shift` first. It gets its own sentence: "the fit solves the outcome equation to this mean, and the curve subtracts it". Files: `validation/drtmle.py` (670-960), `validation/score.py` (694-790, 905-935, 1150-1210), `_score_summary.py` (627-645), `_summary/vocabulary.py` (1511, 1588, 4355, 4367), `_method_summary.py` (720-846). |
| 3.8 estimator | Add finding 11. `one_pass` multiplies `qr` and `gr2` by the number of terms, and the plan counts one refit, not `max_outer`. The guard in force also enters `ReductionSpec(guard=)` and the refit closure in `_reduction` (1449-1488), and `ReducedFit`. |
| 3.9 readers | Add `ReducedFit.describe` (`drtmle.py:318`), `_learner_assessment.py` (538, 1676), `effect_modification.py` (280-305), `_support_families/_build.py` (75-83, default guard) and `sensitivity/_tilt_targeting.py` (423, wording only). `group_clipping`: finding 16. |
| 3.10 guard in force | As the plan has it. `_uses_corrections` is also defined at `tmle.py:2471` and `iptw.py:1079`, and called at `tmle.py:5512`. The leave-two-out designs stay when `Q_r` is fitted foldwise. |
| new | Each `solve_submodel` call on main needs `floor=`. The first solve takes `floor_source(...).at()`. The second takes its `.continued()`. The floor and the separation check read the observed outcome, never the pseudo-response. |

Tests to add: the three values 0.20, 0.25 and 0.30; the planned count against a counting learner; the pair 0.03 − 0.01 = 0.02; collinear columns through `correction_check`.

### 13. The control without `C`

**Evidence.**

- `d_star_curves` (`projection_methods.py:571`) adds `correction_parts(...).total()` to the reported curve. Suppose a build leaves `C` out of the target and of the curve but still records it. The positive is then plain TMLE and calibrates. The control reads `D + C`, with ratio √(4 − 3/1.235²) = 1.426. That is above 1.07, so the group passes.
- The correction is on the [0, 1] scale and the curve is in outcome units (`influence.py:7380`). With an outcome range of 20, a right fit gives 1.0007 and the control fails.
- `inflated_se_control` exists. It passes only when the whole interval is above the band (`property_verdicts.py`, `se_ratio_leaves_band`).

**Severity.** Major. The control can pass for the wrong reason. It is not a blocker, because the exact-law tests of section 4 also catch the omission.

**Plan change.** Section 5, the control of `dr_known_three_4k`: "The control SE comes from `D` computed by the study itself: the returned `Q*`, the declared `g0`, the projection matrix and the outcome's units, with the leverage and `n − 1` conventions of the reported SE. It reads no correction from the fit. It is registered as `inflated_se_control` on the third coefficient, and its whole 99% interval must lie above 1.07." The design test mutates both omissions together and expects a control near 1, so red. Give the group its own terms, truth and draw. Change `d_star_curves` to unscale, or limit it to binary outcomes.

### 14. The size of the new group

**Evidence.**

- `size.py` reproduces. X32a's rule asks for a joint pass probability of 0.95 after pilot error.

  | arms, at the plan's ratios | pass at 5,600, ratios known | pass at 5,600, pilot error counted | size asked for |
  | --- | --- | --- | --- |
  | new group alone | 0.974 | 0.826 | **10,800** |
  | with the two calibration arms of `dr_known_4k` (0.985, 1.014) | 0.973 | 0.788 | **11,600** |
  | new group, perfect ratios | 1.000 | 0.989 | 4,000 |

- A real pilot adds noise. I drew 60 pilots at each size, at the plan's ratios ([pilot14.py](evidence-check/pilot14.py), normal estimates, independent arms):

  | pilot draws | pilots that ask for more than 5,600 | median asked | 9 in 10 ask at most | ask for more than 17,600 |
  | --- | --- | --- | --- | --- |
  | 3,200 | 100% | 15,200 | no size found | 43% |
  | 6,400 | 92% | 8,200 | 17,600 | 10% |
  | 10,000 | 78% | 6,800 | 11,200 | 0% |

  So "5,600, confirmed by a 3,200-draw pilot" would almost surely not happen.
- Cost at 0.55 s a fit: 5,600 is 0.86 CPU hours, 10,800 is 1.65, 15,200 is 2.3.

**Severity.** Major. The stated size would not pass its own rule. The repair is cheap.

**Plan change.** "The new group is sized alone. The registered groups keep their sizes. Its pilot has 10,000 draws. X32a's rule then sets the size, at least 5,600 and at most 17,600, the largest size the study already has. The planning value is 10,800. If the rule asks for more, the row returns to planning." State in the plan that 0.95 to 1.05 is a stop for the pilot, and that the gates are 0.93 to 1.07 for the ratio and 0.92 to 0.98 for coverage. The budget grows by about 1 CPU hour for the larger pilot and 0.8 for a run at 10,800.

### 15. The few-cluster study

**Evidence.**

- Fix 6 is done (`roadmap.md:52`). `reruns-pending.md` holds only the longitudinal MSM study. The row that the plan wants to extend no longer exists.
- `recorded-before.md:44` already has a row for this study. It covers seven later changes, judged by a paired screen, `tests/diagnostics/x313_later_code/run.py`.
- The recorded projection cells are far from their bars ([cells.py](evidence-check/cells.py)). At 20 clusters coverage is 0.935 to 0.956, the lowest lower limit is 0.927 against 0.90, and the largest upper SE ratio is 1.142 against 1.20. All 8,000 intervals are shown in each cell.
- "When a study reruns" allows a rerun only for a strong reason to think a passing result is false. Changed numbers are not a reason. If theory does not settle it, a paired probe does.
- A full rerun is about 392,000 guarded fits, 54 CPU hours at 0.5 s.
- `point-floors-registered.csv` is the first run's reading. Editing it by hand rewrites history.

**Severity.** Major. The section plans work that is done, and an edit that the repo does not allow.

**Plan change.** Replace the row and the probe text: "`few_cluster_point_estimands` stands if a paired probe says so. Fit the base and the head on the study's own law, sizes and seeds: seven laws, both coefficients, 400 draws at 20 clusters and 200 at 30 and at 39 (the screen refits in blocks of 200), about 1.6 CPU hours at 0.5 s a fit. Add the paired change to the recorded coverage and SE ratio, as the X313 screen does. Read the study's own bars: lower limit at least 0.90, SE ratio at most 1.20. If every cell stands, extend the row at `recorded-before.md:44` and the page's **Recorded before** note. If one fails, refit it with more draws, as the screen does. If it still fails, there is a reason to rerun: the row stops and asks the owner for the rerun or for an entry in `reruns-pending.md`. No hand edit of `point-floors-registered.csv`." Drop the 0.03 rule: two fits that both cover 0.88 pass it. A withheld interval is a miss on both sides, and a lost fit is read by hand, as the screen does today. Rename or copy the screen, since its text is about X313.

`projection-methods` is different. A new group needs a run anyway, and the curve that its known-mechanism verdict reads has a new form. A rerun there is right.

### 16. Tests, readers and stale claims

**Tests that change, on current main.**

| test | change |
| --- | --- |
| `test_drtmle_projection.py`, `TestTheKnownMechanism.test_equation_nine_is_solved_per_arm_and_term` (256) | asserts a declared tilt with four scores. Now: no tilt, a shift of `p` numbers |
| the same, `TestTheFiniteSampleWitness` | as the plan says |
| the same, `TestTheCurve.test_the_rows` (765) | expects eight rows on a declared fit. Now: the arm rows of `C` and the identity rows |
| the same, the six-score three-arm test (597) | keep, estimated mechanism |
| `test_projection_basis.py:1319` | the flag set of a `DRTMLE` projection becomes `{True}` |
| `test_projection_fold_rank.py:260-280` | leaves out a third coding because the alternation reads raw units. Take that exception out |
| `test_projection_deciding_outputs.py:235` | bounds the size of the corrections on a declared fit. Measure again |
| `test_projection_methods_design.py` 207, 505, 800, 872-969 | group set, pilot groups, the ungated `D*` reading, and the mutations built on `dr_known_4k` and the primary |

`_capability_sweep_support.py:510-532` holds one declared and one estimated fit. No edit, but its outputs change. `test_support_rows.py`, `test_score_label.py` and `test_stopping_rule_engines.py` need a run. I read their guarded fits only in a search.

**`group_clipping`.** The plan's rule would also change the arm-mean fit with guard `("g",)`, which has a reduction and no tilt. The plan promises that arm means do not move. Limit the edit to a reduction that has a shift.

**Other claims that main has made stale.**

| plan | current main |
| --- | --- |
| section 5: `ctmle_points_4k` "must reproduce bit for bit", `first_run.py` at 1e-9 | **It fails already.** The outcome floor of X337 moves 6 of 8 draws by more than 1e-9, up to 9.3e-9 ([ctm.py](evidence-check/ctm.py)). `dr_both_4k` moves by 3.4e-7. Under `recorded_limit()` both are exact. Run this comparison under `recorded_limit()`, or keep that group's rows and do not refit it |
| 3.8: `_plan_extras` at `:1226` | `drtmle.py:1247` |
| `positivity.py:1262`, `_fit_record.py:493` | still right |
| section 5: `reruns-pending.md` row, fix 6 | done, see finding 15 |
| section 8, X333 "PR 1344, build on its merge" | merged, as 1344 and 1356. Its refusal of an unidentified update is on main |
| section 8, X351 | merged. This row drops the override at `targeting.py:1975-1991` and its docstring |
| section 8, no row for X343 | merged as 1363. It withholds a coefficient's interval when its deciding rows show one outcome value (`influence.py:7421`). It must run in both forms and before the label |
| section 8, no row for X337 and X313 | merged. X337 adds `floor=` to each solve, see finding 12. X313 adds the screen of finding 15 |
| section 8, X356 and X361 | still open. X356 is still paused |

**Severity.** Minor for the inventory, since the suite shows each one. The C-TMLE comparison would stop the declared run at its first check, so fix it before the declaration.

**Plan change.** Put the two tables above into sections 4, 5 and 8.

### Not checked

- I did not build the new form, so the cost of the shifted solve is an estimate.
- I did not run the unit suite or a registered study.
- The pilot draws of finding 14 assume normal estimates and independent arms.

## Remediation in rev 4

| finding | where fixed in [plan.md](plan.md) |
| --- | --- |
| 1 | section 2: the second fluctuation is replaced by one correction term, and `Q_r` is read at the nearest training index. The check proposed to clip the values of `Q_r`. That repairs the site trial as well, but makes the estimate depend on the coding of the basis by up to 5 SE ([addform.py](evidence/addform.py), column `recode`), so the index is what is bounded. New runs in 2a.1 and 2a.3 |
| 2 | section 2, the bound check of the declared form, and a test |
| 3 | section 2, "What `C` buys" |
| 4 | section 1, "The guard in force", and the texts of section 7 |
| 5 | the full condition in section 2; the two cross-fitting rows of 2a.2 |
| 6 | the label rule in section 3.10, and a test |
| 7, 8 | section 2, the estimated form and the span |
| 9 | 2a.4, the reference |
| 10 | falls away with the second solve; 2a.2 says what the options set |
| 11, 12 | sections 3.7 to 3.10 |
| 13, 14, 15 | section 5 |
| 16 and stale claims | sections 4, 5 and 8 |
