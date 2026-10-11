# X17 red-row diagnosis (2026-10-08)

Run: `python -m tests.canonical.drtmle_oat_per_arm.regenerate --jobs 12 --reference-jobs 3 --cache
_x17_cache` at `ad722652`. It raised "independent performance gates failed" (regenerate.py:472).

## What was written

The driver writes artifacts before the gate. `tests/canonical/drtmle_oat_per_arm/` now holds the 8
artifacts and `manifest.json`, **untracked** (nothing committed, nothing pushed). The Python phase and
the R results are in `_x17_cache` (kept). Logs `_x17_run.log`, `_x17_run.err`.

## The red rows (all are the same defect)

| cells | SE ratio | coverage |
| --- | --- | --- |
| primary binary (7 estimands) | 0.78 (par, paf) to 0.85 | 0.888 to 0.916 |
| primary three-arm | ey[0] 0.92; ey[1] 0.76; ey[2] 0.77; contrasts 0.83 to 0.88 | 0.859 to 0.936 |
| calibration binary / three-arm / weighted / repeats (R = 2,000) | 0.852 / 0.886 / 0.837 / 0.841 | 0.900 to 0.911 |
| generated_design **estimated** (binary, three-arm, R = 4,800) | 0.843, 0.889 | 0.901, 0.919 |
| generated_design **oracle_design** (Qbar pinned to the truth) | **0.997, 1.009** | **0.946, 0.950** |
| root-n ladder n = 500 / 2,000 / 8,000 | 0.83 / 0.86 / 0.86 | 0.90 / 0.91 / 0.92 |
| type I, joint band | size cell and band coverage red (0.904 coverage, band 0.871) | |

`drtmle` agrees with `cleverly` to 1e-8 in every point and SE, so `drtmle`'s `adapt_g` interval is
just as short. Bias is equivalent everywhere. Controls, power, robustness and the overfitting pair
behave.

The pattern tracks the design's distance from `g_0`. Where the law-level efficiency ratio is close
to 1 (three-arm `ey[0]`, 0.79) the SE ratio is 0.92; where it is far (`ey[1]`, `ey[2]`, 0.18) it is
0.76.

## Diagnosis: a first-order generated-design term that Theorem 1 assumes away

**Not finite sample.** The SE ratio does not move with `n` (0.83, 0.86, 0.86 on the ladder; 0.876 at
1,500 and 0.831 at 6,000 in the probe below).

**Not mechanism estimation, not selection.** OAT selects nothing; the only data-adaptive step is
the design `Qbar_n(a, W)` that the mechanism is fitted on. With the design fixed in advance
(`oracle_design`, `Qbar` = truth, the mechanism still estimated) the interval is calibrated. With the
design estimated it is not.

**Not an implementation defect.** The in-sample and cross-fitted longhands reproduce the fit to
1e-8, and an independent implementation (`drtmle`) gives the same numbers to 1e-8. The code computes
the curve the paper states.

**The theory gap.** The paper's proof (preprint Appendix F, pp. 28-31) writes the remainder as
`R21 + R22 + R23 + R24`, with

`R24 = P0[{G0(. | Qn) - G0(. | Qn, Q0)} / G0(. | Qn) (Q*_n - Q0)]`.

It bounds `R24` by Lemma 1 under **condition (v)**: `d/dv pr[A = 1 | Qn(W) = u, Q0(W) = v]` is
bounded uniformly in `n`. For a root-n parametric `Qbar_n` on continuous `W` this fails. `Qn(a, W)` and
`Q0(a, W)` are two distinct indices of `W` whose difference is `O(n^-1/2)` along a new direction;
conditioning on both reveals that direction, so the derivative grows like `n^{1/2}`. Then `R24` is
first order. Equivalently, the remainder `P0[(Q*_n - Q0)(1 - g0 / G)]` is **linear** in
`Qbar_n - Qbar_0`, with the `O(1)` factor `1 - g0/G` that the adaptive design keeps away from zero on
purpose, and it vanishes only when `Q*_n - Q0` is a function of the design `Qbar_0(a, W)`. For a GLM,
`Q*_n - Q0 ≈ (beta_n - beta_0)' dQ/dbeta`, which is not. This is the same structure as the X21
finding for WP302 (a linear, not second-order, remainder).

The paper itself flags it: Appendix F (p. 33) calls (v) "a technical condition ... sufficient ... not
necessary", and the simulations report SEs that "had poor performance, often underestimating the
true variability" (Section 4.1, p. 12) and "the poor behavior of the confidence intervals in both
simulations" (Discussion, pp. 17-18). The contract quotes both. The run measures exactly that.

**Confirmation probe** (`_x17_diag.py`, `_x17_diag.log`; binary law, in sample, R = 400, one
process):

| fit | n = 1,500: SE ratio / coverage | n = 6,000 |
| --- | --- | --- |
| per-arm, estimated `Qbar` (the subject) | 0.876 / 0.900 | 0.831 / 0.905 |
| the same curve **plus** `c' IF_beta`, `c = E[(1 - g0/G) dQ/dbeta]` (true `g0`) | 1.034 / 0.960 | 0.983 / 0.950 |
| per-arm, oracle `Qbar` (design fixed in advance) | 0.997 / 0.938 | 0.988 / 0.950 |
| ordinary TMLE, known `g0` (control) | 0.944 / 0.915 | 0.921 / 0.935 |

Adding the explicit generated-design term restores calibration at both sizes. The empirical
`sqrt(n) SD` (1.08, 1.14) lies between the per-arm curve SD (0.949) and the EIF SD (1.451): the
estimator is still more efficient than TMLE, but less than the reported curve claims. (The known-`g0`
TMLE runs a little short because `g0` reaches 0.005 on this law; it is a direction control only.)

## Options

| option | what it needs | verdict |
| --- | --- | --- |
| (a) fix a defect and re-run | there is no implementation defect | not applicable |
| (b) withhold per-arm intervals | the declared revert: `OAT_PER_ARM_INFERENTIAL = False`, the reason names the red cells, study published under `reporting`, docs say per-arm intervals are withheld | **recommended**. Declared before the run; the revert-flag cells are red; the red-cell rule's "genuine problem" here is a theorem condition that fails on the declared laws, not code |
| (c) report a corrected curve | `c = E[(1 - g0/G) dQ/dbeta]` needs a consistent full mechanism `g0` and the outcome learner's own influence function (only a parametric MLE has one). That rebuilds the full-`W` propensity OAT is designed to avoid, and no read source derives it for flexible learners or with the targeting step | not supported by a source; would need a new derivation (a new kind of limit argument, outside the natural-extension policy) |

**Recommendation: (b), the declared revert.** Keep the per-arm design and its points (superefficient
and consistent; bias equivalent in every cell). Every `oat` fit returns to `generated_design_plugin`,
with a reason that names condition (v) and the red cells. Open (or widen F19 to) a row for "the
generated-design term of the per-arm design", which needs either a source or the corrected curve of
option (c) with its own study. **X29 depends on the per-arm interval**, so it should pause or be
re-scoped to points only. This is a scientific decision for the user, as X21's was.
