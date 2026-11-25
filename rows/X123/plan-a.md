# X123 part (a): route engine-only options through the method objects (plan, rev 2)

Code row part. Base: cleverly-tmle `main` at `d30703e` (0.2.8). Every `file:line` below is at that
commit. No study is needed (section 5). One PR.

## Rev 2 changes

Review: `rows/X123/plan-a-review.md` (0 blockers, 2 majors, 9 minors, 5 nits). Coordinator
decisions: major 2 refuses `bootstrap_interval` on the baselines (the 2026-11-14 decision bars
extending them), IPSI keeps it; Q2 ships R10 with corrected text and keeps the estimand out of this
part; the reviewer's answers to Q1, Q3-Q5 are adopted.

| finding | fix |
| --- | --- |
| major 1, `ParametricGFormulaMethod` skips `super().__post_init__()` | it now calls `super().__post_init__()` first; R3, R6 (baselines), R9 and R13 are also raised in `_BaselineMethod.estimator_kwargs`, the path every route runs, and `variance`/`bootstrap_interval` stay in the kwargs so the engine refusals (E2, E3) are a backstop. Tests 3 and 4 parametrize over all three baseline methods; mutation control: without the `super()` call the `ParametricGFormulaMethod` construction test fails |
| major 2, BCa routed onto the baselines | E3 now refuses: `_Baseline.__init__` and `_BaselineMethod` refuse `bootstrap_interval != "percentile"` with R13 (`api_redirection` to LTMLE or SDR). Baselines dropped from the `bootstrap_interval` row. IPSI keeps it (named in its signature) |
| minor 3, E4 survival gate | dropped: both survival engines refuse any `survival_model != "hazard"` (`collaborative.py:1869-1870`, `drift.py:1750-1751`), so they already get `_UNMEASURED_ADVICE`. No `_draws_bootstrap` |
| minor 4, R8 reason | R8 and section 2 rewritten with the reviewer's reason (the mechanism term of Kennedy 2019, Theorem 2, which the policy-weighted recursion does not read) |
| minor 5, R6 baseline text | "ships for LTMLE (experimental)" |
| minor 6, R10 alternative | new text names the binned `result.rmst(d, tau)` and the full continuous call with arms, reference and the method's settings; test that the spelled call runs |
| minor 7, fold refusal on the study route | the longitudinal translation raises R14 itself when `variance == "policy_weighted"` and cross-fitting is on ("Pass cross_fit=False"); the docs BCa spelling uses `cross_fit=False`; test |
| minor 8, "no percentile inference" sentences | `estimator.py` IPSI docstring, `longitudinal-tmle.md` SDR/IPSI tables, `longitudinal.md:426` added to section 7; `sequential-baselines.md:124` stays true (baselines refuse BCa); `methods.py:2301-2302, 2718-2719` go to X124, which is editing those docstrings |
| minor 9, blind continuous witness | test 2 asserts on a sparse horizon where switched raises an SE above its IC SE in the default fit, and no estimate does in the routed fit |
| minor 10, two `max_memory_bytes` | R3 text and `Runtime` docstring say the curve's `targeting_curve(max_memory_bytes=)` is a separate keyword; test that it still binds |
| minor 11, IPSI BCa results | `study_ipsi_bca` sweep kind and `ipsi_bca_study` plot family |
| nits 1, 2, 4 | cites corrected (`survival/result.py:91-102`; `estimator.py:562-565`; `study.py:7144-7145`, `:7180`) |
| nit 3 | test 7 names `test_continuous_survival_memory.py:692`, `test_longitudinal_memory_guard.py:1381, 1383` |
| nit 5 | section 5 adds `few-cluster-floor-ltmle`; the continuous kind's twin is `continuous_survival+bootstrap` |

## 0. Sources read

