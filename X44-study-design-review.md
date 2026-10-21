# X44 pre-queue study design review: `structural-nested-mean`

Reviewer: study-design review subagent (Opus). Branch `claude/project-thread-g6jdeq` at
`37f560b4` (main merged). Inputs: `tests/studies/canonical_structural_nested_mean.py`,
`tests/studies/structural_nested_mean_properties.py`, `tests/studies/structural_nested_mean_laws.py`,
`tests/discrete_law_structural.py`, `tests/unit/test_structural_nested_mean_design.py`,
`tests/canonical/structural_nested_mean_study/`, `src/cleverly/longitudinal/structural.py`
(`check_model`, `_fit_nuisances`), `X44-plan.md` rev 2 section 5.8, `X44-impl-review.md`,
`AGENT-BRIEF.md`, and the implementer's pilot logs in the scratchpad `x44study/out/`.

Probes (1 core, under 3 GB, each under 10 minutes) are in
`/tmp/claude-0/-home-claude/6a747fe2-a909-5bce-a186-e00e0b1570a3/scratchpad/x44dr/`:

| probe | what it does | log |
| --- | --- | --- |
| `nuis_exact.py` | captures every nuisance regression of a population-weighted fit at the declared order and compares each prediction with the weighted cell mean of its target | `nuis_exact.log` |
| `passprob.py` | the 61 calibration cells at R = 3,600: perfect calibration, pilot point values, per-cell predictive, arm-pooled predictive (tau at its 80% upper bound) | `passprob_3600.log` |
| `ideal.py` | the predictive family if every arm had a 3,000-draw pilot reading exactly 1 | stdout, quoted below |
| `s2_oracle.py` | S2: the declared fit against an independent oracle-nuisance g-estimator on the same draws (seeds 9,100,000+) | `s2_2000.json`, `s2_500.json`, `s2_2000_k3.json` |
| `sp_probe.py` | SP model check: failure source, rejection, LTMLE and SNMM contrast coverage at n = 500 (2 and 10 folds) and n = 2,000 (2 folds), seeds 5,300,000+ | `sp1.log`, `sp2.log`, `sp3.log` |

Counts: **1 BLOCKER, 4 MAJOR, 7 MINOR.**

Verdict: **fix first.** The data-generating laws are correct, every nuisance is exact at its
declared order, and the S2 SE deficit is pilot noise, not an SE defect. But the sparse-cell size
cell is pre-declared red on an explanation that a probe contradicts: the model check over-rejects
on the sparse law at n = 2,000 with no fitting failures, and at 10 folds. The calibration family's
0.953 holds only under perfect calibration; under the arm-pooled predictive rule it is near zero
at R = 3,600. The negative controls are read inverted, so a blind control would publish green.

## Answers to the implementer's five points

