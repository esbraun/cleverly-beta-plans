**Verdict: amend then implement**

Plan rev 1, read at plans commit `a64bf723`; code at cleverly-tmle `581e1a3a`. Reviewed 2026-12-28.
Blockers 0, majors 7, minors 6, nits 1.

The core idea is right. The walk in the information metric does not depend on the coding, ends at the Newton
solution and survived every input tried here. The majors are two wrong claims in the theory, one undefined rule, and
gaps in the list of routes. Each has a text or small design fix. None needs a new method.

The scripts marked *own* were throwaway and are deleted. Each entry says what they ran.
Evidence scripts ran from `evidence/` with `OMP_NUM_THREADS=1 .venv/bin/python <script>`.

## Claims checked

| claim | result |
| --- | --- |
| `iterative.py:793`, `:914`, `:1085`, `:1258`; `submodel.py:860`, `:1270`; `targeting.py:1010`, `:3653`; `hazard.py:3965`, `:4323`; `longitudinal/msm.py:731`; `score.py:899`; `effect_curves.py:357` | all correct |
| "the builders that set the flag" are `msm_submodel` and its callers, plus `longitudinal/msm.py:731` | **incomplete**, findings 2 and 3 |
| D1 to D4 read raw columns | correct |
| the hazard walk weights by the full covariance | correct. Its floor `SIGMA_FLOOR` = 1e-12 did not bind: 0.368028 at V coded (0,1), (0,1e-4) and (0,3e4) (*own*, `routes.job` at those codings) |
| `_ratio_bar` reports a ratio the columns do not reproduce against 1 | correct |
| `replicate.py`, `_rule_bound_se`, `_rule_floor` | read thresholds only for estimands that `_column_weights` maps. It returns `None` for a projection. No finding |
| sources: Section 3.3, Remarks 2 and 3, Section 4.3 (13), Lemma 1 of arXiv:2107.01537v2 | read in the PDF. Any `Σ` in 3.3; Remark 2 diagonal; Remark 3 full covariance; the lemma needs a bounded likelihood; `c_n = √M_n` for Remark 3. All as the plan says |
| `CTMLE` takes `msm=` over a dose only | **false**, finding 6 |
| `effect_curves.py` untouched | **false**, finding 3 |
| every fit reads `experimental` unless it already matched a row | **misleading**, finding 7 |
| the "With X333" table | matches X333 rev 4 in all five rows. No finding |
| `prototype.py` does what the plan describes | yes for the metric, the rank cut (scaled columns, 1e-10), `scaled_var` and the default test. **No** for `sample_size`, finding 5 |

## The early challenge, rerun

- `probe.py binary difference`: pooled one-step 0.89130 at 0/1 and 1/0, 0.03958 at 37.2/41.9 (SE 0.243, "NOTconv").
  `scaled_var`: 0.83471, 0.81080, -0.00200, all "conv", no warning. Matches the plan. The residual of 3.7 SE follows from
  the printed interval -1.377 to 1.374: 1.375/0.243 - 1.96 = 3.7.
- `after.py`: 54 settings, all "conv", largest spread 5.1e-12, equal `n_iter`. Matches.
- `cover.py 40 300`: shipped 0.000 and 1.000; Newton 0.937; repaired 0.937 and 0.943. The plan's 1,200 draws were not rerun.
  The difference from 0.958 is 1.7 Monte Carlo SE.
- `stall.py`: shipped fold 7 of 60 over 1e-7, max 2.6e-4 and 2.3e-4; repaired 0 of 60, max 9.9e-11. Matches.
- `hard.py`, `hard_bounded.py`, `routes.py`, `drtmle_coding.py`: match the plan's tables.

*Own* end-to-end fits with the prototype: 600 rows, `Linear` in 3 modifiers (9 in one law), a random full mixing matrix plus
shifts, 4 to 6 seeds, 3 codings, the default and both declared rules.

| law | largest move across codings, in SE | converged |
| --- | ---: | --- |
| full mixing, pooled and fold, difference | 4.1e-9 | all |
| 9 modifiers, pooled and fold | 1.8e-12 | all |
| Student t(2.5) modifiers | 1.1e-9 | all |
| 30% weights of zero, the rest log-normal, pooled, in sample and fold | 1.3e-9 | all |
| clusters of 5, pooled, in sample and fold | 4.2e-9 | all |
| `strata=`; a third arm; `intermediate=` | 4.1e-9; 3.3e-9; 3.0e-9 | all |
| binary, predictions near the clip | 7.0e-7 (Newton itself 5.6e-7) | all |
| 1.5% outcome, difference and log ratio | 8.1e-7 (Newton itself 1.4e-7) | all |
| log ratio on mixing, zero weights and t(2.5) | 3.5e-12 | all |

