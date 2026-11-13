# Fix-9 plan: MTP density-ratio tail weighting

Rev 1, 2026-11-13. Planner: Opus (cloud thread "Fix MTP density-ratio tail weighting", 3rxpsh).
Code read at cleverly-tmle `0ffb28e5` (origin/main); every `file:line` below is at that commit
unless it names another ref. X70's hazard-MTP code was read at branch `claude/x70-part-c`
(`92036ad`) with `git show`, never checked out. Plans repo read at `4f035d5` (three commits behind
main at planning time; the three are the Fix-10 opening and its merge, which do not touch this
row).

Probe scripts and their outputs are in `rows/Fix-9/probes/`. They import cleverly from the
working tree at `0ffb28e5` and a scratch law module (`law.py`). `patch.py` monkeypatches the
candidate grid and reconstruction into `cleverly.learners.density` (environment variables
`FIX9_PATCH`, `FIX9_GRID` in {`none`, `hybrid`, `refined`}, `FIX9_REPR` in {`step`, `mm`, `lm`},
`MMIN`, `WF`); `fix9plug.py` applies the same patch as a pytest plugin. The scripts were run from
`/tmp/claude-0/fix9-plan/`, so their `sys.path` lines need editing to rerun. Probe compute: about
6 CPU-hours on at most 3 processes, single-threaded BLAS.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| Defect evidence | plans branch `claude/project-thread-tkiwcw`, `rows/X70/design-review-c.md`, finding 1 and its re-review | the untruncated density-route IC gap (0.17 to 0.71 efficiency SDs at n = 2,000; 0.11 to 0.29 at 20,000), the halving-rule fall 0.85 against 0.25 to 0.41 gated, the sample maximum reading 0.008 against the EIF's 5.15 |
| X70 hazard-MTP code | cleverly-tmle `claude/x70-part-c` `92036ad`: `tests/unit/test_hazard_mtp_study_design.py:462-522` (`TestTheInfluenceCurveGap`), `tests/studies/hazard_mtp_law.py` (`Law.unit_curve`), `tests/studies/hazard_mtp_pilot.py` (`ic_gap` label), `tests/canonical/hazard_mtp/pilot.csv.gz` | the halving rule (`IC_GAP_FALL` = 0.5, bounds 0.30 and 0.10 at n = 2,000 and 20,000) and the test `test_the_untruncated_density_route_does_not` (516-518) that asserts the untruncated density route fails it |
| Binned density | `src/cleverly/learners/density.py` 1-53 (module docstring, "What the bins cost" 35-42), 86-120, 220-252 (`bin_edges`), 255-457 (`DensityDiagnostics`, `ConditionalDensity`), 459-610 (`MixedDensity`, `mass_between` 553-580), 614-700 (bin block, long expansion, hazard product), 728-900 (`_grid`, preflight, `_lookup` 890-900), 940-1110 (`fit_conditional_density`), 1112-1160 (`warn_if_unresolved`) | the shipped grid (equal-mass quantiles, `K = max(20, ceil(2 n^(1/3)))`) and the histogram reading `p_b / w_b` |
| Policy ratios | `src/cleverly/interventions/policy.py` 131, 1512-1660 (`lowered_ratio`, `mixed_ratio` with `mass_between` at 1633, `branch_ratio`), 1712-1960 (shift, scale, piecewise branches), 2867-2890 (`_refuse_undeclared_atoms`, rule B), 2995-3015, 4636, 5095-5110, 5195-5225, 5682, 5721 | every branch ratio reads `ConditionalDensity.density_at`; the crossing warning is called at 4636 and 5220 |
| Other density readers | `src/cleverly/interventions/joint_density.py` 1-95, 1029, 1150-1209 (`_collapse_paths`, `_bin_point`), 1360-1385, 1450-1500; `src/cleverly/estimators/_nuisance.py` 2000-2101, 2310-2370; `src/cleverly/longitudinal/sequential.py` 1245, 2160-2230; `src/cleverly/estimators/targeting.py` 443-449; `src/cleverly/estimators/dose_response.py` 643-667, 763-766; `src/cleverly/dose_response.py` 357-388; `src/cleverly/validation/longitudinal.py` 1180, 1199 | the vector, mixed, longitudinal, continuous-MSM and dose-response readers that assume a constant density within a bin |
| Configuration | `src/cleverly/methods.py` 450-459, 509-532; `src/cleverly/estimators/tmle.py` 1536; `src/cleverly/longitudinal/estimator.py` 4401, 4506; `src/cleverly/learners/library.py` 32-60; `src/cleverly/data/known_mechanism.py` 75 | `density_bins` and `ratio` options; the default library's boosting leaf floor (`min_samples_leaf` 20); a known continuous density is refused, so no study can supply a ratio |
| Exact-law fixtures | `tests/discrete_law_policy_point.py` 1-180, 264; `tests/discrete_law_shift.py` 80-90; `tests/discrete_law_shift_cde.py` 126-170; `tests/discrete_law_vector_density.py` 47-48 | every fixture reads the histogram exactly at its support points (the exactness condition at 11-19) |
| Studies | `tests/studies/canonical_policy_point_mtp.py` 406-489, `canonical_longitudinal_mtp.py` 364-380, 526-536, `canonical_longitudinal_sdr.py` 658-668, `canonical_shift_policies.py` 131, 311-338, `canonical_stratified_incremental_msm.py` 199, 369-396, `oracle_density_bins.py`; method-evidence pages listed in section 6 | entry points, explicit `edges_of` at `oracle_bins`, replicate counts and budgets |
| Plans guides | `guide/science.md`, `guide/studies.md` (Sizing 78-100, Red cells 61-76, Design rules 100-125), `guide/linear-remainder-audit.md` row 72 and 75, `guide/decisions.md`, `guide/process.md`, `TRACKER.md` rows 1b and 55, `rows/Fix-5/plan.md` rev 5 | process, sizing rule, the linear-remainder verdict, Fix-5's cells and order |

Requested, not read (no first-hand access from this machine; nothing below is cited from memory,
and section 2 derives every result it uses):

| source | exact locator wanted | for |
| --- | --- | --- |
| Díaz, Williams, Hoffman & Schenck (2023), *JASA* 118(542):846-857, doi:10.1080/01621459.2021.1955691 | Eq. (3) (density of `d(A, W)` by piecewise inverses), Section 5.4, Theorem 1 and its remainder | the EIF and the product remainder of 2.1, which this plan derives itself |
| Díaz & van der Laan (2011), *Int J Biostat* 7(1), Art. 38, doi:10.2202/1557-4679.1356 | Section 3 (pooled hazard density estimator) | the construction the module docstring cites |
| van Leer (1979), *J Comput Phys* 32(1):101-136, doi:10.1016/0021-9991(79)90145-1 | Sections 2-4 (MUSCL reconstruction, slope limiters) | the minmod-limited, mass-preserving piecewise reconstruction of 2.4 |
| Kooperberg & Stone (1991), *CSDA* 12(3):327-347, doi:10.1016/0167-9473(91)90115-I | Section 2 (log-spline density, linear tails) | prior art for log-linear tails |
| Haneuse & Rotnitzky (2013), *Stat Med* 32(30):5260-5277, doi:10.1002/sim.5907 | Section 3 (MTP identification) | identification, unchanged here |
| Scott (1979), *Biometrika* 66(3):605-610, doi:10.1093/biomet/66.3.605 | Eq. (2.4) (optimal histogram width `O(n^(-1/3))`) | the existing `default_density_bins` docstring; the core count stays |

