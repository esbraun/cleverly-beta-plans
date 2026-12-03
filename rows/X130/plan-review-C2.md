# X130 Part C plan review C2 (Opus, repeat review)

**Verdict: amend then implement.** Plans commit read: `b9b918b3` (`plan-C.md` rev C2), with the
diff from rev C1 (`7e51d2c6`) and the `rows/X132/scope.md` note. Code: cleverly-tmle `ba0dfeb9`.

Counts: 2 major, 4 minor, 3 nits.

- Every C1 finding is fixed (table below).
- The new pieces are mostly sound: P-gSL, the redraw rule, the IPSI truth, the history window,
  P-overfit-last, K3 and G1/G6 two-sided.
- Two things must change before code:
  - R-C11's `delta = 1` identity is false on censored data, and LC is censored.
  - The pilot-triggered demotion of level gates G8 and G4s should become larger, fixed counts.
    Both gates are cheap to enlarge.

Both fixes are local. A short check of the touched sections, not a full review, is enough before
implementation.

## Status of review C1's findings

| finding | status |
| --- | --- |
| M1 conservative levels; no adaptive mechanism witness | **fixed.** 2.3 and 2.4 state the cross-fitting effect. P-gSL is added, G3a and G4a enter the family, and G3 and G4 are printed corners. The P-ok-SL history rate is withdrawn. T4(c) and T5(e) pin the direction. See m-new-2 for G3a's meaning |
| M2 `M = 199` against Bonferroni | **fixed.** `M + 1 = max(200, ceil(20k/0.05)) = 400k` for `k > 0.5`. The smallest adjusted p-value is `0.05/20` at every `k`. At `k = 6`, `M + 1 = 2400`, and the Bonferroni threshold `0.05/6` is reached at exactly 20 of 2400, so the per-node size is exact. T5(f) adds the 20-node witness. See m-new-1 for cost |
| M3 pseudo wrap | **fixed** (2.2, 2.8, T2, T9) |
| S1 per-estimator remainders and labels | **fixed.** One nit on IPSI's wording (n-new-1) |
| S2 IPSI `delta = 1`; Kennedy citations | **citations fixed; the new R-C11 is wrong on censored data** (M-new-1) |
| S3, S4, S5 | **fixed** (section 0, 2.6, 6.2) |
| m1 carry-over | **fixed:** 2.3 text, P-overfit-last, T4(e). See n-new-2 |
| m2 `markov_order` | **fixed.** The window by default, `history_basis="full"`, T5(g). The default is defensible: it reads the learner given a restriction the estimator itself relies on, and it says so |
| m3 IPSI truth | **fixed.** `10^7` trajectories give an MC SE of about `2.0/sqrt(1e7) = 6e-4`, well inside 0.01 of the estimate SD |
| m4 R-C7 | **fixed** |
| m5 Hill | **fixed.** Measured-reading text; T6(c) at 5 of 200 |
| m6 unbounded weight | **fixed** (T8 witness) |
| m7 / Q4 | **fixed.** The ladder runs with the plug-in clause |
| m8 K3 | **fixed.** The recalibration slope comes from an independent draw, so the control can fail only if the check reads scale |
| m9 G1 | **fixed.** Two-sided `[33, 69]` at one node's unadjusted 5%: `P = 0.9929` (`binom`). Pilot range `[7, 36]` of 400: `P = 0.9995` |
| m10 rates | **partly; superseded by M-new-2.** The whole-family Bonferroni for G4 is now stated |
| m11 printed readings | **fixed** (5.6) |
| n1 to n5 | **fixed** |

The family product at the declared rates recomputes to 0.960
(`0.993^2 x 0.9965 x 0.997 x 0.995^2 x 0.99`).

## Findings

### M-new-1 (major). R-C11's identity holds only on uncensored data, and LC is censored

