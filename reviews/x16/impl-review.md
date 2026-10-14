# X16 implementation review (`git diff 287a1fb5..HEAD`, branch claude/project-thread-lw2yu2)

Scope: C-TMLE `lasso` and `learners` candidate sequences, the L1 solver, `PropensityArrays`,
`selection_split`, the inference status, the two studies, the R runner, the witness fixture and
the docs. This was a review only. I made no edits, commits or pushes, and I did not run Docker or R.
The known state (study not run, missing artifacts and grid row, `r_folds.csv.gz`, intersphinx)
is not reported.

Counts: **0 BLOCKING, 8 SHOULD-FIX, 15 NIT.**

## What I verified (no finding)

- Indexed rule (`src/cleverly/estimators/ctmle.py` `_indexed_path`, about line 2728):
  - the stop is strict (`scores[choice] > best`), so ties accept, as R and C-LASSO Alg. 1 do;
  - the skipped tries come from the current initial fit;
  - after the stop, the remaining candidates are fluctuations of the last initial fit;
  - `n_steps = accepted + 1`.
- C-TMLE1 final step (`_Selector.final_step`, about line 2408):
  - it fluctuates `path[selected].targeted` with each smaller penalty and takes the argmin of the
    unpenalized loss, as R `ctmle_glmnet.R:291` does;
  - it returns `None` at the last index;
  - `cross_validate` builds a new `_Selector` per fold, so the analysis selector's `_indexed`
    state is not clobbered.
- L1 solver (`src/cleverly/learners/_l1_logistic.py`):
  - the objective uses weights normalized to mean 1 and the weighted population-SD
    standardization;
  - the intercept is unpenalized and the multinomial is symmetric and ungrouped;
  - `lambda_max` is the null-fit gradient and the KKT tolerance is 1e-10;
  - the default grid is 100 values (ratio 1e-4, or 1e-2 if n < p), then 0;
  - the short circuit gives exact intercept-only proportions.
- Against the R witness `g_tight` (tolerance 1.8e-7, baseline diff 1.83e-8), each solver
  mutation is discriminated:

  | mutation | diff |
  | --- | --- |
  | sample SD | 3.2e-4 |
  | unnormalized weights | 0.125 |
  | no standardization | 0.035 |
  | lambda × 1.01 | 6.4e-3 |

- Each rule mutation, monkeypatched into the R-fixture harness, misses R by far more than 1e-6:

  | mutation | result |
  | --- | --- |
  | baseline | final index 15, est diff 4.3e-9 |
  | penalized final criterion | index 6, diff 5.7e-3 |
  | final step fluctuated from the initial fit | index 19, diff 9.9e-4 |
  | stop rule dropped | max est diff 1.5e-4 (baseline 1.3e-8) |

  A concurrent mutation run in the shared scratchpad (`pytest-M01..M09`) agrees: each of the
  nine mutations fails at least 2 tests.
- Pins: greedy, ordered and discrete (in-sample and cross-fit), the admitted discrete fit,
  `penalty=False`, linear, ey, repeats, multi-arm greedy, oat and weights give the same output at
  base 287a1fb5 and at HEAD.
- `PropensityArrays`:
  - it reads `full` on the analysis fit and `cv` inside the selection folds;
  - it requires `selection_split` and `cross_fit=False`;
  - a lone array and a refit are refused.
- Statuses:
  - the selectors report `working_mechanism_plugin`;
  - empty `learners` takes the TMLE status through `declares_no_selection`, and the OVB path
    calls it with the right arguments;
  - `CollaborativeTMLEMethod` passes the new fields through.
- R runner (`tests/canonical/ctmle_sequences/run_ctmle_sequences.R`):
  - `ctmle::bound` is exported (NAMESPACE);
  - the `by()` indexing works;
  - the seeds match `make_r_folds.R`;
  - the `ctmleGlmnet` formals match, `var.psi` is `res[[3]]`, and
    `results.all$varDstar_origscale` exists.
- The study module list is complete.
- Checks run:
  - the new unit tests: 210 passed, 2 skipped;
  - the related sweeps (inference reach, test_inference, e2e ctmle, logistic_plugin, OVB): 489
    passed;
  - ruff and mypy: clean.
- Timing:
  - one default-grid path takes 0.2 s;
  - one default-grid lasso fit (n=2000, p=10, 5 selection folds) takes 7.3 s.
- Property smoke (12 seeds each of `lasso_outcome_correct`, `lasso_collaborative`, multi-arm
  `lasso_treatment_correct` and `learners_outcome_correct`): every fit completed, with no
  `L1ConvergenceError` at penalty 0 in small inner folds.

