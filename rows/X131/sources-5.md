# X131 sources 5: the discrete-time rescaling theorem

Local research session on Eric's machine, 2026-12-07, for `plan-C.md` section 2.1.
**[derivation]** marks this session's own reasoning.

**Read:** Haslinger, Pipa and Brown (2010), "Discrete time rescaling theorem…", *Neural Comput.*
22(10):2477-2506, doi:10.1162/NECO_a_00015, as the **author manuscript** PMC2932849 (whole text,
appendices and footnotes). Page numbers below are the manuscript's; the typeset journal pages were
not seen. Section and equation numbers are the paper's.

## Answers

1. The theorem is stated (§2.4) and covers **a clock that fires**. Its randomization is the
   randomized probability integral transform.
2. **Censoring, and stopping by another process, are not treated anywhere.** The paper cannot be
   cited for the plan's stopped-clock case.
3. The hazard may condition on history; time-varying covariates appear as **external** ones.
   Covariates affected by past events, or a general filtration, are not addressed.

## 1. Statement

Setting (§2.4, p. 11): "an underlying continuous time point process λ(t|H_t) is sampled at finite
resolution Δ", the window `(0, T]` cut into bins of width Δ. Spike `i` is in bin `k_i` and the next
in `k_i + L_i`; `p_{k_i+l} = p(k_i + l | H_{k_i+l})` are the discrete conditional spike
probabilities.

**Proposition** (pp. 11-12). With

- (23) `ξ_i = Σ_{l=1}^{L_i−1} q_{k_i+l} + q_{k_i+L_i} δ_i/Δ`
- (24) `q_{k_i+l} = −log(1 − p_{k_i+l})`
- (25) `δ_i = −(Δ/q_{k_i+L_i}) log[1 − r_i (1 − e^{−q_{k_i+L_i}})]`, `r_i` uniform on `[0,1]`

`ξ_i` is exponential with unit rate.

- Proof, eqs. (26)-(34), pp. 12-13: `p = 1 − exp(−∫_bin λ)` (27), so `q` is the bin's integrated
  intensity; the intensity inside the event bin is taken constant (footnote 7: any form would do);
  `δ` then has a truncated exponential law (32)-(34).
- Procedure (eqs. (36)-(39), p. 14): `y_i = 1 − e^{−ξ_i}` (39) is uniform if the model is right;
  compare by a Kolmogorov-Smirnov or "differential KS" plot with bounds `±1.36/√N`.
- **Independence** of the `ξ_i`: Appendix A, eqs. (45)-(53), pp. 19-20, by factoring the joint
  distribution function through the conditional ones.
- Misprints in the manuscript: the exponents in (26) and in the first line of (27) lack their minus
  sign, and (53) prints `1 − e^{ξ_i}`.

The paper also shows (§2.1, §2.2) that applying the continuous-time sum `Σ p_k` (eq. (8)) to a
discrete model biases the plot even when the model is exactly right, and offers (§2.3) a
simulation-based reference distribution as an alternative to the correction.

**[derivation] It is the randomized PIT.** Put `F(n) = 1 − Π_{l≤n} (1 − p_{k_i+l})`. From (25),
`e^{−q δ/Δ} = 1 − r p`, so

    y_i = F(L_i − 1) + r_i [F(L_i) − F(L_i − 1)],

Czado's randomized PIT, which `plan-C.md` 2.1 writes. Its uniformity follows from the discrete
conditional probabilities alone; the underlying continuous process is a device of the paper's
proof, not a condition the identity needs. The interval for spike `i + 1` starts at the bin after
spike `i`.

## 2. Censoring and stopping

**Nothing.** There is no censored interval, no unfinished last interval at `T`, and no second
process that can end observation; the words do not appear. Only intervals that end in a spike are
rescaled.

**[derivation]** Two consequences for the citation:

- `plan-C.md` 2.1's stopped clock, `U` uniform on `[1 − e^{−M_s}, 1]`, is the plan's own result.
  This paper neither states nor contradicts it.
- Rescaling only the completed intervals of a fixed window favours short ones. The paper does not
  discuss this; with one event per unit and many units, as in the plan, dropping unfinished clocks
  would be a plain selection bias.

## 3. History and covariates

- §2, p. 3: `λ(t | H_t)` is a "temporally varying and history dependent spike probability";
  conditioning on the previous **spiking** history is "always implied".
- Footnote 6 (in §2.3): "Most generally" the intensity is `λ(x(t_k) | H(t_k))` with `x` the
  "time varying **external** covariates" and `H` the spiking history. The simulation procedure keeps
  `x` fixed across simulated trains.
- The applied GLM (§3.2, eq. (43)) has stimulus covariates and spike-history indicators, logit
  link, 1 ms bins. §4 and footnote 9: any model of the discrete spike probability may be tested.
- Not addressed: random covariates, covariates that respond to past events, predictability, or
  conditioning sets other than the process's own history plus external inputs.
- **[derivation]** The display above holds whenever each `p` is the event probability given a
  filtration that holds the clock's past and whatever is measured before that step, which is
  `plan-C.md` 2.1's condition. That general statement is the plan's, not the paper's. The §2.3
  simulation route would not carry over to internal covariates, since it holds `x` fixed.

## What to cite it for

| claim | cite? |
| --- | --- |
| a discrete hazard's cumulative sum must be `Σ −log(1 − λ)`, randomized within the event step, to give a unit exponential | yes: §2.4, eqs. (23)-(25), (39) |
| independence of the rescaled values across successive events | yes: Appendix A |
| the stopped or censored clock | no |
| internal time-varying covariates or a general filtration | no; external covariates only (footnote 6) |
