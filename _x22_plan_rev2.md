# X22 and X33 plan: targeting and fitting options

Revision 2 (2026-10-07). Revision 1 is saved as `_x22_plan_rev1.md`. This revision adopts the 21
findings of `X22-plan-review.md` and the orchestrator decisions of 2026-10-07; section 9 records
each disposition. The orchestrator accepted the split (rev 1 Q1), the non-inferential trimmed fit
(rev 1 Q2) and options (a)-(c) on every engine (rev 1 Q12).

- **Part I, row X22**: (a) best iterate, (b) stopping rule, (c) step bound, (f) per-arm outcome fit,
  (g) C-TMLE patience, (h) treatment-mechanism covariates. No registered study.
- **Part II, row X33** (new ID, reserved in TRACKER): (d) ratio trim, (e) Markov order, (i) node
  bounds, (j) pooled hazards, and the registered study `survival-node-bounds`. X33 starts on the
  main that contains X22.

Baseline read: `cleverly-tmle-beta-x22` at `d7727727`, the X13 branch at `60a978bd` (carries X12),
and the plan files X4, X12, X13, X14, X16, X19, X25, X30. X22 starts after X32 merges. Every
file:line is a reading aid. Each part's step A1 re-reads every site after its merge.

---

## 0. Shared sources and corrections

| source | where | what it fixes |
| --- | --- | --- |
| `tmle3` 0.2.0 at `ed72f8a` | printed from `cleverly-tmle3-reference:ed72f8a` | `tmle3_Update` defaults (`maxit=100, constrain_step=FALSE, delta_epsilon=1e-4, convergence_type=c("scaled_var","sample_size"), optim_delta_epsilon=TRUE, use_best=FALSE`). `check_convergence`: `scaled_var` = `sqrt(var(IC)/n)/min(log n,10)`, `sample_size` = `1/n`, `n = length(unique(id))`, `all(abs(ED) <= thr)`. `update`: `update_best` after each non-converged step and once after the loop, then `set_best`; the initial fit is never a candidate. `update_best`: strict `<` on `sqrt(sum(ED^2))`, so the first of ties. `fit_submodel` with `constrain_step`: one column only (else the `one_dimensional=TRUE` collapse `H %*% ED/norm(ED)`), `optim(Brent, [0, delta])` on the **unweighted** `mean(loss)`, or `delta` itself. `bound(initial, 0.005)` at every step. `run_tmle3.R:26-33` pairs `constrain_step` with `sample_size` |
| `lmtp` 1.5.4 | `_x12_lmtp_src/` | `utils.R:41-42` `pmin(x, quantile(x, trim))`; `density_ratios.R:21` once on the recombined n x tau per-node matrix; `:55-61` entry `(i, t)` = `pred*obs*at_risk*followed/(1-pmin(pred,.999))`, zeroed by **node t alone** (`followed` on `A_t`, `obs = C_t`, `at_risk(t)`); `eif.R:8-15` row cumprod. `Vars.R:38-52, 86-108` `history()` with `l <- t - k - 1`; `density_ratios.R:38` the mechanism reads `history("A", t), A_t, C_t`; `tmle.R:34-41` the outcome regression reads `history("L", t+1)` on **all at-risk rows** |
| `survtmle` 1.1.1 | `_x13_survtmle/survtmle/` | `survtmle.R:82-88` `bounds` per `t` and cause on the iterated means or the hazards; `makeDataList.R:50-75` defaults 0 and 1; `iterated_mean_estimate.R:70-81` each iterated mean is fitted on every at-risk row of both arms with `trt` as a term, `:127-147` bounded GLM by `optim(BFGS, reltol=1e-7)` on `Ytilde=(N-l)/(u-l)`, `:214` no SuperLearner with bounds; `censoring_estimate.R:75-76, 113-124` drops event rows before `t0` and censored-at-`t0` rows, predicts at `t-1`, sets `g_dC = 1` at `t = 1` |
| `ctmle` 0.1.2 | `_x16_ctmle_src/` | `functions_discrete.R:600-650` scores one clever covariate's batch of terms per `while` pass; the counter rises on `score[j] > pointer`, resets on `<=`, sets `DONE` at `count >= patience`, and the batch loop still finishes; `best_k = max(which(score == min))` |
| `drtmle` 1.1.2 at `538a3a2` | printed `drtmle:::estimateQ` | `stratify=TRUE`: per arm, fit on `trainA == a & include` with design `W`, predict on every validation row |
| Benkeser, Carone and Gilbert (2018) | `_x13_benkeser2018.txt:190, 262` | Section 3: the bounded model has the same efficiency bound; Section 5: asymptotic equivalence of the bounded estimator |
| Hoffman et al. (2024) | `_x12_hoffman2024_arxiv.txt:895-899` | trimming "may have potential for biases"; no interval result |

Roadmap corrections (made by the X22 PR in its roadmap edit, step I-F):

1. Part (b) "the shipped variance-scaled rule" is wrong. The shipped rule is
   `max_j |P_n S_j| / mean(|w h_j|) <= tol` (`_score.py:71-86`, `iterative.py:578-584`).
2. Part (d) "trim the cumulative density ratio" is wrong. `lmtp` trims the per-node ratio matrix at
   one pooled quantile, zeros included, and then forms the product.

---

# PART I. X22: targeting options, per-arm outcome fit, patience, treatment covariates

## I-1. Scope

### I-1.1 Options and parity

| part | API | source | comparator | parity |
| --- | --- | --- | --- | --- |
| (a) | `Targeting(iterate="last" \| "best")` | X22(a); X14 review F5 | `tmle3` `use_best` | exact on the solver fixture |
| (b) | `Targeting(stopping="relative" \| "scaled_var" \| "sample_size")` | X22(b) | `convergence_type` | exact for `sample_size`; exact for `scaled_var` on arm-mean columns (I-2.1) |
| (c) | `Targeting(step_bound=None \| float, step_search=True)` | X22(c) | `constrain_step`, `delta_epsilon`, `optim_delta_epsilon`, one-dimensional collapse | exact to the Brent tolerance at unit weights |
| (f) | `ModelSpec(outcome_by_arm=False)` | X22(f) | `drtmle(stratify=TRUE)` | fixture 1e-6 |
| (g) | `CTMLE(patience=None \| p)`, `CollaborativeTMLEMethod(patience=)` | X22(g); X16 table | `ctmleDiscrete(preOrder=TRUE, patience=)` | fixture on `best_k` and the CV prefix, trigger at a batch end (D7b) |
| (h) | `PointTreatment(treatment_adjustment=None \| [...])` | X16 Q2 | `ctmle` `Wg=` | fixture through the ordered path |

Engines for (a)-(c): `TMLE`, `CTMLE` and `DRTMLE` (every inner `solve_submodel`), and the `LTMLE`
and `SDR` per-node `solve_fluctuation` calls (`sequential.py:1353`, `msm.py:670`). The X14 hazard
walk takes (b), accepts (a) as a pinned no-op, and refuses (c) (R-c4). So **X22 changes
longitudinal code**: its docs, pins and replay include the longitudinal engines.

Out of scope: `tmle3` `fluctuation_type` (shipped `target_weights`), `cvtmle` (shipped CV-TMLE),
`ctmle` `stopFactor` (X16: not needed).

