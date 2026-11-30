# X2 S1 `replicate-weight-tmle`: design review 2 (revision cf83f210d)

**Verdict: queue after fixes.** cf83f210d fixes all eight round-1 findings as written. The
oracle Monte Carlo, the paired plug-in centre, per-cell sizing, the S2 post-pilot recomputation,
the S3 allowance and the N1 to N4 changes are in the code, and the design test passes (43 passed,
`/tmp/claude-0/x2-s1-dr2/design-test.log`). The budget arithmetic is exact.

The new sizing treats the pilot's centre as known, and it is not. The pilot computes the centre's
SE (`centre_se`) and writes it to a file, but no code reads it. At 400 draws that SE is about
0.009 on A15 and about 0.019 on A31m, against margins above the band edge of about 0.022. So the
declared cell passes (0.96 to 0.99) and the family false-red figure (0.245) do not hold over the
pilot's own sampling. The same unmodelled SE makes the new "wholly below the reference" clause
move `REPLICATE_DF_FLOOR` on design noise.

Separately, the red reading's reference is the arm's own pilot centre. It is therefore circular
for any defect that is present in both the pilot and the run (Q1).

Counts: 1 blocker, 3 should-fix, 3 nits. B1, S1, S2 and S3 change the declaration.

Probe scripts: `/tmp/claude-0/x2-s1-dr2/q.py`, `q2b.py`, `q3.py` and `q3b.py`. They reuse the
round-1 paired draws in `/tmp/claude-0/x2-s1-dr/paired_*.csv`, read only.

## Per-cell table

Column definitions:

- **R** is `SIZED_REPLICATES`, and I recomputed it: `size_cells(PLANNED_CENTRES)` returns exactly
  the declared dict.
- **Declared pass** is the plug-in pass: the product over counted arms at the planned centres,
  with the formula SD.
- **Predictive pass** integrates over the centre's own SE at the pilot's 400-draw precision. That
  precision is from the round-1 paired probes, scaled to 400 draws: A15 0.0088, A31m 0.019, the
  B, S3, U and P cells about 0.011, and A31 and A63 about 0.008. The figure is a range from the
  weakest arm to the product of all arms. The true joint pass lies between the two, because arms
  share draws and share most of their centre error.

| cell | R | counted arms | declared pass | predictive pass at 400-draw centre SE | control power | smallest cell |
| --- | --- | --- | --- | --- | --- | --- |
| A15 | 26,400 | 5 | 0.963 | **0.73–0.82** ((L) bootstrap 0.83; 0.87 at the measured influence SD) | none on cell | n = 600, 30 PSUs; (R) BRR half-sample 300 rows, about 130 controls |
| A31 | 7,600 | 5 | 0.969 | 0.88–0.95 | IID, cluster, Fay and JKn mutations: 1.0 (margins unchanged; a larger R only helps) | 1,240 rows, 62 PSUs |
| A63 | 5,600 | 5 | 0.976 | 0.91–0.98 | none | 2,520 rows |
| B15 | 5,600 | 2 | 0.994 | 0.94–0.96 | none | V = 2: 300 training rows, about 130 controls |
| B31 | 5,600 | 2 | 0.964 | 0.86–0.93 | IID, cluster, mutations: 1.0 | 620 training rows per fold |
| B63 | 5,600 | 2 | 0.990 | 0.93–0.96 | none | 1,260 training rows per fold |
| A31m | 28,800 | 3 | 0.963 | **0.46–0.69** ((R) JKn 0.72 at the measured SD; no R reaches 0.90 at this centre SE) | diagnostic (L) 1.36, reported | 1,240 rows |
| S3 | 9,200 | 2 | 0.970 | 0.82–0.91 | none | V = 3: 400 training rows |
| U | 7,200 | 2 | 0.971 | 0.85–0.92 | none | V = 5: 496 training rows |
| P | 6,000 | 1 | 0.962 | 0.89 | not-recalibrated 1.34–1.63 vs > 1.20: 1.0 | 1,240 rows |
| **family false red** | | | **0.245** | **0.66–0.88** | | |

G1 is above 0.9999 on every arm. G2 is not binding (A31m bias/SD is 0.12 against a pass line of
0.216). UW passes with power 1.0; it is analytic. R0 is reported only.

The formula SD in `arm_sd` is about 15% above the measured ratio-influence SD: 0.81 against
0.69–0.70 on the probe draws, and the probe's fitted arms match the oracle's 0.70. That slack
absorbs a centre SE of about 0.004, but not 0.009 or 0.019.

