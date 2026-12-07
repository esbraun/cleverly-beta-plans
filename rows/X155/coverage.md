# X155 coverage

Pinned cleverly-tmle main `4e57880a`; probes after F1 ran on the F1 branch (sizing only). Verdict
per checklist item: pass, a finding id, or n/a with the reason. Promise ids are `promises.md`'s.

## C1 Promise inventory

pass: `promises.md` (TR, SR, VM, RZ01-RZ05, docstrings). Tutorials: the roster assigns X155 no
notebook; the TR's opening example runs (p06 baseline).

## C2 Correctness

| item | verdict | evidence |
| --- | --- | --- |
| P1 direct fits no mechanism | pass | `test_a_direct_fit_learns_each_node_and_fits_no_mechanism`; p08 R-D3 refusals; p06 |
| P2 analytic parity with `tmle`, `target_weights`, `LTMLE` | pass | `test_riesz_parity.py`, `test_the_weighted_analytic_fit_is_ltmle`; p11 analytic 0.37638 vs LTMLE 0.37647 (covariate submodel, within D15's tenth of an SE) |
| P3 direct against analytic on a known law | pass | p04: 200 reps, n = 1,000, mean difference -0.0003, SD 0.0053 (one sixth of the estimate's SD) |
| P4 targeted curve mean zero | pass | `test_riesz_exact.py`, `test_riesz_targeting.py` |
| P5 representer balance on the dictionary | pass | p05: stored rho meets the Lasso KKT on every fold and member to 7e-13 x r; stored alpha = b rho exactly |
| P6 storage order and products | pass | `test_riesz_exact.py`, `test_riesz_longitudinal.py`, persistence checks |
| P7 known truth, MC smoke | pass, no alarm | p04 direct: bias -0.2 MC SE, coverage 0.955, SE/SD 0.99; analytic: -0.1 MC SE, 0.965. p11b regimen means on three draws track LTMLE |
| P8 invariances | X155-F3 (minor) | p06: column and adjustment order, index, dtypes (float32 to 2e-11), bool/int8/Int64, dotted names, string treatment labels exact; arm relabelling off by 0.12 SE on the direct route (exact on analytic). Row order: n/a, folds follow position and a hand-built split plan is refused. Integer column labels crash: X147-F5, not refiled |
| P9 path agreement | pass | p06, p11: seed repeat, `n_jobs=4`, save/load exact on point and regimen; `max_memory_bytes` refused with a reason (no guard runs) |
| P10 nonzero witnesses | pass | `test_riesz_longitudinal.py` T-CENS/T-CAT, `test_riesz_mar.py`, `test_a_constant_arm_cell_breaks_parity_by_design` |

## T3

| item | verdict | evidence |
| --- | --- | --- |
| direct, analytic, provided routes | pass | p08 (analytic on every fuzzer case), SR R-P1 tests; provided refuses at fit (R2) |
| nested functionals | pass | `test_riesz_nested.py` |
| balance on the dictionary | pass | P5 |
| analytic against direct on a known law | pass | P3 |
| dictionary width guards | X155-F1 (blocker, fixed in #1035), X155-F2 (major) | p01, p02 |
| dictionary kinds D2 | pass for labels/inference of fixed, B-spline and appendix; X155-F4 for a declared cosine sieve | p10 |
| unseen levels D4 | pass | p07 rare level |

## C3 Input edge cases

pass with clean refusals (p07): n below the folds, n = 40 and 1% treated (`DataError`, no
minimizer), NaN and inf, all-zero outcome, a continuous outcome without `q_bounds`. Constant and
duplicated covariates dropped with a warning. String, boolean and categorical columns fit.
Perfect separation (p14): no overlap at all reads supported with the interval withheld for an
unsolved representer and no word on overlap, though `Tails.extreme` fires: X155-F6 (minor).

## C4 Errors and refusals

pass after F1: p08 ran every X145 fuzzer case x estimand x 8 option sets (691 lines): 0
plan/fit disagreements, 0 crashes, every refusal a named `CapabilityError` or
`MethodConfigurationError`. One empty result: `ModifiedTreatmentPolicyEffect` with one shift
(analytic) returns no estimates and `summary()`/`plot()` raise: X156's known shift defect (X145
observations), seen on `riesz_tmle` too.

## C5 Labels

X155-F4 (blocker). Otherwise pass (p10): appendix tuning, B-spline sieve, fixed basis
(withheld), weights, clusters, repeats, weighted submodel and linear fluctuation read
experimental; analytic labels equal `tmle`'s in every compared configuration.

## C6 Scale

`rows/X141/audit-evidence-X155.md`. Default direct at p = 100: refused instantly (after F1).
Analytic: pass. Declared dictionary: X155-F5 (major). Default within R-D4 at p = 1,025: p12, 689 s at n = 600: X155-F7 (minor,
information).

## C7 API

pass: no change to NumPy's global RNG, warning filters or rcParams (p13); result surface is the
TMLE result's plus `from_fit`, `stacks`, `storage`, `strategy`, `submodel`. `plot()` leaves one
open figure on point and regimen results: X181 (point) and X180 (longitudinal) own it, not
refiled.

## Diagnostics, assessment and persistence (TR section; added after findings review 1)

pass (p15, n = 800 direct ATE): `representer_frame()` holds the held-out loss against the zero
and cell-only representers, the balance, Kish share, tails flag, dictionary and tuning per stage;
`plotting.weights` draws in 0.1 s; `covariate_balance` returns no null band with the
`representer_frame()` redirect in `band_note`; no report, plot or summary fits any learner
(every `LogisticRegression.fit` logged: none). Nit for the minors batch: the band note reads "the
balance tests reads". Load-time validity: each rejection has a tamper witness in
`tests/unit/test_riesz_persistence.py` (`POINT_MUTATIONS`, reordered and swapped regimen stages,
curve, stored estimate, storage order, no stage record); pass by citation.

