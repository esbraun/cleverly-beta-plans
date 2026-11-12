# X97 `score-assessment` design review (before the first run)

Reviewed: cleverly-tmle `claude/project-thread-guuuq5` at 8fb90bd (declaration 3c00484, then the
estimator fix 8fb90bd). Plan rev 2.1 section 5.1, `progress.md`. Read only; probes are in this
directory (`p*.py`, outputs `p*.out`). No learner was fitted except 27 fits in `p7`. The oracle
probes compute the one-step at the law's own Qbar and g, so they use no learner and are not a
study run.

## Verdict: queue after fixes

The law, truths, efficiency bounds, controls, seeds, red-cell declaration and run path are sound.
The design misses one thing, and both blockers come from it. The log-ratio risk difference
against the best constant has a known O(1/n) term: plan 2.6 itself names
`O((c_n - c_0)^2)`. The term moves these rows by 0.11 to 0.17 SD at the declared sizes, and it
also inflates their SE ratio. The sizing and the bias pass probabilities are computed as if it
were absent. The declared reading would then send a predictable non-defect red to "defect
suspect", and that reading has no way out for it. The fixes cost minutes of CPU, and each one
changes the declaration.

Counts: 2 blockers, 4 should-fix, 2 nits. Gated cells: 49 (32 calibration positives, 3 SE
controls, 6 bias positives, 6 untargeted controls, 1 size, 1 power), plus the primary.

| reading | P(every gated cell passes) | P(at least one false red) |
| --- | --- | --- |
| declared (pooled calibration 0.950, bias rows priced at zero bias) | 0.950 | 0.050 |
| best estimate: oracle SE ratio for the log-ratio rd rows (1.027 / 1.013), theory bias for the bias rows | 0.895 | 0.105 |
| log-ratio S rd true SE ratio 1.035 | 0.804 | 0.196 |
| 1.040 | 0.624 | 0.376 |
| 1.049 (the two pilot S rows pooled) | 0.163 | 0.837 |

(`p9_table.out`; the 29 other calibration cells pooled read 0.9974, bias family 0.906 as an
independent lower bound, size and power about 1.)

## Gated cells

"Perfect" means the pass probability at SE ratio 1 or bias 0. "Best estimate" uses the pilot
ratio, or for the three log-ratio rd rows the oracle ratio (`p4_oracle.out`, 40,000 draws); for
bias rows it uses the theory and oracle bias (`p2`, `p5`, `p6`). Every group has n = 2,000 rows
(about 1,000 per arm, about 900 per arm in each 10-fold training split) except the two DR groups
(n = 4,000). Every calibration cell has R = 7,600.