## Answers

### Q1. Is the reference circular?

**Yes, for the reading's measurable clauses.**

`finite_sample_red(row, reference)` and the "wholly below the reference" clause of
`calibration_failure` both compare the run against the reference below
(`replicate_weight_tmle_pilot.py` `centres`):

> oracle ratio × mean(SE_fit)/mean(SE_oracle) / sqrt(Var psi_fit / Var psi_oracle)

The fit factor in that expression is the arm's own SE relative to the oracle's. In other words,
it is the arm's own calibration error relative to the law, which is the very quantity G0 exists
to measure.

Any SE defect that is present in both the pilot and the run moves the reference with it. The
following would all read as "expected":

- a wrong refit path, for example one that reuses the full-sample nuisances;
- a missing influence-curve term;
- wrong replicate weights;
- a misspecification-specific shortfall.

The oracle ratio itself also passes through the package's `replicate_variance`. So a constant
defect in that operator would move the oracle anchor too.

**What catches defects independently of the reading:**

- **Constants and centring.** Each type's constants and centring are pinned exactly by the package
  suite: `test_replicate_weights.py`
  t1–t4, with mutation tests for Fay with BRR constants, JKn without rscales, non-MSE centring and
  centre at zero. They are pinned in this study by
  `test_the_linearized_brr_fay_and_jkn_equal_the_stratified_variance`, a closed form at
  n_h = 2. A wrong rscale or centring therefore fails the fast suite before any study runs.
- **The study's two mutation controls.** They are fixed-threshold paired ratios (< 0.8, > 1.2),
  so they do not depend on the reference. But they catch only the named constant swap. For
  example, Fay with (1−ρ) instead of (1−ρ)² gives a mutation/Fay ratio of 0.354, which is still
  "below 0.8" and green. They also sit only on the (L) arms of A31 and B31. Neither control
  touches the (R) refit path, the bootstrap, or S3's n_h = 3 JKn.
- **The band.** A defect that moves the centre out of the band, or within about 0.014 of its
  edge, cannot be sized by the 40,000 cap. It is flagged `extend`, and the post-pilot design test
  fails, so the run cannot be declared.

**What the reading must compare against.** The reference must not contain the arm's own fit
factor:

- **Reference.** Use the layout and type's oracle ratio (`pilot-oracle.csv`), with its SE.
- **Allowance.** Declare now, before the pilot, a per-class allowance for the diagnosed
  finite-sample fit effect, with its diagnosis. The probe's fit factors are:
  - A15 (L): 0.984, and 0.979 for the bootstrap. The diagnosis is in-sample residual shrinkage;
    B15's cross-fit reads 1.015.
  - A-config (R): 0.99–1.01.
  - A31m (R) BRR: 0.990.
  - A31m (R) JKn: 0.966.
- **Finite-sample red.** A red is finite-sample only if its interval reaches
  [oracle × (1 − a), oracle].
- **Pilot check.** The pilot stops for diagnosis if a measured fit factor falls outside its class
  allowance.
- **Sizing.** The sizing may keep the per-arm plug-in centres, because power is not inference.

### Q2. Is the 0.25 false-red ceiling acceptable?

**Yes by the letter of the rules, and cheap to tighten.**

guide/studies.md "Calibration budgets across arms" asks for two things on small pilots:

- a family product of at least 0.95 at target. At c4 the family passes 0.965 already at 5,600,
  so every sized R meets it.
- a plug-in pass of at least 0.90 per arm. A cell pass of at least 0.90 implies each arm's.

No rule caps the family false red at the plug-in centres, so the 0.25 is stricter than the
letter. method-benchmarking.md says nothing on sizing. "Red cells" asks the declaration to state
the designed chance of a red row; 0.245 is that statement, but B1 shows it is not the true chance.

The cost of a lower ceiling:

| sizing | ceiling | work | budget with margin | change in work |
| --- | --- | --- | --- | --- |
| plug-in, as declared | 0.25 | 62.6 CPU-h | 78.2 | — |
| plug-in, as declared | 0.10 | 71.4 CPU-h | 89.2 | +8.8 |
| plug-in, as declared | 0.05 | 77.6 CPU-h | 97 | +15.0 |
| predictive, centre SE 0.003 | 0.25 | 68.1 CPU-h | — | — |
| predictive, centre SE 0.003 | 0.10 | 80.6 CPU-h | 101 | +12.5 |
| predictive, centre SE 0.004–0.005 | 0.10 | 91.5 CPU-h | — | — |

