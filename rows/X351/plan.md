# X351 plan: targeting steps that do not depend on the units of a projection's basis

Rev 5, 2026-12-28, after the independent challenge ([check](independent-plan-review-check.md)) and its repeat ([check](independent-plan-review-repeat-check.md)). Code read at cleverly-tmle `581e1a3a`. S2, statistical
([early challenge](../../guide/early-challenge.md)): it changes estimates, intervals and convergence verdicts of the
fits section 1 lists.

## 0. Sources

| source | locator read | what it gives |
| --- | --- | --- |
| Rytgaard and van der Laan (2024), *Biometrika* 111(1):129-145, DOI 10.1093/biomet/asad033, read as arXiv:2107.01537v2 | Section 3.3 to Remark 3 | the one-step walk with a norm weighted by any matrix `Σ`: step `Σ⁻¹ P_n D / ‖P_n D‖_Σ`. Remark 2 takes the diagonal of `P_n D²`, Remark 3 the full covariance `P_n D Dᵀ` |
| the same | Section 4.3, (13), Lemma 1 | the likelihood rises along the walk at rate `‖P_n D‖_Σ`, so the norm goes to 0 when the likelihood is bounded. A bound on that norm bounds every component in its own SD |

The journal version was not read. The step rule of `tmle3` is as cleverly-tmle's docs state it. It was not read again.

## 1. Scope

A *projection* here is a coefficient vector whose columns the user codes: `effect_modification=` (both scales,
with `strata=` too) and `msm=` on `TMLE`, `effect_modification=` on `CTMLE`, and `msm=` on `LTMLE`. Three rules in the targeting step read the raw
columns, so the result depends on whether age is in years, or centred:

| | where | what reads the units |
| --- | --- | --- |
| D1 | one-step walk of `TMLE` | the direction `s/‖s‖₂`, and the norm that accepts a step |
| D2 | `step_bound=` with the iterative solver, on `TMLE` and at every node of `LTMLE(msm=)` | the direction `s/‖s‖₂`, and the length `δ` |
| D3 | `stopping="scaled_var"` and `"sample_size"`, and the ranking of `iterate="best"`, on every projection, `LTMLE(msm=, survival_model="hazard")` included | one threshold per raw column; the raw 2-norm |

A fourth is the stopping rule of the log-ratio alternation, which reads the shift of `beta` itself under every solver.
X333 repairs it as its rule R6 ([plan](../X333/plan.md), rev 5), so it is not in this row.

The repair: take steps, judge rules and rank iterates in a basis built from the design, which any recoding leaves
unchanged. Nothing is refused, and no option is added.

**Unchanged, bit for bit:** arm means, ATT, policies and every other fit whose columns the user does not code; every
projection under the default solver (`iterative`, `relative`, no step bound, `last`), the log-ratio scale included. The hazard walk of `LTMLE` keeps its path under the default test, because it already
weights by the full covariance (`_full_metric`, `longitudinal/hazard.py:4323`). Under a declared rule its ridge changes (section 2).

**Out of scope.** `DRTMLE` projections: their reduced regressions are fitted one basis column at a time, so the
construction itself reads the coding (1.05244, 1.05222 and 1.05240 at three codings, default settings). It needs its
own answer ([X356](../X356/scope.md)), and `DRTMLE` keeps today's steps until then. The whole-sample refusal of a
badly scaled basis (V coded 50,000 to 70,000) also stays: it is a refusal, not a wrong number.

**Range of the claim.** Freedom from the coding is claimed for recodings that the shipped rank check accepts, on fits that pass X333's R2, with no whole design below 1e-6 of unit
size and no modifier shifted by more than 1,000 of its SDs. At 10,000 SDs the largest move seen in the hazard walk was 1.0e-6 standard errors. Newton keeps two inner tests on raw columns (`iterative.py:1470`, `:1502`): the whole design times 1e-8 moves a slope by 0.001 standard errors, on main as well. Keeping the default
solver bit for bit is worth more than that case. The default test of the hazard walk reads the raw columns too, on main and here: with 120 subjects, an event-free group of 8 at weight 0.001
and `alpha=0.9999995`, a feature coded 1/2 reads converged at 0.0058 and one coded 0/1 unconverged at 0.2170. That path stays bit for bit. A declared rule no longer has this fault.

## 2. Theory

**Set-up.** A block of rows (a fold, a stratum stack, a node, or the sample) fluctuates
`logit Q_ε = logit Q⁰ + H ε` with `p` columns. The score is `s(ε) = P_n w H (Y − Q_ε)`. Recoding the basis by an
invertible `B` turns `H` into `HB`, `s` into `Bᵀs` and `ε` into `B⁻¹ε`.

