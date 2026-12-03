# X130 Part D: plan review D2

**Verdict: not ready for a plans PR.** Two blocking findings (M) and seven minor ones (m) stand
between this revision and a PR. Both blocking findings are small edits. After them, the plan can
go to a plans PR without a further full review: a check of the touched lines is enough.

- **Read:** `rows/X130/plan-D.md` rev D2 at plans commit `17d33580` (branch
  `claude/project-thread-vt4nh2-d`, which merged plans main `6d181029`), with
  `rows/X130/sources-D.md`.
- **Scripts:** `rows/X130/part-d-checks/`.
- **Code:** cleverly-tmle `628f4134`, in a temporary worktree deleted afterwards.
- **Remediation:** every finding of review D1 is addressed. Two D1-era statements need a further
  change: the design II ladder text, where D1's own recommendation was wrong (m2), and the
  two-phase ladder reference (M2).

## 1. The D1 findings

| D1 | fixed? | check |
| --- | --- | --- |
| M1 level gates bypass wiring | yes | the oracle learners are fitted through the estimators and read through `learners()` (5.2); T4(b) checks it array for array |
| M2 adaptive labels | yes | the measured `‖f̂ − f‖` rule is declared, with its fallback for G2, G6 and G10 (5.2) |
| M3 CS ladder evidence | yes | the registered 0.080–0.095 is cited; `flagged=None` at every rung; C-S3 added |
| M4 stratified thinning | yes | nested stratified rule (2.4), strata per design (1.2.7); trial and external rows are strata for ATMLE; T3 mutation on a 2-PSU BRR witness |
| M5 R-D9 vs 2.7 | yes, with new issues | ladder on two-phase and design I. See M2 (two-phase reference) and m2 (design II text) |
| M6 R-D8 | yes | withdrawn; guard refusals counted as failures |
| M7 EP | yes | routes to `EPFit.nuisance_fit`; first line exact |
| M8 ATMLE | yes | frozen working-model refit (3.5, T7) |
| m1 – m11 | yes | each placed as in the remediation table. Verified in code: `fit_treatment` computes per-cap out-of-fold `p1` and the engine discards it (`survival/longitudinal.py:1052-1067`); `TX` is the engine-built design (`_longitudinal_nuisance.py:14-20`), so the per-visit window is a declared window, not the learner's inputs |
| X132 note (m10) | yes | `rows/X132/scope.md` changed in plans commit `c1935929` |
| n1 – n5 | yes | n2: K1–K6 now carry a pilot stop |

## 2. The source-derived items

### 2a. HRvdLD: C2 gains `‖ĝ − g‖·‖q̂ − q‖`, and C4 is replaced by `‖ĝ − g‖² = o_P(n^-1/2)`. Verified, with one wording point

**Enumeration rerun.** At cleverly-tmle `628f4134`:
`PYTHONPATH=src python part-d-checks/hejazi_lemma_s2.py tests/discrete_law_mediation.py`

```
cells 64 blocks ((1.0, 1), (0.5, 1), (0.5, 2), (2.0, 1), (2.0, 2))
psi1 fifth sign minus  max |closed - enumeration| = 1.381e-16
psi1 typeset           max |closed - enumeration| = 7.393e-03
psi2 s term minus + g*b term  max = 7.980e-17
psi2 typeset           max = 1.087e-02
```

`diaz_correction.py` gives a correction error of 1.5e-16 and a typeset error of 7.5e-3. So the
corrected Lemma S2 (both fixes in `psi2`) matches the exact one-step remainder on all 64
misspecification cells.

**C2.**

- The corrected `psi2` holds `−∫{(g/g1)s1 − s}(b1 − b) g_d1`.
- That splits as `(g/g1)(s1 − s)(b1 − b)`, which C2 covers through `‖b̂ − b‖‖ŝ − s‖`, plus
  `(g/g1 − 1) s (b1 − b)`.
- The second piece is a first-order product of the `g` and `b` errors (paper's `b`, cleverly's
  `q`). Cauchy-Schwarz bounds it by `‖ĝ − g‖‖q̂ − q‖` when `s` and `1/g1` are bounded, and C1
  already assumes that.
- So C2 must carry `‖ĝ − g‖·‖q̂ − q‖`. **Correct.**

**C4.**

- The only terms of `psi1` and `psi2` in `g` alone are the two `(c1 − c)` terms.
- `c1 − c` is a bounded multiple of the linear functional `∫ e^{δa}(g1 − g) dκ`.
- So both terms are products of two linear functionals of `g1 − g`: a square, and a product
  with the `ubar1`-weighted (or `q2`-weighted) functional.
