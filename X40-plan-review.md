# X40 plan review (rev 1)

**Verdict: amend then implement.** The theory of (a), (c), (e1), (e2) and (f) is sound, and so is (b)
once its absolute-continuity condition is stated in full. One blocker in (b) changes the code design
before step C. The majors are fixed in the plan before step E (M2 to M4) or before the step-J
declaration (M5 to M8).

| severity | count |
| --- | ---: |
| blocker | 1 |
| major | 8 |
| minor | 10 |
| nit | 2 |

Reviewer: adversarial plan review, 2026-10-14. Code read at cleverly-tmle `bb7a0ce` (= origin/main),
X31 branch at `d62c018` (fetched, read with `git show`). Scratch scripts and their logs are in
`reviews/x40/` (`e2_size.py`, `pass_prob.py`, `pilot_size.py`, `lawB.py`, `lawP.py`).
Each number below gives its command and its output.

**Erratum (Williams and Díaz 2025): not read.** Attempts this session:
- `curl https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13155344/fullTextXML` failed with
  `CONNECT tunnel failed, response 403` (the egress proxy rejects `www.ebi.ac.uk`).
- WebFetch of the same Europe PMC REST URL returned HTTP 429, and the tool said not to retry.
- WebFetch of `pmc.ncbi.nlm.nih.gov` returned a reCAPTCHA interstitial.
- The lmtp GitHub repository is not attached to this session: raw files gave 404, and the API
  returned "GitHub access to this repository is not enabled".
- Searches found no arXiv or author copy.

So part (d) and the positivity wording are not checked against the erratum. JASA was re-read
(below), so the JASA locators are checked.

**Díaz et al. (2023), JASA, re-read** through WebFetch of the epiresearch.org PDF that
`docs/references.md:667` names. The page numbers come from the running headers.

| locator | page |
| --- | --- |
| Assumption 1, "If (a_t, h_t) ∈ supp{A_t, H_t} then (d(a_t, h_t), h_t) ∈ supp{A_t, H_t}" | 849 |
| Assumption 2, `U_{A,t} ⊥ U_{L,t+1} \| H_t` | 849 |
| Assumption 3, `U_{A,t} ⊥ (U_{L,t+1}, U_{A,t+1}) \| H_t` | 849 |
| Theorem 1 (i) and (ii) | 849 |
| Section 4, "not pathwise differentiable"; "Efficiency theory in this paper focuses on functions d that do not depend on P" | 850 |
| Theorem 2 (A_t discrete, or A_t continuous with Assumption 4; d does not depend on P) | 851 |
| Theorem 3 | 853 |
| Section 5.4, "the rows in the augmented dataset are not iid" | 855 |

So `docs/references.md:671` (Theorem 3, p. 853) is right, and the plan's p. 852 is wrong (m9).
At τ = 1, Assumption 3 has no `U_{A,t+1}`, so it reduces to Assumption 2. The plan's claim in 2.1
holds.

**Hubbard, Kherad-Pajouh and van der Laan (2016), re-read** through WebFetch of the degruyterbrill
HTML. Theorem 1 asks two things. Each split-specific estimator is asymptotically linear at P_0,
given its parameter-generating sample. The squared L2 norm of each split-specific influence curve
converges to that of a limit that "can still be indexed by the split". The limit variance is
σ² = (1/V) Σ_v σ_v², estimated by (1/V) Σ_v P_n IC²_{v,n}. The remainder order reads "o_P(1/n)"
in the extraction too, which looks like garbled o_P(n^-1/2). The plan's 2.4 reading is correct.

