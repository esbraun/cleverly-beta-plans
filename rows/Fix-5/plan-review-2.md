# Fix-5 plan review 2 (rev 2, plans `aa63e5e`)

**Verdict: amend, then implement.** Rev 2 answers rev 1's blocker with the right correction. The
change-of-measure lemma and the full-form recursion check out term by term, and the probe numbers
reproduce. Two things still stop implementation from starting. First, the consistency argument
needs a variance learner that converges, and the declared one has fixed capacity. Second, the gates
that would license `wald_policy` and close `mtp-pricing-calibration` cannot fail when the interval
is too wide, and they accept coverage down to about 0.935. Both have cheap fixes, listed below.

Counts: 2 blocker, 4 major, 4 minor, 0 nit.

Reviewer: Opus, 2026-11-12. Code at cleverly-tmle `1136744`. Commands ran from
`/home/user/cleverly-tmle` with `.venv/bin/python`. `P=/home/user/cleverly-beta-plans/rows/Fix-5/probes`.

## Rev 1 findings

| rev 1 finding | status in rev 2 |
| --- | --- |
| B1: correction rejected without a probe | **resolved in substance.** Probe 5 was run, Tran et al. was read first-hand (sources.md), and the false refusal text is gone. New issues in the replacement are findings 1, 3 and 4 below |
| M2: "unbiased on average" overstated | **resolved for the text.** The rows were added and the reading restated. The disagreement itself is not settled (finding 7) |
| M3: G39 `tau5` relabelled | **resolved.** The default Wald kind stays experimental, and open question 5 goes to Eric with the facts |
| M4: classifier twin and `G24` | **resolved.** The option's law-B calibration cells run on the density route with the oracle hazard, which is the `G24` and `G10` key, and the twin is cited for `G39.*.tau2` only |
| M5: SDR default pseudo learner | **resolved,** with a power gap in the decision rule (finding 8) |
| m6 to m10 | resolved. One new issue: the warning edit suppresses the warning (finding 9) |

## Verified claims

| claim | verdict |
| --- | --- |
| Probe 5 table (2.6), all 20 rows | **reproduced** with `b1_summarize.py` over the five `b1_*.parquet` files. Examples: pricing LTMLE `ate` d3 0.916 → 0.980, SE ratio 0.931 → 1.214, CV 0.272 → 0.028; d5 1.080; learned 1.336; law B `CorrectOutcome` SDR `ate` 1.041; law B primary 0.990 to 0.999 |
| change-of-measure lemma (3.2) | correct. `E_g[r^k f] = ∫ r^(k-1) f dg^d = E[r(A^d)^(k-1) f(A^d)]`. It needs only `g^d ≪ g` and no invertibility |
| full form (3.2) | correct, and checked term by term. Because `e_t` depends on `A_{t+1}` through `Q^d_{t+1}`, the cross term `E[e_t U_{t+1} \| H_{t+1}] = E[e_t(A_{t+1}) r_{t+1} M_{t+1}(A_{t+1})]` turns, by the lemma with k = 1, into the double-shifted `ẽ_t M_{t+1}(A^d_{t+1})` the plan writes. `σ² = E[(b + U_1)²]` equals `Var D` because `E D(Q_∞, r_0) = 0` under the exact ratio, even with a wrong `Q`. The full form stays valid under a wrong outcome model. The diagonal form does not |
| witness 1 targets 3.1357 and 2.8727 | 1.77077² = 3.1356 and 1.69487² = 2.8726 (review 1 quadrature) |
| controls (6.3): at most 1,684 of 1,800 covered; power 0.9992, 0.9945, 0.9815; floor 1,653 of 1,800 | verified (`binom`, Clopper-Pearson) |
| `sdr_default_pseudo`: at most 554 of 600; 0.957 at 0.904, 0.788 at 0.915 | verified (0.9568 and 0.7876) |
| budget about 63 CPU-hours (6.5) | the lines check out against the stated per-fit times. For example, `tau5` at R = 1,800 is (0.2 + 2.1) s × 3,600 = 2.3 h, and the tails at 118,000 are 22 s × 2,000 = 12 h. Law B is timed only with d3 (0.15 s per variance). Under d5 that becomes about 5 times larger, still small |
| next free ID Fix-9; no T52 to T54, C12 or G55 to G57 | verified (`TRACKER.md:108`); the plan adds a kind only |
| code citations (`_support.py:87, 1224, 1286`; `estimator.py:4100, 5330, 7378-7392`; `influence.py:1349`) | opened; each says what the plan says |