| cell | P(pass) perfect | pilot ratio -> P | best estimate -> P | control power | cell size |
| --- | --- | --- | --- | --- | --- |
| paired_2k S_risk_difference | 1.0000 | 0.986 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_2k S_calibration_intercept | 1.0000 | 0.968 -> 0.9885 | same | - | 2,000 x 7,600 |
| paired_2k S_calibration_slope | 1.0000 | 0.988 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_2k SB_risk_difference | 1.0000 | 1.000 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_2k SB_calibration_intercept | 1.0000 | 0.985 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_2k SB_calibration_slope | 1.0000 | 1.012 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_2k paired | 1.0000 | 1.059 -> 0.0992 | 1.019 (2,400-draw extension) -> 0.9998 | unpaired_se 1.0000 | 2,000 x 7,600 |
| paired_2k paired inflated_se_control | control | ratio 3.025 | | detects 1.0000 | 2,000 x 7,600 |
| paired_trial_2k S_risk_difference | 1.0000 | 1.022 -> 0.9994 | same | - | 2,000 x 7,600 |
| paired_trial_2k S_calibration_intercept | 1.0000 | 0.991 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_trial_2k S_calibration_slope | 1.0000 | 0.988 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_trial_2k SB_risk_difference | 1.0000 | 1.018 -> 0.9999 | same | - | 2,000 x 7,600 |
| paired_trial_2k SB_calibration_intercept | 1.0000 | 1.015 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_trial_2k SB_calibration_slope | 1.0000 | 1.007 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_trial_2k paired | 1.0000 | 1.015 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_cont_2k S_risk_difference | 1.0000 | 1.003 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_cont_2k S_calibration_intercept | 1.0000 | 1.013 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_cont_2k S_calibration_slope | 1.0000 | 1.001 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_cont_2k SB_risk_difference | 1.0000 | 1.001 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_cont_2k SB_calibration_intercept | 1.0000 | 1.002 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_cont_2k SB_calibration_slope | 1.0000 | 0.990 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_cont_2k paired | 1.0000 | 1.038 -> 0.8913 | same | unpaired_se 1.0000 | 2,000 x 7,600 |
| paired_cont_2k paired inflated_se_control | control | ratio 4.399 | | detects 1.0000 | 2,000 x 7,600 |
| equal_cont_2k paired | 1.0000 | 1.030 -> 0.9881 | same | no_residual_se 1.0000 | 2,000 x 7,600 |
| equal_cont_2k paired term_dropped_control | control | ratio 0.246 | | detects 1.0000 | 2,000 x 7,600 |
| paired_wald equal_risks (size) | 1.0000 at 0.05 | | 1.0000 at 0.07 | power cell | 2,000 x 7,600 |
| paired_wald c_0.13 (power) | 1.0000 (power 0.904) | | 0.99994 if SE ratio 1.05 (power 0.875) | - | 2,000 x 1,000 |
| single_crr_2k S_risk_difference | 1.0000 | 1.057 -> 0.1551 | 1.027 -> 0.9951 | - | 2,000 x 7,600 |
| single_crr_2k S_calibration_intercept | 1.0000 | 1.002 -> 1.0000 | same | - | 2,000 x 7,600 |
| single_crr_2k S_calibration_slope | 1.0000 | 1.014 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_crr_2k S_risk_difference | 1.0000 | 1.041 -> 0.7913 | 1.027 -> 0.9951 | - | 2,000 x 7,600 |
| paired_crr_2k S_calibration_intercept | 1.0000 | 0.993 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_crr_2k S_calibration_slope | 1.0000 | 1.000 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_crr_2k SB_risk_difference | 1.0000 | 1.036 -> 0.9230 | 1.013 -> 1.0000 | - | 2,000 x 7,600 |
| paired_crr_2k SB_calibration_intercept | 1.0000 | 1.004 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_crr_2k SB_calibration_slope | 1.0000 | 1.011 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_crr_2k paired | 1.0000 | 1.010 -> 1.0000 | same | - | 2,000 x 7,600 |
| paired_dr_4k paired (bias) | 1.0000 | | bias 0.000 -> 1.0000 | untargeted -7.2 SD, 1.0000 | 4,000 x 1,000 |
| paired_dr_4k S_risk_difference (bias) | 1.0000 | | bias 0.039 -> 1.0000 | untargeted -37.1 SD, 1.0000 | 4,000 x 1,000 |
| paired_dr_4k SB_risk_difference (bias) | 1.0000 | | bias 0.037 -> 1.0000 | untargeted -24.3 SD, 1.0000 | 4,000 x 1,000 |
| paired_crr_dr_4k paired (bias) | 1.0000 | | bias 0.000 -> 1.0000 | untargeted -4.1 SD, 1.0000 | 4,000 x 1,000 |
| **paired_crr_dr_4k S_risk_difference (bias)** | 1.0000 | | **bias 0.119 -> 0.9408** | untargeted -49.3 SD, 1.0000 | 4,000 x 1,000 |
| **paired_crr_dr_4k SB_risk_difference (bias)** | 1.0000 | | **bias 0.112 -> 0.9627** | untargeted -33.0 SD, 1.0000 | 4,000 x 1,000 |
| 6 untargeted_* controls | control | | | each detects 1.0000 | 4,000 x 1,000 |
| primary paired_2k paired | coverage floor 1.0000 at 0.95, 0.986 at 0.93; bias 1.0000 | | | - | 2,000 x 2,000 |

Every control has power at least 0.9999 (`design_numbers()`, recomputed in `p3`/`p9`). Every
calibration cell passes with probability at least 0.9999 under perfect calibration
(`per_row_pass` 0.99999999).

## Checks 1 to 6, briefly