---

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `Shift` cap holds a row at its own dose (`policy.py:181-235`); `_shift_ratio` at 814-833; `_ScaleBranch.ratio` at 850-863 | verified |
| `check_continuous_policy` 1102-1162, `_check_partition` 1165, `_check_monotone` 1180-1255, `_check_ties` 1258-1288; the collapse texts at 1211-1219 and 1282-1287; the `Scale(0)` text at 274-280 | verified (the collapse texts sit at 1208-1215 and 1280-1285) |
| `RiskRatioTilt` refusal at 1150-1154 and `apply=` refusal at 1157-1164 | off by 8 lines: 1142-1146 and 1149-1156 (m9) |
| `_POLICY_DECLARATION` at `policy.py:160-175` | verified |
| `PolicySet.evaluate` 1553-1629; `_continuous_components` 1906-1949; `_warn_outside_support` 2010; `PolicySupport` 2051-2169 (with the `mean_ratio` docstring at 2080-2094); `check_policy_support` 2172-2297 | verified |
| `classifier_ratio` 49-137; folds are over units; the inner `groups=` is the unit code (`density_ratio.py:102,110-111`); copy weights (109) | verified |
| `_resolve_mtp_node` 1071-1106, the call at 1091, the observed-history docstring at 1078-1080; the static-dose refusal at 1135-1140 (`regimen.py`) | verified |
| `preflight_mechanism_support` 754; `preflight_known_mechanisms` and `_refuse_unidentified_regimens` 1014-1206; `_mtp_numerators` 1284; `_continuous_node_ratios` 1313-1386; `preflight_policy_support` 1452 (`sequential.py`) | verified |
| shipped cross-fitted recursion: per-fold untargeted training recursion, held-out stitch, pooled fluctuation (`sequential.py:49-63`) | verified. (e1)'s per-fold validation fluctuation fits this structure, because each fold's held-out block is self-contained under its own map |
| `_refuse_unbounded_cross_fitted_scale` at `estimator.py:3850-3870`, called at 3328; `_scaler` at 3785 | verified. It raises `LongitudinalError`, not `CapabilityError` (m4) |
| `OutcomeScaler.from_outcome` raises on an outcome outside `q_bounds` (`utils/bounds.py:218-225`) | verified |
| `_LONGITUDINAL_MTP_IDENTIFICATION` (`study.py:2653-2682`) holds the joined "One number, two readings" sentence at 2656; the identification switch at 2905-2925; the point `_POLICY_ID` at `targets/builtin.py:222-246`; `Identification` at `targets/base.py:198` | verified |
| `LONGITUDINAL_CLASSIFIER_RATIO` at `validation/longitudinal.py:70`; the stagewise rows at 567-640 | verified |
| `continuous_treatment=` is a sequence of names (`longitudinal/data.py:290, 338, 385-392`) | verified. Point `TMLE.fit` has no `continuous_treatment=`; it takes `treatment_kind=` (`tmle.py:1105`) (m2) |
| X31 `ModelSpec.ratio` at `methods.py:166` on `d62c018`; X31 keeps the `check_continuous_policy` signature (`policy.py:1422` on the branch) | verified |
| `policy-point-mtp` has 27 property cells and `longitudinal-mtp` has 40; the manifest records lmtp 1.5.4, commit f04a2b47..., rocker/r-ver:4.5.2 | verified (`pd.read_csv(...properties.csv)`: 27 and 40; `grep` of the manifest) |
| `lmtp_mtp_adapter.R` handles any node count | verified. `mtp_draws` and `mtp_ratios` loop over `length(trt)`, so τ = 5 needs no new adapter |
| `oracle_bins(n) = ceil(320 (n/2000)^(2/3))` | verified (`tests/studies/oracle_density_bins.py:26-28`) |
| no registered longitudinal study has a continuous outcome | verified for `longitudinal-mtp` and `longitudinal-sdr` (no `q_bounds`). No shipped notebook fits a longitudinal MTP |
| `longitudinal-tmle.md:417-420` says "the default estimated density is untested" | **paraphrase.** The text says the cells "test the targeting with a nearly exact ratio and not the default density" (m9) |
| `docs/references.md:1520-1524` states the erratum's content without a locator | verified: that sentence is unverified |
| Hubbard et al. (2016) is a new reference entry | **already present** at `docs/references.md:1174-1182`, which says the publisher page returned no text. It is now readable (m8) |
| JASA locators: Theorem 1, Assumptions 1 to 3 (p. 849); Section 4 (p. 850) | verified; Theorem 3 is p. 853, not p. 852 |
| the (e2) derivative formula `∂_tΦ = E[W_{1:t-1} g_t(c_t(θ)\|H_t)\|c_t'\|{m_t(θ, H_t) − m_t(c_t(θ), H_t)}]` | **verified numerically**: the analytic value −0.00637 equals a common-random-number finite difference −0.00637 on law P (`e2_size.log`) |
| quantile influence curve, the chain rule, and the point estimate needing no new targeting (2.5) | verified (standard steps). The cross-fitted empirical-process step is incomplete (M3) |
| no part fits a regression on an estimated index (2.2, linear-remainder test) | verified for every part. No finding |

