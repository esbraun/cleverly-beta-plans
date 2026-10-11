# RM39a2 inventory of comparator calls at f1840adc

Read-only survey by a subagent, 2026-10-11. Line numbers at f1840adc.

## Inventory of comparator-calling R runners and adapters under `tests/canonical/`

All paths below are relative to `/home/claude/cleverly-tmle/tests/canonical/`. I read every file in full, except the embedded harness copies in the three off-harness runners, where I read only the parts that matter here.

**Behaviour shared by every harness runner (applies to column 5 and column 7 for each one):**
- Each runner calls `study_fitter` or `study_stream`. `fit_one` then runs inside `study_fit_group` (`study_harness.R:296-339`).
- That code runs in a forked child. The fork comes from the runner's `parallel::mclapply`, from `study_map`'s `parallel::mclapply` (`study_harness.R:420`), or from `study_fork`'s `parallel::mcparallel` (`study_harness.R:141`).
- The fit is wrapped by `tryCatch` at `study_harness.R:307-326`. Its handler writes `_fatal` (`:323`) and re-raises the original condition with `stop(condition)` at `:324`. That re-raise does not use `call. = FALSE`.
- `study_fork` re-raises a `try-error` at `:146` (`stop(as.character(value), call. = FALSE)`) and at `:147` (`stop(condition)`).
- `study_stream` (`:613`) reaches `mclapply` through `study_retry` → `study_map`.
- The three off-harness runners carry a byte-identical copy of this block. Their line numbers are given in their rows.

So in column 5, "harness only" means there is no wrapper in the file beyond this shared one. In column 7, "fork" means "inside a forked child via the harness".

### Table 1: Runners and adapters

