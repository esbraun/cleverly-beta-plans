# X393 plan: refits solve their targeting in full

**Dropped, 2026-12-30. Do not build.** The [independent review](independent-plan-review.md) found two blockers, both [confirmed](independent-plan-review-check.md): a jackknife must describe the reported estimate, and this rule describes another one. The row closes with a documented limit.

Rev 1, 2026-12-30. Library anchors are at cleverly-tmle `2e70534f`, under `src/cleverly/` unless a path says otherwise.

## The change in short

1. Every refit of `cluster_variance="jackknife"` and `replicate_variance="refit"` solves its targeting with the library's default controls, whatever controls the fit declared.
2. A replicate design that centres at the full estimate (`mse=True`) centres at one more such refit, on the full weights, when the fit's controls are not the settled ones.
3. A refit whose score equation has a finite solution and is still open counts as a failed refit. A refit whose equation has no finite solution keeps today's treatment, estimate by estimate.

**What a user sees.** With the default controls nothing changes, in any bit. With limited controls (`stopping=`, `step_bound=`, `iterate=`, a large `tol`, a short `step_size`) the standard error becomes the one a default fit has on the same data. Today it is up to 25% too small or 130% too large, usually without a warning, because the full fit converged. The estimate stays. A fit with a fixed `submodel_alpha` and rare events can lose intervals (2a.3). There is no new option.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `docs/technical-reference/inference.md`, "Cluster jackknife" and "Replicate weights" | the shipped argument: with smooth estimating equations a refit differs from the full estimate by $-\tilde\psi_g/(J-1)+o_P(J^{-1})$ |
| [evidence.md](evidence.md) sections 1 to 7 | the defect on three routes, the exact witness, two failed rules and one untested |
| [X369 plan](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/plan.md) 3.5, T7 and [its closing read](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/independent-plan-read-rev3.md) | the same question on the jackknife of `LTMLE` |

No outside source is cited. The argument of section 2 is the algebra of the shipped formula.

## 1. Scope

**Ships.** The three points above on the four routes that refit for a variance:

| route | code |
| --- | --- |
| jackknife of the stacked point `TMLE` | `estimators/tmle.py:6310` |
| replicate refit of the in-sample point `TMLE` | `estimators/tmle.py:6399` |
| jackknife of `LTMLE` | `longitudinal/estimator.py:8323` |
| replicate refit of `LTMLE` | `longitudinal/estimator.py:8198` |

**Refused.** Nothing new.

**Out of scope.**

- *The full fit.* Its controls, estimate, `converged` flag, warnings and support label stay.
- *The bootstrap.* A bootstrap draw moves the estimate by about one standard error, a deletion by about $1/\sqrt J$ of one. A declared rule allows an error that is small against the first and not against the second (section 2).
- *Learners that did not converge inside a refit.* The user owns the learners.
- *X369's held policies.* They sit on the same private copy of the estimator and do not meet this change.

## 2. Theory

**Estimand, identification and influence curve** do not change. No remainder is added, so the linear-remainder form does not arise.

**What a refit must solve.** Let $T_r$ be the solution of refit $r$, $t_r=T_r+e_r$ the value that is returned, and $V$ the quadratic form of the variance. $\sqrt V$ is a seminorm, so $|\sqrt{V(t)}-\sqrt{V(T)}|\le\sqrt{V(e)}$. For the delete-one jackknife with $|e_r|\le\tau$, $V(e)\le(J-1)\tau^2$. Write the standard error as $\sigma/\sqrt J$, with $\sigma$ the spread of a cluster's influence. The relative error is at most $\sqrt{J(J-1)}\,\tau/\sigma$, so $\tau$ must be $o(1/J)$. That is the $o_P(J^{-1})$ of the shipped argument.

| rule of the solve | $\tau$ | bound on the relative error of the standard error |
| --- | --- | --- |
| default, `relative` at 1e-10 | about 1e-10 | about $10^{-10}J/\sigma$ |
| `sample_size` | $1/n_u$, at least $1/J$ with clusters as units | up to $1/\sigma$: does not fall with $J$ |
| `scaled_var` | the standard error over $\min(\log n_u,10)$ | up to $\sqrt{J}/\min(\log n_u,10)$: grows with $J$ |
| a step or iteration limit | none | none |

The two declared rules are sound for an estimate, whose error they keep below its standard error. They are not sound for the difference of two estimates that is $\sqrt J$ times smaller. So the solver's own verdict cannot decide whether a refit counts, which is why the first two rules of this row failed.

**The refit is still a refit of the same estimator.** For a logistic fluctuation with a fixed clever covariate the loss is convex and strictly so in the fitted values. Its solution, when finite, is unique in the fitted values. It does not depend on the path, the step bound, the stopping rule or the reported iterate. So a settled refit is where the user's own walk would end. In a hazard fit the covariate moves with the hazards, and two solved walks can end at different points with the same influence curve. The algorithm (`targeting=`) is kept, and all refits and the centre take one path, so the form reads one functional.