**Failure.** The `phi = Y` identity at `delta = 1` is Kennedy's, for a design with no
censoring. The library's IPSI weight also carries `1{C_s = 1}/omega_s` at every node
(`ipsi.py:33-40`, quoted in rev C2's own 1.1 table).

- **No censoring.** At `delta = 1` the tilt factor is 1, and the shipped
  `phi = mbar_1 + sum_t W_t {Z_{t+1} - m_t(A_t)} + sum_t W_{t-1} {m_t(A_t) - mbar_t}`
  telescopes to `Y`.
- **With censoring.** `W_t = W_{t-1} 1{C_t = 1}/omega_t`, so it does not telescope. `phi` is then
  an augmented inverse-censoring-weighted mean.
  - It reads `omega_hat` and every `m_t`.
  - It reads `pi_hat` too, through `mbar_t = sum_a pi_hat(a | H) m_t(a)`.

So on a censored fit at `delta = 1`, refusing drift, the gap and the swaps refuses well-posed
checks that have something to measure. The line "no bearing on the estimate" would also be false
for the mechanism readings. LC censors about 213 of 1,000 units. T1's witness ("drift's `Delta`
at `delta = 1` is exactly 0") would fail on any censored design.

A second problem: the ladder at `delta = 1` is refused with "no refit can move it". Subsampling
does move a sample mean. The ladder reads the SE of a mean of `Y`, which reads no nuisance, but
that is a different reason from the one the text gives.

**Fix.**

- Restrict R-C11 to IPSI fits with no estimated censoring or competing factor. That means no
  censoring nodes, or every one in `no_censoring_nodes` or `known_censoring_nodes`, and the same
  for competing.
- On censored fits at `delta = 1`, run every check. The readings say that only the censoring
  mechanism and the regressions enter, with the propensity entering only through `mbar_t`.
- Fix the ladder text, or let the ladder run (it is harmless).
- T1: put the `Delta = 0` witness on an uncensored design, and add the censored `delta = 1` case
  (nonzero drift).
- Mark the `delta = 1` [derivation] in section 0 as "uncensored".

### M-new-2 (major). The demotion rule is pilot-triggered for level gates; raise counts instead

The coordinator asked whether demotion after the pilot is defensible or whether counts should
rise. Counts should rise.

**Failure.**

- **The rule.** 5.3 prints gates, lowest pass probability first, when the *pilot-based* product
  is below 0.95. Under the pessimistic column that means G8, then G4s.
- **What the trigger is.** For a level gate, the pilot reading that lowers its predicted pass
  probability is the same evidence the gate exists to catch: a family level above 0.05. Demoting
  on that reading removes a gate because it may fail. That is the "dropping cells" pattern
  `guide/studies.md` (Red cells) forbids, applied one step early.
- **What the column measures.** C1's m10 asked for a pessimistic column. Rev C2 uses it to
  compute probabilities at 0.06. At 0.06 the tool is *mildly defective* by the gate's own
  standard, so that figure is the chance of missing a defect, not the chance of a false red.
  The fault is in how m10 was written: it conflated a tolerance question with a pass probability.
- **The cost.** Both gates are nearly free to enlarge.
  - G8 reads 1,000 oracle data sets on true ratios, with no fits.
  - G4s reads P-ok-SDR, a GLM `SDR` at about 0.1 s per fit, so 800 more fits cost under 0.03
    CPU-h.

**Fix (statistical merit over cost).** Declare a tolerance and size the gates to it now, with no
pilot-triggered demotion of level gates.

- **G8.** Use 4,000 oracle data sets, with a cap of **243 of 4,000**, a declared family-level
  tolerance of about 0.06 (`binom`):
  - P(pass) is 0.9989 at 0.05 and 0.947 at 0.055;
  - the gate has power 0.40 at 0.06 and 0.86 at 0.065.
- **G4s.** Use 1,000 P-ok-SDR data sets, with a cap set the same way (for example 71 of 1,000,
  which gives P(pass) = 0.999 at 0.05).
- **The family table** then reports pass probabilities at the nominal rate of a correct tool (the
  design figure), plus each level gate's power at 0.065 (the defect it can see). Drop the
  "pessimistic 0.06" product.
- **Demotion.** Keep it only for G10, whose uncertainty is a separation power, not a level, and
  which has its own declared rule.
- **G4s on a GLM pipeline.** By M1's own argument, G4s on a cross-fitted GLM `SDR` is close to a
  conservative corner. Its anti-conservative risk comes only from heavy transform tails. Add
  `SDR` with the small Super Learner (2.3 s per fit, 200 fits, about 0.13 CPU-h) as a printed
  line, or as the G4s pipeline if the pilot shows the GLM one never flags.

**On G10's 0.99 floor.** It is acceptable. Raising the floor only makes printing likelier, and
that is the honest outcome when C4's power is uncertain. Raising C4's counts would cost about
12 CPU-h per 100 P-ok-SL data sets, and this review does not ask for it.

### m-new-1 (minor). Redraw cost on the default call

`checks=None` runs the history test on every longitudinal fit. At `n = 10^5` with a monthly panel
(`k` about 40 with censoring, a basis of a few hundred columns), `M + 1 = 16,000` projections per
node cost on the order of `10^12` to `10^13` flops per node: hours. Chunking bounds memory, not
time.

**Fix:** use a sequential Monte Carlo p-value (Besag and Clifford 1991). It stops once `h`
redraws exceed `S`, and so stays valid at a cost proportional to `h / p`. Nodes far from
significance then stop after a few hundred draws, and only near-significant nodes run to `M`.
Alternatively, have `plan_only` print an estimated time and warn above a declared bound. The
source would need a local read before it is cited.

### m-new-2 (minor). Say what G3a and G4a are

The caps are the smallest counts with Jeffreys predictive `P >= 0.995` from 40 pilot data sets.
They therefore pass with probability about 0.995 *by construction*, unless the run differs from
the pilot. That makes them reproducibility guards, not bounds on false flags. With a pilot of,
say, 8 of 40, `c3` comes out near 75 of 200.

**Fix:**

- say this in 5.3;
- keep the docs' quoted figure as P-gSL's measured rate with its interval, never "the cap";
- note that G3a and G4a add little evidence to the family, whose validation of the history test
  rests on G1, G2, K1 and K2.

### m-new-3 (minor). G2's pass probability depends on P-gSL's unknown rate

G2 now requires P-gdrop's lower bound to exceed P-gSL's upper bound. 5.3 lists G2 at "about 1.00
from the probes", but no probe has measured P-gSL. **Fix:** have the design test compute G2's
predictive pass probability from the pilot's P-gdrop and P-gSL posteriors, with the same
treatment for G5 against P-ok-SL. They enter the family at those figures.

### m-new-4 (minor). R-C11's reason code

`INVALID_DECLARATION` labels the user's declaration as wrong, and an estimand at `delta = 1` is a
legitimate declaration. The refusal is a check with nothing to read on this fit. **Fix:** check
how Part A and Part B code the analogous "check has nothing to read" statuses. For example, a
known mechanism's omission is reported as an omission, not a raise. Use that form, a check status
with omission text, rather than a `Refusal` reason that implies user error.

### Nits

- **n-new-1.** 2.3 gives IPSI's node regressions the SDR wording. Kennedy's Lemma 5 term
  `m*_t - mbar_t` is a regression-only error against the estimated next stage, which matches.
  But Theorem 3's assumption 4 is written with the total `sup ||mhat - m||`. Name Lemma 5 in the
  IPSI text, not assumption 4.
- **n-new-2.** T4(e) ("the node-1 slope moves away from 1") needs a declared margin and seed
  rule, for example `|slope - 1| > 3` empirical SD over 20 seeds, so that it is a witness and not
  an eyeball.
- **n-new-3.** T4(c) pins the conservative gap (SE at least twice the empirical SD). A future
  cross-fit-aware SE would fail it. Say in the test that it is a direction witness to be updated
  with such a change, not an invariant.

## The X132 note

The note in `rows/X132/scope.md` is accurate and pending Eric, as it should be. One point should
be added there now:

- X132's inverse-weighted moments use a sandwich reference, not the redraw null.
- Placing them "inside that family" means one Bonferroni budget across two reference types.
  That is valid, but X132's plan must state it.

## Budget

About 50 CPU-h plus an 8 CPU-h pilot, checked against 5.5.

- **P-gSL.** Its direct simulation at about 4.5 s per draw over 2,000 draws is 2.5 CPU-h, which
  matches the stated +2.5 in the 13 CPU-h line.
- **Redraws.** The 2,400 redraws at `n = 1000` with about 30 basis columns are seconds per data
  set.
- **M-new-2.** Its fix adds under 0.3 CPU-h.

The total stays at about 50, with cloud placement on four shards.