- cleverly-tmle `CLAUDE.md`; `docs/architecture-invariants.md` (configuration groups,
  `:349-353`; "a normalized method declaration either changes the selected engine request or
  fails before that engine is constructed ... callers never have to catch `TypeError` or
  `ValueError`", `:456-462`); `docs/development/contributing.md` (notebook rows, `:97-121`).
- Plans: `rows/X123/scope.md`, `rows/X123/progress.md`, `guide/science.md`, `guide/studies.md`.
- Findings: UG-U6 (`rows/X109/reviews/ug-inventory.md:154-166`), MU1
  (`rows/X116/reviews/tr-longitudinal.md:139-151`), MP1 (`rows/X116/reviews/tr-other-methods.md:147-161`),
  LS-S2 (`rows/X120/reviews/ex-longitudinal-survival.md:69`, `:113-115`). All four re-checked
  against `d30703e` by reading and by probes (below); all confirmed.
- Code: `src/cleverly/methods.py` (groups `:431-874`, `SHORTCUTS` `:949-1023`,
  `_LONGITUDINAL_POINT_ONLY` `:1031-1046`, `TMLEMethod` `:1091-1362`, subclasses `:1376-2812`);
  `src/cleverly/survival/data.py` (`_READ` `:189-210`, `continuous_kwargs` `:214-307`);
  `src/cleverly/survival/engine.py:415-640` (`ContinuousSurvivalTMLE`); `src/cleverly/survival/result.py:91-102`
  (`MEASURED_DEFAULTS`); `src/cleverly/longitudinal/estimator.py` (`_SequentialEstimator`
  `:5173-5442`, `_validate_variance` `:5574-5626`, sparse-warning site `:6394-6414`, `LTMLE`
  `:9412-9545`, `SDR` `:9713-9800`, `IPSI` `:10004-10070`, `_Baseline` `:10187`, baseline
  constructor `:10278-10350`); `src/cleverly/longitudinal/collaborative.py:1608-1830`
  (`SurvivalCTMLE`); `src/cleverly/longitudinal/drift.py:1509-1730` (`SurvivalDRTMLE`);
  `src/cleverly/estimators/tmle.py:1251-1262, 1505, 1588-1646` (point `cluster_variance`);
  `src/cleverly/inference/cluster_jackknife.py:94-185`; `src/cleverly/inference/sparse.py:405-529`;
  `src/cleverly/study.py:6820-6860` (`_method`), `:6890-6905` (`_point_engine`), `:7045-7174`
  (continuous and longitudinal engines and the two memory-refusal spellers);
  `src/cleverly/longitudinal/hazard.py:2087-2139`; `src/cleverly/longitudinal/_memory_guard.py:1380-1400`;
  `src/cleverly/survival/_memory.py:595-620`; `src/cleverly/utils/memory.py:278-290`;
  `src/cleverly/_support.py:298-330` (`SupportKey`).
- Tests: `tests/unit/test_causal_study.py:1235-1270`, `tests/unit/test_sparse_influence.py:190-256`,
  `tests/unit/_capability_sweep_support.py:2413-2482, 2563-2846`, `tests/unit/test_plotting_result_matrix.py:1-100, 420-490`.
- Docs: `docs/user-guide/methods-learners.md:228-249`, `docs/user-guide/longitudinal.md:266, 436-470`,
  `docs/user-guide/survival.md:217-218, 594, 717`, `docs/technical-reference/longitudinal-tmle.md:2731-2800, 3241`,
  `docs/technical-reference/continuous-time-survival.md:533`, `docs/technical-reference/scope-and-refusals.md:646, 722`,
  `docs/technical-reference/method-evidence/continuous-survival-causes.md:91-121` (the factual-tilt controls).

### Probes run (venv, `d30703e`)

1. Engine construction with each option (`scratchpad/probe1.py`):
   - `LTMLE`, `SDR` accept `bootstrap_interval`, `variance`, `max_memory_bytes`; `LTMLE` alone
     takes `cluster_variance`; `SDR`, `IPSI`, the three baselines raise an untyped `TypeError` for it.
   - `IPSI` and the three baselines **accept** `bootstrap_interval="bca"` and
     `variance="policy_weighted"` although neither is in their signature: the keyword leaks
     through `**refused` to `_SequentialEstimator.__init__` (`estimator.py:5250, 5256`).
   - The baselines raise `TypeError` for `max_memory_bytes`. `SurvivalCTMLE` and `SurvivalDRTMLE`
     accept it through `**refused` into `LTMLE`, but run no memory guard (`_retention_guard = False`,
     `collaborative.py:1715`, `drift.py:1621`) and fit static arms only, so the hazard path limit
     (`estimator.py:6680-6689`) never runs: the value is accepted and read by nothing.
   - `SurvivalCTMLE`/`SurvivalDRTMLE` refuse BCa (they refuse every bootstrap), policy-weighted
     and the jackknife with typed `CapabilityError`s.
   - Point `TMLE` raises `TypeError` for `bootstrap_interval`, `variance`, `max_memory_bytes`, and a
     typed `CapabilityError` (`inference_gap`, X54) for `cluster_variance="jackknife"`: the
     registered measurement refuses both point families today (`cluster_jackknife.py:125-142`).
   - `ContinuousSurvivalTMLE` accepts all of its own options.
2. Fits (`scratchpad/probe2.py`, `probe3.py`, `make_longitudinal(n=200, seed=0, censoring=False)`):
   - `IPSI(..., variance="policy_weighted", n_folds=1, simultaneous=False)` **reports** SE 0.0621
     with `variance_source="policy_weighted"` against 0.0347 by default: a variance outside the
     derivation (section 2).
   - `SequentialGComputation(..., variance="policy_weighted")` reports
     `variance_source="influence_curve"`: the declaration is **silently ignored**.
   - BCa on `IPSI`, `SequentialGComputation` and `SequentialIPW` runs and reads `experimental`.

These leaks violate the invariant at `architecture-invariants.md:456-462` and are fixed in this
part (science.md, "Defects found along the way"). No registered study uses them: the only study of
`variance="policy_weighted"` fits `LTMLE` and `SDR` (`tests/studies/canonical_mtp_policy_variance.py:3-4, 152`).

## 1. Scope

### What ships

One new field per option, in the group that owns its concern, with a flat shortcut of the same
name in `SHORTCUTS` (so the invariant tested in `test_causal_study.py` holds: a shortcut named
like a field sets that field):

| field | group | values, default | reaches |
| --- | --- | --- | --- |
| `bootstrap_interval` | `Inference` | `"percentile"`, `"bca"`; `"percentile"` | `LTMLE`, `SDR`, `IPSI`, `ContinuousSurvivalTMLE` (the baselines refuse it, R13); `SurvivalCTMLE`/`SurvivalDRTMLE` (their own typed refusal of any bootstrap stands) |
| `variance` | `Inference` | `None`, `"influence_curve"`, `"policy_weighted"`, `"switched"`; `None` = the engine's default, as `simultaneous=None` already is | `LTMLE`, `SDR` (`"influence_curve"`, `"policy_weighted"`); `ContinuousSurvivalTMLE` (`"switched"`, `"influence_curve"`); `SurvivalCTMLE`/`SurvivalDRTMLE` (their typed policy-weighted refusal stands) |
| `cluster_variance` | `Inference` | `"influence_curve"`, `"jackknife"`; `"influence_curve"` | `LTMLE` (and its two survival subclasses, which refuse it typed), point `TMLE` and its subclasses `CTMLE`, `DRTMLE`, `AdaptiveIPTW` (each engine's own typed refusal stands: X54 for point TMLE, the R5 learner refusal for the index-regression engines) |
| `max_memory_bytes` | `Runtime` | positive int or `None`; `None` | `LTMLE`, `SDR`, `IPSI`, `ContinuousSurvivalTMLE` |
| `hazard_library` | `ModelSpec` | non-empty sequence of hazard learners or `None`; `None` | `ContinuousSurvivalTMLE` |
| `censoring_library` | `ModelSpec` | same | `ContinuousSurvivalTMLE` |
| `norm` | `Targeting` | `None`, `"covariance"`, `"variance"`, `"euclidean"`; `None` = engine default | `ContinuousSurvivalTMLE` |

Reasoning per option:

- `bootstrap_interval` and `cluster_variance` choose how an interval is built: `Inference`.
- `variance` chooses the variance of the reported intervals: `Inference`. One field serves both
  value sets because the engine keyword is the same and the advice texts already name
  `variance='policy_weighted'` (`sparse.py:433-441`). A value the selected engine does not take
  is refused by the translation (R5 below), never mapped to another value.
- `max_memory_bytes` is a resource budget that "sets how long a fit runs and never what it
  returns" (`engine.py:488-494`): `Runtime`, beside `n_jobs`.
- `hazard_library`, `censoring_library` are nuisance learners: `ModelSpec`. They are separate
  fields from `outcome_learner`/`censoring_learner` because they hold a different kind of object
  (a library of continuous-time hazard learners selected by cross-validation, default
  `cox.default_library()`, `survival/cox.py:679-687`), and folding one into the other would make
  one field mean two things.
- `norm` is the inner product of the continuous-time universal submodel (`engine.py:458-460`):
  `Targeting`.
- Default resolution: with `variance="policy_weighted"` and `simultaneous=None`, the longitudinal
  translation resolves `simultaneous` to `False`, because the policy-weighted fit defines each
  variance as a maximum that is not a covariance, so no band exists
  (`POLICY_VARIANCE_REFUSALS["simultaneous"]`, `estimator.py:562-565`). This follows the
  precedent of `CollaborativeTMLEMethod`, which resolves `simultaneous=None` to `False` on an
  engine with no band (`methods.py:1716-1719`). An explicit `simultaneous=True` passes and meets
  the engine's typed refusal.

Engine fixes that ship with the routing (defects from the probes):

- E1. `IPSI` refuses `variance` other than `"influence_curve"` (typed `CapabilityError`, text R8).
- E2. The baselines (`_Baseline` and so `SequentialGComputation`, `SequentialIPW`,
  `ParametricGFormula`) refuse `variance` other than `"influence_curve"` (text R9).
- E3. `IPSI` names `bootstrap_interval` in its signature and docstring. Behaviour is unchanged
  (it already runs through `_attach_bootstrap`); the label stays `experimental` (no row lists
  `bootstrap_bca` for IPSI, `_support_rows.py:5709-5712, 6049`). The baselines refuse
  `bootstrap_interval != "percentile"` with R13 (2026-11-14 decision: no new work extends a
  non-TMLE estimator; their docstrings say the draws report a bootstrap sd only,
  `estimator.py:10456-10457`).
- E4. The sparse warning's advice (`sparse.py:405-417`) names a call that works on the route it
  fired from. After the routing, `n_bootstrap=` and `bootstrap_interval=` are flat keywords of
  `estimate()` (on a named method and on a method object, `study.py:6848, 6860`) and engine
  keywords of `LTMLE` and `SDR`, the only engines that fire it (`estimator.py:6396`). The text gains
  the method-object spelling. (Rev 1's survival-engine gate is dropped: both engines refuse any
  survival model other than the hazard model, so they already get `_UNMEASURED_ADVICE`.)
- E5. Memory refusal texts become route-neutral, and the two study-side spellers that rewrite them
  into a direct engine call (`study.py:7054-7129`) are deleted, because the study now has the
  setting. `hazard.py:2138` ("pass LTMLE(max_memory_bytes=...)"), `_memory_guard.py:1390`
  ("Pass {name}(max_memory_bytes=...)"), `survival/_memory.py:614-617` ("Pass max_memory_bytes= to
  ContinuousSurvivalTMLE") become: `Pass max_memory_bytes= a value above {x} (an argument of
  {name}, and a keyword of estimate() or a field of Runtime on a study)`, with the continuous and
  hazard texts worded the same way.
- E6. A module-level table `ENGINE_ONLY: Mapping[str, Refusal]` in `methods.py`, read by
  `with_overrides` before the generic "unsupported tmle option(s)" error, so a keyword that exists
  on an engine but has no method field gets its own typed refusal (R10, R11).

### What is refused (exact text)

All are raised before any learner fits. Code constants live in `methods.py` beside
`_POINT_RATIO_TRIM` (`:1050-1058`) unless stated. Each `Refusal` is
`Refusal(reason, condition, alternative=..., roadmap=...)`.

- **R1** `_POINT_VARIANCE`, `api_redirection`, raised by `TMLEMethod.estimator_kwargs()` (point):
  condition "variance= chooses the variance of a longitudinal fit ('influence_curve' or
  'policy_weighted') or of the continuous-time TMLE ('switched' or 'influence_curve'). A
  point-treatment fit reports the influence-curve variance and takes no variance choice.";
  alternative "Remove it, or declare the point treatment as a one-node LongitudinalTreatment for
  variance='policy_weighted'."
- **R2** `_POINT_BOOTSTRAP_INTERVAL`, `api_redirection`, point translation, when
  `bootstrap_interval != "percentile"`: condition "bootstrap_interval='bca' reads the
  bias-corrected and accelerated interval from the full-refit bootstrap of a longitudinal or
  continuous-time fit. The point-treatment TMLE's bootstrap reports the percentile interval
  only."; alternative "Remove it, or declare the point treatment as a one-node
  LongitudinalTreatment."
- **R3** `memory_budget_refusal(estimator)`, `invalid_declaration`, when
  `max_memory_bytes is not None` on a route with no guard: the point translation (`"a
  point-treatment fit"`), `_BaselineMethod.estimator_kwargs` (`"the sequential g-computation, IPW
  and parametric g-formula baselines"`), and the longitudinal branches of
  `CollaborativeTMLEMethod`/`DRTMLEMethod` (`"SurvivalCTMLE"`, `"SurvivalDRTMLE"`): condition
  "max_memory_bytes= is the budget of the memory guard of the LTMLE, SDR and IPSI fits and of the
  continuous-time TMLE. {estimator} runs no memory guard, so the setting would change nothing.
  The max_memory_bytes= keyword of targeting_curve() is a separate budget for the curve.";
  alternative "Remove it." The two survival engines also stop accepting the keyword through
  `**refused` (they raise the same refusal at construction), since they read nothing from it.
- **R4** `_CONTINUOUS_ONLY`, `invalid_declaration`, from `TMLEMethod.estimator_kwargs` on both
  point and binned longitudinal branches when `hazard_library`, `censoring_library` or `norm` is
  set: condition "hazard_library=, censoring_library= and norm= configure the continuous-time
  one-step TMLE of TimeToEvent(grid='continuous'). This fit regresses with outcome_learner= and
  censoring_learner= and fits no universal submodel: {names}."; alternative "Remove them, or
  declare TimeToEvent(grid='continuous')." Implemented as a tuple `_CONTINUOUS_ONLY` beside
  `_LONGITUDINAL_POINT_ONLY`, so the subclasses that call `TMLEMethod.estimator_kwargs` inherit
  it. `EPMethod` meets its existing targeting refusal for `norm` first (`methods.py:1472-1484`),
  and `AdaptiveTMLEMethod` its `ATMLE_FIELDS` allow-list; both are fine.
- **R5** value mismatch of `variance`, `invalid_declaration`:
  binned longitudinal translation with `"switched"`: condition "variance='switched' raises the
  continuous-time TMLE's variance to the predictable variation of its martingale part where the
  curve is sparse. A binned longitudinal fit takes variance='influence_curve' or
  'policy_weighted'."; alternative "Use variance='policy_weighted' for a modified treatment
  policy, or declare TimeToEvent(grid='continuous')." Continuous translation with
  `"policy_weighted"`: condition "variance='policy_weighted' reads a modified treatment policy's
  density ratio at each row's policy dose, and the continuous-time TMLE contrasts two static
  arms. It takes variance='switched' (the default) or 'influence_curve'."; no alternative needed.
- **R6** `cluster_variance="jackknife"` on single-route longitudinal methods, raised in
  `__post_init__` (construction) with the engine's own texts so both layers name one reason:
  `SDRMethod`: `jackknife_learner_refusal("the SDR recursion, whose pseudo-outcomes are not a
  GLM's")`; `IPSIMethod`: `jackknife_learner_refusal("an incremental propensity-score
  intervention")` (the strings of `estimator.py:5422-5425`; lift them to named constants in
  `cluster_jackknife.py` and use them in both places). Baselines (`_BaselineMethod.__post_init__`),
  `inference_gap`: condition "cluster_variance='jackknife' ships for LTMLE (experimental). The
  sequential g-computation, IPW and parametric g-formula baselines report the cluster-robust
  influence-curve variance only."; alternative "Use cluster_variance='influence_curve', or fit
  method='tmle'." On the continuous route the allow-list refusal (R7) covers it.
- **R7** the continuous route's allow-list refusal (`survival/data.py:257-262`) keeps its form and
  its text lists what is now read: "the one-step continuous-time TMLE reads cross_fit, n_folds,
  learner_folds, treatment_learner, hazard_library, censoring_library, g_bounds, max_iter,
  step_size, tol, norm, alpha, variance, the band settings, n_bootstrap, bootstrap_interval and the
  runtime settings only". Give it `reason=RefusalReason.INVALID_DECLARATION` (it has none today).
- **R8** E1, `IPSI`, `inference_gap`, `CapabilityError` at construction: condition
  "variance='policy_weighted' computes the variance of an influence curve made of node residuals
  weighted by the policy ratio. IPSI's influence function (Kennedy 2019, Theorem 2) adds a term for
  the estimated treatment mechanism, which that computation does not read, so no policy-weighted
  variance is derived for it."; alternative "Use the default variance
  (variance='influence_curve')." `IPSIMethod` raises the same refusal at construction.
- **R9** E2, baselines, `invalid_declaration`, at construction: condition
  "variance='policy_weighted' is the variance of the targeted LTMLE and SDR fits. The sequential
  g-computation, IPW and parametric g-formula baselines report their own variance, and would
  ignore the setting."; alternative "Remove it, or fit LTMLE or SDR." `_BaselineMethod` raises it
  at construction and in `estimator_kwargs`.
- **R13** baselines, `bootstrap_interval="bca"`, `api_redirection`, in `_Baseline.__init__`,
  `_BaselineMethod.__post_init__` and `_BaselineMethod.estimator_kwargs`: condition
  "bootstrap_interval='bca' asks for the bias-corrected and accelerated bootstrap interval. The
  sequential g-computation, IPW and parametric g-formula baselines report a bootstrap standard
  deviation only."; alternative "Fit LTMLE or SDR (method='tmle' or method='sdr') for the BCa
  interval."
- **R14** policy-weighted variance with cross-fitting on the study route, `api_redirection`, from the
  longitudinal translation when `variance == "policy_weighted"` and `cross_fitting.enabled`:
  condition "the policy-weighted variance needs fold-wise variance regressions, which no registered
  study measures."; alternative "Pass cross_fit=False (n_folds=1 on the engine)." (Same reason as
  `POLICY_VARIANCE_REFUSALS["n_folds"]`, spelled for the method route.)
- **R10** `ENGINE_ONLY["restricted_horizons"]`, `api_redirection`: condition
  "restricted_horizons= adds the restricted mean time lost to each cause, and its differences, to
  the targets the continuous-time walk solves. It declares targets, not a method setting, and no
  CausalStudy estimand declares a restricted mean yet."; alternative "On a binned grid, read
  result.rmst(d, tau) from horizons. With exact times, fit
  cleverly.survival.ContinuousSurvivalTMLE(horizons, restricted_horizons=(tau,), arms=...,
  reference=..., plus the method's settings).fit_data(study.data), and read result.rmst(tau) or
  result.rmtl(tau)." (A restricted-mean estimand is put to Eric separately and is not in this part.)
- **R11** `ENGINE_ONLY["tilt"]`, `invalid_declaration`: condition "tilt='factual' reproduces the
  concrete 1.0.5 update, which tilts only each unit's received arm. That update loses the double
  robustness of the walk: the factual-tilt controls of the continuous-survival-causes study stay
  biased when the event hazards are wrong. It exists as a mutation control, and no method object
  carries it."
- **R12** `Inference.__post_init__` and `Runtime.__post_init__`, `invalid_declaration`
  `MethodConfigurationError` (never `ValueError`, per the invariant): a value outside each domain
  ("bootstrap_interval must be 'percentile' or 'bca'; got ..."; the same for `variance`,
  `cluster_variance`); `bootstrap_interval="bca"` with `n_bootstrap=0` ("bootstrap_interval='bca'
  names an interval of the full-refit bootstrap, and n_bootstrap=0 runs none. Set n_bootstrap= too,
  such as n_bootstrap=199."); `cluster_variance="jackknife"` with `n_bootstrap` or with
  `variance="policy_weighted"` (the engines' text: "cluster_variance='jackknife' and {other} both
  replace the influence-curve variance, so the fit would report two variances for one interval.",
  alternative "Choose one variance: the default variance= and n_bootstrap=0, or
  cluster_variance='influence_curve'."). `Runtime` runs `check_max_memory_bytes`
  (`utils/memory.py`, raises `DataError`, a `CleverlyError`). `ModelSpec.__post_init__` refuses an
  empty library ("hazard_library= holds at least one hazard learner; None takes the default
  library"), since the engine silently replaces an empty one by the default
  (`engine.py:613-616`), and stores each library as a tuple.

Engine refusals that stand and are now reached through the method route: X54 point jackknife
(`cluster_jackknife.py:125-142`); the R5 learner refusal of `DRTMLE`, `CTMLE`, `AdaptiveIPTW`
(`tmle.py:1588-1614`) and of `SurvivalCTMLE`/`SurvivalDRTMLE`; the policy-weighted refusals
(`estimator.py:545-...`, n_folds, repeats, clusters, survival, censoring, weights, msm, band,
bootstrap, ratio_trim); the bootstrap refusal of `SurvivalCTMLE`/`SurvivalDRTMLE`; the jackknife
truncation-curve refusal (`cluster_jackknife.py:175-185`, F28).

### Out of scope

- BCa on the point TMLE engine (R2 refuses it; Q3).
- A restricted-mean estimand on the study route (R10 redirects; Q2).
- The documentation items that only describe options (MU1's table rows, MP1's settings table):
  they belong to X116's docs items. This part changes only the sentences that state a route the
  code now changes (section 7).
- The notebook prose of LS-S2 (X120 LS-P2 owns the cell).

## 2. Theory

No new estimand, identification, influence curve or interval. Each routed option builds the same
engine with the same arguments that a direct engine call builds, so every interval this part makes
reachable keeps its existing estimand, conditions, influence curve and remainder:

- `bootstrap_interval="bca"`: Efron's BCa interval from the full-refit replicates, with the
  acceleration read from the estimate's influence curve (`engine.py:519-522`,
  `inference/bootstrap.py:308-360`). On `LTMLE` it is `supported` only where a long-horizon row
  lists `bootstrap_bca`; elsewhere `experimental` (`longitudinal.md:441`).
- `variance="policy_weighted"`: $\hat\sigma^2=\max(\hat\sigma^2_{IC},\hat\sigma^2_{pw})$ for the
  LTMLE/SDR EIF of a modified treatment policy (`longitudinal-tmle.md:2731-2775`). Because
  $\hat\sigma\ge\hat\sigma_{IC}$ in every sample, the interval contains the default one. The
  derivation applies the change of measure at the policy dose $A^d_t=d_t(A_t,H_t)$ to the residuals
  of the iterated-mean EIF, and computes the variance of $b+\sum_t\omega_t e_t$
  (`policy_variance.py:7-33`). IPSI's influence function (Kennedy 2019, Theorem 2) adds a term for
  the estimated treatment mechanism (`ipsi.py:29-40`), which that recursion does not read, so the
  derivation does not cover it: R8. Its max with the IC variance would still contain the IPSI default interval,
  so the leak was conservative rather than wrong in direction, but it reported a quantity no source
  defines, under a name that claims the LTMLE/SDR derivation. Refusal is the honest choice.
- `cluster_variance="jackknife"`: the delete-one-cluster jackknife (`cluster_jackknife.py`), first-order
  equivalent to the IC variance for GLM nuisances (R5 learner condition), `experimental` on `LTMLE`
  (`estimator.py:9370-9379`) and refused on point TMLE (X54).
- `variance="switched"`, `norm`, `hazard_library`, `censoring_library`: the continuous-time one-step
  TMLE of Rytgaard and van der Laan (2024); every `norm` solves the same efficient score equations at
  convergence, so it changes the path of the walk and not the estimand or the first-order
  expansion. `MEASURED_DEFAULTS` (`result.py:91-102`) and `_default_nuisances`
  (`engine.py:618-620`) already make any non-default setting read `experimental`.
- `max_memory_bytes`: changes no output (`engine.py:488-494`; `estimator.py:9380-9404`).
- `tilt="factual"`: not a user option (R11). It changes the estimator: it drops the counterfactual
  arm's tilt, so the walk no longer solves the counterfactual score, and under wrong event hazards
  the estimate is biased (bias 0.0458 to 0.0485 against a margin of 0.0041,
  `continuous-survival-causes.md:91`).

**Linear-remainder verdict.** Not of the flagged form. No routed option fits a reduced regression
or mechanism on an estimated index. The only shipped estimators with that form are the DR-TMLE
reductions (`DRTMLE`, `SurvivalDRTMLE`) and adaptive IPTW, and their engines already refuse the
jackknife ("fitted on an estimated index", `tmle.py:1589-1595`), every bootstrap, and the
policy-weighted variance (probe 1). This part adds no interval, so no withholding status and no
non-H1 cell are needed.

## 3. Code

`src/cleverly/methods.py`:

- `ModelSpec` (`:506-538`): add `hazard_library: tuple[Any, ...] | None = None` and
  `censoring_library: tuple[Any, ...] | None = None` with numpydoc entries; `__post_init__`
  normalizes to tuples and refuses empty ones (R12).
- `Targeting` (`:753-775`): add `norm: Literal["covariance", "variance", "euclidean"] | None = None`;
  validate the domain in `__post_init__` with `MethodConfigurationError`.
- `Inference` (`:833-842`): add `variance`, `cluster_variance`, `bootstrap_interval`; add
  `__post_init__` (R12). Document each with the routes that take it, and link
  `docs/technical-reference/inference.md` for labels rather than listing them.
- `Runtime` (`:871-874`): add `max_memory_bytes: int | None = None`; `__post_init__` runs
  `check_max_memory_bytes`.
- `SHORTCUTS` (`:949-1023`): add the seven same-name shortcuts.
- `ENGINE_ONLY` (new, after `SHORTCUTS`): `{"restricted_horizons": R10, "tilt": R11}`.
  `with_overrides` (`:1180-1228`): before the generic error, raise
  `MethodConfigurationError.from_refusal(ENGINE_ONLY[name])` for the first unknown name in the
  table. Update the generic alternative to "Study-design roles belong on the design; see
  cleverly.methods.ENGINE_ONLY for the engine settings no method object carries." (Exact wording
  passes the prose check.)
- `_CONTINUOUS_ONLY` (new): `(("models","hazard_library","hazard_library"),
  ("models","censoring_library","censoring_library"), ("targeting","norm","norm"))`.
- `TMLEMethod.estimator_kwargs` (`:1230-1362`):
  - both branches: R4 via `_CONTINUOUS_ONLY`;
  - longitudinal branch: add `bootstrap_interval`, `cluster_variance`, `max_memory_bytes`, and
    `variance` (`"influence_curve"` when `None`; R5 for `"switched"`); resolve
    `simultaneous=None` to `False` when `variance == "policy_weighted"`;
  - point branch: R1 (any non-`None` variance), R2, R3; add `cluster_variance` to the point
    `common.update` (every point engine is `TMLE` or a subclass, which takes it, `tmle.py:1505`;
    `EPEstimator` forwards `tmle_kwargs` to `TMLE`, `ep.py:1432-1440`, and `EPMethod` refuses any
    non-default `Inference` first, `methods.py:1468-1471`).
- `CollaborativeTMLEMethod.estimator_kwargs` and `DRTMLEMethod.estimator_kwargs` longitudinal
  branches (`:1712-1740`, `:1876-1896`): R3 for `max_memory_bytes`; drop the key from the kwargs
  they build (the engine gets nothing it would ignore).
- `SDRMethod` (`:2279-2388`): add `__post_init__` with R6; `estimator_kwargs` deletes
  `cluster_variance` from the inherited kwargs (the engine has no such parameter) after the
  refusal has guaranteed the default.
- `_BaselineMethod` (`:2391-2464`): `__post_init__` and `estimator_kwargs` both raise R6
  (baselines), R9, R13 and R3 (a check in `estimator_kwargs` is the one every route runs);
  `estimator_kwargs` then deletes `cluster_variance` and `max_memory_bytes` (the engines have no
  such parameter) and keeps `variance` and `bootstrap_interval`, so the engine refusals (E2, R13 in
  `_Baseline.__init__`) are a backstop.
- `ParametricGFormulaMethod.__post_init__` (`:2660-2662`): call `super().__post_init__()` first
  (it skips it today, so it also skips the cross-fit policy refusal).
- `IPSIMethod` (`:2695-2812`): `__post_init__` with R6 (IPSI) and R8; `estimator_kwargs` deletes
  `cluster_variance` and `variance`, keeps `bootstrap_interval` and `max_memory_bytes`.
- `AdaptiveIPTWMethod`, `AdaptiveTMLEMethod`, `EPMethod`: no change beyond what they inherit
  (point translation, `ATMLE_FIELDS` allow-list, EP's inference refusal). `EPMethod` meets R3 from
  the point translation for `max_memory_bytes`; add a test.

`src/cleverly/survival/data.py`:

- `_READ` (`:189-210`): add `("inference","bootstrap_interval")`, `("inference","variance")`,
  `("runtime","max_memory_bytes")`, `("models","hazard_library")`, `("models","censoring_library")`,
  `("targeting","norm")`.
- `continuous_kwargs` (`:214-307`): pass `bootstrap_interval`, `max_memory_bytes`,
  `hazard_library`, `censoring_library`; pass `variance` and `norm` only when not `None`; R5 for
  `"policy_weighted"`; R7 text. Update its docstring Notes.

`src/cleverly/longitudinal/estimator.py`:

- `IPSI.__init__` (`:10004-10070`): name `bootstrap_interval` and pass it on (E3); take
  `variance: str = "influence_curve"` and raise R8 for anything else (E1). Docstring entries for
  both.
- Baseline constructors (`:10278-10350` and the `ParametricGFormula` one at `:10999`): refuse
  `variance` other than `"influence_curve"` with R9 (E2) and `bootstrap_interval` other than
  `"percentile"` with R13, placed where the other baseline refusals are (`:10308-10320`).
- The IPSI engine docstring (`:9950-9951`, "no percentile inference") states what the code does:
  the percentile interval with the fit's label, BCa experimental.

`src/cleverly/longitudinal/collaborative.py`, `drift.py`: refuse `max_memory_bytes` in `**refused`
with R3 (they read nothing from it).

`src/cleverly/inference/sparse.py` (`:405-417`): `_IN_SAMPLE_ADVICE` becomes "Refit with
n_bootstrap=199, bootstrap_interval='bca' (Inference(n_bootstrap=199, bootstrap_interval='bca') on
a method object) for an interval that reads the skew, and see result.diagnostics.influence(). The
BCa interval is experimental until a registered study measures it."; `_PERCENTILE_ADVICE` gains
"(Inference(bootstrap_interval='bca') on a method object)". `_POLICY_VARIANCE_ADVICE` already
names a keyword that now works on both routes; add "(Inference(variance='policy_weighted',
simultaneous=False) on a method object)". Update the `warn_sparse_influence` docstring.

`src/cleverly/study.py`: delete `_spelled_memory_refusal` and `_spelled_longitudinal_memory_refusal`
(`:7054-7130`) and their `with` sites (`:6665`, `:6668`, `:7051`, `:7180`) and the `planned_fits` sites that use
them (grep `_spelled_`); delete `settings["variance"] = engine.variance` in `_continuous_engine`
(`:7144-7145`), which only fed the speller.

Memory texts (E5): `longitudinal/hazard.py:2137-2138`, `longitudinal/_memory_guard.py:1390`,
`survival/_memory.py:614-617`.

`src/cleverly/inference/cluster_jackknife.py`: named constants for the SDR and IPSI jackknife
reasons (R6), used by `estimator.py:5422-5425` and `methods.py`.

## 4. Tests

All in the fast tier. Small fits use GLM learners and `n` of 200 to 600, like the existing tests
cited. Every routing test uses a non-default value, because a default value cannot show that the
translation reached the engine.

New file `tests/unit/test_method_engine_options.py`:

1. **Routing, per option and engine** (parametrized): `TMLEMethod().with_overrides(<opt>=<non-default>)`
   gives `estimator_kwargs(...)[opt] == value`, and the engine the study builds
   (`IdentifiedEffect._longitudinal_engine`, `_continuous_engine`, `_point_engine`) has the
   attribute set (`bootstrap_interval`, `variance`, `cluster_variance`, `max_memory_bytes`,
   `hazard_library`, `censoring_library`, `norm`). Same for `SDRMethod`, `IPSIMethod`, baselines
   where the option routes. Mutation control: monkeypatch the translation to drop one key and
   assert the parametrized test fails (one meta-test, as `test_causal_study.py` does for shortcuts).
2. **Route parity, nonzero witnesses** (study route against the direct engine on the same data and
   seed; compare `psi`, `std_error`, `ci`, `variance_source`, `bootstrap.interval`, `bootstrap.ci`,
   `jackknife`, `support.label`, `support.row`):
   - BCa: the `tests/unit/test_sparse_influence.py:_fit` law via a `LongitudinalTreatment` study
     with `n_folds=1, n_bootstrap=19, bootstrap_interval="bca"`. Witness: the BCa limits differ from
     the percentile limits of the same replicates by more than a named floor (else a dropped key
     would pass).
   - policy-weighted: the two-node pricing law of `tests/unit/test_policy_variance.py:78-110`
     (`mtp_pricing_common`, exact ratio, `n_folds=1`, `ratio="classifier"`), declared as a
     `LongitudinalTreatment` study, at a smaller `n` than its `N = 2000` if the witness holds
     there. Witness: at least one estimate has
     `variance_source == "policy_weighted"` (else the max collapses to the IC and the test is blind).
     Also: `simultaneous=None` resolves to `False`; explicit `simultaneous=True` raises the engine's
     typed refusal.
   - jackknife: the `fit_ltmle_jackknife` law (`_capability_sweep_support.py:1472-1499`) through a
     clustered `LongitudinalTreatment` study. Witness: jackknife SE differs from the IC SE.
   - continuous: `TimeToEvent(grid="continuous")` study with `hazard_library=(CoxHazard("main"),)`,
     `censoring_library=(CoxHazard("treatment"),)`, `norm="euclidean"`, `variance="influence_curve"`,
     `n_bootstrap=20, bootstrap_interval="bca"`, `max_memory_bytes=<small but sufficient>`. Witnesses:
     each of `norm` and `hazard_library` moves at least one estimate relative to the default fit on
     the same draw; for `variance="influence_curve"`, pick a draw and horizon whose IC-variance
     relative SD exceeds 0.125, assert the default (switched) fit has an estimate whose SE exceeds
     its IC SE and the routed fit has none; `max_memory_bytes` leaves the result bit-identical (the engine's
     promise) while a too-small budget on the study raises `ContinuousSurvivalMemoryError` whose
     text says `max_memory_bytes={budget}` (not "the memory available now").
   - LTMLE memory: a too-small `Runtime(max_memory_bytes=...)` raises `LongitudinalMemoryError`
     with "which max_memory_bytes sets"; `planned_fits` raises the same.
3. **Refusals before any learner** (each R1-R14; baseline cases parametrized over
   `GComputationMethod`, `IPWMethod`, `ParametricGFormulaMethod`, with a mutation control that
   removes the `super().__post_init__()` call of `ParametricGFormulaMethod` and expects the test to
   fail; R14 on the study route with defaults plus `variance="policy_weighted"` names
   `cross_fit=False`; the R10 binned and continuous spellings run; `targeting_curve(...,
   max_memory_bytes=X)` still binds the curve's budget and raises no R3): a sentinel learner whose `fit` raises proves the
   refusal fires first; assert reason code and the condition text. Includes `EPMethod` with
   `max_memory_bytes` (R3), `AdaptiveTMLEMethod` with each new field (allow-list), and
   `with_overrides(restricted_horizons=..., tilt=...)` (R10, R11). Mutation control for R5: a
   translation that maps `"switched"` to `"influence_curve"` must fail the test (assert the raise,
   not the value).
4. **Engine fixes**: `IPSI(..., variance="policy_weighted")` and each baseline raise R8/R9 at
   construction (the probe-2 fits become refusals); each baseline raises R13 for BCa; `IPSI` lists
   `bootstrap_interval` in `inspect.signature`; a BCa `IPSI` fit reads `experimental`.
5. **Sparse advice runs on its route**: the study twin of `test_sparse_influence.py:205`. Fit
   through `TMLEMethod` with `cross_fit=False`, capture the warning, extract the advised keywords,
   refit with `effect.estimate(method, n_bootstrap=199 -> 19 for speed, bootstrap_interval="bca")`
   and with `Inference(...)` on a method object; the refit succeeds and does not re-warn
   (`test_a_bca_bootstrap_fit_does_not_warn` behaviour). Mutation control: with
   `bootstrap_interval` removed from `SHORTCUTS` the refit raises.
6. **Engine reach** (prevents the UG-U6 drift returning): for `TMLE`, `LTMLE`, `SDR`, `IPSI`,
   `ContinuousSurvivalTMLE`, every `inspect.signature` parameter is one of: a key of the matching
   translation, a design or estimand argument the study sets (an explicit per-engine tuple:
   `regimens, reference, horizons, msm, arms, causes, estimands, interventions, learned_rule,
   policies, incremental, effect_modification, family`), or a key of `ENGINE_ONLY`.
7. Update `test_causal_study.py` shortcut invariants for the seven new shortcuts, and
   `tests/unit/test_continuous_survival_memory.py` and `tests/unit/test_longitudinal_memory_guard.py`,
   which assert the deleted spelled-call text (`test_continuous_survival_memory.py:692`,
   `test_longitudinal_memory_guard.py:1381, 1383`).

## 5. Studies

None. The new route constructs the same engine with the same arguments as the engine route, and
the support label is computed by the engine from `SupportKey` (`_support.py:298-330`), which reads
the engine configuration and the data, not the route. Existing registered evidence therefore
covers each option on the new route exactly as it covers it on the engine route:
`mtp-policy-variance` (LTMLE, SDR), the long-horizon BCa rows, `few-cluster-floor-tmle` (point
jackknife refusals), `few-cluster-floor-ltmle` (the LTMLE jackknife, left `experimental`,
`_support_rows.py:7030`) and the continuous-survival studies (`continuous-survival-variance`,
`-causes`, `-functionals`). Test 2 witnesses the parity for every option, including the label.

The engine fixes E1 and E2 turn outputs into refusals; no registered study fits them (section 0).
E3 refuses on paths no study fits; E4 changes advice text only. E5 changes refusal text only. No result-determining change, so no
regeneration; the edited modules are not in any study manifest's gated hashes. CPU budget: 0.

## 6. Plots and assessment

Every result this part makes reachable is the same result class, with the same configuration
fields, as an existing engine-route result; plots and assessment operations read the result, not
the route. Each entry below is therefore unchanged, and the new kinds pin that.

New capability-sweep kinds (`tests/unit/_capability_sweep_support.py` `KINDS`, `:2581`), each a
study-route fit whose row snapshot must equal its engine twin's:

| kind | builder | rows (snapshot taken at implementation, expected equal to twin) | engine twin |
| --- | --- | --- | --- |
| `study_ltmle_bca` | `TMLEMethod`, `n_folds=1`, `n_bootstrap=19`, `bootstrap_interval="bca"` | `*_READ, *_POINT` | none today: also add `ltmle_bca` engine kind |
| `study_ltmle_policy_weighted` | `TMLEMethod`, `cross_fit=False`, `variance="policy_weighted"` on the pricing law of test 2 | `*_READ, "refute"`; `truncation_curve` as the engine twin answers (the replay reads the policy matrix, `estimator.py:11560-11569`) | add `ltmle_policy_weighted` engine kind |
| `study_ltmle_jackknife` | `Inference(cluster_variance="jackknife")` | `*_READ, "refute"` (truncation refused, F28) | `ltmle_jackknife_cross_fitted` |
| `study_continuous_survival_settings` | the continuous study of test 2 | `*_READ, *_POINT, "evalue"` | `continuous_survival+bootstrap` |
| `study_ipsi_bca` | `IPSIMethod`, `n_folds=1`, `n_bootstrap=19`, `bootstrap_interval="bca"` | `"nuisance_models", "support", *_POINT` as the `ipsi` kind | `ipsi` |

Plot matrix (`tests/unit/test_plotting_result_matrix.py` `FAMILIES`/`EXPECTED`, `:420-490`): add
families `ltmle_bca_study`, `ltmle_policy_weighted_study`, `continuous_survival_settings_study`,
`ipsi_bca_study` (`bootstrap` draws, `repeats` refuses),
and pin every plot in `PLOTS` (`forest`, `curve`, `influence`, `overlap`, `weights`, `balance`,
`learners`, `calibration`, `repeats`, `bootstrap`). Expected: `bootstrap` draws for the BCa family
(it has replicates); `repeats` refuses (one split); the policy-weighted family's band-drawing cells
refuse as `simultaneous_bands()` does on that fit (`estimator.py:562-565`); `influence`
draws and notes that the curve does not carry the reported variance where `variance_source` says
so. Each cell is pinned from a run and must equal the engine twin's cell where a twin family
exists (`ltmle_jackknife` for the jackknife, `continuous_survival` for the continuous settings);
a difference is a bug, not a pin. No study-route jackknife family is added: its result equals
`ltmle_jackknife`'s, and test 2 compares them.

Other inputs (`sensitivity`, `confounding`, `targeting`, `zipper`) take objects this part does not
change: unchanged. Refutation, validation and sensitivity operations (`refute`, `truncation_curve`,
`simulated_confounding`, `evalue`, the omitted-variable bounds, `benchmark`, `covariate_balance`,
`assessment.report`/`run_all`, `diagnostics.influence`, `planned_fits`): unchanged in behaviour,
since each reads the result configuration (`_summary.py:1064`, `cluster_jackknife.py:175-185`,
`estimator.py:11568`); the kinds above pin them. The refusals R1-R12 add no assessment row.

## 7. Docs

Follow `CLAUDE.md` "Documentation writing"; run `python -m tests.prose`, judge each finding,
`python -m tests.prose --update`, record `accepted:` reasons in `tests/prose-report.md`; `nox -s
docs`. Facts about labels and refusals are linked to their owner pages, not copied.

- API docstrings (numpydoc, `name : type`): `ModelSpec`, `Targeting`, `Inference`, `Runtime` (new
  fields under `Parameters`; each says which routes read it and links the engine class);
  `TMLEMethod.with_overrides` Notes (engine-only names and `ENGINE_ONLY`); `continuous_kwargs`
  Notes; `IPSI` and baseline `bootstrap_interval`/`variance` entries; `SHORTCUTS` comment;
  `warn_sparse_influence`. Doctest examples for `Inference` stay minimal (a `bootstrap_interval`
  line); no fit in a doctest.
- `docs/user-guide/methods-learners.md` "Immutable configuration" (`:228-249`, UG-U6): one short
  paragraph after the example saying the groups also carry the interval, variance, memory and
  continuous-time settings, with the route each reaches, and that two engine settings stay on the
  engine (`restricted_horizons`, a target; `tilt`, a test control). Data-scientist page: define
  each term in plain words, lead with what the code does.
- `docs/user-guide/longitudinal.md:451-452`: replace "Pass these options to LTMLE or SDR. The
  CausalStudy.estimate route does not accept bootstrap_interval." with the study spelling
  (`effect.estimate(method="tmle", cross_fit=False, n_bootstrap=..., bootstrap_interval="bca")`; the supported single-fold rows need `cross_fit=False`), keeping the
  engine example. `:266`: the memory sentence names both spellings.
- `docs/user-guide/longitudinal.md:426` ("with `n_folds=1`"): add the study spelling `cross_fit=False`.
- `docs/technical-reference/longitudinal-tmle.md:2811, 3177` (SDR and IPSI choice tables, "no percentile inference"): state the percentile interval with the fit's label and BCa where `Inference.bootstrap_interval` reaches it. `methods.py:2301-2302, 2718-2719` say the same and go to X124, which edits those docstrings.
- `docs/user-guide/survival.md:217-218` (the error no longer spells an engine call; say
  `max_memory_bytes=` is a keyword of `estimate()`), `:594` (`LTMLE(..., max_memory_bytes=...)`
  becomes route-neutral), `:717` (BCa also through `estimate()` on
  `TimeToEvent(grid="continuous")`).
- `docs/technical-reference/scope-and-refusals.md`: H17 (`:646`) and the memory row (`:722`, drop
  "On a CausalStudy it also spells the direct engine call") and the continuous memory row take the
  new texts; add rows for R1-R11 under the method-configuration refusals, and for E1/E2 under the
  longitudinal refusals.
- `docs/technical-reference/longitudinal-tmle.md`: the policy-weighted section (`:2731-2775`)
  gains one sentence: on a study, `variance="policy_weighted"` with `cross_fit=False`, and an unset
  `simultaneous` reads `False`; the Clusters section names `Inference(cluster_variance=)` as the
  study spelling (one clause; MU1's table rows stay with X116); the Memory section (`:3241`) drops
  the spelled-call sentence.
- `docs/technical-reference/continuous-time-survival.md:533`: the study route now takes
  `max_memory_bytes=`; the "Initial fits" and "What is refused" sentences that say the route reads
  only some settings name the new ones (MP1's full table stays with X116).
- `docs/technical-reference/inference.md` cluster-jackknife construction (`:687-719`): one clause for
  the method spelling.
- `docs/roadmap.md`: none (no item opens or closes; R10 carries no roadmap id).
- Notebook `docs/examples/longitudinal-survival.ipynb`: its stored warning holds the old advice.
  No gate fails on a library-text change (`contributing.md:114-117`). See Q4.

## 8. Order of work

1. Group fields, `__post_init__` checks, `SHORTCUTS`, `ENGINE_ONLY` (methods.py), with tests 3 and 7.
2. Translations: `TMLEMethod`, subclasses, `continuous_kwargs` (tests 1, 6).
3. Engine fixes E1-E4 (estimator.py, collaborative.py, drift.py, sparse.py) with tests 4, 5.
4. Memory texts and deletion of the study spellers (E5), memory tests.
5. Parity tests 2, sweep kinds and plot families (section 6).
6. Docs and docstrings; prose ledger; `nox -s docs`; fast suite
   (`pytest -q -n auto --dist loadgroup`).

No dependency on other X123 parts. Part (b) (dose-response on the study) and this part both edit
`study.py`; land (a) first or rebase, since (a) only deletes code there.

## 9. Open questions

- **Q1. `tilt` on the engine.** Keep `ContinuousSurvivalTMLE(tilt=)` public, or make it a private
  test hook? Decided (reviewer agreed): keep it public in this part, documented as a mutation
  control (as `engine.py:466-467` says) and labelled `experimental` by `MEASURED_DEFAULTS`; refuse it
  on the method route (R11). Demoting it is a separate cleanup with no reader impact.
- **Q2. Restricted means on the study route.** A restricted mean is an estimand, so it belongs on
  the estimand (`RegimeMean`/`RegimeContrast` beside `horizons`, or a new estimand), with its
  labels, protocol fingerprint and assessment surface. Decided: R10 ships in (a) with the rev 2
  text; whether the estimand joins X123 as part (g) is put to Eric separately, outside this part.
- **Q3. BCa on the point TMLE.** `run_bootstrap` already builds BCa (`inference/bootstrap.py:308-360`),
  so the engine could take `bootstrap_interval` with an `experimental` label. Decided: no in this
  part; R2 redirects to the one-node longitudinal form, which already runs BCa. Revisit if a reader
  page needs it.
- **Q4. The stale notebook warning.** Decided: in this PR, run
  `python scripts/execute_notebook.py docs/examples/longitudinal-survival.ipynb --check`; if only the
  warning text moves, re-execute and commit the stored output and run
  `pytest -q tests/unit/test_documentation_runtime.py -k longitudinal-survival -m slow`;
  if anything else moves, leave the notebook to X120 LS-P2 and tell that thread.
- **Q5. One `variance` field for two value sets.** Alternative: `variance` for the longitudinal
  choice and a separate `continuous_variance`. Decided: one field; the engines spell it `variance`,
  the advice text uses that spelling, and R5 refuses a value the engine does not take instead of
  translating it.

## Implementation notes (after impl-a-review)

- Q4: `scripts/execute_notebook.py docs/examples/longitudinal-survival.ipynb --check` moved the
  sparse-advice text and also the `setup` cell's version line (0.2.4 to 0.2.8, upstream drift), so
  the diff is not limited to the warning. The notebook is left to X120 (LS-P2) and not
  re-executed here.
- Deliberate deviation: `IPSIMethod.estimator_kwargs` keeps `variance` (always
  `"influence_curve"` after R8) as a backstop, since `IPSI` now names the parameter and refuses
  `"policy_weighted"` itself.
- R13's reason is corrected: the baselines report the percentile bootstrap interval only, under
  the experimental label. The minor-8 note that `sequential-baselines.md:124` "stays true" was
  wrong; that sentence now says the percentile interval runs and BCa is refused. For X124 (a):
  the BCa half is now refused on the baselines.
