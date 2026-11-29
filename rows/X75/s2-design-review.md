# X75 S2 `point-mtp-tuning`: design review 1

Reviewed at cleverly-tmle `7cdf501` (branch `claude/project-thread-8g37jr`) against plan rev 5,
sections 5 and 5.2. This is the first design review, before any run.

## Verdict: queue after fixes

There is one blocker. `summarize_properties` raises once every fit has finished, because two of
the declared control kinds are not registered with the shared verdict code (B1). The fix is
small and leaves the declaration unchanged. Every law, truth, control power and replication
count I checked holds. The n = 6,000 strata deviation is the right fix, but the reason the code
gives for it is wrong (S1).

Counts: 1 blocker, 2 should-fix, 2 nits.

## Gated cells

R = 4,000 for every fit set. "Pass at pilot" uses the cell's pilot SE ratio and c = 0.756, the
SD of the SE ratio is c/sqrt(R), and the 99% interval must lie in [0.93, 1.07]. At SE ratio 1
each row passes with probability 0.9990.

| row | pilot SE ratio (draws) | pass at pilot | weakest targeted control: expected reading, power | smallest per-fit cell |
| --- | --- | --- | --- | --- |
| Q1 `population_quantile_tau2` | 0.9896 (2,000) | 0.992 | term-dropped 0.618, power about 1 | 2,000 rows |
| Q2 `stratum0` (n = 6,000) | 0.9853 (800) | 0.980 | term-dropped 0.785; pooled-tuner bias 8.1 SE, coverage 0.000; power about 1 | 1,837 stratum rows |
| Q2 `stratum1` | 1.0190 (800) | 0.954 | term-dropped 0.619, power about 1 | 2,326 stratum rows |
| Q2 `stratum2` | 0.9923 (800) | 0.996 | term-dropped 0.632; pooled-tuner bias 9.7 SE, coverage 0.000; power about 1 | 1,837 stratum rows |
| Q2 marginal | 1.0143 (800) | 0.981 | term-dropped 0.753, power about 1 | 6,000 rows |
| Q3 `missing` | 0.9938 (800) | 0.997 | term-dropped 0.621; respondent truth bias 2.39 SE, coverage 0.335; power about 1 | 1,485 respondents (pi at least 0.105) |
| Q4 `level0` | 0.9869 (800) | 0.986 | term-dropped 0.647, power about 1 | about 1,000 rows at each Z (P(z given A, W) at least 0.054) |
| Q4 `level1` | 0.9998 (800) | 0.999 | term-dropped 0.623, power about 1 | about 1,000 rows at each Z |
| Q5 `atoms` | 0.9997 (800) | 0.999 | term-dropped 0.744, power about 1 | 500 atom rows, 1,500 continuous |
| Q6 `fold_average_fitted` | 0.9868 (2,000) | 0.985 | none beyond the standard two (as the plan allows) | 400 held-out rows, 1,600 training rows a fold |

Every row also has the shared controls: the shrunken-SE control reads 0.70 times the row's SE
ratio, and the noise control about 0.71 times it. Both have power about 1. Each coverage gate
at 0.95 passes with probability greater than 0.99999. The primary scenario (1,000 replicates;
pilot bias -0.006 SD, coverage 0.948) passes with probability about 1.

**Family.** My recomputation of the repo's arm-pooled predictive rule
(`repeated_sizing.calibration_replicates`, tau = 0) gives 0.9591 at R = 4,000 and 0.9287 at
3,600. That confirms the deviation from the plan's 3,600; R was not copied from a sibling
study. At a true SE ratio of 1 the family of 10 rows passes with probability 0.990, so the chance
of at least one false red is 0.010, and 0.041 under the predictive rule. Treating each row's
pilot mean as its true value gives 0.876, mostly from `stratum1` at 1.019. A pilot SD of 0.027
covers that departure, and the rule pools the rows (tau = 0). The guide's fallback also passes:
the family at SE ratio 1 is 0.990 and every plug-in pass is at least 0.954. **No finding.**

## Checks