---

## Findings

### B1 (blocker). Part (b): the ratio-existence condition is incomplete, and the shipped branches give wrong ratios at a node with declared atoms

**Evidence.** Section 2.3 says "the ratio r = g^d/g with respect to μ exists iff every a_k that
receives mass has p_k(h) > 0". That condition is necessary, but it is not sufficient. The
plan's own formula lists "the atoms that d keeps at or sends to a_k". Nothing covers a declared
atom that the map sends to a point **outside** the atom set. One example is `Shift(0.5)` or
`Scale(0.9)` on law B' node 2, which has a natural atom at 1. Then P^d has an atom at 1.5 (or 0.9),
where P has no mass. So P^d is not absolutely continuous with respect to P, and no Radon-Nikodym
derivative exists. The case is the mirror image of R-b1, and the plan neither refuses it nor
mentions it. The shipped closed forms then compute nonsense silently:

- `_shift_ratio` (`policy.py:814-833`) returns `density(a − δ) / density(a)`.
- `_ScaleBranch.ratio` (850-863) returns `density(a / c) / (c · density(a))`.

With `MixedDensity.density_at` (the μ-density of 3.1), a row at the non-atom dose `a_k + δ` gets
the mass `p_k` divided by a Lebesgue density. The atom row gets a Lebesgue density divided by
`p_k`. Neither is a ratio of any law. Section 3.1 adds the mixed ratio to `PolicySet.evaluate` and
`_continuous_components`, but not to the `Shift`, `Scale` and `Piecewise` closed forms. So every
plan in S1 except P5 reaches this path if it runs on law B'.

**Remediation.**
1. State the existence condition in full: P^d(·|h) ≪ P(·|h). That means three things:
   - every atom of P^d is a declared atom with p_k(h) > 0;
   - the continuous part of P^d is absolutely continuous with respect to the continuous part of
     P (Assumption 4 on the pieces gives this);
   - the map sends each declared atom to a declared atom, which may be the atom itself.
2. Add a pre-fit refusal R-b3 (`CapabilityError`) for a map that moves a declared atom to a value
   with no declared atom. It names the atom, its image and the branch. Its reason is the R-b1
   reason in reverse: the policy law has an atom that the natural law lacks.
3. Write the mixed ratio once, in `PolicySet`. Each branch kind (`Shift`, `Scale`, `Piecewise`,
   `ModifiedPolicy` piece) supplies its continuous-part inverse and its atom map. Alternatively,
   refuse every non-`ModifiedPolicy` branch at a node with declared atoms. Then no closed form
   reads a μ-density.
4. Add witness T-b5: a `Shift` on law B' is refused, with the exact text. Add mutation M-b5: drop
   the atom-image check. Then T-b1 on a law whose policy moves an atom must fail by more than
   `CAUGHT`.

### M1 (major). Undeclared atoms at a continuous node go undetected

**Evidence.** (b) makes an atom declared, but nothing detects an atom the analyst did not declare.
`_check_ties` (`policy.py:1258-1288`) runs only for a `ModifiedPolicy` (`check_continuous_policy`
returns at 1147 for `Shift`, `Scale` and `Piecewise`). It reads ties among assigned doses. It does
not read ties among observed doses that a map then moves. A price recorded on list points with
`Shift(0.5)` is the B1 situation with the atom undeclared: the binned density treats the point
mass as density, and the ratio is wrong. The row is "support checks", and B1 makes the gap
explicit, so the row owns it.

**Remediation.** Add a pre-fit check at each continuous node. An observed dose value that holds
more than a declared share of the at-risk rows (for example `_TIE_EXCESS`, or more than 1% and 20
rows) raises `DataError` unless it is listed in `dose_atoms=`. The message names the value, its
share and the two remedies: declare the atom, or code the node as categorical. Add a witness on a
law with a 10% atom and a mutation that skips the check.

