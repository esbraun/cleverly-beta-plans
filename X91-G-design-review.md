# Review: X91-G-design.md (rev 1)

Read against plan 8a (rev 2.3) and sections 9 to 10, sources 8.2 to 8.9, `X91-external-code-review.md`,
and cleverly-tmle `f22208d8`. Code citations below are to that commit. There are no PDFs here, so
every statement about items 9 and 10 relies on the summary in sources 8.2 and 8.3. Two external
code bases were read directly:

- `concrete` 1.0.5, from the CRAN GitHub mirror: `R/doTmleUpdate.R`, `R/getEIC.R`,
  `R/getPropScore.R`, `R/formatArguments.R`, `R/getInitialEstimate.R`.
- pytmle 0.6.0, the PyPI wheel. Version 0.7.0 is not on PyPI.

Two prototypes run against the exact law `tests/discrete_law_point_survival.PointLaw("survival", 3,
causes=2, censor_first=False)`:

- `/tmp/claude-0/-home-user/26855295-e998-5545-aeb6-1f462fe95998/scratchpad/proto/eif_ties.py`
- `/tmp/claude-0/-home-user/26855295-e998-5545-aeb6-1f462fe95998/scratchpad/proto/tilt_reading.py`

**Verified.**

- **EIF (4.1).** With $S(u)$ just after $u$ and $S_c(u^-)$ just before, the EIF equals the
  complex-step Gateaux derivative of the g-formula to $8.9\times10^{-16}$ at every support point,
  for both arms, both causes and $t \in \{1, 2, 3\}$. This holds only with the censoring risk-set
  rule in H2. Using $S(u^-)$ in $h$ is off by up to 2.1; using $S_c(u)$ is off by up to 3.8.
- **Tilt reading (4.2).** Tilting every unit's arm-$a^*$ hazard gives the truth to $10^{-13}$
  after every score is solved, with a wrong hazard and the exact $G$. See M1 for `concrete`.
- **Rest of section 4.** The stopping rule matches `concrete` (12) as the sources record it. The
  Wald variance, the delta-method contrasts, the identification conditions and the refusal table
  are correct.
- **Precedent in cleverly.** The binned `one_step` (`hazard.py:1219` `direction`, `:1725`
  `walk_curve`) already tilts every unit at every level by $q_r(a \mid W)/(gG)$, the function
  reading. It holds a fixed diagonal $\Sigma$ from the initial fit.

## HIGH

**H1. Section 3 stores only the factual arm, which contradicts 4.2.**
- **Location.** Section 3 says "only the factual-arm slice enters the score", and that the
  counterfactual arm is "computed on demand" and needed only for the plug-in. Section 4.2 tilts
  the counterfactual arm of every unit at every step.
- **Problem.** The direction at $(u, a^*, L_i)$ for a unit with $A_i \ne a^*$ reads
  $F_j(\cdot \mid a^*, L_i)$ and $S(\cdot \mid a^*, L_i)$ over the whole grid. $\Sigma_n$ and
  $\hat\sigma_p$ read $F_j(t_k \mid a^*, L_i)$ for every unit at every step. The tilt depends on
  the path, because each step's covariate reads the current $F$ and $S$. So the counterfactual arm
  cannot be rebuilt on demand without replaying every step, which costs $O(\text{steps}^2)$.
- **Failure.** An implementation that follows section 3 builds exactly the mutation that check 4
  must catch, which is also `concrete`'s form (M1). The memory and cost figures in sections 3 and
  10 rest on that plan.
- **Fix.** Hold both arms: $J$ hazards, $S$ and $F_j$, plus the fixed $1/(\pi S_c^-)$, so
  $2(2J+2)$ arrays of shape $(n, M)$. At $J = 2$ and $n = 4{,}000$ that is about 1.5 GB at
  $M = 4{,}000$. $M$ counts the distinct observed times up to $t_K$, so it is nearer 2,500 to
  3,000 when $t_K$ is the 75th event percentile. Processing units in blocks still works:
  the per-step scalars ($P_n D^*$, $\Sigma_n$, $\Psi$) are sums over units, so each step takes two
  passes.
- **Cost.** Reuse the tail-sum algebra of `hazard.direction` (`hazard.py:1222-1228`), so a step
  costs $O(JnM)$ rather than $O(PnM)$ and no per-target array is ever materialised.