**The centre.** With `mse=True` the form is $\sum_r c_r(t_r-t_0)^2$. An error $e_0$ of the full estimate adds up to $e_0^2\sum_r c_r$, which is $(J-1)e_0^2$ for JK1. So the centre must be settled like the refits. Without it one ordinary fit gets a standard error 54% too large ([output](probes/output-mutate.txt), "no centre"). With `mse=False`, and in both jackknives, the centre is the mean of the refits and no further refit runs.

**What the interval then says.** The estimate that the user asked for, with the sampling variance of the solved estimator. Under a declared rule the two agree to first order, and the shipped interval already adds the allowance of the rule. A full fit cut far from its solution keeps an estimate that is off. That is a bias, which no variance shows. The convergence warning and the score check report it, as today.

**A refit that stays open.** With the default controls an equation that has a finite solution was solved in every default fit tried. It stays open when the solution lies outside a fixed `submodel_alpha` interval. The returned value is then where the clip stopped the walk. No bound on $\tau$ holds, so the refit fails.

**An equation without a finite solution** (a separated score). The refit's estimate carries a status that names it, for the estimates that read it only. The variance code already fails those (`inference/cluster_jackknife.py:761-775`, `inference/replicate.py:1052-1064`). The other estimates of the refit are right and count.

## 2a. Early challenge

Laws, seeds and limits of D1 to D5 were [declared](probes/declared-settle.md) and pushed (`ee87c1fe`) before the draws. Trial: [settle.patch](probes/settle.patch). Output: [output-settle.txt](probes/output-settle.txt), draws in [settle](probes/settle).

**1. Can it work at all?** Yes. On the exact law of [declared.py](probes/declared.py) the standard error is $\sqrt{15}/90$. Under `relative`, `scaled_var` and `sample_size`, each with a step bound of 1e-5 and one iteration, the trial gives it to 1e-12. Main is 4.3% short in all three.

| test | limit | result |
| --- | --- | --- |
| D1: 648 default fits, 18 configurations, three event rates | equal to main in every bit | all 2,808 estimates and 2,630 intervals equal. 13 of the full fits had not converged |
| D2: six limited controls on four configurations, 8 seeds | SE within 1e-6 of the default fit's | within 1e-8, none of 576 intervals lost. Main: −25% to +130% |
| D3: 600 samples, 20 groups, step bound .05 | mean SE over spread .90 to 1.15, coverage at most .015 below the default fit's (.943) | `sample_size` 1.016 and .975. `scaled_var` .991 and .960 |
| D4: X369's design, 80 fits | each interval of the fixed arm that main shows stays | 61 of 61 |
| D5: `submodel_alpha=.99`, rare events | none, counted | point 3 |

In D3 main's coverage is .960 and .953, so its intervals are not short on average there. The allowance for the declared rule covers for the standard error. The harm is in the single fit: one in twenty of main's standard errors is more than 11% too small (`sample_size`) or 9% (`scaled_var`), and one in twenty under `scaled_var` is more than 18% too large. The row stays S3.

Added after D1, because it had no working model over regimens: 40 default fits of one are equal in every bit, and 80 limited standard errors are exact (main −13% to +29%, [output](probes/output-msm.txt)). The trial patch gained the check of working models with it. No other configuration reads those lines.

**2. Which routes reach the code?**

| route | reading |
| --- | --- |
| folds (stacked point, cross-fitted `LTMLE`) | covered, T2, D1, D2 |
| repeats, fold-specific and fold-evaluated targeting, learned rules, incremental interventions, `DRTMLE`, `CTMLE`, `SDR`, `IPSI` | untouched: refused with a refit variance |
| clusters and weights | covered, all cells of D1 and D2 are weighted |
| one-step targeting, point and hazard | covered, T2 |
| working models, point and longitudinal | covered, T2 |
| linear fluctuation | untouched: it is solved in one step and refuses a declared rule, a step bound and the best iterate |
| contrasts, ratios, several regimens | covered: they read the same matrix |
| replicate designs with `mse=False`, BRR, Fay, bootstrap weights | covered, T3. The form is general |
| empty cells and constant nodes | untouched, D1 at about 1.5% events |
| a refit that raises | untouched: fails as today |
| a refit without a finite solution | untouched, T5 |
| stored copies | the variance is stored, not the controls of the refits. `result.estimator` keeps the user's controls, T6 |
| a full fit that did not converge | covered: its refits are settled. Its warning and label stay |

**3. Which input would break the rule?**