| point | judgement |
| --- | --- |
| 1. LU, VB as property cells | the home is right: `schema.validate_replicates` refuses a primary cell with coverage below `PLAUSIBLE_COVERAGE` (VB's biases reach 21 SD). The reading is wrong: MAJOR-2 |
| 2. GLM orders | every nuisance is exact at the declared order (probe, all 12 setups, worst gap 1.6e-14). The design test does not show it, because it checks only the final truths, which double robustness can mask (MINOR-1). The n = 500 rung is meaningful for S2, H and C; K's rung fails its failure bound with chance about 0.47 (MAJOR-3) |
| 3. sp_f2 | the 19% `DataError` is an explicit GLM refusal with an actionable message, so it is not by itself a CLAUDE.md defect. The excess rejection is not explained by it: BLOCKER-1 |
| 4. S2 SE ratios | not an SE defect. On 2,400 fresh draws the declared S2 ratios are 1.002, 0.989 and 1.001, and the declared SE equals the oracle SE to 0.05%. Pass probability under the arm-pooled rule: S2 arm 0.44, family near 0 (MAJOR-1) |
| 5. 0.953, 0.981, power, budget | 0.953 is the perfect-calibration product and omits the bias leg. The size-cell rule (600 replicates, 0.981 at the nominal rate) is correct arithmetic, but a correct-positivity size cell cannot see BLOCKER-1. LU power is near 1 (pilot 400/400). 5.91 CPU-h is consistent with the pilot timings; the remediations below raise it to about 13 CPU-h |

## BLOCKER

### BLOCKER-1. The sparse-cell size cell is declared red on a contradicted explanation; the model check over-rejects under weak positivity

The module docstring declares `warning_rate/sp_f2__model_check` red because "both are finite-sample
limits of the unpenalized GLM nuisances and not defects of the statistic". No diagnosis supports
that. The AGENT-BRIEF rule: a red row is finite-sample only when the diagnosis finds no defect,
and it is declared before the run after that diagnosis.

`sp_probe.py`, law SP, `CHECK_INTERACTIONS = 2`, the shipped `check_model` (5 splits):

| n | folds | draws | failures (structural / check) | tested | rejected | LTMLE coverage r11 / r10 / r01 | SNMM coverage r11 / r10 / r01 | first-contrast SD of difference / mean SE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 500 | 2 | 300 | 18 / 43 | 239 | 29 (12.1%) | 0.94 / 0.89 / 0.89 | 0.93 / 0.90 / 0.92 | 0.0344 / 0.0415 |
| 500 | 10 | 150 | 2 / 2 | 146 | 32 (21.9%) | 0.96 / 0.85 / 0.88 | 0.95 / 0.88 / 0.95 | 0.0259 / 0.0321 |
| 2,000 | 2 | 150 | 0 / 0 | 150 | 15 (10.0%) | 0.95 / 0.91 / 0.92 | 0.97 / 0.93 / 0.96 | 0.0126 / 0.0132 |

Readings:

- At n = 2,000 no fit fails, and the check still rejects 10% (exact 99% interval about 4.6% to
  18.7%; one-sided binomial p against 5% about 0.005). The unpenalized-GLM explanation cannot
  account for it.
- At 10 folds and n = 500 the rate is 22%, worse than at 2 folds. The 2-fold explanation
  (impl-review MAJOR-1) does not account for it either.
- The difference SE of the first contrast is adequate or conservative in every row. The excess
  comes from the joint statistic: the low-probability contrasts r10 and r01, where LTMLE
  under-covers (0.85 to 0.92), and/or the chi-squared reference for a covariance that
  `_split_covariance` estimates partly from 5 splits.
- S2 and H size cells (n = 1,000, good positivity) read 4.5% and 2.5% in the pilot, so the only
  cell that can see this behaviour is the one declared red in advance. Declared red, it hides a
  defect suspect.

The 19% `DataError` alone is not the defect. The GLM refuses explicitly ("the information matrix is
singular ... separation"), and the structural estimator propagates it. The check multiplies the
risk, because it refits both estimators on 4 further splits (43 of the 61 failures at n = 500 came
from those refits). The cell still cannot measure size on a 20%-selected subset, so as designed it
has nothing well-defined to measure.

Remediation, before declaration:

1. Diagnose. On SP at n = 2,000 and 8,000, 2 and 10 folds, R of at least 600 each, record the
   per-contrast Wald rejection, the joint rejection, LTMLE coverage of each contrast and the share
   of the check covariance that comes from the between-split term. Repeat with `n_splits = 10` and
   20 to see whether the joint reference law is the cause. Check LTMLE's cumulative-weight
   truncation share on the rejecting draws.
2. If the excess persists as n grows, or depends on `n_splits`, it is a defect of the check: fix
   the reference law (for example a Hotelling/F reference with the split degrees of freedom), or
   make `check_model` refuse explicitly with a positivity reason when the LTMLE fit reports
   cumulative probabilities below a declared floor (CLAUDE.md: refuse explicitly). Then re-pilot.
3. If it vanishes with n, it is finite-sample. Declare it as such with that evidence, and add
   positive size cells on SP at n = 2,000 (2 and 10 folds) whose failure rate is below the bound,
   so the sparse regime has a gated cell.
4. Size the SP cells at an n where the declared learner fits in at least 99% of draws. Do not
   keep a cell whose statistic is read on a 20%-selected subset.

## MAJOR

### MAJOR-1. The calibration pass probability is computed under perfect calibration; the predictive family is near zero at R = 3,600

`family_pass_probability` multiplies 61 per-cell probabilities at a true SE ratio of exactly 1,
with no bias leg. The study gates every positive cell on the bias leg too
(`bias_equivalent`, 99% interval inside 0.25 SD). The brief's arm-pooled predictive rule
(`true ratio ~ N(pilot mean, s^2/k_eff + tau^2)`, tau at its 80% upper bound) gives
(`passprob_3600.log`; the 2 duplicate cells counted once, MINOR-2):

| arm | distinct cells | pilot draws | pooled mean | Q (p) | tau 80% UB | arm P (k_eff = k) | arm P (k_eff = 1) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S2 | 5 | 3,000 | 0.978 | 3.47 (0.48) | 0.013 | 0.444 | 0.443 |
| S3 | 6 | 600 | 1.005 | 0.79 (0.98) | 0 | 0.887 | 0.578 |
| K | 8 | 600 | 1.026 | 1.86 (0.97) | 0 | 0.382 | 0.395 |
| C | 6 | 600 | 0.994 | 0.68 (0.98) | 0 | 0.898 | 0.587 |
| H | 9 | 3,000 | 0.997 | 3.22 (0.92) | 0 | 0.983 | 0.863 |
| P | 5 | 3,000 | 0.992 | 3.73 (0.44) | 0.014 | 0.754 | 0.653 |
| M | 4 | 2,997 | 0.985 | 8.28 (0.04) | 0.035 | 0.215 | 0.201 |
| L | 4 | 3,000 | 0.998 | 3.95 (0.27) | 0.022 | 0.586 | 0.513 |
| N | 4 | 600 | 1.034 | 3.17 (0.37) | 0.043 | 0.058 | 0.059 |
| S2W | 4 | 600 | 0.992 | 3.27 (0.35) | 0.043 | 0.127 | 0.098 |
| S2C | 4 | 600 | 0.977 | 1.25 (0.74) | 0.014 | 0.466 | 0.399 |
| family | 59 | | | | | 0.000 | 0.000 |

Per-cell predictive (tau = 0) also gives a family of 0.000. The pilot-point family is 0.000; the
worst cells are `n_blip_a2_l1` (ratio 1.059, P 0.05), `n_ate_r11`, `s2c_ate_r11`,
`k_blip_a1_l2` (P 0.22 to 0.23).

Most of the shortfall is pilot resolution, not evidence of miscalibration:

- **S2 is not an SE defect** (point 4). `s2_oracle.py` fits the declared estimator and an
  independent oracle g-estimator (true conditional means from the finite table, the same
  `G^-1 s` curve written from scratch) on the same draws:

  | n | order | draws | estimand | declared ratio | oracle ratio | declared SE / oracle SE | declared SD / oracle SD | Var(diff) / Var(oracle) |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | 2,000 | 2 | 2,400 | blip A1 | 1.002 | 1.005 | 1.0003 | 1.0033 | 0.0034 |
  | 2,000 | 2 | 2,400 | blip A2 | 0.989 | 0.993 | 1.0000 | 1.0041 | 0.0084 |
  | 2,000 | 2 | 2,400 | `ey_reference` | 1.001 | 1.002 | 1.0001 | 1.0011 | 0.0025 |
  | 500 | 2 | 2,400 | blip A2 | 1.015 | 1.029 | 0.9998 | 1.0138 | 0.0399 |
  | 2,000 | 3 | 1,200 | blip A2 | 1.018 | 1.024 | 1.0001 | 1.0058 | 0.0127 |

  The reported SE matches the oracle curve, so no variance term is missing, and `n/(n-1)` is
  immaterial. Estimating the product and own-node nuisances adds 0.3% to 0.8% variance at
  n = 2,000 and up to 4% at n = 500, which the curve does not carry. That is the expected
  O(p/n) finite-sample term, and it vanishes with n. The pilot's 0.965 is a 2.8-sigma pilot
  reading; the oracle on independent draws reads 0.993 for the same estimand.
- With every arm piloted at 3,000 draws and true ratios exactly 1 (`ideal.py`), the predictive
  family is 0.866 (k_eff = k) or 0.341 (k_eff = 1) at R = 3,600; 0.999 / 0.861 at 6,000;
  1.000 / 0.954 at 8,000. So R = 3,600 is too small under the brief's rule even for an ideally
  calibrated estimator.

Remediation (no weakening, no margin or law change):

1. Extend the 600-draw pilots (S3, K, C, N, S2W, S2C) to at least 3,000 draws on disjoint seeds
   (about 1.4 CPU-h). Pool the implementer's unused pilots (`p2_S2W` 1,500 draws reading
   0.988 to 1.016; `p2_L` 400) and this review's S2 draws where the configuration matches.
2. Compute the arm-pooled predictive family in the design test, with the shared-e term and the
   bias leg (pilot bias as `N(b, 1/k)`), and pin it. Size R as the smallest multiple of 400
   reaching 0.95 family and 0.90 per cell. Expect about 8,000 (about +3.9 CPU-h).
3. Where no R is feasible (a pooled arm mean off 1 by about 0.02 or more, as N and K read now),
   diagnose that arm before declaration and declare its reading. Never buy the pass with R.
4. Keep the perfect-calibration assertion as the AGENT-BRIEF floor; it is necessary, not
   sufficient.

### MAJOR-2. The negative controls are read inverted, so a blind control would publish green

The family `blip_feature_control` sets `passed` when the positive calibration rule holds
(`_own_verdicts`), and lists every cell in `EXPECTED_RED` with an owner (`X44-negative-control`).
Every other control in the instrument reads the opposite way: `calibration_verdicts` passes
`shrunken_se_control` and `noise_control` when they leave the band, and this study's own
`unclustered_se` gated cells pass when they leave the band below.

Consequences:

- A working control publishes a red row with an owner ticket. The red set of a correct run is
  then 7 rows, and the method page reads as having unfixed reds.
- The failure mode the control exists to catch (the instrument cannot see a misspecified blip)
  publishes green. `EXPECTED_RED` is a module constant that no evidence code consumes, so nothing
  flags a declared-red row that came out green.

The theory of the controls is sound: the design test computes each limit by the g-formula, the
gaps are nonzero (LU up to 4.8 SD, VB up to 21 SD), `ate_regimen[r11 vs r00]` of LU is correctly
left out (0.4 SD), and each cell's coverage-leg failure chance is at least 0.95 at R = 2,000.

Remediation: give the family a detection rule. A cell passes when its 99% coverage interval lies
below 0.92, or its 99% standardized-bias interval lies outside 0.25 SD on the side of the computed
gap. Pin the detection probability in the design test (it is already computed). Remove the
controls from `EXPECTED_RED` and from the owner list. VB could instead be a necessity pair against
P on shared draws; LU has no positive twin with contrasts, so it keeps the direct rule.

### MAJOR-3. The K ladder rung at n = 500 fails its failure bound with chance about 0.47

`PILOT_LADDER[("K", 500)]` records 6 failures in 600 draws, exactly the 1% bound; the design test
passes at equality. At 1,000 replicates the accounting allows 10. P(X <= 10) is 0.58 at a true
rate of 1% and 0.53 under the Beta(6.5, 594.5) predictive. The rung, and with it K's
`root_n_rate` rows, is red with chance about 0.47 for a fitting reason, not an estimator reason.

Remediation: diagnose which K regression separates at 450 training rows (the three-level product
indicators of A2 given H_1 are the likely candidates). Then either (a) move K's ladder to
1,000 / 4,000 / 16,000 (the factor-4 spacing is kept; cost about +0.6 CPU-h), or (b) keep 500
and pin a failure probability below 0.1% per draw from a pilot of at least 3,000. Do not drop the
rung or raise the bound.

### MAJOR-4. The adaptive-learner cell N has one sample size, so it cannot show the rate condition it is there for

Plan 5.8 says N backs the default status's claim (supplement Thm 8 with cross-fitted adaptive
learners, nuisances o_p(n^-1/4)). The pilot shows bias of -0.141 and +0.130 SD at n = 2,000
(600 draws), and +0.184 SD in the earlier 200-draw pilot (`p2_N`). A remainder that is not
o_p(n^-1/2) grows in SD units by about sqrt(n). One cell at n = 2,000 with a 0.25 SD bias
tolerance cannot tell a vanishing remainder from a 0.13 SD remainder that reaches 0.26 SD at
8,000. Its SE ratios (0.99 to 1.06) also give it the lowest predictive pass probability (0.06).