## 1. Scope

### 1.1 Diagnosis, with reproduction on main

Law G (`probes/law.py`): `W1 ~ N(0, 1)`, `W2 ~ Bernoulli(1/2)`, `A | W ~ N(c(W), 1.5²)` with
`c(W) = 1 + 0.5 W1 + 0.5 W2`, `Y = Q0(A, W) + N(0, 1)` with
`Q0(a, w) = 0.5 a - 0.1 a² + w1 + 0.5 w2 + 0.3 a w1`, policy `Shift(+1)` uncapped. The ratio is
closed form, `r0(a, w) = phi((a - 1 - c)/1.5) / phi((a - c)/1.5)`, and so is the EIF
`D0 = r0 (Y - Q0) + Q0(A + 1, W) - psi0`; `psi0 = 0.7625`, efficiency SD 2.1803. Law T: the same
dose truncated to [-2, 4.5] with `Shift(1, cap=4.5)`; `psi0 = 0.80130`, SD 2.16387 (Monte Carlo on
4,000,000 draws, `probes/truth.json`).

Fits: point `TMLE`, correct outcome regression (OLS on `[1, A, A², W1, W2, A W1]`), no cross-fitting,
`max_iter=100`, `tol=1e-10`. The density route was run with an *oracle hazard* that returns each
row's exact bin probabilities (so only the representation is left), with a pooled logistic hazard,
and (later) with an interacted logistic and the default library's boosting settings. The gap is
`SD(IC - D0) / SD(D0)`, the X70 metric.

| route (shipped, `0ffb28e5`) | law G n = 2,000 (5 draws) | law G n = 20,000 (2 draws) | law T 2,000 | law T 20,000 |
| --- | --- | --- | --- | --- |
| density, oracle hazard, default K (26; 55) | 0.26 to 0.46 (median 0.31) | 0.37, 0.46 | 0.078 to 0.092 | 0.032, 0.039 |
| density, oracle hazard, `oracle_bins` K (320; 1,486) | 0.045 to 0.089 | 0.048, 0.052 | | |
| density, pooled logistic (common W slope) | 0.28 to 0.53 | 0.52, 0.81 | 0.17 | 0.17, 0.18 |
| classifier, logistic (correctly specified on G) | 0.026 to 0.037 | 0.010, 0.013 | 0.080 to 0.105 | 0.076, 0.078 |

(`probes/repro1.jsonl`.) **Where the error sits.** On law G the top equal-mass bin is
`[q(1 - 1/K), max]`: width 2.3 to 2.4 at n = 2,000 and 2.9 to 3.1 at 20,000, against a shift of 1.
It *widens* with n because `K` grows as `n^(1/3)` while the Gaussian tail spreads as
`sqrt(2 log n)`. A histogram is flat within a bin, so for rows with `a` and `a - 1` in that bin the
ratio reads exactly 1 while `r0` is 3 to 8; at the sample maximum it read 1.0 against 2.9 to 8.2 in
every draw. That bin holds 95 to 99% of the squared ratio error, and only 2 to 4% of all rows have
`a` and `a - 1` in one bin, so the shipped crossing warning (threshold 50%) never fires. The SE
overstates by 5 to 16% (SE/bound 1.05 to 1.16). With a wrong outcome regression (OLS on
`[1, A, W1, W2]`) the remainder `sqrt(n) E_n[(r_n - r0)(Q0 - Q_n)] / SD(D0)` is -1.0, -2.1 and
-5.8 SE at n = 2,000, 8,000 and 32,000 (`probes/drproxy0.jsonl`): the density route is not doubly
robust on an unbounded dose. More equal-mass bins (`oracle_bins`) cut the gap but leave it flat
(0.048 to 0.052) and still read 1.0 to 2.5 at the maximum.

**How it scales (exact bin masses, no learner, no targeting).** `probes/repr_h.py` and
`repr_l.py` give every row its exact bin masses and measure only the grid and the reading, as the
median over draws of `||r_n - r0||_n / SD(D0)` (equal to the IC gap's ratio term, since
`Var(Y | A, W) = 1`):

| law G, Shift(+1) | 2,000 | 8,000 | 32,000 | 128,000 |
| --- | --- | --- | --- | --- |
| shipped: equal-mass grid, histogram | 0.435 | 0.474 | 0.439 | 0.547 |
| equal-mass at `oracle_bins`, histogram | 0.140 | 0.146 | 0.078 | (memory) |
| refined grid (2.3), histogram | 0.245 | 0.238 | 0.091 | 0.071 |
| equal-mass grid, log-linear minmod (2.4) | 0.144 | 0.123 | 0.098 | 0.099 |
| refined grid, linear minmod with positivity cap | 0.164 | 0.135 | 0.050 | 0.044 |
| **refined grid, log-linear minmod (chosen)** | **0.084** | **0.0475** | **0.0207** | **0.0192** |
| refined grid at half width | 0.077 | 0.045 | 0.0197 | 0.0179 |
| refined grid at double width | 0.096 | 0.057 | 0.026 | 0.022 |
| dyadic quantile tails (floor 20), log-linear minmod | 0.106 | 0.048 | 0.025 | 0.026 |

The shipped error does not fall from n = 2,000 to 128,000. Neither a finer grid alone nor a
smooth reading alone fixes it: the grid alone keeps the flat-bin bias, and the reading alone
plateaus near 0.1 because one exponential piece cannot follow a quadratic log-density across a
bin 3 wide. Together they fall to 0.02 of the efficiency SD. On law T every candidate is small
(shipped 0.068 to 0.020; chosen 0.008 to 0.0002). On the stress case `Scale(1.25)` uncapped on law
G (where `E r0^4 = inf`) the shipped error is flat at 0.42 to 0.54, the chosen one 0.131, 0.113,
0.048, 0.080 (`probes/reprl2_scale0.jsonl`).

### 1.2 What ships

One representation for every binned conditional density in the package:

1. **Grid.** `bin_edges` returns a *tail-refined* grid: the equal-mass core of `K` bins, every
   core bin wider than `h = (e_K - e_0) / K` split into equal pieces no wider than `h`, then, from
   each end inward to the median, pieces merged until each holds at least `TAIL_ROWS = 20`
   observations. Edges stay whole-sample and fold-independent. `density_bins` (or the default
   `default_density_bins(n)`) sets the core `K`; explicit `edges=` are used as given.
2. **Reading.** `ConditionalDensity.density_at` and every other reader evaluate a
   mass-preserving, minmod-limited piecewise log-linear reconstruction of each row's bin
   probabilities (2.4). Bin masses are unchanged, so the fitted hazards, the pooled likelihood and
   `integrated()` are unchanged.
3. **Interval masses** are read in closed form (`ConditionalDensity.mass_between`), and every
   reader that integrated a density across part of a bin by "value times length" reads that
   closed form instead (`MixedDensity.mass_between`, the vector collapse paths).