### I-1.2 Inference status

| part | status | statement |
| --- | --- | --- |
| (a) | unchanged | a numerical choice; the fit's convergence diagnostics judge the reported iterate |
| (b) | `influence_curve` (orchestrator decision 1) | the score check reads the declared rule (I-2.4), and the result prints the realised residual in SE units with its implied coverage bound. The bound depends on `n` (table below) |
| (c) | unchanged | with `stopping="relative"` a bounded walk may never reach `1e-10` (finding 12). That is allowed and documented, and the fit's convergence diagnostics report it as unconverged (orchestrator decision 3) |
| (f) | unchanged | a nuisance estimator choice |
| (g) | `working_mechanism_plugin` | a shorter path; X18 (j) still applies when the stopped path's one candidate equals the full treatment adjustment |
| (h) | `influence_curve`, with the I-2.6 condition stated | consistency holds when the outcome regression is consistent, or when the omitted covariates hold no confounder given `Wg` |

Coverage bound of a `scaled_var` stop. The rule leaves at most `c = 1/min(log n_u, 10)` SE of score
per column, and the estimate moves by the matching residual. A contrast adds its columns'
residuals: `|g . r| <= c * sum_j |g_j| se_j`. Two arm columns with disjoint support give
`sqrt(2) c` for their contrast. Columns that share support, for example MSM columns, have no a
priori bound relative to the contrast's SE; for them only the realised line of I-2.4 is a
statement.

| n_u | c | 95% interval, one column | two-arm contrast, `sqrt(2) c` |
| ---: | ---: | ---: | ---: |
| 50 | 0.256 | 0.9425 | 0.9349 |
| 100 | 0.217 | 0.9446 | 0.9391 |
| 500 | 0.161 | 0.9470 | 0.9441 |
| 1,000 | 0.145 | 0.9476 | 0.9452 |
| 22,026 and above | 0.100 | 0.9489 | 0.9477 |

The bound is `Phi(1.96 - b) - Phi(-1.96 - b)` at residual `b` SE. `sample_size` leaves
`r/se <= 1/(n_u se)`. That ratio tends to zero, so the rule is `o(n^{-1/2})`. It depends on the
outcome's units: for a rare binary outcome or a narrow `span` the residual can reach about one SE
at `n = 100`. The realised line reports it on every fit.

### I-1.3 Definition of done (X22)

- Each part: a default bit-identity check (I-3.1), a binding witness, mutation controls, its
  fixture, and pinned refusals.
- (b): `score_check` and `summary()` agree with the declared rule; the realised-residual line is
  pinned; the docs carry the I-1.2 table, contrasts included.
- (h): the pinned condition text of I-2.6.
- A/B replay (I-3.1.3) exits 0 on the declared study list; the exit codes are in the progress file.
- Docs, prose ledger, `nox -s docs`, ruff, mypy, fast suite. Roadmap: the X22 row and section
  leave, and X33 is added (I-F). Merge `origin/main`; MERGEABLE.

## I-2. Design

### I-2.0 Plumbing

New `Targeting` fields `iterate`, `stopping`, `step_bound`, `step_search`; `ModelSpec` field
`outcome_by_arm`; `CTMLE`/`CollaborativeTMLEMethod` field `patience`; `PointTreatment` field
`treatment_adjustment`. SHORTCUTS gains each field. `estimator_kwargs` passes the four targeting
fields to both engines. `TargetingSpec` gains them, and `TMLE._spec()` (`tmle.py:3533`) fills them.
`outcome_by_arm` joins `_LONGITUDINAL_POINT_ONLY`. Every default runs the unmodified old branch
(`if option is default: <old code>`), never an arithmetic identity. New `Fluctuation` fields ride
the existing pickle.

### I-2.1 (b) stopping rule

`StopRule` in `fluctuation/_score.py`. `"relative"` keeps the shipped expressions byte for byte.

| rule | per-column statistic | threshold | `n_u` |
| --- | --- | --- | --- |
| `relative` | `|P_n S_j| / mean(|w h_j|)` | `tol` | n/a |
| `sample_size` | `|P_n S_j| * span` | `1 / n_u` | clusters when declared, else rows |
| `scaled_var` | `|P_n S_j| * span` | `sd_j / (sqrt(n_u) min(log n_u, 10))` | as above |

`span` is the outcome scaler's width. `sd_j` is the sample SD (`n_u - 1`) of per-unit
contributions, summed within clusters. For a column that targets an arm mean (the arm and TSM
groups, whose submodel column maps to one arm), the contribution is the full curve
`w h (Y - Q*) span + Q*_a(W) span - P_n Q*_a span`, so `scaled_var` equals `tmle3` on the TSM
fixture (finding 20). Other groups use the score column `w h (Y - Q*) span`; that difference (D4)
is declared on the page.

The rule applies to the outer test of `solve_fluctuation`, the walk of `solve_one_step`, every
LTMLE and SDR per-node solve, and the X14 hazard walk's stop. Inner Newton keeps
`tol=min(tol, 1e-12)`, so on an unbounded iterative fit the rule usually changes only `converged`,
`failure`, `n_iter` and the warning. It moves the estimate when the shrink binds after step 1, under
(c), and under `algorithm="one_step"`. `tol` keeps its roles in the projection, mechanism and
reduction exits. The `ConvergenceWarning` under a new rule reads
`"targeting step did not meet the {rule} stopping rule after {k} iteration(s) (largest score over its threshold = {x:.3g}): ..."`;
the `relative` text is unchanged.

### I-2.2 (c) step bound

`step_bound=delta` with `algorithm="iterative"` and `fluctuation="logistic"`. Each outer iteration
takes the `tmle3` constrained step:

1. `s` = the current score vector on the fit submodel; stop when `||s||_2 == 0`.
2. `d = s/||s||_2`; the collapsed covariate is `H d`.
3. `step_search=True`: `t* = argmin_{t in [0, delta]}` of the weighted mean quasi-loss, by
   `minimize_scalar(method="bounded", bounds=(0, delta), options={"xatol": 1.4901161193847656e-08})`
   (R `optimize(tol = sqrt(.Machine$double.eps))`). At unit weights this is `tmle3`'s unweighted
   loss; with weights it is the weighted extension, stated on the page. `step_search=False`:
   `t* = delta`.
4. `epsilon += t* d`; carried fits move by `t* d`. The I-2.1 rule decides the stop.

With the default `stopping="relative"` the walk may plateau above `1e-10`, because `t*` resolves
only to about `1.5e-8`. That is allowed. The fit warns and reports `converged=False` and
`failure="max_iter_reached"`, and `score_check` fails (orchestrator decision 3). The docstring
names `stopping="sample_size"` and a larger `max_iter` as the `tmle3` pairing. I-A4 measures on the
fixture whether `relative` is reachable, and the docs state the result.

### I-2.3 (a) best iterate