The 0.05 row is the guide's 0.95 applied at the centres. At 0.10 under the declared plug-in
sizing, the counts are A15 32,000, A31 8,800, A63 6,400, B31 6,800, A31m 34,000, S3 10,400,
U 8,400, P 7,600, with B15 and B63 unchanged.

At 91.5 CPU-h one runner would exceed 24 h. Recommend 0.10 together with B1's precision fix.

### Q3. Is the pilot's centre unbiased, and is its uncertainty propagated?

**It is unbiased to within about 1e-4, but its uncertainty is not propagated.**

- **Bias.** Exactly, E[SE]/sd(psi) = ratio_or × (E SE/E SE_or) / sqrt(Var psi/Var psi_or). The
  estimator is a product of paired ratio estimators. Its delta-method bias is O(1/n): about 2e-5
  from the square root of the variance ratio at a relative SE of 0.013. The bootstrap arm shares
  the Rao-Wu seed with its oracle: the fit is at `replicate_weight_tmle.py:758,803` and the oracle
  in `with_oracle`, both using `stream_seed(STUDY, stream, cell, replicate, "bootstrap")`.
  Withheld draws are dropped on both sides of the pairing; with zero withheld, that is
  negligible.
- **Uncertainty.** `centre_se` is written to `pilot-centres.csv` and read by nothing. `size_cells`,
  `cell_pass` and `arm_sd` take point centres only. The variance factor dominates the centre's SE:
  ±0.013 at A15 and ±0.026 at A31m on the round-1 paired probes. With the oracle's ±0.0035 added,
  the centre's SE at 400 draws is:
  - A15: about 0.0088;
  - A31m: about 0.019;
  - B cells: about 0.011.

  A centre read one SE too high leaves A15 (L) bootstrap at a G0 pass of 0.59 at the declared R.

### Q4. Is the budget right?

**Verified exactly.**

| item | value |
| --- | --- |
| `run_cpu_hours()` | 62.56 CPU-h |
| × 1.25 margin | 78.2, declared 79 |
| `pilot_cpu_hours()` | 4.165 CPU-h of work, 5.21 with margin, declared 5.3 |

The pilot's 4.165 CPU-h is made up of:

- fits: 400 × 29.69 s = 3.30 h;
- the oracle: 40,000 × 0.0767 s = 0.85 h;
- the oracle values of the pilot rows: 0.014 h.

The run's work by cell:

| cell | CPU-h |
| --- | --- |
| A31m | 13.8 |
| A15 | 8.7 |
| A63 | 8.1 |
| R0 | 6.7 |
| B63 | 6.05 |
| A31 | 5.0 |
| B31 and U | 3.7 each |
| P | 2.9 |
| S3 | 2.45 |
| B15 | 1.2 |
| primary | 0.17 |

The wall-clock is 15.6 h on 4 vCPU, plus 1 h. The design test's budget checks hold. All of this
rises with B1 and with Q2's ceiling.

## Fixes checked

| round 1 | status | notes |
| --- | --- | --- |
| B1 sizing at c4 | fixed as specified; superseded by this review's B1 | oracle MC, paired centres, per-cell R, cap 40,000, `extend` flag; the design test recomputes |
| S1 red reading | partly | reference changed but circular (S1 below); the df-floor clause misfires (B1 below); `refit_misspecified` added: fine |
| S2 post-pilot test | fixed | `_check_the_committed_pilot` recomputes withheld, centres, R, passes, false red, control power, levers, budget; trusts the oracle summary (N2) |
| S3 withheld | fixed | allowance 12 of 400; G1 ≥ 0.93 at that share; sound |
| N1 identities | fixed | `IDENTITY_ARMS`, `sized_arms`; test checks |
| N2 primary refusal | fixed | `draw_and_fit` refuses at 1,000; tested |
| N3 pilot not double-counted | fixed | `run_cpu_hours` / `pilot_cpu_hours` |
| N4 SD | fixed | `arm_sd` = max(formula, oracle influence/√R); the formula wins (0.81 vs 0.70) |

Deviations 16 to 24 are judged as follows:

- **16, 19, 20, 21, 22, 23 and 24:** fine.
- **17:** fine in form, but it must state the predictive false red (B1).
- **18:** see S1.