Remediation: add N to the ladder (500, 2,000, 8,000, five folds, a contrast and a blip, 1,000
replicates; about 1.2 CPU-h). Gate the bias trend: the 99% standardized-bias interval at 8,000
inside 0.25 SD. Extend N's calibration pilot to 3,000 (MAJOR-1).

## MINOR

1. **The order test is blind to a misspecified nuisance.** `test_the_declared_order_is_the_lowest_exact_order`
   checks only the final truths, and a correct treatment side makes psi exact with a wrong `q`.
   `nuis_exact.py` shows that every regression is exact at the declared orders (S2 5 regressions,
   S3 9, K 8, C 5, H 6, P 6, M 5, L 6, S2W 5, S2C 5, LU 5, VB 5; worst gap 1.6e-14), so the
   numbers hold. Remediation: assert each captured regression against its cell mean, as the
   probe does.
2. **Two calibration labels duplicate others.** With `phi = 1`, `s2_ate_r10` is the same number as
   `s2_blip_a1_l1`, and `p_ate_r01` is `p_blip_a2_l1` (identical pilot rows). They measure nothing
   new and enter the family product twice. Replace them with distinct estimands (for example
   `ate_regimen[r01 vs r00]` on S2, `ate_regimen[r10 vs r00]` on P).
3. **Negative controls run at order 3** (`DEFAULT_INTERACTIONS`), while their positive twins L and
   P run at order 2, and `PILOT_CONTROLS` pins no failure count. Use order 2 (exact, probe) and pin
   the failures.
4. **No size cell at the power cell's n.** Size is measured at n = 1,000 (S2, H); power at
   n = 2,000 (LU). Add S2 and H size cells at n = 2,000 (2 and 10 folds), so a high LU rate is
   read against a measured size at the same n and folds.
5. **The size rule cannot see an over-conservative check.** `s2_f10` reads 0.5% in the pilot.
   Report the rejection rate beside the verdict, and state in the page that the check is
   conservative at 10 folds on these laws.
6. **No positivity-stress calibration cell.** On SP the SNMM contrast r10 covers 0.88 to 0.90 at
   n = 500 (`sp_probe.py`). Every calibration law has moderate probabilities. Add an SP
   calibration cell at n = 2,000, reporting, so the docs can state the regime.
7. **Pilot data left out.** `p2_S2W_2000_f10.log` (1,500 draws, ratios 0.988 to 1.016) and
   `p2_L_2000_f10.log` (400) are not in `PILOT`; S2W's 600-draw reading of 0.958 drives its low
   predictive probability. Pool every pilot of the declared configuration.

## Items checked with no finding

- **Laws.** Each positive setup satisfies its structural model by the independent g-formula
  (`structural_blip_errors` < 1e-8); truths come from enumeration, not the estimator. S2W's
  target is the reweighted law; S2C keeps the marginal law (shared W ~ Bern(0.4), mean-zero
  cluster intercept), so no truth moves. The noise term (three-point, sd 0.53) keeps the last
  score nonzero.
- **Derived controls.** The shrunken-SE (x0.70) and noise controls leave the band with certainty.
- **Unclustered-SE gate.** Level estimands read 0.50 and 0.58; they leave the band below with
  certainty at 3,600. The blip and contrast correctly report.
- **Power.** The exact-law noncentral chi-squared power on LU at n = 2,000 is above 0.95 and the
  pilot rejects 400 of 400 at both fold counts. The exact difference covariance matches the
  pilot spread within 15%.
- **Seeds.** The study's seed and resampling seed are its own; property streams are distinct.
- **Status guard.** `require_status` stops the run on any status other than `influence_curve`.

## Budget after remediation (estimate)

