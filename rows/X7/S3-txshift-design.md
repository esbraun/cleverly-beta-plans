# X7 study S3: the `txshift` comparator of `two-phase-tmle` (design, 2026-12-02)

Code: cleverly-tmle branch `claude/project-thread-id4q1z-x7` @ d444f8ce (`tests/studies/two_phase_txshift_reference.py`,
`tests/canonical/txshift/{Dockerfile,run_txshift.R}`, the record hooks in `tests/studies/two_phase_tmle.py`,
`tests/unit/test_two_phase_txshift_reference.py`). Sources: `rows/X7/sources-txshift.md` (0.3.8, research thread) and a
first-hand read of the CRAN 0.4.0 tarball (sha256 b7d06e0d...bc90; NEWS: 0.4.0 adds `scale_outcome`, nothing on the
TMLE loop).

## Change from plan Section 5 S3

The plan made S3 its own pairing study at n = 1,000 with GLM nuisances on both sides, because "neither S1 record
serves, since both use the known dose density". `txshift` reads the dose density only through its ratios, and its
`gn_exp_fit_ext` route takes any density, so the gated record's own draws do serve. This design pairs on them instead:

- the claim being compared is the estimator (targeting plus two-phase augmentation), so both sides should read the
  same nuisances. With separately fitted nuisances the comparison mixes in learner differences, and `txshift` has no
  GLM dose density at all (HAL, sl3 or external; HAL is out of scope);
- no new `cleverly` fits: a reference-only run (X59 machinery, as X91 part A) of the pending record, which then
  registers the comparator on the gated record itself, where `pending_reference="txshift"` already points;
- n = 4,000 rather than 1,000, so the second-order gap between the two algorithms is smaller.

## What pairs

Shift family, all 1,200 draws, two cells: `augmented_declared: ey_policy[+0.5]` and `augmented_parametric: ey_policy[+0.5]`.
The case-cohort family has no `txshift` analogue (binary treatment, certainty stratum) and stays unpaired.

| nuisance | subject (committed) | `txshift` 0.4.0 |
| --- | --- | --- |
| sampling `pi` | declared `pi`, or `LogisticRegression(C=inf)` on V = (W1, W2, W3, Y); clipped to `[5/(sqrt(n) log n), 1-1e-6]` | `samp_fit_ext` = the same bounded vector (Python reproduces the subject's `pi_n`: RMS and ratio range equal the committed harness `pi_rmse`, `pi_ratio_*` to 1e-9) |
| dose density | `OracleDoseDensity` on a 320-bin grid | `gn_exp_fit_ext` = the law's N(2(W2+W3), 1) at A-d, A, A+d, A+2d, times `1/min g(A|W)` so `est_Hn`'s floor `max(1/n_2, 0.01)` never binds (ratios unchanged) |
| outcome | logistic on [A, W] at weights C/pi (pass 1) | `Q_fit_args` glm `Y ~ A + W1 + W2 + W3`, weights C/pi |
| phase-one regression G | `PolynomialFeatures(2)` + least squares on V, phase-two rows, unweighted | `eif_reg_type="glm"` on V = the 11 distinct degree-2 columns (same span; they ride in W because `txshift` selects V's names from its phase-two table) |

`estimator="tmle"`, `fluctuation="standard"`, `ipcw_efficiency=TRUE`, **`max_iter = 0`** (one loop pass).

## Why one loop pass

From the second pass on `tmle_txshift` rescales the targeted Q by its own min and max instead of the outcome's
(`scale_to_unit` on `Qn_*_star`, defect 1 in `sources-txshift.md`). A NumPy mirror of `txshift` (in the unit test)
swept all 1,200 draws: at the default `max_iter = 10`, 6 of the first 200 declared-route draws take a second pass and
move by 0.36 to 1.09 SE; removing only the rescale brings them back within 0.06 SE. With `max_iter = 0` every draw is
one pass, and the mirror's agreement with the committed rows over all 1,200 draws is:

| cell | mean diff / SE | sd | max abs diff / SE | SE ratio range |
| --- | --- | --- | --- | --- |
| augmented_declared | 0.0005 | 0.037 | 0.21 | 0.957 to 1.040 |
| augmented_parametric | 0.0040 | 0.025 | 0.20 | 0.974 to 1.016 |

The remaining gap is the algorithms' difference: the subject iterates its sampling tilt (constant direction included)
to `sigma/(sqrt(n) log n)` and refits every nuisance at `C/pi*`; `txshift` takes one logistic step of `pi` along
`E[D|V]/pi` and refluctuates its first-pass Q. Both solve the same EIF equations; the difference is second order.

## Verdict and readings

- Verdict: the record's existing `comparison="matching implementation"` margins (`Margins()`: paired difference
  0.15 pooled SD, RMSE non-inferiority 1.10, the coverage and SE screens), as for any reference. Not X59 parity: the
  two sides do not compute one number, so `PARITY` is not declared.
- Reported, declared now: every paired draw within `AGREEMENT_BOUND = 0.5` SE and SE ratio in `[0.9, 1.1]`
  (2.4x and 2.5x the mirror's extremes). The registration change pins these in a fast-tier test on the committed rows.
- Mutations (smoke, `CLEVERLY_X7_MUTATION`; mirror on 20 draws): `complete_case` (no sampling correction): every draw
  13 to 18 SE away (reading: >= 5 SE); `no_augmentation` (`ipcw_efficiency=FALSE`): SE ratio 2.9 to 3.2 (reading: >= 1.3).
  The 3x is the efficiency loss (1.66) times a second `txshift` defect: the non-augmented `eif()` divides `var` by the
  phase-two count, not n.

## Cost

GLM fits only, one pass: well under a second per fit; 2,400 fits, under 1 local CPU-h. Image build about 10 min.

## Open for the design review

1. Is pairing on the gated record (instead of the plan's own n = 1,000 study) sound, and does the doc framing hold?
2. `max_iter = 0` versus the package default: comparing against txshift's first pass, with the defect documented.
3. Is the density-scaling trick legitimate (txshift reads only ratios; checked in `est_Hn`)?
4. The margins verdict is blind to an inefficient comparator (`no_augmentation` passes the paired-mean margin); the
   declared agreement bounds cover that. Enough?

## After design review 1 (`S3-txshift-design-review.md`)

- B1: `max_iter = 0` (and 1) errors in `txshift` 0.4.0 (a `max_iter`-row convergence table). The runner calls the
  default `max_iter = 10` and reads the first pass from `fit$.iter_res[1, ]`; the mirror's sweep needs at most 2 passes.
- M1: the per-draw agreement is the failing verdict, pinned by
  `test_every_paired_draw_meets_the_declared_agreement` once the rows land; `Margins()` alone cannot fail on a
  targeting error that scatters psi without bias.
- M2: a `reversed_ratio` mutation (densities at A-d and A+d swapped).
- m1/m2: the mirror lives in the reference module and the smoke reads R against it; the `no_augmentation` reading
  corrects `txshift`'s `var / n_2`.
Re-review: run (minors r1-r4 adopted: 20-draw smoke prefix, strict-verdict docstring, mirror pass guard).