`iterate="best"` records iterates `k >= 1` with their raw score vectors on the reported scale and
reports the minimiser of `||P_n S * span||_2`, first index on ties (`tmle3`). The loop still stops
by the rule. `Fluctuation` gains `best_iterate: int | None`; `converged` is judged at the reported
iterate; the trace is complete. Under `algorithm="one_step"` steps of equal norm are accepted
(`one_step.py:112` rejects only increases), so "best" could be an earlier tied iterate. On the
one-step path ties take the **last** iterate, which makes best equal last there; a test pins it on
a fixture with an equal-norm step (finding 17). Alternation loops apply (a) to each inner solve.

### I-2.4 Score check and summary under a declared rule (finding 1, decision 1)

- `Fluctuation` records `stopping`, and `score_check` reads it. Under `relative` nothing changes.
  Under `scaled_var` or `sample_size` each row's bar is the rule's own threshold at the reported
  fit. A fit that met its rule passes, and the generic "unsolved ... the theory does not license"
  text appears only when the rule was not met.
- Every estimand row carries `residual_se = |P_n IC_est| / se_est` (the row already computes the
  mean IC) and `coverage_bound = Phi(z - b) - Phi(-z - b)` at the fit's `alpha`.
- `summary()` prints one pinned line on every fit under a non-default rule:
  `"stopping rule {rule}: the largest score residual is {b:.3g} standard errors, on {name}. At that residual a {level:.0%} Wald interval keeps at least {bound:.4f} coverage."`
  When the rule was not met, the failure line names it:
  `"the targeting did not meet the {rule} stopping rule; {detail}"`.
- Tests: the line on a `scaled_var` one-step fit, on a contrast, and on an MSM fit; the verdict
  agrees with the rule in both directions.

### I-2.5 (f) per-arm outcome regression

In `fit_nuisances` (outcome section, `_nuisance.py:1265-1318`), fit one learner per arm on rows
`observed & recorded & (A == a)` with the treatment column dropped (`W`, plus `Z` under an
intermediate), in every fold. The observed prediction of row `i` comes from its own arm's model,
counterfactual `a` from arm `a`'s model on every row, and the companion likewise. Arm-coded
treatments only (R-f1). It composes with missing outcomes, missing treatment, intermediate, strata,
clusters, weights, arm MSMs, incremental, C-TMLE base fits, OAT and DRTMLE.

### I-2.6 (h) treatment-mechanism covariates

`PointTreatment(treatment_adjustment=...)`, a subset of `adjustment` (empty allowed). The treatment
mechanism (classifier, continuous density, screening, `_retained_covariates`) fits on it. The
outcome regression, missingness and treatment-observation mechanisms keep the full set. C-TMLE:
the candidate pool of greedy, ordered, discrete, lasso and learners is the subset, and X18 (j)
compares with it. OAT refuses (R-h2).

`Identification` gains a labelled list `model_restrictions` (new field, empty by default, printed
after the assumptions by `summary()` and `summary_lines()`). For `TMLE` and `DRTMLE` it holds,
pinned (finding 7, decision 4):

`"treatment-mechanism covariates: the treatment mechanism conditions on {Wg} only. The fit is consistent when the outcome regression is consistent, or when {W minus Wg} holds no confounder given {Wg}: either {A} does not depend on them given {Wg}, or the outcome regression does not depend on them given {A} and {Wg}. The second case covers instruments. The interval needs that condition and the usual product-rate condition."`

For a C-TMLE selector fit the text is only
`"collaborative candidate pool: the treatment-mechanism candidates use {Wg}."`, because selection
never assumes a correct mechanism.

### I-2.7 (g) patience

For every strategy that selects a path position by cross-validated risk (greedy, ordered, discrete,
lasso, learners). With `p` set, `_Selector.cross_validate` builds each fold's path lazily, scores
position `k` (loss plus the pooled-curve penalty), and runs the counter: `count += 1` when
`risk[k] > pointer`; else `pointer = risk[k]` and `count = 0`; stop at `count >= p`. The full path
is built to the last scored position, and `selected = argmin`, first of ties. `CTMLESelection`
gains `patience` and `stopped_at`. Declared differences: D7 (`ctmle` takes the last tied minimum)
and D7b (`ctmle` scores the rest of a covariate batch after the trigger; the fixture places the
trigger at a batch end and says so).

### I-2.8 Refusals (X22)

| id | trigger | message |
| --- | --- | --- |
| R-a1 | `iterate` invalid [ValueError] | `iterate must be 'last' or 'best'; got {v!r}` |
| R-b1 | `stopping` invalid [ValueError] | `stopping must be 'relative', 'scaled_var' or 'sample_size'; got {v!r}` |
| R-c1 | `step_bound` not positive finite [ValueError] | `step_bound must be a positive finite number; got {v!r}. step_bound=None takes the full Newton step` |
| R-c2 | `step_bound` with `algorithm="one_step"` [MethodConfigurationError] | `algorithm='one_step' already walks the universal least-favorable submodel in steps of step_size. step_bound= bounds the steps of algorithm='iterative'` |
| R-c3 | `step_search=False` without `step_bound` [MethodConfigurationError] | `step_search= chooses how a bounded step is taken, so it needs step_bound=` |
| R-c4 | `step_bound` with `survival_model="hazard"` [CapabilityError] | `survival_model='hazard' walks its own path in steps of step_size, so step_bound= does not apply. Use survival_model='iterated_mean' for a bounded Newton step` |
| R-abc1 | any non-default (a)-(c) with `fluctuation="linear"` [MethodConfigurationError] | `fluctuation='linear' solves the score equation in one closed-form step, so it has no iterate, stopping rule or step bound to choose. Remove iterate=, stopping= and step_bound=, or use fluctuation='logistic'` |
| R-f1 | `outcome_by_arm` with a continuous treatment [CapabilityError] | `outcome_by_arm=True fits one outcome regression per treatment arm, so it needs an arm-coded treatment. A continuous dose has no arms` |
| R-f2 | an arm with no training row in a fold [DataError] | `outcome_by_arm=True found no row with {treatment} = {arm!r} and an observed outcome in training fold {k}, so that arm's outcome regression has nothing to fit. Use fewer folds, or outcome_by_arm=False` |
| R-f3 | `outcome_by_arm` on `LTMLE` | the shipped `_LONGITUDINAL_POINT_ONLY` message |
| R-g1 | `patience` not a positive int [ValueError] | `patience must be a positive integer; got {p!r}` |
| R-g2 | `patience` with `oat` or `derivative` [ValueError] | `patience= stops the cross-validated scoring of a candidate path, and strategy={s!r} scores no path. It applies to 'greedy', 'ordered', 'discrete', 'lasso' and 'learners'` |
| R-h1 | names outside `adjustment` [DataError] | `treatment_adjustment names {cols} outside adjustment=. The treatment mechanism conditions on a subset of the adjustment set` |
| R-h2 | with `strategy="oat"` [CapabilityError] | `strategy='oat' fits the treatment mechanism on the outcome predictions, so treatment_adjustment= has no covariates to restrict. Use another strategy, or omit treatment_adjustment=` |

Each has a `pytest.raises(match=re.escape(...))` test and a `scope-and-refusals.md` row.

## I-3. Evidence (X22)

### I-3.1 Default bit-identity (finding 14)