**The walk.** Let `A = P_n w H Hᵀ q(1−q)` over the scored rows, with `q` the initial fit after its shrink into
`[1−α, α]`. This is the information of `ε` at the start. Step by `dx · A⁺s / √(sᵀA⁺s)` and accept a step when
`√(sᵀA⁺s)` does not rise.

- *Free of the coding.* `A⁺` is a generalised inverse on the kept span (section 3.2), not the Moore-Penrose one. For a score in the range they give the same step and norm. `A` becomes `BᵀAB`. When `A` is invertible, `Hε` and `sᵀA⁻¹s` are the same number for every
  `B`, so every step, every acceptance and the path of predictions are too. When it is singular, `s` lies in the range of `A` and
  the predictions on the scored rows are still unique. A prediction elsewhere is unique only when its
  covariate row lies in the span of the scored rows. That is X333's rule R2.
- *Still the universal least favourable walk.* It is Section 3.3 of the source with `Σ = A`. The quasi-likelihood rises
  at rate `√(sᵀA⁺s)`, which is 0 only at `s = 0`.
- *Each block has its own fixed metric.* A fold, a node and each outer round build `A` from their own rows and initial fit, and keep it
  for the whole solve.
- *Same endpoint as Newton.* `H` is fixed, so the walk is an ascent of one concave function, and a full solve ends at its
  maximiser under any metric. So D1 changes no converged default fit beyond solver tolerance. The exception
  is a fit whose predictions meet the clip at `α`: there the end depends on the path, which is now free of the
  coding.

**Why the information and not Remark 3's covariance.** For a binary outcome, a correct `q` and unit weights they agree in
expectation. The empirical covariance holds the initial residuals, so it is nearly singular when a direction rests on a row that
the initial fit nearly interpolates. Section 2a.3 shows that it then stalls. `A` reads the design and the initial fit only.

**`target_weights=True`.** `weighted_form` (`submodel.py:1609`) moves `|h|` into the weights and leaves the sign as the covariate. A column times `b` then multiplies the
information by `b` and not by `b²`, so the length and the norm would read the unit: one dose column in mg and in µg gave 5.0411 and 5.0524, SE 0.14, under rev 3, and one number on main.
So for a free basis each column is first divided by its weighted mean size, `P_n w|h_j| / P_n w 1(h_j ≠ 0)` over the scored rows (1 when that is empty), and `weighted_form` is applied to the result.
The route refuses a row that loads two columns, so a recoding can only rescale or reorder them, and this covers every case. The walk and its norm run in the
scaled columns; `epsilon` and the scores are reported in the user's. The dose form of `msm=` (`FittingForm`) needs none of this: its covariate stays linear in the design.

**The two step lengths.** `δ` of `step_bound=` and `step_size=` are lengths in this metric: `√(ΔεᵀAΔε) ≤ δ`, the root mean
square change of the logit with each row weighted by `w q(1−q)`. So the same `δ` allows a larger change of the logit
where risks are near 0 or 1: at a risk of 0.1%, `δ = 0.05` allows about 1.6. This is a declared difference from `tmle3`, for
projections only. A fixed step (`step_search=False`) still steps past the solution when `δ` is long, warns, and is far off (1.7576
against 0.9371 in one fit), but by the same amount at every coding.

**The declared rules.** Let `c_u` be the per-unit contributions of the score columns in outcome units, `C` their
sample covariance (`ddof=1`), and `n_u` the units.

- `scaled_var`: met when `√(sᵀC⁻¹s) · √n_u · min(log n_u, 10) ≤ 1`, with `s` in outcome units. The left side is the largest value,
  over all combinations `a`, of today's ratio for the column `Ha`. So it is today's rule asked of every coding at
  once: whenever it is met, today's rule is met for every column. In one block that solves an update, a coefficient's
  residual is one such combination, `M⁻¹s`. So it is at most `1/min(log n_u, 10)` times the standard error of its score part, with `n_u` the
  units of the block. Today's rule does not give this: it was met with a residual of 3.7 standard errors. Under fold
  targeting each of `K` folds meets the rule on its own units and the residuals can add up. With `n_k` units in fold `k`, `n` in all and `b_k = min(log n_k, 10)`, the whole residual is at most
  `√( (n−1)/n · Σ_k n_k / ((n_k − 1) b_k²) )` standard errors, by Cauchy-Schwarz, for equal and unequal folds. The review measured a median of 0.36 at 300 rows and 5 folds, and 0.68 at 10 folds. Today's rule has the same
  property for one column. The interval adds the residual that is left, so it stays honest.