## BLOCKING

None verified.

## SHOULD-FIX

1. **The docs and README say that R draws its own `binary_lasso` folds. It does not.**
   `docs/technical-reference/method-evidence/c-tmle-candidate-sequences.md:69` and
   `tests/canonical/ctmle_sequences/README.md:15` ("each side draws its own five folds").
   - Defect: the runner sends the package's selection folds to R (the `selection_fold` column).
     `ctmleGlmnet` takes the supplied folds. The page's own comparison table says that
     `cv_glmnet` uses the supplied folds. Line 26 also says that "The fixture README lists each
     declared difference", but the README does not list them.
   - Failure: a reader of a red paired row blames a fold difference that does not exist, and may
     hide a real sequence difference behind it.
   - Fix: say that both sides use the same folds. Move the list of declared differences into the
     README, or remove the claim at line 26.

2. **The declared differences omit two R behaviors.**
   `tests/studies/canonical_ctmle_sequences.py:241`, the README and the evidence page
   (`selector loss | unpenalized | unpenalized`, line 22).
   - Defect 1: R's construction always adds the varIC penalty, whatever `PEN` is
     (`functions_glmnet.R:172-177`, `functions_general.R:65-72`). The package with
     `penalty=False` builds with the unpenalized loss, so its stop almost never binds.
   - Defect 2: quirk 8 (the n_train/n factor) is not declared.
   - Failure: if a cell runs either side with the penalty off, the paired rows differ for an
     undeclared reason. Then the red-row owner (`X16-sequence-reading`) has no recorded
     explanation. The table row "selector loss: unpenalized | unpenalized" also hides the
     construction difference.
   - Fix: add both items to `declared_differences`, the README and the evidence page. Split the
     row into a "construction loss" row and a "selection loss" row.

3. **`learners_collaborative` cannot fail for a selector stuck at index 0.**
   `tests/studies/ctmle_sequence_properties.py:74` (`LEARNER_COLUMNS = ((0,), (0, 1))`).
   - Defect: on the instrument law, W1 is the confounder. The first declared candidate already
     adjusts for it.
   - Failure: a selector that always returns index 0 (or never advances) still passes the
     necessity cell. The cell is vacuous for the learners strategy (CLAUDE.md, nonzero-witness
     rule).
   - Fix: lead with an instrument-only or a non-confounder candidate, so that index 0 is biased
     and the cell needs a step forward. Add a design test that asserts index 0 is biased on the
     law.

4. **The R runner's comment is wrong, and it records only one path minimum.**
   `tests/canonical/ctmle_sequences/run_ctmle_sequences.R:15-18, 208`.
   - Defect: the comment says that the construction and its cross-validation fit glmnet on all
     rows. In fact `construct_candidates_glmnet` scores tries with a glmnet fit on the training
     rows only (`functions_glmnet.R:132-135`). Only the accepted refit (204-207) uses all rows.
     So `predict(s = 0)` at line 135 clamps to the minimum of each training-fold path, not to the
     full-sample `path_min_lambda`.
   - Failure: the adapter and the analysis read one clamp value, but R used a different one in
     each fold. A last-penalty difference then has no recorded cause.
   - Fix: correct the comment, and record the path minimum of every training set (one per fold
     plus the full sample), as the plan asks.

5. **The `lambda_CV` recipe gives an L2 fit on older scikit-learn.**
   `docs/user-guide/methods-learners.md:51` and
   `tests/unit/test_ctmle_candidate_sequences.py:652-659`.
   - Defect: `LogisticRegressionCV(l1_ratios=(1.0,), solver="saga")` sets no `penalty`.
     On scikit-learn 1.9.1 this is L1. `pyproject.toml:34` allows `scikit-learn>=1.3`. On
     1.3-1.7 the default `penalty="l2"` ignores `l1_ratios`, so the recipe silently chooses an L2
     `C`.
   - Failure: the recipe gives the wrong penalty and the wrong grid, and the test still passes,
     because it asserts only `len(path) == 6`.
   - Fix: raise the lower bound, or set the penalty explicitly in a form that works on every
     allowed version. Make the test assert that the fitted coefficients are sparse.

6. **The variance claim in the `logistic_plugin` lasso refusal has no test.**
   `src/cleverly/estimators/ctmle.py:2957` ("plugin_std_error gives up to n/(n-1)") and the
   matching sentence in the scope doc.
   - Defect: `glmnet_var_psi` is recorded in
     `tests/canonical/ctmle_sequence_witness/facts.csv:12`, but no test compares it.
   - Failure: if the claim is false (for example, through the quirk-8 factor), the message and
     the docs still state it.
   - Fix: add a witness test. It checks `plugin_std_error**2` against `glmnet_var_psi` times
     n/(n-1) at the fixture's tolerance, or the message drops the claim.