## Findings

### B1 (blocker): the sizing and the df-floor clause treat the pilot's centre as exact; changes the declaration

**Evidence.**

- `size_cells` and `cell_pass` read point centres (`replicate_weight_tmle.py`, `size_cells`).
  `centres` writes `centre_se`, and nothing reads it.
- At 400 pilot draws the centre's SE is 0.0088 at A15 and 0.019 at A31m (Q3). Integrated over that
  SE, the declared design gives these passes:
  - A15: 0.73–0.82 ((L) bootstrap 0.83 at the formula SD, 0.87 at the measured SD);
  - A31m: 0.46–0.69 ((R) JKn 0.72 at the measured SD);
  - family false red: 0.66–0.88, against the declared 0.245.
- At a centre SE of 0.019, A31m's predictive pass cannot reach 0.90 at any R. Its limit is
  Φ(0.022/0.019) ≈ 0.88.
- `calibration_failure`'s clause "wholly below its reference" fires on a correct df-15 arm when
  est + 2.576·sd < ĉ. Its chance is Φ(−2.576·sd/√(sd² + se_c²)):
  - about 0.13 for each A15 arm at se_c = 0.0088, which is 0.09 at the formula SD;
  - about 0.03 at se_c = 0.004.

  A15 has five counted df-15 arms, so the chance that the declared product move
  (`REPLICATE_DF_FLOOR` to 31) fires on a calibrated estimator is of order 0.2. That is round 1's
  S1 failure, reintroduced through the reference's noise.
- A false red cannot be repaired afterwards. Rerunning at a larger R after a verdict is "buying
  replications" (guide "Red cells"), so a mis-sized A15 or A31m loses the df-15 and A31m (R)
  claims for this declaration.

**Smallest fix.**

1. **Make the centre precise where it binds.** In A cells, (R) and (L) share the point estimate.
   So take each A cell's variance factor from its cheap shared-point (L) draws: A15 at 0.35 s per
   draw to about 4,000 draws, and A31m at 0.04 s to about 20,000 to 40,000 draws. Take each arm's
   SE factor from its own paired draws; extend A31m's (R) part to about 1,200 draws. Raise the
   oracle Monte Carlo on L15 and L31 to 160,000 draws. Together this is about 1.5 to 2 CPU-h. It
   brings se_c to about 0.004 on A15 and about 0.004 to 0.005 on A31m.
2. **Size on the predictive pass.** Use
   Φ((1.07 − h − ĉ)/τ) − Φ((0.93 + h − ĉ)/τ), with τ = √(sd² + se_c²). Require at least 0.90 per
   cell. Report the predictive family false red.
3. **Fix the df-floor clause.** Drop "wholly below the reference" from the clause, or replace it
   with "wholly below the reference's lower 99% bound (ĉ − 2.576·se_c)", or with S1's independent
   reference. Restrict it explicitly to red rows.
4. **Size and budget.** The work becomes about 68 to 75 CPU-h at ceiling 0.25 and about 81 to 92
   CPU-h at 0.10. Re-check the one-runner limit of 24 h against the 90 CPU-h threshold.
5. **Design test.** It recomputes the predictive pass from the committed files.

### S1 (should-fix): the red reading's reference contains the arm's own calibration error; changes the declaration

See Q1 for the evidence: `RED_READING["g0"]` and `finite_sample_red` use the plug-in centre, and
deviation 18 rejects the per-layout oracle for the reason that it would flag the A15 (L) 1.6%
shortfall. That shortfall is exactly what a declared diagnosed allowance is for (guide
"Calibration budgets": "diagnose a confirmed departure before the declaration").

**Fix.**

- The reference is the oracle ratio for the layout and type.
- Declare a fit allowance per arm class now, from the probes and their diagnosis:
  - A-config (L) and (R): a = 0.025;
  - A31m (R): a = 0.04, with the misspecification diagnosis named, or no allowance.
- A red is a finite-sample red only if its interval meets [oracle·(1 − a), oracle]. Any other
  red follows the guide and is a defect suspect.
- The pilot refuses to declare (stop and diagnose) when a measured factor
  se_factor/√var_factor lies outside 1 ± a.

### S2 (should-fix): `extend` has no exit and no diagnosis step; changes the declaration

