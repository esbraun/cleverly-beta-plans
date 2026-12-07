# X157 coverage

Pinned cleverly-tmle main `4e57880a`. A verdict for every checklist item over the row's
surface (`IncrementalMean`, `IncrementalEffect`, `IPSIMethod`, `Incremental`, `IPSISet`,
`IncrementalSupport`, `check_incremental_support`, categorical incremental, `Stochastic`,
`Randomizer`, `RiskRatioTilt`, `longitudinal.IPSI` and `longitudinal/ipsi.py`). Probes are in
`probes/`; promise ids refer to [promises.md](promises.md). Exact checks hold to the stated
tolerance; asymptotic checks use the plan's smoke alarm rule (coverage below 0.90, or |bias| above
4 MC SE and above 0.1 outcome SD).

## C1 promise inventory

pass: [promises.md](promises.md), every promise with its check.

## C2 correctness

| item | kind | verdict | evidence |
| --- | --- | --- | --- |
| E1 delta = 1 is E[Y] (point) | exact | pass: estimate - mean(Y) = 3.3e-12; SE equals sd(Y)/sqrt(n) up to n/(n-1) | p02 |
| L3 delta = 1 is E[Y] (longitudinal IPSI, 5 nodes, complete data) | exact | pass: 0 difference on 300 fits, in sample and 5 folds | p09 |
| E3 both score equations solved | exact | pass: `ScoreCheck(passed, 5 equations, worst ratio 1.9e-3)` | p02 |
| D5 scale free; `{1: d}` = `d`; `{0: 1/d}` = `d` | exact | pass: 0 difference | p02 |
| D6 scalar multiplies the second sorted level; relabelled A and string, boolean labels | exact | pass (1e-8; differences at the logistic solver's tolerance) | p02 |
| C2 invariances: row order, non-default index, column order (in sample) | exact | pass, point and longitudinal | p02, p08 |
| contrast = difference of means | exact | pass | p02 |
| R1 study path = engine path; save/load | exact | pass | p02 |
| E5 categorical tilt rows sum to one | exact | pass by construction (`_tilt_general` divides by g @ f); the three-arm grid fits | p05 |
| E6 known g: incremental = `Stochastic(q_delta(g0))` | exact (to targeting tol) | pass: psi 1.9e-6, SE 9.7e-8 apart (targeting tolerance; SE 0.009) | p04 |
| E11 randomized policy over identical branches = plain policy | exact | pass | p04 |
| one-hot `Stochastic` = `Static(1)` | exact | pass | p04 |
| `Stochastic` DataFrame return on a point design | exact | **X157-F2** (read by position) | p04 |
| E4 known-truth smoke, point, factors 0.5, 2, 20, 1000, two overlaps | asymptotic | pass except one alarm: weak overlap, factor 1000 (coverage 0.875), which feeds **X157-F3** (label beyond evidence) | p06 |
| known-truth smoke, longitudinal IPSI 5 nodes, in sample and 5 folds | asymptotic | pass: coverage 0.947 to 0.967, |bias| at most 2.0 MC SE | p09 |
| E10 `RiskRatioTilt` natural course and closed forms | asymptotic | pass: rr 0.5 and rr 2 within 2 SE of the sample truth; natural course equals mean(Y) | p04 |
| TMLE against one-step ladder | asymptotic | not applicable: X145's ladder is reviewed for the ATE only (HOWTO) | |
| nonzero witness for terms that vanish at the truth | exact | pass via the library's own `tests/unit/test_categorical_incremental_exact.py` and `test_ipsi_exact_laws.py` mutation controls (read); X157 adds the relabel and scale-free witnesses, which fail under a swapped arm order | p02 |

## C3 input edge cases

| item | verdict | evidence |
| --- | --- | --- |
| factor 0, negative, NaN, inf, string, None | pass: `DataError` at construction | p03 |
| bool factor; colliding default names | **X157-F5** (nit) | p03 |
| scalar on 1 or 3 levels; unknown key | pass: refused before any learner, naming the levels | p03, p08 |
| constant treatment; continuous treatment | pass: `DataError` | p03 |
| extreme factors 1e-300 to 1e300 | pass: finite, approach the static regimes | p03 |
| string-coded treatment | pass for `Incremental`; **X157-F4** for `RiskRatioTilt` | p02, p04 |
| missing outcome | pass: in sample fits; cross-fitted refuses before any learner (documented contract) | p05 |
| weights, clusters (80), strata, known g, string labels | pass: fit, summary, to_frame, plot | p05 |

Remaining C3 items (1% treated, perfect separation, NaN in treatment, polars and Arrow input,
p > n) are run in `p10_edges.py` (pending).

## C4 errors and refusals

| item | verdict | evidence |
| --- | --- | --- |
| one-intervention `IncrementalEffect` (point and longitudinal) | **X157-F1** | p01, p08 |
| reference not among the interventions | pass: `DataError` in planned_fits and estimate | p01 |
| `g_bounds` on an incremental fit | pass: refused before any learner with the estimand reason | p05 |
| `IncrementalMean` with `repeats=2` refused after 40 fits | duplicate of X150-F3 (also-seen line added) | p05 |
| IPSI fluctuation settings, `ratio_trim`, `ratio`, `density_bins`, method tmle/sdr | pass: named refusals before any learner | p08 |
| `RiskRatioTilt` in typed requests; mixing `policies=` and `incremental=` | pass | p04 |
| `Stochastic` declarations and density checks; `Randomizer` checks | pass | p04 |
| planned_fits against fits made, every grid case | pass (no disagreement except the X150-F3 case) | p05 |

## C5 support-label honesty

| item | verdict | evidence |
| --- | --- | --- |
| T23 in sample, plain logistic learners | pass: `supported`, row T23 | p02 |
| instrumented (adaptive) learner in sample | pass: experimental under B2 | p05 |
| cross-fitted binary incremental | pass: experimental (no row) | p05 |
| known g: T31.incremental | pass | p04 |
| factor range beyond the studies | **X157-F3** | p03, p06 |
| point `RiskRatioTilt` | pass: experimental (rr_tilt rows are longitudinal) | p04 |
| longitudinal IPSI at 5 nodes, end of study | pass: experimental (G37 is repeated, 3 nodes) | p08, p09 |

## C6 scale

Pending: L0 ladders (R0, n, p) for the point route and the IPSI route run in this thread; point
R1 here; IPSI R1, R2, threads and default by runners (`brief-scale-ipsi-L1.md`). Evidence goes to
`rows/X137/audit-evidence-X157.md`.

## C7 API consistency

| item | verdict | evidence |
| --- | --- | --- |
| result surfaces on every grid case | pass | p05 |
| longitudinal `plot()` leaves its figure open | already X180's (LongitudinalResult open figure) | p08 |
| global state (RNG, warning filters, rcParams, thread pools) | pending (`p10_edges.py`) | |

## Tutorials

Pending: `schedules-and-intensity.ipynb`, `weekly-outcomes.ipynb`.