### M2 (major). (e2) witness T-e4 cannot be built on the planned discrete oracle

**Evidence.** Section 4 builds every oracle on `tests/discrete_law_longitudinal_mtp.py`. That law
puts the doses on `{0, 1, 2, 3}` (lines 18-22 and 37-50). Its frames emit rows at the support
points. A quantile of a discrete law is a step function of the cell masses. Its complex-step
derivative is zero almost everywhere, and `f_t(θ_t)` does not exist. So "the Gateaux derivative of
Ψ(P) = Φ(P, θ(P)) (a complex-step derivative of the quantile through the CDF)" cannot see the
derivative term on that oracle, and M-e4 (term dropped) would pass. (e2) adds only this term, so
the witness of the only new component is blind.

**Remediation.** Build T-e4 on a continuous law with a quadrature truth (the S1 law-B machinery).
Check the pathwise derivative along declared smooth submodels: for a bounded score s (for example
an exponential tilt of the A_t law), compare `d/dε Ψ(P_ε)` by quadrature and central difference
with `E[D_Ψ s]` by quadrature, to about 1e-6. Choose the law so that `SD(∂Φ · IF) ≥ 0.1 SD(D_Φ)`;
see M5 for why law P does not meet this. M-e4 must then move the identity by more than `CAUGHT`.

### M3 (major). The cross-fitted (e2) step uses full-sample θ_n inside training-fold nuisances

**Evidence.** Section 2.5 says that `P_n D_Φ(θ_n) − P_n D_Φ(θ_0) = o_P(n^-1/2)` "under the
cross-fitted nuisances" because "D_Φ(θ) is continuous in θ and the class is indexed by a finite
vector". Two points need fixing:
- `D_Φ(θ)` is not continuous in θ pointwise. The ratio carries the indicators `1{a ≤ θ}` and
  `1{a > θ − δ}` (`_shift_ratio`, lines 829-831). It is L2(P_0)-continuous.
- The sequential regressions `m_{t−1}` regress pseudo-outcomes evaluated at `d_{θ_n}`. θ_n uses
  every row, held-out rows included. So fold k's initial nuisance is not fixed given its training
  rows. That breaks the conditional-independence step that `sequential.py:58-63` and Theorem 3's
  proof rely on.

The step can be repaired with standard arguments, but the plan does not state one.

**Remediation.** Pick one construction and write it into `natural-extension-verdicts.md`.
- (i) Fold k's untargeted recursion uses θ^{(−k)}, the quantile of its training rows. The
  targeting and the plug-in use θ_n. The two maps differ only on a band of width O_P(1/n), so the
  nuisance perturbation is O_P(1/n). Add a witness that fold k's recursion never reads held-out
  doses.
- (ii) Keep θ_n. Bound `sup_θ |G_{n,k}(D(m^{(k)}(θ), θ) − D_0)|` over the at most `|T_k| + 1`
  distinct training fits, with a maximal inequality. This needs the rate condition
  `r_n √(log n) → 0`, which must be stated.

Option (i) keeps the shipped proof step intact, so recommend it.

### M4 (major). R-e2 refuses a finite-dimensional tuner with a false reason, against the best-theoretical-option rule

**Evidence.** The S2 (e1) cell tunes with `SupportBoundary(LinearQuantileRegression, 0.9)`. That is
a linear quantile regression: a finite-dimensional Z-estimator β, with influence curve
`J^{-1} H (q − 1{A ≤ β'H})` and `J = E[f(β'H | H) H H']`. R-e2's text says the boundary "has a
derivative through a conditional boundary of infinite dimension". That is false for this learner.
The population target Φ(P, β(P)) follows from the same standard steps as (e2): Theorem 2 at fixed
β, a Z-estimator influence curve, and the chain rule. Its `∂Φ/∂β` is
`E[W g(c(β'H) | H) |c'| {m(β'H) − m(c(β'H))} H]`. Eric's rule and the AGENT-BRIEF
generous-extension rule require it.