1. **Law.** I recomputed the truths and bounds independently by oracle Monte Carlo, with no
   quadrature (`p8_diff_oracle.out`, 15,000 draws; `p4`, 40,000 draws):
   - `paired_2k` paired: truth 0.002167 against MC 0.002141 +- 0.000038.
   - `power_cont_2k` paired: truth 0.005633 against MC 0.005632 +- 0.000014.
   - `equal_cont_2k` paired: truth 0 against MC 0.000049 +- 0.000079.
   - The log-ratio paired row has standardized bias 0.002 +- 0.005 about its truth.
   - The efficiency bounds match MC SDs within 1% (ratio 0.990, 1.007, 1.007, 1.005, 0.997;
     each +-0.006), so the power 0.904 rests on a correct SD.

   Positivity: g lies in [0.23, 0.77] (observational), [0.22, 0.78] (H), [0.076, 0.924]
   (noweight) and 0.5 (trial). The auto `g_bounds` are 5/(sqrt(n) log n) = 0.0147 at n = 2,000
   and 0.0095 at 4,000 (`src/cleverly/utils/bounds.py:149`), so they never bind, and the
   known-mechanism remainder is exactly 0 on `trial`. Rows per arm and per fold are about 900
   per arm in each training split (default `n_folds=10`, `src/cleverly/methods.py:596`), with
   21 spline features per arm.
2. **Controls.** All 9 controls detect with probability at least 0.9999: ratios 3.03, 4.40 and
   0.246, and untargeted displacements from -4.1 to -49 SD. The pilot reads 3.21, 4.56 and
   0.272 on the same side.
3. **Ladder.** One n per cell, no ladder. The smallest cell has n = 2,000, which is adequate for
   the spline GLM per arm and the logistic g.
4. **Pass probability.** See the tables. The declared 0.95 is reproduced. The best estimate is
   0.895 (B1, B2).
5. **Something to measure.** The size cell is exactly 0 by construction (closed form,
   `test_score_assessment_design.py:89-101`) with spread 0.00959. No regression saturates (W is
   continuous). The truths are quadrature or closed form, never the plug-in. Weights are not
   used. One partial blind spot remains (N1).
6. **Declaration.** `publication_policy="gated"` (`tests/studies/score_assessment.py:780`). The
   red-cell reading is in the docstring of `tests/canonical/score_assessment/regenerate.py:10-26`
   and matches `guide/studies.md`. Its routing of a predictable non-defect red is the problem in
   B1 and B2.

## Findings

### B1 (blocker): the log-ratio DR bias rows are priced at zero bias; their predicted bias is about 0.12 SD

`paired_crr_dr_4k` S_risk_difference and SB_risk_difference estimate R(s) - R(c), where
c = log(E Qbar_t / E Qbar_r) is the minimiser of the estimated risk. So R_n(c_n) <= R_n(c_0), and
the estimate is biased upward by about Var(R_n'(c_0)) / (2 R''(c_0)), which is O(1/n). This is
plan 2.6's `O((c_n - c_0)^2)` term.

- Analytic value at the declared Qbar and the true g (`p2_bias.out`): 0.123 and 0.115 SD at
  n = 4,000.
- With the estimated logistic g projection (`p6_projection.out`): 0.119 and 0.110.
- Oracle Monte Carlo with the library's `_one_step_estimates` (`p5_dr_oracle.out`, 10,000
  draws): 0.119 +- 0.010 and 0.112 +- 0.010. The paired rows read 0.002, because c cancels.

At R = 1,000 the 99% half-width is 0.0815, so these rows pass with probability 0.941 and 0.963,
or about 0.906 jointly. `design_numbers()` evaluates them at 0
(`tests/studies/score_assessment.py:1114-1116`), and `test_each_positive_bias_row_passes_at_zero_bias`
(`tests/unit/test_score_assessment_design.py:194`) asserts > 0.999. A red row here is declared
"a defect suspect: the power and every truth are exact-law numbers" (`regenerate.py:16-17`), but
the theory predicts this bias and no code fix exists for it. That reading forces a rerun or a
redesign.

**Fix (changes the declaration):**
- Compute each bias row's pass probability at its theory bias in `design_numbers()`. The
  analytic formula is in `p2_bias.py`.
- Assert at least 0.99 per row.
- Size `paired_crr_dr_4k` to R = 2,000. Pass becomes 0.9995 and 0.9998, at a cost of
  +0.03 CPU-h. This is pre-run sizing at the right design point, not bought replications.

### B2 (blocker): the calibration sizing pools the log-ratio rd rows with cells they are not exchangeable with

The pooled rule (`repeated_sizing.calibration_replicates`) gives every one of the 32 cells the
arm mean (1.009) plus a heterogeneity tau of 0.0073. The log-ratio risk-difference rows differ
in structure, through the same best-constant term as B1:
- Their oracle SE ratio at n = 2,000 is **1.027 +- 0.004 (S) and 1.013 +- 0.004 (SB)**
  (`p4_oracle.out`). That is 7 SD from 1 and 4.5 SD above the arm mean that the pooled reading
  allows.
