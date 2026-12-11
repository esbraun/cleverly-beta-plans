# X170 coverage (plan sections 2 and 3)

Pinned cleverly-tmle `main` f29d9f85. Verdicts are **pass**, a finding id, **n/a** with the
reason, or **owned** by another row's finding or study. The probes are in `probes/`, and each
prints its own evidence (`python probes/pNN_*.py` with the cleverly venv, OMP 1). The surface is
`ContinuousSurvivalTMLE` (`survival/engine.py:511`) with its hazard learners, selection, memory
plan and result ([scope.md](scope.md)).

## C1 Promise inventory

| item | verdict |
| --- | --- |
| inventory of the surface's promises | pass: [promises.md](promises.md) |
| support rows read | pass: `continuous_survival_support` (`survival/result.py:329`) with `MEASURED_DEFAULTS`, `CAUSES_N`, `CAUSES_CAP`; p03 checks every boundary |
| tutorials | pass: `exact-event-times` refit cells, `pytest tests/unit/test_documentation_runtime.py -k exact -m slow`, 1 passed (343 s) |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| known truth | pass: p01 at n 2,000, every risk within \|z\| < 1.7 of `law.truth` |
| identities (ATE, RMTL, RMST, ratios; risks plus survival sum to 1; monotone in time) | pass: p01, exact to 1e-15 |
| the targeted fit solving its score | pass: p06, max standardized score 0.0031 below `tol` 0.0046 |
| invariances (time scale, row order, arm relabelling, affine covariate maps) | pass: p01, all at float tolerance |
| determinism, `n_jobs`, save/load | pass: p01, bit for bit |
| the memory budget sets the blocks kept, never the result | pass: p01, p04 (190, 220 and 260 MB budgets give identical results) |
| repeated sampling | pass: p05, 200 replicates at n 1,000: \|bias\| at most 0.0056, Wald coverage 0.93 to 0.98, SE/SD 0.95 to 1.09 on risks, ATEs, RMTL and RMST |
| hazard learners recover the law | pass: p06 at n 20,000, `CoxHazard` cause 1 [-1.005, 0.489, 0.314] against [-1.0, 0.5, 0.3], cause 2 [-0.476, -0.492, 0.182] against [-0.5, -0.5, 0.2]; `select_hazard` picks the interaction model on the lowest loss |
| nonzero witness | pass: `tests/unit/test_continuous_survival.py` censoring and exponential-survival mutation tests, 3 passed at the pin |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| text or category covariate | owned: [X163-F1](../../external-review/library-audit-2026-12-06/findings/X163-F1.md) (raw pandas `ValueError`; X170 line added there) |
| no events at all, an empty `baseline`, a missing time column | **X170-F1** (raw `IndexError`, numpy `ValueError`, pandas `KeyError`) |
| a drawn sample with one treatment level | **X170-F1** (`CapabilityError` where a draw-dependent `DataError` is expected) |
| no events in one arm only | pass: p02, `DataError` |
| dtypes: float32 times, boolean treatment, integer covariates | pass: p08 (float32 times and a boolean treatment give the float64 and integer results exactly) |
| ties, rounded times, tiny event shares | pass: p02, p03 (rounded times fit; early horizons below 40% event share read experimental) |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| documented refusals (target time past follow-up, in-sample user treatment learner, more than two arms, undeclared tau, survival view with several causes, mixed hazard library, nondeterministic hazard learner) | pass: p02, p04, p06, each with the documented error and reason |
| fold counts below 2 | **X170-F1** |
| settings validated at construction | **X170-F2** (`g_bounds`, `tilt`, `step_size`, `tol`, empty `hazard_library`, a fold count above what the data allow) |
| misleading warnings | **X170-F2** (`step_size=0` and `tol=-1` emit a `ConvergenceWarning` that blames the walk) |
| refusal before the expensive work | pass for the request refusals and the memory prediction (p01, p02, p08); the no-event case fails only after the nuisance phase, X170-F1 |
| `planned_fits` raises the fit's refusals | pass for three arms and a horizon past follow-up (p08, same class and message); for no events it returns a plan and the fit then crashes, X170-F1 |
| a predicted peak over the budget refused with the prediction | pass: p01 (60 MB budget) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| label against the support rules | pass: p03 at every boundary (n 499/500 cross-fitted, 999/1,000 for one and three causes and in sample, event share 40% to 85%, restricted horizons) |
| non-default settings read experimental | pass: p02 (and every X170-F2 setting reads experimental, so no unvalidated number reads supported) |
| bands and bootstrap intervals carry their own labels | pass: p04 |
| stratified Nelson-Aalen in sample | pass: p06; per-unit strata on a continuous column read experimental through the jump-bound positivity check, finite strata read supported for risks and ATEs |