- Each is at most a constant times `‖ĝ − g‖²`, so the replacement is **sufficient**.
- It is not necessary. The paper evidently meant the weaker
  `P{∫ e^{δa}(ĝ − g) dκ}² = o_P(n^-1/2)` and dropped the weight. As printed, `∫(ĝ − g) dκ = 0`
  identically, as `sources-D` says.
- **Wording:** docs should say "a sufficient condition in place of C4", not "the condition".

**Scope of the check.**

- The enumeration is binary `A` with the exponential tilt only. The MTP Condition 6 claim is
  derived by the "analogous" proof, not enumerated, and the plan labels it so. My algebra agrees:
  the `(g/g1 − 1) s (b1 − b)` term survives when both `g` and `b` are wrong.
- The enumerated truth is `P_0 D(η_1) − θ_0` computed with cleverly's own `ipsi_eif`
  (`tests/discrete_law_mediation.py:904-919`). The check therefore confirms the corrected lemma
  against the shipped influence function. It is strong evidence for both, not an independent
  derivation of either.

### 2b. Design I per-stratum ladder reference `q0²V1(1/m1 − 1/n1) + (1−q0)²V0(1/m0 − 1/n0)`, without the external-prevalence term. Verified, with two precision points

**Derivation.**

- Under design I the estimate is, to first order, `q0·mean_cases(D1) + (1 − q0)·mean_controls(D0)`.
  This uses van der Laan (2008) Definition 1: weight `q0` per case and `(1 − q0)/J` per control,
  with `n0 = J n1`. The variance is centred within the outcome strata, as `two_phase.py:29-33`
  states.
- Within-stratum SRSWOR to `m1`, `m0`, with `J` recomputed from the kept counts, keeps exactly
  this form on the subsample.
- For a linear statistic, `Var(mean_m − mean_n | sample) = S²(1/m − 1/n)` exactly, where `S²`
  has the `n − 1` denominator. This gives the formula.

**Prevalence term.**

- `ψ` is linear in `q0`, so `ψ_s(q̂0) − ψ_n(q̂0) = q̂0 Δ1 + (1 − q̂0) Δ0`.
- `q̂0` enters only through a coefficient: `(q̂0 − q0)·Δ` is `O_P(N^-1/2 m^-1/2)`, second order.
- Leaving out `σ² a0 a0'` is right.

**Precision 1.** State that `V1` and `V0` use the `n_s − 1` denominator, which is Part A's
`n/(n − 1)` factor. T9 asserts the formula to 1e-12, so the definition must be fixed.

**Precision 2.** T9's generic witness ("an SE scaled by 0.8 moves `rho` by exactly 1.25 on
each") cannot hold for design I as written:

- design I's reference is built from `V1` and `V0`, not from the reported SE;
- with an estimated `q0` the reported SE also carries the `a0` term.

Fix: for design I, scale the stratum-centred influence contributions, or `V1` and `V0`, in the
witness, and assert 1.25 on that. See m3.

### 2c. Is that reference conservative for proportional stratified thinning?

**For design I, no question arises.** The per-stratum reference is the exact first-order
variance of within-stratum subsampling.

**For two-phase, the plan's claim is true only on one side.** 1.2.7 and 2.5 pair stratified
subsampling with the pooled reference `σ²(1/m − 1/n)` and call it conservative.

**The algebra.**

- Proportional stratified SRSWOR at fraction `f` gives
  `Var(mean_s − mean_n) = (1/f − 1)/n · Σ W_h S_h²`. That is the within-stratum variance only.
- The pooled reference is `(1/f − 1)/n · S²`, with
  `S² = Σ W_h S_h² + Σ W_h(μ_h − μ)²`.
- Under the two-phase model, `E[D | V] = E[C/π D^F | V] − E[(C/π − 1)G | V] = G(V)`. So the
  between-stratum part is the variance of `G` across the phase-two strata. That is large exactly
  when the strata matter, for example in case-cohort designs where `V` holds `Y`.

**Consequence.** On a valid fit the scatter falls short of the reference, and `rho < 1`
systematically. Upward ("SE too short") rejections become conservative. Downward rejections
become false "SE too long" readings, and Part B's B3 S3 made downward rejections a reading users
act on. Toy case: two equal strata with IF means ±1 and within-variance 1 give
`S² = 2` against a within-variance of 1, so a valid fit reads `rho ≈ 0.71`. **This is M2.**

### 2d. Two-phase thinning keeps `C = 0` units. Correct, and necessary

