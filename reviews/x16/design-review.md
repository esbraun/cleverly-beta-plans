# X16 pre-queue design review: `canonical-ctmle-sequences`

Opus high review at cleverly-tmle 67155f2, run under the pre-queue design review rule.
Probe scripts: `reviews/x16/design-sims/`.

**Verdict: needs replanning.** The primary R comparison and the outcome-correct double-robustness
law cannot detect the failures they target. More replicates or grid changes do not fix this.
Plan sections 3.4 and 3.5 need revising before the study is queued.

## BLOCKING

**B1. The primary law makes the R comparison degenerate** (`tests/studies/canonical_ctmle_sequences.py:9-13, 289-303`; plan 3.4).
- The binary law's GLM outcome model `Y~A+W1+W2+W3` is correct, so every candidate g is consistent. Positivity is never stressed: g is in [0.08, 0.91] and the 0.025/0.975 bounds never bind.
- Package lasso equals plain TMLE (unpenalized logistic g) within 7.5e-6 (4e-4 SD, SD 0.0201) on 8/8 probe replicates (1000-1007). The C-TMLE1 final step's in-sample argmin runs to the last penalty in 7/8; CV-selected indices were 0, 1, 2, 20. Learners: within 0.037 SD of plain TMLE on every replicate.
- 400-replicate simulation: intercept-only g, W1-only g and the untargeted GLM plug-in differ from correct-g TMLE by mean <= 0.002 SD (difference SD 0.08 SD). The 99% half-width at 800 replicates is 0.008 SD against a 0.15 SD margin; RMSE ratio 0.998-0.999.
- Bias, coverage, SE and paired gates therefore have power about 0 against no sequence, a selector stuck at index 0, no final step, and no targeting. This breaks the targeting-witness rule (`method-benchmarking.md:37-38`) and is the case `collaborative-tmle.md:231` warns about. `moved.max() > 1e-3` (`test_method_evidence.py:1568`) passes trivially.
- Fix (a): a law with a misspecified GLM outcome model, an instrument, and a confounder that enters late on the path. A design test in the `BIAS_FACTOR` style asserts per-candidate TMLE limits spread at least 1 SD, and that stuck-at-0 and no-final-step mutations move the paired mean by > 0.15 SD with power >= 0.8 at 800 replicates.
- Fix (b): quirk 2 still drives R to the endpoint, so gate on what both sides compute identically. Per replicate, compare full-sample accepted indices and per-candidate estimates and losses (package `_indexed_path` with the construction criterion matched to R's always-penalized one, as the fixture does), and the final step started from R's `best_k`, at fixture tolerances (exact, 1e-6). Keep selected-estimate pairing descriptive.

**B2. The outcome-correct DR cells cannot see the outcome leg** (`ctmle_sequence_properties.py:96-108, 165-191`; `test_ctmle_sequences_design.py:67-73`).
- A KL floor of 0.01 does not imply bias. With constant Q and main-terms logistic g, standardized bias at n=700 is 0.081 (n=200,000). If the selector ignores the outcome learner and ends at main terms, the cell passes with P = Phi((0.1755-0.081)/0.0289) = 0.9995.
- `both_wrong` is `discrete ((),)`, the unadjusted estimator at 2.91 SD, not the strategy under test.
- Fix: a propensity whose main-terms projection leaves bias >= 1 SD at n=700 under constant Q; replace the KL test with that bias witness; make the both-wrong controls `lasso` and `learners` with `DummyRegressor`.

## SHOULD-FIX

**S1. The adapter guard almost never applies, and the adapter is never checked against R** (`run_ctmle_sequences.R:242-264`). R chose the last penalty on 10/10 probe replicates (one-sided 95% CP lower bound 0.74), so "rethrow unless best_k is last" lets almost any error through. The adapter is faithful in design (type 1 reports `est[best_k]`; `varDstar/n` is the same D* variance) but unchecked. Fix: also match the quirk-7 error text ("length of 'dimnames' [1] not equal to array extent"); run `rebuild_type1` on every non-adapter replicate and on the witness seeds where `ctmleGlmnet` completes; assert rebuilt `best_k` and `results.all$est` equal `ctmleGlmnet`'s.

**S2. The expected adapter rate rests on the wrong quantity** (`README.md:52-64`; `canonical_ctmle_sequences.py:267-271, 695-751`). The 34% is the package's CV `selected` index; the reported index is the last penalty in 7/8 (final step), close to R's 100%. Expect about 0 of 800 compared replicates (95% upper bound about 207), selected by R's own choice. The grid is not at fault: it ends at 0, and penalties below 5.8e-4 add near-duplicates. Fix: restate the expectation from the probe; write package `selected`, `final` and accepted indices next to R's `best_k` in `r-selection.csv`; make the `claims.py` citation handle 0 compared replicates; label the interval conditional; publish the adapter rate without gating it.

**S3. Each selector-necessity positive cell passes with P about 0.05 when correct.** Precedent standardized bias 0.217; 99% half-width 0.091 at 800 replicates, so passing needs |b| < 0.159 (z = -1.64). Only the RMSE leg discriminates (0.241 vs 0.50). Fix: declare the expected red with the precedent number; give the RMSE leg a bootstrap upper bound; reconsider F18 owning a point-bias red.

**S4. Green coverage and SE rows say nothing about F18.** With the outcome model correct, Lemma 2 gives Delta(P1) = 0, so coverage is conditional on (Qbar_n, Qbar_0), which the F18 reopening sentence excludes. Fix: say so in Limitations of `c-tmle-candidate-sequences.md`.

**S5. The multi-arm `lasso_treatment_correct` cell tests only the unpenalized endpoint** (penalty 0 in 12/12 smoke seeds, impl-review NIT 15). Fix: publish the `selected`/`final` distribution and limit the claim.

## NIT

- N1. `README.md:59` and evidence row 62: "selects the penalty 0" should say "CV-selected".
- N2. `binary_learners` entry 4 (lambda 0.028) keeps candidates close; the informative law should spread them.
- N3. The necessity RMSE clause and `rmse_ratio=1.0` for the control (`ctmle_sequence_properties.py:383`) carry no Monte Carlo statement.

## Pass probability when correct

| gate | pass probability | note |
| --- | --- | --- |
| primary bias (4 cells) | about 1 | |
| primary coverage floor | each fails with P about 7e-4 | |
| primary SE ratio, paired gates | about 1 | |
| primary family | >= 0.99 | power about 0 (B1) |
| DR treatment-correct | about 0.9998 | TMLE stand-in: -0.075 +/- 0.016 |
| DR outcome-correct | about 1 | power about 0 (B2) |
| selector necessity, positive | about 0.05 each | expected red, F18 |
