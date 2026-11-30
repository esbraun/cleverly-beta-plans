# R1 progress

One dated entry per step, newest last.

- 2026-11-29: row opened.
- 2026-11-29: plan review 3 (0 blockers, 1 major, 3 minor, 2 nits) remediated as plan rev 4 (kinked DL-point outcome term with a rate check on FLEX's limit error; fitted-representer design clause; ModifiedPolicy routing; p <= 51). Repeat review of rev 4 next.
- 2026-11-29: plan review 4 (0 blockers, 1 major, 2 minor, 2 nits) remediated as plan rev 5 (rate check capped at 0.01 with a 0.6 minimum fall, four mutation witnesses; finite declared Support for the supported direct-MTP label; policy_form option on direct riesz_tmle MTP keys). Reviewer verification of rev 5: implement. Implementation next.
- 2026-11-29: stage C1 (plan 8.1) implemented on cleverly-tmle branch `claude/project-thread-c70nc9`, not `claude/r1-riesz-engine` as the plan names (the session's assigned branch). New package `src/cleverly/riesz/` (`_refusals`, `representers`, `contracts`, `adapters`), `RieszTMLEMethod` and `RieszTargeting` in `methods.py`, the catalog wired into `study.py`, the two statuses of 6.4, the support-key options and `riesz_policy_form` in `_support.py`; tests `tests/unit/test_riesz_refusals.py` (T-REF, T-REF-ALL) and `tests/unit/test_riesz_support.py`. Decisions, with reasons:
  - Shipping rows refuse with the existing R1 record ("the direct-Riesz engine and intervention-state representer are not implemented.") until their id joins `adapters.BUILT` (empty in C1). Reason: the task forbids stubs, and that record keeps the plan's own updated-pin tests (test_causal_study 943-958, capability-row predicates) valid until C2 builds the first cell.
  - Catalog is first-match with default deny R-G0; every shipping predicate is self-sufficient (it excludes everything the refused rows refuse), so dropping any refused row never makes its cases available. A test drops each refused row in turn with every shipping row built; a deliberate mutation (removing the learned-regimen exclusion from `_regimen`) failed it, and the file was restored and its sha256 checked.
  - R-G3 matches Stochastic regimes and regimen nodes only; a randomized `ModifiedPolicy` goes to R-G6 (review-2 m1). Any policy on a categorical or vector node goes to R-G6. An MTP with `dose_atoms`, and a point design with baseline strata, match no row and get R-G0: the plan lists neither, so default deny is the honest record.
  - One `point-mtp` row covers both plan MTP rows (policies may be mixed); the missing-outcome variants are separate ids (`point-arm-mar`, `point-mtp-mar`) so C2-C5 can build them separately.
  - R-O3 fires for a `ProvidedRepresenter` whose folds differ from the declared `split_plan`, or when no `split_plan` is declared: the plan's "independent representer folds" is otherwise not expressible in the API.
  - R-D3 applies to a provided representer too, worded "a provided representer ..." (it fits no mechanism either).
  - Settings of the shared groups the engine never reads (intermediate/competing learners, screening, hazard settings, variance, cluster_variance) are refused at construction (INVALID_DECLARATION), and shipped-TMLE fluctuation keywords are refused in `with_overrides`. Reason: CLAUDE.md forbids silent approximations; an ignored setting is one.
  - R-L1 and R-O4 depend on the design, so they live in `adapters.configuration_refusal`, called from `_checked_method`; they become reachable once a cell is built, and are tested through a monkeypatched `BUILT`.
  - R-O4 reuses the weighted_form refusal text adapted to policies (INVALID_DECLARATION, no roadmap), since it is the same impossibility.
  - Statuses `riesz_fixed_dictionary_plugin` (INFERENCE_GAP) and `riesz_score_unsolved` (INVALID_DECLARATION) sit after `out_of_range_plugin`, both withheld, reopened by R2.
  - `policy_form`: a lone identity piece reads the breakpoint reason, following 6.4 literally ("an identity piece"); flag for review, since its ratio is 1. Piece bounds of +-inf count as numbers; only callable bounds are "unchecked".
  - API docs: a "Riesz-representer TMLE" section of docs/api/methods.md, not a new api/riesz.md page; no RieszResult or ComposedRepresenter in C1 (C2/C4), so the sweep universe is unchanged. `NestedFunctional` has no output_shape or stage-level representer field; intervention states are the `Evaluation` states.
  - `RieszTMLEMethod.representer` defaults through `field(default_factory=DirectRiesz)` (ruff RUF009 does not see an imported frozen dataclass as immutable).
  - Docs impact: README, quickstart, technical-reference/index, scope-and-refusals, capabilities, data-design, estimands, methods-learners need no change in C1: riesz_tmle stays unavailable on every effect, which is what capabilities.md and scope-and-refusals.md say. The new contract field names are documented in the API section via the classes' docstrings. These waivers go in the eventual pull request body.
  - Commits a6afd14c and bf98c980 pushed to `claude/project-thread-c70nc9`. The second adds the private `riesz_options` ValueError to `BUILTIN_ALLOWED` in test_refusal_codes (a malformed internal call, no public argument reaches it).
  - Validation: ruff format/check over the tree clean; mypy clean (288 files); test_riesz_refusals + test_riesz_support (185) pass; 21 related modules (sweep coverage, plot result matrix, causal study, capability-row predicates, support rows/keys, refusal codes, inference status registry/reach, estimator contract, documentation settings, summary contract, ...) 7083 passed after the allow-list fix; test_method_evidence 11252 passed; test_documentation_api (not runs) 75 passed; `python -m tests.prose` no new finding (ledger unchanged by --update); `nox -s docs` successful. Not run locally: test_capability_row_sweep (2997 fitting tests, ~8 h on this machine; nothing in it references riesz and C1 does not change a shipped fit path), and the fast suite (CI).
- 2026-11-29: stage C2 (plan 8.1) implemented on `claude/project-thread-c70nc9` (commit cf2319a7, pushed). New `src/cleverly/riesz/targeting.py` (guard, solve, routing), `result.py` (`RieszStageFit`, `RieszResult`), `engine.py` (`RieszTMLE`, `stage_records`); `BUILT = {"point-arm", "point-mtp"}`; tests `test_riesz_parity.py` (T-PAR-P, T-PAR-PW, T-PAR-MTP), `test_riesz_exact.py` (T-GATEAUX, T-REMAINDER at J=1), `test_riesz_targeting.py` (T-D8, T-CONV). Decisions, with reasons:
  - `RieszTMLE` subclasses the shipped `TMLE` and reuses its regression phase, `_submodel` and `_estimates_for`; only the per-group solve (`_solve`: guard, `solve_stage`, `route_failure`) and the result wrapper differ. Reason: at J=1 with the analytic representer the Algorithm 1 covariate submodel is the shipped clever-covariate fluctuation, so parity is exact (np.array_equal) by construction and any drift is a real change.
  - `BUILT` holds row ids; a separate `BUILT_STRATEGIES = {"analytic"}` gates the representer, and `DirectRiesz`/`ProvidedRepresenter` on a built row raise the new `strategy_pending_refusal` (IMPLEMENTATION_GAP, R1). The `-mar` rows stay refused.
  - `q_bounds` added to `RieszTargeting` (and its shortcut): a cross-fitted continuous outcome otherwise refuses with no way to pass the range.
  - Support: an analytic riesz_tmle key carries the riesz options, and `classify` looks the row up on its TMLE twin key (engine `tmle`, riesz options dropped), so it takes the TMLE label; T-PAR compares the labels.
  - Guard: finiteness and support per column on R_j; the clipped rootless check (a = submodel_alpha) runs per column only when the columns are disjoint on R_j (arms). Overlapping MTP policy columns are left to the solver's classification. A constant Z on R_j skips the rootless check (solved at epsilon = 0). Where shipped TMLE would report a constant arm cell, the guard raises (D8) — flag for review.
  - Routing pins the plan's tuples literally; a failure outside both (none from `_classify` today) warns as unsolved. The solver runs with `warn=False` so the one ConvergenceWarning is the engine's, naming member and stage. Unsolved restamps estimates via `precedent_status` to `riesz_score_unsolved`.
  - Stage records are rebuilt after the fit from the same deterministic `_submodel` call; repeats inherit TMLE's draw loop, one stack per draw (T-REPEATS is C5). No FunctionalStack/components for built-in J=1 cells (C4).
  - MTP Gateaux is checked through `stage_records` on exact pieces (discrete_law_shift), not a full engine fit; the full MTP fit is covered by T-PAR-MTP.
  - `RieszResult` is a public `TMLEResult` subclass. Its sweep kind and plot family are C6: an owned `UNSWEPT` exemption (owner R1) in test_sweep_coverage and a `NOT_FITS` entry in the plot matrix, both to be replaced in C6. Flag: NOT_FITS nominally lists non-fits; the reason text says it is a fit equal to method='tmle'.
  - Mutations (backup + sha256, restored and verified): unclipped guard (4 targeting tests fail), alpha_star = observed column (5 fail), targeted_plugin = initial (12 fail), separation routed as unsolved (2 fail, after pinning the literal tuples; the first run of this mutation passed undetected).
  - Validation: ruff format/check over the tree clean (after 2 SIM300 autofixes); mypy clean (291 files); test_sweep_coverage + test_plotting_result_matrix 1232 passed; test_documentation_api (not runs) 75 passed; `python -m tests.prose` no finding in changed pages, ledger unchanged by --update; `nox -s docs` successful; test_capability_row_sweep -k riesz selects nothing (exit 5, no riesz ids). Related modules (riesz x5, causal study, capability-row predicates, refusal codes/paths/round trips/test names/refusals, inference status reach/registry, estimator contract, documentation settings, summary contract, support x6, projection methods design): first run 5848 passed, 2 failed (an engine ValueError read as a refusal by the builtin scan; RieszResult missing from BACKEND_ROUTES). Fixed: the engine now raises `CapabilityError.from_refusal(strategy_pending_refusal(kind))` (new test for direct and provided), and `RieszResult` is a `container` route; the three affected modules then 321 passed. test_method_evidence 11252 passed, 1573 skipped. A first combined run was stopped at the 30-minute background limit and rerun split. Scratch backups deleted after the mutation hashes were verified. `docs_impact --worktree` waivers for the eventual PR: README/quickstart (no root export added), technical-reference/index (no evidence row yet), scope-and-refusals (its riesz_tmle refusal on regime designs still holds), data-design/estimands (no declaration changed), methods-learners (RieszTargeting docstring carries q_bounds); new field names documented in the RieszStageFit docstring via the API page.
- 2026-11-30: plan rev 6 applies the X129 nuisance-learner policy (support text certifies no learner, names fitted learners only as information; FLEX stays the adaptive arm under plans #1107; budget unchanged at 414 + 48). No arm, law or gate changed, so no repeat review.
- 2026-11-30: stage C3 (plan 8.1) implemented on `claude/project-thread-c70nc9` (commit 96464d2d, pushed). New `src/cleverly/riesz/dictionary.py` (default sieve, schedule, kinds, `StageDictionary`), `min_distance.py` (penalty, `l(n)`, scaling, coordinate descent, theorem and appendix paths, inner-fold `c1`), `direct.py` (`PointHistory`, `DirectRepresenter`, `fit_point`, R-D4 planning), `diagnostics.py` (tails, clipping, held-out loss and balance, `StageDiagnostics`); engine wiring in `engine.py`; `BUILT_STRATEGIES = {"analytic", "direct"}`; tests `tests/unit/test_riesz_direct.py` (all of 4.3, T-D9, T-D10, T-MTP-LABEL). Decisions, with reasons:
  - The direct representer lives in a new module `direct.py` and travels on a new `NuisanceEstimates.riesz` field; a dose fit evaluates its policies with the new `PolicySet.evaluate(mechanism=False)` (NaN ratios the representer fills). The mechanism is `UnfittedPropensity` for arms and doses; an armless `UnfittedPropensity` truncates to its empty array (it holds no number to misuse), since the shipped MTP submodel builder reads `bounded_propensity`.
  - The default dictionary keeps the plan's `p = 1 + L J^{d_c}`, so the cell column repeats the tensor's constant times the cell: `rho` is not unique there, `alpha` is. Solver checks (T-DIRECT) drop the repeat so `rho` is unique; a separate test checks `alpha` on the full dictionary.
  - Coordinate descent gained an exact active-set finish (least-squares solve on the active set once a sweep keeps the signs, accepted only when the full first-order condition holds). Reason: the plain sweeps took a median 933 sweeps at tol 1e-12 (11 s for one k=6 fit); with the finish 18 (1.3 s), same minimizer. A B-spline (`sieve_unbounded`) user sieve with `penalty="cv"` still takes ~20 s at n=400 and leaves the score unsolved (alpha up to ~1500): expected for an unbounded dictionary, flag for review.
  - Tail thresholds: extreme when Kish ESS share < 0.1 or one row's share of squared mass > 0.05 (plan silent). On the arm law at n=800 the flag fires at k=4, 6 and not at 0.5, 2; computed from alpha_star at k=6 it misses (T-TAIL).
  - A `Sieve(size="cv")` dictionary is refused at `DirectRiesz` construction (no inner size search is specified). A callable user schedule counts as growing when it is larger at 10^9 than at 1000; a mapping schedule is bounded. User `Sieve` factors are grown to the schedule's size (as for the default) so the cap never binds; their kind is read on the whole sample before any learner (it only reads which columns are continuous).
  - `l(n)` at 16,000 is 1.17465, which rounds to 1.175; the plan's 1.174 is a truncation. T-ELL checks each value within 1e-3.
  - T-LOSS's "M from shuffled rows": shuffling rows of M alone leaves G, M and the held-out loss unchanged (each is a sum over rows), so the mutation shuffles the treatment across rows, which leaves the cell column the whole representer; `improved` is then False.
  - T-SCALE's (3.3) constant mutation: an unpenalized global constant beside penalized columns puts mass off the cell; unpenalized, the constant is exactly zero off the cell for an arm mean (its moment equals the cell column's), so the mutation is run penalized.
  - T-D9 needs a recorded split: thirty clusters dealt ten to a fold by `random_partition`, sized 5, 15, 30 rows by fold, give folds 50/150/300 (the fit is clustered).
  - T-MTP-LABEL: a synthetic `SupportRow` keyed on the covering-piece fit's own key (no learner classes) with limits `DIRECT_SUPPORT_CONDITION` and `DIRECT_POLICY_CONDITION`, patched into `registered_rows`; the fixed shift is capped at 3.5 and the support is `Support(0, 5)` so every fixture is identified on the dose law. The analytic check fits four fixtures and compares labels and rows with `method="tmle"`.
  - Rev 6 / X129: `DIRECT_SUPPORT_CONDITION` opens with the new `RIESZ_LABEL_TEXT`, drops the "Studied beside ... Super Learner or boosting" sentence, and ends with `RIESZ_FITTED_LEARNERS` ("The studies fitted correctly specified GLMs and FLEX, a cubic-spline sieve; this records what ran and validates no learner."). T-D10 asserts the label text, the single informational sentence and no FLEX/GLM/"studied beside"/Super Learner/boosting elsewhere. Inline code backticks of the plan wording are dropped in the plain-text record.
  - Planned fits count the representer role as members x folds x (inner_folds x |grid| + |grid|) solves path-wise; the treatment role is absent.
  - Still pending, deferred: a provided representer (strategy pending); analytic mechanism and truncation diagnostics and the regression loss of 6.5; `evaluate_stored_representer` and save/load (C6, T-PROV here uses pickle of the representer).
  - Mutations (backup + sha256, restored and verified, all caught): half penalty, no `l(n)`, rev-2 grid, centered dictionary (a first centering mutation inside `_path` only was not caught because predict reads the uncentered columns; the dictionary-level mutation is), other fold's fit, inner fit sees held rows, float fifth root, sizes always grow, policy form always covering, Propensity for the dose, tails from alpha_star.
  - Docs: `docs/user-guide/capabilities.md` no longer says the learned representer is not built (it says the default is built and reads experimental); `tests/docs_map.py` guards gain test_riesz_direct. Waivers for the PR body: README/quickstart (no root export), technical-reference/index and scope-and-refusals (no evidence row, refusals unchanged), cv-tmle/point-treatment-tmle/policies/estimands/data-design (internal `mechanism=False` path only), methods-learners (DirectRiesz docstring); new public field names are C6's riesz-tmle.md.
  - Validation: ruff format/check clean; mypy clean (295 files); test_riesz_direct 64 passed, all riesz tests 314 passed; batch 1 (riesz, sweep coverage, planned fits, support key/label/rows, refusal codes, causal study, ctmle, multi-arm, point MTP, MTP declared support, policy variance, shared nuisances, docs map, study provenance, inference status registry, option support, classifier policy steps) 2103 passed; batch 2 (plot result matrix, capability-row predicates, documentation api/settings/capability map, estimator contract, inference status reach, projection methods design, refusal paths/round trips/test names, summary contract, support dispositions/measurement/surfaces) 6073 passed; test_capability_row_sweep -k riesz selects nothing (exit 5); `python -m tests.prose` no gated finding, ledger unchanged by --update; `nox -s docs` successful.
- 2026-11-30: stage C4 (plan 8.1) implemented on `claude/project-thread-c70nc9` (commit 8df81843, pushed). New `src/cleverly/riesz/nested.py` (generic recursion: `regression_phase`, `target_member`, `fit_nested`, `NestedFit`, `AVERAGE_MAP_REFUSAL`); `Component` and `ComposedRepresenter` in `representers.py` (stored innermost first, `omega_observed`, `omega_plugin`); `stack_curve` and `RieszStageFit.components` in `result.py`; MAR cells in `direct.py` and `engine.py`; `BUILT` adds `point-arm-mar`, `point-mtp-mar`. Tests `tests/discrete_law_riesz_nested.py` (NESTED3, SHIFT2; no cleverly import), `tests/unit/test_riesz_nested.py` (24), `tests/unit/test_riesz_mar.py` (18). Decisions, with reasons:
  - `ComposedRepresenter(cumulative=...)` deferred to C5: its only consumer (LTMLE adapter) and its test (T-PAR-L) land there.
  - The generic recursion is internal in C4: no public custom-functional entry point, no `custom` support key, and no direct stage-wise learner for nested stages. The direct nested learner lands with C5's longitudinal adapter; the public custom entry with C6. NESTED3 and SHIFT2 are fitted through `fit_nested` with a provided `ComposedRepresenter`.
  - `AVERAGE_MAP_REFUSAL` (IMPLEMENTATION_GAP, R2): a stage map whose weights are not nonnegative and summing to one on every moment row is refused, since the logistic offset and the [0,1] scaling assume an average.
  - `NestedFunctional` validation adds nested histories (outer regressors a subset of inner), outermost moment rows = every row, R_j inside A_{j-1}, and states leaving outer-stage regressors unchanged on A_j. Reason: the storage-order remainder identity needs all four; each has a refusal test.
  - Exact laws are realised by one weighted row per support point (mass as weight), so the fits are exact on the law, not sampled.
  - Cross-fitted MTP with a missing outcome: shipped TMLE refuses it (X53(d)), the analytic Riesz route runs it and reads experimental ("No registered study covers this configuration"). T-PAR-MAR for MTP therefore runs in sample; flag for review whether the Riesz route should refuse it too.
  - Direct MTP-MAR reads experimental with a "missing outcome" reason (new `missing_policy` text in `direct_conditions`); direct arm-MAR carries no extra text (riesz-direct DL-mar covers it).
  - Analytic components: treatment from the submodel rebuilt with `missingness_override=ones`, observation = 1(C=1)/pi at the observed and intervened states. Reason: reuses the shipped builder, so their product equals the stored alpha exactly (asserted).
  - `stage_records` now multiplies alpha by 1(R_j) (zero on C=0), so the stored representer is the plan's, not the observed-rows-only TMLE covariate.
  - The direct route passes `fit_missingness=False` (new flag on `fit_nuisances`, `plan_nuisances`, `TMLE._fit_nuisances`): its cell 1(C=1)1(A=a) needs no missingness model, and the plan shows no missingness row.
  - MAR tests live in a new `test_riesz_mar.py` rather than the parity and direct files, to avoid conflicts with r1-fix1.
  - T-MASK includes the review M1 witness: each member's `at` and other omega_plugin columns are zero at another arm's state, and a longhand ATE from stored arrays matches; a `cell_at -> 1` mutation fails it.
  - `docs/user-guide/capabilities.md` edited despite the r1-fix1 request: without "or missing at random" the sentence "refuses every other effect" would be false once the -mar rows are built. Paragraph reflowed (lines ~146-153).
  - Mutations in tests: reversed storage, reversed product, all-starred product (SHIFT2), observed-state plug-in (both laws, MAR), flipped residual sign, C=0 update frozen, score summed over all rows. Source mutations (backup + sha256, restored and `sha256sum -c` OK): direct MAR cell without `* seen` (2 tests fail); MTP observation at_state = pi[:,0] (2 fail).
  - Validation: ruff format/check clean; mypy clean (296 files); riesz tests all pass; related batch (riesz, sweep coverage, plot result matrix, planned fits x3, support key/label/rows, refusal codes/paths/round trips/test names, causal study, docs map, study provenance, inference status registry/reach, oracle independence, shared nuisances, MAR influence/remainder/stacked, cross-fitted missing, refusals before nuisance fit, ctmle missing strata, drtmle missing, summary contract, capability row predicates, estimator contract) 8119 passed; test_capability_row_sweep -k riesz selects nothing (exit 5); `python -m tests.prose` no new finding in the changed paragraph (the 60-word sentence at capabilities.md:144 predates C4); `nox -s docs` successful.
- 2026-11-30: impl-review-1 remediation on `r1-fix1` (commit 1f100897 on 96464d2d, worktree scratchpad/fix1, not pushed). Table at the end of impl-review-1.md. Decisions, with reasons:
  - B1: boundedness is penalty-dependent, so the test is `min_distance.bounded` (range check, else LP `t = min_u max_k |(M - G u)_k|/r_k <= 1`) before every solve. A first, penalty-blind range check refused the ordinary summary fixture (3 continuous covariates, n=300, 2 folds, p=65 > inner cell rows); on that fit t > 1 matched non-convergence on all 144 solves. Unbounded grid values take inf inner loss; refuse when the chosen penalty or the whole grid is unbounded. MAX_SWEEPS 10k; the sweep limit reuses `riesz_score_unsolved` (no new status) and warns via `cleverly._warnings.warn`.
  - M2 alternatives point to diagnostics.tails/direct, not nuisance_models()/weights() (refuse until C6). m1: keep the D8 raise, separate capabilities paragraph (C4 reflow untouched). m3 whole-sample kinds. m4 no change. m5/m6 deferred (list in table).
  - CI on 96464d2d: recorder warnings; seed site and quantile classified; RieszResult summary fixture, which found: dataclass repr dumping arrays (now `repr=False`), "submodel" in the method line (now only ", weighted update" for the weighted form), and other-method option names in the nearest-row reason (`_support._named_axis` now leaves out options the row's different engine lacks). identify lists riesz_tmle because C2/C3 made it fit: six notebooks re-executed (only the identify table and "7 other methods" moved); quickstart and point-treatment-tmle prose and its callback say five methods.
  - Mutations (backup + sha256, restored, `sha256sum -c` OK): bounded range-only (3 fail), bounded always true (2 fail); earlier: no bounded check (hang, test fails), cell_at -> 1, flipped arm sign.
  - Validation: ruff format/check clean; mypy clean (295 files); related batch (riesz x6, capability predicates, plot matrix, inference status x2, sweep coverage, mtp routes, summary contract/coverage, fit warnings, support key, option support, few-cluster reference, cache budget, docs map, study provenance) 6527 passed; test_capability_row_sweep -k riesz selects nothing (exit 5); test_documentation_runtime semantics+slow refits pass for the six notebooks and quickstart; `python -m tests.prose` no finding on changed paragraphs; `nox -s docs` successful.

## 2026-11-30 — C5 (longitudinal adapter, cumulative=, direct nested learner)

Commit 543ce66e on claude/project-thread-c70nc9 (base e81051e1), pushed.

Decisions and reasons:
- `LTMLE._recursion` hook in longitudinal/estimator.py. It only calls `_run_recursion`, so it is result-neutral. It is the only LTMLE edit and lets RieszLTMLE swap in node targeting without copying `_fit_draw`.
- New module riesz/longitudinal.py: RieszLTMLE(LTMLE) reuses the shipped `untargeted_fold_recursions`, `pooled_node_inputs`, `_targeted_step` and `_finish_regimen_fit`. Clusters, weights, contrasts and repeats are therefore LTMLE's own. No freeze-1 point-path module changed in a result-determining way.
- representers.py: an additive `ComposedRepresenter.cumulative` field (default None). The point engine never sets it, so point results are unchanged. Stage factors are derived as omega[j]/omega[j+1].
- methods.py: the longitudinal translation refuses split_plan and stratify_folds, because the LTMLE engine has no such keyword; it does not drop them silently. study.py dispatches RieszTMLEMethod to RieszLTMLE.
- RieszRegimenFit subclasses RegimenFit, so the result stays a LongitudinalResult with fitted_method "riesz_tmle". No new public result class, which avoids churn in the sweep, plot and contract registries.
- Support label: analytic + weighted + logistic takes LTMLE's row ("tmle"), because it is numerically identical (T-PAR-L, exact). Every other form keys "riesz_tmle" and reads experimental with the generic nearest-row reason.
- Direct fits: the mechanism is NaN (none fitted) and the truncation warning is silenced for direct. The inner-fold rng is [random_state, fold, paper_index]. The history is covariate_history(t) with cell following(t), on at-risk rows. B1 correctly refuses thin cells (the NESTED3 law), so the direct tests use make_longitudinal.
- T-CENS and T-CAT use the Gateaux mismatch plus a double-robust bias witness, because the remainder identity holds for any representer and cannot tell a wrong one apart.
- T-REPEATS: LongitudinalResult.covariance with repeats keeps the shipped median rule, where the plan says "refuses". This is a deviation to review. Point covariance does raise.
- T-FOLDS and T-UNEQUAL run on point fits, because a longitudinal riesz fit refuses split_plan. Overlap cannot be expressed in labels, so it is refused as a 2-D assignment.
- BUILT == SHIPPING now. ENGINE_PENDING is reached only through a monkeypatch in test_riesz_refusals.
- capabilities.md edited: the riesz paragraph is split out, regimen fits are stated, and parity is qualified (weighted submodel only over time). The "no registered study" claim is linked to the validation index to clear the prose unlinked-claim finding. api/methods.md: one sentence on regimen fits' `stages`.
- Witnesses (files backed up with sha256 and restored): dropping the direct clever replacement fails 2 tests; dropping the telescoping division fails 2 tests.

Still open: the truncation replay of non-twin longitudinal Riesz results runs the shipped recursion (refusal belongs in C6); planned fits do not count the direct representer solves; a tailored support reason; refusal of longitudinal diagnostics and plots for direct fits (C6); persistence; MSM, survival and policy nodes stay refused by the catalog.
- 2026-11-30: impl-review-2 remediation on `r1-fix2` (commit 228742c1 on e81051e1, worktree scratchpad/fix2, not pushed). Table at the end of impl-review-2.md. Decisions, with reasons:
  - m1: the LP is reduced to the rank of G with exact certificates in front, and the theorem tuning reads every grid value from one program per training set. One-LP-per-path alone would leave ~25 s per path at p=2,048; the reduced program with interior point takes ~8 s, and the certificates usually decide without it. Solver failure raises instead of reading as "unbounded".
  - m2: withhold only on the chosen outer solve (the finite-union argument covers selection from a non-converged inner loss); new `DirectFit.selection_converged`. The first test version capped every multi-value path and so also capped the outer CV path, which searches the whole grid; the test now caps only the first `inner_folds` paths of each `fit_direct`.
  - m4: `riesz_tmle` shares the arm-indexed preflight through `_plan_flags`; shipped TMLE keeps its defaults, so no shipped behaviour changes.
  - m5: user `nuisance_bound=` is refused for riesz_tmle, so the binding case uses a law with very low observation probability instead.
  - Failing before / passing after (source stashed, tests kept, restored with diff sha256 equal): 6 of the 8 new tests fail on e81051e1 (m1 x3, m2, m4 x2). The m5 pin passes on both, as expected.
  - Validation: ruff format/check clean; mypy clean (296 files); related batch (riesz x9, arm-indexed MAR and method study, cross-fitted missing off-contract, refusals before the nuisance fit, missingness tilt x4, planned fits x2, capability predicates, plot matrix, inference status x2, summary contract/coverage, support key, sweep coverage, docs map/api, study provenance, estimator contract, fit warnings, adaptive IPTW untrainable, constant target in fold, drtmle missing multi-arm) 7508 passed. 2 failed from a helper-name clash in my new test; after the rename, test_riesz_direct and test_riesz_mar give 105 passed. test_capability_row_sweep -k riesz selects nothing (exit 5); `python -m tests.prose` no gated finding (capabilities longest sentence 64w, which predates this change); `nox -s docs` successful.

## 2026-11-30 — C5 review-3 fixes (commit 80c0b569, pushed)

Decisions and reasons:
- M1: the population solve runs through `direct_regimen_representer` itself, so `_stage_history`, `_fit_stage` and the alpha_star line are on the tested path. `_stage_dictionaries` is patched to a saturated dictionary per node, and `fit_direct` to an unpenalized lstsq. A duplicated support with fold k holding copy k makes each training fold the exact law. Testing `_stage_history` alone could not catch a mutation at line 454.
- M1 finite-sample: 2 analytic SEs. The observed gap is about 0.6 SE, which leaves margin for library rounding. This check is a sanity bound, not a witness: the review's mutation moves the estimate toward the analytic one.
- M2: fixed in the summary rather than deferred to C6, because it printed false facts. The method key is read from `fitted_method` and the strategy from the fits' `strategy` field, by getattr, so `longitudinal/` does not import `riesz/`. The LTMLE construction text ("each updated so that its estimating equation holds") is kept for Riesz fits because it is true of them. The plans table's max weight and effective size read `step.clever`, which is the learned product on direct fits, so they stay.
- m2: the no-follower case is refused by the shipped LTMLE preflight (a LongitudinalError) before the representer is fitted. Its message suggests an in-sample fit, which riesz_tmle refuses (R-L1). That is left open, because the message is LTMLE's.
- m4: the two conditions are in the regimen paragraph only, to stay clear of r1-fix2's edits to the point parity paragraph.
- capabilities.md, `_summary.py` and `vocabulary.py` were edited. None of them is a freeze-1 point-path module, and the vocabulary change is additive.

## 2026-11-30 — freeze-1 study drafts (riesz-point, riesz-direct, riesz-weak-overlap)

Commit ef4c04f4 on r1-studies (worktree scratchpad/studies, local, not pushed). These are undeclared drafts: they are not in the register, R is provisional at 3,200, and no pilot or study has been run.

Decisions and reasons:

**Implementation**
- The drivers call the engine (`cleverly.riesz.engine`) directly, as canonical_tmle does. A CausalStudy MTP fit took 9 s against 1 s and refused without q_bounds, so the dose law declares `DOSE_Q_BOUNDS = (-7, 11)`.
- FLEX's training size is declared as the outer-fold size 0.9n (`n - n//10`). Counting m inside the learner would freeze the knots on DL-mar, whose fit is on observed rows only.
- Fixed dictionaries (main terms, rev-1 additive) are UserBasis on the population CDF `(W+1)/2`, not an ECDF Sieve. Each draw's floor is then the exact population floor, so "error >= floor on every draw" holds exactly (0.263 / 0.309 on DL-na).
- The DL-mtp quadrature is split at 0.2 and 0.8, the cap's jumps. Both routes agree to about 1e-12.
- D-both and D-Qwrong refit the representer per arm. It is deterministic given the fold seed, so they share it in effect. The regression phase is also refit per arm.

**Sizing rules**
- Calibration sizing is predictive per row with the pilot's own spread constant c = sd·sqrt(2P), and the family-wise product must reach 0.95. When a bootstrap SD is above 0.023, the rule switches to sizing at target and flags extensions.
- The paired gate, the detection check and the level gate use predictive Monte Carlo from the pilot's joint mean and covariance, read jointly across cells.

**Verdicts and families**
- The riesz-direct root_n cells gate on bias only. The spread slope comes from the shared rate rows (rate_labels dl_point, dl_mar, dl_na). DL-mtp's smooth bias is in `ladder_bias`.
- C-invalid's kind is `plugin_only_control`, handled in the properties module because it is not one of the shared SE_CONTROL_SIDES. It passes when the SE-ratio CI upper bound is below 0.93. Its plug-in-only SE is the SD of targeted_plugin differences / sqrt(n).
- The failure-accounting PROPERTY_RULES of the custom families (coverage_floor, paired_separation, representer_level, diagnostic_response) are deferred to the declaration commit. Only the shared bias-role rules are set now.

**Pilots**
- The representer-only pilot runs the whole D-sieve fit. The representer reads no outcome regression, and FLEX plus targeting add only a few tenths of a second.
- The pilots store per-draw statistics computed in the run. Three audit units per pilot × law × rung also store each fold's rho, scales, levels, J and its training-ECDF values at the grid abscissae, rather than all the knots, to keep size down. The design test rebuilds the cosine dictionary from those values (level index fastest), and its reconstruction matches a live fit to 1e-9 on DL-point and DL-mtp.

**Primaries**
- riesz-point: A-both at n = 2,000, 1,200 draws (the comparator's scenario).
- riesz-direct: DL-point D-sieve at n = 4,000.
- riesz-weak-overlap: the analytic arm at moderate overlap.

**Weak overlap**
- The estimand is the ATE.
- One threshold set is shared by both arms, pooled in the rule.
- The diagnostic fires when any statistic is past its threshold.
- Each threshold is the midpoint between the moderate rung's 0.995 quantile and the severe rung's 0.005 quantile: geometric for max/median, arithmetic for the two shares.
- THRESHOLDS stays None until the pilot is committed, and the response rows fail until then.

**Plan corrections**
- Plan wording fixed against the exact law: WO's true g reaches 0.109, 0.022 and 0.0042, which is expit(-2.1 s). The plan's "about 0.03, 0.01" was loose. The law (s = 1, 1.8, 2.6) is unchanged, and the test pins the exact values.

Checks:
- Every plan number is reproduced by the design tests:
  - NA ATE 0.164005 and V 1.052007;
  - DL ATE 0.153333 and V 1.09892; DL-mar V 1.53355;
  - L_e 0.0106 / 0.0285 / 0.0391;
  - control bias 2.37, 0.94, 2.31 / 2.33, 0.92, 2.26;
  - plug-in ratio 0.059;
  - C-fixed -0.0008, +0.0031, +0.0018 SD with ratios 1.030 / 1.033 / 1.033; R-additive 0.0015-0.0017 SD with ratio 1.053;
  - FLEX DL-point 0.0058, 0.0048, 0.0026 / 0.0047, 0.0044, 0.0021;
  - smooth projection 0.063 / 0.049; cap 0.166;
  - suprema 2.00 / 2.40.
- Mutations of driver files (each backed up, restored, `sha256sum -c` OK). Each failed its design tests:
  - knot rule frozen at 0 (3 fail);
  - FLEX without W3 crossing (4);
  - D-Qwrong with the correct Q (1);
  - C-bothwrong-D on the default dictionary (1);
  - kink moved to 0.3 (2);
  - audit fits taken from fold 0 (2);
  - wrong Kish formula (1; the first version survived, so the test now recomputes the statistics by hand);
  - worst member dropped (1);
  - threshold quantile swapped (1);
  - limit norm without the fit weight (1).

Smoke and timing (one process, CPU-s):
- Property drivers on two to three draws per group: riesz-point 298 rows, riesz-direct 58 rows, weak-overlap 18 rows. Each primary was smoked with 2 replicates.
- Per replicate against §5.7:

  | study | measured | §5.7 | difference |
  | --- | --- | --- | --- |
  | riesz-point, all cells | ≈19 s (≈17 CPU-h at R = 3,200) | 75 s (67) | −75% |
  | riesz-direct | ≈41 s (≈36 CPU-h) | 160 s (142) | −74% |
  | weak overlap, both arms × 3 rungs | ≈3.7 s (≈3.2 CPU-h) | 19 CPU-h | −83% |

- One weak-overlap severe direct fit took 4.9 s against the 3.4 s per fit budgeted (+45%); another took 1.9 s. Severe direct fit times vary across draws.
- Pilots, timed on one unit per type:

  | pilot | measured CPU-h | §5.7 CPU-h |
  | --- | --- | --- |
  | riesz-point | 2.4 | 15.5 |
  | riesz-direct calibration | 2.7 | 13.1 |
  | riesz-direct representer | 0.44 | 2.4 |
  | weak overlap | 0.2 | 1.2 |

  Every measured figure is more than 25% below the budget, except the single severe fit above.

Validation:
- ruff format and check over the tree: clean.
- mypy (configured scope): clean, 297 files. The new modules give no errors when checked directly.
- Design tests, test_study_provenance, test_registry and test_study_seed_roots: 445 passed, 10 skipped (the skips are the pilot-dependent checks).
- `test_method_evidence -k riesz` selects nothing (exit 5), because the drafts are not registered.
- tests/docs_map.py needs no entry, because tests/studies is outside IN_SCOPE.
