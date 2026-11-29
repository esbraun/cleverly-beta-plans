# X75 S1 `mtp-tuning-extensions`: design review (first review)

Reviewed at cleverly-tmle `d6c5650` (branch `claude/project-thread-x4yn9u`), read only. Probes live in
`/tmp/claude-0/s1/review` (a few fits per cell, a 240-fit derivative probe of P3, two Monte Carlo
checks). No study phase was run.

## Verdict: queue after fixes

One blocker, and it is in the declaration, not the law. The declared sizing step (an 800-draw
pilot per cell, then `tools.replicates_from_pilot`) returns `R = None` even when the pilot is
perfect, so the declaration commit cannot be made as written. The fix is cheap: declare the
guide's at-target fallback now, before the pilot. The laws, truths, cases, controls and
bandwidths hold up. Two should-fix items (P3's SE drift, P6's one-sided reading) and two nits
follow.

## Gated cells

R = 3,600 (provisional), n = 2,000, one rung. Pass probability uses the harness model
(`C_FIT = 1.0692`, both halves of the calibration rule; the coverage half is about 1 at R = 3,600).
Control power is P(the 99% interval of the SE ratio clears the band on its side) at the expected
reading on the exact law.

| cell | pass P (rho = 1) | pass P (measured drift) | targeted controls: expected reading, power | smallest per-fit cell |
| --- | --- | --- | --- | --- |
| P1 `population_quantile_atoms` | 0.9971 | 0.9971 (no drift found) | term-dropped 0.612, power ~1; normalisation 0.810 (9.2 sigma), ~1 | 1,000 atom rows; f_c kernel ~0.16 x 2,000 x 2.5h ~ 100 rows at h = 0.123 |
| P2 `population_quantile_in_jump` | 0.9971 | 0.9971 | continuity form 1.349 (13.8 sigma above 1.07 + CI), ~1 | level 22 units inside the jump |
| P3 `population_regression_atoms` | 0.9971 | **0.974** (rho ~ 1.013, finding S1) | term-dropped 0.629, ~1; atom-term-dropped 0.752 (18 sigma), ~1 | ~50 effective atom-0 rows in the atom kernel (h = 0.023); ~20 atom-1 rows in Powell's box |
| P4 `fold_average_quantile_atoms` | 0.9971 | 0.9971 | population truth 0.612, coverage 0.770, ~1 | 1,600 training / 400 held-out rows per fold; level 4.31 units off the jump at 1,600 |
| P5 `fold_average_fitted` | 0.9971 | 0.9971 | none (accepted) | 400 held-out rows per fold; delta_v SD 0.041, 12 SD from the bracket end 0 |
| P6 `fold_average_stopping` | 0.9971 | 0.9971 | none: the positive cannot see the targeted defect (finding S2) | 400 rows per fold |
| P7 `population_quantile_repeats` | 0.9971 | 0.9971 | none (accepted) | 400 rows per fold, 3 splits |
| shrunken-SE (x7) | - | - | 0.70, ~1 | - |
| noise (x7) | - | - | 1/sqrt(2) = 0.707 at the pilot scale; the placeholder 0.5 gives more noise, ~1 | - |

At R = 3,600 the chance of at least one false red over the 7 positives is 1 - 0.9971^7 = **0.020**
at SE ratio 1, and **0.043** with P3's measured drift (0.9971^6 x 0.974). Every control sits at least
9 sigma past its side of the band, so a control contributes no false red. A single positive at
rho = 1.02 passes with probability 0.918; at 1.03 it passes with 0.725. Raising R does not help
there.

## Independent recomputations (check 1)