- `sample_size`: met when `n_u · span · √(sᵀG⁺s) ≤ 1`, with `G = P_n w H Hᵀ` over the scored rows and the scoring columns, under
  `target_weights=True` too ([weighted_gram.py](evidence/weighted_gram.py)); a dose `msm=` reads its fitting covariate and weights. It asks today's bar of
  every combination whose covariate has unit weighted mean square. A bar in outcome units needs such a scale. It implies
  `|s_j| ≤ √G_jj / n_u` for column `j`, so it is looser than today for a column with `√G_jj > 1`, which is the usual case. It leaves a
  coefficient residual of up to 0.10 standard errors on a moderate binary law and 0.39 to 0.48 on rare outcomes, uneven weights and poor
  overlap ([rare_rule.py](evidence/rare_rule.py), 500 rows, 40 draws a law), where `scaled_var` keeps its bound of 0.161 (largest 0.154).
- *The hazard walk of `LTMLE(msm=)`.* Under unit weights `C`, and the thresholds of the columns, read the contributions of the reported coefficient before its inverse Jacobian:
  `w φ (residual + plug − m(β))`, summed over the cells and stacked over the causes, as `hazard.py:5254` builds them. The bound is then against the standard error of the reported curve. Today's rule combines
  curves that are centred cell by cell. They vary more when the risk varies with the modifier, so that rule passes too early, by up to a factor of 2.6. Under other weights `C` reads the score parts, as today, and the bound
  is against their standard error. Both are linear in the design, so the ratio is free of the coding.
  Its `G` is the same matrix on person-time: `P_n w Σ_{k,l} h_m h_m'` over the nodes `k` where the unit is at risk and the causes `l`, with `h` the clever
  covariate of each coefficient at the initial hazards, held fixed. `direction` (`hazard.py:3218`), called with the `m`-th unit vector, gives a row for every treatment level or path.
  `h_m` is the row at the unit's observed level, read through `inputs.at_observed` (`:735`) as the score reads it. A sum over levels is free of the coding too, but makes the rule looser.
- *The ridge of the hazard walk.* The metric adds `1e-12 I` to a covariance in raw columns. Under a declared rule, where the walk stops short, the metric becomes `C + 1e-12 t G`,
  with `C` the covariance as today, `G` the matrix of the point above and `t = tr(G⁺C) / p`. A recoding `B` carries both terms along and leaves `t` alone. The floor on the variances is dropped there, because `G` does its work.
  A ridge scaled to each column is not enough: a modifier shifted by 10,000 SDs moved the interaction by up to 0.014 standard errors. With `G` it moves by at most 7e-9 at 1,000 SDs and 1.0e-6 at 10,000, and by nothing with the
  whole design times 1e-4 ([ridge_real.py](evidence/ridge_real.py), two seeds, the design's own `G`; `h` reproduces the walk's score to 6e-14). The default test keeps today's bits: its largest move was 2e-6 standard errors, with the
  whole design times 1e-6, and 1e-9 with the shifts.
- *Solved is met.* When `s` is outside the range of `C`, the joint ratio is infinite. When one row carries a direction
  the ratio is `log n_u` however small the score is. So a rule is also met when the default test is met. The bound above does
  not hold for such a direction, but its residual is then at solver tolerance.
- *The tolerance of that test is fixed.* Under a declared rule it reads `min(tol, 1e-10)`, not the user's `tol`, in every solver.
  The exit of the iterative loops for a step that no longer moves (`iterative.py:917`, `:1264`) reads the whitened length `√(ΔεᵀAΔε)` of a projection's step, against the same fixed
  tolerance under a declared rule and against `tol` otherwise. The log-ratio alternation keeps `tol`, as now. Today a declared rule does not
  read `tol` (`one_step.py:221`), and this keeps it so. With the raw `tol` a loose one ends the walk early and calls it converged: at `tol=0.05` the review got −0.0001 where
  the fit is 1.01, SE 0.03. With the fixed one the fit is the same number at `tol` 1e-10, 1e-3 and 0.05, under both rules and at both codings ([tol.py](evidence/tol.py)).
- *Rank.* `C` is formed in the whitened basis. Eigenvalues below 1e-10 of the largest are dropped, and the ratio is infinite when more than 1e-10 of
  the whitened score lies outside the span that is kept.

**The default test.** For a projection, the one-step walk and the bounded walk stop at