| item | CPU-h |
| --- | --- |
| declared design | 5.91 |
| pilots to 3,000 draws (6 arms) | +1.4 |
| calibration R 3,600 -> about 8,000 | +3.9 |
| N ladder | +1.2 |
| SP diagnosis and positive SP cells | +1.0 |
| size cells at n = 2,000 | +0.3 |
| total | about 13.7 |

All of it fits the cloud VM in parts. None of the remediations trades evidence for cost.

## Verification (round 2)

Reviewer: verification subagent (Opus). Branch `claude/project-thread-g6jdeq` at `27ac4017`
(remediation `fa8e4e9e`, `362f2736`, `c9480282`, `534ce76f`; RM42b `19c928e4`; main merged).
The design test passes (66 tests). A two-replicate smoke of nine fit sets after the RM42b merge
writes 196 rows with no failure and no `StatusMismatch`. Probes are in the scratchpad
`x44v2/`: `sizing.py`/`sizing.log` (arm-pooled and per-cell chances), `nbig.py`/`nbig_512k.log`
(declared `N` booster at n = 512,000, 24 draws), `nrich.py`/`nrich_128k.log` (a larger fixed
booster at n = 128,000, 24 draws), `sp_mixed.py`/`sp_mixed.log` (`SP` at n = 2,000 with outcome
order 3 and treatment order 2, 200 draws).

Verdict: **fix first.** The original BLOCKER and three of the MAJOR findings are resolved. The
adaptive arm `N` is still not ready. Its declared learner leaves a remainder that does not
vanish. The remediation excluded `N` from the sizing rule and did not diagnose it.

### Round-1 findings

| finding | state | evidence |
| --- | --- | --- |
| BLOCKER-1 SP size | resolved | The diagnosis found the cause: a covariance with 5 to 20 effective df. `check_model` now reads `F(k, nu - k + 1)` with Satterthwaite `nu`, the minimum over the diagonal. The rule is conservative and is unit-tested, with a mutation witness (`test_a_broken_satterthwaite_df_fails_the_written_out_formula`). Pilot size on SP: 17/600 (2 folds), 36/600 (10 folds; 1,200 replicates by the predictive size rule). The commit reports 5.5% at n = 8,000. S2 and H at n = 2,000: 1.8% to 3.3%. LU power is unchanged at 800/800. The n = 500 rung is dropped, and every SP pilot fit succeeds. The low power (median df 8) is stated and is not a red row. |
| MAJOR-1 sizing | partly resolved | Each arm now has a pilot of at least 3,000 pooled draws. The arm-pooled rule with the bias leg is in the test. Every arm except `N` has a chance of at least 0.96 at 17,600. `N` is excluded on a model artifact (NEW-2). |
| MAJOR-2 controls | resolved | The family uses a detection rule (bias interval beyond 0.25 SD on the gap side), at order 2 with pinned failures. `EXPECTED_RED` is empty. Every detection chance is close to 1. |
| MAJOR-3 K rung | resolved | The diagnosis found separation in the three-level product cells. The ladder is now 1,000/4,000/16,000. The pilot at 1,000 has 0 failures in 3,000 draws, and the failure-rule test covers every fit set. |
| MAJOR-4 N ladder | resolved as written; superseded by NEW-1 | The ladder is 500/2,000/8,000 with a contrast and a blip, and bias is gated at each rung. The ladder still cannot see the remainder that NEW-1 measures. |
| MINOR-1 to 7 | resolved | The test checks each nuisance against its cell mean, with an SP outcome exception (see NEW-3). The duplicate labels are replaced. Controls run at order 2. Size cells now run at n = 2,000. Conservativeness is stated. `positivity_sp` reports. The pilots are pooled. |

### New findings

**NEW-1 (BLOCKER). The declared `N` booster has a non-vanishing remainder.** The booster has
a fixed capacity (`max_depth=2`, `max_iter=50`), so its nuisances do not reach the rate that
Thm 8 needs, and the `N` cells back the adaptive-learner claim. This table gives the declared
fit at n = 512,000 (24 draws, seeds 9,700,000 and up):

| estimand | bias / SE | absolute bias | absolute bias in the n = 2,000 pilot |
| --- | --- | --- | --- |
| `blip[A2]` | **+1.81 ± 0.26** | 0.0032 | 0.0027 (+0.0997 SD, 9.5 sigma) |
| `ate_regimen[r11]` | **+1.03 ± 0.24** | 0.0026 | 0.0010 |
| `blip[A1]` | −0.29 ± 0.21 | −0.0006 | −0.0017 |

The absolute bias stays near 0.003, so the bias in SD units grows like √n. The pilot shows the
same symptoms: `n_blip_a2_l1` has an SE ratio of 1.048 (6.1 sigma) and `n_ate_r11` 1.040
(5.2 sigma). The ladder rungs are `ate_r11` and `blip_a1`, not `blip_a2`, the worst estimand.
At n ≤ 8,000 with a 0.25 SD margin, the ladder cannot tell this bias from a vanishing one, so the
`N` cells would publish green. A larger fixed booster (depth 3, 400 trees, n = 128,000) moves the
bias rather than removing it. `blip_a2` reads −0.14 ± 0.18 and `blip_a1` reads +0.41 ± 0.15
(2.7 sigma). Fix:

- Give `N` a learner whose capacity grows with n: early stopping on a validation split with a
  large `max_iter`, or a cross-validated library.
- Show at n = 128,000 to 512,000 (at least 24 draws) that the bias / SE of all four `N`
  estimands is consistent with 0.
- Add `blip[A2]` to the `N` ladder.
- If no such learner is declared, scope the `N` rows to "fixed booster, n ≤ 8,000". Record the
  512,000 result on the page. No support row may license an adaptive learner from `N`.

**NEW-2 (MAJOR). `N` is excluded from sizing on a model artifact, and its declared red reading
cannot apply.** The arm-pooled model draws each cell's true ratio from the arm mean ± tau
(tau = 0.029). It ignores each cell's own 9,000-draw pilot, which resolves the cell to ±0.0075.
The 0.67 limit comes from that model. The per-cell predictive gives `N` 0.80 at 21,200, 0.92
at 40,000, and a limit near 1. A red `N` cell would have an SE-ratio interval above 1.07.
AGENT-BRIEF requires a finite-sample red to have an interval that contains 1. A red `N` cell is
therefore always a defect suspect, and the pre-declared reading cannot make it finite-sample.
Under the declared rule this outcome has a chance of about 0.55.

Fix: after NEW-1, re-pilot `N`. Size every arm with partial pooling: each cell's own pilot,
shrunk toward the arm mean by tau. Put `N` back in the family and remove `ADAPTIVE_ARM`. Then
declare R as the output of the rule. The present 21,200 is the old CPU-ceiling value, and the
`534ce76f` docstring justifies it only as "above the minimum".