- The i.i.d. unit of the sampling model is the cohort member, `O = (V, C, C X)` (Hejazi et al.
  2021, sec. 2.3; Rose and van der Laan 2011, sec. 3).
- Thinning without the `C = 0` members changes both the law of `V` and the phase-two fraction, so
  `π` and `G` change.
- Refitting a fitted `π(V)` on the thinned cohort and keeping a declared one are both right.
- The per-stratum positivity failure counted as a failed refit is right.
- The T3 mutation can fail.

### 2e. Matched designs keep or drop whole sets. Correct

- In design II the experimental unit is the case with its `J` matched controls, and the `n` sets
  are i.i.d. (van der Laan 2008, pp. 3-4).
- Whole-set thinning keeps `J` and `q0(1 | m)`. Within-set thinning would change `J` and can
  leave a set with no control.
- The rule is correct for drift. It also makes the design II ladder well-posed (m2).

### Other tagged items, briefly

- **REvdL uniformity.** The (VI.16) norms are integrals of non-negative terms over `[0, t]`, so
  the bound at `τ` dominates every `t ≤ τ`. Plausible; not checked against the supplement page.
- **`v`'s pooled-coefficient leakage.** Correct as a first-order note.

## 3. Family pass probability and budget

### M1 (blocking). The family product is 0.9425, not 0.951: the declared design fails its own ≥ 0.95 rule

Command:

```
python3 -c "print(0.993**3*0.995**3*0.999**3*0.99**2)"
```

prints `0.94251`.

**Failure.**

- With G9 printed the product is 0.9520. The "0.961" the plan gives is the product with G4 and
  G9 both printed.
- The plan computes G2, G6 and G10 at "about 0.999 each from the probes". No probe covers G10
  (P-gdrop-L1). At 0.99 each the all-in product is 0.917.
- The 5.3 rule would make the pilot a stop before any reading.

