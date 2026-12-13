# X169 promise inventory (C1)

Audit row X169: `SurvivalCTMLE`, `SurvivalSelection` (`longitudinal/collaborative.py`) and the
`SurvivalDRTMLE` symbol. Pinned cleverly-tmle `main` 4b50873d. One line per promise, with the check
that reads it (`probes/`, or the cited row that owns it). Sources: the `SurvivalCTMLE` docstring
(`collaborative.py:1617`, D), the technical reference `collaborative-tmle.md` section "Time-to-event
outcomes" (TR, lines 520 to 700), the Collaborative TMLE and SurvivalDRTMLE refusal tables of
`scope-and-refusals.md` (R, lines 869 to 945), `dr-tmle/theorem.md` "SurvivalDRTMLE" (DT),
`inference.md` band table (I), `user-guide/survival-fitting.md` (UG), `methods-learners.md` (ML),
`run-time-and-memory.md` (RT), and the support rows of `_support_rows.py:7529-7640` (SR).

`SurvivalDRTMLE` lives in `drift.py`, which X168 audited: its correctness witness, repeated
sampling (G51), R0 overhead and `planned_fits` count pass (X168 `coverage.md` lines 34, 35, 95) and
its memory is [X168-F7](../../external-review/library-audit-2026-12-06/findings/X168-F7.md). X169
adds only the gaps below.

## SurvivalCTMLE: the estimate and its status

| promise | check |
| --- | --- |
| one greedy selection per (arm, horizon), reported in `result.selection` (D, TR) | p02 (keys (arm, horizon) x 4; record lists selected moves, g1 and g2 terms) |
| every estimate is a point: `std_error`, `ci`, `pvalue` raise `CapabilityError` (D, TR:658, :814) | p03 (all six parameters raise `CapabilityError` for each accessor) |
| `inference_status` is `working_mechanism_plugin`; `plugin_std_error`, `plugin_interval` kept as diagnostics (D, TR:665) | p02 |
| contrasts by the delta method: `ate_regimen` risk difference; `ratio(..., view="survival")` the paper's (6) (TR:598) | p03 (`survival_rr_regimen[...]` returned, no interval) |
| `curve()` is not forced to rise (TR:600) | p02 (curve runs; not judged on monotonicity, as documented) |
| penalty (24) on by default, printed in the record (TR) | p02 (record) and tests C2 |
| `n_folds=1` direct (source setting); the study cross-fits 10 folds (D, TR) | p02 (summary shows 10 out-of-fold folds via the study) |
| default `g_bounds=(0.01, 1.0)` (D) | p02 |
| positivity read from the full-set candidate (TR) | tests C2 (`test_survival_ctmle.py`) |
| support: G50 points only, pooled; a 20-node design reads experimental with the "differs on treatment" reason (SR) | p02, p01 (G50 covers 2 nodes: label correct) |
| fits that stop short of the score equation read `supported` | `step_bound`, `stopping` and `iterate` are refused (`_settings_refusal`, near `collaborative.py:1937`); the residual, a default solve stopping at `max_iter=20` short of tol, is covered by [X182-F10](../../external-review/library-audit-2026-12-06/findings/X182-F10.md)'s fix (names `SurvivalCTMLE`) |

## SurvivalCTMLE: path agreement and determinism (C2, T2)

| promise | check |
| --- | --- |
| fixed `random_state` repeats bit for bit; another seed differs | p02 |
| `n_jobs=2` equals `n_jobs=1` | p02 |
| `keep_learners=True` changes no reported number (D) | p02 |
| `save()` then `load()` round trip | p02 |
| study API and direct class agree; `summary()`, `to_frame()`, `plot()`, learners and overlap plots run | p02 |

## SurvivalCTMLE: cost, count and memory (T2, C6)

| promise | check |
| --- | --- |
| "its fit count is stated before it runs" (plan T2); `planned_fits` within 2x of the work (plan section 4) | p01, p02: **`planned_fits` counts only the initial hazard fits (10 at two horizons through the study, 1 direct); the selection's targeting solves (thousands at n 2,000) are not stated** (X169-F1) |
| default usable at R0 (plan section 4), or its cost stated with a cheaper option named | p01 ladder + profile, R0 cell: **unusable, about 7.9 days per horizon at R0 on one core counted on pairs (9.6 counted on solves; 2 days or more on 4 cores), no statement** (X169-F1) |
| "Each horizon runs its own selections, so naming the horizons you need saves time" (D) | p01 (horizons 1 vs 2: solves 1,764 vs 3,376; holds) |
| UG pitches C-TMLE "With many covariates" | p01 (cost about 2p^2 solves per path: the pitch states no cost; part of X169-F1) |
| "The memory guard of LTMLE does not check this fit" (D); `max_memory_bytes` refused with a named reason (RT) | p02 (refused with `MethodConfigurationError` naming the guard set; documented gap) |
| peak memory within plan section 4 lines at R0 | R0 cell (`probes/scale/`), see `coverage.md` |

## SurvivalCTMLE: refusals (C4)

| promise | check |
| --- | --- |
| every refusal fires before any learner and raises `CapabilityError` (TR, R) | tests C2 (the refusal tests of `test_survival_ctmle.py`) and the X145 fuzzer rows for `collaborative_tmle` on survival |
| `rmst` on a contrast | review 1: works exactly when every horizon below tau was fitted (`rmst('a1', 2)` = 2 - F1(1)); refused with refit advice only when one is omitted (p02) |
| other LTMLE / CTMLE keywords accepted only at defaults (D Notes) | tests C2 |

## SurvivalDRTMLE gaps (beyond X168)

| promise | check |
| --- | --- |
| I:999 says `SurvivalDRTMLE` bands are "off; pass `simultaneous=True`" | p02: **`simultaneous=True` raises `BAND_REFUSAL`** (`drift.py:1278`, `:1817`), as R and DT state: the inference table is wrong (X169-F3) |
| default fit runs at the pinned commit | p02 |