1. **Law: no finding.** I recomputed the truths by Monte Carlo on 3 to 6 million draws, apart
   from the design test:
   - Q5: theta 1.0409 (quadrature 1.0406), psi 0.65565 ± 0.00011 (quadrature 0.65555).
   - Q3: respondent quantile -0.1893 (-0.1897), respondent truth 0.69517 ± 0.00018 (0.69495).
   - Q2: each stratum's share, theta and psi agree within 2 SE; marginal 0.70979 (0.70978).
   - Q6: Phi(delta(P)) = 0.78009 ± 0.00018 (tau = 0.78).

   The middle stratum's median is exactly the pooled median (0 by symmetry). Positivity: the
   shift density ratio is at most about 2.1 on the base law, about 3.3 on Q5 and about 4.5 on
   Q6. Q5 is in case A1: F(0.5-) = 0.222 and F(0.5) = 0.472 against q = 0.8. Q5's theta sits
   27.2 tuner SEs below the R-b3 edge b = 1.5, so the per-fit refusal probability is negligible.
   Q6's bracket gives Phi(0) = 0.650 and Phi(1.5) = 0.934 against tau = 0.78, so brentq never
   fails. Under the undersmoothed rule the kernel biases are at most 0.67% (Q5's dPhi) at each
   cell's n.

2. **Controls: no finding on power.** Every targeted control sits on the tuning term, the term
   the cell exists to test, and none sits on an instrument. The Q5 deviation strengthens the
   cell. On law QA the term-dropped ratio would be 0.939, above the 0.85 floor. On the new law
   it is 0.744. The positive itself would also catch M75-a1b (the f_c normalisation): it would
   read 0.931, and the 99% interval would leave the band with probability about 0.99. B1 is
   about the wiring of the controls, not their power.

3. **Ladder: no finding.** The study has one n. The per-fit cells are in the table above.

4. **Pass probability.** Computed above. No finding.

5. **Something to measure: no finding.**
   - No regression saturates: W is continuous in every learner design, and S enters a GLM
     whose true coefficient is 0.
   - Q_BOUNDS (0, 1) never binds on a Beta outcome.
   - The middle stratum's control would be zero by construction and is correctly not declared
     (`test_point_mtp_tuning_design.py:229`).
   - The density ratios vary.
   - The plan's section 2.8 verdict is "not the linear-remainder form" (accepted), so no
     non-H1 cell is needed.
   - Q6's truth substitutions are immaterial (pilot full-sample coverage 0.9505, so the
     control is not declared). Its positive checks the fold-average SE only, as the plan
     accepted.

6. **Comparator: no finding.** No comparator, no `pending_reference` and no R runner.
   `canonical_point_mtp_tuning.py:10-11` and plan 5.2 agree.

7. **Declaration: S2 below.** The publication policy `reporting` is declared
   (`canonical_point_mtp_tuning.py:29,401`).

**Harness wiring.** The following match mtp-tuning's pattern:
- `FIT_SETS`, `_cells_of`, `DERIVED_CELLS` (`calibration_derived`) and `calibration_controls`;
- the noise scale for n = 6,000: `NOISE_SD` is the 6,000 spread times sqrt(2,000), then divided
  by sqrt(`calibration_n` = 2,000);
- `REPLICATE_TRUTH_CELLS` and `replicate_truth`, which use the same seed stream and
  `random_state=0`;
- the seeds: named streams, the pilot on `diagnostic`, a new study seed;
- `FAILURE_BOUND`, `PROPERTY_WITNESS` and `PROPERTY_RULES`;
- `truth_varies_by_replicate=True`.

`tests/unit/test_point_mtp_tuning_design.py` and `tests/unit/test_study_provenance.py` pass (234
tests). A `generate_property_rows(budget=3)` probe fitted every set in 10.7 s, giving 126 rows in
42 cells with n = 6,000 on the strata rows. `summarize_properties` then failed (B1). The budget
estimate is about 12.2 CPU-hours (pilot seconds times R), not the plan's 6, because of n = 6,000
and R = 4,000. The design test bounds it at 20.

## Findings

### B1 (blocker): two declared control kinds are unknown to the verdict code, so the run crashes after its fits

`pooled_tuner_truth_control` and `respondent_truth_control` (`canonical_point_mtp_tuning.py:340-344`)
are in neither `SE_CONTROL_SIDES` nor `COVERAGE_CONTROLS`
(`tests/studies/evidence/property_verdicts.py:1170-1203`). `calibration_verdicts` therefore
raises `ValueError: unknown calibration cell kind 'respondent_truth_control'`
(`property_verdicts.py:1307`). I reproduced it: `summarize_properties` failed on the budget-3
rows. This happens in regenerate after every property fit has run, so the runner would lose
hours and the run would have to be relaunched after a code change. `calibration_rule` builds its
failure-accounting clauses from the same two dicts (`property_verdicts.py:2685-2700`), so a lost
replicate on these cells would have no clause either.

With both kinds patched into `COVERAGE_CONTROLS`, `summarize_properties` returns 42 rows.

Smallest fix:
- Add both kinds to `COVERAGE_CONTROLS`, which reads `coverage.high < 0.92`. That is the plan's
  reading for a truth substitution.
