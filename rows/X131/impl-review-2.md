# X131 Part A: implementation review 2 (narrow re-review)

Verdict: **merge after fixes**. No fix is required. The open items are the ones already known (the study has not run and there are no VERDICT_EVIDENCE rows).

Diff: cleverly-tmle `b49f1156..a130c881`. Scope: the remediation of `impl-review.md` (M1, m1-m4, n1) and the code each fix touched.

Counts: blocker 0, major 0, minor 0, nit 0.

## Previous findings

| finding | status | check |
| --- | --- | --- |
| M1 | resolved | See "Memory term" and "run_walk" below. |
| m1 | resolved | `plotting/_continuous.py:693-700` refuses with INVALID_DECLARATION when `masses == ()`. `diagnostics._reading` leaves `masses` empty only in the no-data case (`diagnostics.py:627`, returned only when `data is None`), so the refusal's "plot the fitted result" is always true. The risk table path (`horizon=`) is checked before it and keeps its own refusal. Tested on both the result and a withheld `CensoredPIT`. |
| m2 | resolved | The new hand case for both runs, plus the finite-law `bincount(floor(S B))` check, pins counting at the lower end. The implementer reports that both fail under the upper-end mutation. I did not rerun that mutation: the test plainly differs from it, since the hand case's jump crosses three edges. |
| m3 | resolved | `_pit.py:428-430`: `np.divide(..., where=retention != 0)` with an `inf` output, so there is no warning. `observed` is `nan` only when an event row (`hits`) in the bin has an infinite weight. A censored row at G=0 is not read, and the test pins that. `below_floor` counts the row, because 0 < the floor. In the plot, `nanmax` keeps the limits finite and the note is added. The docs and both docstrings state the rule. |
| m4 | resolved | `docs/api/methods.md` autosummary and `docs/api/object-index.rst` list `CensoredPIT`, `RiskCalibration` and `diagnostics.censored_pit`, with one accurate sentence. |
| n1 | resolved | Already done. |

## run_walk change (`survival/_chunked.py:759-783`): no finding

- **Trace.** `judged` and `chosen` were plain aliases: `judged = retried[e][0]` and `chosen = retried[e] if held else tried[e]`. Each was read exactly once (`_length(judged, metric)` and `T.summarize(*chosen)`), and neither name appears anywhere else in the function or the module, before or after the change.
  - Inlining passes the same objects to the same calls in the same order. `ladder_decision` sees identical `Outcome`s, and `summarize` gets identical arrays.
  - The only effect is that `del tried, retried, lows` now frees the trial arrays at the end of the pass. Before, the stale names kept up to two `(n, P)` arrays alive into the next pass and the final pass.
  - So the change cannot alter an estimate, a standard error, the step/halving decisions or a record field.
- **Bit-for-bit check.** I fitted four configurations with base `b49f1156` src and with head src, and compared every record field, every `ParameterEstimate` field (psi, influence curve, variance, bootstrap, ...) and the walk log by bytes. The log covers blocks, resident count, passes, steps, halvings and each `Accepted` (direction, size, low rows).
  - The four configurations:
    - K=24, n=4000, J=2, 96 blocks, none resident: 3 steps, 6 halvings.
    - Cross-fit, `variance="switched"`, `n_jobs=2`, none resident: 2 steps, 7 halvings.
    - Default residency, K=3, J=1: 5 steps, 13 halvings.
    - `n_bootstrap=20`: 4 walks.
  - All four were **identical**.
- **Targeted tests.** `test_continuous_survival_memory.py`, `_bootstrap`, `_blocks` (the block/thread equality tests and the truncation-curve replay), `test_censored_pit.py`, `test_continuous_survival.py`, `_jump_bound` and `_refute`: **317 passed**.

## Memory term `record_readers`: no finding

- **Matches the allocation.** `engine.py:1583-1588` allocates `risk_at_targets` `(J, n, len(horizons))` and three `(n,)` arrays. That is `8 n (J K + 3)`, which `record_readers(n, J, Q)` bounds because `Q = K + R ≥ K` (`target_weights` rows).
- **Copies and phases.**
  - **One copy in `fixed`.** This is `_Initial`'s copy, live from the initial pass. It is also counted in the nuisance phase, which only over-predicts.
  - **One more in `band`.** The record's `.copy()` is made at `engine.py:1848-1851`, after `run_walk` returns and before the estimates and bands.
  - **One in `bootstrap_held`.** During the bootstrap the result's record is alive beside `_Initial`, which `_bootstrap(result, initial, ...)` still holds. `bootstrap_phase` + `fixed` therefore counts both copies, which is correct.
  - **Signature change.** The `causes` argument added to `bootstrap_held` and `BOOTSTRAP_HELD` reaches `engine._replicate_budget` through `shape["causes"]`.
- **Docs.** The bootstrap formula in `continuous-time-survival.md` is the old `8n(E+2Q+p+9)` plus `8n(JQ+3)`, which gives `8n(E+(J+2)Q+p+12)`. That is correct. The 0.18 GB study-design figure moves by about 72 KB, so it stands.
- **Mutation.** I copied `_memory.py` (sha256 `8db10a03...`), replaced `+ record_readers(n, J, Q)` in `fixed` with `+ 0`, and ran `test_the_record_s_readers_are_counted_at_many_target_times`. It **fails**: `36398574 <= 35402881` on the final window. I then restored the file, and its hash verified OK. With the term, the test passes.

## Not reviewed

Unchanged code. The working tree also holds uncommitted study files (`tests/studies/survival_calibration_continuous*`, `tests/tiers.py`). They are outside this diff; the study is known to be pending.