The dose `msm=` (600 rows, V at (0,1), (50,60), (0,1000)): Newton 1.02298, repaired one-step 1.02298 in 55 steps, `scaled_var`
1.02635 in 45 steps, equal at all three codings. 
Nearly collinear terms (*own*, `U = V + ` noise, 600 rows, 4 seeds, 3 mixings): with noise 0.01 the fits moved by 3.0e-11 SE, with 0.001 by 2.8e-9 SE (Newton the same), all
converged in at most 36 steps. With 1e-4 and 1e-5 every seed is refused with a `DataError` at some or all of the mixings, before targeting.

`step_bound=0.05` with the search was never run end to end by the plan. I ran the shipped walk on the whitened columns, which is the
planned step: `TMLE` 0.937133 and 0.937343, `LTMLE(msm=)` 0.367382, equal to Newton and at all three codings.

**No input broke the invariance or the end point.** The end condition of 2a.4 is not met.

## Checks without a finding

- *Theory of the walk.* I derived it again. `A⁺s` under `H → HB` gives the same `Hε` on the scored rows, because `s` is in the range of `A`,
  also in the fitting form (`fw·fH = w·H` row by row). The step size, the acceptance and the line search depend on `Hε` and `sᵀA⁺s` only.
- *Metric fixed at the initial fit, one per fold, node and outer round.* Correct. Each solve has one concave objective, and `A` is a function of the design and the initial fit.
- *Newton.* Its raw tests cannot give a wrong number that reads as converged: `converged` is judged on the score afterwards.
- *Other routes.* `SurvivalTMLE`, `ContinuousSurvivalTMLE`, SDR, `SurvivalDRTMLE`, `SurvivalCTMLE`, blips and Riesz fits do not walk a user-coded projection.
  `solve_per_horizon` refuses `msm=`.
- *Studies.* No registered study fits a projection with a bound, a declared rule or `iterate="best"`. The one-step ones (`hazard-msm`, `projection-thin-cells`) use
  the hazard walk under the default test. No study needs a rerun and none needs to be added. No projection row holds a declared rule in its key.
- *Plots and assessment.* The list is right, except for the score assessment and the targeting curve (finding 3).

## Findings

### 1. Major: the bound on a coefficient's residual is false under fold targeting

Section 2 says that when `scaled_var` is met, the score part of a coefficient's error is within `1/min(log n_u, 10)` of its standard error. That
holds for one block. Under `targeting_scheme="fold"` each fold meets the rule on its own units, and the residuals add up. The attainable
pooled bound is about `√K / log(n_u/K)`.

*Own*: prototype, `age` law, difference scale, 60 seeds, pooled residual of a coefficient over the SE of its score part.

| n, folds | median | max | plan's bound | `√K / log(n/K)` |
| --- | ---: | ---: | ---: | ---: |
| 300, 5 | 0.363 | 0.456 | 0.175 | 0.546 |
| 300, 10 | 0.684 | 0.762 | 0.175 | 0.930 |
| 1,000, 10 | 0.392 | 0.544 | 0.145 | 0.687 |

The interval adds the realised residual, so it is not wrong. The claim is, and so is the planned test "the rule met implies every coefficient's bound" on
a fold fit. A fit that passes by "solved is met" also escapes the bound (one-row direction: ratio 5.70 = `log 300` at any size of score).

**Fix.** State the bound per block that solves, with `n_u` the units of the block. Give the fold bound above. Name the "solved" exception. Test both forms.

### 2. Major: the dose `msm=` builder is not in the list that sets the flag

The route table calls a dose `msm=` covered. Section 3.1 sets `free_basis` in `msm_submodel`, in the builders that call it, and in `longitudinal/msm.py:731`.
The dose covariate comes from none of them. `build_submodel` constructs it directly at `estimators/targeting.py:518` (fitting form) and `:535`.
*Own*: a counter on `msm_submodel` during dose fits read 0 calls. As written, dose fits keep the shipped walk and nothing refuses them.

**Fix.** Name both constructors. Add a dose `msm=` fit under `one_step` at three codings to the *Coding* test, with a mutation that drops the flag there.

### 3. Major: setting the flag in the shared builder changes the score assessment and the targeting curve

The plan calls `effect_curves.py` untouched and promises "bit for bit" for fits whose columns the user does not code. `_pooled_targeting.solve_pooled`
(`:249`) calls `effect_modification_submodel` and solves with the fit's own targeting settings. `score_assessment` and the targeting curves both use it.
*Own*: `score_assessment` on a `targeting="one_step"` ATE fit solved group `effect_modification` in 43 steps shipped and 41 under the prototype, and the first value moved
from -0.25011271327 to -0.25011271686.

The columns there are already orthonormal, so nothing needs repair.

