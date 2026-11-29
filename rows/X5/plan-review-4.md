# X5 plan review 4 (rev 4)

**Verdict: amend then implement.**

Plan read: `rows/X5/plan.md` rev 4 at plans commit `5fc96546`, through the review-3 remediation
table and `git diff b4bf0bfe 5fc96546 -- rows/X5/plan.md`. Code read at cleverly-tmle `305c37ce`
(`tests/studies/evidence/inference.py`, `tests/studies/repeated_sizing.py`,
`tests/studies/evidence/registry.py`, `tests/studies/evidence/property_verdicts.py`,
`tests/studies/evidence/failures.py`, `src/cleverly/methods.py`,
`src/cleverly/fluctuation/iterative.py`, `src/cleverly/fluctuation/_score.py`,
`src/cleverly/fluctuation/mechanism.py`).

Counts: blocker 0, major 1, minor 4, nit 4.

Every review-3 finding is addressed, and most fixes hold when re-run. The pass counts, the
`max_iter` resolution and its precedent, the engine solver on g1+b1, the one-sided must-fail bound,
the M10 wording, the ladder t values and the cost all reproduce. The relative stopping rule, which
the pilots only approximated, moves the median by at most one pass and the p99 not at all. One major problem remains, and it is review-3 finding 3 moved to a new place. The flag
rule now reads the pilot's Monte Carlo error, but the family R is still sized at the pilot's point
means. The IPSI family's R = 4,400 rests on one row, S h1+r1 ie[2] at −0.185 ± 0.032. Its 99%
interval reaches 0.266, beyond the margin, and the family passes at 4,400 with a predictive
probability of about 0.76, not 0.959. The g+p diagnosis is right that the fitted
pseudo-regressions cause the gap, but its mechanism (basis error) does not match a direct test
(minor 2). The g_slow coverage gate's non-blocking outcome has no harness form (minor 3).

## Scratch scripts

The scripts are in `rows/X5/scripts/review4/`. Run them from that folder with
`/home/user/cleverly-tmle/.venv/bin/python`, `OMP_NUM_THREADS=1`. They import the plan's scripts
from `../plan/`. Outputs are kept beside them.

