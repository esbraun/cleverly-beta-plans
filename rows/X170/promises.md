# X170 promise inventory (C1)

Audit row X170: `ContinuousSurvivalTMLE` and `ContinuousSurvivalResult` (`survival/engine.py`,
`survival/result.py`, `survival/_chunked.py`, `survival/_memory.py`), the continuous-time
survival and competing-risks TMLE. Pinned cleverly-tmle `main` f29d9f85. One line per promise,
with the check that reads it (`probes/`, `probes/scale/`, or the row that owns it). Sources: the
`ContinuousSurvivalTMLE` docstring (`engine.py:511`, D), the technical reference
`continuous-time-survival.md` (TR: Memory 767, Settings 912, What is refused 963, Evidence 998),
the user guide `survival-exact-times.md` (UG), and the support rule
`continuous_survival_support` with its constants and limits (`result.py:329`, SR).

Probe outputs are in the cloud scratch of the audit session; the probes rerun them from the
pinned commit (`probes/law.py` is the two-cause exponential law with closed-form truth).

## Estimates and identities (C2)

| promise | check |
| --- | --- |
| cause-specific absolute risks per arm and target time, unbiased at the truth (D, TR Estimand) | p01 (n = 2,000, every risk |z| < 1.7 against `law.truth`); p05 (200 reps at n = 1,000: |bias| <= 0.0056) |
| risks in [0, 1], monotone in time, cause risks plus survival sum to 1 (TR) | p01 |
| ATE = risk difference; RMTL / RMST identities; ratio = risk quotient (TR Restricted means) | p01 (exact to 1e-15) |
| Wald intervals cover at the measured configuration (TR Evidence: 0.942 to 0.953) | p05 (coverage 0.93 to 0.98 over every estimate, SE / SD 0.95 to 1.09 for risks, ATEs, RMTL, RMST) |
| fixed `random_state` repeats bit for bit; `n_jobs` changes nothing | p01 |
| the budget sets the blocks kept, never the result (TR Memory) | p01, p04 (190 / 220 / 260 MB budgets at n = 2,000: max diff 0.0) |
| `save()` / `load()` round trip | p01 |
| invariance to time scale, row order, arm relabelling, affine covariate maps | p01 (all diffs at float tolerance) |

## Support labels (C5)

| promise | check |
| --- | --- |
| `supported` needs n >= 500 cross-fitted, default settings, two causes, risk or ATE, event share 40% to 85% (SR, TR Evidence) | p03 (499 / 500 boundary; early horizons below 40% read experimental) |
| one or three causes need n >= 1,000; more than three experimental (SR `CAUSES_N`, `CAUSES_CAP`) | p03 (999 / 1,000 for one and three causes) |
| in-sample fits supported at n >= 1,000 with Donsker learners (TR Settings) | p03 (Cox 999 / 1,000; default library is Cox, supported) |
| restricted means supported with one horizon at or before the last target, share 67% to 85%, n >= 1,000 (SR) | p03 (tau at last: risks and rr supported, RMTL / RMST experimental at 60% share; tau past follow-up and early tau experimental) |
| any non-default setting reads experimental (SR `MEASURED_DEFAULTS`) | p02 (every changed setting reads experimental; see X170-F2 for settings that are not validated at all) |
| bands and bootstrap intervals carry their own experimental labels (TR Settings, Full-refit bootstrap) | p04 (band `SimultaneousBands` experimental; Wald `ci` kept and supported, `BootstrapSummary` experimental) |
| the label does not certify the learners (TR Settings, SR limits) | disclosed; p03 p = 20 supported, as documented |

## Refusals and edges (C3, C4)

| promise | check |
| --- | --- |
| text or category covariate refused with `DataError` naming the column (TR refusals) | p02: raw `ValueError`; residual of [X163-F1](../../external-review/library-audit-2026-12-06/findings/X163-F1.md) (also seen in X170 line added) |
| a declared cause with no event refused; data-driven rows raise `DataError` (TR refusals) | p02: no events at all raises a raw `IndexError` (`_chunked.py:1500`), [X170-F1](../../external-review/library-audit-2026-12-06/findings/X170-F1.md) |
| target time past follow-up / before first event refused (TR) | p02 (correct `DataError`) |
| user treatment learner in sample refused; >2 treatment levels refused; rmtl at undeclared tau refused; ratio / curve off target refused; survival view with several causes refused (TR) | p02, p04 (all `CapabilityError` with the documented reason) |
| empty `baseline`, `n_folds=1`, `learner_folds=1`, missing time column | p02: raw numpy / pandas errors, X170-F1; a one-level drawn treatment raises `CapabilityError` instead of `DataError`, X170-F1 |
| settings are validated (D parameter types) | p02: `g_bounds <= 0`, unknown `tilt`, `step_size <= 0` or overflowing, negative `tol`, empty `hazard_library`, and `n_folds` above the data all run (some with misleading warnings), X170-F2 |
| predicted peak over budget refused with `MethodConfigurationError` (TR Memory) | p01 (60 MB budget refused with the prediction) |
| nondeterministic user hazard learner refused (TR) | p04 (clear refusal) |
| bootstrap: `bca` without replicates, bad `n_bootstrap` raise `ValueError` at construction (TR) | p02 |

## Assessment, diagnostics and API (C7, T9)

| promise | check |
| --- | --- |
| `validate()`, `diagnostics.*`, `assess(include_refits=True)` run on a supported fit | p04 (3 rows passed; 17 rows, 0 need attention) |
| sensitivity: E-value needs a contrast pair; omitted confounding refused naming its row | p04 (`CapabilityError` with guidance) |
| a `CoxHazard` subclass is accepted as a hazard learner | p04 |
| the study route (`TimeToEvent(grid="continuous")`) gives the engine's fit (UG) | p07: identical estimates, SEs and labels |
| a fit leaves global state alone | p07 |

## Scale (C6)

| promise | check |
| --- | --- |
| default budget keeps blocks up to 3/4 of available memory less 15% (TR Memory) | scale pilot n = 10,000 p = 100: peak 4.3 to 4.5 GB on a 15 GB machine, by design |
| with no block kept, about 0.3 GB (`influence_curve`) / 0.7 GB (`switched`) at n = 100,000, J = 1, two targets (TR Memory, UG) | scale cells with explicit `max_memory_bytes` (see `probes/scale/` and coverage.md) |
| R0 / n ladder / p ladder / R1 within the audit wall and memory budgets | scale cells (see coverage.md) |
| walk replays S(S+1)/2 steps per block not kept (TR Memory) | disclosed; scale cells record steps (2 at 10k and 30k) |
| "a fit takes a few seconds at 1,000 people" (UG `survival-exact-times.md:56`) | p07: 3 s at n 1,000, holds; growth past it is X170-F3 |
| "At n = 4,000 a cross-fitted default fit takes 60 to 120 s" (TR `continuous-time-survival.md:596`) | consistent with the 3k/6k profile (33 s, 95 s); the doc states no growth in n, X170-F3 |
| "the budget sets how many blocks are kept, so how long the walk runs" (TR Memory) | a 1 GB budget runs in the same time as the default at 10k (4.5 GB) and 30k (9.4 GB), X170-F4 |
| peak doubles about 2.5x when n doubles (TR Memory) | 10k to 30k peak 4.5 to 9.4 GB under the default cap (cap-bound, so not a test of the growth); the explicit-budget pair comes with the F3 re-measure |
| bootstrap: one fit's memory per replicate under an explicit budget (TR Memory) | p04 at small n; scale re-measured with F3 |
