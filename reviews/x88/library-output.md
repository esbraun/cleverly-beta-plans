# X88 (0b): library output that the notebooks print

The eight baseline persona reviews ([baseline/](baseline/README.md)) flagged each problem by where
it sits. This file lists every flag that points at text the library prints, rather than prose the
page writes, with a recommendation: **page** (the notebook prints selected fields with plain
labels under R12, or explains the line once) or **library** (change the string in `src/`, which is
item (L)). Base: cleverly-tmle main b20827c6.

## Recommendation on item (L)

**Yes, run (L), with a narrow scope.** Most flags are density, not error: a full `summary()` is a
technical record, and R12 lets each notebook print only the lines its reader needs. Four outputs
are different. They mislead a reader whichever fields a page selects, or they break the house
style inside text the library owns, so no notebook rewrite can fix them (rows 1 to 4). Two more are
cheap repetition fixes (rows 5 and 6). Everything else stays page-side.

(L) keeps the gates the plan gives it: after X82 parts H and J (they edit the same refutation code)
and after (z), (a2), and (i2). Rows 1 and 2 are wording of verdict-adjacent output, so (L) should
get an Opus medium implementation review. No wave-B rewrite waits for (L): until it lands, a page
that prints these lines says in its reading what the line means (rows 1 and 2) or leaves the line
out (R12).

## Library changes ((L))

| # | output | pages | problem | change | evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | refutation and generated-outcome scope sentence: "No calibration covers this configuration ... Covered: methods ['LTMLE']; estimands ['ate_regimen']; outcome families ['survival'] ... This fit differs on method 'TMLE'" | collaborative, cross-fitting, interventions, longitudinal, msm, offers, pricing | when no row covers the fit, `resolve()` names `candidates[0]`, the first registry row for the instrument, not the nearest one. A point-treatment TMLE fit is told about a longitudinal survival row. Every reviewer read it as a contradiction. The docstring promises "the nearest row's covered configuration" | choose the nearest candidate (fewest differing scope axes), or drop the `Covered:` clause from the summary and keep it in the structured result. Update the unit tests that assert the string and `longitudinal-survival` cell `refute-checks`, which parses `Covered:` | `src/cleverly/validation/_interpretation.py:1309-1360` (`row = candidates[0]` at 1353) |
| 2 | generated-outcome reading "bias 0.05473 [-0.04327, 0.1527] inside [-0.2, 0.2]" | collaborative, cross-fitting, interventions, longitudinal, msm, point-treatment | the printed "bias" is the standardized bias, (mean − truth) / sd, and so are its interval and band. Beside "refuted mean 0.12194, truth 0.12" the reader computes a bias of 0.002 and sees 0.055 | label it "standardized bias (bias / sd of the draws)" in the reading line and the band sentence | `src/cleverly/validation/_readings.py:378-386` |
| 3 | identification assumptions: "... or its cap is a declared tuner with a declared target (X40 part (e)) ..." | interventions, pricing | an internal roadmap id printed to users | remove "(X40 part (e))" from the user-facing strings; keep it in code comments if wanted | `src/cleverly/study.py:3551`, `src/cleverly/targets/builtin.py:277` |
| 4 | estimate summary: "cross-fitting: none -- nuisances fitted in sample", "heuristic -- inspect truncation diagnostics" | interventions (12 lines), longitudinal, offers, pricing, collaborative | a spaced double hyphen, which the house style bans and the guide lists as a tell | rewrite each as a sentence or a semicolon; grep `src/cleverly` for `" -- "` in strings that reach `summary()` or a warning | `src/cleverly/longitudinal/estimator.py:1645`, `:1661`; support-report "mean ratio --" and "ratio quantiles --" lines and the regime identification assumptions in the interventions outputs. `tests.prose` cannot see output |
| 5 | generated-outcome band sentences: "Your own outcome law is not this one." three times in one reading; clustered plasmode "resembles your data and does not estimate its truth" three times | collaborative, cross-fitting | one caveat repeated per metric | print it once per reading | stored outputs `generated`, `team-plasmode` |
| 6 | `SparseInfluenceWarning` | longitudinal (three times around one table) | the same warning prints for each call in a loop | warn once per fit (warnings registry key) | stored output `sensitivity` |

The plan's (L) entry also names the `rung` and `ok` columns of `refute(...).summary()`. The reviews
confirm they confuse ("rung L0", "ok -", "VERDICT: none"), but a page can fix them under R12 by
printing its own table of test, original, refuted, and a plain "checked by a study: no" column.
Renaming the columns would touch about eight unit tests for no gain over R12, so (L) leaves them
unless the pilot finds that R12 tables cost more than they save.

## Page-side (R12 or one plain sentence)

| output | pages | what the page does |
| --- | --- | --- |
| estimate summary header: "fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy)", "targeting: pooled", truncation and "ATT/ATC to [0.025, 0.975]", data and folds hashes, simultaneous bands, the assumptions line | all eight | show the full `summary()` once and say which two or three lines matter; elsewhere print the estimate, interval, and support label |
| `identify` output: "identified by explicit-adjustment: E_W[...]", "required nuisances", "almost surely", paper citations, LMTP-SI | all eight | print the plain conditions the page needs, each marked "the data can check this" or "needs judgment"; the full text once at most, or in Details |
| protocol output "causal study protocol: schema 1; <hash>" and the field dump | all eight | say once what the study description records and what the ID is for; do not restate the hash in prose |
| assessment output: status table of `deferred` and `not_applicable`, support summary ("Kish-equivalent mask rows", "residual-multiplier load", "max \|clever covariate\|", "not estimator ESS, information, ..."), score-equation PASS line, `cal_slope`, `reg_slope`, `effective_n` to three or four decimals | all eight | print the overlap check and the model checks the reading uses, with plain labels and what a bad value looks like; drop the rest |
| refutation table: `rung`, `ok`, `VERDICT: none`, "scatter ratio rho", "paired shift in standard errors", "Markov kernel", "Copy-fold resampling" | all eight | print test, original, refuted, expected, and a plain "a simulation study backs a pass or fail here: yes/no" column |
| sensitivity output: `sigma2`, `nu2`, `cf_y`, `cf_d`, "Riesz representer's second moment", Chinn conversion sentence | point-treatment, cross-fitting, collaborative, interventions, msm | print the robustness value and the benchmark row with plain labels; symbols in Details |
| stress surface: "induced association", "association population: full_fitted_population", "class-prediction change fraction", seeds | point-treatment, cross-fitting, collaborative, interventions, msm | print the cells the reading uses, or move the surface under "Go deeper" |
| support label: "experimental: No registered study covers this configuration. Nearest row: T18 (point-msm)"; "supported. Row G39... covers this configuration" | msm, interventions, offers, pricing | one plain sentence: what "experimental" or "supported" means for this result |
| estimand keys `ate_ipsi[...]`, `ey_policy[...]`, `cif_regimen[...]`, `ate_regime[...]` | interventions, longitudinal, offers, pricing, msm | expand each key once where it first prints; they are API keys, so the library keeps them |
| warnings with `/tmp/ipykernel_NNNN/...py:13:` paths and echoed source lines; `PositivityWarning` repeated | longitudinal, interventions | filter the warning after the cell that explains it, or explain it once |
| arm labels in alphabetical order (high, low, medium) | msm | print in the page's order |
| treatment printed as 0.0/1.0 floats; standardized covariates without a note | cross-fitting, interventions, longitudinal | one sentence in the data reading |