- `r4_family.py` (`r4_family.txt`): the IPSI consistent family from the plan's R = 1,000 pilots
  (`own45_S_ipsi_cons.txt`, `own4_S0_ipsi.txt`, `own5_S0_ipsi_p.txt`). It gives the plug-in
  family pass (the plan's `family4.py`), the flat-prior predictive pass that integrates each row
  over N(mean, 1/R_p), the same pass with only the rows clearly off zero (|mean| > 3 MC SE) read
  predictively, and the pass minus the truth cell.
- `r4_family_static.py` (`r4_family_static.txt`): the same reading for the static family at
  R_p = 400.
- `r4_gap_basis.py <n> <t> [R] [seed]` (`r4_gap_basis_n2000.txt`, `r4_gap_basis_n8000.txt`): the
  g-cell gap under three versions of the IPSI pseudo-regressions on the same draws. `fit` is the
  pilot's in-sample cubic fits. `basis` is the same cubic basis with its coefficients fitted once
  on 400,000 draws and then held fixed, which leaves only the basis approximation error. `oracle`
  is the true pseudo-regressions.
- `r4_gap_xfit.py <n> <t> [R] [seed] [K]` (`r4_gap_xfit.txt`): the same gap with the pilot's cubic
  pseudo-regressions cross-fitted over K = 2 folds, against the in-sample fit on the same draws.
- `r4_relrule.py <n> <t> [R] [seed]` (`r4_relrule.txt`): the IPSI pass distribution on the draws
  of `gap_maxpass.txt`, with the pilot's absolute 1e-10 bar replaced by the engine's relative rule.
- `r4_colscale.py` (`r4_colscale.txt`): the per-column divisor mean(|h|) of the relative rule for
  the g and q tilt columns on laws S and S0.
- `r4_coverage.py` (`r4_coverage.txt`): the g_slow coverage gate through the harness's own
  `coverage_floor_pass_probability`, across bias and SE ratio. It also gives the chance that a
  rung passes the plan's pilot rule and then fails at R = 2,000.
- `r4_stall_p1.py <cell> [seed] [R]` (`r4_stall_p1.txt`): replays the S0 p1 and h1+p1 pilot draws,
  finds the fits that need 500 passes or more, and refits them at larger caps. It was stopped
  during the 40,000-pass refit, and h1+p1 was not replayed.

## Re-checked numbers (no finding)

| item | command | output | verdict |
| --- | --- | --- | --- |
| harness anchors | read | `standardized_bias_verdict` `inference.py:168`, `np.std(..., ddof=1)` 188, `equivalent`/`discriminated` 153-161; `bias_equivalent_probability` `repeated_sizing.py:171` and `bias_discriminated_probability` 198, whose formulas are the plan's 5.1 formulas; `coverage_floor_pass_probability` 224 (Clopper-Pearson 99% lower end ≥ `coverage_floor` 0.90, `registry.py:44`); `contraction_verdicts` `property_verdicts.py:611-619` (positive rung passes on `coverage_ci_lower >= coverage_floor`) | right |
| engine anchors | read | `Targeting.max_iter = 20` `methods.py:830`; survival DRTMLE resolves `max_iter == Targeting().max_iter` to `SURVIVAL_DRIFT_MAX_ITER = 200` (`methods.py:2171`, 2296-2297, docstring 2283); `_newton_logistic` `iterative.py:1395`, default `max_iter=50`, `tol=1e-12` on the gradient over total weight, `_LINE_SEARCH_SLACK = 1e-11` (187), likelihood from probabilities clipped at 1e-15 (`_score.py:165`), failures `nonfinite_step`, `line_search_exhausted`, `max_iter_reached`; `solve_mechanism` (`mechanism.py:438`) wraps the same `_newton_logistic`, so the g tilt has the same line search | right. The precedent also reads an explicit `max_iter=20` as the default, as 2.3 says |
| pass distributions in 2.3 | `gap_maxpass.txt`, `gap5_maxpass.txt` | truth n=2000 median 9, p99 29, max 73, ≥20 0.025; truth n=500 16/92/318; t=1 n=2000 17/136/1,251; t=0.84 n=500 22/196/971, ≥20 0.589; ≥500 passes: 0, 2, 0, 1 | reproduced, including "3 at a cap of 500" |
| engine solver gives the same counts | `gap_pilot.py 2000 1.0 20 31` with and without `POP_TILT=engine` | identical estimates and pass counts on 20 replicates | consistent with the byte-identical `gap5_maxpass.txt` |
| engine solver on g1+b1 | `POP_TILT=engine diag_g1b1_engine.py 40` | every tilt score at most 6e-14 from pass 0; `passes run 20` | reproduced. See nit 1 for the capture script |
| relative rule against the pilot's absolute bar | `r4_colscale.py`, `r4_relrule.py` (R = 1,000, seed 31, cap 2,000) | the divisors mean(\|h\|) are 0.11 to 0.27, so the relative rule is 4 to 9 times stricter per column. Passes: truth n=2000 median 9, p99 29, max 73; t=1 n=2000 18/136/1,251; truth n=500 16/93/318; t=0.84 n=500 22/196/978; none at the cap | the claim "close to the relative rule" holds in effect: p99 does not move, and the maximum moves by 7 passes, because the last passes converge fast. "Because the covariates are O(1)" is not the reason (nit 3) |
| refused share at the cap | `own5_S0_ipsi_p.txt` | p1 max passes 1,999, h1+p1 1,999, and one LinAlgError fit each | "at most 2 and 1 ran all 2,000 passes" is right as an upper bound; `ownsd.py`'s `unconverged` counts fits at ≥ 499 passes, not fits at the cap. Replayed (`r4_stall_p1.py p1`): 2 fits need ≥ 500 passes (replicates 148 and 958), and replicate 148 still runs to the cap at 10,000 passes (minor 4) |
| R for a flagged cell | arithmetic | (5.67/(0.25 − b_u))²: 3,562 → 3,600 at 0.155; 12,860 → 13,200 at 0.20 | right |
| must-fail lower bounds | `own4_S_static.txt`, `own4_S0_static.txt`, arithmetic | S h2+b3 iie 0.444 − 0.052 = 0.392, P(disc) Φ(√2000 · 0.142 − 2.576) = 0.99992; S0 h2+b3 0.414 − 0.052 = 0.362, P 0.9925; IPSI S0 g1+b4 0.37 − 0.095 = 0.275, P 0.072; the g+b check 0.343 − 0.052 = 0.291, P 0.23; static S g1+b1 0.32 − 0.082 → 0 | reproduced. The one-sided 95% bound closes review-3 minor 4 |
| IPSI family plug-in sizing | `family4.py`, `r4_family.py` | 27 cells, 162 rows, plug-in 0.628 at 2,000, 0.959 at 4,400; the worst row S h1+r1 ie[2] −0.185 | the arithmetic is right; its reading is major 1 |
| static family | `r4_family_static.py` | plug-in 0.997 at R = 2,000; no static row is more than 3 MC SE (0.15 at R_p = 400) from zero | stands. The flat-prior predictive (0.29) is too pessimistic for 105 rows of noise around 0 and is shown only for completeness |
| cost | arithmetic | 27 × 4,400 + 18 × 2,000 = 154,800; total 8,000 + 154,800 + 8,000 + 4,000 + 20,500 + 2,000 + 2,000 = 199,300 × 2.5 s = 138.4 h | right, at R = 4,400 |
| g ranges and ladder t | `r3_g1range.py`, arithmetic | t=1: [0.0832, 0.9734]; t0 = 0.84 at n = 500, 1.30 at n = 2000; 0.84 · 4^{−1/3} = 0.529, 16^{−1/3} → 0.333, 4^{−1/5} → 0.637, 16^{−1/5} → 0.482 | right |
| ladder pilots | `gap_fit_ladder.txt`, `gap_maxpass.txt` | minus truth te[2]: n=2000 t=0.535 +0.184, n=8000 t=0.337 +0.139, n=500 t=0.84 +0.138 | the table's +0.18, +0.14, +0.14 are right |
| coverage at bias 0.23 | `r4_coverage.py` | coverage 0.9439 at SE ratio 1, P(pass at R = 2,000) 1.0000; 0.900 at bias 0.65 or at SE ratio 0.84 | right at SE ratio 1; see minor 3 |
| oracle diagnosis | `gap_oracle_t1.txt`, `gap_fit_t1.txt` | oracle minus truth te[2] +0.061 (n=2000), +0.140 (n=8000); fit +0.301, +0.442 | reproduced; the mechanism is minor 2 |

## Review-3 findings

| finding | status | evidence |
| --- | --- | --- |
| 1 (major) g_slow rungs fail their bias gate; pilot-limit gap unexplained | resolved, with a wrong mechanism and an outcome the harness cannot express | the diagnosis was run as asked; every rung's bias is a reading; g cells are classified by the engine pilot. The cause is the pseudo-regressions' estimation error, not their basis error (minor 2). "Blocks nothing else" has no form in a gated study, and the 0.9999 holds at SE ratio 1 only (minor 3) |
| 2 (major) IPSI loop needs more than `max_iter = 20` | resolved | the resolution to 2,000 follows the survival precedent exactly; pass tails measured and reproduced, also under the relative rule; refusal text and a cap witness. Minor 4 covers the witness of the default and the refusal accounting |
| 3 (major) consistent rule ignores pilot MC error | partly resolved | the flag rule now reads a 99% interval, every IPSI consistent cell is piloted at R = 1,000, the truth-offset reason is replaced, and 5 intro and 5.1 agree on which way a cell moves. The family R is still sized at the pilot point means, and on one row that decides the result (major 1) |
| 4 (minor) must-fail reads the pilot mean as exact | resolved | one-sided 95% bound, re-checked above |
| 5 (minor) M10 witness at the perturbed M; a fit that does not exist | resolved | 4.1 compares fold j's fitted functions on T_j rows and on V_j rows at unperturbed values; "the ũ-based ū_j fits" is gone, and 2.3 says no fold-j fit is trained on ũ. Under M10 the T_j pseudo-outcomes read b̂_k, k ≠ j, which V_j trains, so the pinned assertion fails as it should |
| nits 1-4 | resolved | band dropped; continuous-support ranges; "positivity limit borrowed from the static bound" and "along 2 W1 W2 only"; the engine solver replaces the plan's acceptance rule, which is a better fix than the wording asked for |
| additional (q2 stall) | resolved | `own5_S_ipsi_q2.txt` runs with the engine solver, max 97 passes, no failures |

## New findings

### 1. major: the IPSI consistent family is sized at a point mean whose own interval reaches past the margin

Locators: 5.1 ("A family's R is the smallest multiple of 400, at least 2,000, at which the family
passes with probability at least 0.95 at its pilot means"; the consistent rule's flag and b_u),
5.4 `mediation_robustness` consistent paragraph ("so the family runs at R = 4,400"), 5.4 cost,
5.6 ("A red consistent robustness cell ... The claim is withdrawn from the contract").

Evidence:

- The flag fires only when the 99% interval lies wholly outside ±0.123, that is, at
  |mean| > 0.123 + 2.5758/√1000 = 0.204. S h1+r1 ie[2] reads −0.185, so it is not flagged. Its
  interval is [−0.266, −0.104], so its b_u is 0.266, above 0.25. A flagged cell with that b_u
  would become a reading by the plan's own rule ("no R makes the equivalence rule a test of
  robustness"). An unflagged one is instead sized at its point mean. The rule treats the same
  uncertainty in two opposite ways, depending on which side of 0.204 the point falls.
- At R = 4,400 one row's pass probability is very steep in its true bias (`r4_family.txt`):

  ```
  P(equiv) at R=4400 if true |b| = 0.185: 0.959
  P(equiv) at R=4400 if true |b| = 0.2:   0.771
  P(equiv) at R=4400 if true |b| = 0.217: 0.349
  P(equiv) at R=4400 if true |b| = 0.25:  0.005
  ```

  Integrating the true bias over the pilot's own error, N(mean, 1/R_p), gives a family pass of
  0.758 at 4,400, 0.82 at 6,000, 0.86 at 8,000 and 0.90 at 13,200. That holds even when only the
  eight rows more than 3 MC SE from zero are read this way and the rest at plug-in (0.759 at
  4,400). No feasible R reaches 0.95, because the row's upper tail crosses the margin. The 0.959
  that sets R = 4,400 is a plug-in value at a single noisy point. Review 3 finding 3 asked that
  the pilots not be read as exact. That fix reached the flag but not the sizing.
- The design test repeats the same rule on the engine pilot at R_p = 1,000, whose MC SE is again
  0.032. So the defect carries into the declaration.
- A red here is costly under 5.6: a red consistent cell withdraws the h+r robustness claim from
  the contract, for a configuration that theory says is robust. Its bias is about 0.06 efficient
  SD. It is large in own SD only because ie's own SD collapses to 0.34 of efficient when h and r
  are both fixed at wrong limits (`own4_S_ipsi_cons.txt`, own/eff 0.343). That is the same
  collapse that made 5.3 and 5.4 declare h1+b2 on de rather than ie.

Remediation:

- Size every consistent row by its upper bound, as the flag branch already does, or by the
  predictive probability: R is the smallest multiple of 400 at which the family passes with at
  least 0.95 when each row with |mean| clearly off zero is taken at its b_u (or integrated over
  its interval). A row whose b_u ≥ 0.25 is handled as a flagged one would be, whether or not it is
  flagged. Then the two branches agree.
- Before that, cut the MC error where it decides the result. Extend the engine pilot of the
  cells with collapsed ie SD (h1, q1+h1, h1+r1, h1+p1 on S; h1, h1+p1 on S0) to R_p ≥ 4,000 (MC
  SE 0.016). Or declare those cells' consistency on the effects whose own SD does not collapse,
  as h1+b2 is declared on de, and read their ie rows. Say which, with the numbers.
- Re-state the IPSI family R and cost from the result, and say in 5.6 what happens to a consistent
  row whose b_u reaches 0.25 at the engine pilot.

### 2. minor: the g+p diagnosis names the wrong part of the pseudo-regression error

Locators: 2.5 last paragraph before C1 ("sized by the pseudo-regression error"), 5.4 g-cell
paragraph ("The difference is the g+p product ... their approximation and estimation error ...
It does not shrink like n^{−1/2} in own SD, since the basis error does not vanish and the SD units
grow. The engine's spline pseudo-regressions carry a term of the same kind"), the review-3
remediation table row 1.

Evidence:

- `r4_gap_basis.py 2000 1.0 1000 41` holds the same cubic basis at its large-sample coefficients
  (fitted on 400,000 draws), so only the basis approximation error remains, and reads the gap on
  the same draws as the in-sample fit and the oracle:

  ```
  fit    | te[0.5] gap -0.235±0.006 | te[2.0] gap +0.303±0.007 | ie[2.0] gap +0.093±0.012
  basis  | te[0.5] gap -0.065±0.004 | te[2.0] gap +0.072±0.003 | ie[2.0] gap +0.018±0.007
  oracle | te[0.5] gap -0.067±0.004 | te[2.0] gap +0.065±0.003 | ie[2.0] gap +0.015±0.007
  ```

  The basis error adds +0.007 at most. The other +0.23 comes from the pseudo-regressions'
  estimation error. At n = 8000 (`r4_gap_basis_n8000.txt`, R = 300) it is the same: te[2] gap fit
  +0.434 ± 0.015, basis +0.142 ± 0.006, oracle +0.136 ± 0.005.
- Cross-fitting the pilot's pseudo-regressions does not remove it (`r4_gap_xfit.py`, two folds,
  same draws). It makes the gap larger: te[2] +0.360 against +0.298 in sample at n = 2000
  (R = 500), and +0.624 against +0.464 at n = 8000 (R = 200, `r4_gap_xfit.txt`). So it is not an own-observation artefact of the in-sample fit, and the
  engine's cross-fitted pseudo-regressions should carry it too. That supports the plan's
  procedural conclusion: the engine pilot classifies, and g-cell limits are reference only.
- How the excess over the oracle scales with n is not settled by these runs. In sample it is
  +0.24 at n = 2000 and +0.30 at n = 8000 (`gap_fit_t1.txt`, `gap_oracle_t1.txt`); cross-fitted
  it is +0.30 and +0.48. The plan's reason, a basis error that does not vanish, is contradicted by
  the basis-limit runs, whatever the scaling. Because the cross-fitted term is larger, the engine's
  g-cell readings may also be larger than the plan's in-sample pilots predict. The classification
  rule handles that, since a reading is never promoted.

Remediation: say that the g-cell gap is the product of the fixed g error and the
pseudo-regressions' estimation error, not their basis error, measured with the basis held at its
limit and with cross-fitting. Drop "the basis error does not vanish" and the reason given for the
n-scaling. Say that the engine pilot, which cross-fits, may read the g cells higher than the
plan's pilots. Keep the classification rule as it is.

### 3. minor: the g_slow coverage gate's non-blocking outcome has no form in a gated study, and its 0.9999 assumes a correct SE

Locators: 5.4 `g_slow` ("The coverage gate does not block the study: a declared rung that fails
it withdraws the contract's slow-g sentence ... and nothing else"; "P > 0.9999 at R = 2,000"),
5.6 (g_slow bullet), 8 PR 2 step 3.

Evidence:

- In the harness, a gated study "refuses publication when a scientific verdict fails"
  (`registry.py:277-280`). The only declared route for a red row is `drop_routed`
  (`tests/canonical/regenerate.py:2267`), which takes only rows red on the bias clause alone,
  with their coverage floor passing. That is the opposite case. `guide/studies.md` (Red cells)
  makes any red row other than a calibration finite-sample red a defect suspect to diagnose. So a
  gated rung that fails blocks registration, and "blocks nothing else" cannot be implemented as
  written. Also, `contraction_verdicts` (`property_verdicts.py:611`), which 5.4 cites, belongs to
  the `double_robust_contraction` family. That family also publishes a gated slope row per
  scenario (`_contracts`, 622-690) and a control scenario. The plan says neither whether the
  ladder reuses that family nor how its slope row is kept off.
- The 0.9999 holds only at SE ratio 1 (`r4_coverage.txt`): at bias 0.18, the pass at R = 2,000 is
  0.997 at SE ratio 0.95, 0.954 at 0.93 and 0.52 at 0.90. With a wrong g, the IC SE need not equal
  the own SD, and no pilot of the plan measures it. The pilot rule (keep the gate when the
  R_p = 1,000 lower bound clears 0.90) keeps rungs that then fail with probability up to about
  0.10 (bias 0.18 to 0.23, SE ratio 0.90).

Remediation: give the rungs a role the harness reads without gating publication (a diagnostic or
reporting row whose coverage verdict is computed by code), and make the contract's slow-g sentence
conditional on that verdict. Or keep the gate, and let a red go through the red-cell path. Say
which family the ladder registers under and that it publishes no slope row. Keep a rung gated only
when its engine pilot predicts a pass of at least 0.99 at R = 2,000 from its measured coverage and
SE ratio, and state the 0.9999 as a figure at SE ratio 1.

### 4. minor: the `max_iter` resolution has no witness, and the refusal accounting is stated per family

Locators: 4.1 `test_mediation_targeting.py` ("a `Targeting()` left at its default resolves ... a
fixed draw ... that the default solves in more than 5 passes, `max_iter=5` refuses"), 2.3 ("Each
family's refused fits ... within a failure bound of 0.01"; "A cell above it raises the cap before
declaration").

Evidence:

- The fixed draw only has to need more than 5 passes. If it needs 6 to 20, the test passes with
  the resolution deleted, because the unresolved default of 20 also converges. The witness reads
  the explicit cap, not the default resolution.
- The harness judges failures per cell, not per family: `allowance` is floor(bound × replicates)
  for each cell (`failures.py:147-160`, the per-cell reading in
  `adaptive_iptw_properties.py:43`). A cell with any failure must also pass every verdict leg with
  the failed values imputed across the surviving range (`failures.py` module docstring). The
  plan's family pass probabilities ignore that leg. It is small at the measured shares (at most
  3 of 1,000), but it bites on the margin row of major 1.
- "A cell above 0.005 raises the cap" assumes that slow fits converge with more passes. The S0 p1
  and h1+p1 fits that ran to the cap (`own5_S0_ipsi_p.txt`) were not followed up. Replaying the
  p1 draws with the engine solver (`r4_stall_p1.txt`), replicate 148 runs to the cap at 2,000 and
  again at 10,000 passes. It is a stall, and a larger cap does not cure it.

Remediation: pick a fixed draw that needs more than 20 passes (over half of the n = 500 g-cell
draws do) and assert that it converges under `Targeting()`, beside the `max_iter=5` refusal. State
the failure bound per cell, as the harness applies it, and include the imputation leg in the
consistent family's pass probability. Give the outcome for a cell whose refused fits do not
converge at a larger cap: refusals counted under the bound, with the stall diagnosed, rather than
a cap raised without end.

### 5. minor: the engine-mode pilots record neither the inner cap of 50 nor non-finite steps

Locators: 2.3 ("Rerun with the engine solver, no tilt of those cells reached the cap, and every
other tilt took at most 16 steps. So the engine's inner cap of 50 is kept"; "An inner solve with a
non-finite step refuses").

Evidence: in `POP_TILT=engine` mode `pop.tilt` calls `_newton_logistic` with `max_iter=200`, and
records 200 when that cap is reached and 0 otherwise. So the engine-mode files print "max Newton
steps per tilt 0" (`own5_*.txt`). The "at most 16 steps" comes from the score-mode runs, not from
the engine runs of the cells that stalled. `TILT_FAIL` collects `det.failure` but nothing prints
it, so a `nonfinite_step`, which the plan's engine refuses, would pass unseen in the pilots'
refused shares. Neither changes a kind, since an inner cap is not a refusal. But the claim that
the cap of 50 is enough rests on runs that do not use the engine solver.

Remediation: run the engine-mode pilots at the engine's inner cap of 50, and record the steps
used and `TILT_FAIL`. Or say that the cap of 50 is checked only by the design test's report.

### Nits

1. `g1b1_engine_solver.py` no longer runs: it captures the g1+b1 stall with `pop.tilt`'s default
   solver, which now includes the score-lowering acceptance and does not stall, so `cap[0]` raises
   IndexError. The 6e-17 figure in 2.3 cannot be reproduced from the committed scripts. The
   population-loop claim (20 passes) does reproduce, with either solver.
2. Most rev-4 pilots (`own4_*.txt`) still use the score-lowering acceptance that 2.3 calls unsafe.
   Only the stalled cells were rerun with the engine solver. Where both ran, they agree to three
   decimals (`own4_S_ipsi_gbx130.txt` against `own5_S_ipsi_gbx130.txt`). Say so in A, so that the
   two solvers' pilots are not read as one.
3. 2.3 says the pilot's absolute bar is "close to the relative rule because the covariates are
   O(1)". The relative divisors are 0.11 to 0.27 (`r4_colscale.txt`), so the rule is 4 to 9 times
   stricter. The pass counts barely move (median +1 at most, the same p99, `r4_relrule.txt`). Give that
   measurement as the reason.
4. `ownsd.py` labels fits at ≥ 499 passes "unconverged" whatever `OWN_MAXPASS` is. Under a cap
   of 2,000 that overstates the refusals in the `own4`/`own5` files (`own4_S_ipsi_cons.txt` q1 and
   b2+p2 show "unconverged 1" at 499 passes). 2.3 reads the files correctly, but the label misleads.

## Open questions

None new. OQ 12 and 13 stand as answered in rev 4.

## Remediation (rev 5)

Rev 5 of `rows/X5/plan.md` (2026-11-29). New or changed scripts in `rows/X5/scripts/plan/`:
`family5.py` and `family5_static.py` (family sizing with collapsed rows, predictive rows and the
failure leg; `family5_ipsi.txt`, `family5_ipsi_engine.txt`, `family5_static.txt`),
`engine_diag.py` (`engine_diag.txt`), `stall_nan.py` (`stall_nan_S0_p1.txt`), a repaired
`g1b1_engine_solver.py` (`g1b1_engine_solver.txt`), `pop.py` (engine mode at the inner cap of 50,
recording steps and failure codes), and `ownsd.py` (cap label, engine diagnostics). Every
R = 1,000 pilot cell of section 5 was rerun with the engine solver (`own6_*.txt`). Re-runs of this
review's scripts on fresh seeds or the same draws: `rerun_r4_gap_basis_n2000.txt`,
`rerun_r4_gap_xfit_n2000.txt`, `rerun_r4_relrule_n500.txt`, and `r4_coverage.py` (output matches
`r4_coverage.txt`).

| finding | decision | where | note |
| --- | --- | --- | --- |
| 1 (major) IPSI family sized at a point mean | adopted | 5.1, 5.3, 5.4 family, table rows, R and cost, 5.6 | Sizing now reads the pilot error as the flag does: rows more than 3 MC SE from zero are taken predictively, and a declared row with b_u ≥ 0.25 is handled as a flagged one would be. That alone gives no R with a family pass of 0.95 (0.90 at 13,200), so the collapsed rows are handled as the h1+b2 precedent handles them: a row with pilot own/eff below 0.5 is a reading with a stated reason, and the cell is declared on its other rows. The collapsed rows are the ie rows of every IPSI h1 cell (own/eff 0.18 to 0.43), S h1+r1 de[0.5] (0.49), and the static iie rows of h1, g1+h1, q1+h1 and h1+r1 (0.45 to 0.47). In efficient SD their biases are at most 0.063. The family pass includes the harness failure leg at the measured refused share: IPSI 149 declared rows give 0.964 at R = 2,000 (0.982 without refusals); static 101 rows give 0.989. Both run at 2,000, and IPSI cost returns to 134,500 equivalents, 93 CPU-hours, budget 120. Extending the h-cell pilots to R_p = 4,000 was not chosen. At the measured −0.185, b_u would still be 0.226, and a row there needs R near 56,000 to pass with 0.999. The own-SD unit, not the estimator, is what makes the row large. |
| 2 (minor) g+p mechanism | adopted | 2.5, 5.4 g-cell paragraph | The gap is now attributed to the pseudo-regressions' estimation error, not their basis error. Re-run on seed 43 (R = 300, n = 2000): te[2] gap with the basis at its limit is +0.065 and the oracle +0.066, against +0.317 for the in-sample fit; cross-fitting raises it to +0.376. "The basis error does not vanish" and the scaling reason are gone. The plan says the cross-fitted engine pilot may read the g cells higher, and the classification by engine pilot stays. |
| 3 (minor) g_slow coverage gate has no harness form | adopted | 5.4 ladder, 5.6, 4.1, 8 | The ladder is its own study, `mediation-incremental-slow-g`, with `publication_policy="reporting"`, and a new family `slow_g_coverage`. It gives a coverage verdict per rung (the positive-rung rule of `contraction_verdicts`) and publishes no slope row or control. It does not reuse `double_robust_contraction`. The contract's slow-g sentence is generated only when every r = 1/3 rung passes, and the declaration claims it only when each rung's engine-pilot prediction is at least 0.99 at R = 2,000. Probabilities are restated through the harness formula at SE ratio 0.95, 0.93 and 0.90 (bias 0.18: 0.997, 0.954, 0.52), and 0.9999 is labelled as the SE-ratio-1 figure. A new unit test witnesses the condition. |
| 4 (minor) max_iter witness; per-cell bound; stall outcome | adopted | 4.1, 2.3, 5.1 | The witness uses a fixed n = 500 g-cell draw needing more than 20 passes, which converges under `Targeting()` and refuses at `max_iter=5`. The failure bound is stated per cell, as `failures.py` applies it, and the imputation leg is in the family probability. A refused share above 0.005 leads to a replay at a larger cap: fits that converge raise it, fits that do not are counted as refusals and diagnosed. The S0 p1 fit at the cap (replicate 148) is a g tilt with a non-finite Newton step at pass 18, which the engine refuses; replicate 958 converges in 1,170 passes. |
| 5 (minor) inner cap and non-finite steps unrecorded | adopted | 2.3, `pop.py`, `ownsd.py` | Engine-mode pilots now run at the inner cap of 50 and record steps and failure codes. Over 1.5 million inner solves the largest step count is 9, none reach 50 and no line search is exhausted. Non-finite steps occur only in the two refused S0 fits. |
| nit 1 capture script | adopted | `g1b1_engine_solver.py` | It now captures under a likelihood-only line search; the engine solves the captured tilt to 5.6e-17. |
| nit 2 two solvers | adopted | appendix A, 5 intro, 2.3 | Every R = 1,000 pilot was rerun with the engine solver. Means agree identically, except the g+b check (three decimals) and S0 p1 (0.001). Appendix A says which files used which solver. |
| nit 3 O(1) reason | adopted | 2.3 | The divisors are 0.11 to 0.27, so the relative rule is 4 to 9 times stricter, and it moves the median and p99 by at most one pass. The n = 500 runs were re-run. |
| nit 4 unconverged label | adopted | `ownsd.py`, `consist4.py` | Fits at the cap and fits with at least 500 passes are now reported separately. |