- *A fixed prediction interval that excludes the solution.* `submodel_alpha=.99` with 1.5% to 6% events ([output](probes/output-pinned.txt)). Of 656 intervals shown on main beside a converged full fit, point 3 of the rule takes 138. Two of the default fits withhold these too. Of the other 136, 89 have a standard error more than 1% from the default fit's on the same data, and 39 more than 10%, mostly too small (down to −50%). So 47 sound ones go. Beside a full fit that did not converge it takes all 108, of which 78 of the 98 comparable are off by more than 1%. Of the 518 that stay, 3 are off by more than 10%. The setting is not a default, "No study covers a number" (`methods.py`, `submodel_alpha`), and the warning names the remedy.
- *A full fit cut far from its solution* (step bound .002, one iteration). The standard error is the settled one. The estimate is not moved to the solution, see section 2.
- *A long one-step walk.* A settled one-step refit takes up to 20,000 steps when the score is separated. The default one-step fit does the same today. In D2 the time per fit rose from 1.6 to 2.4 seconds on the one-step cells, and by the noise elsewhere.

**4. What ends the row?** If a correct build changes any number of a default fit, or a limited fit's standard error differs from the default fit's by more than 1e-6, stop with no change and document the limit. If the review finds an input of ordinary use where point 3 takes an interval that is right, with default controls, point 3 goes back to a design.

**Rules not taken.** A count or a warning keeps a wrong number. The flag alone removes sound intervals (5 of 54 in default fits). The solver's own tolerance accepts a 4.3% error. The bound of [evidence.md](evidence.md) section 7 is sound to first order, but it withholds where this rule repairs. By the table of section 2 it would withhold in most fits with a declared rule.

## 3. Code

1. New module `inference/_refit_targeting.py`:
   - `SETTLED_CONTROLS`: `stopping="relative"`, `tol=1e-10`, `step_bound=None`, `step_search=True`, `iterate="last"`. `SETTLED_ITERATIONS = 20`, `SETTLED_STEP = 1e-3`.
   - `settled_controls(estimator) -> dict`: these, with `max_iter` the larger of the estimator's and 20, and `step_size` the larger of the estimator's and 1e-3. A larger budget or step is the user's way to reach a solution, so it is kept.
   - `is_settled(estimator) -> bool`: every one of these equals the estimator's own value.
   - `settle(refitter) -> None`: sets them on the private copy.
   - `open_step(fluctuation) -> bool`: `not fluctuation.converged and fluctuation.separation is None`.
   - `OPEN_REFIT = "a targeting step did not reach its solution"`.
2. All four routes call `settle(refitter)` right after `refitter.n_jobs = 1` (`tmle.py:6356`, `:6445`, `longitudinal/estimator.py:8241`, `:8362`).
3. All four workers, after the refit and before `return ..., dict(result.estimates), ""` (`tmle.py:6371`, `:6458`, `longitudinal/estimator.py:8268`, `:8378`): when the refit is open, `return code, None, OPEN_REFIT`. A private function in each estimator module decides:
   - *point*: `open_step` of any `draw.fluctuations.values()`.
   - *longitudinal*, for each `fit` in `repeat.fits.values()`: skip when `fit.converged` or `_separated(fit)` (`estimator.py:7176`). With a `hazard`, open. Otherwise open when `open_step` holds at a step whose time is not in `constant_nodes(fit)`. For each `model` in `repeat.msm_fits`: open when `open_step` holds for a node, when `model.projection.converged` is false, or when `model.hazard` is set and did not converge.
   - It fails the whole refit. A refit of one plan alone keeps its interval, and the warning says so.
4. The centre, in both `_replicate_refit`: `centred = rw.mse and not is_settled(self)`. When true, the worker also runs for `r = -1`, on `replace(data, replicates=None)`, with the full weights in the follower check of `LTMLE`. Its result goes to `refit_estimates(..., centre=...)`, a new keyword with default `None` (`inference/replicate.py:1000`). There, for each name, the centre's `inference_value` replaces the entry of `full`. A centre that raised, is open, is withheld (`refit_withheld`) or is not finite marks every replicate of that name as failed. The docstring of `RefitCovariance.full` (`:627`) says "the centre under `mse=True`: the full estimate, or its settled refit". When the centre raised or is open, `failures` gets the entry `(-1, "the refit on the full weights: ...")`. The warning names this case instead of listing every column.
5. The preview counts the further refit: `_plan_replicate_refit` (`tmle.py:4102`, `longitudinal/estimator.py:10416`) uses `n_replicates + centred`.
6. Texts. The four warnings (`tmle.py:6389`, `:6481`, `longitudinal/estimator.py:8292`, `:8398`) say "raised, left its targeting open, or withheld an estimate". When a failure is `OPEN_REFIT` they add: "A fixed submodel_alpha can exclude the solution: use submodel_alpha='auto', or fit one plan at a time." The `reason` of `jackknife_refit_plugin` and `replicate_refit_plugin` (`_inference_status.py:2059`, `:2093`) names the case.
7. Docstrings: `cluster_variance` and `replicate_variance` of both estimators, `Targeting` (`methods.py:825`) at `stopping`, `step_bound` and `tol`, one sentence each: refits for a variance use the default controls. The module docstrings of `cluster_jackknife.py` and `replicate.py`.

