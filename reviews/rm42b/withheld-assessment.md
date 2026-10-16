# RM42b: the four withheld intervals and the flagged refusals

Repo state: `cleverly-tmle` at `69bf4ee1`. Sources are code, `docs/`, committed study pages, and the
plans repo (`RM42b-plan.md` 4.2, `RM42b-progress.md` "Eric's answers", `reviews/rm42b/`).
"Proven" means a cited theorem, a committed study, or a diagnostic. "Inferred" is my reading.

## Summary

| case | cause | best fix | verdict |
| --- | --- | --- | --- |
| `working_mechanism_plugin` (C-TMLE selector paths) | the curve at the stopped candidate omits a working-mechanism term (Ju et al. 2020, Thm 1), and the stopping-index selection is not in any curve | X52(a) stack for one declared candidate (natural extension); cross-fit the selection for the rest | (a) fixable with a study; the selector itself needs research |
| `generated_design_plugin` (C-TMLE `oat`) | the learned design $\bar Q_n$ adds a first-order term ($R_{24}$, condition (v) fails) | already shipped for parametric learners in sample (X58a); extend to X58(b-d), X52(b,c) | parametric: fixable with a study; flexible learner: research |
| `adaptive_baseline_plugin` (sequential g-comp/IPW, non-GLM) | plug-in bias of the order of the learner error; not asymptotically linear | redirect to `LTMLE`/`SDR` (already the remedy); stack unpenalized sklearn GLMs | parametric sklearn: fixable now; data-adaptive: research |
| `constant_node_plugin` (LTMLE zero-event node) | the node's curve term is identically 0, so its variance is dropped | a declared node-variance floor plus an X54(i) study | fixable with a study (F31 regime: research) |
| `tmle.off_contract_axes` | no audited contract; a `Static` regime or saturated MSM would bypass the arm-indexed refusals | route equivalent fits through the arm-indexed contract, then label experimental with the 4.3 probe | fixable now (loophole); interval needs an X53(d) study |
| `arm.fold_targeting` | no measurement; the code fits the update on validation rows (Montoya et al. 2023) | X53(a) registered study | fixable with a study |
| `nc.fold_targeting` | the same as the arm-indexed site | X53(a) registered study | fixable with a study |
| `ctmle.clustered` (+ `study.py` capability row) | no clustered selection result; F18/F19 open even for iid | X51(e): grouped folds already drawn; ship points under the existing withheld status | points: fixable with a study; interval: research |
| nc fold evaluation | no code path (`observed_mean` raises on missing outcomes) | implement the fold-evaluated natural-course plug-in, X53(e) | fixable with code and a study |

None of the "misleading" refusals has a coverage measurement behind it. The label comes from the
RM42b classification (plan 4.2 rows for `tmle.py:2207`, `:2332`, `:2024`, `ctmle.py:2347`), and
Eric kept them as refusals (Q4, `RM42b-progress.md:42`).

## 1. `working_mechanism_plugin`

1. **Configuration.** A `CTMLE` fit with `strategy` greedy, ordered, discrete, lasso or learners
   reports a point and a plug-in diagnostic, and no interval (`_inference_status.py:226`).
2. **Evidence.** Fixed-candidate gap: on `make_instrument(n=2000, seed=44)` an intercept-only
   working mechanism gives SE 0.0441 against a sampling SD of 0.0538; over 300 greedy fits the
   ratio is 0.844 and coverage 0.92 (`docs/roadmap.md:1970`,
   `tests/unit/test_ctmle.py:1494`). Selector study
   (`method-evidence/selector-based-point-treatment-c-tmle.md:74-83,116,119-121`): the calibration
   cell with both nuisances correct passes (coverage 0.9408, SE ratio 0.9711). The cell where the
   selector matters, `selector_necessity/collaborative`, reads SE ratio 0.8011 and bias 0.22 SD.
   The confounded sharp null rejects at 0.070 (99% upper 0.1095 against 0.10). The multi-arm study
   fails its sharp null too (0.0625, upper 0.1004). `x16_lasso_coverage/reading.csv`: lasso
   coverage 0.924 equals plain TMLE 0.9225 on that law, so that shortfall is positivity, not
   selection. Fast suite: 684 calls under this status (`RM42b-progress.md`).