- **Wording.** Rewrite the 4.2 update with $c_{a^*,j,l,k}(u, a, L)$, not $w(u)h_l(u)$ at the
  factual $A$. The displayed formula is the factual form that the next paragraph rejects.

**H2. Ties: the censoring risk set must exclude events at the same time.**
- **Location.** Section 3, Ties, and the hazard-learner interface in section 5.
- **Rule.** Under event-first ordering, the censoring hazard at $u$ is
  $c(u) / (Y(u) - d_\bullet(u))$. A unit with an event at $u$ is not at risk of being censored at
  $u$. `from_time_to_event` encodes this rule (`data.py:1627`, `present_censoring`): the
  binned censoring factor of node $j+1$ is fitted only on rows with no event at $g_j$.
- **Problem.** `fit(X, time, event)` with a 0/1 indicator, and any Breslow or Cox fitter, uses
  the risk set $\{\tilde T \ge u\}$. That set includes the tied events.
- **Evidence.** In `eif_ties.py`, the standard risk set gives $\max |D^* - \text{Gateaux}| = 4.0$.
  The excluding rule gives $8.9\times10^{-16}$.
- **Blind spot.** Check 1 as written cannot see this. At the saturated NPMLE every score is zero
  whatever the weights, so the estimate never reads $S_c$.
- **Fix, engine.** The engine owns the rule. For the censoring fit, it moves each event time just
  below the next censoring time, for example by passing an ordered `(time, tie_rank)` or a strict
  risk-set flag to the learner. A duck-typed sksurv adapter must go through the same
  preprocessing.
- **Fix, checks.** Check 1 also asserts that the per-unit influence curves equal the binned
  LTMLE's (rtol $10^{-10}$). Check 2 runs on a law with censoring tied to events, which `PointLaw`
  has: censoring at node $k$ is time $g_{k-1}$. Add the mutation "censoring risk set includes tied
  events", which fails check 2.

**H3. In `"selected"` mode the default propensity is fitted in sample.**
- **Location.** Section 5, Propensity: "in `"selected"` mode it is fitted on all rows".
- **Problem.** The default treatment learner is `default_library("classification")`: histogram
  gradient boosting, a 300-tree random forest and an L1 logistic model
  (`learners/library.py:80-84`).
  - Fitted and predicted on the same rows, the forest is neither a Donsker class nor well behaved:
    in-sample forest propensities run toward 0 and 1.
  - The weight floor $c_n$ then binds on many weights. The interval no longer rests on item 10's
    conditions, which need the Donsker property for $\pi$ as well as for the hazards.
  - "The sources' setting" covers the hazards only. `concrete`'s SuperLearner (xgboost, glmnet) is
    also fitted in sample, so it is no precedent.
- **Fix.** In `"selected"` mode, make the default propensity a finite parametric library: a
  main-terms logistic model and the L1 logistic model, selected by cross-validation and refit on
  all rows. Refuse or warn on a declared flexible learner in `"selected"` mode, or cross-fit the
  propensity alone and state that hybrid as a departure that no source covers. The study cells
  must name their propensity learner (M8).

## MEDIUM

**M1. The tilt reading is right, but it departs from `concrete` (4.2, open question 4, comparators).**
- **`concrete` code.** It tilts only units with $A_i = a^*$:
  - `updateHazard` multiplies the clever covariate by `GStar = attr(PropScore, "g.star.obs")`
    (`doTmleUpdate.R:75, 185`).
  - That value is the default `g.star` evaluated at the observed treatment, $1\{A_i = a^*\}$
    (`getPropScore.R:87`; `formatArguments.R:510-513`).
  - Units with $A_i \ne a^*$ keep their initial arm-$a^*$ hazards, and the plug-in in `getIC`
    reads them.
- **pytmle.** pytmle 0.6.0 changed this on purpose. `update_hazards` passes
  `g_star=np.ones(...)` with the comment "so that hazards are updated for all instances".
- **Consequence [derivation].** With $G$ right and $\lambda$ wrong, the score equation forces
  $E_W F_{\lambda^*}(a^* \mid W) = \Psi_0$. `concrete`'s plug-in converges to
  $E_W[\pi(a^* \mid W) F_{\lambda^*} + (1 - \pi(a^* \mid W)) F_{\lambda_{\text{init}}}]$, which
  is not doubly robust.