| # | path | kind | sources | comparator calls in THIS file (line: call) | re-signal wrapper | contract stops / asserts outside the call | parallel around call |
|---|---|---|---|---|---|---|---|
| A1 | `lmtp_crossfit_adapter.R` | adapter (`lmtp_tmle_with_folds`, `fold_list`, `check_supplied_density_ratios`, `lmtp_internal`) | — | `:9 getFromNamespace(name,"lmtp")`; `:106 lmtp::lmtp_control(` (default arg); `:144 lmtp_internal("LmtpTask")` + `:145 Task$new(`; `:164 lmtp_internal("cf_density_ratios")(`; `:172 lmtp_internal("cf_tmle")(`; `:180,:181 get_folded_data`; `:194 current_trt`; `:221 predict(regressions$fits[[fold]][[1]]…)`; `:230 lmtp_internal("theta_dr")(` | none | `:10` (internal missing); `fold_list` `:17`, `:22`; `check_supplied_density_ratios` `:29`, `:40`, `:47`, `:56`, `:67` (called at `:169`, between `cf_density_ratios` and `cf_tmle`); `:113`, `:115`, `:117`, `:122`, `:130`, `:137` (cluster split across folds); `:176` (`.return_full_fits`); `:197` (history columns); `:216` (regression count); `:223` (plug-in outside [0,1]); `:228` (coverage) | No in-file future or mclapply. lmtp's `cf_*` functions are future-aware internally (not verifiable here: no lmtp source in the repo). Every caller sets `future::plan(future::sequential)` at line 2. |
| A2 | `lmtp_policy_adapter.R` | adapter (`lmtp_policy_tmle`, `screen_policy_ratios`, `allocate_copies`) | `lmtp_crossfit_adapter.R` (`:27`) | `:82 lmtp::lmtp_control(` (default); `:119 LmtpTask` + `:120 Task$new(`; `:136 fold_list`; `:138 lmtp_internal("cf_tmle")(`; `:149 current_trt`; `:152 predict(`; `:154 lmtp_internal("theta_dr")(`. Never calls `cf_density_ratios`. | none | `screen_policy_ratios` `:32`, `:36`, `:42`, `:49` (called at `:99`); `allocate_copies` `:62`; `:93`, `:96`; `:112` (copy ratio mismatch); `:144` (prediction reached lmtp's 1e-5 bound, checked after `cf_tmle`) | same as A1 |
| A3 | `lmtp_mtp_adapter.R` | adapter (`lmtp_mtp_tmle`) | `lmtp_policy_adapter.R` (`:14`) → A1 | `:59 lmtp_policy_tmle(` (via `lmtp_policy_adapter:lmtp_policy_tmle`); `:71 lmtp::lmtp_control(` | none | `mtp_draws` `:20`, `:22`; `mtp_ratios` `:33`, `:35` | same as A1 |
| A4 | `lmtp_held_survival_adapter.R` | adapter (`lmtp_held_survival_tmle`) | `lmtp_policy_adapter.R` (`:20`) → A1 | `:66 LmtpTask` + `:67 Task$new(`; `:83 fold_list`; `:85 lmtp::lmtp_control(`; `:88 lmtp_internal("cf_tmle")(`; `:92 current_trt`; `:97 predict(`; `:100 lmtp_internal("theta_dr")(` | none | `:38`, `:39`, `:43` (first-node ratio mean), `:45`; `:98` (plug-in coverage) | same as A1 |
| A5 | `lmtp_competing_adapter.R` | adapter (`lmtp_competing_tmle_with_folds`, `lmtp_direct_learner`) | none itself; requires A1 to be sourced first (guard at `:15-17`) | Runs at source time: `:115 SuperLearner::SuperLearner(` and `:120 SuperLearner.CV.control`, inside `check_direct_learner_matches_superlearner` (called at `:143`). Namespace patch: `:146-148` replaces `lmtp:::run_ensemble`. Fit path: `:164 lmtp::lmtp_control(` (default); `:191 LmtpTask` + `:192 Task$new(`; `:214 cf_density_ratios`; `:224 cf_tmle`; `:233-234 get_folded_data`; `:247 current_trt`; `:256 predict(`; `:265 theta_dr`. `glm.fit`/`lm.fit` at `:47`/`:49` are base R. | none | `:16` (source order); `:29`, `:31`, `:52` (rank deficient); `:131` (SuperLearner equivalence, source time); `:171`, `:179`; `:217`, `:219`, plus `check_supplied_density_ratios` from A1 called at `:220`; `:228`; `:242`; `:251`; `:258`; `:263` | same as A1 |
| A6 | `lmtp_point_adapter.R` | adapter (`lmtp_point_tmle`) | — | `:4 getFromNamespace`; `:23 LmtpTask` + `:24 Task$new(`; `:40 lmtp_control(` (unqualified); `:47 cf_density_ratios`; `:61 cf_tmle`; `:65 predict(`; `:69 theta_dr`; `:81 task$rescale` | none | `:5`; `:21`; `:52`, `:55`, `:58` (after `cf_density_ratios`, before `cf_tmle`); `:67` (invalid plug-in) | same as A1 |
| A7 | `lmtp_weighted_glm_adapter.R` | adapter (`SL.weighted.glm` learner, invoked by lmtp/SuperLearner) | — | `:29 SuperLearner::SL.glm(`; `:48 stats::predict` | none | `:14`, `:18` (`weighted_glm_design`); `:45` | n/a |
| A8 | `ltmle_regimen_adapter.R` | adapter (`regimen_arms`, `regimen_mechanism`, `regimen_ltmle_fit`) | — | `:83 do.call(ltmle, arguments)` inside `regimen_ltmle_fit`; `:116 summary(targeted)` | `withCallingHandlers` `:82-90`: muffles warnings matching "Cnodes\|censoring" (`:85-86`); any other warning becomes `stop(sprintf("unexpected ltmle warning…"))` at `:88` (no `call. = FALSE`) | `:95` (cumulative g bound activated). `regimen_arms`/`regimen_mechanism` have no stops. | none in-file |
| A9 | `tmle_point_adapter.R` | adapter (`tmle_point_rows`, post-fit transcription) | — | none (reads `fit$estimates`) | none | `:8`, `:11`, `:14` (qn in (0,1)), `:17` (weights), `:47` (truth join), `:55`, `:58`, `:61` | n/a |
| A10 | `tmle_continuous_point_adapter.R` | adapter (`tmle_continuous_point_rows`) | — | none | none | `:8`, `:11`, `:13`, `:15`, `:32` (truth join), `:43`, `:46` | n/a |
| A11 | `multi_arm_helpers.R` | adapter (`multi_arm_rows_from_moments`, `multi_arm_rows_from_tmle`) | — | none (reads `fit$estimates`, `fit$initial_psi`) | none | `stopifnot` `:5`; `stop` `:96` | n/a |
| R1 | `categorical_ltmle_runner.R` | runner (`study_stream` `:164`) | A1 `:3`, harness `:4` | `:78 lmtp_tmle_with_folds(` (via `lmtp_crossfit_adapter:lmtp_tmle_with_folds`); `:90 lmtp_control(` | harness only | `:44` (unknown plan); `:50`, `:57`, `:59` (mechanism lookups, evaluated in the `density_ratios` argument at `:89` before the fit); `:98` (fold retention); `:105` (truth join) | `future::plan(sequential)` `:2`; fork |
| R2 | `longitudinal_mtp_runner.R` | runner (`study_stream` `:112`) | A3 `:3` (→A2→A1), harness `:4` | `:70 lmtp_mtp_tmle(` (via `lmtp_mtp_adapter:lmtp_mtp_tmle` → `lmtp_policy_adapter:lmtp_policy_tmle`) | harness only | `:36` (truth join) | plan(sequential) `:2`; fork |
| R3 | `point_survival_policies_runner.R` | runner (`study_stream` `:128`) | A4 `:3` (→A2→A1), harness `:4` | `:78 lmtp_held_survival_tmle(` (via `lmtp_held_survival_adapter:lmtp_held_survival_tmle`) | harness only | `:29` (truth join) | plan(sequential) `:2`; fork |
| R4 | `point_survival_runner.R` | runner (`study_stream` `:126`) | harness `:2` | `:93 do.call(survtmle, c(arguments, list(returnIC = TRUE)))`; `:94 do.call(survtmle, …, Gcomp = TRUE)` | No re-signal. Both calls are wrapped in `suppressWarnings(` at `:93`/`:94`, which suppresses warnings rather than promoting them. | `:34` (`check_estimation_rows`, called at `:87` before the fit); `:40` (truth join) | fork |
| R5 | `policy_point_mtp_runner.R` | runner (`study_stream` `:111`) | A3 `:3`, harness `:4` | `:76 lmtp_mtp_tmle(` (via A3/A2); custom learner `SL.glm.quadratic` → `:31 SuperLearner::SL.glm(` | harness only | `:25` (no column A); `:42` (truth join) | plan(sequential) `:2`; fork |
| R6 | `stochastic_categorical_ltmle_runner.R` | runner (`study_stream` `:222`) | A2 `:3` (→A1), harness `:4` | `:114 lmtp_policy_tmle(` (via `lmtp_policy_adapter:lmtp_policy_tmle`), `:126 lmtp_control(`; `:141 lmtp_tmle_with_folds(` (via A1), `:153 lmtp_control(`; `:107 allocate_copies` (A2) | harness only | `:60`, `:67`, `:69` (g lookups); `:81` (policy lookup); `:95` (unknown plan); `:169` (truth join) | plan(sequential) `:2`; fork |
| R7 | `drtmle/run_drtmle.R` (off-harness) | in-place runner (embedded harness copy; `study_retry` `:627`) | none | `:537 drtmle::drtmle(`; `:519-527 install_folds` patches `drtmle:::make_validRows` via `utils::assignInNamespace` (`:522`), restored by `on.exit` `:536` | Embedded `study_fit_group` `tryCatch` `:273` with `stop(condition)` `:290`; `study_fork` `:112`/`:113` (`:112` has `call. = FALSE`). No per-fit wrapper. | `stopifnot` `:523` (inside the patched `make_validRows`); `:533` (truth); `:564` (non-finite score, after the fit); `:566` (propensity bound active, `gn1` outside (0.01, 0.99), checked after the fit); after the run: `:630`, `:634` | `use_future = FALSE` `:557`; fork via `study_map` `parallel::mclapply` `:386` / `mcparallel` `:107` |
| R8 | `ctmle3_oat/run_ctmle3_oat.R` (off-harness) | in-place runner (`study_retry` `:605`) | none | `:540 tmle3(tmle_oat_TSM_all(), …)`; `:539 Lrnr_glm$new()` | `fit_group` `tryCatch` `:588-594` → `stop(sprintf("%s replicate %s: %s", …), call. = FALSE)` `:590-593`; embedded `study_fit_group` `tryCatch` `:278` / `stop(condition)` `:295`; `study_fork` `:117`/`:118` | `:514` (usage); `:535` (truth); `:542` (two means); after the run: `:608`, `:611` | fork via `mclapply` `:391` / `mcparallel` `:112` |
| R9 | `ctmle_selector/run_ctmle.R` (off-harness) | in-place runner (`study_retry` `:622`) | none | `:552 ctmleDiscrete(` (`glm(` at `:543` is base R for the initial Q) | `fit_group` `tryCatch` `:605-611` → `stop(…, call. = FALSE)` `:607-610` (seeded at `:604`); embedded `tryCatch` `:273` / `stop(condition)` `:290`; `study_fork` `:112`/`:113` | `:540` (truth); `selection_folds` `:521`, `:524`, `:528`, `:532` (called at `:546` before the fit); after the run: `:627`, `:629` | fork via `mclapply` `:386` |
| R10 | `drtmle_composite/run_study.R` | runner (`study_fitter` `:95`) | harness `:2`, A11 `:3` | `:44 drtmle::drtmle(` | harness only | `:27` (no truth); `:79` (no `out$tmle` row) | `use_future = FALSE` `:65`; `mclapply` `:93` |
| R11 | `drtmle_mar/run_study.R` | runner (`:79`) | harness `:2` | `:14 drtmle::drtmle(` | harness only | `:50` (truth) | `use_future = FALSE` `:35`; `mclapply` `:77` |
| R12 | `drtmle_mar_multi_arm/run_study.R` | runner (`:57`) | harness `:2`, A11 `:3` | `:21 drtmle::drtmle(` | harness only | `:17` (truth) | `use_future = FALSE` `:42`; `mclapply` `:55` |
| R13 | `drtmle_stratified/run_drtmle_stratified.R` | runner (`:115`) | harness `:2` | `:40 drtmle::drtmle(`; `install_folds` `:14-22` (`assignInNamespace` `:17`, restored by `on.exit` `:39`) | harness only | `stopifnot` `:18` (patched `make_validRows`); `:26` (truth, via `truth_for` at `:72`, after the fit); `stopifnot` `:105` | `use_future = FALSE` `:59`; `mclapply` `:114` |
| R14 | `known_mechanism/run_study.R` | runner (`:99`) | harness `:2`, A9 `:3` | `:66 tmle::tmle(` | harness only | Top level: `:17`, `:19`, `:21` (`gn1` outside [0.25, 0.70], a bound check). In `fit_one`: `:63`. `conditional_row`: `:26`, `:30`, `:37`. `tmle_point_rows` (A9) at `:79`. | `mclapply` `:97` |
| R15 | `known_mechanism_drtmle/run_study.R` | runner (`:104`) | harness `:2` | `:32 drtmle::drtmle(` | harness only | `:24` (scenario); `:30` (tolg floor would bind, before the fit); `:75` (truth) | `use_future = FALSE` `:52`; `mclapply` `:102` |
| R16 | `known_node_mechanisms/run_study.R` | runner (`:128`) | harness `:2` (does **not** source A8) | `:38 ltmle(`; `BinaryToCensoring` `:32`, `:35` | harness only (no warning handler) | `:54` (cumulative g bound); `:75` (truth); `:103` (scenario) | `mclapply` `:126` |
| R17 | `lmtp_clustered_ltmle/run_study.R` | runner (`study_stream` `:142`) | A1 `:3`, harness `:4`, A8 `:5` (only `regimen_arms` at `:52`) | `:55 lmtp_tmle_with_folds(` (via A1); `:69 lmtp_control(`; ife arithmetic on estimates at `:131` | harness only | `:77` (folds); `:80` (ife id); `:86` (ife clustered SE ≠ cluster-sum SE); `:95` (truth) | plan(sequential) `:2`; fork |
| R18 | `lmtp_clustered_tmle/run_study.R` | runner (`study_stream` `:92`) | A1 `:3`, harness `:4` | `:24 lmtp_tmle_with_folds(` (via A1); `:36 lmtp_control(`; ife subtraction at `:83` | harness only | `:13` (truth); `:44` (folds); `:47` (ife id) | plan(sequential) `:2`; fork |
| R19 | `lmtp_ltmle/run_study.R` | runner (`study_stream` `:149`) | A1 `:3`, harness `:4`, A8 `:5` (`regimen_arms` `:55`) | `:58 lmtp_tmle_with_folds(` (via A1); `:71 lmtp_control(` | harness only | `:79` (folds); `:90` (truth) | plan(sequential) `:2`; fork |
| R20 | `lmtp_ltmle_competing/run_study.R` | runner (`study_stream` `:214`, `chunk_lines = 512000`) | A1 `:3`, A5 `:4`, harness `:5`, A8 `:6` (`regimen_arms` `:95`) | `:101 lmtp_competing_tmle_with_folds(` (via `lmtp_competing_adapter`); `:115 lmtp_control(`. A5 also runs its SuperLearner check at source time. | harness only | `:123` (folds); `:138` (truth) | plan(sequential) `:2`; fork |
| R21 | `lmtp_ltmle_msm/run_study.R` | runner (`study_stream` `:128`) | A1, harness, A8 (`regimen_arms` `:52`) | `:55 lmtp_tmle_with_folds(` (via A1); `:68 lmtp_control(` | harness only | `:76` (folds); `:94` (`lm.wfit` projection check); `:106` (truth) | plan(sequential) `:2`; fork |
| R22 | `lmtp_ltmle_survival/run_study.R` | runner (`study_stream` `:181`) | A1, harness, A8 (`regimen_arms` `:60`) | `:63 lmtp_tmle_with_folds(` (via A1); `:79 lmtp_control(` | harness only | `:87` (folds); `:104` (truth) | plan(sequential) `:2`; fork |
| R23 | `lmtp_regimes/run_study.R` | runner (`study_stream` `:81`) | A6 `:3`, harness `:4` | `:29 lmtp_point_tmle(` (via `lmtp_point_adapter:lmtp_point_tmle`) | harness only | `:14` (truth) | plan(sequential) `:2`; fork |
| R24 | `lmtp_shift/run_study.R` | runner (`study_stream` `:137`) | A6, harness | `:64 lmtp_point_tmle(` (via A6); custom learner `SL.glm.quadratic` → `:21 SuperLearner::SL.glm(` | harness only | `:42` (truth) | plan(sequential) `:2`; fork |
| R25 | `stochastic_regimes/run_study.R` | runner (`study_stream` `:109`) | A6, harness | `:54 lmtp_point_tmle(` (via A6); `rbinom` draw `:46` after `set.seed` `:93` | harness only | `:20` (truth) | plan(sequential) `:2`; fork |
| R26 | `weighted_lmtp_ltmle/run_study.R` | runner (`study_stream` `:151`) | A1 `:3`, A7 `:4`, harness `:5`, A8 `:6` (`regimen_arms` `:38`) | `:41 lmtp_tmle_with_folds(` (via A1, learner `SL.weighted.glm` from A7); `:47 lmtp_control(`; `:127 ife::ife(` | harness only | `:53` (folds); `:57` (weights retained); `:61` (weighted SE formula); `:66` (weighted EIF mean); `:86` (truth); `:122`, `:125`; `:139` (Horvitz-Thompson SE) | plan(sequential) `:2`; fork |
| R27 | `ltmle/run_study.R` | runner (`study_fitter` `:97`) | harness `:2`, A8 `:3` | `:33 regimen_ltmle_fit(` (via `ltmle_regimen_adapter:regimen_ltmle_fit` → `do.call(ltmle)` at A8:83); `regimen_mechanism` `:26`; `regimen_arms` `:17` | via A8 `withCallingHandlers` (A8:82-90); harness | `:38` (truth); A8:95 | `mclapply` `:99` |
| R28 | `ltmle_few_cluster/run_study.R` | runner (`:132`) | harness `:2` | `:36 ltmle(`; `:54 summary(fit)` | `withCallingHandlers` `:35-53`: **every** warning becomes `stop(sprintf("unexpected ltmle warning: %s"…))` at `:51` (no muffle, no `call. = FALSE`) | `:57` (IC length ≠ clusters); `:61` (household SE ≠ native); `:77` (truth) | `mclapply` `:134` |
| R29 | `ltmle_msm/run_study.R` | runner (`:87`) | harness, A8 | `:38 regimen_ltmle_fit(` (via A8) | via A8 handler; harness | `:61` (truth) | `mclapply` `:89` |
| R30 | `ltmle_survival/run_study.R` | runner (`:128`) | harness, A8 | `:47 regimen_ltmle_fit(` (via A8) | via A8; harness | `:52` (truth) | `mclapply` `:130` |
| R31 | `weighted_ltmle/run_study.R` | runner (`:80`) | harness, A8 | `:25 regimen_ltmle_fit(` (via A8, with `observation.weights`) | via A8; harness | `:29` (native SE ≠ IC formula); `:38` (truth) | `mclapply` `:81` |
| R32 | `multi_arm_ctmle3_oat/run_multi_arm_ctmle3_oat.R` | runner (`:44`) | harness `:7`, A11 `:8` | `:30 tmle3(tmle_oat_TSM_all(), …)`; sl3 learners `:19` | harness only | `:25` (truth) | `mclapply` `:43` |
| R33 | `multi_arm_drtmle/run_multi_arm_drtmle.R` | runner (`:81`) | harness, A11 | `:38 drtmle::drtmle(`; `install_folds` `:18-26` (`assignInNamespace` `:21`, `on.exit` `:37`) | harness only | `stopifnot` `:22`; `:32` (truth); `:61` (non-finite score, after the fit) | `use_future = FALSE` `:58`; `mclapply` `:80` |
| R34 | `multi_arm_tmle3/run_multi_arm_tmle3.R` | runner (`:81`) | harness `:5`, A11 `:6` | `:68 tmle3(tmle_TSM_all(), …)`; custom `Lrnr_multinom_fixed` → `:39 nnet::multinom(`, `:52 sl3::pack_predictions` | harness only | `stopifnot` `:50` (inside the learner); `:63` (truth) | `mclapply` `:80` |
| R35 | `npcausal_incremental/run_study.R` | runner (`study_stream` `:144`) | harness `:2` | `:58 ipsi(` (`set.seed` `:44`) | harness only | `:32` (truth); `:79` (IF sd ≠ published SE, after the fit) | fork |
| R36 | `npcausal_stratified_incremental/run_study.R` | runner (`study_stream` `:142`) | harness | `:48 ipsi(` | harness only | `:25` (truth); `:64` (SE cross-check); `stopifnot` `:137` | fork |
| R37 | `tmle3/run_tmle3.R` | runner (`:132`) | harness `:5` | `:89`, `:94`, `:105`, `:115`, `:119` `tmle3(…)`. `fit_conditional` (`:23-39`): `:24 make_tmle_task`, `:25 make_initial_likelihood`, `:26 tmle3_Update$new`, `:35 Targeted_Likelihood$new`, `:36 make_params`, `:38 fit_tmle3(`. It is called at `:98` (ATT) and `:102` (ATC). | `stage()` `tryCatch` `:80-87` → `stop(sprintf("%s: %s", label, …), call. = FALSE)` `:84`; it wraps every call above | `:71` (truth); `stopifnot` `:43` (summary rows) | `mclapply` `:137` |
| R38 | `tmle3_cvtmle/run_tmle3_cvtmle.R` | runner (`:147`) | harness `:6` | `fit_cv` (`:25-48`): `:26 point_tx_task(`, `:31-32 Lrnr_cv$new(Lrnr_glm…)`, `:34 make_initial_likelihood`, `:35 tmle3_Update$new`, `:44 Targeted_Likelihood$new`, `:45 make_params`, `:47 fit_tmle3(`. `exact_folds` → `:21 origami::make_fold`; `:96 variable_type` | `stage()` `tryCatch` `:100-104` → `stop(…, call. = FALSE)` `:102`; wraps the `fit_cv` calls at `:106`, `:110`, `:114`, `:119`, `:123`, `:131`, `:135` | `stopifnot` `:17` (fold labels); `stopifnot` `:27` (task folds = supplied folds); `:80` (truth); `stopifnot` `:52` | `mclapply` `:152` |
| R39 | `tmle3_msm/run_study.R` | runner (`:110`) | harness `:5` | `:45 tmle3_Spec_MSM$new`; `:46 make_tmle_task`; `:47 make_initial_likelihood`; `:48 tmle3_Update$new`; `:49 Targeted_Likelihood$new`; `:50 make_params`; `:52 fit_tmle3(`; `:54 parameter$estimates`; `:55 Param_MSM$new` (in `suppressWarnings`); `:64 estimates` | `stage()` `tryCatch` `:29-37` → `stop(sprintf("%s at %s: %s", …), call. = FALSE)` `:34` (includes the deparsed call). Wraps `:46`, `:47`, `:50`, `:52`, `:54`, `:55`, `:64`, but not `:48`/`:49`. | `:84` (truth) | `mclapply` `:112` |
| R40 | `tmle3_stratified/run_tmle3_stratified.R` | runner (`:147`) | harness `:5` | `:116 tmle3(tmle_stratified(tmle_TSM_all()…))`; `:129 tmle3(tmle_stratified(tmle_ATE(1,0))…)`; `:32 param$get_strata_weights` (in `check_alignment`) | `stage()` `tryCatch` `:103-110` → `stop(…, call. = FALSE)` `:107` | `check_alignment` `stopifnot` `:38`, `stop` `:41`, `stopifnot` `:46` (called at `:118`, `:131`); `stopifnot` `:23`, `:75`, `:121`, `:138`; `:99` (truth) | `mclapply` `:146` |
| R41 | `tmle3_stratified_msm/run_study.R` | runner (`:122`) | harness `:5` | `fit_stratum`: `:48 tmle3_Spec_MSM$new`; `:49 make_tmle_task`; `:50 make_initial_likelihood`; `:51 tmle3_Update$new`; `:52 Targeted_Likelihood$new`; `:53 make_params`; `:55 fit_tmle3(`; `:56 estimates`; `:57 Param_MSM$new`; `:61 estimates` | `stage()` `tryCatch` `:34-41` → `stop(…, call. = FALSE)` `:38`; wraps `:49`, `:50`, `:53`, `:55`, `:56`, `:57`, `:61` | `:29` (truth); `stopifnot` `:90` | `mclapply` `:121` |
| R42 | `tmle_cde/run_study.R` | runner (`:68`) | harness `:2`, A9 `:3` | `:29 tmle::tmle(` (with Z / `Q.Z1` / `pZ1` / `pDelta1`) | harness only | `:49` (not a 2-element `tmle.list`); A9 checks via `:51` | `mclapply` `:66` |
| R43 | `tmle_learned_weighted/run_study.R` | runner (`:68`) | harness `:2`, A10 `:3` | `:33 tmle::tmle(` (fits its own Q/g from `Qform`/`gform`) | harness only | Top level: `:13`, `:18`, `:20`, `:21`, `:22` (binary A), `:24` (weights), `:26`. In `fit_one`: `:31`; `:49` (Qinit alignment); A10 at `:51` | `mclapply` `:66` |
| R44 | `tmle_mar/run_study.R` | runner (`:76`) | harness `:2` | `:16 tmle::tmle(` | harness only | `:39` (truth) | `mclapply` `:74` |
| R45 | `tmle_mar_arm_indexed_cvtmle/run_study.R` | runner (`:247`) | harness `:2`, A9 `:3`, A10 `:4`, A11 `:5` | `:76 tmle::tmle(` in `fit_tmle` (called at `:109` and `:200`); `:61 tmle:::.initStage1(` in `assert_scale` (called at `:105`, `:107`, `:194`, `:196`) | harness only | `check_payload` `:31`, `:34`, `:41`, `:44` (g·π < gbound, a propensity bound check; called at `:234`); `plant` `:54`; `:63` (scale); `assert_supplied` `:71` (called at `:113`, `:201`); `:131`; `:204`, `:208`; `:233`; A9/A10/A11 at `:115`, `:117`, `:222` | `mclapply` `:245` |
| R46 | `tmle_mar_attributable/run_study.R` | runner (`:219`) | harness `:2` | `:76 tmle::tmle(` in `population_mean` (called at `:128` and `:139`); `:62 tmle:::.initStage1(` (called at `:75`) | harness only | `check_payload` `:35`, `:39` (pin ≤ gbound), `:44` (g·π ≤ gbound), `:48` (called at `:123`); `:54`; `:64`; `:100`, `:105`, `:107`, `:109`; `:143`; `:164`; `:167` | `mclapply` `:217` |
| R47 | `tmle_mar_natural_course/run_study.R` | runner (`:136`) | harness `:2` | `:74 tmle::tmle(`; `:50 tmle:::.initStage1(` (called at `:69`) | harness only | `check_payload` `:25`, `:28`, `:31` (pin ≤ gbound), `:34` (called at `:61`); `:43`; `:52`; `:60`; `:96`, `:101`; `:105` | `mclapply` `:134` |
| R48 | `tmle_mar_natural_course_cvtmle/run_study.R` | runner (`:92`) | harness `:2` | `:31 tmle::tmle(` | harness only | Before the fit: `:16` (folds), `:19`, `:22`, `:25`. After: `:53`, `:58`, `:62` | `mclapply` `:90` |
| R49 | `tmle_weighted/run_study.R` | runner (`:72`) | harness `:2`, A9 `:3` | `:41 tmle::tmle(` | harness only | Top level: `:15`, `:20`, `:22`, `:23`, `:25`, `:28`, `:29`. In `fit_one`: `:35`; `:38` (`gn1` not in (0,1)). A9 at `:55` | `mclapply` `:70` |

### Excluded files

| path | reason |
|---|---|
| `tmle_cde/probe_native_result2.R` | Probe on replicate 0 only. It sources harness and A9, and is hashed as an `extra_file` of `tmle_cde`. |
| `tmle_mar_arm_indexed_cvtmle/probe_scale_workaround.R` | Probe of the planted-row scale workaround. Hashed as an `extra_file`. |
| `tmle_mar_attributable/probe_scale_workaround.R` | Same kind of probe; it does call `study_fitter` at `:171`. Hashed as an `extra_file`. |
| `tmle_mar_natural_course/probe_scale_workaround.R` | Same kind of probe (`study_fitter` at `:158`). Hashed as an `extra_file`. |
| `lmtp_crossfit/smoke.R` | Disposable smoke for A1. |
| `lmtp_crossfit/smoke_clustered.R` | Smoke for A1's clustered path. |
| `lmtp_crossfit/smoke_competing.R` | Smoke for A5; sources A1 and A5. |
| `lmtp_crossfit/smoke_weighted.R` | Smoke for A7; sources A1 and A7. Hashed as an `extra_file` of `weighted_lmtp_ltmle`. |
| `harness_fixture/fixture_runner.R` | Harness smoke runner that fits nothing (means of rows). |
| `harness_fixture/fixture_random_runner.R` | Same fixture with one random draw; it sources `fixture_runner.R`. |
| `ltmle/generate_reference.R` | Fixture generator on a toy panel, not a study runner. Still hashed as an `extra_file` of `ltmle`. |
| `ctmle_logistic_plugin/calc_varic_witness.R` | Single-call `calc_varIC` witness. It runs through its own `docker run --entrypoint Rscript` in `ctmle_logistic_plugin/regenerate.py:74-88`, not through `Reference`. |

`study_harness.R` itself makes no comparator call. It is the shared fork, checkpoint and `tryCatch` layer described at the top.

### Which runners source each adapter

Direct sourcing is listed first; "via" means transitive through another adapter.

- **`lmtp_crossfit_adapter.R`**
  - Direct: `categorical_ltmle_runner.R`, `lmtp_clustered_ltmle`, `lmtp_clustered_tmle`, `lmtp_ltmle`, `lmtp_ltmle_competing`, `lmtp_ltmle_msm`, `lmtp_ltmle_survival`, `weighted_lmtp_ltmle`.
  - Via `lmtp_policy_adapter`: `stochastic_categorical_ltmle_runner.R`.
  - Via `lmtp_mtp_adapter` → policy: `longitudinal_mtp_runner.R`, `policy_point_mtp_runner.R`.
  - Via `lmtp_held_survival_adapter` → policy: `point_survival_policies_runner.R`.
  - Excluded files that also source it: all four `lmtp_crossfit/smoke*.R`.
- **`lmtp_policy_adapter.R`**
  - Direct: `stochastic_categorical_ltmle_runner.R`.
  - Via `lmtp_mtp_adapter`: `longitudinal_mtp_runner.R`, `policy_point_mtp_runner.R`.
  - Via `lmtp_held_survival_adapter`: `point_survival_policies_runner.R`.
- **`lmtp_mtp_adapter.R`**: `longitudinal_mtp_runner.R`, `policy_point_mtp_runner.R`.
- **`lmtp_held_survival_adapter.R`**: `point_survival_policies_runner.R`.
- **`lmtp_competing_adapter.R`**: `lmtp_ltmle_competing/run_study.R` (also excluded `smoke_competing.R`). It needs A1 sourced first.
- **`lmtp_point_adapter.R`**: `lmtp_regimes`, `lmtp_shift`, `stochastic_regimes`.
- **`lmtp_weighted_glm_adapter.R`**: `weighted_lmtp_ltmle` (also excluded `smoke_weighted.R`).
- **`ltmle_regimen_adapter.R`**
  - Uses `regimen_ltmle_fit`, so it makes the ltmle call: `ltmle`, `ltmle_msm`, `ltmle_survival`, `weighted_ltmle`.
  - Uses `regimen_arms` only, no ltmle call: `lmtp_ltmle`, `lmtp_clustered_ltmle`, `lmtp_ltmle_competing`, `lmtp_ltmle_msm`, `lmtp_ltmle_survival`, `weighted_lmtp_ltmle`.
  - `known_node_mechanisms` and `ltmle_few_cluster` call `ltmle(` directly and do **not** source it.
- **`tmle_point_adapter.R`**: `known_mechanism`, `tmle_cde`, `tmle_weighted`, `tmle_mar_arm_indexed_cvtmle` (also excluded `probe_native_result2.R`).
- **`tmle_continuous_point_adapter.R`**: `tmle_learned_weighted`, `tmle_mar_arm_indexed_cvtmle`.
- **`multi_arm_helpers.R`**: `drtmle_composite`, `drtmle_mar_multi_arm`, `multi_arm_ctmle3_oat`, `multi_arm_drtmle`, `multi_arm_tmle3`, `tmle_mar_arm_indexed_cvtmle`.

### Table 2: `Reference(` declarations in `*/regenerate.py`

Defaults come from `regenerate.py:102-132`: `mount_runner=False`, `extra_files=()`, `interpreter="Rscript"`. The R runners rely on the `Rscript` default; only `zepid_cvtmle` sets `interpreter`. `runner_root` is `tests/canonical` wherever it is set; "study" means it defaults to the study directory.

| study dir | runner | mount_runner | extra_files | interpreter | build_context |
|---|---|---|---|---|---|
| categorical_ltmle | `categorical_ltmle_runner.R` | True | lmtp_crossfit_adapter.R, study_harness.R | Rscript | lmtp_crossfit |
| categorical_ltmle_crossfit | `categorical_ltmle_runner.R` | True | same as above | Rscript | lmtp_crossfit |
| ctmle3_oat | `run_ctmle3_oat.R` | False (baked) | — | Rscript | study |
| ctmle_selector | `run_ctmle.R` | False (baked) | — | Rscript | study |
| drtmle | `drtmle/run_drtmle.R` | True | — | Rscript | drtmle |
| drtmle_composite | `drtmle_composite/run_study.R` | True | study_harness.R, multi_arm_helpers.R | Rscript | drtmle |
| drtmle_mar | `drtmle_mar/run_study.R` | True | study_harness.R | Rscript | drtmle |
| drtmle_mar_multi_arm | `drtmle_mar_multi_arm/run_study.R` | True | study_harness.R, multi_arm_helpers.R | Rscript | drtmle |
| drtmle_stratified | `drtmle_stratified/run_drtmle_stratified.R` | True | study_harness.R | Rscript | drtmle |
| known_mechanism | `known_mechanism/run_study.R` | True | tmle_point_adapter.R, study_harness.R | Rscript | tmle_mar |
| known_mechanism_drtmle | `known_mechanism_drtmle/run_study.R` | True | study_harness.R | Rscript | drtmle |
| known_node_mechanisms | `known_node_mechanisms/run_study.R` | True | study_harness.R | Rscript | ltmle |
| lmtp_clustered_ltmle | `lmtp_clustered_ltmle/run_study.R` | True | lmtp_crossfit_adapter.R, study_harness.R, ltmle_regimen_adapter.R | Rscript | lmtp_crossfit |
| lmtp_clustered_tmle | `lmtp_clustered_tmle/run_study.R` | True | lmtp_crossfit_adapter.R, study_harness.R | Rscript | lmtp_clustered_tmle |
| lmtp_ltmle | `lmtp_ltmle/run_study.R` | True | lmtp_crossfit_adapter.R, study_harness.R, ltmle_regimen_adapter.R | Rscript | lmtp_crossfit |
| lmtp_ltmle_competing | `lmtp_ltmle_competing/run_study.R` | True | lmtp_crossfit_adapter.R, lmtp_competing_adapter.R, study_harness.R, ltmle_regimen_adapter.R | Rscript | lmtp_crossfit |
| lmtp_ltmle_competing_crossfit | `lmtp_ltmle_competing/run_study.R` (shared runner) | True | same four as above | Rscript | lmtp_crossfit |
| lmtp_ltmle_msm | `lmtp_ltmle_msm/run_study.R` | True | lmtp_crossfit_adapter.R, study_harness.R, ltmle_regimen_adapter.R | Rscript | lmtp_crossfit |
| lmtp_ltmle_survival | `lmtp_ltmle_survival/run_study.R` | True | same three | Rscript | lmtp_crossfit |
| lmtp_regimes | `lmtp_regimes/run_study.R` | True | lmtp_point_adapter.R, study_harness.R | Rscript | lmtp_crossfit |
| lmtp_shift | `lmtp_shift/run_study.R` | True | lmtp_point_adapter.R, study_harness.R | Rscript | lmtp_crossfit |
| longitudinal_mtp | `longitudinal_mtp_runner.R` | True | lmtp_mtp_adapter.R, lmtp_policy_adapter.R, lmtp_crossfit_adapter.R, study_harness.R | Rscript | lmtp_crossfit |
| ltmle | `ltmle/run_study.R` | True | ltmle/generate_reference.R, study_harness.R, ltmle_regimen_adapter.R | Rscript | study (none set) |
| ltmle_few_cluster | `ltmle_few_cluster/run_study.R` | True | study_harness.R | Rscript | ltmle |
| ltmle_msm | `ltmle_msm/run_study.R` | True | study_harness.R, ltmle_regimen_adapter.R | Rscript | ltmle |
| ltmle_survival | `ltmle_survival/run_study.R` | True | study_harness.R, ltmle_regimen_adapter.R | Rscript | ltmle |
| multi_arm_ctmle3_oat | `multi_arm_ctmle3_oat/run_multi_arm_ctmle3_oat.R` | True | study_harness.R, multi_arm_helpers.R | Rscript | ctmle3_oat |
| multi_arm_drtmle | `multi_arm_drtmle/run_multi_arm_drtmle.R` | True | study_harness.R, multi_arm_helpers.R | Rscript | drtmle |
| multi_arm_tmle3 | `multi_arm_tmle3/run_multi_arm_tmle3.R` | True | study_harness.R, multi_arm_helpers.R | Rscript | tmle3 |
| npcausal_incremental | `npcausal_incremental/run_study.R` | True | npcausal_incremental/Dockerfile, study_harness.R | Rscript | npcausal_incremental |
| npcausal_stratified_incremental | `npcausal_stratified_incremental/run_study.R` | True | study_harness.R | Rscript | npcausal_incremental |
| point_survival | `point_survival_runner.R` (R; survtmle comparator) | True | study_harness.R | Rscript | survtmle |
| point_survival_policies | `point_survival_policies_runner.R` | True | lmtp_held_survival_adapter.R, lmtp_policy_adapter.R, lmtp_crossfit_adapter.R, study_harness.R | Rscript | lmtp_crossfit |
| policy_point_mtp | `policy_point_mtp_runner.R` | True | lmtp_mtp_adapter.R, lmtp_policy_adapter.R, lmtp_crossfit_adapter.R, study_harness.R | Rscript | lmtp_crossfit |
| stochastic_categorical_ltmle | `stochastic_categorical_ltmle_runner.R` | True | lmtp_policy_adapter.R, lmtp_crossfit_adapter.R, study_harness.R | Rscript | lmtp_crossfit |
| stochastic_regimes | `stochastic_regimes/run_study.R` | True | lmtp_point_adapter.R, study_harness.R | Rscript | lmtp_crossfit |
| tmle3 | `tmle3/run_tmle3.R` | True | study_harness.R | Rscript | study (none set) |
| tmle3_cvtmle | `tmle3_cvtmle/run_tmle3_cvtmle.R` | True | study_harness.R | Rscript | tmle3 |
| tmle3_msm | `tmle3_msm/run_study.R` | True | study_harness.R | Rscript | tmle3 |
| tmle3_stratified | `tmle3_stratified/run_tmle3_stratified.R` | True | study_harness.R | Rscript | tmle3 |
| tmle3_stratified_msm | `tmle3_stratified_msm/run_study.R` | True | study_harness.R | Rscript | tmle3 |
| tmle_cde | `tmle_cde/run_study.R` | True | study_harness.R, tmle_point_adapter.R, tmle_cde/probe_native_result2.R | Rscript | tmle_mar |
| tmle_learned_weighted | `tmle_learned_weighted/run_study.R` | True | tmle_continuous_point_adapter.R, study_harness.R | Rscript | tmle_mar |
| tmle_mar | `tmle_mar/run_study.R` | True | study_harness.R | Rscript | tmle_mar |
| tmle_mar_arm_indexed_cvtmle | `tmle_mar_arm_indexed_cvtmle/run_study.R` | True | study_harness.R, tmle_point_adapter.R, tmle_continuous_point_adapter.R, multi_arm_helpers.R, tmle_mar_arm_indexed_cvtmle/probe_scale_workaround.R | Rscript | tmle_mar |
| tmle_mar_attributable | `tmle_mar_attributable/run_study.R` | True | study_harness.R, tmle_mar_attributable/probe_scale_workaround.R | Rscript | tmle_mar |
| tmle_mar_natural_course | `tmle_mar_natural_course/run_study.R` | True | study_harness.R, tmle_mar_natural_course/probe_scale_workaround.R | Rscript | tmle_mar |
| tmle_mar_natural_course_cvtmle | `tmle_mar_natural_course_cvtmle/run_study.R` | True | study_harness.R | Rscript | tmle_mar |
| tmle_weighted | `tmle_weighted/run_study.R` | True | tmle_point_adapter.R, study_harness.R | Rscript | tmle_mar |
| weighted_lmtp_ltmle | `weighted_lmtp_ltmle/run_study.R` | True | lmtp_crossfit_adapter.R, lmtp_weighted_glm_adapter.R, lmtp_crossfit/smoke_weighted.R, study_harness.R, ltmle_regimen_adapter.R | Rscript | lmtp_crossfit |
| weighted_ltmle | `weighted_ltmle/run_study.R` | True | study_harness.R, ltmle_regimen_adapter.R | Rscript | ltmle |
| **zepid_cvtmle** | **`run_zepid_cvtmle.py`** | True | requirements.txt | **`python`** (`zepid_cvtmle/regenerate.py:19`) | study; image `cleverly-zepid-reference:{ZEPID_COMMIT[:7]}` |

### Python interpreters and non-R runners

- **Only one Python reference exists:** `zepid_cvtmle/regenerate.py:13-20` declares `interpreter="python"` with runner `run_zepid_cvtmle.py`.
  - The only other occurrences of `interpreter="python"` are test overrides: `tests/unit/test_canonical_resume.py:155` and `:403`, both via `dataclasses.replace`.
  - `tests/studies` declares no `Reference(` at all.
- **survtmle is not a non-R runner.** `tests/canonical/survtmle/` holds only a `Dockerfile`. It is the `build_context` for `point_survival`, whose runner `point_survival_runner.R` is R and is run by Rscript.
- **Study directories with a `regenerate.py` but no `Reference(`:**
  - calibration_slope_warning, clustered_unequal_cvtmle, cvtmle_fold, default_bands, few_cluster_crossfit_ltmle, full_refit_bootstrap, learned_rule_cvtmle, learned_rule_cvtmle_boundary, omitted_variable_bound, point_survival_crossfit, repeated_crossfit.
  - ctmle_logistic_plugin also has no `Reference(`; its own `docker run` invokes `calc_varic_witness.R`.
- **Directories with no `regenerate.py`:** `harness_fixture/`, `lmtp_crossfit/`, `survtmle/`.

### Points that may matter for an error re-signal change

- **Bare comparator errors.** Among the harness runners, only the tmle3 family (R37–R41) puts a per-call `tryCatch` → `stop(…, call. = FALSE)` around the fit. Every other harness runner lets the comparator error reach the harness `tryCatch` at `study_harness.R:307`, which re-raises the original condition with its original call. That includes all lmtp, ltmle, drtmle, tmle, npcausal and survtmle fits, and `multi_arm_tmle3` / `multi_arm_ctmle3_oat`.
- **Warning promotion.** Exactly two `withCallingHandlers` exist: `ltmle_regimen_adapter.R:82-90`, which muffles the Cnodes/censoring warning and promotes the rest, and `ltmle_few_cluster/run_study.R:35-53`, which promotes every warning. Neither `stop` uses `call. = FALSE`. `point_survival_runner.R:93-94` and the `Param_MSM` calls (R39 `:55`, R41 `:57`) use `suppressWarnings` instead.
- **Propensity bound checks, separate from any fit:**
  - Before the fit: `known_mechanism` `:21`; `known_mechanism_drtmle` `:30`; `tmle_weighted` `:38`; the three tmle_mar check_payload functions (`tmle_mar_arm_indexed_cvtmle` `:44`; `tmle_mar_attributable` `:39`, `:44`; `tmle_mar_natural_course` `:31`).
  - After the fit: `drtmle/run_drtmle.R:566`.
- **Global state mutation:**
  - `lmtp_competing_adapter.R:146-148` rebinds `lmtp:::run_ensemble` at source time.
  - `install_folds` patches `drtmle:::make_validRows` with `assignInNamespace` in three files: `drtmle/run_drtmle.R:522`, `drtmle_stratified` `:17`, and `multi_arm_drtmle` `:21`. Each restores it via `on.exit`.