**NEW-3 (MINOR). The inexact SP outcome regression is avoidable.** The 17% failure rate at
order 3 comes from the treatment GLM. Outcome order 3 with treatment order 2 fails in 0 of 200
fits at n = 2,000, rejects 12 of 200, and covers 0.94 to 0.95. Order 2/2 gives 13 of 200 and
0.935 to 0.955. The size null still holds under double robustness, so no SP cell measures the
wrong property today. The exemption confounds the `positivity_reporting` coverage with
outcome-model error, and the conservative IC partly offsets the weak-positivity
under-coverage. Fix:

- Allow per-role orders in `study.learners`, with outcome 3 and treatment 2 on SP.
- Pin a failure pilot of at least 600 draws.
- Remove `INEXACT_REGRESSIONS`.

**NEW-4 (MINOR). RM42b record.** Every fit reads `experimental` until the study registers. That
label changes no number, status or verdict (smoke above). The study must record the keys it
covers so that the support rows written after the run match what it measured. Fix:

- Run the regeneration with `CLEVERLY_SUPPORT_RECORD=<root>/studies/structural-nested-mean`.
- Derive the rows from the recorded keys: cross-fitted splitting, the S2W weighting, the S2C
  dependence, treatment levels `3` on K and continuous on C, `covariate_features` on L, and
  `multiplier_kind`.
- Name the learner class per row: `GLM`, and the `N` learner only within NEW-1's scope.
- Add `CHECK_INTERACTIONS` and the check's `n_splits` to `CONFIGURATION`.
- A model-check row is supported only when the `LTMLE` side has its own row.

### Items checked with no finding

- The SP size cells at 2 and 10 folds measure size under a true null. At ten folds, 36/600 is
  consistent with 5%, and 1,200 replicates give a chance of at least 0.90 (test).
- The control detection rule reads the gap side from the exact population limit, not from the
  pilot.
- The K and N ladders keep the factor-4 spacing, and each rung's failure chance is at least 0.99.
- Seeds and streams are unchanged and distinct.

## Verification (round 3)

Reviewer: verification subagent (Opus). Commit `4f9038c0` on `claude/project-thread-g6jdeq`.
Scope: the three fixes the coordinator named. The design test passes (70 tests). Probes and
logs are in the scratchpad `x44v2/`: the implementer's `ngrow_deep_128k.log` and
`ngrow_deep_512k.log`, which I read, and my own `sp_se.py`/`sp_se.log`.

Verdict: **ready to run.**

### 1. The N booster (round-2 NEW-1): settled

| n | draws | bias / SE: `blip[A1]` | `blip[A2]` | `ey_reference` | `ate[r11]` |
| --- | --- | --- | --- | --- | --- |
| 512,000, old fixed booster | 24 | −0.29 ± 0.21 | **+1.81 ± 0.26** | not run | **+1.03 ± 0.24** |
| 128,000, early-stopped | 24 | +0.13 ± 0.23 | +0.14 ± 0.16 | −0.46 ± 0.23 | +0.20 ± 0.18 |
| 512,000, early-stopped | 24 | −0.25 ± 0.20 | +0.17 ± 0.22 | −0.09 ± 0.19 | −0.09 ± 0.17 |

- At n = 512,000 every N estimand reads within 1.3 SE of zero. The worst value at 128,000
  (−0.46, 2.0 sigma, one of eight readings) falls to −0.09 at 512,000.
- The old booster's 1.8 SE bias on `blip[A2]` is gone.
- The design test pins the round-2 booster as the failing control.
- The theory is adequate for a design: early stopping on a held-out split selects over a nested
  sieve, and 15-leaf trees reach the three-way interaction in `q_2`. It is not a proof of the
  n^-1/4 rate. The probe carries that claim for this law only, and the page should say so.
- `blip[A2]` is now on the ladder. The re-pilot (6,000 draws at n = 2,000) reads SE ratios of
  0.97 to 1.01. The old 5 to 6 sigma over-statement is gone.
- `n_blip_a2_l1` reads coverage 0.9413 (2.9 sigma under 0.95) and bias −0.041 SD at n = 2,000.
  At n = 8,000 it reads 0.961 and +0.004. At R = 8,000 the cell clears every leg: the coverage
  interval lower end is about 0.934, above 0.92. This is not a defect suspect.

### 2. The pooling rule (round-2 NEW-2): sound

- `cell_posteriors` is the normal empirical-Bayes posterior. Each cell's pilot ratio is shrunk
  toward the arm centre by `B = s^2/(s^2 + tau^2)`, with tau at its 80% upper bound. The
  centre's error enters each cell in proportion to B, with the variance of one whole pilot
  ratio. That treats the shared draws conservatively.
- With tau = 0 the rule reduces to the round-1 arm-pooled rule. With a large tau each cell keeps
  its own pilot. The witness test `test_partial_pooling_keeps_a_cell_that_its_own_pilot_resolves`
  pins both limits.
- N is in the family, and `ADAPTIVE_ARM` is gone.
- R is the rule's output. The test asserts that the family chance is at least 0.95 at 8,000
  (0.952) and below 0.95 at 7,600 (0.941), and that 8,000 clears the perfect-calibration floor.
- The coverage and bias legs are kept.

### 3. The SP model-check cells at order 2: acceptable

`sp_se.py` drew 400 draws of SP at n = 2,000 with 2 folds (seeds 8,600,000 and up):

| outcome order | failures | rejected | median df | difference SE / SD | SNMM coverage r11 / r10 / r01 |
| --- | --- | --- | --- | --- | --- |
| 3 (exact) | 0 | 20 / 400 | 8.5 | 1.114 ± 0.039 | 0.948 / 0.940 / 0.958 |
| 2 (declared) | 0 | 20 / 400 | 8.7 | 1.127 ± 0.040 | 0.948 / 0.938 / 0.955 |

- An exact outcome regression changes nothing measurable. The rejection count is the same, and
  the SE/SD gap is within 0.3 sigma.
- The 11% conservative difference SE is present with an exact regression too, so it is not
  caused by the inexact one. The order-2 cells therefore measure the check's size under weak
  positivity, as they claim. They also keep one order across all check cells.
- The size null holds by double robustness, because the treatment side is exact.
- No change is required. The page should state two things: the check fits use order 2, which
  leaves SP's node-2 outcome regression inexact; and the difference SE on SP reads about 11%
  above the sampling SD with either order, so a non-rejection on SP carries less information.

### Remaining items (non-blocking)

- State on the page that the N rate claim rests on the large-n probe of this law.
- State on the page the order-2 SP check fit and the 11% conservative SE, as in item 3.

## Comparator design review (row 43b)