`√(sᵀG⁺s) ≤ tol / L`, with `L² = max_i h_iᵀG⁺h_i` over the scored rows of positive weight.

- *Why.* The relative score of a raw column reads the coding: in the column `V + 2` the intercept hides the score of a rare feature. With 2% to 5% of the rows carrying the feature, codings 0/1 and
  1/0 differed by up to 0.96 standard errors at `tol=1e-3` under rev 3, and by up to 5.8 on main.
- *It implies the score table.* For any combination `a`, `|aᵀs| ≤ √(aᵀGa) √(sᵀG⁺s)`, and `aᵀGa ≤ max_i|h_iᵀa| · P_n w|Ha| ≤ L √(aᵀGa) · P_n w|Ha|`. So `|aᵀs| / P_n w|Ha| ≤ L√(sᵀG⁺s)`: the relative score of every
  column of every coding is at most `tol`, and `converged` agrees with the table.
- *The sum.* The whitened score is summed in the whitened basis, `mean of w r (H T)` with `math.fsum`, for the acceptance of a step and for the test alike. It may not come from the summed scores of the raw
  columns: a shifted column leaves its rounding there, and whitening enlarges it. With one row of weight 1e-6 of the mean carrying a feature alone, the raw sum left 9 of 20 recoded fits unsolved
  ([tiny_weight.py](evidence/tiny_weight.py)), and this one leaves none ([direct.py](evidence-review/direct.py)). A pairwise sum gave the same 20 of 20. The code may use it in place of `fsum` only if it also passes the two laws of
  [one_row.py](evidence-review/one_row.py).
- *The limit.* At weights of 1e-9 of the mean and less, on a row that carries a direction alone, a fit can end unsolved, and warns. The predictions of the other rows agree to 1e-14.
- *What it does not do.* A loose `tol` still leaves a residual, now the same at every coding: up to 1.6 standard errors at 0.005.

`converged` is true when this test, or the declared rule, holds. "The default test" means this one for those two walks, with the fixed tolerance above under a declared rule. Newton and the hazard walk keep the raw relative score:
Newton gave one number at every coding at `tol` 1e-10 and 0.005, and the hazard walk 0.368028 at every coding tried.

**The log-ratio alternation.** With X333's R6 its stopping rule reads the change in the fitted log ratio, which no coding moves. Under a declared rule the
walk ends at a whole step, so the alternation can still cycle and never settle: 1 of 33 fits in the review, before and after the repair alike, and without a
warning. This row adds that warning.

**Influence curve, remainder, label.** Unchanged. The curve is the one of the solved fit, the remainder is not of the
linear-remainder form. No label rule changes. One group of labels moves: a projection with `step_bound=` under the default test already
matches the rows of the Newton fit (`T49.pooled`, `T50.pooled`), and only its unsolved score made it `experimental`. Solved, it reads
`supported`, which is right because it is the fit those rows measured. `one_step` projections of `TMLE` read `experimental`, solved or not. Under a declared rule the interval still adds the residual of its own
coefficient.

## 2a. Early challenge

1. **Can it work at all?** The version that knows the answer is Newton, which solves the same equation at any coding.
   [probe.py](evidence/probe.py), seed 0, change per unit of the 0/1 or standard-normal modifier, truth 1:

   | fit, pooled scheme, difference scale | shipped, by coding | with the repair |
   | --- | --- | --- |
   | 300 rows, 0/1, 1/0, 37.2/41.9, default test | 0.891, 0.891, **0.040**, SE 0.24 | 0.891 at all |
   | the same, `scaled_var` | 0.835, 0.811, **−0.002**, all "converged" | 0.858 at all |
   | 1,000 rows, mean 0 SD 1; mean 50 SD 10; mean 0 SD 1,000, default test | 0.938, **0.299**, 0.936, SE 0.07 | 0.938 at all |

   In-sample and fold fits, `msm=` and the log scales do the same. [after.py](evidence/after.py) runs the
   repair on 54 settings (2 laws, 4 axes, 3 schemes, 3 rules; the log scales on the first law only) at 3 codings each. All converge, the log-ratio alternation included (`after.py` applies R6 as well), and
   the estimates of a setting differ by at most 5e-12.

   Coverage of the slope for an age-like modifier (mean 50, SD 10), 300 rows, in sample
   ([cover.py](evidence/cover.py)):

   | fit | draws | mean | SD | mean SE | coverage | width |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | shipped one-step | 160 | 0.337 | 0.049 | 0.127 | **0.000** | 0.52 |
   | shipped one-step, `scaled_var` | 160 | 0.337 | 0.049 | 0.127 | 0.963 | 1.79 |
   | Newton | 1,200 | 0.992 | 0.113 | 0.115 | 0.958 | 0.46 |
   | repaired one-step | 1,200 | 0.992 | 0.113 | 0.115 | 0.958 | 0.46 |
   | repaired one-step, `scaled_var` | 1,200 | 0.989 | 0.113 | 0.115 | 0.965 | 0.48 |

   The shipped fits of this table warn that they did not converge. At 37.2/41.9 under a declared rule nothing warns.