## C6 Scale

All local cells: one core, OMP 1, cold fits, 15 GB machine, route `probes/scale/x170_route.py`.

| item | verdict |
| --- | --- |
| default usability, R0 | **X170-F3** (blocker on the overhead line). One-core fits take 212 s at 10k and 1,537 s at 30k. On the profiled split, nuisance is linear and the walk about quadratic. R0 is projected at about 4.2 h, almost all walk. Runner C: 153 s at 10k and 744 s at 30k (cloud), and R0 was killed at 3 h inside its first fit with 0.1 s learner time per fit at the smaller n. Blocker confirmed. |
| R1 (runner A) and threads (runner B) | not run for 0.2.11, to save usage (release-only work rule). Neither can change F3: the overhead stays past max(30 min, 5 x R1 learner time) for any plausible Cox learner time, and threads do not change the walk's n x M work. Run both with the F3 fix's re-measure. |
| `planned_fits` against the work | **X170-F3**. Its count is right: 40 fits and 690 candidate fits at n 2,000, exact; 456 fits at n 300 with `n_folds=500`, the folds actually used (the silent cut is X170-F2). It states no grid size, walk or variance cost. |
| peak memory, explicit budget | pass: `max_memory_bytes=1e9` peaks at 1.1 GB in the same wall at 10k (211 s) and 30k (1,528 s against the default's 1,537 s). R0 under an explicit budget comes with the F3 re-measure. |
| peak memory, default budget; design copies; 1M extrapolation | **X170-F4** (major, settled by runner C: R0 peak 8.9 GB, below the 12 GB blocker line, no OOM). The peak is 4.5 GB at 10k and 9.4 GB at 30k, about 380 design copies. It is capped at about 0.65 x free RAM, so at 1M the machine sets it: no OOM thanks to the cap, but it fills two thirds of any machine. Runner C: 4.0 GB at 10k, 8.8 GB at 30k, 8.9 GB at R0 on a 16.9 GB machine. |
| growth in p | pass. At 10k, p 20, 100 and 300 take 126, 212 and 464 s, an exponent of about 0.5, below the 1.3 line. The peak is flat in p (4.3 to 4.5 GB). The 100k p group would exceed its 3 h budget on the n cost alone. |
| `variance="influence_curve"` as the cheaper option | **X170-F3**: 168 s against 212 s at 10k (21% less). It walks the same grid and reads experimental, so it is not a cheaper supported option. |
| bootstrap memory at scale | n/a for 0.2.11: the bootstrap is checked at small n (p04). It repeats F3's walk per replicate, so it is re-measured with the fix. |

Runner brief: [brief-scale.md](brief-scale.md). Runner C (R0 and n) ran 12-10 21:03Z to 12-11; cells registered in `scale/ladder-C/`. A and B were skipped for the release; they run with the F3 re-measure.

## C7 API consistency

| item | verdict |
| --- | --- |
| result surface: `summary`, `to_frame`, `to_dict`, `curve`, `contrast`, `ratio`, `rmtl`, `rmst`, `initial_estimates` | pass: p04, p06 |
| `validate()`, `diagnostics.*`, `assess(include_refits=True)` | pass: p04 (17 rows, none need attention) |
| sensitivity entry points | pass: p04 (E-value needs a contrast pair; omitted confounding refused naming its row) |
| study API: `CausalStudy(TimeToEvent(grid="continuous")).estimate(RegimeContrast)` against the engine | pass: p07 at n 1,000. ATE -0.097733 (SE 0.019807) at t 0.5 and -0.180597 (SE 0.028915) at t 2 on both routes, same labels. The fit takes 3 s, matching UG:56. |
| global state: numpy RNG, warnings filters, thread env vars, root log level | pass: p07, all unchanged by a fit |

## T9 Survival curves

| item | verdict |
| --- | --- |
| curves monotone, in [0, 1], summing over causes and survival to 1 | pass: p01, p06 (curve 18 x 12) |
| simultaneous bands over the curve | pass: p04 (`result.simultaneous`, labelled experimental as documented) |
| curve off the target times refused | pass: p04 |
| late entry (left truncation) | n/a: the engine has no entry-time argument and its documents claim none |
| `keep_learners` | n/a: the continuous engine has no such setting |
