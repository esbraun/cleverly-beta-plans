# X97 `score-assessment` design re-review (redeclaration a0b8b3d, plan rev 2.2)

Reviewed: cleverly-tmle `claude/project-thread-guuuq5` at a0b8b3d (the tree is clean and HEAD is
a0b8b3d), plans 9d70769 ("Rev 2.2"), and the latest entry in `progress.md`. I worked read-only on
the repo; my probes are `q1`-`q3` in this directory. `tests/unit/test_score_assessment_design.py`
passes at a0b8b3d (56 tests, 13 s).

## Verdict: queue as is

All eight findings are resolved or correctly deferred. Every number the coordinator listed
reproduces, and the budget and the command are right. The redeclaration introduces no blocker.
One should-fix (R1) is a note for the record and changes nothing in the declaration. Three nits
are optional.

## Numbers recomputed (`q1_numbers.py`, `q2_bias.py`, `q3_cal.py`)

| item | declared | recomputed |
| --- | --- | --- |
| `R_CAL` | 15,200 | 15,200. At 14,800 the family-wise pass is 0.9490 and fails the rule; at 15,200 it is 0.9519 |
| each log-ratio rd row at `R_CAL` | 0.978 | 0.9776 (pool mean 1.0317, tau 0) |
| `R_BIAS` | 1,600 | 1,600. At 1,200 the log-ratio DR S row is 0.972 |
| log-ratio DR rows at theory bias (0.1203, 0.1125) | 0.9954, 0.9983 | 0.9954, 0.9983 |
| power, size pass | 0.904, about 1 | 0.9038, 1.0 |
| n rule at 2,000 rows | move | pilot 1.0466 against oracle 1.0258: excess 0.0208, under the 99% interval of 0.0281. At the 50,000 cap: family 0.920, rows 0.951, so the decision is "move" |
| oracle agreement at 4,000 rows | agrees | pilot 1.0376 against oracle 1.0133: excess 0.0243, under 0.0299 |
| cost | 4.1 CPU-h, 1.0 h on 4 cores | 4.07 CPU-h. Sum of R x pilot seconds: 7,296 s (four difference-scale calibration groups) + 6,718 s (log-ratio 4k groups) + 105 s (power) + 254 s (DR) + 286 s (primary). 1.02 h on 4 cores, under the 8 CPU-h budget |

P(at least one false red) across all gated cells:
- 0.054 under the declared pooled reading;
- 0.006 if the log-ratio rd rows sit at their oracle ratios;
- 0.12 if `paired_crr_4k` S sits at its own pilot ratio, 1.047 (row pass 0.886).

The other 29 calibration cells pass with probability above 0.9999 at 15,200.

## Findings of the first review

| id | status | evidence |
| --- | --- | --- |
| B1 | **resolved** | `theory_bias` prices every positive bias row (`score_assessment.py:1077`). `bias_replicates()` returns 1,600, and `design_numbers()` reads each row at its theory bias. The oracle at fitted g confirms the bias: 0.128 and 0.121 against theory 0.120 and 0.113, which is inside 2.58 x 0.005. See nit R2 |
| B2 | **resolved** | The rd rows are in their own pool (`LOG_RATIO_RD`, `sizing_ratios`). The rule requires a family pass of at least 0.95 and each row at least 0.90. Every calibration group has a 2,400-draw pilot. The oracle CSV is first-principles (no `_one_step_estimates`). The n rule moved the log-ratio groups to 4,000. Numbers reproduce (above) |
| S1 | **resolved** | a0b8b3d is the declared commit. Its message and `regenerate.py:10-30` list every change since 3c00484 |
| S2 | **resolved** | The retry is now accepted only if the `scaled_var` test holds on every original numerator (`_numerator_score_ratio`), as well as the 1e-3 span bound. The span record carries `reduced`, the support reason reads `reduced_span` (experimental), and `comparison.csv` carries `reduced_fits` and `reduced_coverage`. T18 is a proper mutation control (below) |
| S3 | **resolved** | Every calibration group in the pilot CSV has 2,400 draws and 0 failures. `paired_2k` paired now reads 1.019 |
| S4 | **resolved** | The narrow route is declared in `regenerate.py:41-50`. It covers single-score rd rows only and needs the predicted sign, the 99% interval containing the theory or oracle value, and no defect |
| N1 | **deferred, correctly** | It belongs on the method-evidence page, which is not written yet. Progress lists it |
| N2 | no change needed | |

## The four deviations