Reviewer: pre-run study-design review subagent (Opus). Branch `claude/project-thread-g6jdeq` at
`cc7ee736` (origin/main merged, tree clean, branch pushed). Inputs: `X44-comparator-plan.md`,
`git diff origin/main...HEAD`, the smoke and pilot outputs in `/home/claude/x44smoke` and
`/home/claude/x44pilot`, the image `cleverly-econml-parity` (4d92e31abdde). Probes and logs are
in `/home/claude/r43b/`:

| probe | what it does | log |
| --- | --- | --- |
| `pilot_check.py` | re-reads the 1,500-replicate `k` pilot: point gaps, SE ratios, discordant pairs; recomputes the coverage-leg pass chance in the normal form (the unit test) and in the percentile-bootstrap form (the gate) | stdout, quoted below |
| `gaps.py` | recomputes every Markov gap and every history-state limit | stdout |
| `mem.py` | runner memory at full scale from the 10-replicate smoke samples | stdout |
| `clone/` + `e2e.log` | a shared clone at `cc7ee736` with the declaration flip (`STUDY = COMPARATOR_STUDY`) and `PRIMARY_REPLICATES = 3`; the real driver ran end to end (`--skip-properties --jobs 3 --reference-jobs 3`, container phase included) and wrote 12 artefacts and a manifest | `e2e.log`, `e2e_tests.log` |
| docker `inspect` of `econml.panel.dml._dml` in the image | reads DynamicDML's `fit` and final stage | quoted below |

The fast tests at `cc7ee736` pass: the comparator, runner, parity, provenance and pending tests
(195 passed) and `test_method_evidence.py -k structural` (59 passed, 11 skipped). On the mini
run's registered artefacts, `test_method_evidence.py -k structural` reads 11 failed, 49 passed,
10 skipped (`e2e_tests.log`). One failure needs a change before the run (BLOCKER-1). One needs a
framework entry (MINOR-6). The other nine are the evidence page, which the plan already updates
after the run (table below).

Counts: **1 BLOCKER, 3 MAJOR, 6 MINOR.**

Verdict: **fix first.** The science is right. Each paired cell compares one estimand by one
estimating equation on the same rows, folds and nuisance design. R = 1,600 is the correct output
of the predictive rule, and the Markov limits are correct. Four things must land in the
declaration commit before the run: the comparator pin in the manifest, an exactness table for
the paired cells, the comparator reading, and the test and constant edits that the flip needs.
None of them changes a law, a margin, a cell or R.

### Answers to the eight points

| point | judgement | evidence |
| --- | --- | --- |
| 1. same estimand, folds, nuisances | yes | `test_the_history_state_returns_every_paired_truth`: the full-history DynamicDML limit equals every paired truth (worst 1.8e-15, `gaps.py`). `FoldMismatch` stops the run if the sample's folds differ from `result.folds`; `_paired_replicate` and `_replicate` both fit with `random_state=0`. Pilot points agree to at most 2.4e-14 (not 6e-15; MINOR-1). DynamicDML's source in the image confirms the structure that `dynamic_dml_limit` models: `model_y[t]` and `model_t[j][t]` (j >= t) on the period-t state, backward final stage, heterogeneity from the first-period `X` only. What the comparison measures: the similarity and RMSE legs are exact by construction (difference 0, ratio 1). Only the coverage and calibration legs carry information, and they compare two SE formulas. That is a sound parity claim, but the paired legs cannot see a point disagreement below about 0.15 SD (MAJOR-1) |
| 2. R sizing and 1,000 -> 1,600 | correct and consistent with the rules | `pilot_check.py` reproduces the pinned counts (r12: 8 discordant, all subject-side; r21: 15, all reference-side) and the rule: P(r21 leg) = 0.889, 0.924, 0.945, 0.958 at R = 1,000, 1,200, 1,400, 1,600. The percentile-bootstrap form the gate uses gives the same values to 3 decimals at R <= 1,600. Every other leg passes with chance near 1: points are identical, binary and continuous SEs differ by the factor sqrt((n-1)/n), and the calibration excess is at most about 0.031 (r21: (1.031 - 1) r) against a margin of 0.05; the pilot reads -0.025 (r12) and -0.021 (r21). Raising the subject's count is sound. Every primary gate is equivalence-shaped and gets easier with R (`Margins`). Seeds are spawned per `(owner, replicate)`, so replicates 0 to 999 redraw the committed samples. The largest committed bias-margin use is 0.68 (`s2` blip A2). The rule forbids adding replications to cross a bound after a verdict; no comparator verdict exists yet, and every subject row passed at 1,000. The family floor reads only the paired legs; the subject and econml truth rows add a factor near 1 |
| 3. exclusions | justified; two reasons need rewording | `l`, `h`, `p` (paired): DynamicDML's `fit` docstring says only first-period `X` enters the heterogeneity, so a blip on `S_2` or `A_1` cannot be stated. `s2c`: `groups` must index units with exactly `n_periods` rows, so a cluster cannot be a group. `s2w`: `fit` accepts `sample_weight` and ignores it with a `UserWarning` (`_dml.py`, econml 0.17.0); the record says "takes no weights" (MINOR-2). `n`: the stated mechanism is not shown; the exclusion stands because a booster cannot give exact points (MINOR-2) |
| 4. Markov variant | descriptive is right; limits correct | Gating it would test EconML's state choice on laws built to break it. `gaps.py` reproduces every gap of the plan table. The 10-replicate smoke means sit on the limits (`p` blip A1 2.070 vs 2.070, `m` blip A2 1.185 vs 1.188, `h` r10 1.618 vs 1.637). The nonzero-gap witness test exists. The saturating orders are right: order 3 saturates three binary state columns; order 4 saturates `K`'s four columns, and the product of the two exclusive indicators is a zero column that `lstsq` absorbs. `h` passes `W` twice (in `X` and in the state); that duplicates a column and does not change the span |
| 5. framework risk | none found for other studies | Every new branch reads `reference_scenarios`, which defaults to empty. `reported()` then returns `scenarios`, and `paired_cells()` returns every declared cell, so `expand`, `equivalence`, `paired_accounting` and the `failure_rate` denominator are unchanged. `induced` and the schema check run only with a subset. The manifest key appears only with a subset, and `test_method_evidence` asserts its absence elsewhere. The `induced` message now iterates `out["group_id"]`, which equals the old list when nothing is filtered. One test fixture is fragile under a subset (MINOR-3) |
| 6. expected verdicts written down | no | The expectations live only in the uncommitted plan. "k r12 may read superior" understates it: P(superior) = 0.87 at R = 1,600 (`pilot_check.py`). No route is declared for a red `k` r21 row (chance 0.042) or for the Markov table (MAJOR-3) |
| 7. provenance | holds | The base is pinned by digest; the local tag `mirror.gcr.io/library/python@sha256:a1165e27...` is the same content address, so the mirror cannot change it. The secret mount enters no layer, and the hashed `requirements.txt` fixes every installed file. `parity_fixture.json` records `dockerfile_sha256` c0d26c98..., which equals the tree, and was regenerated in the container after the Dockerfile edit (55a3282c). The end-to-end mini run wrote `reference_sha256` for the Dockerfile, `run_study.py`, `requirements.txt` and `generate_parity_fixture.py` at the tree's bytes, so the gated hashes are valid if the run starts from a clean tree at the declaration commit. `RUN --mount` needs BuildKit, the default on Docker 23+ and Docker Desktop. All changed files are LF (`git ls-files --eol`). The manifest's `generated_with.reference` records no comparator version, and a fast-tier test requires one (BLOCKER-1) |
| 8. red or misleading rows | four gaps | BLOCKER-1 (no comparator pin: a red fast tier that only a re-run fixes), MAJOR-1 (no exactness gate), MAJOR-3 (an unexplained "superior"), MAJOR-2 (two fast-tier tests break at the flip) |