## Findings

### 1. BLOCKER: the declared variance learner does not meet the plan's own consistency condition, so `wald_policy` ships without theory in either direction

**Evidence.**

- 3.3 condition 2 needs each variance regression to converge in L1 under the r-weighted intervened
  law. That is where data are sparsest, because the regressions are fitted at `A_t` and evaluated
  at `A^d_t`.
- The declared learner is `HistGradientBoostingRegressor` with fixed `max_depth` (3 or 5), fixed
  `max_iter` (60 or 200), fixed leaf size and no early stopping (`b1_comvar.py:22-27`, plan 4.2).
  That is a model of bounded capacity, not a consistent nonparametric regression, so `σ̂² → σ̃² ≠ σ²`
  in general.
- Probe 5 shows that bias already: law P reads wide by an amount the learner sets (1.08 to 1.39),
  and 2.6 traces it to smoothing into the low-variance region. On a law whose tail region has
  higher conditional variance, the same smoothing errs narrow. Nothing bounds the sign.

The Slutsky argument holds only for a learner that satisfies condition 2.

**Remediation (either one).**

- (a) Ship `σ̂² = max(σ̂²_IC, σ̂²_pw)`. It is asymptotically valid with no condition on the variance
  learner, since `σ̂²_IC → σ²` and so the maximum converges to at least σ², and it still removes the
  low-SE tail that causes the coupling. On the probe draws:

  | cells | maximum: coverage, lowest quartile, SE ratio | `σ̂_pw` alone: coverage, SE ratio |
  | --- | --- | --- |
  | law B `CorrectOutcome` and primary | 0.947 to 0.980; 0.955 to 0.995; 1.04 to 1.10 | 0.937 to 0.957; 0.97 to 1.04 |
  | law P d5 | 0.982 to 0.986; 0.944 to 0.96; 1.13 to 1.17 | 0.964 to 0.968; 1.08 to 1.11 |

  Command: `python -c` over `$P/b1_*.parquet`, with `se = max(se_com, se_wald)`.
- (b) Make the learner's capacity grow with n (iterations and leaves as declared functions of n),
  and cite, after a first-hand reading, a consistency result for that learner class, for example
  boosting with early stopping.

State the chosen condition in 3.3 and in the contract row of `longitudinal-tmle.md`.

### 2. BLOCKER: no gated clause can fail when the option is too wide, and its coverage floor passes an undercovering interval

**Evidence.**

- The law-P option rows (`policy_variance/pricing_*`, `pricing_learned_*`, `boundaries_*_p4`)
  gate only bias (the estimate, which the option does not change), the 0.90 Clopper-Pearson floor
  and the SE screen of 0.1 to 10 (6.4). A ratio of 1.39 passes the screen.
- The floor at R = 1,800 passes with probability 0.9976 at a true coverage of 0.935, and 0.9744 at
  0.930. So the study cannot tell the option from an interval that undercovers by 1.5 to 2 points.
- The only SE-ratio band is on law B, and a wide reading there is declared "conservative" and
  licensed (6.4).
- 7.3's stated limit, "conservative: SE ratio <reading>", on `G39.*.tau5 wald_policy` therefore
  rests on a number that no gate reads.

The license and the proposed closure of `mtp-pricing-calibration` (open question 6) rest on gates
that pass whether the option is calibrated, 39% wide, or about 0.935 in coverage.

**Remediation.** Before the run, add an SE-ratio clause to every gated option row at the user n,
using the 99% bootstrap interval of the SE ratio:

