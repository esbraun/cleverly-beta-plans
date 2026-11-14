# X106 C1 implementation review

**Verdict: merge after fixes.** Blockers 0, majors 0, minors 5, nits 6.

Reviewed: `git -C cleverly-tmle diff ace81996...8fd80b80` (one commit) against
[comparison-plan.md](comparison-plan.md) rev 2.1 and the X106 plan, sections 2.1 and 3.3 part C1.
Opus, 2026-11-14. Read only. Runs were single-process, beside the benchmark.

## Verified, no finding

- **Plan conformance.** Sections 2 (items 1 to 5), 3, 5 and 8 are built. The diff touches only
  the files the plan names. The replay pin lives in
  `test_continuous_survival_memory.py::test_every_replay_reads_the_fit_s_budget` rather than in
  `_capability_sweep_support.py`, and that is adequate. Every replay goes through `refit` ->
  `_copy`, and `copy.copy` carries the attribute: refuters, `_continuous_survival_refute.py:299`,
  `_curve_assessment.py`, and the sensitivity refits. The truncation curve reads the stored
  estimator. The test covers `refit`, the truncation curve and a `refute` replay, each with a
  stored budget that is too small.
- **`peak_bytes`, term by term.** I traced each term against `engine._initial` and `engine._target`;
  against `curves`, `evaluate`, `_direction`, `tilt_jumps` and `walk` in `_targeting.py`; against
  `continuous_truncation_curve` and `simultaneous_bands`.
  - The nuisance phase is `dlam`, `dgam`, and the learner's `(n_f, M)` output with `_jumps`'s
    concatenate and diff copies. It uses the largest fold when cross-fitted and `n` in sample.
  - The curves phase is `16JA + 80A`, reached at the retention `cumprod` and at the product.
  - `evaluate` is `max(32JA+48A, 24JA+64A)`. That matches the moment arm 1's `weighted` replaces
    arm 0's, and the j-loop's three `(n,M)` temporaries.
  - The walk trial is held + current + candidate + evaluate. `_direction` is `out` plus three
    `(J,n,M)` arrays plus `shared`. `tilt_jumps` is `32JA + 32A`.
  - The rejected and low-survival branches `del candidate, trial`. The frozen mask is
    `(2,1,n,1)`.
  - `_metric` (about 6 P^2 transiently) cannot bind: that needs Q^2 > 5nM/J, and M <= n.
  - `tilt="factual"` over-predicts at most 9.9% as J grows (761 vs 729 nM at J = 8, computed).
  - Restricted horizons and many target times enter through Q. The `n P` and `P^2` terms cover
    the influence arrays and the metric. The band and the truncation curve's held arrays
    (`16(J+1)nM` plus the replays' estimates) are counted.
  - The facade path is the same engine, with the band on.
- **DR1.** CPython 3.11 to 3.13 `CALL` moves the argument references into the callee frame
  (`_PyEvalFramePushAndInit` steals them), and `walk` does `del dlam`, so no name holds the
  initial jumps after the first accepted step. Only reference lifetimes change, so results do
  not. Under a PEP 523 debugger the reference stays, which affects memory only.
  - Deliberate mutation (a wrapper that keeps `jumps` in the caller frame, as the old `_target`
    did): peak/predicted went to 1.074 at J = 1 and 1.140 at J = 3, so the upper-bound witness
    fails as it should. The candidate reads 0.982 and 0.993.
  - Script: `scratchpad/impl-review/mutate.py`, deleted after this review.
- **Tests.** `tests/unit/test_continuous_survival_memory.py`: 18 passed in 61.9 s, single
  process. Every fixture asserts `steps >= 2`. The windows open after the data are built. The
  per-phase walk wrapper boxes the jumps (R3). The dgam mutation drops the censoring jumps from
  every `_initial` sub-phase that holds them (R3). The pickle test of the new error class passes
  (`test_refusal_codes.py`).
- **Refusal placement and text.** The check runs after the fold draw, which is unchanged and
  draws no extra RNG, and before any learner. The message holds every field of plan 2.5 and
  names no roadmap id. `continuous_kwargs`'s own refusals sit outside the `try` and keep their
  text.
- **Docs build and rules.**
  - `_memory` has no autosummary entry and `nitpicky` is off, so its private cross-references
    (`OFF_GRID_TIMES`, `_jumps`) cannot warn under `-W`.
  - The new `ContinuousSurvivalTMLE` parameter uses the `name : type` form.
  - `python -m tests.prose` reports no finding on either changed page, so the ledger needs no
    row.
  - No compatibility shims.
- **Numbers.** `peak_bytes(100_000, 1, 59_980, 2, ...)` = 170.0 nM = 1.02 TB, so "about 1 TB"
  holds. The 600 MB in the truncation-curve Notes is 48 nM at n = 4,000, M about 3,000.

## Findings

### F1 (minor) The tech-ref formula is not the code's
`docs/technical-reference/continuous-time-survival.md:248`

- **Problem.** The page says "(81 J + 97) n M". `peak_bytes` gives 170 nM at J = 1 and
  `(81J + 81) nM` for J >= 2 (computed: 243, 324, 405 at J = 2, 3, 4), that is
  `max(73J+97, 81J+81)`. The pilot agrees once DR1's 16J is removed (275.6 - 32 = 243.6;
  372.6 - 48 = 324.6). The page's number is an upper envelope that is 8 to 16 nM high, while the
  same sentence says the peak is "reached in the walk's trial step".
- **Fix.** "about 170 nM bytes with one cause and (81J + 81) nM with J >= 2".