- The pilot reads 1.057 and 1.041 for the same S parameter on two independent streams (pooled
  1.049 +- 0.019) and 1.036 for SB.

Moved into their own pool group, the three cells pass with family probability **0.42 at
R = 7,600, 0.55 at 12,000 and 0.78 at 40,000** (`p3_pass.out`). Pricing them at the oracle
ratios instead gives 0.99. The answer depends on whether the fitted-nuisance ratio is near 1.027
or near 1.05, and the 800-draw pilot cannot tell the two apart.

The reading also cannot classify such a red. A red needs an upper end above 1.07, so a point
estimate above 1.048 and a lower end above 1.026. The "interval contains 1" exit
(`regenerate.py:12-15`) therefore never applies, and an intrinsic finite-sample excess is routed
to "defect suspect" with no defect to fix.

**Fix (changes the declaration: the pilot CSVs, possibly `R_CAL`, and the design test):**
1. Extend the pilot of `single_crr_2k` and `paired_crr_2k` to 2,400 draws on the
   `se_ratio_pilot` stream (replicates 800-2399), as was already done for `paired_2k`. That is
   about 3,200 fits, roughly 0.14 CPU-h or 3 minutes of wall time on 4 cores.
2. Treat the log-ratio rd rows as their own pool group in `calibration_groups`, for example by
   giving them an arm key of their own.
3. Recompute `R_CAL`.
4. Add the oracle SE ratio, a fit-free Monte Carlo of about 75 s (`p4_oracle.py`), to the design
   test as the declared finite-sample reference.

If the extended pilot reads 1.045 or more, no R reaches 0.90. Then the design must change before
the run. The option that does not weaken the design is n = 4,000 for the two log-ratio groups,
which halves the O(1/n) term in SD units. Do not widen the band.

### S1 (should-fix): the declaration commit does not contain the retry its pilot used

At 3c00484, `src/cleverly/effect_curves.py` has no `_REDUCED_SPAN_BOUND` (`git show
3c00484:... | grep -c` returns 0). Yet the declaration's docstring
(`tests/studies/score_assessment.py:30-34`) and the committed pilot (`failed = 0` on both
log-ratio groups, asserted at `test_score_assessment_design.py:171`) need it. Without the retry,
the pilot failed 12 of 1,600 fits, and `paired_crr_2k`'s 8/800 = 1.0% sits on `FAILURE_BOUND`
0.01, so the run would breach the bound about half the time. Declared numbers that depend on
8fb90bd:
- the log-ratio pilot rows (SE ratios, seconds, failures);
- `R_CAL`, through the pooled ratios;
- the failure-bound margin.

The study modules are byte-identical across the two commits (`git diff 3c00484 8fb90bd --stat`
touches only `src/` and `test_score_assessment_tmle.py`), and the manifest records HEAD. So the
run will describe the bytes that ran.

**Fix (no declaration change):** name 8fb90bd, or the commit of the B1/B2 fixes, as the declared
commit in `progress.md`, the runner brief and the method-evidence page. Since B1 and B2 need a
new declaration commit anyway, make that commit the declaration and say what changed since
3c00484 and why.

### S2 (should-fix): the retry is a data-adaptive submodel whose score equations hold only to a fixed tolerance

8fb90bd chooses the span rank from the data. It accepts a fit when every numerator lies within
`_REDUCED_SPAN_BOUND = 1e-3` of the reduced span (`effect_curves.py:1247`). Each dropped
equation then holds only up to 1e-3 x ||column|| x ||residual||. That is about 0.045 SE at
n = 2,000, which is negligible, but it is not o_P(n^-1/2) as n grows. Plan 2.4 and 2.6 assume
every span equation is solved and do not record this.

The study is unaffected. Collinearity occurs near slope 0.5 and at 0, and the declared true
slopes are 0.734, 0.835 and 0.259, so the probability that the retry fires goes to 0 and the
limit law is unchanged. The argument fails for a user whose true slope sits at a collinear
point, and slope 0, an uninformative score, is a realistic case. The study also cannot see the
path: about 0.75% of log-ratio fits (around 57 per group) take it, and a wrong sign there would
barely move a ratio. T7a checks one draw within 4 SE.

**Fix:** record the argument in plan 2.4/2.6. Make the bound shrink with n, for example
`min(1e-3, 0.05/sqrt(n))`, or refuse when it is not met. Before the run, publish the count of
reduced-span fits per group (`assessment.span["rank"] < columns`) and their coverage in
`comparison.csv`. The bound change affects the run's bytes, and the `comparison.csv` column
changes `score_assessment.py`/`_properties.py`, so do both before the run.