| quantity | design (quadrature) | independent | how |
| --- | --- | --- | --- |
| P1 theta_2 | 0.29953 | 0.30072 (MC SD of the sample quantile 0.0014) | 4e6 draws from my own sampler |
| P1 Psi_0 | 0.727111 | 0.727230 +/- 0.00011 (part of the gap is the sample theta; dPhi_2 x 0.0012 = 8e-5) | 3 x 4e6 intervened draws, own sampler |
| P2 Psi_0 | 0.709187 | 0.709226 +/- 0.00011 | same |
| P3 beta | (0.54354, 0.80588) | check-loss minimiser (0.5461, 0.8032), MC SD (0.0015, 0.0027); the estimating equation at the quadrature beta is (5.4, 2.2)e-4, SE (2.5, 1.4)e-4 | 4e6 draws |
| P3 Psi_0 | 0.730706 | 0.730863 +/- 0.00017 | 3 x 4e6 draws |
| P1 sd(D_Psi) | 0.40938 | 0.4048 +/- 0.0074 (-1.1%, 0.6 MC SE) | M = 1,500 replicates of n = 2,000 of the oracle Phi(theta_n) + P_n D_Phi(theta_0): sample quantiles, Phi by a quadratic surrogate of `law.psi`, D_Phi with true nuisances. The tuning terms, f_c, J and the atom term are not used. |
| P3 sd(D_Psi) | 0.48983 | 0.4908 +/- 0.0090 (+0.2%). The surrogate's largest residual is 0.0023, about 0.2 SE | same, with each replicate's boundary from an LP quantile regression |
| P3 dPhi_2 (continuous) | (0.06537, 0.02511) | the fit's mean over 240 fits (0.06500, 0.02524), SE (0.0006, 0.0002) | `derivative_parts` |
| P3 tuner SD | (0.0673, 0.1192) | over 240 fits (0.0664, 0.1195) | fitted beta |

The truths agree to within 1.5% of one SE (SE = 0.009 to 0.011). Positivity: the node-2 ratios are
bounded (Q2A continuous ratio at most about 1.8; atom ratios 0, 1 or 2.67). R-b3 holds on every
draw: the DoseQuantile cells sit 10.2 tuner SEs below b_0 = 1 at the training size, and the P3
refusal bound is checked in the design test. Edge distances: P1 and P4 are 4.31 units off the jump
at 1,600 rows and 4.82 at 2,000. The chance that a fold quantile lands on the atom is about 2e-5
per fold. That would be harmless (the fold-average target reads no tuner influence), and the
estimate is about 0.4 events over P4's 18,000 fold fits.

## Findings

### B1 (blocker, changes the declaration): the declared sizing rule cannot size this family

`mtp_tuning_extensions_properties.py:559-561` sizes R with `tools.replicates_from_pilot(ratios,
800)`. Its between-arm spread `tau` is at least `tau_upper(800, 7) = 0.0230`
(`mtp_study_tools.py:89-94`). With every pilot ratio exactly 1.000 the rule returns `R = None`,
`suspect = True`, and a family-wise probability of 0.885 at R_MAX = 40,000. The per-arm rule
(`per_arm_replicates`) also returns None at 800 draws: each arm's predictive pass probability
tops out at 0.974, and seven of them give 0.832. The pooled rule first reaches an R at 1,600 draws
per arm, and that R is 11,200. This is the case `guide/studies.md` "Sizing" names: when the pilot
SD (0.0267) is a large share of the band, "size each arm at target ..., extend the pilot of any
arm whose plug-in pass probability is below 0.90". As declared, the declaration commit either
cannot set `DECLARED_REPLICATES`, or picks a rule after it has seen the pilot. The rule must be
fixed before the pilot.

Smallest fix: before the pilot, declare the at-target sizing in the module docstring, the
evidence page ("Sizing and the declared reading") and `calibration_pilot`'s `sizing` output.
R = 3,600 gives 0.9971 per cell and 0.980 for the family. Add a per-arm plug-in check
(`per_arm_pass` at R = 3,600, or `cell_pass` at the pilot ratio). Extend the pilot of any arm
below 0.90; with c = 1.069 that is a pilot ratio beyond about 1.019 or 0.981. Diagnose any
confirmed departure. The sanity runs already point at P1, which read 1.063 on 300 draws
(1.45 pilot SDs). Expect to extend P1's pilot and P3's (S1).

### S1 (should-fix, no change to the declaration): P3's reported SE runs about 1.3% high at n = 2,000

Over 240 P3 fits (seeds 7000 to 7239) the fitted atom term averages (0.1921, 0.1096). The law's
value is (0.1853, 0.1049): +3.7% and +4.4%, at 2.3 and 2.5 Monte Carlo SEs. Its per-fit relative SD
is 25 to 28%, from about 50 effective atom rows. The continuous term and the tuner spread match
the law. The mean reported SE x sqrt(n) is 0.4963 against sd(D_Psi) = 0.4898, so +1.3% +/- 0.6%.
The size matches the quadrature sensitivity: atom term x 1.07 gives an SD ratio of 1.020, and
x 1.04 gives about 1.012. A likely source is the curvature of the atom term in the fitted
boundary. It carries 1/beta_1 at w* = (1 - beta_0)/beta_1, and beta_1 has a relative SD of 15%, so
the Jensen term in E[1/beta_1n] alone is +2.2%. That is an O(1/n) bias, not a defect. The oracle Monte Carlo gives the estimator's spread as 0.4908 +/- 0.009, equal to sd(D_Psi). If the
estimator's spread equals sd(D_Psi), P3's true SE ratio is about 1.013 and its pass probability
at R = 3,600 is 0.974 rather than 0.997. That still clears 0.90, but it is the largest single
red risk in the family. Fix: none to the law. State the expected reading in the red-cell reading
(a P3 ratio of 1.01 to 1.02 with nominal coverage is the designed finite-sample drift). Under B1's
fallback, give P3's pilot the extension rule.