- **Evidence.** In `tilt_reading.py`, with the hazard fitted on the arm only and the exact $G$,
  every score is solved to $10^{-13}$:
  - the reading in the note hits the truth to $10^{-13}$;
  - the `concrete` form keeps about two thirds of the initial bias ($+1.2\times10^{-2}$ against
    $+1.9\times10^{-2}$).
- **Fix, departure.** Record this as a departure from `concrete`, with the derivation, in the
  technical reference and `references.md`.
- **Fix, comparator.** Compare the initial plug-in and the influence curve at the initial fit
  (with the L1 for differences). Expect TMLE agreement only in the both-correct cell, within the
  pilot's Monte Carlo error, and report the hazard-wrong cell as a known difference. The plan's
  "about 1e-3" (FINDINGS 7) does not apply in that cell.
- **Fix, witness.** In `PointLaw` with an arm-only hazard, arm 1's initial error is exactly zero.
  Mutation 4 is then invisible on arm 1. The check must first assert an initial bias above, say,
  $10^{-3}$ for each target it uses as a witness.

**M2. The exact-law checks need a tighter specification (section 9).**
- **Law.** The exact laws in `tests/discrete_law_point_survival.py` have three arms (`G`, line
  45), which the engine refuses. `make_point_survival` samples data and is not an exact law. Add
  a two-arm `PointLaw` variant with masses in multiples of $1/N$. That reuses `CellMeans`,
  `CellProbabilities`, `ArmOnly`, `long_frame` and `PointLaw.eif`, as
  `test_hazard_survival_law.py` E1 to E7 do for the binned engine.
- **Check 1 conditions.** The binned fit equals the NPMLE only with all four of these:
  - `n_folds=1`;
  - `survival_model="hazard"`;
  - `outcome_learner=CellMeans()`;
  - every (node, $a$, $w$, cause) cell has $0 < \lambda$ and $\sum_l \lambda_l < 1$. A zero
    hazard comes back at the softmax lower clip, about $5\times10^{-4}$ (`hazard.py:457-530`,
    `submodel_alpha=0.9995`).

  `PointLaw` meets the last condition. Test E1 (`test_hazard_survival_law.py:167`) already shows
  the saturated binned estimate equals the g-formula. So the [confirm] holds under these
  conditions, and check 1 can assert against `PointLaw.functional` directly. Assert influence
  curves too (H2).