1. Before any change (I-A3), `_x22_baseline_pins.py` (plans folder) fits a default matrix: TMLE
   groups (arm, ATT, MSM logit, IPSI, shift, CDE, missing outcome, strata, clusters, continuous
   outcome), one-step, DRTMLE (both orders), CTMLE (all strategies), LTMLE (static, dynamic, F1
   policy, X12 MTP, X19 tilt, survival, competing risks, MSM, cross-fitted), X14 hazard, SDR. It
   writes `float.hex` of estimates, ICs, epsilons, traces and CV risks. The progress file records
   the merge-base SHA and the JSON's sha256. After each commit group the script must match bit for
   bit. **This local record is the bit-identity proof.**
2. Committed `tests/unit/test_option_defaults.py`: literal pins at `rtol=1e-12` **only** for
   deterministic nuisances (closed-form GLM by IRLS, saturated means, known mechanisms), which are
   stable across platforms. A separate test, named a SHORTCUTS plumbing check, asserts
   `fit(option=default) == fit()`.
3. A/B replay (finding 2). Extend `tests/canonical/replay_committed.py`: `replay` gains `--rtol`
   (relative) and `--write <dir>`, and a new `compare <dir_a> <dir_b> --rtol 0` command compares
   two written row frames. Procedure: `git worktree add` at the merge base, run `replay --write A`
   there and `replay --write B` on the branch (same seeds, 5 replicates per study), then
   `compare A B --rtol 0`. Also run `replay --rtol 1.7e-15` against the committed rows. Study list
   (one per engine the options reach): `canonical-tmle`, `canonical-multi-arm-tmle`,
   `canonical-drtmle`, `canonical-ctmle-selector`, `canonical-ctmle-oat`, `canonical-cvtmle`,
   `mar-tmle`, `point-msm`, `shift-policies`, `incremental-interventions`, `canonical-ltmle`,
   `canonical-ltmle-survival`, `canonical-ltmle-crossfit`, `point-treatment-survival`,
   `longitudinal-mtp`, `stochastic-categorical-ltmle`, and the X16 selector, X30, X4 SDR, X14
   hazard, X19 and X32 studies by their slugs at A1. The exit codes go in the progress file.

### I-3.2 Exact tests, witnesses, mutation controls

| part | exact test | witness (above a named absolute floor) | mutation controls |
| --- | --- | --- | --- |
| (a) | fixed two-column `(Y, Q0, H)` with an oscillating fixed-step walk: the reported iterate equals a replay of `k*` steps, and `best_iterate == k*` | `k* != last`; estimates differ | report `k*+1`; rank by the relative statistic; include iterate 0 |
| (a) one-step | best equals last, including an equal-norm step | n/a | first-of-ties on the one-step path |
| (b) | thresholds by hand on a clustered continuous fixture (`n_u`, `span`, `sd_j`, the arm-mean full curve); the one-step stop index under `sample_size` | the `sample_size` one-step estimate differs from `relative` | rows for `n_u`; drop `span`; `log n` without the cap at `n_u = 30,000`; score column instead of the full curve on an arm column |
| (b) report | the I-2.4 line and verdict on a `scaled_var` fit, a contrast and an MSM | the line's `b` equals `|mean IC|/se` by hand | verdict read at the `relative` bar |
| (c) | per-step `t*` against a SciPy reference written from `fit_submodel`; fixed step `t* = delta` | first bounded step below the Newton step; an unconverged fit at `max_iter` moves the estimate | un-normalised `H s`; `bounds=(-delta, delta)`; Newton direction |
| (f) | per-arm predictions equal hand-fit per-arm `LogisticRegression` (1e-12) | `A x W` interaction law: per-arm differs from pooled by > 1e-3 | swap the arm models; mask without `A == a` |
| (g) | stub risk sequence: stop index and `stopped_at` equal the transcribed counter; the lazy path equals the eager path at every position when `p` exceeds the path | a law whose global minimum lies past the stop changes `selected` | `>=` for `>`; no reset on ties |
| (h) | a spy learner sees exactly `Wg`; restriction texts pinned; the C-TMLE pool and X18 (j) read `Wg` | exact law with `A` on `W1` only: saturated `Wg={W1}` returns the truth | fit `g` on the full set |

### I-3.3 Fixtures

`tests/canonical/option_fixtures/` (no row ID in the name): R scripts run in the existing pinned
images, LF JSON, and a README with image digests and commands. I-A4 probes each tolerance and
records it before the tests are written.

| fixture | comparator | `cleverly` side | tolerance |
| --- | --- | --- | --- |
| `tmle3_updater.json` | `tmle_TSM_all()`, n = 300, `Lrnr_glm`, `cvtmle=FALSE`; updaters `sample_size`, `scaled_var`, and `constrain_step=TRUE, one_dimensional=TRUE, delta_epsilon=0.01, maxit=200` with `optim_delta_epsilon` TRUE and FALSE, each with `use_best` TRUE and FALSE. It exports `Y`, the bounded `Q0`, per-arm `H`, per-step epsilons and EDs, and final estimates, and asserts that `bound(., 0.005)` never binds | `solve_fluctuation` on the exported arrays at the default `alpha=0.9995`, whose shrink is the identity on `[0.005, 0.995]` (finding 15) | step counts equal; epsilons and estimates 1e-6 |
| `drtmle_stratify.json` | `drtmle(glm_Q="W1 + W2", stratify=TRUE, guard=NULL, cvFolds=1)` and `stratify=FALSE`, n = 400 | `DRTMLE(guard=(), outcome_by_arm=True)`, IRLS GLMs, in sample | `Qn` 1e-8; estimate 1e-6 |
| `ctmle_patience.json` | `ctmleDiscrete(preOrder=TRUE, order=, patience=2, folds=)` and `patience=FALSE`; trigger at a batch end | `CTMLE(strategy="ordered", ordering=, patience=2)` with X16's split hand-off | `best_k` equal; CV prefix at X16's fixture tolerance |
| `ctmle_wg.json` | `ctmleDiscrete(W=W, Wg=W[, c(1, 3)], preOrder=TRUE, order=)` | `treatment_adjustment=["W1","W3"]` | X16's ordered tolerance |

## I-4. Checklist (X22)

- [ ] I-A1 After X32 merges: `git merge origin/main`; confirm X12 to X32 on main; re-read every site.
- [ ] I-A2 Worktree venv; assert `cleverly.__file__`; baseline fast suite.
- [ ] I-A3 Baseline pins (I-3.1.1); record the SHA and the JSON hash.
- [ ] I-A4 Generate the fixtures; probe tolerances; measure whether `relative` is reachable under (c).
- [ ] I-B1 Fields, SHORTCUTS, kwargs, `TargetingSpec`, the refusals of I-2.8. Pins unchanged.
- [ ] I-B2 (b) rules in every solver; the `Identification.model_restrictions` field, empty by default.
- [ ] I-B3 (b) score check and summary line (I-2.4).
- [ ] I-B4 (c) step bound; tmle3 fixture tests.
- [ ] I-B5 (a) best iterate; serialization round trip.
- [ ] I-B6 (f) per-arm outcome; drtmle fixture.
- [ ] I-B7 (h) treatment adjustment; restriction texts; ctmle Wg fixture.
- [ ] I-B8 (g) patience; ctmle patience fixture.
- [ ] I-B9 Pins and A/B replay after each of B2 to B8; the `replay_committed` extension with its own
      tests.
