# X2 S1 `replicate-weight-tmle`: design review (declaration 88c9bd767)

**Verdict: queue after fixes.** The law, the truths, the replicate constructions, the controls
and the budget arithmetic are sound. The G0 sizing is not. It assumes every positive arm's SE
ratio centres at c4(nu). Probes on this law put three arms well below that:

| cell | arm | probe centre | c4(nu) | G0 pass at R = 5,600 |
| --- | --- | --- | --- | --- |
| A15 | (L) BRR, Fay, JKn | 0.957 ± 0.007 | 0.9835 | about 0.45 |
| A15 | (L) bootstrap | 0.952 ± 0.008 | 0.982 | about 0.27 |
| A31m | (R) JKn | 0.952 ± 0.013 | 0.992 | about 0.29 |

Each of these centres lies inside the band [0.93, 1.07]. A correct estimator would therefore go
red on about two of the ten gated cells. The family's false-red chance is about 0.9, against a
declared 0.035. Each such red then routes to "defect suspect", and at A15 it also triggers the
declared move of `REPLICATE_DF_FLOOR` to 31. The 400-draw pilot cannot see this, because its
SE-ratio SD is about 0.035.

Counts: 1 blocker, 3 should-fix, 4 nits. Two of the findings change the declaration: B1 (R
and its sizing rule) and S1 (the red reading). S2 changes the pilot and the design test.

## How the numbers were computed

The probe scripts sit in `/tmp/claude-0/x2-s1-dr/`. `oracle.py` is the oracle Monte Carlo, with
its outputs in `oracle_*.npz` and `oracle_*.txt`. `paired.py` fits the study's own
`fit_rows` on a private `x2dr` stream, with its outputs in `paired_*.csv`. `ana.py` and
`ana2.py` read the results.

1. **Oracle Monte Carlo.** This step uses no fits. It reads the law's AIPW at the true
   nuisances (`laws.oracle_curve`) and its exact stratified variance, which by the linear
   identity equals (L) BRR, Fay and JKn. The draws were 40,000 at L = 15, 20,000 at L = 31 and
   8,000 at L = 63. The SE ratio's SD at R = 5,600 comes from a bootstrap.
2. **Paired fitted probe.** Each draw is fitted with the study's own `fit_rows`, and the oracle
   is computed on the same frame:

   | cell | parts fitted | draws |
   | --- | --- | --- |
   | A15 | linearized | 560 |
   | A15 | refit BRR, Fay and JKn | 120 |
   | A31 | linearized and refit BRR | 300 |
   | A31m | linearized and refit BRR, JKn | 840 |
   | B15 | linearized | 160 |

   The predicted SE ratio of an arm is

   (oracle ratio) × mean(SE_fit)/mean(SE_oracle) / sqrt(Var(psi_fit)/Var(psi_oracle)).

   Both correction factors are paired, so they are precise at a few hundred draws. The direct
   ratios on the same draws agree within their ±0.03 noise.

## Gated cells

"Declared" is `cell_pass` at R = 5,600 and kurtosis 3.5, which I recomputed. "Estimated" uses
the probe centres where I measured them. Smallest cell is the smallest per-fit cell: rows, and
then controls (A = 0) per fit or fold.

