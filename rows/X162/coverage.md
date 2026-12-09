# X162 coverage (plan sections 2 and 3, T7)

Pinned cleverly-tmle commit `7f92b9e2`. Verdict per item: pass, finding id, or not applicable
(N/A) with the reason. Exact checks to numerical tolerance; asymptotic checks judged by the C2
alarm rule (k = 4 MC SE, coverage below 0.90), fixed before the runs. Probe outputs in
`probes/out/`.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| every promise of UG, TR, SR, UG-A, UG-P, the docstrings and `MEDIATION_MEASURED` listed with a check | pass (`promises.md`, P1 to P38) |
| tutorials (roster: discharge-to-readmission) | TUT below |

## C2 Correctness

| item | kind | verdict |
| --- | --- | --- |
| known truth on the committed laws S, S0, null_iie, null_ide and incremental S (200 reps, n = 2,000) | asymptotic | pass, no alarm: largest |bias| 2.0 MC SE, coverage 0.905 to 0.990 (p05) |
| exact identities with oracle nuisances; EIF = Gateaux derivative; second-order remainder; robustness table | exact | pass by substitution, not an independent probe: the 401 targeted unit tests (exact law, Gateaux, remainder, targeting, cross-fit, refusals, result, incremental) pass at the pinned commit. X145's oracle learners are point-only (`OracleLayoutError` off point routes), so the unit tests' finite-law oracles stand in |
| TMLE against one-step ladder | asymptotic | N/A for the harness ladder (reviewed for point ATE only; "a row must not cite it" elsewhere). Covered by `test_remainder_mediation.py` (second order along a path, M1 to M3, M19, M20 mutation controls) and the registered study's targeting-necessity rows |
| `ide + iie = ite`, `de + ie = te`, ratio product, on estimates and curves | exact | pass (0.0; 7e-16 on curves) (p01) |
| row order, column order, non-default and string index | exact | pass (≤ 8e-11) (p03) |
| mediator order, adjustment order | exact | pass (p03) |
| arm relabelling (string, bool, 1/2 codes); treated/control swap gives `-ite` exactly | exact | pass (p03, cross-fitted too) |
| float32, `Int64`, nullable boolean; string, boolean, category confounder and mediator | exact | pass (p03) |
| dotted and spaced names | exact | pass (p03) |
| non-string column names | exact | X162-F7 |
| polars, Arrow-backed pandas, `pyarrow.Table` | exact | pass (p03) |
| continuous outcome affine map with matching `q_bounds` | exact | pass (4e-16) (p03) |
| duplicated and constant covariate | asymptotic | pass, fits unchanged with GLMs (p03) |
| study API = direct class; summary, to_frame, attributes; save/load | exact | pass (p01) |
| `n_jobs=1` vs 4, `keep_learners`, `max_memory_bytes` | exact | N/A: each refused by name before any learner (p04), as `methods.py` documents |
| fixed `random_state` repeats bit for bit; `refit(frozen_folds=)` repeats the fit | exact | pass (p01, p06) |
| nonzero witness for each vanishing term | exact | pass: the null laws' smoke (p05) and the unit tests' mutation controls M1 to M20 (each sign, the fold rule M10, the incremental sign M15) |
| Monte Carlo smoke | asymptotic | pass, no alarm (p05) |

## C3 Input edge cases (p04, p07)