**Remediation.** Extend (e2) to declared finite-dimensional tuners (`DoseQuantile` and a
parametric `SupportBoundary` whose learner is a declared linear quantile regression). Add the
vector derivative, the Z-estimator curve and a kernel estimate of J, with witnesses as in M2.
Restrict R-e2 to non-parametric boundary learners, and rewrite its text to name what is missing
for them. Keep (e1) for every tuner.

### M5 (major). The (e2) and target-mismatch controls cannot show their failure on law P

**Evidence.** Section 2.5 says that the two targets "differ by ∂Φ(θ_nv − θ_0), which is of the
order of the standard error". `derivative_necessity/population__term_dropped_control` must fail
the SE-ratio band. Computed on law P at τ = 2, with `Scale(1.05, cap=θ_t)` and θ_t the 90th
percentile, at every node:

`/home/claude/cleverly-tmle/.venv/bin/python -I e2_size.py > e2_size.log` gave:

```text
theta = (7.732, 7.947); f(theta) = (0.1581, 0.1530); SD(IF_theta) = (1.897, 1.961)
E[Y] natural = 0.4602, sqrt(E[m(1-m)]) = 0.483
dPhi/dtheta_2 analytic = -0.00637
dPhi/dtheta_1 finite difference = -0.00413 (seeds spread 0.00000)
dPhi/dtheta_2 finite difference = -0.00637 (seeds spread 0.00001)
SD of sum_t dPhi_t IF_t (independence bound, ignores cross-covariance) = 0.0148
upper bound with perfect positive correlation = 0.0203
```

`SD(Σ ∂Φ IF) ≤ 0.020`, while `SD(D_Φ) ≳ 0.48` (the outcome-noise floor). Dropping the term moves
the SE ratio by at most `1 − 1/√(1 + (0.020/0.48)²) ≈ 0.09%`. The band is [0.93, 1.07], so the
control passes as a positive. The (e1)-against-population mismatch has the same size, so the
target-mismatch control cannot "miss" either. The plan's power rule in 5.2 would catch this at
declaration, but the 2.5 claim and the S2 design rest on it.

**Remediation.** Strike the "order of the standard error" claim. The declaration of the target
stays required on principle. Redesign both pairs on a law where the term is large and compute the
power before declaration. Detection needs `SD(∂Φ IF)/SD(D_Φ) ≳ 0.6`: the SE ratio falls to about
0.86 when the term is dropped. That needs a low-noise bounded continuous outcome with
`q_bounds`, a steep `m_t` at the cap, a dense dose at the cap, or a large shift. Alternatively,
keep the derivative evidence in the fast tier (M2) and drop the two pairs from S2. Say which, and
compute it before declaration.

### M6 (major). Calibration R: the working value 4,400 is far too small, and a pilot is required first

**Evidence.** The task's rule:
- each arm's true SE ratio is `ρ_j = m + e + u_j`, with `e ~ N(0, s²/k_eff)` shared through the
  pooled pilot mean and `u_j ~ N(0, τ²)`, τ at its 80% upper bound;
- the shipped rule: the 99% bootstrap SE-ratio interval lies inside [0.93, 1.07];
- `σ_R = c/√(2R)`, with c = 1.0692 fitted to AGENT-BRIEF's 0.95 at R = 2,400 (c = 1 is the plan's
  approximation);
- family-wise = `E_e[Π_j P_j(e)]`.

`python -I pass_prob.py > pass_prob.log` gave, at m = 1 with a pooled pilot of 300 draws per arm:

| study | cells | τ | c | smallest R | family-wise at the plan's R = 4,400 |
| --- | ---: | ---: | ---: | ---: | ---: |
| S1 | 7 | 0.010 | 1.069 | 12,400 | 0.710 |
| S1 | 7 | 0.015 | 1.069 | 32,000 | 0.555 |
| S1 | 7 | 0.020 | 1.069 | none ≤ 40,000 | n/a |
| S2 | 15 | 0.010 | 1.069 | 8,800 | 0.696 |
| S2 | 15 | 0.015 | 1.069 | 20,400 | 0.440 |
| S2 | 15 | 0.010 | 1.069, m = 1.02 | 36,400 | n/a |

The common pilot-mean term is what the plan's per-cell approximation misses. With m = 1.01 and
τ = 0.015, no R up to 40,000 reaches family-wise 0.95 in either study.