- a lower end below 0.93 reads red, a defect suspect;
- an upper end above 1.07, with the floor met, reads `conservative`, as declared beforehand;
- otherwise the row passes calibrated.

The 1,800 and 1,000 replications already give that interval a half-width of about 0.04 to 0.06,
and the design test computes the pass probability. Derive the license text from the gated reading.
A tighter coverage floor is not the tool: a 0.93 floor at R = 1,800 passes only 0.82 of the time at
a true coverage of 0.95 (needs 1,702 covered).

### 3. MAJOR: with a learned ratio and a misspecified outcome model, `Var D(Q_∞, r_0)` is not the estimator's asymptotic variance

**Evidence.** 3.3 condition 1 asks for `Q_n → Q_∞` and `r_n → r_0`, and then claims asymptotic
coverage by Slutsky. With an estimated ratio and `Q_∞ ≠ Q_0` (the law-P primary learners are main
terms at nodes 1 to 4), the remainder `Σ P_0[(r_0 − r_n)(Q_0 − Q_∞)]` is first order in
`r_n − r_0`. The estimator's influence curve then gains a ratio-estimation term, which for a
parametric classifier is a projection that typically shrinks the variance. Neither variance
estimates that. This plausibly explains part of the learned route's extra width: the Wald SE ratio
is 0.99 to 1.03 on the learned route against 0.93 to 0.95 on the exact route, and the option reads
1.34 to 1.39 against 1.21 to 1.25.

**Remediation.** State in 3.3 that the coverage claim needs an exact or known ratio, or a
consistent outcome model, when the ratio is learned. Label the `pricing_learned_*` cells as
measuring the option outside that condition, as the default Wald already is. Write the
`G39.*.tau5` learned-route license text accordingly.

### 4. MAJOR: the shipped full form has never been measured, and negative variances have no rule

**Evidence.**

- `b1_comvar.py` computes only the diagonal form (`recursion(..., [x**2 ...], rd, 2)`) and a
  power-one cross term. No `M_t` regression and no `ẽ_t M_{t+1}` term is fitted. Every number in
  2.6 is therefore for an estimator the plan says is "consistent for a different number" under the
  misspecified primary learners, which every pricing and `boundaries_*` cell uses.
- The full form adds squared-loss regressions whose estimates can drive `σ̂²` to zero or below.
  The hybrid variant already went negative on law B SDR draws (2.6, "Hybrid variant").
- Witness 4 checks the full form by quadrature only.

**Remediation.** Run the 6.2 screen and pilots with the full form, and report full against
diagonal on the 400-draw pilots. Declare the rule for `σ̂² ≤ 0` (or below a small floor relative to
`σ̂²_IC`): fall back, refuse with a status, or use the maximum of finding 1(a). Add a witness that a
draw with a negative estimate takes that path.

### 5. MAJOR: the learner screen is tuned on the laws the study then gates

**Evidence.** 6.2 picks d3 or d5 by SE ratio closest to 1 and lowest-quartile coverage, on 400
`diagnostic` draws of `pricing_*_tau5` and `p4_*__policy_variance`. Those are the same laws and
configurations whose fresh-seed cells then gate. The fixed hyperparameters need no new theory,
because the shipped learner is not selected per fit. But the gated readings become in-sample for
the choice, so they overstate calibration on any other law, which is exactly the learner dependence
open question 3 worries about. The screen also accepts SE ratios up to 1.15 while the band is 1.07.

**Remediation.**

- Screen on configurations the study does not gate, for example `tau3`, or law B `p2` and `p3`.
- Or keep the screen and add one gated option cell on a law held out of the screen, declared
  before the screen runs.
- Align the screen's window with finding 2's reading rules.

### 6. MAJOR: consumers that recompute an SE from the influence curve would mix the two variances