| item | verdict |
| --- | --- |
| n below the fold count | pass (refused, `DataError`, before any learner) |
| n = 30, 1% treated (20 of 2,000) | pass (fit; the support report lists the bounds) |
| near separation, severe near-positivity, a mediator that determines A | X162-F9 (supported, no warning, while point TMLE warns; p08) |
| a treatment level absent from a fold (5 treated rows, 10 folds) | pass: treatment-stratified folds leave every training fold with both levels; fit (p07) |
| all-one binary outcome | X162-F3 (same crash, p07) |
| constant, duplicated, collinear covariates; p > n | pass (fit) |
| NaN, `pd.NA`, inf in covariates, treatment, outcome, mediators, confounder | pass (each refused by name) |
| a category seen once; a 5-level categorical mediator | pass |
| 1,000-level categorical covariate | pass (refused with the 50-level rule of the shared encoder) |
| string, boolean treatment and confounder labels | pass (p03) |
| constant confounder; confounder with 3 values | pass (refused; F43) |
| all-zero binary outcome | X162-F3 |
| constant continuous outcome; outcome at its declared bounds | pass (ide = 0; fit) |
| empty adjustment, `randomized=False` | X162-F4 |
| weights, clusters, times | N/A: `weights=` and `cluster=` refused by the design (P2); no time role |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| every row of SR's mediation refusal table, before any learner, `planned_fits` refusing the same | pass, except the table's class for three-arm incremental and its `scale="ratio"` row: X162-F8 |
| method fields (bootstrap, keep_learners, n_jobs, memory, repeats, fluctuation, max_iter, other learners, simultaneous) | pass: each refused by name with 0 fits, `planned_fits` refusing too |
| fuzzer (X145, 12-06 run) lines for mediation | the five continuous-outcome refusals are X150-F7 (confirmed, "also seen" line added); the `to_frame` column names are fixed on main (X148-F2); the missing classification record is C5 below |
| `g_bounds` pair accepted and partly ignored | X162-F5 |
| warnings fire once and only when their condition holds | X162-F9: the fit raised no warning of any kind at the pinned commit, so the sibling positivity warning never fired; after the F9 fix it fires once under near-positivity and not at good overlap (regression test) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| each configuration of the UG and TR label table | pass (p02: in-sample, three arms, continuous natural and incremental, natural ratio, δ at 0.499/0.5/2/2.001, `g_bounds` at and above `"auto"`, two deltas with one outside) |
| derived estimates (`ratio`, `contrast`) | X162-F1 (blocker) |
| summary text agrees with the label | pass (experimental fits print the support column and the note; full summary gives the reason) |
| no supported composition without a registered study | X162-F1; otherwise pass (`MEDIATION_MEASURED` names a registered study for every supported key) |
| classification record (X145 note: mediation writes none) | N/A as a finding: mediation is outside the support-row registry by design (`MEDIATION_MEASURED`, TR "Learners and the support label"); X182's cross-check reads it the same way |
| incremental `g_bounds` reason text | X162-F8 |

## C6 Scale (`scale.md`)

| item | verdict |
| --- | --- |
| R0 overhead (natural, interventional, incremental; binary and five-column mediator) | pass: 14.3 to 15.7 s |
| n exponent (library code) | pass: 1.02 at the largest rung |
| p exponent | pass: 0.99 at the largest rung |
| peak memory at R0/R1 | pass at R0 (1.03 GB, 3.6 designs) |
| 1M x 100 extrapolation | X162-F2 (10.2 GB) |
| `planned_fits` against counted fits | pass (60/60, 50/50, exact) |
| memory guard | N/A: none, documented ("a mediation fit runs serially with no memory guard") |
| `n_jobs`, checkpointing | N/A: refused / not offered |
| R1 usability class, `thread_limit` | `scale.md` (R1 cells) |
| `n_jobs=4` with CatBoost on one thread | N/A: `n_jobs` refused by name for mediation (p04); the `threads` group records the refusal |
| saved size | 184 MB at R0 (0.65 designs), recorded for X136 |
| default library | recorded, not judged (X138): 505.7 s at n = 1,500 with 1,800 candidate fits |

## C7 API consistency

| item | verdict |
| --- | --- |
| argument names and defaults match siblings | pass, except the `g_bounds` pair (X162-F5) |
| result surface (`summary`, `to_frame`, facades, `capabilities`, `isinstance(CausalResult)`) | pass; `plot()` absent by design (UG-P: draw with `plotting.forest`) |
| error text names the user's columns | pass, except F7 |
| no global state changes | pass (NumPy RNG, warning filters, figures) |

## T7 Mediation

| item | verdict |
| --- | --- |
| total = direct + indirect on the promised scale | pass (exact, p01) |
| natural effects refuse under a treatment-affected confounder | pass (p01) |
| the mediator learners are the declared ones; `None` reuses g and q learners | pass (p07) |
| a null mediator path gives an indirect effect near zero; a fully direct-free law a direct effect near zero | pass (p05: null_iie `iie` bias -0.0009, cover 0.940; null_ide `ide` bias -0.0007, cover 0.950) |

## TUT discharge-to-readmission

Run on the code branch (mediation fixes only; main `7f92b9e2`):
`pytest -q tests/unit/test_documentation_runtime.py -k discharge -m slow`. The notebook has no
mediation step. Every semantic claim holds except the exact-day restricted-mean section: the
exact-day readmission-free days moved in the second decimal (68.25 -> 68.28, 58.31 -> 58.32; gain
9.94 -> 9.96; four more last-digit readings in that cell). The grid values hold (73.53, 65.78).
Verdict: pass for X162's surface; the drift is the known red-main item from the continuous-survival
floor change (Fix-21, tmle #1082), owned by thread "Fix red main CI", not a new finding.
