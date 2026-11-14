# Learner-fit counts of the longitudinal, survival and trial routes (cleverly @ ace81996)

Read-only study. No venv exists in /home/user/cleverly-tmle, so nothing was executed: every count
below is read from code. All paths are under /home/user/cleverly-tmle/src/cleverly/.
"unclear" marks what I did not or could not settle from the code.

## 0. Notation, and what one "fit" means

Declared or derived quantities:

| symbol | meaning | source |
| --- | --- | --- |
| T | `prepared.n_times`, the number of nodes (a held-treatment design still has T nodes, one decision) | `longitudinal/data.py:2147-2160` |
| F | outer folds actually used. F = `n_folds` if `cross_fitting.enabled`, else 1. The engine also treats `n_folds<=1` as one in-sample fold | `methods.py:1283-1284`; `longitudinal/estimator.py:7712-7714`, `7756-7757` |
| Rep | `cross_fitting.repeats` (one outer split per draw; `_fit_draw` runs once per draw). Repeats>1 needs `enabled=True`, so Rep>1 implies F>1 | `estimator.py:6025-6051`, `7679-7743` |
| B | `inference.n_bootstrap` | see 0.3 |
| R | number of declared regimens, one plan per regimen (`resolve_regimens` is 1:1). For `ey_ipsi/ate_ipsi` one plan per `Incremental` (delta/MTP-free tilt). The reference is one of them | `study.py:5097-5118`, `longitudinal/regimen.py:2215` |
| H | reported horizons (node indices). End-of-study outcome: (T,). Curve: `1..T` when `horizons=None`, else the declared ones, sorted | `estimator.py:7097-7127` |
| Sh | sum over h in H of h (node count of the backward recursion started at h) | |
| t_max | max(H) | |
| J | causes: `len(cause_labels)` for competing risks (after `eliminate=` drops some), else 1 | `data.py:2427`, `data.py:2962-3050`; `estimator.py:3625` (`causes = data.cause_labels or (None,)`) |
| V | `learner_folds` (inner folds of a SuperLearner) | |
| C | SuperLearner library size. Default library = 3 (hist gradient boosting, random forest, lasso) | `learners/library.py:32-95` |
| K | number of treatment levels present in a categorical target | |

"Fit" below = one top-level learner `fit` (one `fit_learner` call). Expansion of one top-level fit:

- plain sklearn estimator: 1 (`learners/_fitting.py:220-263`)
- SuperLearner, binary or regression target: V inner folds x C candidates, then one refit of each
  non-failed candidate: C*V + C_kept (`learners/super_learner.py:498-525` CV jobs; `:398-409` refits).
  A candidate that raises still consumes its CV attempts, but is not refit.
- SuperLearner, classification with more than 2 levels present: K independent binary ensembles
  (`super_learner.py:337-338`, `431-471`), so K*(C*V + C_kept).
- Default when a role is None: `resolve_learner` returns `SuperLearner(task, n_folds=learner_folds, clip=(0,1))`
  (`super_learner.py:817-855`). Role fallbacks in the longitudinal engines:
  outcome None -> default SL (`estimator.py:6447`); pseudo None -> outcome_learner (`estimator.py:5523-5531`;
  for SDR and IPSI an unclipped default SL when both are None, `estimator.py:8421-8433`, `8749-8761`);
  treatment None -> default SL (`6499`); censoring None -> treatment_learner, then default SL (`6505-6511`);
  competing None -> the censoring learner (`sequential.py:1448`).
  Roles are NOT summed: a fit of the censoring role with the treatment learner is still one fit of that role.

### 0.1 The one fold loop every mechanism and outcome regression goes through
`cross_fit_predictions` -> `cross_fit_companion` (`estimators/_nuisance.py:996`, `1091`):
- single fold: exactly 1 fit (`_nuisance.py:1233-1237`);
- F folds: exactly F fits, one per outer training fold (`_nuisance.py:1248-1277`; `fit` at `:1183`, `fit_on_rows` at `:1358` -> `fit_learner`);
- SKIP, only when the caller passes `constant_folds=[]` (binary target, no `classes=`): a training fold whose
  positive-weight rows hold one target value fits no learner and returns a `ConstantFit`
  (`_nuisance.py:1170-1186`, `1266`, `1290-1292`). Callers that pass it: censoring/competing retention
  (`sequential.py:1756-1770`), binomial horizon-node regression (`sequential.py:3281`), hazards (`hazard.py:1405-1417`).
  Categorical treatment (classes=) and density fits never skip.
