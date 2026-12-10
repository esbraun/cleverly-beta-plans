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
| no events, an empty arm, a missing time column | **X170-F1** |
| ties, rounded times, tiny event shares | pass: p02, p03 (rounded times fit; early horizons below 40% event share read experimental) |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| documented refusals (target time past follow-up, in-sample user treatment learner, more than two arms, undeclared tau, survival view with several causes, mixed hazard library, nondeterministic hazard learner) | pass: p02, p04, p06, each with the documented error and reason |
| fold counts below 2 | **X170-F1** |
| settings validated at construction | **X170-F2** (`g_bounds`, `tilt`, `step_size`, `tol`, empty `hazard_library`) |
| a predicted peak over the budget refused with the prediction | pass: p01 (60 MB budget) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| label against the support rules | pass: p03 at every boundary (n 499/500 cross-fitted, 999/1,000 for one and three causes and in sample, event share 40% to 85%, restricted horizons) |
| non-default settings read experimental | pass: p02 (and every X170-F2 setting reads experimental, so no unvalidated number reads supported) |
| bands and bootstrap intervals carry their own labels | pass: p04 |
| stratified Nelson-Aalen in sample | pass: p06; per-unit strata on a continuous column read experimental through the jump-bound positivity check, finite strata read supported for risks and ATEs |

## C6 Scale

| item | verdict |
| --- | --- |
| default usability, R0 and R1 | **X170-F3** (provisional until the runner cells): one-core fits take 212 s at 10k and 1,537 s at 30k, a local slope of 1.80 in n; R0 is projected at about 3.7 h |
| `planned_fits` against the work | **X170-F3**: it counts the 40 learner fits and 690 candidate fits correctly and states no walk or variance cost |
| peak memory, explicit budget | pass at 10k: `max_memory_bytes=1e9` peaks at 1.05 GB in the same 211 s; R0 under an explicit budget is a runner cell |
| peak memory, default budget | by design, the budget keeps blocks up to 3/4 of the available memory less 15%: 4.5 GB at 10k, 9.4 GB at 30k; the R0 reading against the 3 GB and 12 GB lines waits on runner C |
| growth in p | pending: 10k cells at p 20, 100 and 300 (the 100k p group exceeds its 3 h budget on the n cost alone) |
| `variance="influence_curve"` as the cheaper option | pending: 10k cell |
| threads (`n_jobs=4`) | runner B |

Runner brief: [brief-scale.md](brief-scale.md) (runners A: R1, B: threads, C: R0 and n).

## C7 API consistency

| item | verdict |
| --- | --- |
| result surface: `summary`, `to_frame`, `to_dict`, `curve`, `contrast`, `ratio`, `rmtl`, `rmst`, `initial_estimates` | pass: p04, p06 |
| `validate()`, `diagnostics.*`, `assess(include_refits=True)` | pass: p04 (17 rows, none need attention) |
| sensitivity entry points | pass: p04 (E-value needs a contrast pair; omitted confounding refused naming its row) |

## T9 Survival curves

| item | verdict |
| --- | --- |
| curves monotone, in [0, 1], summing over causes and survival to 1 | pass: p01, p06 (curve 18 x 12) |
| simultaneous bands over the curve | pass: p04 (`result.simultaneous`, labelled experimental as documented) |
| curve off the target times refused | pass: p04 |