### F2 (minor) The user-guide paragraph drops conditions its claims need
`docs/user-guide/survival.md:209-215`

- **1 TB claim.** "about 1 TB at 100,000 people with distinct times" holds only for one event
  type with the last horizon covering about 60% of the observed times (the assessment fixture,
  M = 59,980). The page's own example has two causes, which gives about 1.46 TB.
- **Check claim.** "checks that prediction against the memory free on the machine" is stated
  unconditionally. On macOS `available_memory()` returns `None` (no `SC_AVPHYS_PAGES`;
  `utils/memory.py:189-192`), so nothing is checked there. The tech-ref page states this case;
  this page does not.
- **Wording (CLAUDE.md data-scientist rules).** "the estimate checks" should be "the fit
  checks". "that prediction" has no antecedent. "where `max_memory_bytes=` sets the limit
  yourself" is ungrammatical.
- **Fix.** Give the 1 TB's conditions in plain words ("with one kind of event, when the last
  horizon covers most of the follow-up times"). Add "on Linux and Windows; on macOS nothing is
  checked unless you pass `max_memory_bytes=`". Fix the grammar.

### F3 (minor) The facade's "returns the result this study would" holds only in the simple case
`src/cleverly/study.py:6837-6846`

- **Problem.** The spelled call is built from `repr` of each setting. It reproduces the fit only
  when every repr evaluates and the seed is fixed:
  - `random_state=None` (the `Runtime` default) draws a fresh seed in both the study and the
    spelled call, so they do not return the same result.
  - A custom `treatment_learner` prints as `<module.Cls object at 0x...>`.
  - An sklearn repr past 700 characters is elided with `...`.
  - sklearn reprs need imports.
- **What is tested.** Only the seeded default case, with `arms={'t': 1, 'c': 0}`.
- **Fix.** Qualify the message: "with these settings (objects shown by their repr); with
  `random_state=None` each run draws its own seed". Optionally, when `random_state is None`,
  say that setting it reproduces the study.

### F4 (minor) The "about 10%" over-prediction claim needs its condition
`src/cleverly/survival/_memory.py:231`, `docs/technical-reference/continuous-time-survival.md:266`

- **Problem.** The 1.10 bound is shown only for fits whose walk tries a step. A fit whose initial
  hazards already meet the cutoff (`steps == 0`, no trial) peaks in `off_grid`, and the
  prediction then exceeds it by the candidate's `16JnM`. From the measured phases of the
  witness fixtures, walk/off_grid is 173.5/163.8 = 1.06 at J = 1 and 326.6/290.7 = 1.12 at
  J = 3, tending to about 1.2 as J grows.
- **Small n.** There the 68 MiB of `FIXED + BAND_BUFFER` dominates the prediction.
- **Effect.** This is a narrow false-refusal window, inherent to a check made before the fit;
  the text should say so.
- **Fix.** "can exceed the true peak by about 10% when the walk takes a step, and by up to about
  20% when the initial fit already meets the stopping rule". No code change.

### F5 (minor) The duplicated constants are not pinned
`src/cleverly/survival/_memory.py:47,53`

- **Problem.** `OFF_GRID = 100` copies `engine.OFF_GRID_TIMES`, and `BAND_BUFFER` copies
  `2 * multiplier._BLOCK_BYTES`. Neither is imported, and no test compares them.
- **Failure.** Raising `OFF_GRID_TIMES` (for example to 1,000) would under-predict the `off_grid`
  phase. That phase binds when M + 3Q < about 300. No witness would notice, because the fixtures
  have M of about 1,000 and their walk binds.
- **Pattern.** No other module of the diff copies a constant.
- **Fix.** Add
  `assert _memory.OFF_GRID == engine.OFF_GRID_TIMES and _memory.BAND_BUFFER == 2 * multiplier._BLOCK_BYTES`
  to the test file, or have `peak_bytes` take the off-grid count from the caller.

### Nits

- **N1** `_memory.py:169-174`. `off_grid` omits `retention_at_targets (2,n,K)` and
  `target_weights (Q,M)`. The walk phase absorbs them through evaluate's spare influence term
  (except J = 1 with K near M). Where `off_grid` binds (M + 3Q < about 300), the miss is at most
  about 1%. An optional `16nK + 8QM` term, held from the curves phase on, closes it.
- **N2** `_memory.py:181`. In `weights`, `1.0 / np.maximum(product, floor)` holds the product, the
  maximum's temporary, the weight and `at_risk` together, which is 49A, not 45A. It cannot bind
  (at most 66 nM against a walk of at least 170 nM).
- **N3** `test_continuous_survival_memory.py:278`. Plan sections 3 and 5 ask for bitwise-equal
  "estimates and record". The test compares psi, std_error, standardized_score and steps. Add
  initial_psi, bounded_share, frozen_share, off_grid_share and the band (one line each).
- **N4** `continuous-time-survival.md:267-268`. "Each dropped array is a mutation that falls below
  the measured peak" overstates. Two drops are tested: one `(2,J,n,M)` array from the whole fit,
  and the censoring jumps from the `_initial` window. Also, "and phase by phase" can be read as
  the 10% bound per phase, which is not tested; only upper bounds are.
- **N5** `diagnostics.py:449`. "against the fit's `max_memory_bytes`" should add "or the memory
  available when it is None".
- **N6** `_memory.py` `largest_fold`. The one-line docstring has no Parameters or Returns. The
  module is private and not rendered, so this is optional under the numpydoc rule.