2. **Which routes reach the code?**

   | route | answer |
   | --- | --- |
   | pooled, in-sample, fold targeting; both axes; every link and scale | covered |
   | a dose `msm=` (weighted fitting form) | covered, with its own constructors (section 3.1): `A` and `G` read the fitting covariate and fitting weights, whose product with the residual is the same score |
   | `strata=` | covered: the stacked blocks give a block-diagonal `A`. A recoding within one stratum is covered as well |
   | `intermediate=`, missing outcomes, weights | covered: `A` reads the scored rows and their weights |
   | `target_weights=True` | covered by the scaling of section 2. Only designs whose columns are disjoint reach it |
   | clusters | covered: `C` and `n_u` are per unit. With fewer units than columns `C` is singular, so the walk runs to the default test |
   | repeats, bootstrap, delete-one-cluster and replicate-weight refits, `retarget`, truncation curves, sensitivity sweeps | covered: each calls the same solver, and builds its own `A`. The bootstrap stays refused under a declared rule |
   | `LTMLE(msm=)`, iterated mean | D2 and D3 at each node. Shipped with `step_bound=0.05`, 500 iterations: 0.367, **0.012**, 0.320 at three codings; Newton gives 0.367 at each ([routes.py](evidence/routes.py)) |
   | `LTMLE(msm=)`, hazard walk | D3 only. Default test: 0.368028 at every coding. `scaled_var`: 0.3578, 0.3433, 0.3578, SE 0.12 |
   | `CTMLE` | refuses every `msm=`. Takes `effect_modification=` with `strategy="oat", oat_design="per_arm"`: covered. Shipped `one_step`: 1.032, **0.372**, 1.032 at three codings; Newton and the repair give 1.032 at each ([ctmle_coding.py](evidence/ctmle_coding.py)) |
   | `DRTMLE` | not changed, see section 1 |
   | `score_assessment` and targeting curves (`_pooled_targeting.solve_pooled`, `:192`) | untouched: they build an effect-modification submodel on columns of their own, with the fit's targeting settings. The flag is not set there |
   | survival and `SDR` estimators, blips, SNMMs, Riesz fits, the dose-response curve | untouched: no walk solves a user-coded projection there |
   | a fold or node with no scored row of positive weight | `A = 0`: no step, the initial fit is kept |
   | an unconverged fit | as now: a warning, and the interval is shown. The repair makes it rare and does not change what follows from it |

3. **Which input would break the rule?** [hard.py](evidence/hard.py): 500 rows, 3 columns, 40 draws a law, the
   walk under each metric against Newton, at a plain coding and at one with columns shifted by 5 SD:

   | law | information `A` | plain Gram `G` | empirical covariance |
   | --- | --- | --- | --- |
   | rare outcome (1%), poor overlap, log-normal weights, moderate binary | all solved | all solved | all solved, up to 10,290 steps |
   | a feature carried by one row | all solved, at most 97 steps | all solved, at most 180 | **1 of 40 unsolved at one coding, 3 at the other**, predictions off by up to 0.14 |
   | outcome nearly interpolated by the initial fit | all solved | all solved | **0 of 40 solved** |

   [hard_bounded.py](evidence/hard_bounded.py) gives the bounded walk (`δ` 0.05, line search, 16 draws a law). Raw
   columns: all solved at the plain coding, 0 to 4 of 16 at the shifted one after 2,000 iterations. Information: all
   solved at both, median 5 to 15 iterations, at most 127. Gram: all solved, at most 104. With risks from below 1% to
   above 90% the walk ends up to 4e-3 from Newton in one prediction, at both codings alike: the clip binds there.

   One limit remains. A walk under a declared rule stops at a whole step. When a rounding error decides whether the last step
   is taken, two codings can end one step apart. None of the fits above did.

4. **What ends the row?** If a fit in the range of section 1, whose solver meets its test, moves with the coding by more than 1e-6 of its
   standard error under the repair and no rounding tie explains it, the theory above is wrong, and the options D1 to D3 are
   refused for projections instead.