The trial patch differs in names, and in how it reports a failed centre.

## 4. Tests

In `tests/unit/test_refit_targeting.py`.

| test | what it checks | what makes it fail |
| --- | --- | --- |
| T1 exact law | `declared.py`'s law, three rules, step bound 1e-5 and one iteration: SE $=\sqrt{15}/90$ to 1e-10 | `settle` removed: −4.3% |
| T2 controls do not matter | SE of a limited fit equals the default fit's to 1e-6: point jackknife and refit, `LTMLE` jackknife and refit, a per-horizon hazard, a one-step hazard, both working models. One witness per control: `stopping` (one-step), `tol` (one-step, 1e-2), `step_bound` with one iteration, `step_size=1e-7` | each control left as the user set it, one at a time. Measured on the point jackknife: `stopping` −27%, `tol` −22%, `step_bound` fails the refits. `iterate` alone has no witness, because an unbounded walk ends at its best iterate |
| T3 the centre | JK1 with `mse=True`: as T2, and one refit more than columns. `mse=False` and a settled fit: as many refits as columns. BRR once | the centre left at the full estimate: +54% on the fit of [mutate.py](probes/mutate.py) |
| T4 an open refit | `submodel_alpha=.99`, a full fit that converged: the interval is withheld, and `failures` names exactly the refits whose hand refit is open. All four routes, and a centre that is open | the check removed |
| T5 no finite solution | two static plans, seed 39301 of [mixed.py](probes/mixed.py): the plan beside the separated one keeps its interval, equal to its fit alone | the flag used in place of `open_step` |
| T6 nothing leaks | `settle` changes nothing on a default estimator. The constants equal the constructor defaults of `TMLE` and `LTMLE`. `result.estimator` and `loads(dumps(result)).estimator` keep the user's controls | `settle` on the user's object. A default changed in one place |
| T7 the preview | its count of refits equals the refits run, with and without the centre | the centre not counted |

Once, for the PR, the build repeats D1 and D2 and the working-model screen against main and puts the counts in the PR.

## 5. Studies

**None runs, none moves.** Thirteen modules under `tests/studies` name `cluster_variance` or `replicate_variance`. None sets `stopping`, `step_bound`, `iterate`, `submodel_alpha`, `node_bounds` or one-step targeting (a search of each file). `max_iter` and `tol` there belong to learners. So `settle` changes nothing in them, and only an open refit could. D1 found none in 648 fits. The build repeats one draw of each registered cell that shows a refit variance, on both trees, bit for bit. A cell that differs gets a line in `tests/canonical/recorded-before.md`. No label is claimed: the jackknife has no support row, and a fit with limited controls stays `experimental`. CPU-hours: 0 for studies, about 1 for the comparison.

## 6. Plots and assessment

No result class, method, engine, target, estimand or support-key value is added. Every plot and every assessment operation reads the estimate, its variance and its status as before: unchanged. No entry in `_capability_sweep_support.py` or the plot result matrix.

## 7. Docs

- `inference.md`, "Cluster jackknife": refits use the default targeting controls and why (two sentences from section 2). A refit that stays open is a failed refit. The rows of both statuses.
- `inference.md`, "Replicate weights", and `replicate-weights.md`: the same, and the centre.
- `docs/user-guide/settings.md`, at the targeting controls: refits for a variance do not read them.
- `run-time-and-memory.md`: one more refit under `mse=True` with limited controls.
- Release note: the standard errors that change, and the intervals under a fixed `submodel_alpha`.
- `docs/roadmap.md`: no entry exists. `tests/docs_map.py`: the new module joins the area of `inference/cluster_jackknife.py`.

## 8. Order and dependencies

**X369** changes the same worker of the `LTMLE` jackknife. Its item 3.5 and T7 (any flag fails the whole refit) give way to this plan: one rule for both rows. Its seed 375 then has an interval, because its refits are solved. The 61 intervals of D4 stay, where 3.5 removes those beside a separated refit. X369's holding of policies is not touched, and either row can be built first. If X369 comes first it leaves 3.5 out.

The build starts from [settle.patch](probes/settle.patch): module, four routes, centre, preview, texts, tests, docs.

## 9. Open questions

1. *Should an open refit fail only the estimates that read it?* No. It would save some of the 47 sound intervals under a fixed `submodel_alpha`. It needs a map from estimates to solves on every route, for a setting that no study covers.
2. *Should a limited full fit also be moved to its solution?* No. The user asked for that estimate.