1. **Move condition (accepted).** Rev 2.2 says to move "if no R gives each row at least 0.90". At
   2,000 rows each row reaches 0.90 near R = 30,000, but the family-wise 0.95 fails at every R up
   to the cap (0.920 at 50,000). Under the literal wording the study would stay at 2,000 with no
   R that meets its own declared calibration rule, which is not a valid design. The implemented
   condition, "no R meets the calibration rule (family 0.95 and rows 0.90)", is the only
   consistent reading. It was decided before any run, from the pilot and the oracle, and it moves
   n rather than a margin. Amend the plan's wording to match on the plans side; the declaration
   needs no change.
2. **Covariance term in the theory variance (correct, negligible).** I re-derived
   Cov(D_t, D_r | W) = -e_t e_r from the AIPW forms, and the code's term
   `-2 b_t b_r e_t e_r` (`score_assessment.py:1059-1063`) matches. A 400,000-draw Monte Carlo of
   Var(b_t D_t + b_r D_r) reads 0.42451. The formula gives 0.42564 with the covariance and
   0.42514 without it, so the term moves the result by about 0.1%.
3. **Oracle mechanism for the DR rows: logistic g fitted on each draw (accepted).** The study
   fits a main-terms logistic g, which is correctly specified on `noweight_law`, so fitted g is
   the right limit; true g would miss the projection. Small mismatch: the oracle's Newton fit is
   unpenalised, while the study's `LogisticRegression(max_iter=2_000)` uses the default
   L2 penalty with C = 1. At n = 4,000 the difference is negligible (nit R4).
4. **T18 (accepted).** It checks the witness: the accepted reduced fit meets `scaled_var`
   (ratio 1.5e-5 per progress) and reads experimental. It also has a nonzero mutation: forcing
   rank 1 on the declared-wrong-Q draw, with the geometric bound set to infinity, is refused by
   the score test alone (min ratio above 1), and accepted when the test is stubbed to 0. The
   score test is therefore the component that fails when it is wrong.

## New in the redeclaration

### R1 (should-fix, no change to the declaration): the pilot's excess over the oracle did not shrink with n

| row | 2k pilot - oracle | 4k pilot - oracle |
| --- | --- | --- |
| S (single) | +0.028 (SE 0.015) | +0.015 (SE 0.015) |
| S (paired) | +0.015 (SE 0.016) | +0.034 (SE 0.017) |
| SB | +0.028 (SE 0.017) | +0.014 (SE 0.015) |
| mean | 0.024 | 0.021 |

The oracle's own excess over 1 halves from 2k to 4k (S: 0.026 to 0.014), as the theory term
should. The pilot-minus-oracle gap does not halve, so that gap is not the best-constant term. It
may be a fitted-nuisance effect. About 0.009 of it is the general pilot level: the 29 other cells
average 1.009.

Neither n's rule fires, and the sizing reads the pilot, not the oracle, so `R_CAL` prices the
gap. But the plan's statement that n = 4,000 "roughly halves the predicted SE-ratio excess" is
true of the oracle only.

It also means a calibration red on these rows almost certainly could not use the S4 route: a red
needs a point above about 1.055, and the oracle value 1.013 then lies outside the interval. Such a
red would read as a defect suspect, which is the correct reading.

Record this in `progress.md` and on the evidence page. No change to the declaration is needed.

### R2 (nit): bias rows at the oracle bias

At the oracle values 0.128 and 0.121, `R_BIAS` = 1,600 gives 0.9895 and 0.9952 (joint 0.985).
The S row sits just under the 0.99 rule, which is read at the theory bias. Sizing at
max(theory, oracle) would give 2,000 (0.998 and 0.999). This is optional and would change the
declaration.

### R3 (nit): verdict-phase time at R = 15,200 is not in the cost model

The calibration bootstrap is 35 cells x 10,000 resamples x 15,200 rows. It is blocked
(`properties.py:954`, `bootstrap_draw_blocks`), so memory is safe, and minutes of time are
plausible. No precedent study has R above 8,000. A runner should expect a few minutes after the
last fit.

### R4 (nit): penalised against unpenalised g

See deviation 3 above.

## The command

Set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and
`NUMEXPR_NUM_THREADS` to 1, then run:

```
python -m tests.canonical.score_assessment.regenerate --output <empty dir outside the repo> --jobs $(nproc --all)
```

The run must start from a0b8b3d, with a clean tree and HEAD equal to its upstream. No
`--replicates`. This matches `regenerate.py` and `declared_run.declared`. The registration edits
(registry, descriptions, `EXEMPT_STUDIES`) are still not needed for the run itself.