### S3 (should-fix): the committed pilot does not hold the `paired_2k` extension that progress cites

`progress.md` says the paired ratio 1.059 was noise (2,400 draws read 1.019), but the CSV still
holds 1.059 at 800 draws. That value raises tau and therefore `R_CAL`. Commit the extended
summary with B2's extension (changes the declaration).

### S4 (should-fix): the red-cell reading has no route for a theory-predicted finite-sample term

B1 and B2 show the gap. After the B1/B2 fixes the risk is small, but the reading should still
say what happens to a red whose size matches the declared O(1/n) prediction. One option is: "a
red bias or calibration row on a log-ratio risk difference whose excess matches the design
test's declared second-order prediction within its 99% interval is finite-sample, not a defect
suspect; it goes to `reporting` with an owner." It must be declared before the run, and it
changes the regenerate docstring. The stricter alternative is to rely on B1/B2 alone.

### N1 (nit): calibration rows on law H whose S is linear in W1

tau = 1 + W1 lies in span(1, S) exactly for `paired_cont_2k` S and `equal_cont_2k` S, so the
plug-in part phi(tau - phi'beta) of their calibration curve is 0 at the truth, and those rows
cannot see a defect in that term. The binary groups, where tau is nonlinear, cover it. No change
is needed. Mention it on the evidence page.

### N2 (nit): the power cell is robust

Even at SE ratio 1.05, power is 0.875 and the cell passes with probability 0.99994. No change.

## Check 8: the pilot's log-ratio rd bias of 0.13 to 0.20 SD

This is a finite-sample feature, not a defect.
- **The bias.** The best-constant term predicts 0.167, 0.167 and 0.118 SD at n = 2,000
  (`p2_bias.out`). The pilot reads 0.201, 0.163 and 0.132. The oracle one-step with no learner
  reads 0.160 +- 0.005 and 0.113 +- 0.005 (`p4_oracle.out`). The paired row, where c cancels,
  reads 0.002.
- **Coverage.** At oracle values coverage is 0.955 and 0.952. The calibration gate does not read
  bias, and its coverage band [0.92, 0.98] accepts this.
- **No masking.** The gate does not pass for the wrong reason: the excess of SE ratio above 1
  also appears with oracle nuisances (1.027), so a defect is not hiding behind it.
- **Where it bites.** The term matters in two places: the DR bias gates (B1, 0.12 SD against an
  effective 0.17 threshold at R = 1,000) and the SE-ratio band (B2).

## Check 9: running without registration

The declared run executes and records correctly without the registry, descriptions and
`EXEMPT_STUDIES` edits:
- `regenerate.py` passes the modules straight to `tests.canonical.declared_run.run`.
- The driver writes `equivalence.csv` with zero rows when `reference is None`.
- No part of the property phase reads the registry.
- I ran the driver's verdict path (generate, stamp, `summarize_properties`,
  `property_accounting`, `correct_properties`) on 3 replicates per group (`p7_verdict_path.py`).
  It produced 49 cells in 4 families with no exception. The smoke recorded in progress skipped
  this path.
- T14 (`tests/unit/test_score_assessment_tmle.py:971-980`) stays skipped until the study is both
  registered and has `properties.csv`.
- Registration changes neither `STUDY` nor a study module, so `declaration_hash` and the
  manifest remain valid.

Registration will need:
1. `tests/studies/evidence/registry.py`: import `tests.studies.score_assessment.STUDY` in
   `registered()` beside the other imports (`:588`) and add it to the returned records.
2. `tests/studies/evidence/descriptions.py`: a description for the primary
   (`paired_2k`, `risk_difference[S - SB]`) and for all 49 property cells.
3. `src/cleverly/_support_rows.py:5296` `EXEMPT_STUDIES`: `"score-assessment"` with a reason
   ending in "." The study is evidence for `SCORE_ASSESSMENT_MEASURED`/`SCORE_PAIRED_MEASURED`,
   not for an `ALL_ROWS` row. `tests/unit/test_support_rows.py:166-174` needs this in the same
   commit as item 1.
4. Outside the run, but required by the record: the page
   `docs/technical-reference/method-evidence/score-assessment.md` with the heading
   `score-assessment-by-tmle`, the validation-grid rows, and red-cell ledger rows for any red.