### BLOCKER

**BLOCKER-1. The run's manifest would carry no comparator pin, and only a re-run can add one.**
`TestTheMethodEvidenceGrid::test_the_canonical_implementation_cell_names_the_registered_reference`
requires at least one `*_version` or `*_commit` key in `generated_with.reference`. The driver
fills that block from the study module's `REFERENCE_METADATA` (`regenerate.py` line 1531,
`manifest.py` line 154). The study module defines none, so the mini run's manifest reads
`"reference": {"implementation": "econml"}`, and the test fails with "manifest records no
comparator pin to check the cell against". The manifest is written by the run, so a later fix
needs a new run. Fix, before the run: add

```python
REFERENCE_METADATA = {
    "econml_version": "0.17.0",
    "python_base_image": "python:3.13-slim-bookworm@sha256:a1165e272e578941b84abc79e4ab38a0305cd12803a5c4247979ac7655f4d641",
    "requirements_sha256": "<sha256 of tests/canonical/econml_dynamic_dml/requirements.txt>",
}
```

to `canonical_structural_nested_mean.py`, read the version and the digest from the Dockerfile
and the requirements file in a unit test so that they cannot drift, and name "EconML 0.17.0" in
the grid's canonical-implementation cell after the run. Follow the `lmtp` studies
(`canonical_categorical_ltmle.py` line 66) for the form.

### MAJOR

**MAJOR-1. No exactness table: the central parity claim is not computed from the artefacts.**
The paired variant exists to show that `StructuralNestedMean` solves DynamicDML's estimating
equation. Points agree to 2.4e-14 in the pilot and 3.8e-14 in the mini run. The paired legs
cannot see that: similarity passes any difference inside 0.15 pooled SD, and the RMSE leg any
ratio up to 1.10. A regression that moved every paired point by 0.01 SD would still publish
"equivalent". `mtp-boundaries` and `mtp-pricing` have the instrument for this case:
`exactness.csv` from `extra_artifacts`, gated by `scientific_failures`, and accounted by
`account_failures` (`tests/studies/canonical_mtp_boundaries.py`). Adding it later needs a new
artefact in the manifest, and that needs a re-run. Fix, before the run:

1. Add `extra_artifacts(rows)` that writes `exactness.csv`: one row per paired cell, with
   `paired_replicates`, `max_estimate_gap`, `mean_se_ratio`, `min_se_ratio`, `max_se_ratio`,
   `gate` and `passed` (`max_estimate_gap < 1e-9`). Gate the estimate only. The SE differs by
   design: by the factor sqrt((n-1)/n) on scalar nodes and through the transposed blocks on `k`.
   Do not reuse `mtp_study_tools.exactness_table`, which gates the SE gap too.
2. Add `scientific_failures(artifacts)`, which returns the rows whose `passed` is false.
3. Extend `account_failures` with the missing paired fits
   (`evidence_failures.missing_fits(failures.loc[failures["scenario"].isin(COMPARATOR_PAIRED)], STUDY)`),
   as `mtp_boundaries` does.
4. Add `"exactness.csv"` to `COMPARATOR_STUDY.extra_artifacts`.
5. Add a unit test with a deliberate mutation: one paired estimate moved by 1e-6 turns its row
   red, and one SE scaled by 1.03 leaves it green.

**MAJOR-2. The declaration flip breaks two fast-tier tests and leaves stale constants.** I applied
the plan's step 1 in a scratch copy and ran the design, comparator, runner and provenance tests.
Two fail:

- `test_structural_nested_mean_design.py::test_the_declared_numbers` asserts
  `record.reference is None`, `pending_reference == "econml"` and a `pending_reason`.
- `test_structural_nested_mean_comparator.py::TestRegistry::test_a_reference_subset_needs_a_reference_and_declared_cells`
  builds its first case from `study.STUDY`. After the flip that record already has
  `reference="econml"`, so no `ValueError` is raised.

Plan step 1 also cannot be applied literally. `PRIMARY_REPLICATES = COMPARATOR_REPLICATES` at
line 111 names a constant defined at line 598, so the module raises `NameError`. And
`COMPARATOR_STUDY` copies `STUDY.replicates` when it is built, so it must be built after the new
count is set. Fix, in the declaration commit:

1. Set `PRIMARY_REPLICATES = 1_600` at line 111, and keep `COMPARATOR_REPLICATES` as the rule's
   output. Add `assert COMPARATOR_REPLICATES == PRIMARY_REPLICATES` in a test, so the two cannot
   drift.
2. Put `STUDY = COMPARATOR_STUDY` after the `COMPARATOR_STUDY` definition. Keep the pending
   record under a name (for example `PENDING_STUDY`) for the registry test.
3. Update `test_the_declared_numbers` to the registered state (`reference == "econml"`,
   `pending_reference is None`, `reference_scenarios == REFERENCE_SCENARIOS`).
4. Build the registry test's "needs a reference" case from `PENDING_STUDY`, or set
   `reference=None` explicitly.
5. Set `BUDGET_CPU_HOURS` to 11.45 (the test prints it after the flip; it passes now only
   because 4.3% is under the 5% tolerance), and state the reference phase's 2.2 CPU-h beside it.
6. Rewrite the stale text: the module docstring ("The comparator ... is declared and pending",
   "The committed record is Python only"), `PENDING_REASON`, the `regenerate.py` docstring, and
   the comment above `COMPARATOR_REPLICATES` ("The full-run declaration sets ...").
7. Run `pytest -q -n auto --dist loadgroup` after the flip and before the run. The committed
   artefacts then fail the record's checks until the run replaces them; list the expected
   failures in the commit message, so the run's thread can tell them apart.

