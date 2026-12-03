# X139 PR B implementation review B3 (c6ae7384 merge, 2fa1d7ae L4)

**Verdict: READY AFTER FIXES.** The fixes are to comments and evidence only. The code is correct and results do not change.

## Change 1: merge port (equivalent)

- **Underflow count.** `sweep` sums `underflow_rows(built[0])` over the blocks. `underflow_cells` works row by row, so the block sum equals main's `underflow_rows(base.exits)` over the whole node. `sweep` runs once per `_node_base`; `build` rebuilds through `_grid_block` and never calls `sweep`. `run` sums only `targeted.bases`, so the cross-fit training bases are left out, as on main. No path double-counts.
- **Infinite-jump refusal.** The death check runs after `bound_jumps`, and the visit check runs before the clip. The message is main's, and so is its position: after the hazard jumps, before censoring and floors. The `reach` pre-pass raises nothing, and main computed the same `factual` before it raised. Training passes refuse in their own `_node_base`, as on main.
- **`_check_finite`.** The exemption is still regime-wide. `nan_input` reads the initial state in every path: the whole path through `_has_nan` on the assembled state, streamed `walk=False` through `once`, and streamed `walk=True` through the single `evaluate()` before any tilt. Only the initial pass's records are read, as on main. I found no state where a NaN reaches the initial records without `nan_input` set. Rebuilt blocks are deterministic.
- **Run on every path.** A scratch run used `NODE_CELLS=2**16` and forced resident None, 0 and 2, with cross-fit on. All four refusals raise with main's message. The NaN-hazard fit and the steep (deep-cell) fit give psi, standard errors and `survival_underflow_share` (0.496) bitwise equal across the modes. The 22 targeted underflow/finite tests pass.

## Change 2: list handover

The handover is correct and complete. The only production caller is `_longitudinal_stream.py:411`. `walk_node` pops once and nothing reads `handed` afterwards. The bare-array caller at `test_continuous_longitudinal_exact.py:652` still works. The spies read `handed()` before the walk, which keeps their meaning: they record the initial state.

## Findings

1. **minor. The premise is false for production. `_longitudinal_stream.py:406-408`, `_longitudinal_targeting.py:771-773` and `:799-800`, `test_continuous_longitudinal.py:1170-1173`, commit message.**
   - On CPython 3.11+ a Python-to-Python call moves its arguments into the callee's frame, so `del initial` already freed the fit. I checked a plain script on 3.13.14.
   - I also ran a spy-free witness that weakrefs the initial exits at the first `_evaluate` and checks them at each later `_direction`. Both the pre-change tree (`2fa1d7ae^`) and HEAD give 8 checks with 0 alive.
   - The L4 figure of 1.20x came from the harness. `perf_b.py:135` wraps `walk_node` as `g(*a, **k)`, and the `a` tuple holds the state. The production whole walk already fit the guard's four-state price.
   - Fix: keep the list, since it is harmless and protects against wrappers. Reword it as "a wrapper (a test spy, the timing harness) holds a bare argument until the call returns". Record L4's 1.20x as a harness artifact in the evidence and progress notes. Drop "CPython keeps a call's arguments alive".

2. **nit. The test is weaker than its docstring says. `test_continuous_longitudinal.py:1164-1201`.**
   - The test checks the list contract through its own spy, and that spy is a Python frame that would hold a bare state.
   - Under the named mutation (`handed[0]`), the test fails on the `isinstance` assert, and `walk_blocks`' own list would also keep the state alive. The gc witness never decides the outcome.
   - The test does fail under the bug, but it cannot detect a production leak.
   - Fix: say that it checks the handover contract that wrappers depend on. Or watch the lifetime without a `walk_node` spy, for example by patching `_metric` and `_evaluate`. In that form, though, the bare mutation passes too, which confirms finding 1.

3. **nit. No committed test covers the merged checks on the streamed paths. `test_continuous_longitudinal_underflow.py:478-515`.**
   - The underflow-module fits pick `resident` from free memory, so they almost always walk whole. The `_streamed` `once`/`evaluate` `nan_input` paths and the per-block sum go untested.
   - Fix: parametrize one refusal and the NaN-walk test over a forced `resident=0` with a lowered `NODE_CELLS`. The steep streamed fit costs 7-14 min at n 300, so keep the parametrized cases cheap.