5. **After the challenge.** [fix.py](evidence-review/fix.py) adds the repairs of the default test and of `target_weights=True` to the prototype. All 480 fits of `hard.py`, the 54 settings of `after.py` and 192 bounded fits at each of
   `tol` 1e-10 and 1e-3 converge ([again.py](evidence-review/again.py), [bounded.py](evidence-review/bounded.py)). The prototype cut singular values where the plan cuts eigenvalues; with the planned cut the 54 estimates are the same.

**The log ratio.** With the default solver and fold targeting, 7 of 60 log-ratio fits moved with the coding by up to 2.6e-4 of a standard error, because the
raw shift made the loop stop as stalled. Read on the fitted log ratio, none moved by more than 1e-10 ([stall.py](evidence/stall.py)). That is the evidence for R6,
and the reason why the claims of this row for the log-ratio scale need R6 on main.

## 3. Code

1. `fluctuation/submodel.py`: `Submodel` gains `free_basis: bool = False`, "the columns are a basis the user codes". The *estimators* set it,
   not the shared builders, which other tools call on columns of their own:
   - `estimators/targeting.build_submodel` (`:427`) sets it for the groups `msm`, `effect_modification` and `effect_modification_ratio`. That
     includes the dose `msm=`, on the submodel that the solver receives (`:535`). The solver does not read the flag of its inner fitting form (`:518`), so that one stays unset. `_stratified_ratio_submodel` builds its pieces there.
   - `longitudinal/msm.py:731` sets it on the node submodel, whose group is `"sequential"`, so a group name cannot be the test.
   - The `DRTMLE` loops (`solve_with_reduction`, `:1883`, `_solve_missing_outcome_reduction`, `:2609`, and `_close_at_frozen_reductions`, `:3244`) clear it
     on every submodel they build, in one helper.

   `restrict`, `stratify`, `map_arms`, `weighted_form` and the tiled node forms carry it. The implementation checks each
   `Submodel(` and `replace(` call.
2. New `fluctuation/_basis.py`: `Whitening`, built from `(x, weights)` on the scored rows. It scales each column to unit
   weighted mean square, takes the SVD, and drops directions below 1e-10 of the largest singular value. It gives `T` with
   `TᵀAT = I`, so `A⁺s = T(Tᵀs)`, and offers `norm(s)`, `direction(s)`, the whitened score from the rows, and the largest leverage `L`. A second one is built for `G`. It also holds the column scaling of the `target_weights=True` form,
   in a helper beside `fitting_form` that only free-basis walks call. Coefficients and scores stay in the
   user's columns: only steps and norms use `T`. The rank cut is the one X333 plans for `update_identified`; the
   row that lands second reuses the first one's helper.
3. `fluctuation/one_step.py`: `solve_one_step` tests `submodel.free_basis` at its top and sends such a fit to one new solver,
   which serves the default, the declared rules and `iterate="best"`. The two shipped bodies stay as they are for
   every other fit.
   `_classify_one_step` reads the length of the whitened coefficient there, so the failure label is free of the units too.
4. `fluctuation/iterative.py`: for a free basis the stall exits at `:917` and `:1264` read the whitened step length (section 2). `_bounded_step` (`:1085`) takes an optional `Whitening` for its direction. The two
   `iterate_norm` calls (`:914`, `:1258`) rank by the whitened norm. `_rule_state` (`:793`) calls the joint
   rule for a free basis. Newton steps are not touched.
5. `fluctuation/_score.py`: `joint_rule_ratio(score, contributions, gram, stop, stopping)`. `Fluctuation.thresholds` keeps the per-column
   thresholds, `√G_jj / n_u` for `sample_size`, each raised to `min(tol, 1e-10) · span · score_scale` where that is larger, so the solved-is-met case agrees with them.
   `rule_ratio` holds the joint ratio, or the statistic of the default test over its bar at the fixed tolerance when that is smaller, so it is at most 1 exactly when `converged` is true. `_ratio_bar`
   (`validation/score.py:899`) already reports a ratio that the columns do not reproduce against a bar of 1.
   `ruled_warning` says "largest score over its threshold, over every combination of the terms".
6. `longitudinal/hazard.py:3965`: when `combination` is set, `_rule_state` uses the joint rule on the contributions of section 2, which it takes from one helper shared with `:5254`. Under a declared rule the
   metric is `C + 1e-12 t G`, built once at the initial hazards beside `_full_metric` (`:4323`), with the `G` that `sample_size` reads. The walk is otherwise the shipped one. In the check the rule cost 0 to 30 more steps in about 2,000.
