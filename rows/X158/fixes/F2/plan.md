# X158-F2 fix plan: one functional for the continuous-dose MSM

Rev 1, 2026-12-07. Finding: [X158-F2](../../../../external-review/library-audit-2026-12-06/findings/X158-F2.md).
Pinned cleverly-tmle `4e57880a`. Depends on X158-F1 (label withheld, cleverly-tmle `claude/x158-f1`).

## Problem

`MSM.linear(doses=grid)` on a continuous treatment defines the plug-in and the Gram matrix with
trapezoid weights on the user's grid (`msm.py:1101-1127`), and the fluctuation's grid covariate
`h phi(d_j) / g(d_j | W)` is read at the same grid doses. The observed-dose covariate
`h(A) phi(A) 1{A in [d_1, d_K]} / g(A | W)` (`targeting.py:448-490`) is the efficient influence
function of the Lebesgue integral

    beta = argmin_b E int_{d_1}^{d_K} h(a, V) {B(phi(a, V)'b) - Q(a, W) phi(a, V)'b} da,

not of the trapezoid sum. A point evaluation of `Q(a, W)` at a fixed dose of a continuous
treatment has no influence function, so the trapezoid functional is not pathwise
differentiable. The estimate is the trapezoid functional of the targeted `Q*`, which differs
from the integral functional of `Q*` by a quadrature error in `(Q* - Q0) h phi`. That error
carries `1/g` along the grid and does not vanish with n. Measured (probe `p06_cmsm.py`): oracle
`Q`, grid (1.5, 2.5, 3.5), n = 8,000: spread 1.8 to 2.2 times the reported SE, bias 2.5 MCSE
from the trapezoid truth and 6 from the integral one. A wrong `Q` with a consistent density
misses the trapezoid truth by 5 MCSE. On a 41-dose grid of the same interval, the SE ratio is
0.97 to 1.01 (29 replicates), which confirms that the quadrature, not the variance formula, is
the fault.

## Estimand (the change users see)

The estimand is the integral above. `[d_1, d_K]` is its dose range and `h` its weight; both are
declared before the data, as now. The grid `doses=` no longer weights the doses: it gives the
range and a set of required breakpoints of the quadrature, so at least two increasing doses are
needed (today three). This is the continuous-treatment MSM of Neugebauer and van der Laan (2007),
with the projection weight integrated against Lebesgue measure, as the smoothed dose-response
curve already does (`docs/technical-reference/dose-response.md`, "Estimand": "as the shipped
continuous MSM does"). No backward compatibility: the trapezoid reading is removed, not kept as
an option.

## Construction

1. Build the rule after preparing the data and before any learner, as `DoseResponseTMLE._quadrature`
   does: density bins `default_density_bins(n)` or `density_bins`, their edges from
   `bin_edges(data.treatment, ...)`, breaks at the edges, the bin centres and the grid doses,
   clipped to `[d_1, d_K]`. Then a composite Gauss-Legendre rule with `nodes_per_piece` (default 8)
   on each piece. The binned density is log-linear between an edge and a centre, so `1/g` is
   smooth on each piece. A shared helper in `dose_response.py` (the existing
   `DoseResponse.quadrature` logic factored into a function of `(lower, upper, breaks, nodes)`)
   serves both estimators.
2. `MSMSet.evaluate` evaluates the design and the weight at the rule's nodes. `weights` =
   `h(node) x GL weight`, `clever_weights` = `h(node)`, `dose_values` = the nodes. The observed-dose
   arrays stay as they are. Everything downstream (`solve_projection`, `msm_coefficients`, the
   submodel, the stratified blocks, the simulated-confounding replay) is unchanged, because it
   already treats the columns as weighted dose nodes.
3. A doubling check, as for the dose curve: refit the plug-in projection of the targeted
   predictions on the rule with `2 x nodes_per_piece` and record the largest coefficient change
   over its SE as `quadrature_shift` on the MSM record. Above 0.05, add a note to
   `result.warnings` and raise `DataWarning`. To keep cost bounded, the doubled rule reuses the
   fitted nuisances: it predicts `Q` at the extra nodes. This needs the fine nodes in the
   counterfactual set up front, as the dose curve does (both rules' nodes predicted once).
4. Memory guard: the design is `(n, K, p)` at `K` nodes. Reuse `node_memory`'s idea: refuse
   before any learner when `n K (p + 3) 8` bytes exceed `max_memory_bytes` or the 4 GiB default,
   naming `nodes_per_piece` and `density_bins`.
5. `nodes_per_piece` is a keyword of `MSM.linear` and `MSM` (a quadrature setting, not part of
   the estimand), default 8.

## Tests (fast tier)

- Exact identity: on a finite exact law with a piecewise-linear dose density (the law of
  `tests/unit/test_dose_response.py`), the fit with the true density's bins and an oracle `Q`
  returns the integral projection to quadrature precision, and its influence curve matches a
  complex-step Gateaux derivative of the integral functional (the missing "nonlinear
  continuous-dose Gateaux oracle" of `msm-projections.md`), on a nonlinear `theta(a)`.
- Deliberate mutations, each of which must fail a check: trapezoid weights on the grid (today's
  code); a rule without the density breaks (fails the exactness check on the piecewise law); a
  grid covariate without the GL weight; dropping the observed-dose indicator `1{A in [d_1, d_K]}`.
- Nonzero witness: on the probe law, oracle `Q`, the plug-in equals the integral projection
  (within quadrature tolerance), not the trapezoid one; the two differ by more than 50 times the
  tolerance.
- Existing tests that pin trapezoid weights (`tests/unit/test_simulated_confounding_msm.py`
  `_DOSES` checks, `test_stratified_continuous_msm_exact.py`, `test_continuous_msm_*`) are
  updated to the integral definition; each change is listed in the PR.

## Studies

- The continuous-dose cells of `canonical-stratified-incremental-msm` (`double_robustness/continuous_*`)
  move: regenerate those cells only, with the study's declared seeds, through a runner brief
  after a study design review.
- Add a declared calibration family for the continuous-dose MSM to that study, or to the
  point-msm study: identity and logit links, marginal and stratum, oracle-free correct learners
  (a correct outcome regression and the declared sieve hazard), n = 2,000 and 8,000, R = 2,000,
  coverage and SE-ratio cells with a shrunken-SE control. It passes design review first. Only a
  passing calibration cell restores a `supported` interval (X158-F1). Otherwise the rows stay
  point-only.
- `point-msm` (T18) and the other MSM studies fit finite arms; they do not move (check: no
  continuous MSM in their declarations).

## Docs

`docs/technical-reference/msm-projections.md` ("On a continuous dose", the variations table and
the validation limits), the `MSM` and `MSM.linear` docstrings (`doses`, `nodes_per_piece`), the
user-guide sentence that describes the continuous MSM, and the evidence page's dose rows after
regeneration.

## Open questions for the plan review

1. Is the integral (Lebesgue measure on `[d_1, d_K]`) the right estimand, or should the declared
   grid stay the estimand with a refusal? The grid sum has no influence function, so this plan
   argues the integral.
2. Is a doubling check on the coefficients enough, or should the fit refuse above a threshold?
3. Should the observed-dose term use the same density reading as the node term (the corrected
   log frequency polygon), as the dose curve does? Check `density_at` against `_density_on`.