**Fix.** The level gates are wiring gates (5.3's own framing), so widening them costs no
relevant power:

| band | pass probability | power at 0.065 | power at 0.035 |
| --- | --- | --- | --- |
| `[33, 69]` | 0.9929 | 0.278 | 0.342 |
| `[31, 71]` | 0.9972 | 0.201 | 0.222 |

Set G1, G5 and G8 to `[31, 71]` and the guards G3a, G7a and G11a to 0.999 predictive. The product
is then `0.9972³ × 0.999³ × 0.999³ × 0.99² ≈ 0.966` with every gate in. Recompute G10 from the
pilot, and correct the table and the "0.961" sentence.

### Budget

**The 105 CPU-h main run holds.** My line-by-line recomputation gives 105.1:

| line | CPU-h |
| --- | --- |
| direct simulations | 10.3 |
| C-M1 | 0.8 |
| C-M2 | 3.4 |
| P-bSL ladder | 22.2 |
| C-M3 | 0.9 |
| C-S1 | 1.8 |
| C-S2 | 4.3 |
| C-S3 | 59.8 |
| C-P1 | 0.6 |
| smoke | 1 |

The risk is C-S3. If candidate (i) wins (in sample, default libraries at 5.2–7.8 s), C-S3 alone
is about 79 CPU-h (`200 × 121 × (3.9 + 7.8) s`). The ±half band covers that.

**The pilot is about 20 CPU-h, not 9** (m1). Computed from 5.4's counts and 5.5's rates:

| pilot item | CPU-h |
| --- | --- |
| C-S3 rung, 40 × 121 × (3.9 + 5) s | 12.0 |
| C-M2 rung with P-bSL, 40 × 121 × (0.32 + 0.18 + 3.3) s | 5.1 |
| direct simulations at `R = 200` | 2.5 |
| C-M1, C-S1, C-P1 | 0.9 |
| **total** | **20.5** |

## 4. Can each control show its failure?

**Level gates G1, G5, G8: yes.** They now see `learners()`' extraction (M1 of D1). Power about
1 against wrong column, bounded values or wrong window.

**Detection gates G2, G6, G10: yes.** They fail if the detection drops below 172 of 200. When the
comparison falls back to P-ok, the CP separation can fail only through the detection side, which
the plan states.

**K1–K4: yes.**

- K1 read 0/20 in the D1 probe.
- K3 is saturated: `X1` and `X2` are dummies of a three-level factor, so any basis in them is
  spanned by the logistic fit.
- K2 and K4 use the intercept basis on cross-fitted mechanisms, which are calibrated in the
  large.

**K5: not established (m4).**

- P-gdrop-L1 is a pairwise-interaction logistic without `W1`. Marginalizing `W1` out of L1's `g`
  leaves a non-logistic shape in the remaining covariates. The additive-spline own-input basis
  may detect it at `n = 1000`, which would make "K5 fails G10" false for a reason unrelated to the
  tool.
- The pilot stop catches it. The plan does not declare the response, for example swapping in a
  window the reduced model saturates. Since it is pre-declaration, declare the response now.

**G9: the P-se-CS selection has a winner's curse (m5).**

- The smallest of three `R = 200` SE ratios below 0.90 is biased down. At `R = 200` the SD of an
  SD-ratio estimate is about 5%.
- Declare that G9 gates only if the chosen candidate's `R = 1000` entry keeps its SE-ratio upper
  99% bound below 1; otherwise G9 is printed.
- Candidate (ii), a 1-NN propensity, mostly inflates the variance through the weight floor, so it
  is unlikely to be the SE-short side.

**G4: the pilot gating rule handles it,** as in Part C.

**T-series mutations (T3, T7, T9 design I, T4(a), T4(f)): each can fail,** subject to m3 on T9.

## Findings

### M1 (blocking). The family product is 0.9425 < 0.95

See section 3.

### M2 (blocking). The two-phase ladder reference is anti-conservative downward under stratified subsampling

See 2c.

Fix, either of:

- read two-phase against the per-stratum reference `Σ_h W_h² S_h² (1/m_h − 1/n_h)`, from the
  influence curve's within-stratum variances, as design I does; or
- subsample the ladder (not drift) independently of the strata, the read's own rule with its exact
  reference. The 0.7 rung does not empty strata, which was M4's concern for drift at share 1/4.

Either way, replace "conservative" in 1.2.7 and add a T9 witness: a two-stratum design with
unequal IF means on which the pooled reference fails.

### m1. The pilot costs about 20 CPU-h, not 9

The C-S3 and P-bSL rungs dominate. Correct 5.4 and 5.5 and the plan's opening.

### m2. R-D9's design II text is untrue

**Evidence.** The matched sets are the source's i.i.d. units (van der Laan 2008, pp. 3-4). The
fit's variance is already the cluster variance over sets (`two_phase.py:29-33`). Whole-set
subsampling is therefore Part A's clustered ladder. "X130 has not shown" understates what the
source gives. D1 recommended keeping this refusal; that recommendation was too cautious.

**Fix.** Run the design II ladder as a clustered reading with sets as units, or reword R-D9 to
refuse only the replicate-weight case.

### m3. Pin the design I reference definitions

Give `V1` and `V0` the `n_s − 1` denominator, and make the T9 scaling witness scale the stratum
components, not the reported SE (2b).

### m4. Declare K5's pilot-failure response

See section 4.

### m5. Declare G9's entry condition for the chosen P-se-CS

See section 4.

### m6. Call `‖ĝ − g‖²` "sufficient" in place of C4

State the sufficiency in 2.1 and in the `mediation.md` text (2a). Note that the enumeration
checks against cleverly's own `ipsi_eif`.

### m7. The `max(1, round(share × n_s))` floor over-weights tiny strata

At small shares it keeps one unit of a stratum whose proportional count rounds to 0. That shifts
the weighted training law of `V`. Either report the distortion (strata kept at the floor) in the
reading, or treat such a stratum as too small for the share and count it as a failed refit, as
the positivity rule does.

## Readiness

After M1 and M2, and preferably m1 to m7, which are all text or rule edits, the revision is ready
for a plans PR. No further full review is needed; a check of the touched lines is enough.

## Check of rev D3

Plans commit `097efc2d`. I read only `git diff 4ef78338..097efc2d -- rows/X130/plan-D.md` and the
new `d-probe/l1_history.py` with its `results.json` entry.

**Verdict: ready for a plans PR after one edit,** the 2-PSU rounding conflict under m7 below.
Every other D2 finding is fixed.

### M1: fixed

- **Product with every gate in.** `0.9972³ × 0.999³ × 0.999³ × 0.99²` = 0.9661.
- **Other gate settings.** With G9 printed the product is 0.9758; with G4 and G9 printed, 0.9857.
- **Level band.** `[31, 71]` of 1,000 passes with probability 0.99718 at 0.05.
- **Probe-only figure.** The plan's 0.952 comes from these uniform-prior predictives of at least
  172 of 200, computed with `scipy.stats.betabinom.sf(171, 200, 1 + k, 1 + n − k)`:

  | gate | probe count | predictive |
  | --- | --- | --- |
  | G2 | 40 of 40 | 0.9969 |
  | G6 | 30 of 30 | 0.9886 |
  | G10 | 40 of 40 | 0.9969 |

  Product with these: 0.9521. Confirmed. Jeffreys priors give higher figures: 0.9992 and 0.9968.

### G10: backed by the new probe

`l1_history.py` takes these from the Part C branch: `COVARIATES = ("W1", "W2", "W3", "W4", "B1",
"B2")` at `1fa0486e:tests/studies/_learner_assessment_laws.py:48`, and `_interactions` (`:190`).

- `DropW1` drops column 0, which is `W1`. The indicator flags mark `B1` and `B2`.
- The fits go through Part A's `law.fit` and read the stored out-of-fold propensity.
- `M + 1 = 400`. Seeds are 9,700,000 + i, outside every earlier stream.

Results:

| pipeline and window | flagged |
| --- | --- |
| P-gdrop-L1, full window (G10) | 40 of 40 |
| P-gdrop-L1, own-input window (K5) | 0 of 40 |
| P-ok-L1, both windows | 0 of 40 |

So G10's detection has a probe behind it, and K5 can fail as declared.

### M2: fixed

- **Reference.** The two-phase ladder now subsamples within the phase-two strata. It reads against
  `Σ_h W_h² S_h² (1/m_h − 1/n_h)`, at the realized `m_h`, with `n_h − 1` denominators and
  `W_h = n_h / n`.
- **Withdrawn claim.** "Conservative" is gone.
- **T9 witness.** The two-stratum witness has IF means ±1, unit within-stratum variance and unequal
  sizes. Its pooled-reference mutation reads about 0.71 and fails, so the control can fail.
- **Nit.** "Exact for a linear statistic whatever the rounding" holds for design I, whose stratum
  weights are fixed at `q0` and `1 − q0`. It does not quite hold for two-phase. That subsample's
  estimate weights its strata by `m_h / m`, not `n_h / n`, so rounding adds a shift of
  `Σ (m_h/m − n_h/n) Ȳ_h`. The shift is `O(1/m)` and negligible against the `O(m^-1/2)` spread.
  Say "exact to first order, up to an `O(1/m)` rounding shift", or use `m_h / m` in the witness.
  Optional.

### m1 to m7

| item | status |
| --- | --- |
| m1, pilot cost | fixed: 20.5 CPU-h, itemized |
| m2, design II | fixed: Part A's clustered ladder over matched sets, with `σ²` the cluster variance over sets; R-D9 now covers replicate weights only |
| m3, design I definitions | fixed: `n_s − 1` denominators; the scaling witness scales the stratum-centred contributions; pooled, `a0`-term and `n_s`-denominator mutations |
| m4, K5 | fixed: K5' and the stop rule declared, and the probe reads K5 0 of 40 |
| m5, G9 | fixed: G9 gates only on an `R = 1000` entry whose SE-ratio upper 99% bound is below 1, read before any C-S3 row |
| m6, C4 | fixed: "a sufficient condition", and the enumeration's dependence on `ipsi_eif` stated |
| m7, floor | fixed as written, but it creates the conflict below |

### Remaining edit (required before the PR): the 2-PSU rounding conflict under m7

**The conflict.**

- Rev D3 keeps `round(share * n_s)` units per stratum with no floor. A share that empties a
  non-empty stratum is a failed refit.
- On a BRR or Fay design (2 PSUs per stratum), drift's share 1/4 gives `round(0.5)`. In Python
  that is 0 (`python3 -c "print(round(0.5))"` prints `0`). Every stratum is emptied, so every
  share-1/4 refit fails.
- T3, unchanged at `plan-D.md:706`, still asserts that the stratified rule "never" empties a stratum
  at share 1/4 on its 2-PSU BRR witness. That assertion now contradicts the rule.

**Fix.** Two edits:

1. **Rounding.** State the rounding convention. Banker's rounding is wrong here: round half up, or
   floor, and say which.
2. **Preflight.** Add a preflight. If `round(share * n_s) = 0` for some stratum with `n_s > 0` (or
   positivity fails deterministically), drift omits that share before any refit. The omission
   names the strata, for example: "share 1/4 keeps no PSU of a 2-PSU stratum; drift reads share 1/2
   only". It then does not run 80 refits that all fail.

Rewrite T3's M4 witness to match. Under half-up, all 2-PSU strata keep one PSU at share 1/4. That
is an effective share of 1/2, equal across strata, and the reading must report the realized share.
Under floor, the share is omitted. Assert whichever is declared, and keep the Bernoulli mutation:
global keys empty some strata at random.