3. **Mechanism.** Proven/cited: when the candidate's mechanism limit differs from $g_0$, the
   ordinary EIF at that candidate is not the estimator's influence curve. Ju, Benkeser and van der
   Laan (2020), Theorem 1, give the extra term $D_r$ (`roadmap.md:1975-1980`). Cited: the stopping
   index is a data-adaptive selection step with no established argument (Leeb and Pötscher; the
   F18 source table, `roadmap.md:1983-2001`). Inferred: when the outcome model is correct both
   terms vanish, which is why the calibration cell passes and the selector cells do not.
4. **Fixes, ranked.**
   - X52(a): one declared partial candidate with parametric learners, a stacked estimating
     equation (Saul and Hudgens 2020). Hard-stop review marks it "moves: natural extension"
     (`hard-stop-review.md:80`). Needs code, a nonzero witness, a mutation control, a registered
     study. No comparator needed. It covers no selection.
   - Cross-fit the selection: select the depth inside each outer training fold and evaluate on
     held-out rows (F18 route table, `roadmap.md:2004-2011`). Needs a new construction, a theory
     argument (selector as a nuisance with rate conditions), and a study. The selection split
     machinery exists (`ctmle.py:2515`).
   - Full-refit bootstrap: it already reruns the selection and prints as a diagnostic
     (`ctmle.py:242-244`, `:1790`). No study measures it for C-TMLE, and the only bootstrap study
     uses correctly specified learners on TMLE/LTMLE
     (`method-evidence/full-refit-bootstrap-and-derived-contrasts.md`). Leeb-Pötscher
     non-uniformity means a study could show only pointwise coverage at its laws. Missing theory
     blocks a supported claim; a study could at most back an experimental label.
   - A t reference does not help: the gap is a missing term, not small-sample noise.
5. **Verdict.** X52(a) fixable with a study; selector inference needs research (F18).

## 2. `generated_design_plugin`

1. **Configuration.** Every `CTMLE(strategy="oat")` fit that `per_arm_parametric_support` refuses:
   the shared design, and the per-arm design with a scikit-learn learner, weights, strata or
   missing data (`_inference_status.py:255`, `inference.md:108`).
2. **Evidence.** `ctmle-oat-per-arm` (`collaborative-tmle.md:560-600`): SE ratio 0.76 to 0.92,
   coverage 0.859 to 0.936 on the primary cells; calibration 0.84 to 0.89; n ladder 0.83, 0.86,
   0.86 at n = 500, 2,000, 8,000 (flat in n); sharp null 0.88 and coverage 0.904; band joint
   coverage 0.871. With $\bar Q_n$ pinned to truth the ratio is 0.997 and 1.009. Parity with R
   `drtmle` `adapt_g=TRUE` holds to 1e-8, so the code computes the published curve.
   `tests/diagnostics/x17_generated_design/reading.txt` adds $c^\top \mathrm{IF}_\beta$ with true
   $g_0$: ratio 1.034 and 0.983, coverage 0.960 and 0.950. Fast suite: 728 calls.
3. **Mechanism.** Proven/cited: Benkeser, Cai and van der Laan (2020) Theorem 1 needs condition
   (v). For a root-n outcome regression on continuous $W$ its derivative grows like $n^{1/2}$, so
   $R_{24}$ is first order and linear in $\bar Q_n - \bar Q_0$ (`roadmap.md:2083-2090`). The
   paper itself reports underestimated SEs (Section 4.1, Discussion). The shared design adds a
   vector expansion that no source gives (`hard-stop-review.md:85`).
4. **Fixes, ranked.**
   - Use what ships: `ParametricOutcome` + `ParametricMechanism`, in sample, reports a stacked
     interval (X58a). Its study passes: estimated-design SE ratio 0.978 to 1.016, coverage 0.942
     to 0.954 (`method-evidence/outcome-adaptive-per-arm-c-tmle-parametric.md:92-99`).
   - X58(b-d) and X52(b,c): composite cells, the shared parametric design, clustered versions.
     Marked natural extensions (`hard-stop-review.md:82-83`). Each needs code, a witness and a
     registered study. The stack code exists.
   - Full-refit bootstrap: exists and reruns the design (`_inference_status.py` bootstrap_note).
     Inferred: in the parametric case the estimator is asymptotically linear, so a bootstrap
     should cover; with a flexible learner Section 6 calls the estimator irregular, so it may not.
     No study.
   - Flexible learner: the term's Riesz representer reads $1/g_0$ and needs the learner's
     influence function (`hard-stop-review.md:84`). No known fix.