A 300-draw pilot cannot bound τ tightly enough. `python -I pilot_size.py > pilot_size.log` takes
the median case at true τ = 0 and the 80% upper bound from the χ² of the arm means:

```text
S1 arms=7 pilot=300/arm: noise SD 0.0437, tau_UB80 0.0376 -> R=None (per-cell 0.856, FW 0.353)
S1 arms=7 pilot=1000/arm: noise SD 0.0239, tau_UB80 0.0206 -> R=None (per-cell 0.992, FW 0.945)
S1 arms=7 pilot=2000/arm: noise SD 0.0169, tau_UB80 0.0146 -> R=8400 (per-cell 0.993, FW 0.956)
S1 arms=7 pilot=4000/arm: noise SD 0.0120, tau_UB80 0.0103 -> R=5200 (per-cell 0.995, FW 0.965)
S2 arms=15 pilot=300/arm: noise SD 0.0437, tau_UB80 0.0279 -> R=None (per-cell 0.953, FW 0.506)
S2 arms=15 pilot=1000/arm: noise SD 0.0239, tau_UB80 0.0153 -> R=12400 (per-cell 0.997, FW 0.953)
S2 arms=15 pilot=2000/arm: noise SD 0.0169, tau_UB80 0.0108 -> R=6000 (per-cell 0.997, FW 0.954)
S2 arms=15 pilot=4000/arm: noise SD 0.0120, tau_UB80 0.0076 -> R=4800 (per-cell 0.998, FW 0.968)
```

**Remediation.**
1. A calibration pilot is needed before declaration. The plan's 300-draw pilot exists only to
   choose the classifier.
2. Size it at 2,000 or more draws per arm for S1, and 1,000 to 2,000 per arm for S2, with seeds
   disjoint from the study.
3. Expect R of about 8,400 (S1) and 6,000 to 12,400 (S2). Re-budget: S1 Python is about 40 CPU-h
   with its pilot, and S2 is about 100 to 200 CPU-h before the pairs.
4. If the pilot mean is off 1 by 0.01 or more, the rule has no feasible R. Write down before the
   pilot what happens then (redesign, or `reporting` with an owner). Never buy the pass with R.
5. Write the design test with the shared-e term, not with independent cells.

### M7 (major). The S1 and S2 laws do not meet the plan's own design assertions

**Evidence.** `python -I lawB.py > lawB.log` and `python -I lawP.py > lawP.log` (10^6 draws each)
gave:

| assertion (plan) | measured | source |
| --- | --- | --- |
| P2 binding share ≥ 20% (S1) | 0.031 at node 1, 0.038 at node 2 (0.025 and 0.032 if 1.2 is a variance) | `lawB.log` |
| P5 preimage holds mass enough for an atom-necessity pair (T-b1 asks for ≥ 20% on its oracle) | continuous A2 mass in [0, 1/0.95) = 0.044 (0.034), so the atom ratio is about 1 + 0.04 · 0.78/0.22 ≈ 1.15 | `lawB.log` |
| p(h) ∈ [0.1, 0.4] (law B') | range [0.050, 0.546]; 0.6% of draws outside | `lawB.log` |
| P4 overlap ≥ 30% of mass | 0.62 natural and 0.94 assigned (passes) | `lawB.log` |
| outcome probabilities in [0.05, 0.95] | [0.060, 0.917] on 10^6 draws (passes empirically; W1 is unbounded, so the assertion is not exact) | `lawB.log` |
| S2 "up 5%" binding at the support cap | held share 0.011 to 0.017 for t = 1 to 5 | `lawP.log` |
| S2 "down 10% floored at 2", lower boundary binding | floor share 0.0001 to 0.0003 | `lawP.log` |

So the acceptance bullet "nonbinding and binding policy boundaries" is met only in name, and
`atom_necessity/p5` is weak. This is not a new acceptance bullet; the plan asserts both values
itself.

**Remediation.** Redesign the laws before the design test: shift the dose means toward the
support boundaries, or move the caps and floors inward, until each asserted share holds with
margin. Then recompute every pair's power. Bound W1 (a truncated normal) or state the outcome
assertion as an empirical quantile. Say whether "N(μ, 1.2)" is an SD or a variance.

### M8 (major). The S2 learned-ratio positives and controls are not designed to pass or to fail

**Evidence.**
- **Outcome learners are undeclared.** No S2 cell names the outcome learner (5.3 names only the
  classifier and the hazard learner). On law P, the pseudo-outcome regressions at t < τ are not
  in any GLM family. So a "learned" cell has two learned nuisances, and Theorem 3's product must
  be o(n^-1/2) for the cell to be a positive.
- **The default density is a known inconsistent ratio at n = 2,000.**
  `up__learned_density__tau{2,3,5}` uses `density_bins=None`, which gives
  max(20, ceil(2 · 2000^(1/3))) = 26 bins. `longitudinal-tmle.md:375-384` measures the influence
  curve spread at 1.62 over the efficient one at 20 bins, and says that with a wrong regression
  "the bin error enters the bias at first order". So this cell is predicted to show bias or
  inflation, and the plan gives no prediction.
- **The pilot screen cannot resolve its band.** A 300-draw pilot has SE-ratio SD
  ≈ 1.069/√600 = 0.044. A perfectly calibrated candidate therefore lands in [0.95, 1.05] with
  probability 2Φ(0.05/0.044) − 1 ≈ 0.74, so the screen discards good learners about one time in
  four. It also chooses learners by bias against the truth. That is pre-declared, but the claim
  must then be "this declared learner", not "the default".
- **`classifier_split` cannot be sized as planned.** Its power is said to come from "the exact
  law", but the leak's effect depends on the learner, so it has no exact-law value. The pair also
  does not name which failure it reads. With a correct outcome regression the bias stays near
  zero, and only the SE moves.
- **No wrong-ratio control runs on the price-feedback law.** S2 has no wrong-ratio or unit-ratio
  control at τ = 3 or 5. Without a paired control that shows the wrong outcome GLM is biased on
  law P, `double_robustness/up__outcome_wrong__learned_classifier__tau3` can pass because the
  "wrong" GLM is nearly right.

**Remediation.**
1. Declare every outcome learner.
2. Predict each learned positive's bias and SE ratio from a pilot that is large enough (M6).
3. Either justify the 26-bin density at n = 2,000, or declare those cells `reporting` with an
   owner before the run and keep the docs sentence about the untested default density.
4. Widen the pilot screen, or size the pilot to the band.
5. Name the failure measure of `classifier_split` (bias or SE ratio), and size it from a learner
   pilot.
6. Add `ratio_necessity/up__tau{3,5}__{learned_classifier, unit_ratio_control}` with the wrong
   outcome GLM, with power computed before declaration.

### Minor

- **m1.** The (e2) kernel estimator in 2.5 omits `|c_t'(θ)|`, which is 1/c for `Scale`. The
  derivative formula above it has the factor. T-e5's threshold "error falls by more than half"
  from 4k to 32k is fragile: Silverman's h ∝ n^(-1/5) gives an error rate n^(-2/5), and
  8^(-0.4) = 0.435. Use more than two sizes, or average seeds, and state the expected slope.
- **m2.** Point `TMLE.fit` has no `continuous_treatment=` (`tmle.py:1105` takes `treatment_kind=`).
  Specify the point API for `Support` and `dose_atoms`. The spine also has a boolean
  `continuous_treatment` design (`study.py:948, 989`) beside the sequence one (`study.py:703,
  754`). Section 3.1 must cover both.
- **m3.** No API is given for a piece that sends an interval to an atom. `Piece` requires
  `inverse` and `derivative` for a non-identity map (`policy.py:362-366`), and a constant map has
  neither. Specify one, for example `Piece(lower, upper, to_atom=1.0)`, and its check in
  `_check_monotone`.
- **m4.** R-f1 is a `CapabilityError`, while its sibling at `estimator.py:3864` raises
  `LongitudinalError`. Align them. Its reason ("a range read from the sample makes the scale
  depend on its extreme rows") implies that the shipped in-sample padded scale (`bounds.py:230-
  236`) is invalid, which the static path still uses (Q6). Ground the refusal on the roadmap's
  "a revenue outcome declares its support" and on Section 5.2. Apply it to point MTP fits too,
  or say why not.
- **m5.** Add mutation M-b4: the atom indicator in the counterfactual prediction frame (and in
  later nodes' histories) reads the observed dose instead of the assigned one. M-b3 drops the
  column entirely, but this is the likelier bug.
- **m6.** The full-refit bootstrap of an (e2) fit must re-resolve θ in each replicate, or it misses
  the derivative term. Add a witness and the mutation "θ frozen at θ_n".
- **m7.** (e1): the asymptotic linearity of a longitudinal TMLE fluctuated on validation rows,
  conditional on T_v, is this plan's derivation. Montoya et al. 2023 Step 2(c) is point
  treatment, and JASA Theorem 3 is the pooled update. Record it as such in
  `natural-extension-verdicts.md`. The plan also says the (e1) variance is "the learned-rule
  form", but the shipped learned rule fits one pooled ε (`point-treatment-tmle.md:782`); say that
  only the estimate and variance forms are shared. R-a1 must run on every fold map over every
  row, because fold v's training rows also take d_nv.
- **m8.** Docs list: add `docs/user-guide/longitudinal.md` (it states the `continuous_treatment`
  declaration at 271-272), `docs/technical-reference/validation-methods.md` (it describes
  `check_policy_support`), `docs/api/study-design.md` (the spine designs), and
  `docs/technical-reference/cv-tmle.md` (a new fold-targeted longitudinal variant). Hubbard et
  al. is an update of `references.md:1174`, not a new entry. The grep for `X40` and `x40-` finds
  only `roadmap.md:219, 221, 672`; line 281 ("continuous longitudinal modified treatment policies
  pass their support checks") is a beta statement and stays.
- **m9.** Locators: Theorem 3 is on p. 853, not p. 852; Theorem 2 is on p. 851; Section 5.4 is on
  p. 855. The `longitudinal-tmle.md:417-420` quotation is a paraphrase. The `RiskRatioTilt` and `apply=` refusals are at `policy.py:1142-1146` and 1149-1156.
- **m10.** In law P, W2 ~ Bernoulli(0.4) enters no equation. Use it or drop it.

### Nits

- **n1.** M-c2 as written (`groups=None`) is a no-op on `classifier_ratio`, because `groups=None`
  still groups by unit (`density_ratio.py:102`). The mutation must drop the `groups=` of the
  `fit_learner` call (line 111).
- **n2.** `Identification` documents its fields under `Attributes` (`targets/base.py:201-216`). The
  new `interpretations` field and `Interpretation` must go under `Parameters` (CLAUDE.md,
  Docstrings).

---

## Answers to Q1-Q9

| id | answer |
| --- | --- |
| Q1 | Write (d) from JASA Theorem 1 and Assumptions 1 to 3, which this review re-read (p. 849); do not wait on the erratum. The erratum corrects the lmtp software paper's restatement, and the package's metadata cites JASA. Keep one more erratum attempt at A2: ask the user for a copy, because Europe PMC and PMC block automated access and the egress proxy blocks `ebi.ac.uk`. If it stays unread at merge, delete the unverified sentence at `references.md:1520-1524` rather than cite it |
| Q2 | Ship the mixed contract, with B1's full condition and R-b3, and with M1's undeclared-atom check |
| Q3 | Fold-specific targeting on validation rows. It meets Hubbard Theorem 1 as read, and the pooled update across fold maps would need the unread longitudinal JCI argument (m7) |
| Q4 | Both targets, declared. Extend (e2) to finite-dimensional parametric boundaries (M4) |
| Q5 | The kernel average on both routes, with the `|c'|` factor (m1). It needs only consistency of the kernel and of the fitted m and W, which Theorem 3's conditions already imply |
| Q6 | Agree: keep static in-sample fits as they are. Fix the reason text and the error class (m4) |
| Q7 | Include point `TMLE`, through `treatment_kind=` (m2), and apply (f) there too or say why not |
| Q8 | Agree: not in S1 |
| Q9 | Agree, as a margin-read `reporting` row labelled comparator evidence for the learning step, only if X31's M5 alignment check has landed |