**MAJOR-3. The comparator reading is not declared in the committed code.** AGENT-BRIEF ("Declare
this reading before the run") and the study's own red-cell rule need the reading in the
declaration commit. The plan is not committed, and it gives no route for a red row. Add a
"Comparator reading (declared before the run)" paragraph to the module docstring, with these
items:

| row | expected | chance | route if not |
| --- | --- | --- | --- |
| 21 paired rows | pass | 0.958 together | see below |
| `k` `ate_regimen[r12 vs r00]` | "superior" | 0.87; otherwise "equivalent" | none needed; both pass |
| `k` `ate_regimen[r21 vs r00]` | "equivalent" | 0.958 | "inconclusive" on the coverage leg is the reference's larger SE (mean ratio 1.031, the transposed categorical blocks, `test_w2_*` in `test_structural_econml_parity.py`). The subject's own calibration cell reads 1.0016 at R = 8,000. Publish red under `reporting` with a named owner row. No re-run and no added replicates |
| other 19 paired rows | "equivalent" | about 1 | a red row is a defect suspect: diagnose it first |
| 21 econml truth rows | pass; `k` r12 SE ratio about 0.975, r21 about 1.026 | about 1 | a red econml row is a reference finding. The subject row stays as it is |
| 61 subject truth rows | pass; replicates 0 to 999 equal the committed rows bit for bit | about 1 | any difference in replicates 0 to 999 stops the reading: the code moved |
| `exactness.csv` (MAJOR-1) | every gap under 1e-9 | about 1 | a defect suspect |
| Markov table, 26 cells | `agrees_with_limit` true; truth coverage near 0 on the gap cells (s3, m, p, h) and near 0.95 on s2 and k | descriptive | no gate. A cell off its limit is a finding about the limit computation, not about either estimator |

State on the page that "superior" on `k` r12 comes from the reference's SE defect. It does not
show that the subject estimates better. The points are identical.

### MINOR

1. **Measured agreement is stated too tightly.** The plan says "within 6e-15", and the
   `COMPARATOR_PILOT` comment says "within 1e-14". The pilot reads 2.4e-14 (`k` r12), and the mini
   run reads 3.8e-14. Quote the measured maximum. The exactness gate of MAJOR-1 makes it a
   published number.
2. **Two exclusion reasons need rewording.** `s2w`: write that `DynamicDML.fit` ignores
   `sample_weight` with a `UserWarning`. `n`: the validation-split mechanism is not shown. Say that
   a booster's split choices depend on the column layout of the long panel, so the points would
   not be exact, and a margin-only pairing would compare two fits. Alternatively, show the stated
   mechanism with a one-replicate probe.
3. **`TestNegativeControls.cell` is fragile under a reference subset.** It takes the first
   subject-valid cell of `study.scenarios`. That is `s2` blip A1, a paired cell. If the `s2` blips
   were red, the fixture would take `ey_reference`, which has no econml rows, and fail. Restrict
   the choice to `study.paired_cells()` when the reference reports a subset.
4. **A descriptive fit can stop the gated run.** The runner's systematic stop and its non-recordable
   errors apply to the Markov jobs too. No Markov fit failed in the 2- and 10-replicate smokes or the 3-replicate mini run (90 fits), so the risk is
   low. Accept it and note it, or run the Markov stop rule as a record.
5. **Run logistics.** Per Eric's rule (2026-10-21), the run goes to a Sonnet medium study thread.
   Expected wall time is about 1.4 h at `--jobs 3 --reference-jobs 3` on this 4-core, 15 GB host.
   The runner's peak is about 4 GB (`mem.py`: 2.0 GB of samples and 1.7 GB of frames). Launch it
   detached, because harness background tasks die at 2 h. Start from a clean tree at the declaration
   commit (the manifest records `cleverly_worktree_clean`), keep `--keep-cache`, and set
   `CLEVERLY_SUPPORT_RECORD`. Two facts about the build on this host:
   - Every `docker build` resolves the base digest's metadata from the registry
     (`load metadata for docker.io/library/python...`, 0.6 s in `e2e.log`), even when every
     layer is cached. Keep dockerd on the `mirror.gcr.io` mirror for the run, or the reference
     phase can stop on a Docker Hub 429.
   - BuildKit writes a new manifest list with a provenance attestation on every build, so the
     image ID changes while every layer is `CACHED`. The mini run moved the tag from
     `4d92e31abdde` to `4e6252826f1e` this way, with identical layers. No gated hash reads the ID,
     but the driver's reference cache key does (`_reference_key`), so a resumed run refits the
     reference phase (about 0.75 h at 3 cores). This costs time only.

6. **The framework has no description for the implementation `econml`.**
   `test_every_key_a_result_file_uses_has_a_description` fails with "no description for
   implementation 'econml'". Add `IMPLEMENTATIONS["econml"]` to
   `tests/studies/evidence/descriptions.py` (for example "EconML 0.17.0 `DynamicDML`, full-history
   state, the subject's folds and `GLM` design"). It changes no artefact, so it may land before
   or after the run; before is cheaper.

### The fast tier after the run (mini run, R = 3)

Nine of the eleven failures are the evidence page, which plan step 3 rewrites. They are listed
so the run's thread can check each one off.

| failing test | what the page needs |
| --- | --- |
| `test_every_count_is_derived_from_the_committed_results` (2 cases) | the grid counts: paired tests 21, independent tests 82 |
| `test_the_headline_results_are_the_committed_ones` | the headline cell regenerated from the new rows |
| `test_every_quoted_value_is_the_one_the_generator_writes` | the quoted measurements regenerated |
| `test_the_published_table_is_the_one_its_results_render` (2 cases) | the accuracy table (82 rows) and a new `<!-- generated: agreement -->` table |
| `test_every_published_result_is_the_committed_verdict` (2 cases) | the same two tables |
| `test_every_declared_threshold_is_published_in_the_study_s_own_table` | the page quotes `margin:reference_failure_bound` and `margin:reference_failures_allowed` |
| `test_the_canonical_implementation_cell_names_the_registered_reference` | BLOCKER-1, then the pin in the grid cell |
| `test_every_key_a_result_file_uses_has_a_description` | MINOR-6 |

The Markov table and `exactness.csv` also need a sentence and a table on the page. Run
`python -m tests.prose` after the page edit.

### Items checked with no finding

- Seeds: the pilot used replicate indices 5,000 to 6,499 of the study's own stream, disjoint from
  0 to 1,599.
- The task table carries the exact truths and the subject's orders. The `c` contrast vectors
  round-trip (`test_a_contrast_carries_its_regimens`).
- Failure accounting: both sides declare 0.01. A subject loss still sends the sample to the
  comparator (`_comparator_input`), so no `paired_input_missing` record arises. No subject fit
  failed in the committed 11,000.
- The plug-in witness reads a real difference: the constant-nuisance fit moves the point by 0.02 to
  0.08 on average (pilot).
- The end-to-end mini run (R = 3) exercised the whole driver: the Python phase, the container
  phase, both variants, the Markov hook, the subset schema check, the equivalence table and the
  manifest. It wrote `reference_scenarios` into the manifest configuration.