| cell | positive arms | declared pass | estimated pass | control power at 5,600 | smallest cell |
| --- | --- | --- | --- | --- | --- |
| A15 | 7 | 0.987 | **0.25–0.45** (worst arm (L) bootstrap 0.27; (L) BRR 0.45; (R) Fay 0.77, JKn 0.75, BRR 0.97) | none on this cell | n = 600, 30 PSUs; (R) BRR half-sample 300 rows, about 130 controls |
| A31 | 7 | 0.999 | about 0.98 ((L) 0.980 ± 0.009, (R) BRR 0.986) | IID 0.677 vs < 0.80: 1.0; cluster 1.56 vs ≥ 1.05: 1.0; Fay mutation 0.5000 exact: 1.0; JKn mutation 1.4028 exact: 1.0 | 1,240 rows, 62 PSUs |
| A63 | 7 | 0.9998 | ≥ 0.99 (oracle 0.987, df 63) | none on this cell | 2,520 rows |
| A31m | 3 (R) | 0.9993 | **about 0.27** ((R) JKn 0.952 ± 0.013: 0.29; (R) BRR 0.974 ± 0.013: 0.94; G2 bias/SD +0.123 ± 0.035 against 0.216: passes) | diagnostic (L) 1.356, reported | 1,240 rows |
| B15 | 4 | 0.987 | about 0.99 (0.991 ± 0.018) | none on this cell | V = 2: 300 training rows per fold, about 130 controls |
| B31 | 4 | 0.999 | about 0.99 (not probed; B15's cross-fit sits above the oracle) | IID 0.68 and cluster 1.25 (smoke): 1.0; mutations exact: 1.0 | 620 training rows per fold |
| B63 | 4 | 0.9998 | about 1 | none on this cell | 1,260 training rows per fold |
| S3 | 2 | 0.996 | not probed | none on this cell | V = 3: 400 training rows |
| U | 2 | 0.999 | not probed | none on this cell | V = 5: 496 training rows |
| P | 1 | 0.9993 | not probed | not-recalibrated 1.34 (smoke) to 1.63 (plan) vs > 1.20: 1.0 | 1,240 rows |
| **family** | 41 | **0.965** | **about 0.06–0.12** | | |

The two reporting cells:

- **UW** has |bias|/SD of about 4.7 against ≥ 0.5, with power 1.0. That is analytic: the target
  is 1 + β·E_s[W1] = 1.8.
- **R0** states no verdict.

G1 passes with probability above 0.9999 at coverage 0.93 on every arm. The probes read t-coverage
of 0.944 to 0.954, and none were withheld. G2 is not binding anywhere. The worst case is A31m at
0.12 SD, below the pass line of 0.216 SD.

## Checks that are clean

**Law and truths.** Z is symmetric and E W1 = E c = 0, so ATE = τ0 = 1, EY0 = 0.25 and
EY1 = 1.25 exactly. I recomputed them two ways:

- A population Monte Carlo of all 200 units in 2,000 × 31 PSUs gives ATE 1.0068 ± 0.0049 and
  EY0 0.2567 ± 0.0049.
- The oracle weighted AIPW gives bias/SD of 0.014 ± 0.005 at L = 15, 0.010 ± 0.007 at L = 31 and
  0.011 ± 0.011 at L = 63. That is Hájek ratio bias of order 1/J, not a truth error.

**Positivity.** The linear predictor has mean about 0.35 and SD about 0.93 on the tilted
sample, so g lies in roughly [0.03, 0.98]. Selection reads W1 alone, which is an adjustment
covariate, so config A is correctly specified (`replicate_weight_laws.py:96-140`).

**Replicate designs** (`replicate_weight_designs.py`):

- BRR uses columns 1..L of H(L+1), which are orthogonal and each sum to zero. The test checks
  `signs @ signs.T = 16 I`.
- Fay uses 2 − ρ and ρ with ρ = 0.5.
- JKn multiplies by n_h/(n_h − 1), with rscales (n_h − 1)/n_h: 1/2, and 2/3 in S3.
- JK1 multiplies by J/(J − 1).
- Rao-Wu uses m_h = n_h − 1 and multiplier n_h/m_h × count. At n_h = 2 that is a random half
  sample.
- Each arm's df was checked against the package's value (15, 31, 63, 20 and 30; nu_eff for the
  bootstrap arms), and my probe saw the same values.

**Controls fail in their direction.** Every paired control's margin dwarfs its replication
noise (table above).

- A_mis drops W1, the strongest outcome term, which matters: (L)/(R) under misspecification
  reads 1.36–1.39.
- The cluster lever does not leave the replicate variance equal to the IID one: IID/BRR is
  0.68–0.69.
- The weights vary: the weight CV² is about 0.9.
- No covariate is saturating, since W1, W2 and Z are continuous.

**Linear remainder.** Neither (L) nor (R) fits a reduced regression on an estimated index (plan
2.5), so no non-H1 cell is needed.

**Comparator.** None is declared (`reference=None`, `CONFIGURATION["reference"]`). No gate reads
a reference.

**Declaration.** The red reading is in `RED_READING` and in the regenerate docstring. The record
is `publication_policy="gated"`. `PILOT_READ = False` refuses a declared run, and
`test_a_declared_run_refuses_until_the_pilot_is_read` tests that (but see N2).

**Budget.** I checked it line by line:

| work | CPU-h |
| --- | --- |
| A cells: 10.52 s × 6,000 | 17.5 |
| B, S3, U and P: 11.60 s × 6,000 | 19.3 |
| R0: 7.52 s × 3,600 | 7.5 |
| UW and the primary | 0.2 |
| **total** | **44.6** |

With the 25% margin that is 55.7 CPU-h, matching `BUDGET_CPU_HOURS = 56`. My probe timings
match `FIT_SECONDS` (A15 linearized 0.32 s against 0.35; refit BRR 0.22 against 0.24; refit
JKn 0.39 against 0.38; B15 0.745 against 0.75).

The gap from the plan's 260 CPU-h is real. The plan priced config B at 10 s, which is the 5-fold
cost; R0 alone runs 5 folds and measures 7.5 s. The other B cells run V = 2 or 3. The plan also
priced a refit at 0.1 s, where the measured cost is 0.007 to 0.017 s.

**The df floor is exercised.** The (R) arms of A15 run at df exactly 15, the floor, and the probe
saw `reference_df` 15.00.

## Findings

### B1 (blocker): G0 is sized at a centre the law does not have. A15 and A31m fail a correct estimator; changes the declaration

The declared sizing sets each arm's SE-ratio centre to c4(nu)
(`replicate_weight_tmle.py:815-866`). Three effects move the real centre below it:

1. **The replicate variance is far more dispersed than χ²_nu/nu.** The oracle Var(v)/E(v)²·nu/2
   is 1.9 at L = 15, 9.3 at L = 31 and 2.6 at L = 63. The cause is the heavy-tailed PSU totals
   from the exp(−γW1) weights. So E[SE]/√E[v] is 0.977, 0.986 and 0.993 at df 15, 31 and 63,
   against c4 of 0.9835, 0.992 and 0.996. With the oracle variance's own slight bias, the oracle
   SE ratio is 0.9715 ± 0.0035 at L = 15.
2. **In-sample fitted residuals shrink the (L) curve at 30 PSUs.** At A15 the (L) SE is
   0.984 ± 0.002 of the oracle SE, and the (L) bootstrap SE is 0.979. The point variance is
   unchanged (inflation −0.001 ± 0.013). The A15 (L) centre is therefore about 0.957, and the
   (L) bootstrap centre about 0.952. B15's cross-fit does not do this: its (L) SE is 1.015 of
   the oracle.
3. **Under misspecification, (R) JKn reads small.** At A31m the point variance is
   1.089 ± 0.025 of the oracle's. (R) JKn reaches only 1.008 of the oracle SE, while (R) BRR
   reaches 1.033. The centres are 0.952 for (R) JKn and 0.974 for (R) BRR.

At R = 5,600 the G0 pass region is about [0.958, 1.042]. That gives these pass probabilities:

- A15 (L) bootstrap 0.27;
- A15 (L) BRR, Fay and JKn 0.45;
- A15 (R) Fay 0.77 and (R) JKn 0.75;
- A31m (R) JKn 0.29.

The family is about 0.06 to 0.12, where 0.965 was declared. Even at each centre plus one SD, A15
(L) bootstrap is 0.54.

The pilot cannot catch this. Its 400-draw SE ratio has an SD of about 0.034. `sized_replicates`
reads only kurtosis (`replicate_weight_tmle_pilot.py:169`), and the plug-in row `g0_plug_in` is written but gates
nothing (`replicate_weight_tmle_pilot.py:196-210`). `R_CAP = 8,000` could not reach the needed R in any case: at 8,000,
A15 (L) bootstrap passes with probability 0.41 and A31m (R) JKn with 0.43.

Every one of these centres is inside the declared band, so a red here is a false red. Under the
declared reading it is not even a finite-sample red: an interval of about 0.957 ± 0.025 usually
excludes c4(15) = 0.9835, so it becomes a defect suspect. At A15 it also fires the df-floor
clause and moves `REPLICATE_DF_FLOOR` to 31 for a variance that meets the calibration claim.

**Smallest fix.**

- Have the pilot measure each positive arm's centre with the oracle control variate. Pair
  mean(SE)/mean(SE_oracle) and Var(psi)/Var(psi_oracle) on the pilot draws (every draw already
  carries the `oracle_*` columns). Multiply by a 40k-draw oracle-only Monte Carlo per layout,
  which takes about 4 CPU-min with no fits. That gives about ±0.008 at 400–800 draws.
- Size R per cell from the plug-in centre, per guide/studies.md "Calibration budgets across
  arms": extend the pilot of any arm whose plug-in pass is below 0.90, and size each arm at its
  plug-in.
- Drop the global 8,000 cap in favour of a per-cell R. At the probe centres, A15 needs about
  24,000 (6.1 CPU-h more) and A31m about 24,000 (8.8 CPU-h more). The budget becomes about
  75 CPU-h, about 14 h on one runner.
- Have the design test recompute the per-cell R from the committed pilot rows.

### S1 (should-fix): the red reading's reference and df-floor trigger read power shortfalls as failures; changes the declaration

1. **The reference is wrong for this design.** `finite_sample_red` and `RED_READING["g0"]` use
   c4(nu) (`replicate_weight_tmle.py:882-915`). The law's expected ratio under an unbiased
   variance is lower: 0.977 rather than 0.9835 at df 15 (B1, effect 1).
   - This is also an undeclared deviation from guide/studies.md "Red cells", which says an
     interval "contains 1". It is not among the 15 deviations listed; deviation 7 covers only
     the coverage clause.
   - **Fix:** use the oracle-simulated expected ratio per layout and arm type as the reference,
     and list the departure from "contains 1" as a deviation.
2. **The df-floor clause fires on any red df-15 row.** `RED_READING["df_floor"]` would move the
   product floor on a power shortfall inside the band.
   - **Fix:** fire it only when the df-15 row is a calibration failure. That means the SE-ratio
     interval lies wholly below 0.93 or wholly below the reference, or the coverage lower end is
     below 0.90, while the df-31 and df-63 rows are green.
3. **A red (R) arm on A31m has no route.** The `refit` clause needs green (L) arms on the same
   cell, and A31m has no (L) positive. A red (R) row there can only be a defect suspect.
   - **Fix:** name A31m in the clause and read A31's (L) arms (the same layout) as the
     comparison.

### S2 (should-fix): after PILOT_READ the design test checks less than the plan says; changes the pilot and the test, not the law

`test_a_declared_run_refuses_until_the_pilot_is_read` (`test_replicate_weight_design.py:432-447`)
checks only three things: that the pilot's own `sized` equals `PROPERTY_REPLICATES`, that the
levers are met, and the withheld flags.

The plan (section 5.1) says the design test also "recomputes each [control power] from the pilot
and requires at least 0.95", and recomputes the sizing. Neither happens: `control_power` rows and
`g0_plug_in` rows are written to `pilot-sizing.csv` and never read.

**Fix:** recompute the sizing from `pilot-rows.csv.gz`, and assert:

- every `control_power` ≥ 0.95;
- every positive's plug-in pass ≥ 0.90 at its cell's R (with B1's centre estimator);
- the timing-based budget is within `BUDGET_CPU_HOURS`.

### S3 (should-fix, minor): the withheld ceiling is zero-tolerance at 400 pilot draws; changes the declaration

At 400 pilot draws the exact 99% upper end is 0.0132 for 0 hits and 0.0184 for 1 hit. Against
the 0.015 ceiling (`replicate_weight_tmle.py:105`), one withheld draw therefore withdraws the (R)
type. A harmless true share of 0.001 withdraws it with probability 0.33. G1 itself tolerates
0.025 at coverage 0.94 (`g1_pass`), so that share would be harmless.

My probes saw 0 withheld refits in 1,320 draws across A15, A31 and A31m, so the risk is low. But
the rule can drop a positive for a reason G1 does not share.

**Fix:** count the withheld share on a refit-only pilot extension of about 2,000 draws on the A
cells. That costs about 1.5 CPU-h. Alternatively, set the ceiling to G1's own tolerance at the
pilot's coverage.

### N1 (nit): the (L) Fay and JKn rows equal (L) BRR on n_h = 2 cells, and both mutation controls are constants

On the A and B cells, (L) BRR, Fay and JKn are equal by the linear identity. The probe confirms
it: the same SE on every draw, and se/se_or of 0.9844 for all three. So 18 published rows carry 6
measurements; JKn is distinct only on S3 and R0.

`fay_with_brr_constants` and `jkn_with_jk1_constants` read 0.5000 and 1.4028 on every draw. They
are arithmetic witnesses that duplicate `test_each_mutation_moves_the_se_by_its_constant`, with
power 1 by construction.

Keep both, but say so on the evidence page and in the validation grid, so the per-type rows are
not read as independent data evidence.

### N2 (nit): a declared run refuses only after the primary has run

`generate_property_rows` refuses at `replicate_weight_tmle_properties.py:202`, but `regenerate`
runs the primary first: `draw_and_fit` at `tests/canonical/regenerate.py:1201`, the property phase
at `:2134`. A run with `PILOT_READ = False` therefore spends the primary and leaves its artifacts
in the tree, which is the relaunch trap. Refuse in `draw_and_fit` too, or at import of the
declared run.

### N3 (nit): the placement double-counts the pilot

The 44.6 CPU-h includes the pilot (3.3) and the primary (0.17). The declared run alone is about
41.1 CPU-h, about 10.3 h on 4 vCPU. Re-estimate after B1, at about 56 CPU-h of work.

### N4 (nit): the SD formula is conservative but not for the reason it states

The kurtosis is noisy under these heavy tails: the oracle reads κ = 3.48 at L = 31 and 3.08 at
L = 15. The formula's 1/(2nu) term understates the SE's dispersion by a factor of 1.9 to 9.
Even so, the formula SD (0.0099 and 0.0106 at L = 15 and 31) exceeds the bootstrap SD of the
oracle ratio (0.0094 and 0.0099), because SE and |error| are positively correlated. The sizing
stays safe on the SD side. Prefer the bootstrap SD of the oracle Monte Carlo once B1's machinery
exists.

## The 15 deviations, judged

| # | deviation | judgment |
| --- | --- | --- |
| 1 | primary is (L) BRR on A31, 1,000 replicates | fine; the docstring says "cheapest gated arm" while progress says "lead arm", so align them |
| 2 | no pending comparator | acceptable under Theory and comparators; no gate pretends one exists |
| 3 | B (L) arms stamped from one fit | fine; a design test checks the stamp against each type's own fit |
| 4 | IID and cluster controls through `influence_variance`; mutations declared as `other` | fine |
| 5 | not-recalibrated control as a paired ratio | fine |
| 6 | G1 on the two-sided exact 99% interval | fine for G1; the withheld consequence is S3 |
| 7 | coverage upper end ≥ 0.95 | matches the guide |
| 8 | timings and budget of 56 CPU-h | verified (Budget above); rises with B1 |
| 9 | kurtosis as the maximum over arms | vacuous, since the arms share psi; harmless; see N4 |
| 10 | `Q_BOUND` 26.4 | fine; at a 1e-7 tail it essentially never binds |
| 11 | shared edits, 9 of 9 clauses bound | fine |
| 12 | bootstrap columns on their own stream | good |
| 13 | band coverage reported | fine |
| 14 | levers move only with a re-pilot | fine |
| 15 | no shard | fine at about 10–14 h |

## Resolution (2026-11-30)

Commit cf83f210d on `claude/project-thread-xe2yph`. All eight findings are fixed and none
is rejected. The band [0.93, 1.07] and every gate are unchanged.

| id | outcome | reason |
| --- | --- | --- |
| B1 | fixed in cf83f210d | see below |
| S1 | fixed in cf83f210d | see below |
| S2 | fixed in cf83f210d | see below |
| S3 | fixed in cf83f210d | see below |
| N1 | fixed in cf83f210d | see below |
| N2 | fixed in cf83f210d | see below |
| N3 | fixed in cf83f210d | see below |
| N4 | fixed in cf83f210d | see below |

### B1: the sizing

**The oracle Monte Carlo.** The pilot runs an oracle Monte Carlo of 40,000 draws for each layout
(L15, L31, L63, S3, U and P), with no fits.

- It reads each replicate type through the package's own `replicate_variance` and reports each
  layout and type's oracle ratio, its SE and its influence SD.
- It costs 0.85 CPU-h.
- The fast path reuses the resolved designs. The design test checks the fast path against the
  resolved designs, with a witness that a changed Rao-Wu seed moves the bootstrap SE.

**The plug-in centres.** Each gated positive's pilot rows carry the oracle point and SE of the
same draw, on the same Rao-Wu seed. Each arm's plug-in centre is

> oracle ratio x mean(SE)/mean(SE_oracle) / sqrt(Var psi / Var psi_oracle)

Its SE comes from a bootstrap of the pilot draws, combined with the oracle ratio's own SE.

**The sizing rule.** `size_cells` sets R for each cell:

1. Start each cell at 5,600 and step it by 400 until the cell's G0 pass reaches 0.90. The
   cell's pass is the product over its counted arms, which is conservative.
2. Then step the weakest cell until the family's false-red chance is at most the declared
   `FAMILY_FALSE_RED_CEILING` = 0.25.

The cap is now 40,000. A cell that cannot reach 0.90 by the cap is flagged `extend`, and no other
cell is stepped on its account.

**The planned counts.** These are the sizing at the probes' centres, declared in
`PLANNED_CENTRES`, until the pilot is read:

| cell | R |
| --- | --- |
| A15 | 26,400 |
| A31 | 7,600 |
| A31m | 28,800 |
| S3 | 9,200 |
| U | 7,200 |
| P | 6,000 |
| all other cells | 5,600 |

At these counts every cell passes with probability 0.96 to 0.99, and the family false-red chance
is 0.245.

**The budget.** The declared run is 62.6 CPU-h of work, so the budget is 79 CPU-h with the 25%
margin. The pilot is 4.2 CPU-h of work, with a declared budget of 5.3 CPU-h.

### S1: the red reading

The red reading's reference is now each arm's expected SE ratio under the law, which is the
pilot's plug-in centre (`finite_sample_red(row, reference)`). The departure from the guide's
"contains 1" is listed as a deviation in s1-declaration.md and in progress.md.

The coordinator's brief asked for the "law's simulated expected ratio". I read that per arm
rather than per layout and type. The per-layout oracle alone (0.972 at L15) would send every
expected A15 (L) red to defect suspect, because in-sample fitting moves the arm to about 0.957
(B1, effect 2). The per-arm centre is the oracle ratio times that arm's measured fit factors.

The df-floor clause now fires only on a calibration failure (`calibration_failure`): the SE-ratio
interval lies wholly below 0.93 or wholly below the reference, or the coverage lower end is below
0.90. A new clause, `refit_misspecified`, routes a red (R) arm on A31m against A31's (L) arms.

### S2: the post-pilot design test

Once `PILOT_READ` is set, `_check_the_committed_pilot` recomputes every pilot decision from the
committed pilot rows (`pilot-rows.csv.gz`) and the oracle summary (`pilot-oracle.csv`):

- the withheld rule, the centres and the R for each cell;
- each cell's pass ≥ 0.90, and the family false-red chance ≤ 0.25;
- every control's power ≥ 0.95;
- the levers;
- the timing budget ≤ `BUDGET_CPU_HOURS`.

### S3: the withheld rule

An (R) type now stays a positive unless its count of withheld draws exceeds the one-sided 99%
binomial quantile at the declared rate of 0.015. At 400 draws that allows 12. The reason: G1
still passes with probability above 0.93 at coverage 0.93 with that share withheld, so the arm
is withdrawn only on evidence that its rate exceeds what G1 tolerates.

### The nits

- **N1.** `IDENTITY_ARMS` declares that (L) Fay and JKn equal (L) BRR on cells of two PSUs per
  stratum. The rows are still published, but the sizing does not count them as separate
  measurements. `CONFIGURATION["identities"]` also names the two mutation controls as
  arithmetic witnesses. The evidence page and the validation grid carry this note when the study
  is registered.
- **N2.** `draw_and_fit` refuses at the declared 1,000 replications until the pilot is read. The
  design test checks this.
- **N3.** The budget no longer counts the pilot (`run_cpu_hours`, `pilot_cpu_hours`). The
  placement is redone in s1-declaration.md.
- **N4.** An arm's SD is now the larger of the formula's and the oracle influence SD over
  root R (`arm_sd`).
- **Deviation 1 note.** The primary's comment now reads "lead arm on its middle layout".
