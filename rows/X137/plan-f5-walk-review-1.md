# Plan review 1: plan-f5-walk.md rev 1 (Opus medium, 2026-12-09)

Verdict: NOT READY. Findings 1, 2, 3, 4, 7 to fix before implementation; rev 2 folds all in.

1. (should-fix) Base `terms` is not C-contiguous at J >= 2 (held, trimmed, multinode einsum layouts); `scores()` reduces `mean(axis=-1)` over the strided n axis; a C-order buffer changes the mean by up to 5e-14 (numpy 2.5.3). Allocate in base memory order per branch; blocked einsum is bit-equal (checked block 1, 7, 65536).
2. (should-fix) Witnesses comparing new code at several block sizes share the new layout; capture golden outputs at base 55f03a8b as exact hex, cover J = 2, H > 1, R > 1, multinode, trimmed, MSM.
3. (should-fix) Cached properties re-materialise on the walk's state: `influence` -> `levels` -> `mixture` reads incidence; `walk_loss` -> `_walk_terms` reads hazards; declared rules call `influence` each step. Route through `block()`; mixture per block into a full (n, T) buffer with one np.average; test `__dict__` laziness.
4. (should-fix) Per-unit operands to slice per block: per-unit `full` on slot states, `prefix_sum` flat ids (rebase, assert no class spans units), MSM per-unit coefficients, rows/observed/observed_slot/weight/loss_weight/q.
5. (note) Other row-local claims hold (cumsum/cumprod along nodes, in-row sums, rows.mean, walk_loss np.sum on C-order (n, T)).
6. (note) Recompute direction on rejection (base already calls it each loop pass); in-place candidate equals `moved`; -inf mask from state.logits.
7. (should-fix) Cumulative columns stay alive via `pairs` in `_run_hazard` (estimator.py:4454) and `target_regimens`' `cumulative`; drop only in the shared-walk branch (MTP, separable, MSM read pair[1] later). Cached columns are read-only: build inverse with np.divide(..., out=). level_plans read-only is sound.
8. (should-fix) Per-row outputs ~32 n-vec not 16 (terms, rows, walk's curves, terms*weights); events may be double counted; add finding 3's ~80 unless fixed. BestIterate costs nothing.
9. (note) R0 cell uses targeting="one_step" (walk_curve); default "iterative" uses solve_per_horizon (basis R·J x n·T·L·J) untouched; say so.
10. (note) cached_property on frozen dataclass fine; no HazardState serialized; warnings move to first read; hazard_backward.py:1051 states materialise lazily.
11. (should-fix) Tests: block size not dividing n and > n; laziness assertion; layout-mutation control; memory pin tier per tests/tiers.py.