- **Check 3 stop.** With the stop fixed at $\hat\sigma/(\sqrt n \log n)$, $N = 2{,}048$ stops
  near $3\times10^{-3}\hat\sigma$. "Equals the truth up to the update tolerance" then means about
  $10^{-3}$, which is too loose for the mutations. Accept the existing
  `Targeting.stopping="relative"` and `tol` (the binned walk's default, `hazard.py:1801`) on the
  engine, and run the checks at `tol=1e-12`.
- **Check 3 inputs.** The true $G$ enters as learners (`CellProbabilities`, and
  `StratifiedNelsonAalen` by $(A, W)$ for censoring), because declared probabilities are refused.
  Say so.
- **Converse.** "The converse with the true hazards and a wrong $G$" is vacuous. True hazards
  give a zero score for any $G$, so the update takes no step. Keep it only as a zero-step
  assertion.
- **Check 5.** It follows from check 3 for each norm, and witnesses neither $\Sigma^{-1}$ nor the
  normalization. Replace it with:
  - a hand-computed first-step direction;
  - the universal-submodel identity $\tfrac{d}{d\delta} P_n L(\lambda_\delta)|_0 =
    \lVert P_n D^* \rVert_\Sigma$ (item 10 (7)) by finite difference, using the Poisson
    (continuous-time) log-likelihood $\sum [dN \log d\Lambda - Y\, d\Lambda]$. The identity
    does not hold for the binomial one on tied times.
- **Mutation table.** Each mutation names the check it fails and its witness:

  | mutation | fails | witness |
  | --- | --- | --- |
  | p2, freeze a cause | 3 | cause 2's hazard wrong |
  | p3, clip in the update only | 3 | binds for $l \ne j$, where $h < 0$ always |
  | p1, $S = \exp(-\Lambda)$ | 1 and 6 | |
  | factual arm only | 3 | M1 bias assertion |
  | $S(u^-)$ in $h$ | 2 | |
  | $S_c(u)$ in place of $S_c(u^-)$ | 2 | |
  | censoring risk set includes ties | 2 | |
  | weight floor applied in the update only | 3 | `g_bounds` raised until it binds, with the bound share asserted above 0 |

  Without the binding witness the last row vanishes on the exact law, where the minimum of
  $\pi S_c^-$ is 0.125.

**M3. The new keywords collide with existing `TMLEMethod` fields (2, 5, 6).**
- **`nuisance_mode`.** It duplicates `cross_fit` (`CrossFitting.enabled`, default `True`,
  `methods.py:595`). The longitudinal translation sets `n_folds=1` when `enabled=False`
  (`methods.py:1269`), and section 5 has the selector's cross-validation read `n_folds`.
  - **Failure.** Either `cross_fit` is ignored on this design, or the default becomes
    cross-fitted, or the selector gets one fold.
  - **Fix.** Keep one keyword. Either derive the mode from `cross_fit` with the default-sentinel
    pattern below, or keep `nuisance_mode` and refuse a non-default `cross_fit` here. Run the
    selector's cross-validation on `learner_folds` (default 5, `methods.py:597`) and keep
    `n_folds` for cross-fitting.
- **`max_iter`.** The default is 20 (`methods.py:749`). Follow the `DRTMLEMethod` precedent
  (`methods.py:1862-1864`, `SURVIVAL_DRIFT_MAX_ITER`): replace the default value with 500, and
  cap rejected halvings too (`concrete` caps at 2 × `MaxUpdateIter`).
- **`targeting`.** `targeting="iterated"` is not a value. The public field is `algorithm`, with
  default `"iterative"` (`methods.py:742`), so refusing it by name refuses the default. Refuse
  only a non-default value, as `_differs_from_default` does.
- **`g_bounds`.** `estimator_kwargs(longitudinal=True)` replaces `"auto"` with `(0.01, 1.0)`
  before the engine sees it (`methods.py:1296`). So $c_n$ needs its own translation branch.
  Reuse `g_bounds`, not a new `weight_floor`. The longitudinal contract already reads the pair as
  bounds on the cumulative product $\pi \prod c$, which is $\pi S_c^-$ here.
- **New fields.** `hazard_library` and `censoring_library` go on `ModelSpec` and into
  `SHORTCUTS`. Each must be refused on point and binned designs, as `_LONGITUDINAL_POINT_ONLY`
  does.
- **Other settings to refuse on this design**, by name, when they differ from their defaults:

  | group | settings |
  | --- | --- |
  | models | `outcome_learner`, `pseudo_learner`, `competing_learner`, `censoring_learner` (replaced by the libraries), `survival_model`, `hazard_pooling`, `density_bins`, `ratio` |
  | targeting | `q_bounds`, `submodel_alpha`, `step_bound`, `step_search`, `iterate`, `isotonic`, `node_bounds`, `ratio_trim`, `algorithm` |
  | inference and cross-fitting | `n_bootstrap`, `bootstrap_resampling`, `repeats > 1` |

  `step_size` (default `1e-3`) should either seed $\delta_0$ with the same sentinel as
  `max_iter`, or be refused.
- **Band scale.** `band_scale` defaults to `"identity"` (`methods.py:831`), not `"logit"`. Name
  the default you intend.

**M4. Recomputing $\Sigma_n$ every step breaks the acceptance test (4.2).**
- **Problem.** The step test compares $\lVert P_n D^* \rVert_\Sigma$ before and after a step. If
  $\Sigma$ changes in between, the test mixes two norms and can accept a step that raises the
  score.
- **Sources.** The sources record does not support "item 10 App C uses the current one". Sources
  8.3 records only "the covariance norm needs $c_n = \sqrt{M_n}$".
- **`concrete`.** It has no $\Sigma$ norm at all: `getNormPnEIC` takes a `Sigma` argument that no
  caller passes (`doConcrete.R:85, 113`; `doTmleUpdate.R:103`).
- **cleverly.** The binned walk holds a fixed, floored diagonal from the initial fit
  (`hazard.py:1784`, `SIGMA_FLOOR`).
- **Fix.** Hold $\Sigma_n$ at the initial fit, floored, and use a ridge or pseudo-inverse when it
  is singular. Otherwise compare each candidate under the current step's $\Sigma$, and say which
  rule is used.

**M5. Degenerate hazards and targets (3, 4.2, 2).**
- **Breslow jumps above one.** A Breslow increment $e^{x_i\beta}/\sum_{\text{risk}} e^{x\beta}$
  can exceed 1, so the initial product limit can go negative. Step rejection covers only the
  tilt.
- **Zero survival.** Where $S(u) = 0$, $h$ is $0/0$. `concrete` stops with an error here
  (`updateHazard`: "People's survival probability -> 0").
- **Targets with no events.** A target before the first event of a cause in an arm has
  $D^* \equiv 0$, so $\hat\sigma_p = 0$ divides by zero and $\Sigma_n$ is singular.
- **Fix.** Refuse an initial fit with $\sum_l d\Lambda_l \ge 1$ at some $u < t_K$ under either
  arm, or cap it with a recorded share. Reject steps that reach $\sum_l d\Lambda_l \ge 1$. Refuse
  target times with no event of a cause in an arm, or report them as the binned
  `"constant_node_plugin"` status does.

**M6. The `CausalStudy` and result surface is larger than section 8 states.**
- **Names.** Binned names carry the node index, not the time. A grid of `[30, 60, 90]` with
  `horizons=[60, 90]` reports `cif_regimen[arm0, 1 @ t=2]` (run at `f22208d8`). The contrast
  head is `ate_regimen`, not `risk_difference`. Use `@ t=<time>` with the time value, and state
  it, because "the binned form" means node indices.
- **Study wrapper.** `_estimate_longitudinal` (`study.py:6311-6376`) calls `replace()` on
  `LongitudinalResult` fields (`parameter_index`, `simultaneous`, `bootstrap`, `repeats`,
  `provenance`). `_longitudinal_parameter_keys` reads `config.reference`, `config.regimens` and
  an integer `horizon`.
- **E-value.** It does not come free. `_is_time_to_event` and `_select_time_to_event` read
  `result.data.time_grid`, `treatment_held`, `is_survival`, `parameter_index` and
  `config.regimens` (`sensitivity/evalue.py:467-534`).
- **Container dispatch.** `study.py` has 22 container-type branches, including the asserts at
  `:4704` and `:6311`. The collaborative and drift refusals answer "no panel to read" with F5
  (`:5553`, `:5580`), and the note wants X6.
- **Type widening.** `RegimeMean`, `RegimeContrast` and their siblings type `horizons` as
  `Sequence[int]` (`study.py:2354, 2394, 2710, 2756, 2777`).
- **Fix.** Add an `_estimate_continuous` branch, list each site in section 8, and widen the type.

**M7. Cross-fitted mode is underspecified (5, 10).**
- **Selection.** Say whether the selector runs inside each training fold (nested: 10 outer × 5
  inner × 4 models × 3 hazards) or once on all rows. The second leaks.
- **Zero jumps.** A validation unit's own event time is not a Breslow jump of its fold's fit, so
  $d\Lambda = 0$ there and the exponential tilt cannot move it. The score is still well defined on
  the union grid. State that the path stays in the closure, and that the Poisson loss is
  $-\infty$ there, so a loss-based step rule must not be used.
- **Status scope.** PR-G1 ships only Cox learners, so the cross-fitted cells validate
  cross-fitted Cox models. Scope the status that those cells lift to the studied library. Random
  survival forests and the X94 network stay experimental until a cell runs them.

**M8. Study design (section 10).**
- **Gates in the misspecified cells.** With one nuisance wrong and the other a correct parametric
  fit, $R_2 = O_P(n^{-1/2})$. The estimator is still root-$n$ and unbiased, but its influence
  curve is not $D^*$. With $\lambda$ wrong and $G$ estimated, the EIF variance is conservative.
  With $G$ wrong, coverage was 0.91 to 0.92 in pytmle's own study (FINDINGS 8). Condition (iii)
  of item 10 fails in both cases. Fix the gates:
  - coverage and SE ratio in both-correct only;
  - in the single-misspecified cells, standardized bias, plus one-sided coverage in hazard-wrong;
  - propensity-wrong and censoring-wrong reported.
- **Hage scenario 3.** The record (sources 8.7) gives a $-4 \cdot 1\{X_3 < 1\}$ term and does not
  say it is arm-specific, so "an arm-specific misspecification" is unsupported. Per FINDINGS 2, a
  term common to both arms barely moves the RD. Declare a pilot gate: the initial plug-in RD bias
  of the main-terms Cox fit is at least 2 SE at $n = 4{,}000$, or make the term
  $Z \cdot 1\{X_3 < 1\}$.
- **Learners per cell.** Name the propensity learner (H3), and the restricted censoring library
  that makes censoring-wrong wrong. With the default library, the main-terms Cox for censoring is
  correct in that cell.
- **Positivity per cell.** Check $\pi S_c(t_K^-) > c_n$ in the dependent-censoring cell at the
  75th percentile target.
- **Cost.** The 10 to 30 s per replicate omits the walk. Item 10, and the binned two-cause law
  ("several hundred steps", `test_hazard_survival_law.py:54`), suggest 50 to 300 accepted steps at
  $O(JnM)$ each, which is about 30 to 120 s at $n = 4{,}000$.
  - Cross-fitted cells multiply the Cox fits by the folds, and by the inner folds if nested.
  - At about 1,000 replicates, the $n = 4{,}000$ cells come to several CPU-days.
  - The pilot must time the walk and record the peak memory.

**M9. Default library selection by cross-validated partial likelihood (section 5).**
- **Problem.** The library mixes unstratified Cox models with `strata="treatment"`, and allows
  `StratifiedNelsonAalen`. Partial likelihoods over different risk sets cannot be compared: a
  stratified model's within-stratum risk sets are smaller, so its partial likelihood is higher.
  The selector then leans toward the stratified model whatever the fit. `concrete`'s two models
  are both unstratified.
- **Fix.** Keep the default library unstratified (treatment, main, interaction) so the
  cross-validated partial likelihood compares like with like. Refuse a library that mixes strata
  or a nonparametric learner until a comparable loss arrives: a binned full likelihood, or the
  item 13 Brier score in PR-G2.

## LOW

- **`concrete` code facts** that the comparator and section 4.2 should record:
  - the stop cutoff is $\hat\sigma/(3\sqrt n \log n)$ (`getEIC.R:108`), not (12);
  - $S = \exp(-\text{cumsum})$, floored at $10^{-12}$ (`doTmleUpdate.R`);
  - $F_j$ sums $\lambda_j S(t)$ rather than $S(t^-)$ (`getIC`);
  - `summarizeIC` adds the all-cause target (`Event = -1`) to the stop rule;
  - there is no $[0,1]$ check, $\epsilon$ is never regrown, and `MinNuisance` is a lower bound
    only.

  These explain the FINDINGS 7 differences. "Step control as `concrete`" should say what is kept.
- **`TimeToEvent(grid="continuous")`.** The field is typed `Sequence[float] | None`. A string is
  a `Sequence`, and today it raises `ValueError` at `tuple(float(g) for g in self.grid)`
  (`study.py:1585-1586`).
  - Type it `Sequence[float] | Literal["continuous"] | None`.
  - At construction, refuse `cluster`, `weights*`, `continuous_treatment`, `treatment_support`,
    `dose_atoms`, `eliminate`, `treatment_probabilities` and `censoring_probabilities`.
  - `prepare` and `_check_prepared` accept the new container.
- **Shared helpers.** `_event_causes` (`data.py:3665`) can be reused as it is. `_time_grid`
  (`data.py:3619`) mixes the positive-time check with the integer default grid, so factor the
  time check out.
- **Off-grid diagnostic (7.3).** Seed the 100 times from `random_state` so the record is
  reproducible.
- **Check 7.** A two-group Cox MLE has no closed form in a finite sample. Test instead:
  - the Newton root solves the score to $10^{-12}$;
  - the Hessian matches finite differences;
  - at $\beta = 0$ the Breslow baseline is Nelson-Aalen and the score is the log-rank
    $O - E$;
  - a small hand-computed tied example.

  Neither `lifelines` nor `sksurv` is in the venv (confirmed).
- **Band.** The binned engine bands every reported parameter jointly. Section 7.2 bands each
  (arm, cause) family and each RD separately. That is a choice, so state it, and make the gate
  match it.
- **Shared tables, from PR #618.** PR #618 (`git diff f22208d8^1 f22208d8 --stat`) touched:
  - `_summary/vocabulary.py` (`LONGITUDINAL_METHOD_NAMES`, `_SHORT_NAMES`) and `_support_rows.py`;
  - `tests/unit/test_estimator_contract.py` `BACKEND_ROUTES` (each new record or result class);
  - `tests/unit/test_serialization.py` field sets;
  - `tests/unit/test_longitudinal_repeats.py` `RESULT_SURFACE`;
  - the summary fixtures (`_record_readers.py`, `longitudinal_records.py`);
  - `tests/canonical/clause-bindings.csv`;
  - `tests/studies/evidence/registry.py` and `descriptions.py`, and `tests/studies/support_cases.py`;
  - the docs grid, evidence and index pages.

  A new package also needs the API docs page and object index,
  `tests/unit/test_documentation_api.py` if a class joins the task spine, and the study's module
  list for `test_study_provenance.py`.

## [confirm] answers

| item | finding |
| --- | --- |
| off-grid censoring | `from_time_to_event` raises `DataError` for a censoring time strictly between grid times and before the last (`data.py:1603-1615`). `grid=None` refuses any non-integer time (`data.py:3631-3640`). |
| container refusals factored | `_event_causes` yes. `_time_grid` partly (Low). The per-cause event check is inline (`data.py:1596-1602`). |
| `horizons` reach the engine | Yes, through `BackdoorMeanContrast.horizons` and then the engine's `horizons=` (`study.py:6331`). On a grid they name grid times (`estimator.py:6186`), but they are typed `int` (M6). |
| settings without meaning | See the M3 list. |
| `n_folds`, `g_bounds`, `max_iter` names | These names exist. Defaults are 10, `"auto"` (mapped to `(0.01, 1.0)`) and 20 (M3). |
| default treatment learner | Histogram gradient boosting, random forest and L1 logistic (`library.py:80-84`). Too slow and too flexible for in-sample use (H3). |
| `n_folds` default | 10. The selector should read `learner_folds` (default 5) instead. |
| saturated hazard `LTMLE` equals the NPMLE | Yes, under the conditions in M2 (E1, `test_hazard_survival_law.py:167`). |
| `simultaneous_bands` | It takes any `ParameterEstimate` mapping with `influence_curve`, `std_error`, `n` and `bounds` (`multiplier.py:519-600`). A logit band needs `bounds=(0, 1)` for a risk and `(-1, 1)` for a difference. |
| binned names | `risk_regimen[label @ t=node]`, `cif_regimen[label, cause @ t=node]`, `ate_regimen[a vs b(, cause) @ t=node]` (M6). |
| `lifelines` | Not installed. |
| peak memory | See H1. |
| `concrete` $\Sigma$ | No $\Sigma$ at all; Euclidean only (M4). |

## Open questions

1. **Own Cox fitter: agree.** The engine needs only Breslow cumulative hazards. The tie rule in H2
   needs control of the risk set that an outside fitter does not give. A survival extra would hold
   back scikit-learn: the venv floats at 1.9.1, and sksurv releases pin scikit-learn narrowly.
   The "0.28.0 on cp313" pin cannot be checked offline here, so drop the version or cite it. The
   duck-typed adapter must receive the H2-preprocessed censoring times.
2. **`grid="continuous"`: acceptable**, given the Low typing and construction-time refusals and a
   `TimeToEvent.continuous` property used at the M6 dispatch sites. A separate class would make
   the eight refusals structural, but it would split one data shape over two designs. Either
   works. The string keeps the move from binned to continuous to one argument.
3. **Scope trim: agree.** `rmst()` needs the risk EIF integrated over every $t \le \tau$, and no
   cell measures it. The full bootstrap refits the selector per resample and is unmeasured.
   `repeats > 1` belongs in the same refusal row.
4. **Counterfactual tilt: the note's reading is right** (verified to $10^{-13}$). `concrete`
   1.0.5 does not do this, and pytmle 0.6.0 does (M1).

## Verdict

**Not ready.**
- **Before code:** H1 to H3 (memory plan, tie rule, `"selected"` propensity), M3 (keywords) and
  M4 ($\Sigma$).
- **Before the checks are written:** M2.
- **Before the study declaration:** M1 and M8.
- **In the PR:** M5 to M7, M9 and the Low items.

The statistics in section 4 are sound once H2's risk-set rule is stated. The open work is in
the engine contract, the checks' witnesses and the study gates.
