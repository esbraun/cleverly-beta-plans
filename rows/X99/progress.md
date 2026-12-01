# X99 progress

One dated entry per step, newest last.

- 2026-11-29: row opened.
- 2026-11-29: cloud source audit (`sources.md`): Vansteelandt and Joffe (2014) and Lewis and Syrgkanis (2021) read; both target the coefficients of a correct blip model. Working route: the history-adjusted MSM projection at node t through the shipped pooled MSM TMLE. Six readings sent to the local research thread (`/mnt/project-files/x99/source-request.md`), due as `sources-local.md`.
- 2026-11-29: plan rev 1 (`plan.md`, design numbers `design_numbers.py`): BlipProjection, a sub-panel run of the shipped pooled MSM pass per node plus a pre-node targeting stage for censoring before t; sources-local read (reduction [HA1] App. 1 Thm 1, TMLE [P14] 2.3/3.4/3.5, the join derived and Gateaux-checked); study `blip-projection` about 140 CPU-h, cloud.
- 2026-11-29: plan rev 2 answering review 1 (all 21 findings adopted): $w^{obs}$-weighted stage-A learners with $1/\hat{\bar\pi}$ in the loss only, fold-wise stage-B initials then pooled targeting, unwindowed stage B, pre-node robustness tests and cells D-$\pi$/D-R, P0 for the SNM comparison, R = 4,400; study about 140 CPU-h (175 with contingency), cloud.
- 2026-11-29: plan rev 3 answering review 2 (all 10 findings adopted): M14 shift outside the fluctuation span (gap 0.13 SD, computed), joint Wald rows by the shipped calibration_coverage rule with R = 4,400 held for a 2% SE understatement, El rebuilt on the survival law, a spline and booster in N-sl's stage-B library with a design-test SE-ratio bound, stage-B initial clipping; study about 171 CPU-h (214 with contingency), cloud.
- 2026-11-29: plan rev 4 answering review 3 (all 9 findings adopted): sizing at r = 1 per the guide (R = 4,000, ceiling 4,400) with a fixed extended-pilot path and a stop, red Wald rows kept gating as possible covariance defects, padded stage-B clip range (B11 (i) exact again), El with node-1 censoring and M20, computed M16/M17/M20/B19 gaps (Mk4 retuned); study about 228 CPU-h (285 with contingency), cloud.
- 2026-11-29: plan rev 5 answering review 4 (all 5 findings adopted): one pooled dispersion c with a bootstrap lower-bound stop (false stop at most 4e-4 at c = 0.572), per-row confirmation over 91 legs with named exits, unconditional extended pilots, the N-sl bound in the training norm, Wald rows through _judged_row with a WaldLaw truth.
- 2026-11-29: plan rev 6 answering review 5 (all 5 findings adopted): calibration fixed at R = 4,400 (raise branch removed), the dispersion stop defined by the delta-method pooled c-hat and simulated end to end (0 of 1,000 stops per case, bound 0.0046), step-3 SE leg as r-hat +- 3.868 SE.
- 2026-11-29: plan rev 6.1 folding review 6 (all 3 adopted): R = 4,400 tolerance stated (5 rows at 0.783, 3 at 0.835, 1 at 0.986); a per-row dispersion stop added because neither the pooled stop nor step 3 reads concentrated dispersion; boundary and power rates simulated; pairing and ddof stated.
- 2026-11-29: PR 1 implemented on cleverly-tmle branch `claude/project-thread-dg0dco` (commits 009295c8..68e25c36, pushed, no PR opened; draft body `pr-body-1.md`, docs_impact PASS). `LongitudinalData.from_node`, `cell_terms`, `BlipProjection`/`BlipProjectionResult` for end-of-study outcomes, the `blip` assessment family, per-node plot redirects, tests B1-B7, B9-B17 (B13 stage A), B20 with mutation controls, PR-1 docs. Choices where the plan was silent or wrong: (1) B2 at a nonzero fluctuation cannot hold pointwise because Q* differs from Q0; the test checks exactness, scores under tol and epsilon > 1e-3 instead. (2) M2 reads the next block on P0, since law P has no L1. (3) M7 mutates `_read_node`; the S witness is its own B6 test. (4) M8 sets later nodes to the other level, because regimens refuse a natural node. (5) B10's closed form is checked at the last node only. (6) B13 M18/M19 and B15 M12/El/V-B1 wait for PR 2/3. (7) `prefix_fits` omitted; `q_bounds` passed through; `link="identity"` accepted; known nodes recorded as key qualifiers, `markov_order` as a key option. (8) The score report gains a `passed` column. (9) Survival, competing-risk and repeated outcomes, `horizons=`, `eliminate=` refuse as implementation_gap X99 until PR 3. (10) The blip support search reads only blip-engine rows, so with no rows the reason names no LTMLE row as nearest (that row's option list leaked internal keyword names into the summary). (11) The refusal table lives in scope-and-refusals.md (owning page); blip-projections.md links it. (12) X82 part L added to the roadmap now, because the refute and sensitivity refusals already name X82. (13) No tutorial section yet; the examples-contract row in docs/README.md is deferred to PR 4 with the study. (14) The e2e test reads an uncensored panel, since PR 1 refuses pre-node censoring. Pre-existing failure, not from this change: test_refusal_codes flags src/cleverly/study.py:7276 (an implementation_gap Refusal with no roadmap=).
- 2026-11-29: implementation review 1 remediated (B1, M1, m1-m9, nits; table in `impl-review-1.md`). Decisions that change: (1) B2 at a nonzero fluctuation now also asserts that every curve sums to zero, with a control for the residual on the initial fit. (5) B10 is checked at every node of P0 against the enumerated g-estimation limit (`structural_limit`). (7) `q_bounds` stays a pass-through in PR 1, because every sub-panel holds every row there. **PR 2 precondition:** pass the full panel's outcome scaler range to each node fit before stage B, so that `fold_first` and stage B's component ranges share a scale. New: a `reference=` key for a node before the first declared node is refused; a mixed node before the first declared node is history, and a feature reading it is refused in the shared parser. The summary keeps full coefficient names and the 79-column width exemption (review nit 5 declined).
- 2026-11-30: PR 2 implemented on cleverly-tmle branch `claude/project-thread-dg0dco` (stage B; draft body `pr-body-2.md`, docs_impact PASS). `longitudinal/_prefix.py` (`fit_prefix_retention`, `target_prefix`, `PrefixFit`, `PrefixRetention`); stage A projects with kappa = 1/pi-bar_{t-1} in the working-model weight only; the curve is formed on the full panel; PR 1's pre-node `implementation_gap` refusal removed; tests B1/B2/M9-M11 on law Q, B8, B11 pre-node branches (and the unpadded-clip control), M14, M15, B18/M13, B19/M16 on law Mk4 (`tests/unit/test_blip_projection_prefix.py`), B13 stage B with M18/M19 and the pooled-vs-fold-local score (`test_blip_projection_stack.py`); laws Q and Mk4 and every stage-B gap in `tests/discrete_law_blip.py`. Decisions where the plan was silent or wrong: (1) Stage-B regressions fit the components scaled to the padded range as real-valued targets with `task="regression"` and no learner clip; the prediction is stored unclipped and the next node regresses it clipped to [0, 1]. The scaling range reads every row (targeted and fold targets pooled), so B13's purity check uses an affine-equivariant learner (gaussian GLM). (2) A component constant over the rows at risk (ptp <= 1e-12 scale, e.g. M[intercept, intercept] under unit weights) is neither regressed nor fluctuated and has a zero curve. (3) The reference projection alpha of a stage-B node is the kappa-weighted (IPCW) point value, not a stage-B target. (4) A private class flag `_prefix_always` runs stage B at every node after the first, for B8's reduction only. (5) PR 2 precondition from impl review 1: `_inner_q_bounds` passes a declared `q_bounds` through, keeps `self.q_bounds` for binomial or cross-fitted fits, and in sample passes the full panel's `OutcomeScaler.from_outcome` range; a cross-fitted continuous outcome without `q_bounds` still refuses in the inner LTMLE, as shipped. (6) The full-panel retention is fitted on the shipped windowed `history_design` (the shipped mechanism, `_retention_factor` with plans=()), by `censoring_learner` falling back to `treatment_learner` as LTMLE does; only the stage-B regressions are unwindowed. (7) The shipped Markov window (order 1 keeps L_{s-1..s} and A_{s-2..s}) differs from the plan's (W, L2, L3, A2, A3) at s = 3; B19/M16 gaps recomputed with the shipped window: windowed wrong-pi gap 0.0016 (plan 0.0018), curve gap 9.01 (plan 10.6), both above the 1e-3 floor. (8) Mk4's saturated GLMs did not converge tightly enough for B2 at atol 1e-10 (1.9e-10 at tol 1e-11); the test uses an exact cell-means learner (`_CellMeans`) for Mk4 instead, error 2e-13 at the plan's tolerance. (9) M13 is implemented as the post-node part scaled by n_t/n (the sub-panel renormalisation left in); M9 by patching `_censored_before` to report no censoring. (10) B11 with both nuisances wrong checks the pre-node remainder only (stage A exact): the exact remainder identity and the halving ratio in [3.7, 4.3]; the closed-form R_post + R_cross remainder is not built. (11) The unpadded-clip control uses a gaussian saturated pseudo learner, because unpadded scaled targets reach exactly 0 and 1 and the logistic fit is singular. (12) B8/B11/B18/B19 live in a new module `test_blip_projection_prefix.py`, not the plan's layout. (13) Reports: `score_report` gains a `stage` column ("A" by sub-node, "B" by earlier node s and component); `nuisance_report` now returns `{"stage_a": ..., "pre_node": {...}}` per node (clipped shares, regressed components, retention kind), which `_blip_item` reads through "stage_a"; `support_report` adds `smallest_retention` (min bounded pi-bar_{t-1} over the units observed at t). (14) A sweep kind `blip_projection_censored`; the e2e test now fits the censored panel with a Super Learner `censoring_learner`. (15) X129/X130: no support-label change was made; stage B's in-sample fits (`cross_fit=False`) are touched by the Donsker gate those rows plan, which is not implemented here.
- 2026-11-30: PR 2 commits ed25f86d..b4582910 pushed (no PR opened). Also fixed: the PR 1 cache-budget census (`test_every_direct_fit_is_classified`) never listed `longitudinal/blip.py`'s three direct fits; now classified. The Mk4 tests share one xdist group so the enumerated curve is computed once. Fast suite not completed here: on this 4-core container it reached 39% (24,939 passed, 1,600 skipped) in about 3.5 h, with OOM worker restarts. Its failures there were all pre-existing on main at ea85583f: `test_the_page_table_is_the_declarations` (validation-methods.md still says point `refute` runs only for tmle/ctmle/drtmle after main's AdaptiveIPTW refute change), and `test_the_sweep_fails_on_exactly_the_named_kinds[M3-iptw_*]`. The one exception was `test_the_projection_quadrature_is_converged_on_a_fitted_dictionary`, which was killed for memory inside the suite and passes alone. ruff format/check clean, mypy clean on blip.py/_prefix.py/assessment.py, docs_impact PASS, Sphinx -W build clean.
- 2026-11-30: implementation review 2 remediated (4 majors, 6 minors, 5 nits; table in `impl-review-2.md`), on top of the coordinator's origin/main merge fd71bfaa. Decisions that change: (m2) each fold's stage-B regressions scale by the padded range of its own F^(k) over its training rows at risk, and carry predictions clipped into that scale; only the targeting uses the pooled range. Regressing unscaled components (the reviewer's first option) was rejected because `pseudo_learner` falls back to `outcome_learner`, often a binomial GLM that refuses targets outside [0, 1]. Decision 1 now reads "scaled by the fold's own range", and plan 2.6's claim that the range does not touch the initial fits holds by construction. Witnesses use a lasso, because a ridge is linear in its target and blind to the scale. (m1) The closed-form all-wrong remainder is built with stage A wrong too (R_post = 0 because stage A's mechanisms are right): the means miss equals R_pre(F_n) + R_x to 1e-9, beta's error equals M_n^{-1}(Delta b - Delta M beta_0) to 1e-9, and halving gives ratios 3.91/4.05/4.05. Decision 10 is superseded. (M4) `nuisance_report`'s `pre_node` records add `retention_learners` and `regression_learners`. The assessment adds a pre-node candidate per node: support warns at the g_bounds floor, and the nuisance models warn on a failed Super Learner candidate or a non-finite ensemble risk. (m3) The pre-node M_t takes `check_projection_rank`, refused as invalid_declaration after the stage runs. Found outside scope and left alone: `test_every_direct_fit_is_classified` fails on origin/main 7ed98ccd for `learners/library.py` (2 direct fits, unlisted).

## 2026-11-30 re-review 2b

Re-review 2b (`impl-review-2b.md`): merge, 3 nits. The fold-own stage-B scale also changes the in-sample path slightly (the scale omits the targeted $F_n$; 7e-6 on the in-sample A2 intercept of `make_longitudinal(n=600)`), so the m2 note's "prefix_stage is unchanged" holds only on the test law module. PR 2 review closed; PR 3 next.

## 2026-11-30 PR 3

PR 3 implemented on cleverly-tmle branch `claude/project-thread-dg0dco` (commits adc82208..HEAD on top of df989d8a; draft body `pr-body-3.md`, docs_impact PASS). Survival, competing-risk and repeated outcomes, `horizons=`, `eliminate=`; B1-B2 on V (horizons 2, 3), R, El and Ec; M12, M17, M20; B15 on El; the horizon refusals. Decisions where the plan was silent or wrong:

1. **Laws V and R are mine.** The plan names them but gives no conditionals. V is a survival law with horizons (2, 3) and features at nodes 1 and 2. R is a repeated law with horizons (2, 3), and its node-2 features read `Y1`. Their truths: V node 1 h2 (0.102, 0.108), h3 (0.102, 0.0506); V node 2 h2 (0.1757, -0.1644, 0.023), h3 (0.2187, -0.1229, 0.0443); R node 2 h2 (0.215, -0.1015, -0.1458), h3 (0.23, -0.0588, -0.0322). R's eight-column saturated designs stop short of machine precision under a GLM, so R uses the exact `_CellMeans` learner, as Mk4 does.
2. **Law Ec added.** It is El with `D` competing rather than eliminated, so the two-cause slots (names `..., Y @ t=3` and `..., D @ t=3`) have an exact witness.
3. **Default horizons.** `horizons=None` takes every horizon from each node on, per node. A horizon before a declared node refuses with the plan's text. `horizons=` on an end-of-study outcome, an entry that is not a time point, a repeat and an empty list all refuse as `invalid_declaration`.
4. **Naming.** The shipped `_index` infixes: `blip_projection[A2:1.0:L2 @ t=3]`, and `blip_projection[A1:1.0:W, Y @ t=3]` with competing causes. `alpha` is (p, S) per slot. The beta and curve columns run slot-major, then level, then feature.
5. **Stage B on a survival outcome.** The plan never says how stage B treats a unit whose event falls before t. `F` carries `1{at risk at t}`, so such a unit's F is zero. A row with its event at s is "observed after s" with target zero: the stage-B regressions keep it, and the targeting and the curve zero it. A control that drops those rows fails B1 on El by 0.0023.
6. **The retention on `eliminate=`.** The retention fits the competing factor `P(D_s = 0 | H_s, A_s, C_s = 1)` and multiplies it into the censoring factor. Before the node, `competing_learner` falls back to `censoring_learner`, then to `treatment_learner`. `nuisance_report` adds `competing_learners`, and the assessment's nuisance row reads them; a test checks the warning from a failed candidate.
7. **The pooled-over-horizons control (B1).** On V, B1 is blind to a pooled design both at oracle nuisances and under the constant `logit + 0.3` shift. The shipped pass fluctuates every open horizon together, and a constant logit shift is the same for both horizons, so the shared intercept removes it. The witness is an initial error that differs by horizon (`1.6 logit + 0.3` at every outcome regression). There the shipped fit is exact with a nonzero fluctuation and a curve mean below 1e-10, and the pooled design misses B1 by 0.038. The law check asserts that V's horizon blocks differ by at least 0.02.
8. **M12.** "Kept with H_t filled" is three edits: `from_node` keeps the rows, `_rows_at` keeps them, and the features fill their missing history with `nan_to_num`. The container refuses filled post-event values in the frame itself. This fails B1 at V node 2 by 0.0175.
9. **M17 and M20.** Under branch (ii), each mutated fit's B1 error equals `el_gaps` to 1e-8: +0.0064 and +0.0156 on `A1`. The B2 part asserts that the curve at oracle regressions moves by more than the floor, not that it equals the law's 0.20 and 0.33. The package mutation also moves kappa in stage A, which the law's pre-node curve gap omits. The mutation target is `factors.append(kept * competing[-1])` in `_prefix.fit_prefix_retention`.
10. **El fluctuation tolerance.** At El's nonzero stage-B fluctuation, the stage stacks nine components and its relative score stalls at 3.1e-12 in rounding (absolute 3.5e-13). That test fits with `tol=1e-11`; every assertion stays at EXACT and 1e-10.
11. **Refusal-test seed.** The refusal tests' survival panel is `make_longitudinal_survival(n=400, seed=1)`, because seed 0 with two folds hits a singular GLM in the shipped LTMLE itself.
12. **Layout.** The new module is `tests/unit/test_blip_projection_curve.py`, in the library tier with no group; it runs in about 18 s at -n 3. B15 on El is in `test_blip_subpanel.py`. No new sweep kind: `test_capability_row_sweep -k blip` passes as is. No e2e survival test; the refusal module's default-horizons test fits a simulated survival panel end to end.
13. **Support.** No row was added or changed. The key's family already records the outcome kind and its missingness records `eliminated`, and a test pins both. Every coefficient stays `experimental`.

Plan amendments needed: specify laws V, R and Ec (item 1); state the default horizons (3); B1's pooled-design control needs a horizon-dependent initial error (7); define M12's filled history (8); restate M17/M20's B2 as "moves the curve", since the package mutation also moves kappa (9); add stage B's at-risk handling to sections 2.5 and 2.6 (5); state the competing-learner fallback (6); the test-module layout (12).

Sphinx -W build (`nox -s docs`) exit 0. Checks: the blip modules, assessment coverage, refusal codes, assessment contract, sweep coverage, docs map, documentation links, prose and api, and summary contract all pass (10,227 passed), as does the capability row sweep with `-k blip` (30). ruff format and check are clean on the whole tree, and mypy is clean on the touched src files.
- 2026-11-30: implementation review 3 remediated (2 majors, 5 minors, 4 nits; table in `impl-review-3.md`), commits 88e1a36e and f103e0ec.
  - (M1) Stage B's range and constant rule now read the zero target of every unit whose event fell at any node before t (`_dead_before`), not only at t-1. Before, at t >= 3 with events only earlier, a binomial stage B raised `DataError` and a Gaussian one missed B1 by 0.0485.
  - (M2) New law El3 (El declared at node 3, $A_3$ in $Y_3$), with and without events at node 2. It runs B1, B2, branch (ii) and the dead-row mutations at node 3.
  - (m1, m2, m5) Nonzero-fluctuation witnesses on R and Ec. The stage-A witness now reads $P_n$ IC (the mean), as the stage-B one does. New law Rq: a repeated outcome with censoring at node 1. The competing learner's fallback is tested.
  - (m3) The horizon grid branch is removed as unreachable: only held time-to-event panels carry a grid, and they are refused first.
  - (m4) The eliminated-cause identification conditions are stated.
  - Decision 11 is recorded as a shipped-LTMLE observation (seed 0 of `make_longitudinal_survival(n=400)` hits a singular GLM at two folds), not a blip defect.
  - Additional plan amendment, the reviewer's: section 2.5 should say that stage B's scaling range and constant rule include zero whenever any unit observed before t had an event before t, at any earlier node.
  - Laws El3 and Rq join the law list, beside V, R and Ec.

## 2026-11-30 PR 4a

PR 4 first half on worktree branch `claude/x99-study-wt` (from 699cbf61; commits c25f0f18, f84fe2ef, 4d25a138, pushed, no PR): `tests/studies/blip_projection_laws.py` (laws, truths, samplers, control design numbers), `tests/studies/blip_projection_sizing.py` (5.4 sizing, pilot path, dispersion stops), `tests/studies/blip_projection.py` (the declaration: scenes, fits, readers, `StudyRecord`, red reading, timing smoke), `tests/unit/test_blip_projection_design.py` (47 tests, about 70 s, `once` tier). Not yet: the properties module, the pilot and declared-run drivers, registration (PR 4b). Decisions where the plan conflicts with the framework or was silent or wrong:

1. **Seed streams.** The framework names streams by label through `stream_seed(STUDY, ...)`; `seeds.py` holds no per-study registry. Each scene draws `stream_seed(STUDY, f"{stage}_sample", scene, r)` (fits `..._fit`), stage `property`, `pilot`, `extpilot` (the plan's `x99-extpilot`) or `smoke`. SNM-S reads S-cf's draws by design; every other cell has its own stream. The design test checks all streams disjoint.
2. **Learners of the exact-model-class cells.** Unpenalized saturated logistic GLMs (`interactions=8`) fail at n = 4,000 on every GLM cell (separation in rare regimen-follower cells of a fold; 2 of 2 smoke draws per cell). The outcome and stage-B regressions use a study cell-means learner (`CellMeans`, the saturated NPMLE; a cell of one label gives 0 or 1, which the targeting's shrink takes); the treatment and censoring mechanisms use main-terms `GLM()` (binomial, multinomial on K), which is the exact model class of every mechanism of P, Q, K, S, V and P0. S-cf uses the same learners: a binary outcome refuses an identity-link (gaussian) GLM (`no predict_proba`), and a saturated fit contains the linear-probability regressions. `StructuralNestedMean` (SNM-S, SNM-P0) takes `CellMeans` for its outcome and regression nuisances (its saturated binomial GLM separated on P0) and main-terms GLM treatment.
3. **D-g's wrong mechanism** is a main-terms logistic on `W` alone (the design's first column), not "without L2": learners receive unnamed arrays, and the sub-panel's column order differs from the full panel's, so dropping L2 by position is not robust. It is wrong at nodes 2 and 3 and right at node 1. **D-pi** uses the logistic on `W` alone for the full-panel node-1 retention only (the one censoring fit on the two columns `(W, A1)`), saturated elsewhere: exactly the plan's "without A1". **D-R** swaps only stage B's learner (main-terms linear `GLM(gaussian)`) through a `BlipProjection` subclass hook on `_prefix_stage`; the public `pseudo_learner` also fits stage A's sequential regressions, so the plan's cell is not expressible through the API. The design test fits each D cell on the exact law: limit = truth to 1e-8, and with the partner nuisance also wrong the limit misses by at least 1e-3.
4. **Controls as study-only variants** (context-managed source edits, the anchors of M3, M4, M9): C-later (M4), C-pre (M9), C-V (M3). **C-untargeted** cannot be the PR-tests' "raw = untargeted" edit: that removes only the node-t fluctuation and misses by 0.001 SD. The variant carries every node's initial regression forward with no fluctuation (`msm.fit_regimens_msm`), the plan's "initial plug-in without fluctuation".
5. **Control limits recomputed on the declared fits** (exact law, in sample): C-later SE ratio 0.105, 0.100, 0.100 (plan 0.10-0.11, holds); C-pre (-0.641, +0.029, +0.593) SD (holds); **C-V (-0.452, +0.064, -0.044) SD**, not the plan's (-0.96, 0.00, +0.52): `design_numbers.cv_bias` is the untargeted plug-in of regressions without the stage-A weighting, while the declared M3 fit is targeted and its stage-A losses carry the weight (the design test still pins the port at the plan's number); **C-untargeted (-0.229, +0.222, +0.161) SD**, below the plan's 0.3 SD floor.
6. **A control row is read alone** by the framework (a control row that does not fail is a design defect), so a bias control declares only rows that clear the 0.10 SD margin with probability at least 0.99: C-pre intercept and A1 (2 rows, as planned), **C-V intercept only (1 row)**, **C-untargeted intercept and L2 (2 rows) at R = 2,000** (each fails with probability 0.9993 and 0.998; at R = 1,000 the L2 row's power is 0.93). C-later keeps its 3 SE-ratio rows.
7. **Margins** `Margins(standardized_bias=0.10)` carries the plan's +-0.10 SD band for every bias reading (robustness rows pass a consistent estimator with probability above 0.999 at R = 4,400; controls are read against the same margin by `bias_discriminated_probability`).
8. **Primary scenario.** A `StudyRecord` names one primary scenario: `p_crossfit` (P-cf's five coefficients, R = 1,000, `replicate_seed`). The plan's "every gated row's bias test at its cell's R" is carried by the property rows.
9. **Families.** `calibration` (42 coefficient rows), `simultaneous_coverage` (7 joint Wald rows, `WaldLaw(scene)` named `{scene}__joint_wald`, truth `{"wald": 0.0}`), `double_robustness` (20), `curve_terms` (C-later), `bias` (controls), `structural_comparison` (SNM-S 7 + 7 paired, role `diagnostic`; SNM-P0 3 SNM `diagnostic` + 3 paired `positive`), `learned_ladder` (L-1000, L-2000, role `diagnostic`). The ladder needs its own reporting record(s) at registration (one n per record); PR 4b decides.
10. **Law N** (plan gives only its form): A1 `-0.3+0.6W2+0.5W1`; C1 the plan's; L2 `-0.2+0.5W2+0.7A1+0.4W1`; A2 `-0.4+0.8L2+0.5A1-0.3W2+0.5sin(pi W1)+0.6W1^2`; C2 `2.2-0.6L2-0.4A2+0.3W1`; Y `-0.6+0.5W2+0.4W1^2+A1(0.4+0.8W2)+A2(0.5-0.6L2+0.9L2A1+0.8W2+sin(pi W1))`; weight `1+0.5W2`. Truths (0.0976, 0.1678; 0.1283, -0.0188, 0.0459); 200 vs 400 points agree to 7e-16; about 81% retained at node 1.
11. **V** fits `horizons=[3]` (the plan's risk at node 3), 5 rows; the PR 3 law keeps horizons (2, 3).
12. **N-dl fallback** is the module switch `N_LEARNERS` (`"default"` declared; `"study_super_learner"` builds rev 6.1's library); the smoke flag `--n-learners` prices the other setting without changing the declaration.
13. **Timing smoke** (2 replicates per cell, `-n 2` on this 4-vCPU container, threads 1; mean seconds per fit): P-cf 0.81, P-is 0.13, Q-cf 1.96, K-cf 0.86, S-cf 0.86 (+ SNM-S 0.31), V-cf 0.72, D-Q 0.48, D-g 0.74, D-pi 1.62, D-R 0.79, C-later 0.72, C-pre 0.34, C-V 0.33, C-untargeted 0.27, SNM-P0 0.26 + paired 0.31. **N-dl (default library) 1,069 s at n = 4,000; ladder 688 s (n = 1,000) and 800 s (n = 2,000).** Study Super Learner: 234 s, 178 s, 194 s. Repriced CPU-h: GLM, robustness, control and SNM cells with their pilots and extended pilots about 16; N-dl gated 1,307 (SL 286); ladder 413 (SL 103); N-dl pilot 119 (SL 26) and extended pilot 594 (SL 130). Total about 2,450 CPU-h on the default library and about 560 on the study Super Learner, against 228 (285 with contingency). Per plan 5.6 the fallback condition is met, and even the fallback passes the budget: the plan must be revised on cost (shards, the ladder's R, or the N learners) before any run. Not decided here.

Plan amendments needed: (a) the cost table of 5.6 and the N-dl learner choice (item 13); (b) the exact-model-class learners of 5.3 (item 2); (c) D-g's wrong mechanism and D-R's stage-B-only learner (item 3); (d) C-V's bias and C-untargeted's limit, rows and R = 2,000 (items 5, 6), and C-untargeted's definition (item 4); (e) law N's conditionals and weight (item 10); (f) V's single horizon (item 11); (g) the primary scenario, the families and the ladder's records (items 8, 9); (h) the stream labels (item 1).

Pre-existing failure seen in the neighbours, not from this change: `test_property_loops.py::test_every_property_loop_but_the_declared_ones_draws_outside_the_fit` (`adaptive_iptw_repeats_properties._stability_trial`).

## 2026-11-30 PR 4b

PR 4 second half on `claude/x99-study-wt`, after merging `origin/claude/project-thread-dg0dco` (head 0956b2b2, the PR 3 stage-B fix) as 06d3e586. Commits 6c05cfaf (declaration: learned cells, families, primary), 88ad9e50 (property phase, pilots, ladder record, sharded driver, run test), 64a8c7fb (the plain pilot of the six fixed-learner cells), and 435da125 (synthetic/uncommitted module lists, clause bindings); pushed, head 435da125, no PR. The coordinator's recommended option is declared while Eric's choice is pending; both switches stay.

1. **Learned cells.** N-dl is renamed **N-sl** (scene, fit, sizing key `n_sl`): the learned cell and both ladder rungs fit rev 6.1's study Super Learner (`N_LEARNERS = "study_super_learner"`) with **five** outer folds (`LEARNED_FOLDS = 5`; every other cell keeps ten). `LEARNERS["learned"]` still builds the default library when `N_LEARNERS = "default"`; the smoke's `--n-learners` and `--n-folds` price either switch. Red reading of the learned row reworded: a miss is diagnosed against the rate condition of 2.6, not reported as a library-default bug (the Super Learner certifies no learner).
2. **Families moved onto the shipped rules**, so no study-specific verdict code exists: `interval_calibration` (42 coefficient rows; `calibration_verdicts` with `positive_suffix` the seven calibration scenes); C-later's three rows join it as the shipped `term_dropped_control` kind (SE-ratio interval below 0.93, the X40 curve-without-a-term kind; cell `{row}__c_later__term_dropped_control`); SNM-S's seven calibration rows join it as `diagnostic` (SE-ratio and coverage intervals published, no verdict). `simultaneous_coverage` (7 Wald rows through `simultaneous._judged_row`, T on the reported `covariance()`, critical chi2_{df,0.95}). `double_robustness` (shared union rule: bias equivalent and SE ratio in (0.1, 10)). `bias` (`bias_role_verdicts`/`bias_role_rule`): the five control rows (C-pre 2, C-V 1, C-untargeted 2) and SNM-P0's three paired `BlipProjection` rows as positives. `structural_comparison` keeps only reported rows (SNM-S paired difference, the SNM-P0 structural rows; `reported_verdicts`). The PR 4a family names `calibration`, `curve_terms` and `learned_ladder` are gone.
3. **SNM-S paired row**: estimate = SNM minus `BlipProjection` on the same draw, truth 0, the projection's SE as its scale; its standardized bias is in SDs of the paired difference, not of `BlipProjection` (plan said "within +-0.05 SD", reported, no verdict).
4. **The ladder is one separate `reporting` record**, `blip-projection-ladder` (`tests/studies/blip_projection_ladder.py`, its own seed 20269902): **L-1000 is its primary** (1,000 replicates at n = 1,000, record n = 1,000) and **L-2000 its property cell** (five diagnostic `interval_calibration` rows, R = 1,000, on the ladder record's streams). A record has one n and must have a primary of 1,000 replicates; making L-1000 the primary avoids 1,000 extra learned fits (about 22 CPU-h). Plan said "separate records".
5. **Primary phase** (`Primary` in the declaration): `p_crossfit`, P-cf's fit on law P, drawn and folded by `replicate_seed(STUDY, ...)`, 1,000 replicates, `primary_rows` with no plug-in column.
6. **Property loop** (`blip_projection_properties.Plan`, shared by both records): a key is `(scene, replicate, budget, stage)`; one draw fits every fit of its scene with one folds seed; failures go to the framework's recording and are judged at `FAILURE_BOUND` 0.01. The pilot stages (`pilot` 400, `extpilot` 2,000) fit only each calibration cell's coefficient and joint rows (S-cf without SNM-S).
7. **Pilot driver**: `python -m tests.studies.blip_projection_properties --pilot pilot|extpilot --scenes ... --jobs k --output DIR` checkpoints every key under `DIR/checkpoints` (`fit_properties(checkpoint=...)`) and resumes when rerun into the same DIR; writes rows, failures, per-row and per-cell readings and `pilot-run.json` (head, seconds, switches, stops). `--read FILES` recomputes readings, so the cloud's N-sl and extended pilots join these rows. Readings: per row r-hat, standardized bias, coverage with its exact 99% interval, c_j and the delta-method SE of r-hat, step 3's two legs at 1 - 0.01/91; per cell step 1's plug-in (`plug_in_cell_pass` at R = 4,400) and the same times the joint half at the pilot's joint coverage; step 4's two stops over the rows present, paired by replicate, flagged `partial` under 42 rows.
8. **Declared run**: `tests/canonical/sharded_run.py` generalizes adaptive-iptw-repeats' shard and merge driver (`--shard i/k`, `--merge D1..Dk`, guards, `shard.json`, resume) for any study with `shard_payloads`/`shard_checkpoints`; adaptive-iptw-repeats' own driver is left as is (folding it in is a follow-up). A shard is the i-th contiguous replicate block of **every** scene (so N-sl's cost spreads over all shards); the primary sits in the last shard. `tests/canonical/blip_projection/regenerate.py` and `tests/canonical/blip_projection_ladder/regenerate.py` are thin. A 3-replicate smoke of the main driver ran end to end (artifacts and manifest written; the primary gate fails at R = 3, as it must). `CONFIGURATION` lost its `n` key (the record owns it) and now describes `CellMeans` correctly.
9. **Registration**: neither record joins `registered()` before its run (no artifacts, no method-evidence page). The main properties module joins `UNCOMMITTED_MODULES` and `SYNTHETIC_MODULES` with its clause-binding witnesses, as adaptive-iptw-repeats did when declared; all 8 clauses are bound by a witness of the subject. The differential reads one scene of each row kind (P-cf, D-Q, C-later, C-pre, SNM-P0; 19 cells) at `DIFFERENTIAL_BUDGET` 1,600: at 400 every synthetic robustness row failed its bias clause first and the union band could not be bound. The differential for this subject passes (73 tests, 76 s). Fix found by it: `Plan.summarize` reads the module's `STUDY` at the call, so the differential's reduced-bootstrap record reaches the summary. The ladder's properties module has only diagnostic cells and no rule, so it needs no binding.
10. **Tests**: new `tests/unit/test_blip_projection_run.py` (`once` tier, group `blip_projection_run`; rows equal the cells each key names, Wald rows, every family read by its role, C-later's control fails a right SE and passes a shrunk one, a calibration row passes at R = 4,400, pilot readings at r = 1 and r = 0.85, shard partitions at k = 2, 3, 4, primary checkpoints, the ladder record). Design test updated (N-sl, families, learned-cell test). Both modules: 66 passed, about 70 s at -n 2. Neighbours: the evidence-registry selection of `test_method_evidence.py` (binding, differential, verdict-family, rule tests) and `test_property_loops.py` pass except the pre-existing `test_every_property_loop_but_the_declared_ones_draws_outside_the_fit` (adaptive-iptw-repeats). ruff format and check clean on the whole tree; mypy clean on every touched file. No docs changed, so `nox -s docs` was not run.
11. **Plain pilot, six fixed-learner cells** (P-cf, P-is, Q-cf, K-cf, S-cf, V-cf; 400 draws each on the `pilot` stream; commit 88ad9e50; -n 3 locally; 692 s for 2,400 fits; no failed fit). Committed in `tests/studies/blip_projection_pilot/`.

   | cell | rows | r-hat min-max | max abs std bias | min coef coverage | joint coverage | plug-in at 4,400 |
   | --- | --- | --- | --- | --- | --- | --- |
   | P-cf | 5 | 0.945-1.063 | 0.046 | 0.935 | 0.940 | 0.0022 |
   | P-is | 5 | 0.920-1.002 | 0.046 | 0.925 | 0.9225 | 1.3e-8 |
   | Q-cf | 7 | 0.971-1.074 | 0.045 | 0.9475 | 0.9425 | 0.0012 |
   | K-cf | 8 | 0.989-1.051 | 0.128 | 0.9425 | 0.945 | 0.126 |
   | S-cf | 7 | 0.955-1.026 | 0.055 | 0.9375 | 0.9425 | 0.105 |
   | V-cf | 5 | 0.971-1.031 | 0.051 | 0.9325 | 0.9275 | 0.620 |

   Every plug-in is below 0.90, so every cell is extended (the plan makes it unconditional, and predicted this at r = 1 with probability 0.99). No step-3 leg is confirmed (SE of r-hat about 0.032-0.039; the widest row, P-is `a2_1_l2` at 0.920, is 2.4 SE low against a 3.87 SE leg). Step 4 over the 37 rows present (partial; N-sl's 5 missing): c-hat 0.480 (lower bound 0.441, stop at 0.6387), max c_j 0.615; neither stop fires. Read, not acted on: **P-is sits low** (r-hat 0.920, 0.928, 0.949, 0.963, 1.002, mean 0.952; joint 0.9225), the in-sample direction; the extended pilot will say whether it is confirmed, which would be a step-3 stop and a diagnosis before the declaration. K-cf's node-2 `a2_1_a1` bias of -0.13 SD is 2.6 Monte Carlo SE at R = 400.

Plan amendments needed: (a) N-dl becomes N-sl, the study Super Learner at five folds for N-sl and the ladder (item 1; pending Eric's choice); (b) the family names and C-later as `term_dropped_control` in `interval_calibration`, SNM-P0's paired rows under `bias` (item 2); (c) SNM-S's paired row and its scale (item 3); (d) the ladder as one reporting record with L-1000 primary and L-2000 property cell, its own seed (item 4); (e) the shard layout of 5.6: every shard holds a block of every scene, the ladder on its own record and runner (item 8); (f) the pilot output and the partial reading of step 4 when cells are piloted in parts (item 7); (g) budget 5.6 at the Super Learner on five folds: N-sl 4,400 x 117 s = 143 CPU-h, ladder 1,000 x 81 s + 1,000 x 90 s = 48, its pilot 400 x 117 s = 13 and extended pilot 2,000 x 117 s = 65, fixed cells about 16 measured locally for their pilots.

## 2026-11-30 PR 4c: extended pilot, design-review remediation, P-is decision

These commits are on `claude/x99-study-wt`, pushed with no PR:

- b0c17d64: the remediation code.
- cbab186b: the extended pilot and the M1 paired diagnostic.
- 4fd37dea: the M4 pilot.
- 88c582e4: P-is as a reporting cell.
- 1e08d31c: the stream-test docstring. Pushed; head 1e08d31c.

`study-design-review.md` "## Remediation" holds the table of findings.

1. **Extended pilot, six fixed-learner cells.** 2,000 draws each on the `extpilot` stream, run locally at -n 3 from 435da125 in 3,400 s, with no failed fit.

   | cell | r-hat min-max | max abs std bias | min coef coverage | joint | plug-in | with joint | confirmed legs |
   | --- | --- | --- | --- | --- | --- | --- | --- |
   | P-cf | 0.985-1.028 | 0.021 | 0.9455 | 0.9435 | 0.789 | 0.789 | 0 |
   | P-is | 0.948-0.962 | 0.031 | 0.9335 | 0.9245 | 0.0097 | 0.0006 | 1 (joint) |
   | Q-cf | 0.964-1.032 | 0.024 | 0.934 | 0.9325 | 0.492 | 0.343 | 0 |
   | K-cf | 0.996-1.048 | 0.046 | 0.944 | 0.9505 | 0.228 | 0.228 | 0 |
   | S-cf | 0.991-1.039 | 0.037 | 0.943 | 0.9465 | 0.370 | 0.370 | 0 |
   | V-cf | 0.968-1.012 | 0.032 | 0.9375 | 0.927 | 0.591 | 0.108 | 1 (joint) |

   - Step 1: every cell's plug-in is below 0.90. Extension was unconditional anyway.
   - Step 3: the SE of r-hat is 0.015-0.017, so a leg needs r-hat outside about 1 ± 0.06. No SE-ratio leg is confirmed. Two joint legs are: P-is (0.9245) and V-cf (0.927).
   - Step 4, over the 37 rows (N-sl absent): c-hat 0.500 (lower bound 0.482), max c_j 0.584. Neither stop fires.
   - K-cf's plain-pilot `a2_1_a1` bias of -0.13 SD reads -0.007 SD here, so it was noise.
2. **P-is (review M1): confirmed low.** The diagnosis is in-sample residual shrinkage. P-cf's fit on P-is's 2,000 draws (587 s) gives these readings:
   - SE_is/SE_cf is 0.965-0.970 on every row, and below 1 on every draw (5th to 95th percentiles 0.951-0.977).
   - The SD ratio is 0.993-0.998 and the correlation is 0.997.
   - The cross-fitted SE on the in-sample draws reads 0.982-0.995 of P-is's own SD.
   - Against the efficient SD, P-is's SE is 0.989-0.991, P-cf's SE on the same draws 1.022-1.025, and the SD of either estimator 1.022-1.043.

   So the two estimators have the same sampling law. Only the variance estimate differs. The in-sample curve's residuals are shrunk by each observation's own weight in its `CellMeans` cell, and the cross-fitted residual variance closes most of the gap. This is not a finite-sample term of the estimator, which both curves share, and not a defect of the cross-fitted machinery.

   **Decision (coordinator, recorded):** P-is becomes a reporting cell. Its 5 coefficient rows and its joint row are `diagnostic`, published with no verdict (`REPORTING_CALIBRATION["p_is"]` holds the reason, and `RED_READING["in_sample"]` says the same). G66.end_of_study's in-sample configuration reads experimental with that reason. The library's in-sample curve is unchanged. The gated calibration family is 37 rows and 6 joint rows. The sizing keeps 42 and 7, which is conservative.
3. **V-cf's joint row is a confirmed step-3 leg. This is a new finding and needs a decision.** The red-reading diagnosis, on 150 refits of the extended-pilot draws:
   - The mean reported correlations match the empirical ones to 0.029, which is within Monte Carlo error.
   - The Wald size with the empirical SDs and the reported correlations is 0.9435.
   - The Wald size with the empirical covariance is 0.9425.

   This is the uniform-scale case: the shortfall comes from the SE scale (rows 0.984, 0.968, 0.986, 0.969, 1.012), not from the covariance. At a true 0.927 the joint row passes R = 4,400 with about 0.18. Plan 5.4 makes this a stop, so it is not handled by raising R. I left it open. The options are a diagnosis of V-cf's node-3 SE at a larger n, or a design change, such as treating the risk-at-node-3 joint row as reporting.
4. **Review B1, M2, M3, minors 3-6, nits 1, 2, 5: fixed.** The table is in the review. Notes:
   - The whole-study design test multiplies every gated reading's pass probability and asserts at least 0.95.
   - The robustness family keeps the 6 rows that a both-wrong limit moves by 0.3 SD or more. The other 14 D-* rows are bias positives.
   - The new learners are intercept-only (`Constant`).
   - C-untargeted declares 3 rows, which miss by -0.79, +0.71 and +1.04 SD.
   - `DIFFERENTIAL_SCENES` reads `p0_paired` in place of `snm_p0`. The clause binding `double_robustness / bias equivalent` changes from `none` to `bias` after re-search: 8 of 8 bound, and the differential passes 73.
5. **Study Super Learner (M3, Eric's CatBoost guidance).**
   - Squared terms: `SquaresOfContinuous` ahead of `GLM(interactions=2)`.
   - Booster: `EarlyStoppedCatBoost`, with depth 3, at most 300 trees, learning rate 0.08, a weighted stratified 20% held-out split, 30-round patience, `use_best_model`, and `thread_count=1`. `BOOSTER = "catboost"`, and `"hist"` keeps the HistGB member.
   - A design test fits the member and checks that it stops early.

   N-sl re-timed at 5 outer folds, 2 replicates, n = 4,000, -n 1, with the extended pilot's 3 workers on the other cores:

   | booster | s/fit | nuisance RMSE: g1, g2, retention, outcome |
   | --- | --- | --- |
   | CatBoost | 60.6 | 0.015, 0.031, 0.022, 0.050 |
   | HistGB | 108.6 | 0.019, 0.032, 0.022, 0.051 |

   The 117 s figure was an estimate. Every law-N row records these four RMSEs against law N's exact conditionals.

   **The computed bound does not hold.** The restored rev 6.1 product-remainder bound (`learned_bound`, committed `learned-bound.json` and its fits, recomputed by a design test) is 43-87 SD at these errors, with the law's positivity floor min(g1·pi·g2) = 0.020. The bound is far too loose to vouch for the rate regime. N-sl therefore rests on its pilot's measured bias and the nuisance columns. The worst |z| over the four smoke fits was 1.55.
6. **CatBoost as study-only tooling** (contributing.md, "Add an optional dependency"):
   - It is a new extra `study = ["catboost>=1.2"]`, inside `dev` (`cleverly[all,study]`). Every session and CI job that installs `dev` has it, so its test never skips.
   - Cost: about 270 MB installed (with plotly and graphviz) in every `dev` install. If that is too heavy, the alternative is the torch route: its own CI job and a require-env variable.
   - `uv.lock` gains catboost 1.2.10, graphviz 0.21, plotly 7.2.0 and six 1.17.0, with no other version moved.
   - No gated container or runner hash moves. The Dockerfiles install their own `requirements.txt`, and the R runners are untouched.
   - `uv.lock` is only *recorded* (`dependency_lock_sha256` in study manifests and the notebook stamp's recorded half). `pyproject.toml` and `uv.lock` are in `SHARED_PATHS`, so a PR touching them runs the verification and property-differential jobs.
7. **M4 pilot.** 400 draws each of D-Q, D-g, D-pi, D-R, the four controls, SNM-S, SNM-P0 and SNM-P0's paired fit (822 s), committed as `m4-*`:
   - No positive bias row's bias is confirmed. The largest is D-pi's `a3_1_intercept` at +0.098 SD, 2.0 Monte Carlo SE.
   - The plug-in products at R = 4,400 are 0.78 for robustness and 1.3e-4 for the bias positives. Both are noise-dominated: a 400-draw bias has an SE of 0.05 SD, half the margin.
   - Every control is discriminated. C-pre reads -0.70 and +0.64 SD (design -0.64 and +0.59). C-V reads -0.42 (design -0.45). C-later's SE ratios are 0.13-0.14. C-untargeted's intercept reads -1.27, and its L2 and A1 rows are degenerate (a constant untargeted blip).
   - D-pi's SE ratios are 0.88-0.94, because a wrong pi leaves the variance inconsistent. Only the union band reads them.
   - The primary is P-cf's configuration. At the extended pilot's P-cf biases its 5 rows pass with 0.989.
8. **Not done:**
   - Nit 3 (`CellMeans` fallback): it would change the calibration cells after their extended pilot.
   - Minor 1 (law N pre-node share): the law module lacks law N's curve.
   - N-sl was not run in its pilot form. M5's 5-fold cloud smoke goes into the cloud runner brief.

Plan amendments needed:

- (a) Learned cells: the study Super Learner at 5 outer folds, Eric 2026-11-30 15:28Z, with squared terms and the early-stopped CatBoost booster.
- (b) The primary and SNM-P0 run at R = 4,400 (5.4 said 1,000), plus the whole-study pass test.
- (c) The D-* wrong nuisances become intercept-only. Robustness rows are the 6 witnessed ones; the other 14 are bias positives. C-untargeted's limit and its 3 rows.
- (d) SNM-S and SNM-P0-paired are scenes of their own on their source's stream.
- (e) P-is is a reporting cell, and G66.end_of_study's in-sample configuration ships experimental with the reason.
- (f) The gated calibration family is 37 + 6 rows.
- (g) The M4 pilot is part of the pilot path. Its reading is reported, like the calibration plug-in.
- (h) The computed bound is restored and recorded as not holding.
- (i) Budget 5.6: N-sl at about 61 s a fit with CatBoost (to be re-measured on the cloud runner), plus 25%.
- (j) V-cf's joint stop and its resolution.
- (k) Minor 2's adaptive-arm statements.
- (l) Minor 7's Donsker-marker note for `CellMeans`.
- (m) Quote `plug_in_with_joint` in step 1 (nit 4).

## 2026-11-30 PR 4c addendum: V-cf's joint stop diagnosed; V-cf moves to n = 16,000

Commits a2458b49 (the size-diagnostic driver, `--size-diagnostic SCENE N DRAWS`, on its own `vdiag` stream), 425cba27 (the declaration change and the n = 16,000 diagnostic rows `v_cf-n16000-*`) and 8f109395 (V-cf's pilots at the new n, `vcf16k-*`). Pushed; head 8f109395.

1. **Exact check.** I compared V-cf's 2,000 extended-pilot draws at n = 4,000 against law V's exact efficient-influence-curve SD (`laws.efficient_sd("V", node)` / sqrt(n), the same curve the design test uses):

   | coefficient | mean SE / EIF SD | empirical SD / EIF SD | SE / SD |
   | --- | --- | --- | --- |
   | a1 intercept | 1.031 | 1.048 | 0.984 |
   | a1 W | 1.031 | 1.066 | 0.968 |
   | a2 intercept | 1.044 | 1.078 | 0.969 |
   | a2 L2 | 1.044 | 1.032 | 1.012 |
   | a2 A1 | 1.040 | 1.055 | 0.986 |

   The reported SE is above the exact EIF SD on every row, never below it. So the curve and its variance are not wrong, and there is no bug to find. The exact EIF correlation matrix matches the empirical one to 0.03, and the mean reported one (150 refits) to 0.03.

   The shortfall is finite sample: the estimator's SD exceeds the EIF SD by 3-8%, and the variance estimate carries only part of that.
2. **Node-3 sparsity explains it.** Over 50 draws at n = 4,000:
   - About 1,714 units are at risk at node 3.
   - About 8 of the 64 (W, A1, L2, A2, L3, A3) history cells hold fewer than 10 of them. The smallest holds 2.7 on average, and is sometimes empty.

   With ten folds, a fold's training rows often miss such a cell, and `CellMeans` then falls back to the overall mean (review nit 3). That is the second-order term. At n = 16,000 the cells are four times fuller.
3. **n = 16,000.** 2,000 draws on the `vdiag` stream, 1,254 s at -n 3:
   - SE / EIF SD is 1.007-1.010 and SD / EIF SD is 0.977-1.030.
   - The SE ratio is 0.980-1.031 and the joint coverage 0.946.
   - The Wald coverage with the empirical covariance is 0.945.
   - The 400-draw first cut read SE ratio 0.958-1.045 and joint coverage 0.9425.

   The shortfall closes with n, as a second-order term should.
4. **Decision: V-cf is declared at n = 16,000** (`N_V`). This is a design change, which plan 5.4 allows; raising R is not.
   - Cost: about 1.9 CPU-s a fit against 0.72. At R = 4,400 that is 2.3 CPU-h (+1.4). The pilot costs 0.2 CPU-h and the extended pilot 1.1.
   - The design test now asserts that V-cf alone has n = N_V = 16,000.
   - The n = 4,000 V-cf rows in `extpilot-*` are kept as history and superseded by `vcf16k-*`.
5. **V-cf pilots at n = 16,000.**
   - Plain, 400 draws, 279 s: SE ratio 0.957-1.036, joint 0.955. The cell extends, as every cell does.
   - Extended, 2,000 draws, 1,347 s, no failed fit:
     - SE ratios 0.984-1.001; largest bias 0.038 SD; minimum coefficient coverage 0.943.
     - Joint coverage 0.937. Its confirmation-level interval is 0.922-0.950, so it is not confirmed.
     - The plug-in with the joint row is 0.942, against 0.108 at n = 4,000.
     - Step 4 over V-cf's rows: c-hat 0.514, max c_j 0.533.

   No stop fires. Pooled over the two independent 2,000-draw runs at n = 16,000, joint coverage is 0.9415, where the joint row passes R = 4,400 with 0.999. At 0.937 alone it passes with 0.959.

Plan amendment (j): V-cf runs at n = 16,000 for the finite-sample reason above, with the cost in the 5.6 table.

## 2026-11-30 PR 4d

Re-review 2 (`study-design-review-2.md`: fix first, 0 blockers, 3 majors, 7 minors, 3 nits) is being fixed on `claude/x99-study-wt`. Every step is pushed as it lands. This entry is kept current so that a successor can resume from the branch and the plans alone. The plans repo is not committed.

**Done (pushed):**

- **Major 1** (2c42102f). `NUISANCE_COLUMNS` are named by node and arm:
  - node 1: `rmse_g1_n1`, `rmse_g2_n1`, `rmse_retention_n1`, `rmse_outcome_n1_a0`;
  - node 2's own fit: `rmse_g2_n2`, `rmse_outcome_n2_a1`, `rmse_outcome_n2_a0`;
  - stage B at node 2, against the closed-form `stage_b_target`: `rmse_stage_b_n2_b`, `rmse_stage_b_n2_m`.

  `learned_bound` reads each node's own errors. Design tests check two things:
  - the stage-B target's moments equal node 2's Gram matrix and truth (1e-12);
  - each column moves with its own nuisance only, on cheap GLM law-N fits with one nuisance swapped for `Constant`.

  On the shared folds, node 1's and node 2's g2 coincide for deterministic learners and for CatBoost alike. I reran the N-sl smoke locally (2 fits, 59 s each) and regenerated `learned-smoke.csv` and `learned-bound.json`. The bound is 43-47 SD at node 1 and 70-77 SD at node 2, and still does not hold.
- **Nit 3** (2c42102f, test in 6357883e). `EarlyStoppedCatBoost` falls back to an unstratified split when a class has one member, and keeps that class in training.
- **Minor 4 code** (6357883e). The extended pilot accepts the D-* scenes.
- **Minor 3** (37924ed5, 39463cf9). catboost is in the `study` extra outside `dev`. It has a `study` marker, `tests/unit/_study_support.py`, `CLEVERLY_REQUIRE_STUDY`, and a `study-tests` CI job that the tests verdict waits for. A design test pins this arrangement. The extra is documented in installation.md, contributing.md, testing-strategy.md and pull-requests.md. `uv.lock` drops catboost from `dev` only. The smoke, the pilot driver and both regenerate scripts stop at once without the extra. The regenerate docstring now gives the primary's 4,400 replicates.
- **Minor 2** (baee30fd). Every both-wrong gap must clear a 1e-3 SD floor, and the recorded gaps are checked at 5e-4. Node 3 now has its own pre-node witness: with every retention intercept-only, the node-3 gaps are 0.021 and 0.075 SD under a wrong stage B, and node 3 is exact under a right one.
- **Pilot split** (fb559b83). `--pilot STAGE --replicates FIRST STOP` (`pilot_keys`) lets the N-sl cloud pilot run on three runners. `--read` merges the parts.
- **Minor 4 run** (4d51e11f, `dstar-extpilot-*`). 8,000 fits with no failure, 2,957 s at -n 2; it ran beside the Q-cf diagnostic, so not at -n 3. The run started at 6357883e, and its run.json records 39463cf9. No bias is confirmed:
  - the largest are D-pi's node-2 intercept at -0.050 SD and D-R's at +0.043 SD, with SE 0.022;
  - D-pi `a3_1_intercept` reads +0.033 (+0.098 at M4's 400 draws), and D-Q `a2_1_l2` reads -0.017 (+0.073).

  D-pi's SE ratios are 0.88-0.92, as expected under a misspecified pi. The reported plug-ins at the point readings are 0.877 for the 14 positive rows and 0.646 for the 6 robustness rows. Most of that loss is D-pi's node-2 intercept, with a designed pass of 0.77 at -0.050 SD, which is not confirmed.
- **Major 2, decision** (700999f2). `size_rule` (in `blip_projection_properties`) is the one written rule:
  - a row is flagged when its empirical SD exceeds the exact efficient SD by more than 3 Monte Carlo SEs while its SE ratio is below 0.98;
  - a cell with a flagged row runs at the smallest n at which a 2,000-draw `vdiag` diagnostic flags none.

  On the extended pilot it flags Q-cf's `a2_1_intercept` (4.2 MC SE, SE ratio 0.964) and V-cf's `a1_1_w_t3` and `a2_1_intercept_t3`. The maximum excess elsewhere is 2.46 MC SE for P-cf, 1.87 for K-cf and 1.70 for S-cf, none flagged. P-is is reporting. V-cf's 16,000 diagnostic and its extended pilot flag nothing. `N_V` became `N_LARGE = 16_000` with `LARGE_SCENES = ("q_cf", "v_cf")`.



- **Q-cf plain pilot at 16,000** (4fa6f104, `qcf16k-pilot-*`). 400 draws in 1,257 s at -n 2, with no failure. SE ratios are 0.947-1.035, the largest bias is 0.059 SD, and the joint coverage is 0.945. No leg is confirmed.

- **Q-cf size diagnostic** (1e329bae, `q_cf-n16000-*`). 2,000 draws on `vdiag`, 6,737 s at -n 2, which is 6.7 CPU-s a fit, with no failure. The size rule flags no row:
  - SE/EIF is 1.006-1.009 and SD/EIF is 0.992-1.022;
  - the largest SD excess is 1.35 MC SE;
  - SE ratios are 0.987-1.015 and the joint coverage is 0.9385, with no leg confirmed;
  - the plug-in with the joint row is 0.941, against 0.343 at 4,000.

  The decision of 700999f2 stands, and the size-rule test passes (design and run tests: 83 passed). The run started at 8f109395, and its run.json records 4fa6f104.

- **Q-cf extended pilot at 16,000** (e4f05a65, `qcf16k-extpilot-*`). 2,000 draws in three replicate ranges, merged, with no failure. SE ratios are 0.992-1.031, the largest bias is 0.028 SD, and the joint coverage is 0.9505. No leg is confirmed, and the size rule flags nothing. Step 4 over its 7 rows gives c-hat 0.510 and max c_j 0.561, so no stop fires.

- **N-sl cloud pilots** (841cc48c, `nsl-cloud/`). The three runners finished with 0 failed fits:
  - runner 1: `claude/x99-nsl-pilot-1` @ 1a1d37f7;
  - runner 2: `claude/x99-nsl-pilot-2` @ f794ec3d;
  - runner 3: `claude/x99-nsl-pilot-3` @ 17330a0d.

  I copied their outputs in and merged them with `pilot_readings`, which refused nothing. The merge covers 400 and 2,000 replicates, each exactly once. The extended pilot reads:
  - SE ratios 0.976-1.031 and largest bias 0.041 SD;
  - joint coverage 0.9455, with no leg confirmed;
  - mean nuisance RMSEs: node-2 outcome 0.052 ($A_2 = 1$) and 0.055 ($A_2 = 0$), stage-B $b$ part 0.065.

  **Cloud rate:** the smokes ran 48.3-60.8 s a fit. In-run rates were 58-59 s a fit on runner 1 and 63-66 s on runner 2. Runner 3 restarted once, so its stage seconds are not true stage times. All of these are against the 61 s priced, and inside the 76 s gate.
- **Steps 3 and 4 over all 37 gated rows** (f90e4f32, `declaration-reading/`). The inputs are:
  - P-cf, K-cf and S-cf at 4,000;
  - Q-cf and V-cf at 16,000;
  - N-sl.

  Each has 2,000 paired replicates. No leg of the 80 is confirmed at 1 - 0.01/91: SE ratios are 0.976-1.048 and joint coverages 0.937-0.9505. Step 4 gives c-hat 0.505 (lower bound 0.485, against the 0.6387 stop) and max c_j 0.584, so neither stop fires. **Steps 3 and 4 pass.**

- **N-sl paired oracle diagnostic** (98a79ce4 code, 053db6d9 outputs `nsl-cloud/oracle*`). `LawNOracle` holds law N's exact nuisances as fixed learners, and a design test shows every nuisance column reads 0 under it. It refitted the 2,000 extended-pilot draws on N-sl's fold seeds in 227 s at -n 3. The oracle reads as N-sl does:
  - SE ratios: oracle 0.975-1.025, N-sl 0.976-1.030;
  - joint coverage: 0.9455 for both;
  - SD, oracle over N-sl: 0.985-0.995;
  - N-sl's SE sits 1.1-1.6% above the oracle's, and the correlation is 0.987.

  N-sl's node-2 intercept bias is +0.035 SD above the oracle's (paired SE 0.0035). That is a learner contribution well inside the 0.10 margin. No row is red, so nothing reads as a learner miss.

**Next** (the remaining PR 4d steps, plan section 8):

1. (done) Q-cf diagnostic committed.
2. (done) Q-cf pilots at 16,000.
3. (done) Plan rev 6.6.
4. (done) Runner brief `runner-brief-nsl-pilot.md` at e4f05a65 (code unchanged since 1e329bae; design and run tests: 83 passed).
5. (done) Remediation appended to `study-design-review-2.md`; plan rev 6.6 is fully edited (5.3 size rule and Q-cf, 5.6 at 206 CPU-h with contingency).
6. (done) N-sl cloud pilots merged; steps 3 and 4 pass.
7. (done) N-sl's paired oracle diagnostic.
8. (done) Declared at 08459dcf ("Declare blip-projection (X99 plan rev 6.6)"): the docstring status reads "declared 2026-12-01, not run", and the rev citations read 6.6. A sharded-driver smoke at 08459dcf works structurally: the main merge fails the primary gate at R = 2, as it must; the ladder refuses `--shard 1/1`, so it runs as 2 shards on one runner; the tree stays clean. Runner brief `runner-brief-declared-run.md`: four Sonnet 5.5 medium cloud runners, A1-A3 on `blip-projection` shards 1-3/3 (about 32 CPU-h each, 8-9 h wall) and B on the ladder (about 27 CPU-h, about 7 h).
9. (done) Declared run, four cloud runners at 08459dcf, no refusal and no failed fit: main `claude/x99-declared-main` @ c620cfac (shards `claude/x99-main-shard-{1,2,3}` kept), ladder `claude/x99-declared-ladder` @ 2a678f0f (checkpoints on `claude/x99-ladder-checkpoint`). Brought in at 2eb5a552 (the ladder branch's stray `__pycache__` .pyc left out).
   - Checks: both manifests name 08459dcf with a clean tree; every file hash matches its manifest and run.log; the primaries cover replicates 0-4,399 and 0-999 exactly once; all 98 main and 5 ladder property cells hold their requested replicates with 0 failed fits and no missing estimate or SE.
   - **Gates (read from properties.csv, performance-tests.csv and the parquets): all pass.** Primary P-cf: 5/5, standardized bias at most 0.026 SD, coverage 0.952-0.960, SE ratio 1.023-1.046 (SE-ratio CI 0.995-1.075). Property cells: 75/75 gated pass, 23 reported (P-is, SNM-S, the structural comparison). Calibration SE ratios 0.988-1.029 on the gated scenes; joint Wald coverage 0.9345 (K-cf) to 0.9539 (V-cf), N-sl 0.9511; D-pi rows SE ratio 0.88-0.92 as expected and inside the union band; every control fails as designed (C-later SE ratio 0.13, C-pre/C-V/C-untargeted bias beyond the margin). No red, so `RED_READING` is not invoked. Ladder (reporting): L-1000 bias up to 0.127 SD (node-2 intercept), SE ratio 0.975-1.029; L-2000 SE ratio 0.966-1.025, coverage 0.941-0.959.
   - Merge warning: shard 1 on a 2.80 GHz Xeon, shards 2-3 on 2.10 GHz, same BLAS.
   - **Cloud rates against budget (L = 4):** A1 12.3 h wall, about 49 CPU-h, N-sl about 95 s a fit: over the 45 CPU-h shard budget by about 9% (inside the 13 h wall limit). A2 7.6 h, about 31 CPU-h, about 56 s; A3 6.9 h, about 28 CPU-h, about 53 s. Ladder 6.5 h wall, about 26 CPU-h against 36, about 60 s a fit against the 46-51 s scaled from the smoke; one restart, resumed. The ladder manifest's shard seconds (798 + 12,721 s) undercount the restart. Total about 134 CPU-h against the 124 estimated.
   - Brief bug: every runner's stdout redirect into `$O` made the run guard refuse a non-empty `--output`. Fixed in `runner-brief-declared-run.md` and as a runner-brief rule in `guide/studies.md`.
10. Registration on `claude/x99-study-wt`:
   - c7defe05 registers both records (renamed "Longitudinal blip projection" and "...: the learned cell's size ladder" for the grid's 20-character method cell; the ladder has its own page `method-evidence/blip-projection-ladder.md`). It adds descriptions, `G66.end_of_study.{two_nodes,categorical,three_nodes}`, `G66.pre_node_censoring.{three_nodes,two_nodes}` (Q-cf, N-sl) and `G66.survival`, each with a support case run up to `classify_blip_fit`, and the theory anchor `blip_projection`. The ladder is in `EXEMPT_STUDIES`. The commit also covers the generated evidence pages, the grid, matrix and index rows, the audit screens (asymmetric: current; interval: neutral, no flip), the docs status lines, and the roadmap (X99 to delivered).
   - 91e81833: paired rows read against zero in `reader_truth`, the design pin flipped to "registered", and the red-cell ledger refreshed.
   - Tests run: support rows 628 passed; study provenance, documentation links, comparator-pending, asymmetric audit, red-cell ledger, design and run tests all pass. The full `test_method_evidence` (13,583 tests, -n 3) had no failure: the whole-module run reached 91% inside its 90-minute cap with none, and the last 2,037 ids in collection order then passed (1,760 passed, 277 skipped). Interval audit: 216 passed with both blip rows, and only the slow few-cluster rows, which predate this change, were cut by the 40-minute cap. The site builds clean with `sphinx-build -W` (nox is not installed here).
   - c68c67e1: `tests.prose` flagged three new long paragraphs (blip-projections Status, two in the user guide); they are split, and `test_documentation_prose` passes 25.
   - **Left for the PR stage:**
     - the property differential still runs `blip_projection_properties` on synthetic rows (`SYNTHETIC_MODULES`, `UNCOMMITTED_MODULES`). Moving it to its committed rows needs a `--bindings` search for the two slugs and a splice into `clause-bindings.csv`, which is the CI `property-differential` job's subject, not the fast tier;
     - the merge into `claude/project-thread-dg0dco`, the full fast suite, `tests.docs_impact` and the PRs, which wait on Eric's pause.

Nothing is running locally.

**Follow-up candidate for the roadmap (minor 7, for the coordinator to route): P-is in-sample variance.** The in-sample cell-means curve under-reads its SE by 3.0-3.5% at n = 4,000. A degrees-of-freedom or leverage correction, with its own theory, tests and fresh pilot streams, is the exit from G66.end_of_study's `experimental` in-sample configuration.

**Notes:**

- Nit 1: the `vcf16k-*` pilots, and now Q-cf's, reuse the `pilot` and `extpilot` labels. Each 16,000-draw begins with the 4,000 rows of the same label's earlier draw, so the PR 4c addendum's "two independent 2,000-draw runs" is true only of `vdiag` against `vcf16k-extpilot`. The declared run is on the unseen `property` stream.
- Nit 2 (C-untargeted's degenerate rows) is left as the review says.
- Minor 6: plan 5.4 now reads "one n per record" as the primary's. A `guide/decisions.md` line is proposed to the coordinator: "a property cell may declare its own n; the record n is the primary's".