- RAISES (not a skip): no eligible rows, or an outer fold with no trainable rows (`_nuisance.py:1145-1146`, `1267-1270`).
- Density: one pooled-hazard learner fit per outer fold on the long table, F fits per node
  (`learners/density.py:1023-1075`). `density_bins` changes table size (about n(K+1)/2 records, `learners/density.py:123-126`)
  and NOT the fit count.
- Classifier ratio: one stacked classifier per call, F fits per call (`learners/density_ratio.py:141-175`).

### 0.2 Data-dependent skips (so every count here is an upper bound)
- empty/no-event hazard cell: no fit (`hazard.py:1399`, `1503`; `hazard_backward.py:746-750`)
- retention node where no at-risk positive-weight unit leaves: no fit at all, factor = 1 (`sequential.py:1730`, `2202-2212`).
  This is the first node of every default integer grid, and every node when `eliminate=` is used with no declared censoring
  (`data.py:2950-2960`: censoring target = `retained` = the original uncensored indicator).
- training fold with a constant binary target: that fold fits nothing (0.1)
- constant outcome/pseudo-outcome on the fitted rows: node fits nothing, "the node's score is zero" (`sequential.py:3258-3267`;
  the fold recursion records it at `sequential.py:5013`)
- every candidate of a SuperLearner failing -> `DataError` (`super_learner.py:378-379`), not a skip.
- Nodes below the horizon: whether a pseudo-outcome is constant depends on the predictions of the later node, so it is not
  decidable before fitting, except at the horizon node (target = data only).
- A mechanism DECLARED known (`known_mechanisms`) fits nothing at that node (`sequential.py:1496-1507`, `1584-1590`).

### 0.3 Multipliers that sit above every route
- Rep: repeats multiply everything (outer loop `estimator.py:6025-6051`).
- Bootstrap: B extra complete refits. `_attach_bootstrap` (`estimator.py:6721`) -> `run_bootstrap` (`inference/bootstrap.py:739`) -> `_bootstrap_estimates`
  (`estimator.py:6977-6994`) runs `self._replicate_estimator().fit(data)`; the replicate is `copy.copy(self)` with only `n_bootstrap=0`,
  `simultaneous=False`, `n_jobs=1` (`estimator.py:6904-6917`), so it keeps F and Rep and refits everything. Replicates that raise are
  dropped but their partial fits are spent. Total = (1+B) * (single fit count). Exception: the frequency-weighted fast path
  (`estimator.py:6812-6902`, eligible only for in-sample, unclustered, unweighted, one-horizon, all-mechanisms-declared, categorical-node
  tmle/sdr with GLM-like learners) refits only the outcome regressions per replicate: B * R * J * h(horizon) single-fold fits
  (`longitudinal/frequency.py:542`), no mechanism.
  `variance="policy_weighted"` fits internal HistGradientBoosting variance regressions (`policy_variance.py:395`), but no
  `ModelSpec`/method field sets it (`grep variance methods.py`: none), so it is unreachable from `IdentifiedEffect.estimate`.
  Do not count it.
- Everything after the estimate (diagnostics, validate, refute, sensitivity, truncation curve) refits more, but is outside `estimate()`.

## 1. Dispatch (study.py)