**Evidence.** A cell that cannot reach 0.90 by the 40,000 cap is flagged `extend`, and the only
declared response is "extend its arms' pilot draws before declaring". A centre that is confirmed
near the edge, for example a true 0.944, stays unsizable however long the pilot runs. guide/studies.md
asks for a diagnosis of a confirmed departure. Nor does the declaration say how an extension's rows
join `pilot-rows.csv.gz`: re-running `--draws N --cells X` refits draws 0 to 399 again.

**Fix.** Declare the route:

1. Extend until se_c ≤ 0.004.
2. If the cell is still unsizable, diagnose it as a defect suspect before the declaration.
3. If no defect is found, declare that arm's G0 row as reporting-only with its designed pass, or
   raise its cap with its budget stated.

Give the pilot per-cell draw counts, with a `start` draw so an extension does not refit draws it
already has, so that the design test reads one rows file.

### S3 (should-fix, optional): lower `FAMILY_FALSE_RED_CEILING` to 0.10; changes the declaration

**Evidence.** See Q2. 0.25 is legal, but a one-in-four designed chance of losing a cell's
evidence is high, and lowering it costs +8.8 CPU-h at plug-in or about +12.5 after B1.

**Fix.** Set the ceiling to 0.10 and update `BUDGET_CPU_HOURS`. If the work then exceeds 90
CPU-h, add `--shard`.

### N1 (nit): the summary still publishes c4 as the expected ratio

`replicate_weight_tmle_properties.py:253` writes `expected_se_ratio = c4(nu)`. That is no longer
the reading's reference. A reader of a red row would compare against the wrong value. Write the
declared reference there (after S1, the oracle ratio and its allowance), or rename the column.

### N2 (nit): the post-pilot test trusts `pilot-oracle.csv`

`_check_the_committed_pilot` recomputes the centres from the committed oracle summary. It checks
only the summary's `draws` column. Commit the oracle per-draw file (roughly 240,000 rows, as
parquet), or have the test recompute one 2,000-draw chunk and compare it bitwise against a
committed chunk summary.

### N3 (nit): the mutation controls are narrow witnesses

Their one-sided thresholds pass most wrong constants other than the named swap (Q1). They are
already declared as arithmetic witnesses (`CONFIGURATION["identities"]`). Say on the evidence page
that the type-constant evidence is the package's t1 to t4 tests and the closed-form design test,
not these rows.

## Resolution (2026-11-30)

Commit e24432a2b on `claude/project-thread-xe2yph`. All 7 findings are fixed, as the
parent decided on their merits; none is rejected. The band [0.93, 1.07] and every gate are
unchanged.

| id | outcome | reason |
| --- | --- | --- |
| B1 | fixed in e24432a2b | see below |
| S1 | fixed in e24432a2b | see below |
| S2 | fixed in e24432a2b | see below |
| S3 | fixed in e24432a2b | see below |
| N1 | fixed in e24432a2b | see below |
| N2 | fixed in e24432a2b | see below |
| N3 | fixed in e24432a2b | see below |

**B1.**

- **The predictive pass.** `g0_pass_at(centre, sd, centre_se)` is the review's predictive
  pass: Φ((1.07 − h − ĉ)/τ) − Φ((0.93 + h − ĉ)/τ), with τ = √(sd² + se_c²). `cell_pass`,
  `family_false_red` and `size_cells` read the centre SEs, and the design test checks the
  formula.
- **The extended pilot.** `PILOT_PLAN` fits:
  - A15, A31 and A63 `linearized` to 4,000 shared-point draws;
  - A31m `linearized` to 40,000 draws, and its three (R) parts to 2,000;
  - B15 to B63, S3, U and P to 1,600.

  The oracle runs 160,000 draws on every layout. `centres` takes an A cell's variance factor
  from its shared-point draws. It checks that (R) and (L) share the point, and the design test
  confirms this on fitted A15 and A31m draws.
- **The planned centre SEs.** These are the review's Q3 figures scaled to the plan: 0.004 on the
  A cells and A31m, and 0.006 on the B, S3, U and P cells.
- **Cells the cap cannot size.** `unsized_cells` names them, and the pilot gives each a status:
  - `extend` when a centre SE is above 0.004 and a part is below its cap;
  - `diagnose` otherwise, which stops the declaration.

  The design test fails unless every cell is `sized`.
- **The df-floor clause.** It now reads red rows only. It reads the reference's lower 99% bound,
  oracle(1 − a) − 2.576·se_oracle, in place of "wholly below the reference".