- [ ] I-D Docs: `point-treatment-tmle.md` estimator options (rows for (a), (b) with the I-1.2 table,
      (c), (f), (h)); `longitudinal-tmle.md` finite-sample choices ((a)-(c) on per-node solves, and
      the hazard walk's rules); `collaborative-tmle.md` (patience, `Wg`, D7, D7b);
      `scope-and-refusals.md`; `architecture-invariants.md` (option defaults keep the old branch;
      `score_check` reads the declared rule); `evidence.md` and `technical-reference/index.md`
      fixture rows; API docstrings; prose ledger; `nox -s docs`.
- [ ] I-E ruff, mypy, fast suite (not beside a study run).
- [ ] I-F Roadmap: delete the X22 row and section; add X33 (row and section) with (d), (e), (i),
      (j), the two corrections of section 0 and Part II's acceptance; grep `X22` and `#x22-` in
      `docs/`, `src/`, `tests/` and repoint the X4, X12, X13, X14, X16 and X19 sentences to X33 or
      to the shipped text.
- [ ] I-G Merge `origin/main`; MERGEABLE; PR body with the replay exit codes, fixture tolerances,
      D4, D7 and D7b.

---

# PART II. X33: longitudinal fitting options and `survival-node-bounds`

## II-1. Scope

| part | API | source | comparator | parity |
| --- | --- | --- | --- | --- |
| (d) | `Targeting(ratio_trim=None \| q)` on `LTMLE`, `SDR` | X22(d); X12 6.10; X4 F10 | `lmtp_control(.trim=)` | exact trim; the zero pattern checked through lmtp; end-to-end at a probed tolerance |
| (e) | `LongitudinalTreatment(markov_order=None \| k)` | X22(e); X12; X4; X19 | `lmtp` `k` | column sets only (lmtp fits all at-risk rows; LTMLE fits followers) |
| (i) | `Targeting(node_bounds=None \| mapping)` on iterated means and X14 hazards | X13 D4; X14 checklist 9 | `survtmle(bounds=)` | the study's pairing cells |
| (j) | `ModelSpec(hazard_pooling="node" \| "pooled")` | X14 Q8 | `survtmle` `glm.ctime`/`glm.ftime` in `t` | fixture and the study's pairing cells |

Status: (d) takes `trimmed_ratio_plugin` when the realised trimmed share is > 0 (rev 1 Q2,
accepted); (e) is unchanged under a declared statistical-model restriction (II-2.2); (i) is
unchanged under declared bounds; (j) is unchanged.

Definition of done (X33): per-part exact tests, witnesses, mutation controls and fixtures; the
`trimmed_ratio_plugin` record (all six fields) and the (e) restriction text pinned; the study
declared, run once and published, with red cells routed; A/B replay on the X33 study list
(II-3.1); docs, prose, `nox -s docs`, ruff, mypy, fast suite; roadmap: X33 leaves and F30 is added;
MERGEABLE.

## II-2. Design

### II-2.0 Plumbing

`Targeting` fields `ratio_trim` and `node_bounds`; `ModelSpec` field `hazard_pooling`;
`LongitudinalTreatment` field `markov_order`. New ordered list `_POINT_LONGITUDINAL_ONLY` with
`"point-treatment TMLE cannot apply longitudinal option(s): {names}. Remove them or use a LongitudinalTreatment design."`
(R-d2 is more specific). The bounded fluctuation honours X22's `stopping`, `iterate` and
`step_bound`.

### II-2.1 (d) ratio trim

1. Per-node entry `r_t(i)` = `num_t * I(C_t = 1) / (g_t c_t)` at the observed arm, from the unbounded
   mechanism. It is zero by **node t alone**: not at risk at t, censored at t, or `A_t` off the plan
   at t (lmtp `followed`). A unit that deviated at `s < t` and follows at `t` has a positive entry
   (finding 10.2). The entry includes censoring, so a new builder sits beside X12's `node_ratio`.
2. `Q_q = numpy.quantile(R.ravel(), q, method="linear")` over all n x T entries (R type 7), and
   `R_trim = minimum(R, Q_q)`.
3. Cumulative trimmed ratio `R~_t = prod_{s<=t} R_trim[:, s]`. Composition with `g_bounds`
   (finding 10.1, amended): the shipped clever covariate is `num_cum / bound(g_cum, lower, upper)`.
   With a trim, the implied cumulative mechanism is `g~_cum = num_cum / R~_t` where `R~_t > 0`, and
   the clever covariate is `num_cum / bound(g~_cum, lower, upper)`. Where no trim binds,
   `g~_cum = g_cum`, so the value is the shipped one for **every** `(lower, upper)`. The reviewer's
   `min(R~, shipped)` misses that when `upper < 1` binds (section 9, finding 10). Rows with
   `R~_t = 0` take 0. At an MTP plan, which `g_bounds` does not bound (X12 invariant 2.10), the
   clever covariate is `R~_t`.
4. Records: `RegimenFit.ratio_trim`, `trim_threshold`, `trimmed_share` (moved over positive
   entries), and `share_trimmed` per node in the support rows.
5. Status `trimmed_ratio_plugin`, placed by precedence after re-reading the statuses that X15 to
   X32 add (II-A1). All six `StatusRecord` fields are pinned:
   - `reason`: `"A longitudinal fit that trims its per-node density ratios at a declared quantile (ratio_trim=) reports no confidence interval, no p-value and no standard error. The trim binds on a fixed share of the ratios at every sample size, so the remainder keeps a term of the size of the outcome-regression error, and no result read here gives an interval for the trimmed fit. The point estimate stands. The plug-in standard error of the efficient influence curve at the trimmed ratios remains as a diagnostic under plugin_std_error and plugin_interval; it is the standard error lmtp reports. F30 in docs/roadmap.md reopens this when a paper supplies that result. ratio_trim=None fits the untrimmed estimator, whose interval the shipped evidence covers."`
   - `assessment_note`: `"the reported curve is a trimmed-ratio diagnostic: no confidence interval or p-value is available for a fit that trims its ratios, and F30 in the roadmap is the condition that reopens it"`
   - `summary_label`: `"trimmed-ratio se"`
   - `bootstrap_note`: `"a diagnostic; the bootstrap repeats the trim on each resample, and no result validates its coverage for a trimmed fit"`
   - `diagnostic_noun`: `"trimmed-ratio plug-in diagnostic"`
   - `reopened_by`: `"F30"`

### II-2.2 (e) Markov order (findings 8 and 9; decision 5)

What it is: a **statistical-model restriction** on the observed law, not an identification
assumption. The estimand stays `E[Y^d]`; identification still needs consistency, sequential
exchangeability and positivity given the full history. When the restriction is false, the nuisance
fits converge to window projections, and the estimator is generally inconsistent. The exception is
a restriction that holds for one nuisance family. A trial that assigns treatment from the window
keeps correct mechanisms, so the fit stays consistent through them; the converse holds for the
outcome regressions. The interval needs both families right. When the restriction holds, the
shipped EIF is a valid IC, though not necessarily the restricted model's efficient one.

Pinned text in `Identification.model_restrictions` (X22's field):
`"statistical-model restriction, Markov order {k}: at every node the outcome regression and the treatment and censoring mechanisms depend on the history only through W and the last {k+1} nodes. It restricts the observed-data model and does not change the estimand. The fit is consistent when the restriction holds for the outcome regressions or for the mechanisms. The interval needs it for both."`

Window at every design call site (`k` given, indices below 1 dropped):

| call site | shipped design | window |
| --- | --- | --- |
| treatment and censoring mechanism, at observed arms (fit) and at regimen assignments (`history_design(time, treatment=plan.values, include_current=...)`, `sequential.py:854-937, 996`) | `W, L_1..L_t, A_1..A_{t-1}` (+ `A_t`) | `W, A_{t-k-1}, L_{t-k}, ..., A_{t-1}, L_t` (+ `A_t`) |
| outcome regression, static nodes | `W, L_1..L_t` | `W, L_{t-k}..L_t`; static nodes' treatment blocks are omitted, because they are constant among followers (no singular IRLS design) |
| outcome regression, rule nodes | `W, L_1..L_t` (`A_s` is a function of the full history) | adds the `A_s` blocks of rule nodes `s` in `[t-k, t]`, because the window's `L` does not determine them |
| outcome regression, policy nodes (F1), MTP dose columns (X12), X19 tilt, `arm=` prediction designs (`sequential.py:1223-1275`) | the shipped plan blocks | the same plan blocks restricted to window nodes |
| SDR (X4) | the same designs | the same windows |
| X14 hazard, and any design with no `time_varying` and one baseline treatment | n/a | refused (R-e3): nothing to restrict |

The intervention frames (`history_frame`, `policy_frame`) keep the full history. Comparator parity
covers column sets only.

### II-2.3 (i) node bounds

`Targeting(node_bounds=...)`: `Mapping[grid time, (l, u)]`, or one such mapping per cause. Unnamed
nodes take `(0, 1)`. Bounds are on the reported outcome scale and are mapped through the scaler. At
node t of an iterated-mean fit:

1. `Ytilde = (Y_t - l_t)/(u_t - l_t)`. Every bounded node regression uses `pseudo_learner` on
   `Ytilde`; its prediction is clipped to `[0, 1]` and mapped to `l_t + (u_t - l_t) p`.
2. Fluctuation on `logit((Q - l)/(u - l)) + eps H` with outcome `Ytilde`. The score is
   `(u - l) P_n H (Y - Q*)`. **A root exists only when, for each column, the H-weighted mean of
   `Ytilde` over the node's followers lies in `(0, 1)`**, that is, when the weighted mean outcome
   lies inside `(l_t, u_t)` (finding 4). Without a root the quasi-likelihood has no maximiser. The
   solver checks the condition first. On failure it does not run Newton: it records
   `failure="bound_excludes_data"`, warns, and reports the fit unconverged with the pinned text
   `"the declared node bound at {t!r} excludes the data: the weighted mean outcome of the {arm} followers at that node, {m:.4g}, lies outside ({l:g}, {u:g}), so no fluctuation inside the bound solves the score equation. Widen node_bounds at {t!r}."`
3. Under X14's `survival_model="hazard"` the same map applies to each cause's hazard.

A natural-extension verdict row records the non-survival use (base: the Gruber and van der Laan
(2010) bounded fluctuation; step: per-node application; verdict: qualifies). The result summary
prints the bounds.

### II-2.4 (j) pooled hazards

One regression over every at-risk `(unit, node)` row with one numeric column that holds the node's
grid time, for censoring and, under X14, each cause's hazard. Folds hold whole units. A linear time
column is invariant to a constant offset, because the intercept absorbs it. So survtmle's `t - 1`
prediction convention matters only through the row set. II-3.3 matches the rows first with
per-node indicators, then with linear `t` (finding 6b). Scope: designs with one width at every node
(one baseline treatment, no `time_varying`); R-j1 refuses others.

### II-2.5 Refusals (X33)

| id | trigger | message |
| --- | --- | --- |
| R-d1 | `ratio_trim` outside (0, 1) [ValueError] | `ratio_trim must be a quantile strictly between 0 and 1; got {q!r}. ratio_trim=None trims nothing` |
| R-d2 | `ratio_trim` on point TMLE [CapabilityError] | `ratio_trim= trims the per-node density ratios of a longitudinal fit, as lmtp's .trim does. A point-treatment fit bounds its mechanism with g_bounds=. Declare the point treatment as a one-node LongitudinalTreatment to trim its ratio` |
| R-e1 | `markov_order` not a non-negative int [ValueError] | `markov_order must be a non-negative integer; got {k!r}` |
| R-e2 | `markov_order >= T - 1` [DataError] | `markov_order={k} keeps every earlier node of this {T}-node design, so it restricts nothing. Omit markov_order= to use the full history` |
| R-e3 | no `time_varying` and one baseline treatment, or `survival_model="hazard"` [CapabilityError] | `markov_order= restricts the time-varying history, and this design has none: one baseline treatment and no time-varying covariate. Omit markov_order=` |
| R-i1 | off-grid key / unknown cause / `l >= u` / outside the range [ValueError] | `node_bounds names grid time {t!r}, which is not a node of this fit; its grid is {grid}` / `node_bounds names cause {c!r}; this fit declared {causes}` / `node_bounds at {t!r} needs lower < upper; got ({l!r}, {u!r})` / `node_bounds at {t!r} lies outside the outcome range [{a:g}, {b:g}]` |
| R-j1 | `hazard_pooling="pooled"` with differing node designs [CapabilityError] | `hazard_pooling='pooled' fits one regression over every node, so every node needs the same design. This design has {reason}, so its node designs differ. Use hazard_pooling='node'` |
| (point) | `node_bounds` or `hazard_pooling` on point TMLE | the `_POINT_LONGITUDINAL_ONLY` message |

## II-3. Evidence (X33)

### II-3.1 Bit-identity and A/B replay

New hex pins on the post-X22 main (II-A3), with the I-3.1 procedure. A/B replay list:
`canonical-ltmle`, `canonical-ltmle-survival`, `canonical-ltmle-competing`,
`canonical-ltmle-crossfit`, `canonical-ltmle-survival-crossfit`, `longitudinal-mtp`,
`policy-point-mtp`, `stochastic-categorical-ltmle`, `point-treatment-survival`,
`point-treatment-survival-crossfit`, `longitudinal-msm`, `cross-fitted-longitudinal-msm`, and the
X4 SDR, X14 hazard, X19 and X32 studies; 5 replicates each; exit codes in the progress file.

### II-3.2 Exact tests, witnesses, mutation controls

| part | exact test | witness | mutation controls |
| --- | --- | --- | --- |
| (d) | trim vs `lmtp:::trim` on a fixed matrix with zeros and ties (1e-15); the entry zero pattern by node-t following; the composition `num/bound(g~_cum)` by hand, including `upper < 1`; the status and the six record fields pinned | a trimmed share > 0 moves the estimate and flips the status; share 0 keeps `influence_curve` | trim the cumulative ratio; drop zeros from the quantile; trim per fold; drop censoring; zero by "followed through t" |
| (e) | column sets vs `LmtpVars$history` (tau = 4, k in {0, 1, 2}); the window at each call site of II-2.2; frames keep the full history; restriction text pinned | Markov-order-1 exact law: saturated `k=1` returns the truth and `k=0` differs. One-family law: treatment assigned from the window, with a `k=0` outcome window, still returns the truth through the mechanisms | window off by one; rule-node blocks dropped; static blocks kept on an IRLS learner |
| (i) | `Q*` in `[l_t, u_t]`; the score solves `P_n H (Y - Q*) = 0`; an exact law with bounds holding the truth returns the truth; the root check and failure text pinned on a fixture without a root | the unbounded fit leaves `[l_t, u_t]` on the fixture and the estimates differ | invert the map; apply node t's bounds at t - 1; skip the root check |
| (j) | the stacked rows equal the at-risk rows; units stay within folds; predictions equal a hand-fit pooled GLM | pooled and per-node fits differ under a time trend | drop the time column; keep post-event rows |

### II-3.3 Fixtures

| fixture | comparator | `cleverly` side | tolerance |
| --- | --- | --- | --- |
| `lmtp_trim.json` | `lmtp:::trim` on a fixed matrix; `lmtp_tmle(..., k=Inf, control=lmtp_control(.trim=0.9))` with the supplied matrix routed through `check_supplied_density_ratios` (`lmtp_crossfit_adapter.R:27-60`), which compares the supplied zero pattern with `cf_density_ratios` (finding 10.3) | `LTMLE(ratio_trim=0.9)`, same mechanism, the most permissive `g_bounds` | trim 1e-15; estimate and plug-in SE probed in II-A4 |
| `lmtp_history.json` | `lmtp:::LmtpVars$new(...)$history(var, t)` | the II-2.2 windows | exact column sets |
| `survtmle_pooled.json` | `survtmle(method="mean", glm.trt="W1 + W2", glm.ftime="trt*(W1 + W2)", glm.ctime=...)`, n = 500: first with X13's per-node indicators `I(t==j)*(trt+W1+W2)`, then with `trt + W1 + W2 + t` | `hazard_pooling="node"` then `"pooled"`, IRLS GLMs; the outcome fitted on followers per arm, which `trt*(W1 + W2)` equals | rows equal first; then 1e-5, probed in II-A4 |

### II-3.4 Registered study `survival-node-bounds`

Only (i) changes numbers in a way that a repeated-sampling study must measure while it keeps
inference. (d) is non-inferential and covered by fixtures (`evidence.md:349-361` precedent). (j)
runs inside the pairing cells.

| item | declaration |
| --- | --- |
| law | point-treatment survival, binary `A`, binary `W1` and `W2`, K = 5 integer nodes. Event hazard `expit(-4.5 + 0.5 A + 0.6 W1 - 0.4 W2 + 0.1 t)`; censoring hazard `expit(-4.0 + 0.2 A + 0.3 W1 + 0.15 t)`; `g = expit(0.3 + 0.5 W1 - 0.4 W2)`. Every truth is exact by summation |
| valid bounds | mean model: `u_t = 1.5 x max over (a, W, horizon in {3, 5})` of the **at-risk** iterated mean at node t, and `l_t = 0` (finding 21). Hazard model: `u_t = 1.5 x max over (a, W)` of the true hazard at node t. The design test computes the expected rate at which the unbounded fit exceeds `u_t`; if it is below one half, both factors drop to 1.1, which still holds the truth |
| cells | **P1** pairing, iterated mean: `survtmle(method="mean", bounds=valid, glm.trt="W1 + W2", glm.ftime="trt*(W1 + W2)", glm.ctime="trt + W1 + W2 + t")` vs `LTMLE(node_bounds=valid, hazard_pooling="pooled")`, with the study-local quasi-binomial IRLS regressor as `pseudo_learner` and IRLS logistic mechanisms, in sample (finding 6). **P2** pairing, hazard: `survtmle(method="hazard", bounds=hazard-valid, glm.ftime="trt*(W1 + W2) + t")` vs X14 `survival_model="hazard", hazard_pooling="pooled", node_bounds=hazard-valid`. **K** the `interval_calibration` family (the sibling-study rule): gated positive cells `F(5 \| 1)` and `RD(5)` for the bounded mean fit and for the bounded hazard fit, each with its derived `shrunken_se_control` and `noise_control` and the exact-EIF efficiency band; `F(3 \| a)` and `F(5 \| 0)` reported. **N** necessity pair (replaces X1; finding 4): both arms use a misspecified intercept-only treatment mechanism and a saturated outcome learner (`trt*W1*W2`). The positive arm has valid bounds and must be unbiased through the outcome regression. The control sets `u_5` between the H-weighted follower mean of the true `m_5` and its maximum, so a root exists and the fit converges, while the bound excludes the truth in the high-risk cells. `necessity_verdicts` reads both arms and their displacement. **W** binding witness (finding 5): on the same draws, the unbounded fit (C3) exceeds `u_t` on some node-t follower in at least half the replicates, and the bounded and unbounded estimates differ by more than `1e-4` in at least half. **C3** the unbounded fit, reported (RMSE beside the bounded fit; Benkeser 2018 Section 5) |
| calibration rule | the shipped `Margins`: the 99% Clopper-Pearson coverage interval inside `calibration_coverage = (0.92, 0.98)`, the SE-ratio interval inside `calibration_se_ratio = (0.93, 1.07)`, the efficiency band, and controls that leave the band (`calibration_verdicts`). Not loosened (decision 2) |
| pairing margins | the shipped defaults (`registry.py:58-62`: paired difference 0.15 SD, RMSE non-inferiority 1.10, coverage -0.025, calibration 0.05), declared a priori. The smoke checks feasibility only. If the smoke shows a convention gap above a default, D10 records it, and the declaration routes that P-cell under `reporting` before the run. No margin moves (finding 13) |
| sizing (pre-run design test) | n from the exact law: the smallest n in {1000, 2000, 4000} with at least 40 expected events per arm by node 5. R is the smallest multiple of 200 at which the **family-wise** probability that every gated cell passes at nominal behaviour is at least 0.95. The test computes it as the product over gated cells of each cell's pass probability: calibration cells at coverage 0.95 and SE ratio 1 under the framework's own interval functions (simulated normal replicate sets), each control's power from its declared factor, N's power from the exact-law limit of the control fit in SE units, W's probability from the exact-law exceedance rate, and the P-cells at a zero convention gap. R is expected at about 3,000 to 4,000. Probe seeds use a stream label disjoint from the run's (finding 3) |
| failure rule | a dropped or failed replicate fails the run; a survtmle error fails the run; more than 1 per cent unconverged replicates in a cell fails the run (N's control converges by design, II-2.3) |
| policy | `publication_policy="reporting"`, declared with the red-cell route in the declaration commit. A red cell goes to the red-cell ledger, and an owner row enters the roadmap only for a red cell (F10 rule). A red P-cell under D10 is pre-routed. No re-run with a new budget or margin |
| budget | measured on a 20-replicate smoke and declared; report before the run if the full run exceeds 1.5 times the declaration |
| provenance | the runner R script and the survtmle image digest are gated; the Python modules (including the study-local regressor) are listed |

## II-4. Checklist (X33)

- [ ] II-A1 After X22 merges: `git merge origin/main`; re-read every site; re-check status precedence.
- [ ] II-A2 Venv; `cleverly.__file__`; baseline fast suite.
- [ ] II-A3 New hex pins on the post-X22 main; record the SHA and the hash.
- [ ] II-A4 Fixtures; probe the lmtp end-to-end and survtmle tolerances; match rows per node first.
- [ ] II-B1 Fields, `_POINT_LONGITUDINAL_ONLY`, the refusals of II-2.5.
- [ ] II-B2 (e) windows at every call site; restriction text; lmtp history fixture.
- [ ] II-B3 (d) entries, trim, composition, records, `trimmed_ratio_plugin` (six fields), status
      registry test; lmtp trim fixture.
- [ ] II-B4 (j) pooled regressions; survtmle pooled fixture.
- [ ] II-B5 (i) bounds, root check and failure text; verdict row.
- [ ] II-B6 Pins and A/B replay after each of B2 to B5.
- [ ] II-C Study: design test (truths, n, R, every power) -> smoke (disjoint seeds) -> declaration
      commit with the policy, the D10 status and the budget -> push `agent/beta-x33` -> run once,
      last, nothing in parallel -> post-run claims, red-cell ledger, fast suite.
- [ ] II-D Docs: `longitudinal-tmle.md` (trim rule and status, window table, node bounds with the
      root condition, pooling); `inference.md` status table; `scope-and-refusals.md`;
      `architecture-invariants.md` (frames keep the full history; the trim enters before `g_bounds`
      through the implied mechanism); `natural-extension-verdicts.md`; method-evidence page and
      validation-grid row; `evidence.md`; prose; `nox -s docs`.
- [ ] II-E ruff, mypy, fast suite.
- [ ] II-F Roadmap: delete the X33 row and section; add **F30** "inference after quantile ratio
      trimming" (boundary `trimmed_ratio_plugin`; missing result: an interval for a TMLE whose
      ratios are trimmed at a fixed quantile, or a trim level that tends to 1 with stated rates);
      grep `X33` and `#x33-`.
- [ ] II-G Merge `origin/main`; MERGEABLE; PR body with the replay exit codes, tolerances, policy
      and D10.

---

## 8. Risks and decisions (both parts)

| id | item | decision |
| --- | --- | --- |
| D-a | `scaled_var` and `sample_size` status | `influence_curve`; score check by the declared rule; realised residual line; per-n table (decision 1) |
| D-b | study calibration rule | the sibling `interval_calibration` rule; R sized for a family-wise pass probability of at least 0.95 (decision 2) |
| D-c | `step_bound` with `relative` | allowed and documented; the convergence diagnostics report it (decision 3) |
| D-d | (h) text | the either/or condition, instruments named (decision 4) |
| D-e | (e) text | a statistical-model restriction; one family suffices for consistency (decision 5) |
| D4 | `scaled_var` on non-mean columns uses the score column | declared |
| D7, D7b | `ctmle` tie and batch conventions | declared; the fixture trigger sits at a batch end |
| D10 | study convention gaps | pre-routed under `reporting` if the smoke shows one; no margin change |
| R1 | merge drift (eleven rows land first) | A1 re-reads; pins after the merge |
| R2 | rare-event calibration red | n and R from the design test; `reporting` declared up front |
| R3 | Windows fixtures vs Linux CI | tolerances of at least 1e-12; bit-exact checks local only |
| R4 | memory while the study runs | probes with n <= 8k and < 4 GB |
| R5 | study budget with R of 3,000 to 4,000 | smoke-measured; reported before the run above 1.5 times |

---

## 9. Review disposition (`X22-plan-review.md`)

| finding | severity | disposition | where |
| --- | --- | --- | --- |
| 1 score check contradiction; coverage bound | High | adopted (decision 1): rule-aware score check, realised residual line, per-n table with contrasts and the shared-support caveat | I-1.2, I-2.4 |
| 2 `replay_committed` cannot do the checks | High | adopted: `--rtol`, `--write`, `compare`; the A/B worktree procedure; explicit lists | I-3.1.3, II-3.1 |
| 3 gate arithmetic | High | adopted with decision 2: Clopper-Pearson named; the sibling calibration rule kept, not the 0.90 floor; R by family-wise pass probability; n from the exact law; disjoint probe seeds | II-3.4 |
| 4 X1 cannot solve its score | High | adopted: X1 is replaced by the necessity pair N, whose control converges; the root condition and failure text are added | II-2.3, II-3.4 |
| 5 W1 cannot pass | High | adopted: W is redefined on the unbounded fit, with a tighter factor if needed | II-3.4 |
| 6 survtmle conventions | High | adopted: `trt*(W1 + W2)`; row mapping first; the linear-`t` offset invariance stated | II-2.4, II-3.3, II-3.4 |
| 7 (h) condition | Medium | adopted (decision 4), with a separate C-TMLE text. Not adopted: the claim that a correct `Q` alone makes the interval hold. With `g -> g_Wg != g_0` the remainder `P_0 (g_Wg - g_0)/g_Wg (Q - Q_0)` is first order in `Q - Q_0`, so the interval keeps the product-rate condition, and the text says so | I-2.6 |
| 8 (e) meaning | Medium | adopted (decision 5) | II-2.2 |
| 9 (e) window coverage | Medium | adopted: a window per call site; static blocks dropped; R-e3 for designs with nothing to restrict | II-2.2 |
| 10 (d) composition, zero set, record | Medium | 10.2, 10.3 and 10.4 adopted. 10.1 adopted in aim, with an amended formula. `cumulative_with_unbounded` (`sequential.py:322-347`) clips `g_cum` into `[lower, upper]`. When `upper < 1` binds, the shipped value is `num/upper > num/g_cum = R`, so `min(R~, shipped)` differs from the shipped value with no trim. The plan bounds the implied mechanism `num/R~` instead, which reduces to the shipped value for every pair | II-2.1 |
| 11 body not split | Medium | adopted: two parts with separate lists; F30 and the point-longitudinal list in X33; X22's longitudinal docs and replay | whole file |
| 12 `step_bound` with `relative` | Medium | adopted (decision 3): allowed, documented, diagnosed | I-2.2 |
| 13 margins from the smoke | Medium | adopted: default margins a priori; D10 pre-routing only | II-3.4 |
| 14 CI bit-identity | Medium | adopted | I-3.1 |
| 15 `alpha=1` | Low | adopted: the default `alpha` | I-3.3 |
| 16 "only" overstates | Low | adopted: "usually" | I-2.1 |
| 17 one-step ties | Low | adopted: the last iterate on ties on the one-step path, pinned | I-2.3 |
| 18 ctmle batches | Low | adopted: D7b and the fixture placement | I-2.7 |
| 19 citation | Low | adopted: Section 3 and Section 5 | section 0, II-3.4 |
| 20 full curve for mean columns | Low | adopted | I-2.1 |
| 21 bounds definition | Low | adopted | II-3.4 |

## Orchestrator note (2026-10-08): linear-remainder check

Before implementation, check every interval this plan ships against the linear-remainder pattern
in AGENT-BRIEF.md ("Check every interval against the linear-remainder pattern") and
LINEAR-REMAINDER-AUDIT.md. Record the result in the progress file. If an interval is exposed, stop
and report before implementing it.