`IdentifiedEffect.estimate` `study.py:6406`; method resolution `:6465`; branch `:6470-6478`:
- `functional.axis == "trial"` -> `_estimate_trial` (`:6550`) -> `fit_trial_effect` (`estimators/atmle_result.py:816`); must be `AdaptiveTMLEMethod`.
- `ContinuousSurvivalData` -> `_estimate_continuous` (`:6819`) -> `ContinuousSurvivalTMLE` (`:6825`); only plain `TMLEMethod` (`survival/data.py:243-250`).
- `functional.longitudinal` -> `_estimate_longitudinal` (`:6833`). Engine by method type (`:6836-6853`):
  SDRMethod->SDR, IPSIMethod->IPSI, GComputationMethod->SequentialGComputation, IPWMethod->SequentialIPW,
  ParametricGFormulaMethod->ParametricGFormula, CollaborativeTMLEMethod->SurvivalCTMLE, DRTMLEMethod->SurvivalDRTMLE, else LTMLE
  (TMLEMethod; `survival_model` None -> `"iterated_mean"` at `methods.py:1291`).
- NOT reachable from `estimate()`: `StructuralNestedMean` (`structural.py`, no dispatch entry), `LearnedRegimen`
  (`study.py:4885-4897` refuses learned-rule estimands on a longitudinal design, roadmap X11(b2)). Both given below as standalone.
- Method -> engine kwargs: `methods.py:1230-1300` (`estimator_kwargs(longitudinal=True)`), including `if not cross.enabled: n_folds=1` (`:1283-1284`).

## 2. LTMLE iterated-mean (TMLEMethod, survival_model="iterated_mean")

Engine: `longitudinal/estimator.py` `LTMLE.fit` (`:5663`) -> per draw `_fit_draw` (`:6415`):
1. `fit_mechanism` once per draw (`:6552-6558` -> `sequential.py:1330`);
2. `_run_recursion` (`:6624` -> `estimator.py:3446`): one `fit_regimen` per (plan, cause, horizon) (`estimator.py:3640-3646`),
   or, with `msm=`, one `fit_regimens_msm` per cause over cells = R x H (`estimator.py:3652`; `msm.py:351-417` cells; `msm.py:575`).
Targeting (fluctuation, isotonic, node_bounds, stopping, iterate) and influence curves call no learner.
`preflight_*` call no learner (`estimator.py:5533-5600`).

### 2.1 Roles
- treatment mechanism per node (treatment_learner), censoring per node (censoring_learner), competing per node when `eliminate=` (competing_learner),
  density / classifier ratio at continuous or mixed nodes (treatment_learner), outcome regression at the horizon node (outcome_learner),
  pseudo-outcome regressions at nodes h-1..1 (pseudo_learner) (`sequential.py:3251-3256`).

### 2.2 Outcome side, per draw (the part that scales with R, J, H)
Declared cells: R x J x |H|. Each cell is a full backward recursion from its own horizon h down to node 1 (no sharing across horizons or causes;
docstring `sequential.py:4565-4568`: "a curve per cause costs J backward passes and one mechanism").

    in sample (F=1):   fits = R * J * Sum_h h         # one fit per node, `prepare_node` -> `_fit_node_regression`, folds=single (sequential.py:4624-4640, 3268)
    cross-fitted (F>1): fits = F * R * J * Sum_h h     # every outer fold reruns every node on its training rows (sequential.py:4592-4618 -> 5298 untargeted_fold_recursions;
                                                       #  jobs = one per outer fold, sequential.py:5147; inner folds=single, sequential.py:4928-4940)
    split by learner:  outcome_learner = F*R*J*|H| ;  pseudo_learner = F*R*J*Sum_h (h-1)

- A policy node (dynamic/MTP/stochastic/tilt) is still ONE fit per node, predicted at every arm/dose branch
  (`sequential.py:3206-3236` builds `predict_designs`, one `cross_fit_predictions` at `:3268`). Dynamic rules, number of branches, MTP shift
  magnitudes, the number of IPSI deltas through one plan each: no extra fits per node. Regimens R and shifts/deltas enter ONLY by being separate cells.
- `msm=` over regimens: the same cell count per cause (cells = R*|H|, `msm.py:407`; cross-fit `msm.py:790-801`, in-sample `msm.py:767-788`),
  so fits are identical to the no-MSM formula; the MSM only changes the fluctuation. A constant-target cell is REFUSED, not skipped (`msm.py:678-690`).
- Default survival curve (`horizons=None`): H = 1..T so Sh = T(T+1)/2 (cost is quadratic in T); naming horizons saves fits.
- Skips: constant target at a node (`sequential.py:3258`), binomial horizon-node training fold with one class (`sequential.py:3281`).
- Bound: nominal upper bound is the formula itself.