**S1.**

- **The reference.** It is now the layout and type's oracle ratio with a per-class fit allowance
  `FIT_ALLOWANCES`, declared now:

  | class | arms | allowance |
  | --- | --- | --- |
  | `in_sample` | A cells, (L) and (R) | 0.025 |
  | `misspecified_refit` | A31m (R) | 0.04 |
  | `cross_fit` | B cells, S3, U and P | 0.025 |

  The source is the round-1 and round-2 paired probes; the diagnoses are in the code comment.
- **The finite-sample reading.** A red is finite-sample when its interval meets
  [oracle(1 − a), oracle(1 + a)].
- **The pilot stop.** The pilot stops (`diagnose`) when an arm's fit factor has a 99% interval
  wholly outside 1 ± a. I used the interval rather than the point: at 1,600 draws a B cell's fit
  factor has an SD of about 0.006, so a point rule would stop on noise.
- **Two new mutation controls.** Both are fixed-threshold paired ratios, independent of the
  reading:
  - `fay_with_one_minus_rho` on A31 and B31: "other" constants with 1/(R(1 − ρ)). It reads
    √(1 − ρ) = 0.707 of a correct Fay and must sit below 0.8. A package Fay that used (1 − ρ)
    would read 1.0, and red.
  - `linearized_under_misspecification`, promoted from a diagnostic to the A31m refit-path
    control. It is (L)/(R) BRR above 1.2, against the probe's 1.356 ± 0.019. A refit that froze
    the full-sample nuisances would read about 1, and red.

  Both have plan-time power above 0.999; the Fay control is deterministic. The design test
  checks the 0.707 constant, and the clause binding is now 11 of 11.

**S2.** `PILOT_ROUTE` declares the statuses, the extension, the diagnosis and the merge rule:

- **Extension.** `--extend DIR --cells C` refits from each part's fitted count on the same
  stream, doubling it. It never goes past 4× the planned draws (`EXTENSION_FACTOR_CAP`).
  `fitted_counts` refuses rows whose draws are not 0 to n − 1.
- **Diagnosis.** A `diagnose` cell is a defect suspect. If the diagnosis finds no defect, the
  declaration states that arm's G0 row as reporting-only with its designed pass, or raises its
  cap with the budget stated.
- **Merge rule.** Every extension merges before `SIZED_REPLICATES` is set. The sizing is fixed
  before the primary starts, and no pilot row is read after a declared row is.
- **Smoke.** The extension was smoked: A31m went from 400 and 20 draws to 800 and 40.

**S3.** `FAMILY_FALSE_RED_CEILING` is now 0.10, read predictively. The family step now picks the
cell whose 400-draw step buys the most log pass per CPU second, not the weakest cell.

At the planned centres and SEs the sizing is:

| cell | R |
| --- | --- |
| A15 | 40,000 |
| A31 | 10,800 |
| A63 | 7,200 |
| B15 | 8,400 |
| B31 | 9,200 |
| B63 | 7,200 |
| A31m | 40,000 |
| S3 | 17,200 |
| U | 12,000 |
| P | 10,400 |

The family false-red chance is 0.0997, and every cell passes at least 0.90.

The work is 88.3 CPU-h, so the budget is 111 CPU-h. The pilot is 13.8 CPU-h of work, with a
budget of 17.4 CPU-h.

**Shard.** The work is under the 90 CPU-h threshold, so no shard is added. One runner is about
23 h on 4 vCPU, which is tight against the 24 h limit. The post-pilot design test asserts the
pilot-sized work is at most `ONE_RUNNER_WORK_CEILING` = 90. If the pilot pushes the work past it,
`--shard` must be added before the brief.

**The nits.**

- **N1.** The summary column `expected_se_ratio = c4` is replaced by `reference_se_ratio` (the
  committed oracle ratio) and `reference_allowance`.
- **N2.** The pilot commits `pilot-oracle-moments.csv`: raw moments per 2,000-draw chunk.
  `summary_from_moments` rebuilds `pilot-oracle.csv` from them; it matches the direct summary to
  1e-9. The post-pilot test recomputes chunk 0 of L15 from its seeds and checks it against the
  committed moments.
- **N3.** The module docstring and `CONFIGURATION["identities"]["constant_evidence"]` state that
  the constant evidence is the package's t1 to t4 tests and the closed-form design test, not the
  mutation rows. The evidence page says the same at registration.