5. **Verdict.** Parametric extensions fixable with a study; flexible learner and the
   nonparametric shared design need research (F19).

## 3. `adaptive_baseline_plugin`

1. **Configuration.** `SequentialGComputation` or `SequentialIPW` that reads a regression fitted by
   any learner other than `cleverly.learners.GLM` (`_inference_status.py:328`,
   `sequential-baselines.md:104-121`).
2. **Evidence.** No study. The registered `sequential-baselines` study uses `GLM` nuisances only
   and passes (coverage 0.941 to 0.961, SE ratio 0.973 to 1.018,
   `method-evidence/sequential-baselines.md:20,37-61`). Fast suite: 41 calls.
3. **Mechanism.** Cited: a plug-in or IPW estimator solves no efficient influence-curve equation,
   so its first-order bias is of the order of the learner's error, which exceeds $n^{-1/2}$ for a
   data-adaptive learner. Ertefaie, Hejazi and van der Laan (2023), Thm 1, rescue IPW with an
   undersmoothed HAL at one time point only (`roadmap.md:2371-2381`). The failure is a shifted
   centre, not only a wrong width. Cross-fitting does not remove it.
4. **Fixes, ranked.**
   - Use `LTMLE` or `SDR`, which the status already names. They are the debiased versions.
   - Stack unpenalized scikit-learn `LogisticRegression`/`LinearRegression`: the status also
     withholds "a parametric scikit-learn model whose score the package does not stack". X26
     already specifies a mechanism-score interface for that learner (`roadmap.md:751`). Needs code
     and a witness; the GLM study's theory carries over. Inferred cost: small.
   - Bootstrap: does not fix first-order bias. Not a candidate.
   - Undersmoothed HAL over several time points: research.
5. **Verdict.** Parametric sklearn: fixable now (witness, no new study law). Data-adaptive:
   research (F35); the practical answer is `LTMLE`/`SDR`.

## 4. `constant_node_plugin`

1. **Configuration.** An `LTMLE` parameter whose recursion reads a node regression as a constant 0
   or 1, for example a grid node where no follower of the regimen had the event
   (`_inference_status.py:421`, `longitudinal-tmle.md:675-697`).
2. **Evidence.** No study. X54(i) asks for one (`roadmap.md:1357-1378`). Fast suite: 40 calls.
3. **Mechanism.** Proven by construction: the node regression is its MLE 0 or 1, the
   fluctuation is skipped, and the node's curve term is identically zero while the true node
   variance can be positive. A risk of zero reports SE 0. Cited: at a fixed law with interior
   hazards, a zero-event node has exponentially small probability, so the shipped theorem still
   holds asymptotically (`hard-stop-review.md:123`). The problem is finite-sample and rare-event.
   Inferred: a row resample cannot create an event the sample lacks at that node, so the
   bootstrap also reads zero there. The record's bootstrap note says the opposite and should be
   checked.
4. **Fixes, ranked.**
   - A declared conservative node variance, used only on the zero-event event: for example a
     rule-of-three hazard bound $3/n_{\text{risk}}$ or a pseudo-count hazard in the node term.
     Needs code, a nonzero witness, and a registered study at a law where zero-event nodes are
     common. No new theory (`hard-stop-review.md:123`, "moves: no new theory").
   - A t or small-sample correction does not help: the missing piece is a whole term.
5. **Verdict.** Fixable with a study (X54(i)). The shrinking-hazard regime stays research (F31).

## 5. `tmle.off_contract_axes` (`tmle.py:2202-2241`)

1. **Configuration.** A cross-fitted `TMLE` with missing outcomes and a shift, incremental, regime
   or MSM axis, or `intermediate=`.