**Fix.** Set the flag where the estimator builds its projection (`estimators/targeting.build_submodel`), not in the submodel builder. Or clear it in `solve_pooled`. Add both
tools to the *Nothing else moves* test under `one_step` and `step_bound=`: the replay runs committed studies, and those use the default solver.

### 4. Major: `sample_size` has no definition for the hazard walk

`joint_rule_ratio` takes `gram`, with `G = P_n w H Hᵀ` over scored rows. Section 3.6 uses it in `hazard.py:_rule_state`. The hazard walk has no such matrix: its
clever covariate changes with the state, and `_rule_state` holds only influence curves. The route is live: `routes.py` gives 0.366784, 0.368047 and 0.368028 for `sample_size` at three codings.
`C` also differs there. Under unit weights the hazard contributions are full influence curves, not score columns.

**Fix.** Define the scale for the hazard walk (for example the metric `_full_metric` fixed at the initial hazards, or the Gram of the combined clever covariate at the
initial state). Say which contributions `C` reads. Test it at three codings with a mutation. Otherwise refuse `sample_size` with a hazard `msm=`.

### 5. Major: `sample_size` was not tried as planned, and its record would contradict itself

- *Evidence.* `prototype.joint_ratio` scores `sample_size` in the walk's basis `T`, which is `A` when `METRIC="info"`. The plan uses `G`. So the 18 `sample_size` settings of `after.py`
  tested another rule. *Own*, on the laws of `hard.py`: the ratio under `A` is 2.0 times the ratio under `G` on three laws and 8.3 times on the 1% outcome. The planned rule stops earlier than anything tried.
- *Meaning.* For `scaled_var` the joint rule implies today's rule. For `sample_size` it does not: a column may keep a score up to `√G_jj` times today's threshold. `√G_jj` was 2.1 to 5.0
  on those laws, and grows with the units of the column. The plan does not say so.
- *Record.* `Fluctuation.thresholds` keeps `1/n_u` per column. Its docstring says the rule is met when every column is within its threshold. A met rule can then show a column above it.

**Fix.** Say that `sample_size` is looser per column than today for projections. Record `√G_jj / n_u` as the threshold, which the joint rule does imply. Rerun `after.py` with `G`, with the residual in SE on a rare outcome.

### 6. Major: the `CTMLE` row is wrong, and hides a live route

`CTMLE` refuses every `msm=`. *Own*, dose: "CTMLE strategies require a discrete treatment"; arms: `_MSM_REFUSAL` (`ctmle.py:1294`). It does take `effect_modification=` with
`strategy="oat", oat_design="per_arm"` (`projection_refusal`, `ctmle.py:1331`), and support rows cover that fit. *Own*, 600 rows, `age` law:

| setting | (0,1) | (50,60) | (0,1000) |
| --- | ---: | ---: | ---: |
| default | 1.02976 | 1.02976 | 1.02976 |
| shipped `one_step` | 1.02976 | **0.36717** | 1.02961 |
| shipped `one_step`, `scaled_var` | 1.01884 | **0.36717** | 1.02806 |
| repaired `one_step` | 1.02976 | 1.02976 | 1.02976 |
| repaired, `scaled_var` | 1.03638 | 1.03638 | 1.03638 |

**Fix.** Correct the row. Add this fit to the *Coding* test. Add `collaborative-tmle.md:344` to the docs list.

### 7. Major: labels do move

The plan says labels are unchanged. The point key ignores `step_bound=` under the default rule (`_support.py:2524`), so a bounded projection matches `T49.pooled` and `T50.pooled`,
and only an unsolved score makes it experimental. The repair solves the score. *Own*, binary outcome, 2,000 rows, `step_bound=0.05`, `max_iter=100`, V at (50,60):

| scale | shipped | repaired |
| --- | --- | --- |
| difference | 0.1075, experimental | 0.1297, supported (`T49.pooled`) |
| log ratio | 0.1807, experimental | 0.2361, supported (`T50.pooled`) |

At (0,1) both read supported before and after. The new label is right: a solved bounded fit is the Newton fit that the rows measured. No evidence is voided. `one_step` fits read experimental at every coding, also when solved.

**Fix.** Say this in section 2 and in the PR's list of changes. Test the label at two codings.

### 8. Minor: no planned test can tell the planned metric from another one

Every metric built from the design is free of the coding and ends at the same point. So the *Coding* and *Endpoint* tests pass if `G` replaces `A`, if `q(1-q)` is dropped, if `T` is built from the scoring covariate of
a dose `msm=`, or if `A` replaces `G` in `sample_size` (what the prototype does).

**Fix.** Compare the first steps, the bounded length and both ratios with a hand-written reference, and add those four mutations.

### 9. Minor: the end of the walk is not fully specified