4. **Removed:** `ConditionalDensity.crossing_fraction`, `warn_if_unresolved`,
   `_CROSSING_WARNING` and their calls. Their premise ("a binned density is constant within a
   bin") no longer holds, and a sub-bin shift is resolved by the reading.

Measured at the TMLE level with an oracle hazard (`probes/repro6.jsonl`): law G gap 0.037 to 0.072
(median 0.045) at n = 2,000 and 0.017, 0.021 at 20,000 (fall 0.42; root-n is 0.32); law T 0.030
to 0.038 and 0.007, 0.007 (fall 0.23). SE/bound 0.96 to 1.02. With the wrong outcome regression
the remainder proxy is 0.06, 0.10 and 0.03 SE at n = 2,000, 8,000 and 32,000 on G, 0.015, 0.007,
0.003 on T (`probes/drproxy0.jsonl`, `drproxy1.jsonl`). At the sample maximum of law G the
reading reaches 0.37 to 0.59 of `r0` at n = 20,000 (shipped 0.07 to 0.14), and the median of
`r_n / r0` over the top 1% of doses is 0.85 to 1.08 at n = 2,000 and 0.999 to 1.001 at 20,000
(shipped 0.22 to 0.29 and 1.30 to 1.72; `probes/witness.py`).

With learned hazards (single draws at n = 20,000, `probes/repro9.jsonl`):

| hazard learner | law | shipped | reading only | chosen (grid + reading) | double width | dyadic tails |
| --- | --- | --- | --- | --- | --- | --- |
| boosting, default-library settings, cross-fitted | G | 0.502 | 0.149 | 0.104 | 0.108 | 0.125 |
| same | T | 0.095 | 0.089 | 0.086 | 0.096 | 0.077 |
| logistic, bin indicators and per-bin W slopes | G | 0.449 | 0.153 | 0.169 | 0.180 | 0.176 |
| same | T | 0.096 | 0.091 | 0.160 | 0.097 | 0.104 |

The chosen design helps every learner on the unbounded law. On the truncated law it is neutral for
the boosting learner and costs 0.06 for the per-bin-slope logistic in this one draw, a learner that
is misspecified for a truncated location family and whose per-bin slopes are fitted from about 40
rows in the split tail bins. The oracle and boosting rows decide the design; the learned rows are
reported in the study (5.3) so the trade stays visible. The boosting fit at n = 20,000 costs 540
to 577 s against 310 s shipped (more bins in the long expansion).

### 1.3 Refused, and with which text

Nothing new is refused. The fix changes a nuisance estimator under the existing estimand, so every
composition that ran keeps running. Two existing behaviours stay and need their text checked:

- `bin_edges` keeps its `DataError` for a dose with too few distinct values (density.py:239-244);
  its message still names the requested core count.
- Rule B of `_refuse_undeclared_atoms` (policy.py:2884) compares distinct values with the core
  count `K` (policy.py:3007, 5103), not the refined count. Keep it on `K`: the rule asks whether
  the record can fill the requested resolution, and the refinement only adds tail pieces that each
  hold at least 20 rows.

### 1.4 Out of scope

- Hazard-learner consistency. A pooled logistic with a common W slope (or per-bin W slopes) is
  misspecified for a Gaussian location family, so its ratio is not consistent whatever the grid
  (1.2). The docs say the density route needs a hazard learner flexible enough for the law; the
  default library includes boosting.
- The classifier route (`learners/density_ratio.py`) and its default. The default `ratio` stays
  `"density"` (open question 1).
- The core bin count. `default_density_bins` stays `max(20, ceil(2 n^(1/3)))` (open question 6).
- X70's hazard-MTP estimator: it inherits the fix through `ConditionalDensity`; X70 re-reads its own
  rows (section 7).

## 2. Theory

### 2.1 Estimand, EIF, remainder

Observed `O = (W, A, Y)`, `A` continuous with conditional density `g(a | w)`, `Q(a, w) = E[Y | A = a,
W = w]`. A policy `d(a, w)` (here `Shift(delta)`, optionally capped) defines
`psi(P) = E_P[Q(d(A, W), W)]`. Write `g^d(a | w)` for the conditional density of `d(A, W)` given
`W = w`, which must be absolutely continuous with respect to `g(. | w)` (the positivity condition
the policy layer checks). The ratio `r = g^d / g` is the clever covariate. For an uncapped shift
`r(a, w) = g(a - delta | w) / g(a | w)`. For `Shift(delta, cap=u)` on a dose supported on
`[l, u]`, the moved piece contributes `g(a - delta | w) 1{a - delta >= l, a <= u}` and the held
piece (doses above `u - delta`, left in place) contributes `g(a | w) 1{a > u - delta}`, so
`r = g(a - delta)/g(a) 1{a - delta >= l, a <= u} + 1{a > u - delta}` (`probes/law.py:47-58`).

EIF: `D(P)(O) = r(A, W)(Y - Q(A, W)) + Q(d(A, W), W) - psi(P)`.

Remainder, derived here. For any `P^` with nuisances `(Q^, r^)` and the empirical `W` law,
`P0 D(P^) = E0[r^ (Q0 - Q^)(A, W)] + E0[Q^(d(A, W), W)] - psi(P^)`. The change of variables
`E0[f(d(A, W), W)] = E0[r0 f(A, W)]` gives `E0[Q^(d)] - psi0 = E0[r0 (Q^ - Q0)]`, so

`R2(P^, P0) = psi(P^) - psi0 + P0 D(P^) = E0[(r^ - r0)(Q0 - Q^)(A, W)]`.

By Cauchy-Schwarz `|R2| <= ||r^ - r0||_{P0} ||Q^ - Q0||_{P0}`. The TMLE is asymptotically linear
with influence curve `D(P0)` when (i) `||r^ - r0|| ||Q^ - Q0|| = o_P(n^(-1/2))`, (ii)
`||D(P^) - D(P0)||_{P0} -> 0`, which needs `||r^ - r0|| -> 0` and `||Q^ - Q0|| -> 0` (and, without
cross-fitting, a Donsker condition), and (iii) the targeting solves `P_n D(P^*) = o_P(n^(-1/2))`.
The IC-based variance is consistent under (ii). The X70 gap is an empirical estimate of
`||D(P^*) - D(P0)|| / SD(D0)`; with a correct outcome regression and `Var(Y | A, W) = 1` it is
`||r^ - r0|| / SD(D0)` to first order.

**The rate the ratio estimator needs.** With `Q^` at a parametric rate (correct model), (i) holds
for any consistent `r^`, and the binding requirement is (ii): the gap must go to zero, and the
X70 halving rule (gap at 20,000 at most half the gap at 2,000, a decade in n) asks for roughly
`n^(-0.3)` or faster. With `Q^` at `n^(-1/4)`, `r^` must reach `o(n^(-1/4))`. Double robustness
through the density alone (`Q^` inconsistent) needs `||r^ - r0|| = o(n^(-1/2))` *and*
`E0[(r^ - r0)(Q0 - Q_inf)] = o(n^(-1/2))`.

### 2.2 Linear-remainder verdict

**Not the linear form.** No regression in this estimator is fitted on an estimated index or a
generated regressor: the hazard learner regresses bin-stop indicators on `(W, bin)`, the outcome
regression regresses `Y` on `(A, W)`, and the policy is a declared known function. The remainder is
the product above. This matches `guide/linear-remainder-audit.md` row 72 ("product of the
density-ratio error and the outcome error ... no") and row 75 for the longitudinal MTP (sum over
nodes of products). Interval status stays `influence_curve` for point and longitudinal MTPs; no
interval moves to another kind, and the fix does not need a one-step correction of a linear
remainder.

### 2.3 Why the shipped representation fails on an unbounded dose

Shipped: `K = max(20, ceil(2 n^(1/3)))` equal-mass bins, histogram reading
`g^(a) = p_{b(a)} / w_{b(a)}`. Take a Gaussian conditional law with scale `sigma` and a shift
`delta > 0`. The top bin is `[q(1 - 1/K), max]`; in standard units its left edge is near
`z_K = sqrt(2 log K)` and its right edge near `z_n = sqrt(2 log n)`, so its width
`sigma (z_n - z_K)` grows like `(1 - 1/sqrt(3)) sigma sqrt(2 log n)`: it widens without bound.
Within it the histogram reads `r^ = 1` wherever `a` and `a - delta` share the bin, while
`r0(a) = exp(delta (a - c)/sigma² - delta²/(2 sigma²))` is at least
`exp(delta z_K / sigma - delta²/(2 sigma²))` there. The bin's mass is `1/K`, so its contribution to
`||r^ - r0||²` is of order `K^(-1) exp(2 delta z_K / sigma)`, which falls only like
`n^(-1/3 + o(1))` with a large `o(1)`: at law G's constants the factor `exp(delta z_K/sigma) / sqrt(K)`
is 1.08 at K = 26 and 0.76 at K = 101. Interior equal-mass bins add a relative error of order
`w_b |(log g)'|`, which also grows into the tails. Measured, the shipped error does not fall over
2,000 to 128,000 (1.1); the gap fails the halving rule, and the remainder with a wrong outcome
regression grows like `sqrt(n)` times a non-vanishing bias (-1.0, -2.1, -5.8 SE). Raising `K`
alone (`oracle_bins`, `n^(2/3)`) keeps a flat top bin and plateaus at 0.05.

### 2.4 The correction and why it meets the rate

**Reading.** For row `i` with bin probabilities `p_b`, widths `w_b`, centres `m_b`, let
`l_b = log(p_b / w_b)`, with `p_b` floored at the smallest positive double for the logarithm. The
secant between adjacent centres is `t_b = (l_{b+1} - l_b) / (m_{b+1} - m_b)`. The slope in bin `b`
is `s_b = minmod(t_{b-1}, t_b)`, where `minmod(x, y) = sign(x) min(|x|, |y|)` if `x` and `y` share a
sign and 0 otherwise; the first and last bins use `minmod` of the two secants nearest them. Within
bin `b`,

`g^(a) = p_b s_b exp(s_b (a - e_b)) / expm1(s_b w_b)`, and `p_b / w_b` when `s_b = 0`,

evaluated in log space for stability (`probes/mm.py`). Properties, each tested in section 4:

- **Mass preserving:** `int_{bin b} g^ = p_b` exactly, so `integrated()` is still one and the
  fitted hazards keep their meaning.
- **Exact for exponential pieces:** if `log g` is linear across three adjacent centres, the two
  secants agree, minmod returns the common slope, and the reading is exact on the middle bin.
- **No new extrema:** at a local extremum of `l_b` the secants differ in sign and the slope is 0;
  a bin next to an empty bin (probability at the hazard floor) also gets slope 0. A discrete law
  whose support bins are flanked by empty bins is therefore read exactly at its support points.
- **Local accuracy:** where `log g` is `C²`, the reading's error in `log g` is
  `O(w_b² sup |(log g)''|)`, except in the `O(1)` bins at local extrema of `log g` where the
  limiter sets the slope to 0 and the error is `O(w_b)` in an interval of width `O(w_b)`.

**Why log-linear and not linear.** A linear (MUSCL) reconstruction in density space is also mass
preserving and is exact at bin centres, but at an outer bin it either crosses zero (the ratio
`g(a - delta)/g(a)` then explodes: `probes/reprl_shift0.jsonl` reads 10^5 to 10^6 times the bound)
or, with a positivity cap, cannot follow an exponential tail (median gap 0.044 to 0.164 against
0.019 to 0.084 for log-linear, `probes/reprl2_shift0.jsonl`; on `Scale(1.25)` 0.133 against
0.080 at 128,000). The Gaussian tail is exponential in the dose to first order; log-linear pieces
represent it.

**Grid.** Core: the equal-mass edges of `K` bins. Width cap: `h = (e_K - e_0)/K`; a core bin of
width `w > h` is split into `ceil(w/h)` equal pieces. Count floor: walking from the top edge down to
the sample median, a candidate edge is kept only if the bin it closes holds at least `TAIL_ROWS`
observations; likewise from the bottom edge up. Core bins near the centre hold `n/K` rows and are
untouched. Hence every bin holds at least `TAIL_ROWS` rows (for `n >= TAIL_ROWS K`), and the bin
count `B` satisfies `K <= B <= 2K` before merging (`sum_b ceil(w_b/h) <= K + K`). Measured on law
G: `B` = 32, 51, 87, 136 for core 26, 40, 64, 101 at n = 2,000 to 128,000; outermost widths 1.2 to
2.1.

**Rate.** Split `||r^ - r0||` into the bins whose width is at most `h` and the count-limited outer
bins.

- *Width-limited bins.* On law G the range is `O(sigma sqrt(log n))`, so `h = O(n^(-1/3) sqrt(log n))`.
  The reading's relative error in `g` is `O(h²/sigma²)` uniformly (Gaussian `(log g)'' = -1/sigma²`),
  so the relative error of `r^` is `O(h²)` and its contribution to `||r^ - r0||` is
  `O(h² ||r0||) = O(n^(-2/3) log n)`. The limiter bins at the mode add `O(h^(3/2))`.
- *Count-limited bins.* The outer pieces holding about `TAIL_ROWS` rows each carry mass of order
  `TAIL_ROWS / n` and an `O(1)` relative error, so they add about
  `sqrt(TAIL_ROWS / n) r0(a_(n))`. On the Gaussian shift `r0(a_(n)) = exp(delta z_n / sigma + O(1))`
  with `z_n = sqrt(2 log n)`, which is `n^(o(1))`. Their contribution is `n^(-1/2 + o(1))`.

So, with exact bin masses, `||r^ - r0|| = n^(-1/2 + o(1))` on law G: faster than any `n^(-1/2 + e)`,
which meets the `n^(-1/4)` requirement and the halving rule. Measured: 0.084, 0.0475, 0.0207,
0.0192 over 2,000 to 128,000 (a factor 4.1 from 2,000 to 32,000, then a plateau whose level is the
subpolynomial factor of the count-limited bins). At the TMLE level the measured fall
over one decade is 0.42 on G and 0.23 on T.

General statement for the docs: if `log g(. | w)` is `C²` with bounded second derivative where
`r0` has mass and `E0[r0^4] < inf`, Hölder's inequality bounds the count-limited bins'
contribution `E0[r0² 1{outer bins}]` by `(E0 r0^4)^(1/2) P(outer bins)^(1/2) = O(n^(-1/2))`, so
`||r^ - r0|| = O(n^(-1/4))` from the representation, enough for the product condition with an
`n^(-1/4)` outcome regression. The Gaussian shift has every moment of `r0` and reaches
`n^(-1/2 + o(1))`. `Scale(1.25)` on a Gaussian has `E r0^4 = inf` (finite second moment), so it
is a reported stress case with no rate claim (1.1).

With a hazard learner the bin probabilities carry estimation error. Bins hold at least `TAIL_ROWS`
rows and the core holds `n/K`; with a consistent hazard learner the variance part of
`||r^ - r0||²` is of order `sum_b r0_b² / n_b * (n_b / n) = O(B / n) = O(n^(-2/3))` away from the
count-limited bins, so the representation never limits a consistent learner below `n^(-1/3)`.

**Double robustness through the density.** With `Q^` inconsistent, the remainder is
`E0[(r^ - r0)(Q0 - Q_inf)]`. The width-limited part is `o(n^(-1/2))`; the count-limited part is
`n^(-1/2 + o(1))` in the worst case, so root-n double robustness on an unbounded Gaussian is not
guaranteed to the letter. The measured proxy is at most 0.10 SE through n = 32,000 (shipped
-5.8 SE). On a truncated law `r0` is bounded, so the count-limited bins (mass `O(1/n)`) add
`O(1/n)` to the remainder and the width-limited bins `O(n^(-2/3) log n)`; both vanish after
multiplying by `sqrt(n)`. The docs state this condition in words.

### 2.5 Where intervals ship

Unchanged: point MTPs (`TMLE`, policy-point), continuous MTPs, longitudinal MTPs (`LTMLE`, `SDR`),
vector MTPs and the continuous MSM and dose-response readers ship `influence_curve` intervals on
the density route. The support rows (`_support_rows.py` T21, T22, T33.density, T34, G10.*,
G35.density, G36.density, G40, G41) keep their kind; their verdicts are recomputed from the
regenerated studies (section 5.4).

## 3. Code

### 3.1 `src/cleverly/learners/density.py`

- Module docstring 1-53: rewrite "What the bins cost" (35-42) to state the grid (core, width cap,
  count floor), the reading (2.4), its mass preservation and the rate condition in words. Keep "Why
  the edges come from the whole sample" (44-50).
- 86-93: delete `_CROSSING_WARNING` and its comment. Add `TAIL_ROWS = 20` with a comment: the row
  floor of an outer bin, equal to the default library's boosting `min_samples_leaf`
  (`learners/library.py:53`), below which a bin probability is estimated from too few rows.
- `bin_edges` (220-252): returns the tail-refined grid. Signature
  `bin_edges(values, n_bins, *, name=None) -> FloatArray`; `n_bins` is the core count. Internals:
  a private `_equal_mass_edges(a, n_bins, name)` holds the current body (quantiles, `np.unique`,
  the `DataError`, the 1e-9 pad); then the width split and the count floor of 2.4 (reference:
  `probes/grids.py:hybrid_edges` with `m_min = TAIL_ROWS`, `width_factor = 1`). The outer padded
  edges stay the core's. After the floor pass, a piece next to the core with fewer than
  `TAIL_ROWS` rows merges into its neighbour. A record with ties keeps whatever the floor leaves;
  it never produces an empty bin from a split *inside the core*. Docstring: the construction, the
  bound `n_bins <= len(edges) - 1 <= 2 n_bins`, and why (2.3).
- `ConditionalDensity` (283-457):
  - add a cached property `log_slopes` (`(n, B)`, the minmod slopes of 2.4) using
    `functools.cached_property` (the class is a frozen dataclass without slots, so the cache lives
    in the instance dict; `subset` and `dataclasses.replace` build a new object without it);
  - `density_at` (372-396): the log-linear reading through a private module function
    `_reconstructed(probabilities, edges, slopes, values) -> (rows,)`, zero outside the support as
    now;
  - add `mass_between(lower, upper) -> (n,)`: `sum_b p_b (exp(s_b (x1 - e_b)) - exp(s_b (x0 - e_b))) /
    expm1(s_b w_b)` over each bin's overlap `[x0, x1]` with `[lower, upper]`, the linear share when
    `s_b = 0`;
  - delete `crossing_fraction` (412-432);
  - docstrings: the class docstring keeps "evaluated arrays and no callables"; the reading is still
    a function of row `i`'s stored probabilities and the shared edges.
- `MixedDensity.mass_between` (553-580): `continuous_share * self.continuous.mass_between(...)`;
  docstring drops "constant within a bin".
- `_lookup` (890-900): the same reconstruction as `density_at`, computing the slopes of the
  probabilities it is handed (they are prediction-design probabilities that are not kept). Add
  `_lookup_mean(probabilities, edges, lower, upper)`: the mean reconstructed density on
  `[lower, upper]` (mass over length; the point value when `lower == upper`).
- `fit_conditional_density` (940-1110) and `predicted_at` (1036-1048): `predict_designs` entries
  may request interval means, as `(design, (lower, upper))` with two `(n, m)` arrays, for the
  vector collapse paths (3.3). Point requests are unchanged.
- `_grid` (737-758), `_table_size` (760-771), `hazard_design_bytes` (122-150),
  `_refuse_unaffordable` (152-218), `preflight_conditional_densities` (821-888): every size reads
  the refined grid's `B`, built from the values before any learner runs, never `n_bins`.
- `warn_if_unresolved` (1112-1160): delete, and remove it from `__all__` (80).
- `DensityDiagnostics` (255-280): unchanged fields; `n_bins` is `B`.

### 3.2 `src/cleverly/interventions/policy.py`

- 131: drop the `warn_if_unresolved` import.
- 4628-4641 (vector: the `changed` mask, its loop guard and the call at 4636) and 5212-5220 (point:
  the call at 5220 and its `resolution` argument, if nothing else reads it): delete the calls and any
  variable that only fed them; keep the comment's point about the natural course for the
  `_warn_outside_support` call that remains.
- `mixed_ratio` (1582-1650): unchanged code; `mass_between` at 1633 is now the closed form.
- Branch ratios (1712-1960) and `PolicySupport` (5682, 5721): unchanged; they read `density_at`.
- `_refuse_undeclared_atoms` and its two callers (2867, 3005, 5101): unchanged, on the core `K`
  (1.3).

### 3.3 `src/cleverly/interventions/joint_density.py`

- `_collapse_paths` (1150-1199): a collapse path carries the overlap interval
  `[max(lower, e_m), min(upper, e_{m+1})]` of its last dose instead of the point `_bin_point(...)`,
  with weight `jacobian * overlap` as now. Evaluation reads the mean reconstructed density over
  the interval (`_lookup_mean` through `predict_designs`), so `mean * overlap` is the exact
  integral of the reconstruction. Delete `_bin_point` (1201-1208) once nothing reads it.
- Docstrings 1-95 (paragraph at 76) and 938, and the comment at 1376-1382: replace "the binned
  density is constant on each bin" with the reconstruction; keep the zero-outside-the-edges contract.
- 1365-1377: unchanged call to `bin_edges` (now refined).

### 3.4 Other readers

- `src/cleverly/dose_response.py` 357-388: the quadrature docstring ("so that each piece sees a
  density that is constant in the dose") becomes "a density that is smooth within the piece". The
  Gauss-Legendre rule per piece is no longer exact for the density; the existing doubling
  diagnostic (`refine=2`) reports the quadrature error. Check that `nodes_per_piece` keeps that
  error below the diagnostic's threshold on the dose-response studies' laws; raise its default if
  not.
- `src/cleverly/estimators/targeting.py` 443-449, `estimators/dose_response.py` 763-766,
  `validation/longitudinal.py` 1180 and 1199, `estimators/_nuisance.py` 2085-2089,
  `longitudinal/sequential.py` 2185-2186: no code change; they read `density_at` and `bin_edges`.
- `src/cleverly/methods.py` 450-459, `estimators/tmle.py` 1536, `longitudinal/estimator.py` 4401:
  `density_bins` docstrings say it sets the core count and that outer bins are refined.

### 3.5 Test fixtures (no estimator semantics change)

The exact-law fixtures read the histogram at support points that share bins with nonzero
neighbours. Under the reconstruction their reading moves; the probe (`fix9plug.py`, reading only)
fails 38 tests in six files (`tests/unit/test_policy_point_exact.py`,
`test_influence_gateaux_shift.py`, `test_shift_submodel.py`, `test_density.py`,
`test_density_bins_consistency.py`, `test_mtp_atoms.py`). The fix is in the fixtures, not the
tolerances: give every support point its own bin flanked by empty bins (probability at the hazard
floor), keeping each support bin's width so the exactness condition (`discrete_law_policy_point.py`
11-19) still holds. Then minmod returns slope 0 in every support bin and the reading equals
`p_b / w_b` there exactly (checked to 7e-16 with `probes/mm.py` on an interleaved unit grid; witness W3d in 4.1).
Fixtures: `discrete_law_shift.EDGES` (84-87), `discrete_law_shift_cde.EDGES` (166),
`discrete_law_policy_point` grids `UNIT`, `MULTIPLICATIVE`, `BINARY`, `THREE_LEVEL` (and the
non-flanked bins of `PIECEWISE`), `discrete_law_vector_density.EDGES` (48), the laws in
`tests/longitudinal_mtp.py` and `test_mtp_atoms.py`. `check_exactness` (264) adds the assertion
that each support bin's neighbours carry no support point. Tests that assert the histogram itself
(`test_density.py::TestEvaluation::test_a_probability_becomes_a_density_by_its_bin_width`,
`test_it_is_constant_within_a_bin` at 100, crossing tests 196-209) are replaced by the witnesses of
4.1.

## 4. Tests

All fast tier unless stated. A new test-side law module `tests/mtp_density_tails_law.py` holds laws
G and T (closed-form `r0`, EIF, truth by quadrature rather than Monte Carlo), the oracle hazard
(exact bin probabilities from the law, `bin_design = "index"`), the correct and wrong outcome
regressions, and the shipped equal-mass histogram as a study-local reference reading. It shares no
code with `src/`.

### 4.1 Exact-law witnesses (`tests/unit/test_density_reconstruction.py`, new)

| id | witness | target | mutation that must fail |
| --- | --- | --- | --- |
| W1 | **IC gap falls with n on an unbounded Gaussian dose.** Law G, `Shift(+1)`, oracle hazard, correct Q, fixed seeds: 5 fits at n = 2,000 and 2 at 20,000 (about 10 s). Median gap at 2,000 at most 0.10, each 20,000 gap at most 0.04, and 20,000 median at most 0.5 times the 2,000 median. Same on law T with bounds 0.06 and 0.015 | measured 0.037 to 0.072 and 0.017, 0.021 (G); 0.030 to 0.038 and 0.007 (T) | (a) equal-mass grid restored (monkeypatch `bin_edges` to `_equal_mass_edges`): representation error alone about 0.1 at 32,000 (1.1), above 0.04; (b) histogram reading restored: about 0.25; (c) both: 0.37, 0.46 |
| W2 | **Tail weight at the sample maximum.** Law G, exact bin masses into a `ConditionalDensity` (no fit), five fixed seeds. At n = 20,000 the median over seeds of `r_n / r0` at the largest dose is at least 0.40, and `r_n` there is not 1 (differs by more than 0.5). At n = 2,000 the median of `r_n / r0` over the top 1% of doses is in [0.8, 1.25] for every seed | 0.37 to 0.59 (median 0.47); top 1% 0.85 to 1.08 | equal-mass grid: max median 0.26, top 1% 0.45 to 0.58; histogram on the refined grid: max 0.07 to 0.14 and reads exactly 1; shipped: both (`probes/witness.py`) |
| W3a | Mass preservation: `mass_between(e_b, e_{b+1}) = p_b` to 1e-12, and a 20,001-point quadrature of `density_at` over each bin agrees to 1e-6, on random probabilities with nonzero slopes | exact | integrating the old linear share in `mass_between` fails (nonzero slope) |
| W3b | Exponential exactness: bin masses of a truncated exponential law on unequal widths are read back exactly (relative 1e-10) inside every interior bin | exact | slope set to 0 fails; slope sign flipped fails |
| W3c | Limiter: a bin whose two neighbours both have lower `l_b` reads constant; a monotone run uses the smaller secant | exact | central secant instead of minmod fails |
| W3d | Empty-bin flank: support bins flanked by floor-probability bins read `p_b / w_b` exactly at every point of the bin | exact (7e-16 in the probe) | dropping the zero-neighbour rule (secant from the nonempty side only) fails |
| W3e | One representation: `_lookup(p, edges, v)` equals `ConditionalDensity(p, edges).density_at(v)` row by row; `_lookup_mean` times length equals `mass_between` | exact | a histogram `_lookup` fails |
| W3f | `MixedDensity.mass_between` equals the closed form on a mixed law with a nonzero slope in the partial bin | exact | linear share fails |
| W4a | Grid: every non-core bin holds at least `TAIL_ROWS` rows on law G at n = 2,000 and 20,000; every bin is at most `max(h, width at the floor)` wide; `K <= B <= 2K` | construction | dropping the count floor fails the row count; dropping the split fails the width |
| W4b | Grid shrinks in the tail: the top bin's width at 20,000 is smaller than at 2,000 on law G | refined widths shrink | equal-mass grid: 2.3 to 2.4 then 2.9 to 3.1 (grows) |
| W4c | Explicit `edges=` are used verbatim; edges are whole-sample (identical across folds) | unchanged contract | |
| W4d | The memory preflight reads `B`: a request sized between `K` and `B` refuses | | preflight on `n_bins` passes and fails |
| W5 | Vector collapse path: on `discrete_law_vector_density` with a collapsing piece whose interval cuts a bin with nonzero slope, the joint ratio equals the closed-form integral of the reconstruction | exact | point read at the bin centre times overlap fails (nonzero because the slope is nonzero) |
| W6 | **Remainder with a wrong outcome regression.** Law G, n = 8,000, fixed seed, oracle hazard, OLS Q on `[1, A, W1, W2]`: `sqrt(n) E_n[(r_n - r0)(Q0 - Q_n)] / SD(D0)` within ±0.3 | 0.10 measured | shipped -2.1 |
| W7 | Longitudinal reuse: a one-node `LTMLE` and `SDR` MTP on law G read the same ratio array as the point fit on the same rows and folds | identity | |

Capped-shift masks (moved piece `a - delta >= l, a <= u`, held piece `a > u - delta`) are
unchanged code with existing witnesses (`test_shift_submodel.py` cap tests,
`test_influence_gateaux_shift.py[+1 (cap 2)]`); W1 on law T exercises them at a nonzero ratio.

### 4.2 Rewritten tests

- `tests/unit/test_density_bins_consistency.py`: the tail-error-shrinks test runs on the refined
  grid and reading, and the fixed-20 mutation stays; add the equal-mass mutation.
- `tests/unit/test_density.py`: remove the constant-within-a-bin test (100) and the crossing tests
  (196-209); W3 replaces them.
- `tests/unit/test_vector_density_route.py` 1012, 1033 and `tests/e2e/test_oracle_shift.py` 278:
  re-derive any number that assumed the histogram from the reconstruction, or move the law onto a
  flanked grid; never loosen a tolerance.
- Fixture tests of 3.5 must pass unchanged in tolerance after the fixture edit.
- `tests/studies/oracle_density_bins.py` docstring (its "error O(1/K)" argument): restate for the
  reconstruction; keep `oracle_bins`.

### 4.3 Checks before handoff

`pytest -q -n auto --dist loadgroup` (fast suite), `ruff`, `mypy`, `nox -s docs`, the prose
procedure for every doc change (`python -m tests.prose`, judge, `--update`, ledger reasons), and
`tests/unit/test_study_provenance.py` for the new study's module list.

## 5. Studies

### 5.1 New registered study `mtp-density-tails` (point TMLE, gated)

Laws G (unbounded, `Shift(+1)`) and T (truncated to [-2, 4.5], `Shift(1, cap=4.5)`), as in
`tests/mtp_density_tails_law.py`. Oracle hazard at the default core count; correct outcome
regression unless the cell says otherwise; no cross-fitting (the oracle hazard is not estimated).
Distinct named seed streams per cell family and for controls.

| family | cells | n | R per law | rule | control and its target failure |
| --- | --- | --- | --- | --- | --- |
| primary | estimate, SE, coverage | 2,000 | 1,000 | reported summary | none |
| `ic_gap` (gated) | gap per fit | 2,000 and 20,000 | 40 and 10 | median at 20,000 at most 0.5 times median at 2,000; median at 2,000 at most 0.10 (G) and 0.06 (T); each 20,000 gap at most 0.04 (G) and 0.015 (T) | pre-fix reading (equal-mass grid, histogram, same oracle masses, same Q, computed study-locally from the fit's `Q*`), own seeds: must fail the fall rule and the 2,000 bound (expected 0.31 and 0.37 to 0.46 on G) |
| `interval_calibration` (gated) | SE ratio, coverage | 2,000 | 3,200 | SE ratio 99% bootstrap interval inside [0.93, 1.07], coverage in [0.92, 0.98] | shrunken SE x 0.70, own seeds, R = 1,000: SE ratio 0.70 and coverage near 0.83 |
| `double_robustness` (gated) | bias, SE ratio, coverage | 8,000 | 3,200 | as calibration, with wrong Q (OLS on `[1, A, W1, W2]`) and the oracle density | (a) both wrong (density `N(1 + 0.5 W2, 1.5²)`, ignoring W1), R = 1,000: bias 2.0 SE (G) and 1.8 SE (T) by exact-law Monte Carlo (`probes/bothwrong.py`), coverage near 0.5; (b) wrong Q with the pre-fix reading (one-step on the pre-fix ratio, study-local), R = 1,000: remainder -2.1 SE on G, coverage near 0.45 |
| reported | `ic_gap` for `Scale(1.25)` on G; `ic_gap` with the boosting hazard (default-library settings, cross-fitted) at 2,000 (20) and 20,000 (5); `ic_gap` with the per-bin-slope logistic at 2,000 (20) and 20,000 (10); the pre-fix reading at `oracle_bins` | as stated | reported, not gated | none |

A pre-fix arm cannot be fitted through `TMLE` (the package has one reading, and a known continuous
density is refused at `known_mechanism.py:75`), so the pre-fix controls are computed study-locally
from the same oracle bin masses: the gap from `r_step (Y - Q*) + Q*(d) - psi*`, and the DR control as
the one-step estimator with the pre-fix ratio. Both target the representation, which is what the
controls must show.

**Pass probabilities, computed in the design test.**

- Calibration and DR positive cells (four gated arms). With `sigma_R = 1/sqrt(2R)` for the SE
  ratio, a cell at target passes with probability `2 Phi(0.07/sigma_R - 2.576) - 1`: 0.991 at
  R = 3,200, so the family of four passes with probability 0.963 (at least 0.95, the arm-pooled
  rule's target), and each cell is above 0.90. (At R = 2,400 the formula gives 0.977, and the
  guide's 0.95 there allows for heavier tails; the design test computes the probability from the
  pilot's kurtosis and raises R in multiples of 400 if the family falls below 0.95.) Coverage at
  R = 3,200 has SD 0.0039, so the [0.92, 0.98] band is 7.8 SD from 0.95.
- Controls: the shrunken-SE control fails the band with probability 1 to machine precision; the
  DR controls at bias 1.8 to 2.1 SE read coverage near 0.45 to 0.55, below 0.92 with power above
  0.999 at R = 1,000. Each control's power is computed in the design test from the exact law.
- `ic_gap`: a 40/10-draw pilot per law on the `diagnostic` stream fixes the pass probability of
  the halving rule by bootstrap over draws; the design test requires at least 0.90 and raises the
  draw counts (cost negligible) if not. From the probe (G median ratio 0.42, draw SD about 0.01 at
  2,000 and 0.003 at 20,000), the planned counts give about 0.99 on G and about 1 on T.

**Ladder.** n = 2,000 and 20,000 for the gap (X70's sizes), 2,000 for calibration, 8,000 for
double robustness (where the shipped remainder is -2.1 SE, so the contrast is visible).

**Red-cell reading, declared before the run.** A red `ic_gap` row on law G or T is a defect
suspect: diagnose with paired fits on fresh seeds and the exact-mass harness (`probes/repr_h.py`
pattern) before any rerun. A red calibration or DR positive row is a finite-sample red only when its
SE-ratio 99% interval contains 1, its coverage is consistent with 0.95 and the diagnosis finds no
defect; it then goes to `reporting` with an owner row. A control that passes its positive rule is a
design bug (the control does not measure the representation) and blocks the declaration. Reported
rows are never gated.

**Budget (4-core cloud runner).** Per-fit cost measured with the oracle hazard: 0.3 to 0.4 s at
2,000 (shipped and patched; `probes/timing10.jsonl` for the study primaries, `repro*.jsonl` `sec`
fields), assumed 1 s at 2,000 and 3 s at 8,000 and 20,000 with the IC computations. Primaries 0.6
CPU-h; calibration 1.8 plus control 0.6; DR positive 5.3 plus controls 1.7 and 0.5; `ic_gap` 0.1;
reported boosting cells 2 laws x (20 x 13 s + 5 x 560 s) = 1.7; calibration pilots (4 x 400) 0.9.
Total 13.2 CPU-h, **16.5 CPU-h with a 25% margin**, about 4.5 h wall on 4 cores. The design test
re-measures per-fit time before the declaration.

### 5.2 Validation-grid and evidence

The study gives the point-MTP density route on an unbounded dose its own validation-grid rows
(laws G and T), and the evidence page `docs/technical-reference/method-evidence/mtp-density-tails.md`
(new) states laws, cells, controls, verdicts and the rate condition of 2.4.

### 5.3 Existing registered studies the change moves (regenerate, once, last)

Every study whose fits read a binned density moves: through the reading everywhere, and through the
grid where the study uses the default or `bin_edges` (studies that pass `edges_of` at `oracle_bins`
now get the refined grid at that core count, because `bin_edges` itself changes).

| study | why it moves | budget (CPU-h) | source of the budget |
| --- | --- | --- | --- |
| `vector-mtp` | density cells (`T33.density`, `T34`) | 124 | `canonical_vector_mtp.py:160-215` (density cells 68 + 43 + 9 + 2) |
| `mtp-boundaries` | `G10.*` density cells; Fix-5's law B | 70 | study `BUDGET` (python_total 69.9) |
| `mtp-pricing` | learned density (`G40`), Fix-5 cells | 148 | study `BUDGET` (python_total 148) |
| `mtp-tuning` | oracle density on the density route | 26 | study `BUDGET` (python_total 26.3) |
| `dose-response` | `density_at` at fixed doses, quadrature | 50 | evidence page (33.7 + 16.2) |
| `dose-response-npcausal` | the Python side only; the R side is unchanged and its resume key reuses it | 3 | evidence page 256 |
| `policy-point-mtp` | `T22`; about 18,000 fits at 0.3 to 2 s | 4 | measured primary 0.34 to 0.40 s, counts from the study |
| `longitudinal-mtp` | `G10` continuous scenarios; about 16,000 fits at up to 1.4 s | 6 | measured 0.35 to 1.36 s |
| `longitudinal-sdr` | continuous SDR scenarios; about 35,000 fits at up to 0.7 s | 5 | measured 0.06 to 0.67 s |
| `shift-policies` | `T21`, the RM18 comparator density row | 4 | measured 0.5 to 4.8 s, 2,000 fits |
| `stratified-incremental-msm` | continuous MSM dose cells (`targeting.py:443-449`) | 1.5 | measured 0.06 s primary; dose cells 2,000 |
| Fix-5 `mtp-policy-variance` | density cells on law B with the oracle hazard | in Fix-5's 78 | `rows/Fix-5/plan.md` 6.5 |

Total about **442 CPU-h** (about 110 h wall on one 4-core runner, or spread across runners), plus
the new study's 16.5. If Fix-5's declared run happens after Fix-9 PR 1 (section 7), the
`mtp-pricing` and `mtp-boundaries` regenerations fold into Fix-5's runs for the cells Fix-5 owns
and the rest of those studies regenerate once, last. Also check, and regenerate only if a density
fit is present: `ovb_limit_coverage` (discrete doses, `density_bins = len(DOSES)`), `support_cases`
(`density_bins = 5`), and any continuous-MSM projection study that fits a dose density. The
implementer lists, per study, whether a declared phase fits a binned density before queuing it;
a study with none is not regenerated.

`shift-policies` reports the RM18 comparator density row (`docs/roadmap.md` 510, owner reading
"cleverly density representation"): after regeneration, re-read it; if the gap closes, the owner
row closes in the same PR.

## 6. Docs

- `docs/technical-reference/point-treatment-tmle.md` 2334-2440: the MTP section's bin-count text
  (2393-2403) and the SE-probe table (2427-2440) describe the grid and reading of 2.4, the rate
  condition in words, and the measured gaps; numbers come from the new study.
- `docs/technical-reference/longitudinal-tmle.md` 756, 766-806, 1933-1935: same for the node
  densities.
- `docs/user-guide/estimands.md` 461-476 (the "suits a flexible classifier when the bins are too
  coarse" advice) and 610: say what the density route does now, that it needs a hazard learner
  flexible enough for the dose, and when the classifier route is the better choice, for the
  data-scientist reader.
- `docs/examples/interventions.ipynb`: the cells that mention bins or the crossing warning; rerun
  the slow refit cells (`pytest -q tests/unit/test_documentation_runtime.py -k interventions -m slow`).
- Method-evidence pages, each after its regeneration: `point-modified-treatment-policies`,
  `longitudinal-modified-treatment-policies`, `continuous-modified-treatment-policies` (the RM18
  bullets near 120-145), `vector-modified-treatment-policies`, `mtp-boundaries`, `mtp-pricing`,
  `mtp-tuning`, `sequentially-doubly-robust-estimation`, `dose-response`, `dose-response-npcausal`,
  `stratified-incremental-msm`, `validation-grid`; new `mtp-density-tails`.
- `docs/technical-reference/index.md` and `evidence.md`: the new study's row.
- `docs/roadmap.md` 510: the RM18 owner row, if the regeneration closes it.
- Docstrings of 3.1 to 3.4; module docstring of `tests/discrete_law_policy_point.py` (11-19) for
  the flanked support bins.

## 7. Order of work and dependencies

1. **PR 1, code and tests** (cleverly-tmle): 3.1 to 3.5, section 4, docstrings and the doc pages
   that describe the representation (no study numbers). Gate: fast suite, docs build, prose.
2. **PR 2, new study** `mtp-density-tails`: law module, design test with pass probabilities,
   pilots, declaration commit, declared run (16.5 CPU-h), artifacts, evidence page, grid rows.
   Depends on PR 1.
3. **Fix-5 interaction.** Fix-5 (rev 5, stage 5 sizing) declares `mtp-policy-variance` and reruns
   `mtp-pricing` and `mtp-boundaries` cells on the density route with the oracle hazard on law B.
   Recommended order: Fix-9 PR 1 lands before Fix-5's declaration commit; Fix-5 re-runs its pilots
   on the new code (its sizing reads the pilot rows, which the reading moves) and declares once.
   This avoids running Fix-5's 78 CPU-h twice and folds Fix-5's cells of `mtp-pricing` and
   `mtp-boundaries` into one regeneration. Fix-5's variance option itself is untouched by Fix-9.
4. **X70 interaction.** X70's density cells read `ConditionalDensity`, so they inherit the fix.
   On branch `claude/x70-part-c`,
   `TestTheInfluenceCurveGap::test_the_untruncated_density_route_does_not`
   (`tests/unit/test_hazard_mtp_study_design.py:513-518`) asserts that the untruncated density
   route fails the halving rule; after Fix-9 merges it should flip. X70 re-reads it on rebase:
   re-run its `ic_gap` pilot (`tests/studies/hazard_mtp_pilot.py`, rows in
   `tests/canonical/hazard_mtp/pilot.csv.gz`), turn the untruncated row from the failing witness
   into evidence of the fix (gated under the same halving rule, or reported with the passing
   reading), and keep its truncated-law gating as decided. Fix-9 does not edit X70's branch.
5. **PR 3, regenerations** (5.3), queued once, last, after PR 1, PR 2, Fix-5's declared run and
   any other row that moves those inputs. Each regeneration PR updates its evidence page and
   validation-grid rows; the support-row verdicts are recomputed by the fast suite from the new
   artifacts.

## 8. Open questions

1. **Default `ratio` stays `"density"`?** Recommend yes. With a correctly specified logistic the
   classifier route is best on law G (gap 0.010 to 0.013 at 20,000), but on law T a logistic
   classifier is misspecified and flat (0.076 to 0.078), and a stacked classifier is not available
   with a declared mechanism. With the fix, the density route with a flexible hazard learner is
   consistent on both laws (boosting: 0.104 G, 0.086 T at 20,000).
2. **Fixed-dose readers share the reconstruction** (continuous MSM, dose-response, validation log
   loss)? Recommend yes: one representation, and a histogram at a fixed dose has the same tail bias.
3. **`TAIL_ROWS` = 20 or 10?** Recommend 20. A floor of 10 (with dyadic quantile tails) read slightly better with exact
   masses at small n (0.073 against 0.084 at 2,000; `probes/reprh_shift0.jsonl`), but learned bin probabilities from fewer than 20 rows are
   noisy, and 20 matches the default boosting leaf.
4. **Studies keep explicit `oracle_bins` edges?** Recommend yes: `edges_of` keeps
   `bin_edges(a, oracle_bins(n))`, which now returns the refined grid at that core count, so the
   regenerated studies measure the shipped construction.
5. **Order with Fix-5.** Recommend Fix-9 PR 1 before Fix-5's declaration (7.3).
6. **Core count.** With a smooth reading, a variance-optimal core count would grow more slowly
   than `n^(1/3)`. Recommend keeping `default_density_bins` unchanged in this row: the measured
   rates meet the target, and changing the core count moves every study for a gain the probes did
   not measure.
7. **Crossing warning.** Recommend removal without a replacement heuristic (1.2 item 4); the
   positivity diagnostics in `PolicySupport` stay.