### S2 (should-fix, evidence-page wording only): P6's positive cannot see the defect its red reading names

The rule does act on the folds. In three probe fits, 1 to 5 of the 10 fold-node solves stop at
`n_iter = 0` under `sample_size`, and the step bound binds (|epsilon| 0.134 and 0.122 after
2 iterations). But the estimate moves only 0.015, 0.087 and -0.025 SEs against the same fit
without the options, and the SE moves by less than 0.1%. So P6 passes whether or not the per-fold
rule is applied, and it also passes when the threshold is loosened. It is a no-harm cell. The red
reading ("a failing P6 points to the per-fold stopping rule", canonical module docstring line 43
and evidence page) is one-sided, and nothing in the study shows that the rule was exercised.
Smallest fix: say on the evidence page that P6 checks that the declared rule does no harm to
calibration, and that the fast tier's stopping-rule tests carry its correctness. Optionally add
a code-read diagnostic to the property rows: the share of fold solves with `n_iter = 0` and with
the step bound binding. That shows the rule was active on the declared law. Neither change moves
a gate.

### N1 (nit): CPU budget

Measured wall seconds per fit (one process, 4 vCPU): P1 1.4-2.3, P2 1.6-2.2, P3 1.8-2.2, P4 4.5-4.7,
P5 4.3-5.1, P6 1.8-2.0, P7 4.6-5.0. That is about 22 s per replicate set, or about 22 CPU-h at
R = 3,600. Adding pilots (about 5 CPU-h) and primaries (about 1 CPU-h) gives about 28 CPU-h,
against the plan's 21. The brief should restate the budget from the pilot, as the plan says it will.

### N2 (nit): P3's estimating-equation residual

At the quadrature beta, the MC estimating equation reads 2.2 and 1.6 SEs. The joint gap moves
Psi by about 3e-4, or 3% of one SE. This is not material. If the design test wants an independent
beta check, it could add a 1e6-row check-loss minimiser.

## Checks with nothing to report

- **Law (1).** The cases hold: A1 for P1 and P4 (q = 0.75 against F(0) = 0.7033), A2 for P2
  (q = 0.45 inside [0.2033, 0.7033]), and the A0 margin for P3. The bandwidth rule reproduces:
  every undersmoothed bias is at most 0.52% (P3's dPhi_2), and node 1's Silverman bias is 1.86%.
  The oracle density and truths are exact.
- **Controls (2).** Each control sits on a term that carries weight: dropping node-2 tuning removes 58%
  of var(D_Psi) on QA and 59% on Q2A (SD ratios 0.650 and 0.639), and the atom term alone takes the SD ratio to 0.752. The
  population-truth control rests on sigma_Phi/sigma_Psi = 0.612 (fold-average SE x sqrt(n) about
  0.25 in the probes, against 0.2507). The two undeclared controls are accepted.
- **Ladder (3).** There is one rung, n = 2,000. The smallest per-fit cells are P3's atom kernel,
  about 50 effective rows (adequate, but the source of S1), and 400 held-out rows per fold.
- **Something to measure (5).** No check is vacuous on its own law, except P6's sensitivity (S2).
  L2 is binary, but the node-2 GLM is linear in (W, L2, A1, A2) and correctly specified, and the
  tuner regresses on a continuous W, so nothing saturates. The P1 atom term is zero by
  construction (A4), and no cell claims it. Weights are constant and enter no check. No
  reduced regression is fitted on an estimated index (plan 2.8), so the linear-remainder cell
  does not apply.
- **Declaration (7).** The red-cell reading and `publication_policy="reporting"` are declared in
  the canonical module docstring, `STUDY` and the evidence page. `DECLARED_REPLICATES = None`
  refuses the property phase. The seeds are new and the streams distinct. A refused fit counts
  as lost, under the 1% failure bound.