- D1 adds `√(sᵀA⁺s) ≤ tol`. The plan does not say what `converged` is when the raw test holds and the new one does not (step floor or cap). `rule_ratio` "the relative score over `tol`" must use the same test, or a ratio at most 1 can stand beside `converged=False`.
- The extra test guards D1 only. The bounded walk and the hazard walk can still end early on a nearly collinear coding. Say so, or extend it.
- The rank rule for `C` is not given. The prototype uses a relative 1e-10 and an absolute 1e-14. State it, and compute it in the whitened basis.

The added test itself is reachable: *own*, 2,000 rows, codings up to (700,710), `tol` down to 1e-13, all converged in at most 49 steps.

### 10. Minor: `step_size=` changes its meaning too, and `δ` is not a plain change of the logit

`step_size` is a length in the same metric, but only `step_bound` is declared. Both lengths carry `√(q(1-q))`: at a risk of 0.1%, `δ = 0.05` allows a root mean square logit change of about 1.6. A fixed step remains far off
for a continuous outcome with wide `q_bounds`: *own*, `step_search=False, iterate="best"`, repaired 1.757630 at every coding against 0.937133 (SE 0.065), with a warning. Shipped is as bad (1.696530 at (0,1)).

**Fix.** Declare both, with the `q(1-q)` factor in the text. Add `step_size` in `settings.md:107` and the docstrings of `step_size` and `step_bound` ("in ``epsilon`` units" at `iterative.py:654`, `_score.py:315`, `targeting.py:380`, `one_step.py:86`) to the docs list.

### 11. Minor: "all converge" does not read the log-ratio alternation

`probe.job` reads `Fluctuation.converged`, not `projection.converged`. Under a declared rule the walk stops at a whole step, so `β` can cycle. *Own*, `age` law, 300 rows, pooled, 40 seeds of which 33 fitted: `sample_size` left 1 unsettled shipped (shift 3e-3) and 1
repaired (2e-3, at both codings), with no warning. This exists today and does not depend on the coding.

**Fix.** State it in 2a, and record `projection.converged` in the evidence. Warn when `projection.failure` is set, or open a row for it.

### 12. Minor: two planned tolerances will fail

Equal `n_iter` failed in my default-rule fits near the clip and on the rare outcome (the `one_step` rows of both scales read "n_iter equal False"), though the estimates agreed. The gap to Newton under `one_step` was up to 5.6e-8 SE on plain laws and 4.4e-6 SE near the clip, against a test at 1e-7.

**Fix.** Allow one step of difference per solve under the default rule. Test the end point at 1e-6 SE on a law away from the clip.

### 13. Minor: the docs list misses the evidence page

`evidence.md:524-530` describes the exact tests of `iterate=`, `stopping=` and `step_bound=` against a raw walk, for every longitudinal node. `point-treatment-tmle.md:1005-1031` says a working-model column is a contrast without a small bound, which the joint rule changes inside a block. Name both.

### 14. Nit: "last digits"

D4 moved fold-targeted log-ratio fits by up to 2.6e-4 SE (`stall.py`). Say that in the PR body.

## The two open questions

1. **Should `δ` change its meaning?** Yes. A raw length has no meaning a user can set, and the shipped one gives 0.012, 0.320 and 0.367 for one fit. The information metric is a sound choice; `G` did as well in the plan's own table, so the choice is not critical. Finding 10 lists what to declare.
2. **Should an unconverged fit withhold its interval?** Not here. The unsolved point fits I ran already read experimental and warn. A separate row should decide it for every estimator.

## Remediation (rev 2)

All 14 findings adopted, none rejected.

| finding | answer | where |
| --- | --- | --- |
| 1 | bound stated per block, with the fold bound and the exception | 2, 4 |
| 2, 3 | the estimators set the flag, not the shared builders; both dose constructors named; `DRTMLE` clears it | 2a.2, 3.1, 4 |
| 4 | the hazard `G` defined on person-time at the initial hazards | 2, 4 |
| 5 | `prototype.py` now uses `G`; `after.py` rerun (54 settings, spread at most 5.1e-12); residuals in `rare_rule.py`; thresholds `√G_jj / n_u` | 2, 3.5 |
| 6 | row corrected, `ctmle_coding.py` added | 1, 2a.2, 4, 7 |
| 7 | label move stated and tested | 2, 4, 7 |
| 8 | reference and mutations for the metric | 4 |
| 9 | `converged`, `rule_ratio` and the rank rule specified; the extra test covers the bounded walk; the hazard walk keeps the raw test | 2, 3.5 |
| 10 | both lengths declared | 2, 7 |
| 11 | warning added; `probe.py` reads the alternation | 2, 3.7 |
| 12 | tolerances changed | 4 |
| 13, 14 | adopted | 7 |