- Add a design-test case that runs `summarize_properties` on a small synthetic or budget frame,
  so the fast tier catches an unregistered kind.

**Declaration:** unchanged. The plan already declares these as coverage controls.

### S1 (should-fix): the n = 6,000 strata fix is right, but its stated mechanism is wrong

The comment at `point_mtp_tuning_properties.py:106-111` and the CONFIGURATION entry blame a
thin stratum's noisy kernel estimate of f(theta). The evidence contradicts that.

1. **The term-dropped control tracks the full SE ratio.** In the committed n = 2,000 pilot
   (`strata_n2000`), each row's term-dropped ratio over its expected ratio equals its full SE
   ratio:

   | row | dropped / expected | full SE ratio |
   | --- | --- | --- |
   | stratum0 | 0.8198 / 0.7852 = 1.044 | 1.045 |
   | stratum1 | 1.020 | 1.017 |
   | stratum2 | 1.048 | 1.051 |
   | marginal | 1.038 | 1.038 |

   If f-hat inflated the tuning term, the term-dropped SE would stay at its expected value and
   only the full ratio would rise. Instead the inflation lies outside the tuning term.

2. **The kernel noise is too small to explain it.** A first-order kernel-noise calculation
   predicts only +0.8% to +1.3% at 612 to 775 rows (`probe_jensen.py`).

3. **The stratum construction is exact.** I ran a paired probe: 300 draws at n = 2,000, each
   stratum row against an unstratified `TMLE` fit on that stratum's own rows
   (`probe_paired.py`, `paired.log`). The two SEs agree to 0.9995 to 0.9998 (pairwise SD
   0.0013 to 0.005), and the estimates correlate at 1.000. Both read an SE ratio of about 1.035.
   So the stratum construction adds nothing, and no M75-b2-type defect hides behind the larger
   n. The base law at n = 700 reads 1.000 (95% interval 0.958 to 1.047, 800 draws), so the
   effect is a small-sample property of the stratum laws in the non-tuning part of the curve,
   not of the base law.

The declaring thread's conclusion holds: the high reading comes from sample size, not from the
stratum construction. The 6,000 fix is therefore legitimate and not gaming.

Smallest fix:
- Correct the comment and the red-cell sentence ("a thin stratum ... read against its pilot
  c"). Record that the stratum rows equal the unstratified fits on the stratum's rows, and that
  the n = 2,000 excess lies outside the tuning term.
- Optionally, the paired equality could become an exactness witness in the design test.

**Declaration:** text only. n and R do not change.

### S2 (should-fix): the red-cell reading omits the finite-sample-red criterion and an owner row

The guide's "Red cells" section requires the following to be declared before the run: a red
calibration row is finite-sample only when its SE-ratio 99% interval contains 1, its coverage
is consistent with 0.95 and the diagnosis finds no defect; such a row then goes to an owner row.
mtp-tuning declares this by reference ("As `mtp-boundaries`, with the owner row …",
`canonical_mtp_tuning.py:26-27`). S2's docstring (`canonical_point_mtp_tuning.py:23-29`) does not
declare it and names no owner row.

Smallest fix: add the sentence and an owner row such as `point-mtp-tuning-calibration`.

**Declaration:** this is a change to the declaration text.

### N1 (nit): the design test does not assert Q5's margin from the R-b3 edge

The design test checks only `value + 1 > theta > value` (`test_point_mtp_tuning_design.py:120`).
It does not check the plan's 8-SE margin or the refusal-probability rule of 1/(10 × fits). The
actual margin is 27.2 SE, so this costs nothing to add: assert
`(1.5 - theta) / law.tuner_se(2000) >= 8`.

### N2 (nit): the study has no descriptions yet

None of the 42 cells, three estimands or the scenario has an entry in
`tests/studies/evidence/descriptions.py`, and `cell()` raises `Undescribed` for each. Regenerate
does not read descriptions, so this does not block the run, but it is needed at registration.
Add the entries with the method-evidence page.

## Scratch files cited

All are under `/tmp/claude-0/-home-user/3edfca6e-3a55-538c-b164-d8ff4bc69bd8/scratchpad/s2-design-review/`:
- `probe_paired.py` and `paired.log`: the S1 paired probe;
- `probe_small_n.py` and `small_n.log`: the base law at n = 700;
- `probe_jensen.py`: the kernel-noise calculation;
- `probe_pass.py`: the pass probabilities;
- `probe_truths.py` and `probe_strata.py`: the Monte Carlo truths;
- `probe_budget.py`, `probe_budget.log` and `probe_summary.py`: the B1 reproduction.