7. **The plan's definition-of-done evidence is not recorded.**
   `/home/claude/cleverly-beta-plans/X16-progress.md` (the log has one line) and
   `tests/canonical/ctmle_sequence_witness/README.md`.
   - Defect: the plan requires a record of these items:
     - the solver and rule mutation outcomes;
     - the committed pin set (base against HEAD);
     - the timing.
     None of them is recorded.
   - Failure: the next reader cannot see that the witnesses discriminate. My checks above show
     that they do.
   - Fix: record the mutation table, the pin list and the timings in the progress file and the
     fixture README.

8. **The red-cell owners of SE-scale DR reds point at the wrong item.**
   `tests/studies/canonical_ctmle_sequences.py:134`.
   - Defect: `"property/double_robustness/positive": "X16-sequence-reading"` maps every positive
     DR red to X16, including SE-ratio and coverage reds.
   - Failure: the selectors withhold intervals (`working_mechanism_plugin`). An SE-scale red is
     the F18 inference question, but the ledger sends it to X16.
   - Fix: split the key into a point-estimate (bias/RMSE) owner and an SE-scale owner, and map
     the second one to F18, as `truth/se_ratio` already is.

## NIT

1. `tests/unit/test_ctmle_candidate_sequences.py:109-114` (`TestTheIndexedRule.TABLE`): at the
   stop round only candidate 4 remains, so a dropped stop rule gives the same path. The R
   fixture catches this mutation instead. Fix: add a stop round with two or more candidates
   left.
2. `tests/unit/test_ctmle_candidate_sequences.py:352` (`test_the_final_step_follows_the_selection`)
   branches on the outcome, so it passes when the final step is always `None`. Fix: pin a frame
   where `selected < K-1`, and assert `final is not None`.
3. `src/cleverly/estimators/ctmle.py:2952`: the message reads "strategy 'greedy', 'ordered' or
   'discrete'". It omits `lasso` and `learners`.
4. `docs/technical-reference/collaborative-tmle.md:96` says "`lambda_max`, then 100 log-spaced
   values". The 100 values include `lambda_max`. The docstring at `ctmle.py:990` has it right.
5. `docs/technical-reference/collaborative-tmle.md:177` says "intercept-only mechanism exactly".
   This holds in sample only. Under cross-fit or CV folds, the fold `lambda_max` differs from the
   grid top, so the first candidate need not be intercept-only. Add the condition.
6. The R-difference table in `collaborative-tmle.md` also omits the always-penalized R
   construction (see SHOULD-FIX 2).
7. `tests/canonical/ctmle_sequences/README.md:24` says `n_candidates` is "the number of
   candidates that R scores". The runner (`run_ctmle_sequences.R:232`) records the number of
   *accepted* candidates.
8. `ctmle.py:990` onward: the new `lambdas` and `treatment_candidates` entries use the loose
   `name:` form. The whole existing CTMLE block uses that form, so this is pre-existing. Convert
   the block to `name : type` when it is next touched (CLAUDE.md docstring rule).
9. `PropensityArrays` does not check that the rows of a multi-arm array sum to 1. A user array
   that does not sum to 1 gives a silent wrong fluctuation. Refuse it with a tolerance.
10. A scalar `lambdas` is accepted as a one-value grid. A one-value lasso sequence makes no
    selection, so refuse it or document it.
11. `selection_folds=5` passed explicitly beside a `selection_split` with V ≠ 5 is silently
    ignored. Refuse the conflict, or document that the split wins.
12. `--skip-reference` together with `extra_artifacts` would fail in `selection_rows` (the
    reference artifact is absent). Guard it, or refuse the combination.
13. No test checks that the seed blocks 16_100/16_200/16_300 do not collide with other studies.
    A grep shows no collision today.
14. `docs/roadmap.md` adds X22 (i). The plan says (h). Align one of them.
15. The witness manifest records that 10 of about 14 R-stage seed failures hit the quirk-7
    error ("length of 'dimnames' [1] not equal to array extent"). This suggests that R often
    selects the last penalty. In the property smoke run, multi-arm `lasso_treatment_correct`
    selected index 11 (penalty 0) in 12 of 12 seeds. So that cell checks mostly the unpenalized
    multinomial endpoint, and the binary study should expect a high last-penalty adapter rate.
    Record the expected rate in the declaration.