7. `estimators/tmle.py`, `_solve_projection` (`:10725`): one warning when the alternation did not settle: `projection.converged` of the joined record is false. `failure` alone is not enough, because it is set above a fixed 1e-6 and a
   settled fit at `tol=1e-3` holds it too. The folds are solved with `warn=False`, so a
   warning inside `solve_with_projection` would be lost or shown once a fold.

**With X333** (its plan rev 5). X333 decides which fits are identified and when the log-ratio alternation stops; this row decides how an identified fit is walked.
Either can merge first. The statements on what stays bit for bit (sections 1 and 4), on studies (5), and on the fits whose numbers change (7) are for this row without R6.
If it carries R6, default log-ratio projections, and curves on that scale, move by up to 2.6e-4 of a standard error, R6 is a step of its own after step 5 of section 8, and the PR body lists those fits.

| point | what each assumes |
| --- | --- |
| R2 (refuse an unidentified update) | this row claims freedom from the coding only for fits that pass R2. Until R2 merges, a one-arm fold of an `msm=` with an interaction still moves with the coding, under every solver |
| R1 (a fold that lacks the feature) | with `A` singular the walk moves on the span only, so it runs on such a fold whether X333 reports or refuses the fit. If X333 turns back to refusing, nothing here changes |
| X333's exemption of `one_step` from its coding claim | it can be dropped once both are on main. The row that lands second adds the test: an empty fold, `one_step`, four codings, equal headline |
| X333's test "R1 leaves the `one_step` headline equal to the shipped one" | it must patch R1 out on the same solver, not compare with a recorded number |
| R6 (the stop of the log-ratio alternation, in `solve_with_projection` and `effect_curves.py`) | X333 owns it. If this row merges first, it takes the text and the patch of R6 as they stand (`rows/X333/evidence-review/fix-b1.patch`), with X333's tests and its `recorded-before.md` rows, and X333 drops them. The patch was tried on unstratified fits only and leaves out `effect_curves.py`, so the strata block and that file are written from X333's text |
| the warning of an alternation that did not settle | this row owns it. X333 changes no warning there |

## 4. Tests (`tests/unit/test_projection_basis.py`)

- *Coding.* Each axis, link and scheme, at 0/1, 1/0, 37.2/41.9 and an age-like modifier at three scales: `one_step`, `step_bound=` with
  and without the search, both declared rules, `iterate="best"`: equal estimate, standard error, interval and `converged`, at
  1e-6 of the standard error, and `n_iter` within one step a solve. A dose `msm=`, `CTMLE` per-arm, `strata=`, a third arm, `intermediate=`, clusters and weights with
  zeros under `one_step`. A full mixing `B`, not only shift and scale.
- *First, the inputs that broke rev 3.* A feature in 2% and in 5% of the rows at 0/1, 1/0 and `V + 2`, `tol` 1e-3 and 0.005, on both walks (mutation: the raw relative score). One dose column in two units and four disjoint cells with
  one column times 0.1 and 10, `target_weights=True`, both declared rules (mutation: the scaling taken out). The hazard ratio against the covariance of the reported influence curves, on a law with a strong modifier (mutation: curves centred by cell).
- *Default test.* A solved fit has every column's relative score at most `tol`, at each coding. The sum: the two laws of `one_row.py`
  at `V`, `V + 1.2` and `V + 1.3`, through the solver's own sum (mutation: whiten the raw sum).
- *Controls that must fail:* `T` replaced by the identity; `T` without its rotation (diagonal scaling only); one raw threshold per column; the raw
  norm in the acceptance step, under the default test on the rare-outcome or poor-overlap law, because it passes on easier ones.
- *Loose `tol`.* Under each declared rule and each solver, `tol=0.05` gives the fit of `tol=1e-10`, a fixed `step_bound=0.05` that never settles included. Not on the log-ratio scale, whose alternation reads `tol`. Mutations: the raw `tol` in the rule, and in the stall exit.
- *The alternation's warning.* One pooled and one fold fit whose `beta` cycles each warn once. A settled fit does not, at the default `tol` and at 1e-3. Mutation: the warning inside the fold solve.
- *The metric itself.* The tests above pass under any metric built from the design. So the first two steps, a bounded length and both ratios, those of the hazard walk included, are compared with a reference written in
  `numpy` from section 2. Mutations that must fail it: `G` for `A`; `q(1−q)` dropped; `T` from the scoring covariate of a dose `msm=`; `A` for `G` in `sample_size`; the hazard `G` rebuilt at the current state, or summed over
  levels. A cheap check of `h`: `P_n w Σ h · residual` equals `_walk_scores`.