**Evidence.** 4.1 keeps the influence curve on the estimate "(diagnostics read it)" and swaps only
the reported σ̂. Contrasts formed after the fit, delta-method transforms, E-values,
`variable_importance` and the refutation tools read SEs or curves of the fit. Under the option
they would report the influence-curve variance beside a policy-weighted interval, or combine the
two. The plan names no such consumer and no test.

**Remediation.** List every consumer that derives a variance from the curve of a longitudinal
estimate. For each, either carry `σ̂` and the covariances (`policy_weighted_variance` already
returns them), or refuse with a `CapabilityError` naming the option. Add one witness per path.

### 7. MINOR: M2 is not settled by 300 draws

**Evidence.** The fresh RMS reads 0.998 to 1.016 with an interval of about ±0.08. The committed
reading is 0.932 (0.880, 0.992) and 0.934 (0.881, 0.996). The intervals overlap, and the fresh
probe ran the same draws for both variances, not the committed seeds. The R = 1,000
`boundaries_*_p4` Wald rows (6.1) are the right test, but they are only "reported".

**Remediation.** Declare the reading before the run. A 99% RMS interval that contains 1 marks the
committed reading as chance. One that excludes 1 confirms the shortfall, and the `G10` and `G24`
Wald notes then quote it.

### 8. MINOR: the default-pseudo-learner cell decides on coverage alone

**Evidence.** The cell has power 0.79 at a true coverage of 0.915 and 0.64 at 0.920. Probe 4's main
signal was SE ratio 0.80, which R = 600 detects easily (99% half-width about 0.08).

**Remediation.** File Fix-9 if either the coverage upper bound is below 0.95 or the SE-ratio
interval lies below 0.93. Declare both before the run.

### 9. MINOR: the warning edit silences a signal and advises the option outside its licensed rows

**Evidence.** Under the option, 4.4 raises no `SparseInfluenceWarning`. But the estimate is still
driven by a few rows, and its skew still costs up to 0.005 at these n. The advice text goes to every
in-sample MTP fit, including routes where `wald_policy` stays experimental (the learned density,
other keys).

**Remediation.** Keep a short warning under the option, for example "the estimate is driven by few
rows; result.diagnostics.influence()". Make the advice say that the option is validated only on the
rows the support label names.

### 10. MINOR: closing `mtp-pricing-calibration` by the option changes the owner's closure criterion

**Evidence.** `roadmap.md:533` closes the owner "when a re-declared five-node `price_down` cell
passes", and that cell is the Wald one. Open question 6 closes it by a different interval, while
the Wald rows stay red and the default stays experimental. That is honest only if it is put to Eric
as a change of criterion, not as a pass.

**Remediation.** Word open question 6 that way, and have the owner text state "closed by the
option; the default Wald rows remain red standing records".

## Answers to the row checks

- **a.** The lemma and the full form are right (see the verified table). The full form is valid
  under a wrong outcome model with an exact ratio. Consistency needs a consistent variance learner
  (finding 1) and, with a learned ratio, a correct `Q` (finding 3). Cross-fitting is refused, which
  is right for now. The probe numbers reproduce, but they are of the diagonal form (finding 4).
- **b.** The cells pass only because no clause reads width (finding 2). The screen is not
  data-adaptive selection needing new theory, because the hyperparameters are fixed in code, but it
  tunes on the gated laws (finding 5). The closure is honest if presented as a criterion change
  (finding 10).
- **c.** The fresh 300 draws do not settle M2. The R = 1,000 rows will, with a declared reading
  (finding 7).
- **d.** Sizes, control power and the budget check out. The default-pseudo-learner cell needs the
  SE-ratio criterion (finding 8). The red-cell readings are declared, except the wide reading on
  law P (finding 2).
- **e.** `wald_policy` and the `G24` note are fine. The warning edit needs finding 9. The consumer
  list is missing (finding 6). No reserved ids are used.
- **f.** Open questions:
  1. Agree.
  2. Agree.
  3. Agree: not the default. Findings 1 and 5 strengthen the case.
  4. Agree.
  5. Keep the default experimental: agree.
  6. Agree, with finding 10's wording and only after finding 2's gates pass.