### 2.3 Mechanism side, per draw (does not scale with R, H, J, except classifier ratios)
    M = F * Sum_{t=1..T} ( tau_t + kappa_t + delta_t )        # F=1 when not cross-fitted
- tau_t (treatment learner, `fit_mechanism` branches `sequential.py:1471-1578`):
  - held node (t>1 of a held baseline design): 0 (`:1471`)
  - declared-known treatment: 0 (`:1496`); tilted declared (`mechanism_law="sample"`): 1 (`:1477`, `_categorical_node` `:2214`)
  - categorical node: 1 (`_categorical_node` -> `cross_fit_predictions` `:2265`). A plain multinomial learner is 1 fit; the default SuperLearner
    expands K-fold (one-vs-rest, section 0).
  - continuous node, ratio="density": 1 (`fit_conditional_density` `sequential.py:2411`). Not per regimen. Density with declared atoms:
    1 (atom multinomial) + 1 (continuous part, only if some non-atom row) (`fit_mixed_density` `_nuisance.py:2043-2135`; call `sequential.py:2389`).
  - continuous node, ratio="classifier": R_mtp(t) = number of plans with an MTP there (all plans at a continuous node are MTP), one stacked
    classifier per plan (`sequential.py:2461-2480`, `2521-2575`, `classifier_ratio` `density_ratio.py:51`). No density fit.
    `variance="policy_weighted"` (unreachable) would reuse the same classifier.
  - mixed/vector node, density: 1[#categorical cells>1] + sum over doses (1[dose has a non-atom row] + 1[dose has declared atoms]) per node,
    shared across plans (`interventions/joint_density.py:1298-1440` cells classifier at `:1443`; dose densities at `:1474`; atom factor `_mixed_factor` at `:1500-1541`).
    Mixed node, ratio="classifier": R fits per node (`sequential.py:2639-2700`).
- kappa_t (censoring; only if the data has `censoring_names`): 0 if declared known (`:1584`) or if no at-risk positive-weight unit leaves (`:1730`);
  else 1 (`_retention_factor` `sequential.py:1702-1790`, `cross_fit_predictions` at `:1756`), with a per-fold skip for a constant training fold.
- delta_t (competing, only with `eliminate=`; rows that passed censoring; competing_learner or the censoring learner): same shape, 1 per node
  unless nobody leaves (`:1622-1668`). With `eliminate=` and no declared censoring the censoring factor is skipped everywhere
  (target = retained = all true), so only delta_t counts.
- `hazard_pooling="pooled"`: kappa is replaced by ONE pooled fit call over every non-declared node: F fits in total (`sequential.py:1457-1459` -> `_pooled_censoring`
  `:1883`; `pooled_hazards.py:210-286`, `cross_fit_predictions` at `:263`, with `constant_folds`). Tilted nodes stay per node (`:1591`). Pooled competing: another F (`:1460-1462`, `1845-1882`).
  Needs a held baseline treatment and no later covariates (`pooled_hazards.py:92-134`, called at `estimator.py:5979` `refuse_pooled_designs`).
- Plans entering the mechanism call do not add fits (one fit predicted at every plan's design: `sequential.py:1744-1770`).

### 2.4 Whole-fit total
    LTMLE iterated-mean:  fits = (1+B) * Rep * ( M + F*R*J*Sum_h h )
    (every F above is 1 when not cross-fitted; M and the outcome term use the same F)

## 3. SDR (SDRMethod, `longitudinal/sdr.py`) and IPSI (IPSIMethod, `longitudinal/ipsi.py`)

Same recursion count as 2.2, same cells (`estimator.py:4072-4140` `_run_sdr`: cells = plan x cause x horizon; `:4140-4205` `_run_ipsi`).
In sample: `fit_cells_sdr` (`sdr.py:612`) runs `_recursion` per cell on every row, one `_fit_node_regression` per node with folds=single (`sdr.py:305`);
IPSI the same (`ipsi.py:393`). Cross-fitted: one job per outer fold running every cell on the training rows (`sdr.py:700-740`, `ipsi.py:540-565`).
So outcome side = F*R*J*Sum_h h, split outcome/pseudo as in 2.2. No fluctuation.

The one difference is the mechanism: for F>1 a SECOND mechanism is fit, one per outer training fold, on the training rows, because the SDR/IPSI
transform of a training row needs the mechanism there (`estimator.py:6576-6590`; `sdr.py:435-540`, `fit_mechanism(..., folds=Folds.single, fit_rows=outer_train)` at `sdr.py:491-503`).
That is F more fits per fitted role-node, so mechanism side doubles:

    SDR / IPSI:  fits = (1+B) * Rep * ( M + [F>1]*M + F*R*J*Sum_h h ),   M as in 2.3 (but each fold's skip tests are evaluated on its training rows)

- IPSI: R = number of deltas (`study.py:5097-5118`: one plan per `Incremental`). Held designs are refused (`estimator.py:8706-8722`); MTP/risk-ratio-tilt plans refused.
  Several deltas -> several cells, nothing shared; mechanism is shared (categorical nodes only, one multinomial per node).
- Default pseudo learner is an unclipped SL (see 0), outcome and pseudo may differ in expansion.
- `ratio_trim`: no fits (`trim_ratios`). IPSI refuses ratio_trim and every fluctuation setting.

## 4. Hazard model (TMLEMethod with ModelSpec.survival_model="hazard"; also the inner of SurvivalDRTMLE)

`_fit_draw` takes `_hazard_block` (`estimator.py:6528`, def `:6208`) instead of steps 1-2 of section 2.
Requires `is_survival` (`estimator.py`->`hazard.py:4460-4520` refusals). Three sub-routes by design.

### 4.1 Baseline covariates only (one held baseline treatment, or treatment at several nodes with baseline covariates only)
Learner roles: mechanism M (section 2.3, `_fit_mechanism` at `estimator.py:6264`, unchanged), plus initial hazards `fit_hazards` (`estimator.py:6334`; `hazard.py:1302`):
- node pooling ("node", default): for each node t=1..T and each cause j=1..J, one `cross_fit_predictions` call with the OUTCOME learner
  (classification; `estimator.py:6334-6342` passes `learner=outcome_learner`): `hazard.py:1380-1417`.

        Hz = F * #{(t,j) : the cause-j event is observed among positive-weight at-risk rows at node t}  <=  F * T * J

  Skip: no event cell (`hazard.py:1399`), constant training fold (`constant_folds`, `hazard.py:1393-1417`).
- pooled: one stacked call per cause, F fits per cause with events (`hazard.py:1474-1536`, `1500-1523`): Hz = F * #{causes with an event} <= F*J.
- NOT dependent on R, H, deltas or MTP shifts. All T nodes are fitted whatever `horizons=` says (`hazard.py:1380` loops `data.n_times`).
- Targeting (`_run_hazard` `estimator.py:3688`; `target_regimens`, `target_mtp`, `target_separable`, `target_hazard_msm`, `hazard.py:3752-4200`;
  `separable.py:1110`) calls no learner. Separable effects, MSM over regimens, one_step/per_horizon, isotonic, node_bounds: no fits beyond Hz and M.
  A regimen with an MTP at the baseline node adds only predictions at slot designs (`hazard.py:1449-1470`), plus the baseline-node density (F fits) or
  classifier (F per MTP plan) of 2.3.
  Multi-node (treatment at several nodes): `levels = path_slots(...).plans` (`estimator.py:6477-6481`) are only predict-designs; the mechanism still fits one treatment fit per node (tau_t).
- mechanism for the hazard route is called with `(*plans, *levels)` (`estimator.py:6264`), no extra fits for the added plans except the classifier ratio.

        fits(4.1) = (1+B) * Rep * ( M + Hz )

### 4.2 Covariates after baseline (held treatment): `later_covariates(prepared)` (`estimator.py:6289-6301`) -> `target_time_varying` (`hazard_backward.py:1222`)
- node hazards: `fit_hazards` once in sample (`:1298`) or per outer fold with the single fold and `fit_rows` (`fold_hazards` `:1102-1148`):
  F * T * J (upper bound; same skips). Outcome learner.
- continuations (pseudo_learner, regression of soft hazard labels): per regimen, per node k = t_max-1 .. 1, per cause: `fit_continuation` (`:682`, call `cross_fit_predictions` at `:751`, skip when all-zero or all-one targets `:746-750`).
  Node k = t_max has no continuation (`:954` `nu = None if pseudo is None`). Cross-fitted: the folds' untargeted passes do the fitting
  (`_stitched_continuations` `:1377-1425`, each fold `fitted(..., split=single)`), the pooled targeted pass reads the stitched array and fits nothing.

        Cont = F * R * (t_max - 1) * J

        fits(4.2) = (1+B) * Rep * ( M + F*T*J + F*R*(t_max-1)*J )
- Refused beside it: msm, separable, stopping rules, per_horizon (`hazard.py:4460-4570`).

### 4.3 SurvivalDRTMLE (DRTMLEMethod, `longitudinal/drift.py`)
`_hazard_block` (`drift.py:1836-1851`, or `super()` when `guard` is false) = `_fit_mechanism` + `fit_hazards` exactly as 4.1: M + Hz.
The reduction regressions of the drift correction are kernel smoothers (`drift.py:371-396`, `smooth(...)`), `regress=None`, not learner fits.
Rep>1 / bootstrap acceptance for this engine: unclear, not read.

## 5. SurvivalCTMLE (CollaborativeTMLEMethod, `longitudinal/collaborative.py`)

`_hazard_block` is replaced (`collaborative.py:1736-1825`):
- learner fits: ONLY `fit_hazards` of the initial event hazard (`:1789-1796`, outcome learner, `learners[0]`):
  F * #(nodes t with an event) <= F*T for hazard_pooling="node", or F for "pooled" (`hazard.py:1380-1417`, `1500-1523`).
  One event type only (`survival_design_refusal`, `collaborative.py:367`). No treatment/censoring/competing/pseudo learner is allowed (`LEARNERS_REFUSAL`, `:1696-1701`);
  `repeats!=1`, `n_bootstrap`, `bands`, `msm`, `ratio_trim`, `isotonic` all refused (`:1643-1706`). So Rep=1, B=0.
  `fit_mechanism` is NOT called (mechanism assembled from selections, `assemble_mechanism` `:2028`).
- The search (`run_selection` `:1898`, `_HazardSelector.path` `:1132`, `cross_validate` `:1174`) uses the module's own weighted logistic Newton solver
  (`_logistic` `:578-634`) for g1 and the pooled g2 and the hazard fluctuation (`solve_per_horizon`). `grep '\.fit('` on this file finds no learner fit.
  So the search costs ZERO learner fits. Its cost is GLM/targeting solves, which are data dependent but have a nominal bound:
  with p = number of baseline covariates, M = 2p+1 moves (`:1037-1040`), per (arm, horizon) path <= 1 + M(M+1)/2 distinct candidate pairs
  (cached by terms `:879-928`; a restart re-scores the same candidates, `greedy_rule` `:956-1004`) and <= about 2x that many targeting solves;
  paths = (#distinct arms x |H|) x (1 full + selection_folds CV) (`:1186`, `run_selection` `:1925-1940`). F multiplies the full-data branch's g1/g2 solves (`_splits` `:751-775`).
  Unit = Newton GLM / `solve_per_horizon`, not a learner fit. Upper bound exists from p, |H|, arms, selection_folds, max_iter.

        fits(learner) = F * #(t cells with events)  <=  F * T      (or F if hazard_pooling="pooled")

## 6. Learned rules, structural nested, parametric g-formula, baselines (notes)

- LearnedRegimen (standalone only; study refuses it). Needs T=2, two binary nodes, F>=2 (`learned.py:109`, `419-425`). Per outer fold:
  `_learn_in_fold` runs, for each first-node arm (2), `_single_arm_predictions` = 2 node-2 regressions (outcome_learner, one per arm) + 1 node-1 regression
  (pseudo_learner) (`learned.py:732-770`; `sequential.py:3397-3454`): 4 outcome + 2 pseudo = 6; then `fit_learned_regimen`'s fold recursion
  (`learned.py:931`; `untargeted_fold_recursions`) = 1 outcome + 1 pseudo. Total outcome-side = 5F outcome + 3F pseudo = 8F, plus M for the single stitched plan (T=2).
  Skips: constant targets.
- StructuralNestedMean (`structural.py`; `cross_fit_predictions` at `:690`): not an `estimate()` route. Fit count not derived: unclear.
- Data-tuned policy caps (`declares_tuned`, `resolve_tuned_plans` `regimen.py:1381`): the tuner is not a learner (`grep` finds no `.fit`/`fit_learner` in regimen.py); with a tuned
  plan a cross-fitted classifier ratio stacks fold maps but the fit count is the same (`sequential.py:2467-2480`). Repeats>1 refused with a tuned cap (`estimator.py:5901-5908`).
- ParametricGFormula (note only): `F=1` forced for baselines (`estimator.py:8924-8931`, `baseline_cross_fit_refusal`/`baseline_repeats_refusal`). Fits in-sample models directly
  (`gformula.py:860-960` `_fit_response`, `learner.fit` / `fit_learner(copy=False)`; skip when a binary/multi response has one class, `:921-923`), one per covariate/outcome/hazard/treatment
  node model; the number of models depends on the declared covariate types and horizons: unclear. Plus a diagnostic mechanism fit, F=1 per role-node, skipped when a set dose
  is present (`estimator.py:9733-9780`, `has_set_dose`).
- SequentialGComputation: F=1; outcome fits R*J*Sum_h h (`estimator.py:3984-4036` `_run_baseline`, `baselines.py:190` `untargeted_recursion` in sample) + diagnostic mechanism M with F=1
  (failure degrades to NaN, `estimator.py:8770-8822`). SequentialIPW: mechanism M only (F=1), no outcome fits. IPSI/SDR-style fold mechanism: not used.

## 7. Continuous-time survival (ContinuousSurvivalData; `survival/engine.py`, `survival/cox.py`)

Route: `study.py:6819-6832`. Only `TMLEMethod` runs; `continuous_kwargs` reads only cross_fitting.{enabled,n_folds,learner_folds}, models.treatment_learner,
targeting.{g_bounds,max_iter,step_size,tol}, inference band settings, runtime seed (`survival/data.py:190-209`); anything else different from default is refused
(`:237-260`). So hazard/censoring libraries are NOT settable from the method: always the default three unstratified Cox models (`engine.py:406-409`, `cox.py:505-513`).
No `fit_learner` is used; Cox models and the propensity use `clone(...).fit(...)` directly (`engine.py:252-266`, `cox.py:471-503`).

Nuisance roles per outer fold (`engine.py:657-780`, loop `:738`; F_out = n_folds if cross_fit else 1, `:720-726`):
- cause hazards: for each of J event codes: `select_hazard` (`engine.py:743`), library size Mh=3: V*Mh CV fits + 1 refit of the winner (`cox.py:479-503`) = 3V+1;
  a library of 1 = 1 fit (`cox.py:470`).
- censoring hazard: one `select_hazard` (`engine.py:752`) with Mc=3: 3V+1.
- treatment (propensity): `treatment_learner` given: 1 fit (`engine.py:252`). None: 4 candidates (main-terms logistic + 3 lasso penalties) x V CV fits + 1 refit = 4V+1 (`engine.py:254-266`).
  A user treatment learner requires cross_fit=True (`engine.py:390-396`).
- V = `learner_folds` upper bound: inner labels come from `_stratified_folds(D[train], learner_folds)` (`engine.py:741`, `271-277`), `np.unique(folds)` can be smaller on tiny arms.

        per outer fold: (J+1)*(3V+1) + (1  |  4V+1)
        total fits    = F_out * [ (J+1)*(3V+1) + (1 if treatment_learner else 4V+1) ]       # V=5: F_out*(16(J+1) + 1 or 21)

Per target time / per cause: the NUISANCES are shared across all target times and arms; horizons enter only the grid and the one-step targeting walk (no learner)
(`engine.py:843`, `_target`). J enters as above (one hazard selection per cause code). `restricted_horizons` is not settable from the study (`study.py:6825-6830`).
No skips by data except that a failed Cox candidate with a non-finite CV loss cannot win (`cox.py:491-498`), and a fit still occurs; a library of one has no CV.
Nominal upper bound exists (F_out, V, J, library size 3/4).

## 8. TrialWithExternalData with AdaptiveTMLEMethod (`estimators/atmle.py`, `atmle_result.py:816`)

`fit_trial_effect` resolves learners once (`atmle_result.py:850-862`: outcome, treatment, source = `source_learner` else the treatment learner, missingness only with a declared missing outcome)
and calls `fit_adaptive_tmle` (`atmle.py:1727`). Learner fits go only through `_nuisances_on` -> `_fit` -> `fit_learner` (`atmle.py:1567-1569`, `1576-1657`).

One `_nuisances_on` call = 5 top-level fits, in both branches (`atmle.py:1600-1657`):
- complete outcomes: treatment g (1), source pi (1, controls-only or full design), source pibar (1, `with_pibar=True` always at both call sites `:1872`, `:1893`), outcome theta (1), outcome Qt (1);
- declared missing outcome: g, pi, pibar, Q(S,W,A) (outcome), missingness (5 again).
Calls: one per outer fold, plus, for form="cv" only, one per unordered fold pair (`:1862-1873`, `:1882-1895`):

    Fo = number of outer folds (1 if cross_fit False; cross_fitting.n_folds, default 5; or the supplied split plan's count; cv needs Fo>=3, `:1836`, `atmle_result.py:799-806`)
    form="pooled": calls = Fo            -> learner fits = 5*Fo        (Fo=1 allowed)
    form="cv" (default): calls = Fo + Fo(Fo-1)/2   -> learner fits = 5*(Fo + Fo(Fo-1)/2)   (Fo=5: 15 calls, 75 fits)
    each top-level fit expands by the learner type (section 0), e.g. default SL binary: 3*(V+1)=18 (V=learner_folds, default 5; atmle uses `inner_folds` = learner_folds, `atmle_result.py:850-853`)

Roles at Fo=5, cv: treatment 15, source 30, outcome 30 (or outcome 15 + missingness 15) top-level fits.
The lambda path does NOT refit learners: `_select` (`atmle.py:2011-2060`) fits the working dictionary (`WorkingDictionary.fit`, a sklearn transformer, not a nuisance learner)
and `select_working_model` (the 100-penalty lasso path via `lasso_solutions`/`penalty_grid`, internal solvers, inner folds `inner_folds`); targeting (`_target_cv`,
`_target_pooled`, `pooled_epsilon`, `relaxed_refit`) are closed-form/Newton on the stored nuisances. `fit_learner` appears only in `_fit`. No skips by data other than a SuperLearner candidate failing. Repeats>1 refused (`methods.py:2185`).

## 9. Quick formula sheet (default method, in sample vs cross-fit)

    mechanism per draw                    M = F * Sum_t (tau_t + kappa_t + delta_t)         [pooled censoring: kappa -> 1 call = F fits]
    iterated-mean TMLE outcome side       F * R * J * Sum_h h
    SDR / IPSI                            M + [F>1]*M  +  F * R * J * Sum_h h               (R = deltas for IPSI)
    hazard, baseline covariates           M + F * #(t,j with events)      (<= F*T*J; pooled <= F*J)
    hazard, covariates after baseline     M + F*T*J + F*R*(t_max-1)*J
    SurvivalDRTMLE                        same as hazard 4.1
    SurvivalCTMLE                         F * #(t with events) (<= F*T) or F pooled; search = 0 learner fits
    continuous-time survival              F_out * [ (J+1)(3V+1) + (1 or 4V+1) ]
    ATMLE                                 5 * (Fo + [cv] Fo(Fo-1)/2)
    multipliers                           (1+B) * Rep   on every longitudinal route; B=Rep=1 on SurvivalCTMLE; none on continuous or trial
    SuperLearner expansion per top-level fit: C*(V+1) (binary/regression), K*C*(V+1) (multiclass); C=3 by default