2. **Evidence.** No measurement. The fit "used to run and report an interval that no audit read
   a source for" (`tests/unit/test_cross_fitted_missing_off_contract.py:1-11`). RM42b plan review
   M6 flagged it because a `Static` regime or saturated MSM reproduces the arm-indexed fit and
   escapes that contract's B refusals (`RM42b-plan-review.md:19`).
3. **Mechanism.** The "misleading" risk is a contract bypass, not a measured undercoverage. Cited
   theory exists: Díaz et al. (2023), Thm 3, with $(A, \Delta)$ as the exposure covers shift,
   regime, CDE and MSM targets; tilt targets wait on a source read (`hard-stop-review.md:113-114`).
4. **Fixes.** First, apply the arm-indexed contract's refusals to every off-contract fit (or map
   a `Static` regime to the arm axis). That closes the bypass. Then the site is an ordinary class
   A site: run the 4.3 probe and label it experimental. X53(d) supplies the supported claim with
   a study.
5. **Verdict.** Bypass closure fixable now; interval fixable with a study.

## 6 and 7. Fold targeting with missing outcomes (`tmle.py:2432-2440`, `:2586-2594`)

1. **Configuration.** Stacked CV-TMLE with `targeting_scheme="fold"` and missing outcomes, under
   the arm-indexed or the natural-course contract.
2. **Evidence.** No measurement. The refusal text has always said "no direct interval result"
   (commit `e9a5ad86`). The complete-data fold-targeted study passes against zEpid
   (`method-evidence/fold-targeted-point-treatment-cv-tmle.md:79-83`).
3. **Mechanism.** Not established. The failing construction in the eligibility rules is a
   fluctuation fit on training rows (`roadmap.md:330`). The shipped path fits each fold's update
   on validation rows and passes `data.observed[test]` (`tmle.py:4514-4528`), which is Montoya et
   al. (2023), Step 2(c). Hard-stop review: "not the failing training-row update", natural
   extension (`hard-stop-review.md:109`). Inferred risk: few nonrespondents in a validation fold
   make the per-fold fluctuation unstable.
4. **Fixes.** X53(a): a registered study with a nonzero witness for the composite indicator. The
   code path exists.
5. **Verdict.** Fixable with a study. The "misleading" label is not backed by evidence.

## 8. C-TMLE with clusters (`ctmle.py:3163-3185`; capability row `study.py:3825-3828`)

1. **Configuration.** Any `CTMLE` fit with `id=` except `strategy="derivative"`.
2. **Evidence.** No study. The `study.py` twin is now a capability-row comment that defers to the
   fit refusal; it records no separate site.
3. **Mechanism.** The refusal text says no result covers a grouped draw of the selection and
   nested folds, or the clustered variance after the stop. The RM42b reason "selection folds split
   clusters" no longer matches the code: `_selection_partition` and `_nested_partition` pass
   `cluster=data.cluster` to `make_folds` (`ctmle.py:2515-2543`), and the plug-in variance is
   cluster-robust (`ctmle.py:4683`). Inferred: a clustered fit would take `working_mechanism_plugin`
   or `generated_design_plugin` anyway, so no interval would show. The interval inherits F18/F19.
4. **Fixes.** X51(e): ship the clustered point under the existing withheld status, with
   whole-cluster folds (WP 246, Section 4; `hard-stop-review.md:87`). Needs a registered point
   study. Clustered X52/X58 intervals follow X52(d).
5. **Verdict.** Points fixable with a study; the interval needs F18/F19 first.

## 9. Natural-course fold evaluation (`tmle.py:2595-2603`)

1. **Configuration.** Stacked CV-TMLE of the natural-course mean with `cv_evaluation=True`.
2. **Evidence.** None; no code path. `observed_mean` (`targets/base.py:424`) raises on missing
   outcomes.
3. **Mechanism.** Not a statistical failure. The fold-evaluated report reads the natural course
   from observed outcomes, which do not exist for nonrespondents.
4. **Fixes.** Write the fold plug-in of $E[\bar Q^*(A, W)]$ over each validation fold, as X53(e)
   lists. Needs code, a witness and a registered study.
5. **Verdict.** Fixable with code and a study.