- *Endpoint.* `one_step` and a searched `step_bound=` equal Newton at 1e-6 of the standard error, on a law whose initial score is far from 0 and whose predictions stay off the clip.
- *Joint rule.* Against a direct maximisation over 10,000 random combinations plus the closed-form maximiser; clusters by hand with `pandas`; the rule met implies every column's bound, and every coefficient's
  bound in one block. A fold fit passes the fold bound of section 2 and fails the one-block bound, once with equal folds and once with an unequal split of clusters; a one-row feature converges; fewer units than columns.
- *Rank.* An empty feature, a block of weight 0, a one-row feature, a covariance with eigenvalue ratio 1e-14, a tiny score.
- *Flag.* Each constructor of section 3.1 sets it and each transform carries it; `DRTMLE`, arm means, `score_assessment` and targeting curves do not have it. Mutations: dropped in `restrict`
  (fails the fold test), dropped on the outer dose submodel (fails the dose test).
- *Label.* A bounded projection reads the same label at 0/1 and at mean 50, SD 10, on both scales.
- *Nothing else moves.* The replay of `architecture-invariants.md` ("Option defaults keep the shipped code path") over all committed studies at
  `--rtol 0`. Expected differences: none, or those of R6 if this row carries it. The committed studies use the default solver, so `score_assessment`, a targeting curve, `DRTMLE` projections and arm means are also compared under
  `one_step` and `step_bound=`, bit for bit.
- `LTMLE(msm=)`: iterated mean with `step_bound=`, hazard with both rules, three codings, the modifier times 1e-4, the whole design times 1e-4, and shifts of 1,000 SDs at 1e-6 and 10,000 SDs at 1e-5 of a
  standard error (mutation: the ridge scaled to each column).
- Existing tests that compare a projection's path with a hand-written raw walk (`test_step_bound.py`, `test_stopping_rule*.py`,
  `test_best_iterate.py`, `test_continuous_msm_weighted_fluctuation.py`) are read one by one. Each that uses a
  projection gets its reference rewritten in the whitened basis, never a looser tolerance.

## 5. Studies

No new study. The row adds no estimator, interval or label: a solved one-step fit equals the Newton fit, whose evidence exists, and
the claim made here (no dependence on the coding) is exact and tested. The table in 2a.1 is a diagnostic.

No registered study should rerun. `option-stopping-point` and `option-stopping-ltmle` measure arm means and regimen
curves. `hazard-msm` runs the hazard walk under the default test, which does not change. The implementation confirms this by
running a few replicates of every study with a counter on the new code: no study may count.

## 6. Plots and assessment

No result class, option, family, estimand or support-key value is added, so no kind joins `KINDS` or the plot matrix.
`score_equations()`, `score_check()` and `summary()` read `rule_ratio` and `thresholds`; a test renders each on a projection
under both rules. `effect_curves.py` adds a coefficient's residual to its margin (`:357`), from the score itself, so it is right under the
new rule. Every other operation reads the targeted fit and is unchanged.

## 7. Docs

`point-treatment-tmle.md` (the three rules, `:1005-1031` on working-model columns, the step bound, best iterate, and the declared differences from `tmle3`: new D5, projections
use the design's own scale), `longitudinal-tmle.md` (the `msm=` row of the node options, and the hazard walk's rules), `msm-projections.md:133`,
`conditional-effects.md`, `collaborative-tmle.md:344`, `evidence.md:524-530`, `settings.md` (`step_bound`, `step_size`), the docstrings of both (`iterative.py:654`, `_score.py:315`, `targeting.py:380`, `one_step.py:86`), `references.md` (Remark 3 and Section 4.3), the module docstring of `one_step.py`, and
what `tests.docs_impact` lists. The docs do not tell users to centre a modifier: they no longer need to. The PR body lists the fits
whose numbers change: projections under `one_step`, `step_bound=`, a declared rule or `iterate="best"`, and the `step_bound=` projections whose label moves to `supported`, and hazard projections under a declared rule.

## 8. Order

1. `_basis.py`, the flag and its tests. 2. D1. 3. D2 and D3 on `TMLE`. 4. `LTMLE`. 5. The alternation's warning. 6. Docs. One PR. No dependency on another
row; see "With X333" for the overlap.

## 9. Settled questions

1. `δ` and `step_size` change their meaning for projections. A length in raw columns has no meaning a user can set, and the
   alternative is a refusal. The plan review agreed.
2. An unconverged targeting keeps its interval and its warning. Withholding it would bind every estimator, so it needs a row of its own.
