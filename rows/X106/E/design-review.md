# X106 part E design review

- Reviewer: Opus 5.5 medium subagent
- Date: 2026-11-14
- Stage: plan design review (no implementation or acceptance evidence reviewed)
- Plan: `rows/X106/E/comparison-plan.md`, rev 1
- Baseline read: cleverly-tmle `ace81996` (`git show ace81996:src/cleverly/estimators/atmle.py`).
  The main checkout at `/home/user/cleverly-tmle` carries an uncommitted prototype of E1 on
  branch `claude/project-thread-r8p41x`; it was read as the plan's prototype, not as baseline.

## Verdicts

| component | verdict | reason |
| --- | --- | --- |
| E1 | **REVISE** | The bitwise claim holds on reading. Fix before acceptance runs: the arm-isolation hole (finding 1), the memory analysis and missing memory budget (2, 3), the version-fragile public literals (4) and the 10k memory measure (5). |
| E2 | **READY (gate only)** | The gate is sound and nothing is implemented under it. Fix finding 11 in the same revision. Any E2 work needs a new plan revision and a new design review, as the plan says. |

## The bitwise claim (check 1)

I walked through all three changes against `ace81996:atmle.py:191-290, 573-648`. I found no
change in arithmetic, operands or order on any float that feeds `risk == risk.min()`, the KKT
acceptance or the solver's slack tests.

- **Held slices.** `basis[held]`, `multiplier[held]` and `response[held]` give the same
  C-contiguous copies once per fold as they did once per penalty. The scoring expression and
  the `loss[k] +=` order over folds and penalties are unchanged.
- **Column copy.** `self.x[:, self.usable]` is deterministic, so a copy stored once and a fresh
  copy per call have the same bytes, dtype and strides. The plan describes that copy wrongly,
  though (finding 6).
- **`_path` and `solve`.** The warm start (`standardized`), `gram` and `linear` evolve exactly
  as before. `kkt` reads only `self.x`, `self.response`, `self.usable` and `self.scale`, and
  writes no state. The final full-row path is still `grid[: index + 1]` on the full-row problem,
  and `kkt` is then evaluated once on the same `coef` with `float(grid[index])`, the same value
  baseline passed as `float(lam)`. So `Selection.penalty`, `.kkt` and the refusal's f-string
  arguments match. `lasso_solutions` keeps the grid validation, the error messages and the
  per-solution `kkt`. An empty grid still returns `[]`.
- **Aliasing.** `np.asarray(basis, dtype=float)` may alias the caller's array, but nothing on
  the path writes to it, at baseline or in the candidate.
- **BLAS.** Both arms call GEMV with operands of the same shape, layout and contents.
  scipy-openblas (0.3.31 and 0.3.34 in the assessment record) blocks GEMV by dimension and uses
  unaligned loads. Multithreaded GEMV splits outputs, not the reduction. So the result does not
  depend on the pointer's alignment, which differs between a stored copy and a fresh one.
  That is an assumption about the BLAS, not a guarantee. The evidence-directory replay of the
  six captured calls is the check, and CI runs only on Linux (`.github/workflows/ci.yml`).
  Finding 13 asks the plan to say this.

## Findings

1. **major: the arm isolation can accept candidate code as baseline.** The harness checks
   `git rev-parse HEAD` and the sentinel `hasattr(atmle._RLoss, "_path")` (plan §4). The main
   checkout is at HEAD `ace81996` with the uncommitted prototype, which names the method
   `path`, not `_path` (`git diff`, `atmle.py:280`). A "baseline" arm that resolves to that
   checkout therefore reports HEAD `ace81996` and sentinel false, passes both baseline checks,
   and runs candidate code. HEAD does not record uncommitted edits.
   *Fix:* record `git status --porcelain` for each arm and refuse a dirty worktree. Make the
   sentinel a content check: compare the SHA-256 of the imported `atmle.py` with
   `git show <arm sha>:src/cleverly/estimators/atmle.py`. If a name sentinel is also kept, it
   must use the method name that actually ships.

2. **major: the memory analysis is wrong, and the 1.05 limit is at risk.** The plan says peak
   RSS "should not grow materially, because the baseline already allocates both copies inside
   the same loop" (§2 E1). That holds for the fold problem but not for the full-row `problem`.
   `problem = _RLoss(...)` is built before the fold loop (`atmle.py:614`) and lives through it.
   With `xu` built in `__init__`, the full-row copy (`8 * n_sel * |usable|`) stays alive
   alongside every fold's `sub.xu` and `sub.x`/`sub.z`. Baseline had only one transient
   fold-sized copy at a time. For the bias call at 100k, `66,666 * 61 * 8 B ≈ 31 MiB` is added.
   The limit allows `0.05 * 686 MiB ≈ 34 MiB` (assessment peak, `results.jsonl`), and the
   overhead scales linearly to 1m. `__init__` also now copies `x[:, usable]` twice (`xu` and
   `z`, `atmle.py:229, 238`), which adds time to what the plan calls the largest remaining
   cost. *Fix:* in `__init__`, set `z = self.xu` instead of indexing again; the projection
   allocates a new array, so this is bitwise. Then either build `xu` lazily on the first
   `coefficients` call, so the full-row problem creates it only after the fold objects are
   freed and a `k = 0` problem never builds it, or state the added bytes and check them
   against the limit before runs. Correct the §2 memory paragraph either way.

3. **major: no memory budget and no memory guard are declared.** The procedure says "Declare
   wall and memory budgets before execution" and asks for the guard type. §4 sets wall budgets
   only and uses no poller. The assessment ran atmle under a 5,120 MiB limit. Linear scaling
   from 686 MiB at 100k gives about 6.7 GiB at 1m, which is above that limit and close to half
   of the machine. *Fix:* declare a per-process RSS budget for each n, for example 12 GiB at
   1m. Name the guard (cgroup `memory.max`, or a poller with its interval covering the process
   tree). Record an OOM kill or a guard trip as "memory-guarded", a censored observation, as
   the procedure requires.

4. **major: test 5 stores floats from a full fit as literals.** The fit runs `GLM` and
   scikit-learn `LogisticRegression`, whose last bits move with library versions. CLAUDE.md
   says "A test must tolerate rounding changes from library versions and fail only on a real
   change". *Fix:* run the same small fit twice in one process, once as shipped and once with
   `atmle._RLoss` and `atmle.select_working_model` monkeypatched to the frozen reference.
   Compare estimates, SEs, intervals, selections, passes and convergence flags bitwise. The
   check is still bitwise, and it is immune to library versions.

5. **major: the 10k memory check measures almost nothing.** Parent plan §2.2 judges small-data
   memory on incremental stage RSS, because imports dominate whole-process peak at 10k (about
   200 MiB at 1k, `results.jsonl`). The plan judges every cell, 10k included, on whole-process
   peak. Its incremental figure is the `ru_maxrss` difference after `fit` minus after
   `fixture`, which reads 0 whenever the fit's peak stays below the import peak. Then neither
   number can detect a regression. *Fix:* reset the high-water mark after `fixture` by writing
   `5` to `/proc/self/clear_refs`, then read `VmHWM` from `/proc/self/status` after `fit`.
   That gives an absolute fit-stage peak. Judge 10k on it, as §2.2 says, and report it in
   every cell.

6. **minor: the column copy is F-ordered, not C-contiguous.** §2 E1 item 2 says
   `self.x[:, self.usable]` is a "C-contiguous copy". With NumPy 2.5.4, a fancy index on
   axis 1 returns an F-contiguous array (checked: `C=False, F=True`). Bitwise equality still
   holds because both arms get the same layout. But an implementer who "fixes" the layout with
   `np.ascontiguousarray` would change the GEMV kernel and lose bitwise equality. *Fix:*
   correct the text, and add an assertion to test 4 that `xu.flags` equal those of a fresh
   `x[:, usable]`.

7. **minor: the column-copy guard depends on attribute names and would fail the lazy fix.**
   "A counting wrapper on `coefficients` that asserts it does not index `self.x`" can be
   built: swap `self.x` for a counting subclass view after construction; `kkt` uses `.T` and
   `@`, not `__getitem__`. But it tests the code's shape, and it fails once `xu` is built
   lazily (finding 2). *Fix:* guard on behavior. Either count `__getitem__` with an
   integer-array key on `x` over a whole `_path` and require at most one per `_RLoss`, or bound
   the `tracemalloc` peak of 100 `coefficients` calls at a small n well below
   `100 * 8 * n * |usable|`. The `kkt` call count and the boolean-slice counter work as
   described: `np.asarray` inside `_RLoss` drops the subclass only after the
   `select_working_model`-level slices have been counted, and those slices are the target.

8. **minor: the witness constructions are left unspecified for the two hardest cases.**
   - Risk ties: an exactly flat risk is hard to build on purpose. Ties arise naturally when the
     response is noise. Every fold's `lambda_max` is below the full grid's first values, so the
     leading penalties give identical coefficients, and the minimum is tied over that block.
     Specify this construction, and assert that `np.flatnonzero(risk == risk.min()).size > 1`.
   - KKT refusal: no existing test makes `select_working_model` refuse
     (`grep "optimality tolerance" tests/` finds nothing). Specify how, following
     `test_atmle_engine.py:195-211`: monkeypatch `atmle._feature_sign` and
     `atmle._coordinate_descent` to return a stalled point. The frozen reference must resolve
     the solver through the `atmle` module so that both versions see the same stall.

9. **minor: the mutation control is under-specified and alone.** For fold 0, "Held slices
   taken from the previous fold" does not exist. *Fix:* define it as slices computed once
   before the fold loop, from the first fold. That is the realistic hoisting bug. Test 1
   catches it through `risk` on any fixture with `grid.size > 1`. Add two more recorded
   mutants: a final path to `grid[:index]` (off by one), and a `_path` that restarts each
   penalty from zero instead of warm-starting. With these, the nondegeneracy check can require
   `grid.size > 1` and at least two folds; an interior index is not needed to detect any of
   these.

10. **minor: the frozen baseline copy in the fast suite is permanent dead code.** It ties every
    future intentional change to `_RLoss` to editing a copy. CLAUDE.md says not to preserve an
    implementation shape. *Fix:* build the fast-suite oracle from the public pieces instead.
    For each fold, `lasso_solutions(basis[~held], ...)` with the same scoring expression, then
    `lasso_solutions(basis, ..., grid[: index + 1])[-1]`, all asserted with `array_equal`
    rather than `approx` as in `test_atmle_engine.py:214-231`. Test 2 pins `lasso_solutions`
    to the frozen copy. Keep the frozen copy in the evidence directory, or in the fast suite
    only until the part merges.

11. **minor: the E2 rule names one cell, and §4 profiles two.** §2 E2 conditions on "cell A at
    100k"; §4 profiles A and W "for the E2 rule". Wider dictionaries shift cost toward the
    solver. *Fix:* the condition holds if either A or W at 100k reaches 20%. Also note that
    cProfile overhead inflates the Python-heavy `_feature_sign` relative to BLAS, so the 20%
    screens; it does not measure.

12. **minor: the stress cells leave out difficult cases and fold counts without saying so.**
    The procedure asks for "selected difficult cases that can activate guards, convergence
    fallbacks". Every timing cell uses ordinary overlap and a well-conditioned dictionary. Outer
    `n_folds` (3 only), inner fold count and `controls_only` have no timing cell. *Fix:* add
    one 100k cell that reaches the solver fallback or near-collinearity, for example `W5` equal
    to `W1` plus small noise, or a 2% outcome rate. Gate it by the semantic contract and the
    nonregression limits, not the 2.0 gain. Alternatively, list these dimensions as unmeasured
    exclusions in the acceptance scope. Record `n_trial`, `n_external`, the selection rows and
    `J` for each call, as the procedure requires.

13. **minor: the BLAS assumption and arm identity are left implicit.** *Fix:* state in §5 that
    the bitwise contract assumes the locked scipy-openblas, whose GEMV result depends on
    dimensions and layout but not alignment. Name the evidence-directory replay as the check,
    and say that a mismatch there sends E1 to the M1 (b) contract. Record `threadpoolctl` info
    in every stage record, as the assessment did.

14. **nit: the decision rules need to be spelled out.**
    - 10k nonregression sizing: `t * s_80 / sqrt(n) <= (log 1.10 - log r_pilot) / 2`, where
      `r_pilot` is candidate over baseline. A pilot at or above 1.10 means REVISE.
    - Floors: pass if the ratio bound meets the limit or the bound on the mean absolute
      difference is within the floor (0.05 s, 20 MiB).
    - Memory: the bound is a t-bound on the mean paired log ratio.

15. **nit: the P threshold has no stated basis.** No pooled profile exists at 100k. Give the
    share of the pooled fit spent in selection from the 1k run or a quick profile, so 1.5 is
    reasoned before the pilot. It is already fixed before the runs, so this is not a validity
    problem.

16. **nit: the in-thread time estimate looks low.** Cell W at `p = 8` (about 2.5 times the
    columns) probably takes 150 to 250 s per baseline run, so 12 or more pairs alone approach
    an hour. Re-estimate after the pilot. Any cell projected past 90 minutes goes to the runner
    (parent §2.2).

## Other required fields (check 2)

Present and concrete: entry point, both forms, baseline and rebase rule, bottleneck with
profile and locators, the change, what remains expensive, mode, library alternatives (§7),
fixtures, dimensions, pairing and order, stage boundaries, wall budgets, tolerances (bitwise),
thresholds, regressions, witnesses, owner and rollback.

Missing: the memory budget and guard (finding 3).

## Studies and E2 (check 4)

The study decision follows parent §2.4: a bitwise E component regenerates nothing. The two
studies are the only ones on the path (`tests/studies/adaptive_tmle_{trial,selective}.py`), and
neither has a grid row (`docs/technical-reference/index.md:55`). The replicate-0 spot replay
goes beyond what §2.4 requires and is welcome; stopping on a mismatch is the right rule. The E2
gate is reasonable. It correctly records that scikit-learn's coordinate descent cannot be
bitwise and would need M1 (b) and the replay.

## Re-review of rev 2

- Reviewer: Opus 5.5 medium subagent
- Date: 2026-11-14
- Stage: plan design review, plan rev 2
- Read: the plan (rev 2); candidate `ae9330fc` at `/home/user/wt-cand` (diff against
  `ace81996`); `tests/unit/test_atmle_selection_equivalence.py`; the harness in
  `evidence/2026-11-14/` (`probe_e.py`, `compare.py`, `frozen_reference_check.py`,
  `frozen_reference_tests.py`, `capture_calls.py`, `study_replay.py`).
- Run:
  - The new test file at the candidate: 27 passed.
  - `tracemalloc` peaks, in copies of the dictionary: candidate 6.17 on the test's 5-fold
    fixture (6.13 with `k = 2`, 6.66 with 10 folds, 4.68 with 2 folds); baseline 8.64; eager
    `xu` 7.14; the candidate without the `del` 9.61.
  - The `clear_refs` behaviour on this kernel: the write resets both `VmHWM` and `ru_maxrss`
    (229,104 KiB before, 34,032 KiB after).
  - A normalized diff of the frozen copy in `frozen_reference_tests.py` against
    `ace81996:atmle.py`: code-identical apart from names, annotations and docstrings.

### Verdicts

| component | verdict | reason |
| --- | --- | --- |
| E1 | **REVISE (narrow)** | The design and code now resolve findings 1 to 16. The bitwise argument still holds for the committed code: `xu` is a `cached_property` with the same fancy index, and `del` changes no arithmetic. Two harness defects in the memory measurement (R1, R2) must be fixed before any pilot. R3 must be fixed before cell D runs, and R4 and R5 before the PR. A re-check limited to R1 to R5 suffices; the design need not be reviewed again. |
| E2 | **READY (gate only)** | Finding 11 is resolved: the rule now covers cell A or W, and the plan notes the cProfile caveat. |

### Resolution of rev 1 findings

| # | status | evidence |
| --- | --- | --- |
| 1 | resolved | `probe_e.py` refuses a dirty worktree (`--untracked-files=no`), an imported `atmle.py` whose SHA-256 differs from `git show HEAD:`, an import path outside the worktree, and a sentinel that does not match the arm. The sentinel now uses the shipped name `path`. |
| 2 | resolved | The column copy is lazy (`atmle.py` `cached_property xu`) and each fold's state is released (`del`). Measured peak 6.2 copies against 8.6 at baseline. |
| 3 | resolved | `compare.py` polls `VmRSS` over the process tree every 0.5 s against a budget per n and records a kill as memory-guarded. The plan names no 10k wall budget; `compare.py` uses 300 s (R6). |
| 4 | resolved | In one process, the shipped fit is compared with a fit whose `select_working_model` is the oracle, by exact equality through the fit's whole tree. A one-column mutation shows the comparison has something to detect. No literals are stored. |
| 5 | partly | The `clear_refs`/`VmHWM` design is right, but it breaks the whole-process figure (R1), and the summary does not compute the metric the plan judges (R2). |
| 6 | resolved | Text corrected; the test asserts that `xu.strides` equal a fresh copy's. |
| 7 | resolved | The guard now checks behaviour: `xu` is absent before the first call, and the path is unchanged after `x` is overwritten with NaN. |
| 8 | resolved | The `fold-indicator` fixture ties the risk at all 100 penalties (asserted). The refusal is forced by setting `KKT_TOLERANCE = 0`, and the message and refusal are compared. |
| 9 | partly | The three mutants are in the fast suite. The warm-start mutant cannot be caught by test 1 (R4). |
| 10 | answered | Section 9: the oracle uses the public helpers, and a one-time frozen check runs in the evidence directory. Sound, with the CI gap of R4. |
| 11, 13, 14, 15, 16 | resolved | Plan §2 (E2 rule), §2 (BLAS assumption), §4 (sizing and floors), §1 (P profile, 94%; threshold 2.0 fixed before any pilot), §4 (90-minute rule per cell). |
| 12 | resolved, with R3 | Cell D is added and the exclusions are listed; R3 covers what cell D still lacks. |

### Remaining findings

R1. **major: resetting the high-water mark also resets `ru_maxrss`, so the record's
whole-process peak is wrong.**
- On Linux, `getrusage(RUSAGE_SELF).ru_maxrss` reads the same mm high-water mark that
  `clear_refs 5` clears. Measured here: 229,104 KiB before the reset, 34,032 KiB after.
- So `peak_rss_mib` in `probe_e.py` (`rss_mib()` called after the fit) is the fit-stage peak,
  not the whole-process peak that plan §4 says is reported. Every `rss_mib` stage marker after
  the reset is affected too.
- *Fix:* read `VmHWM` just before the reset as `pre_fit_hwm`, and report the whole-process peak
  as `max(pre_fit_hwm, VmHWM after fit)`. Report `compare.py`'s `polled_peak_mib` beside it,
  labelled sampled at 0.5 s. Also read `VmHWM` right after the reset and refuse the run unless
  it is within a few MiB of `VmRSS`, so a kernel that ignores the write cannot pass silently.

R2. **major: `compare.py summary` does not compute the memory metric the plan judges.**
- Plan §4 judges every cell on the incremental fit-stage peak (`VmHWM - VmRSS`). It uses the
  upper 95% t-bound of the paired log ratio (candidate over baseline) against `log 1.05`, with
  a 20 MiB floor on the paired difference.
- `summary` loops over `fit_s`, `fit_stage_peak_mib` (absolute) and `peak_rss_mib` (wrong, R1).
  It never reads `incremental_fit_rss_mib`, so the judged number would be computed by hand or
  not at all. The absolute fit-stage peak includes the imported libraries, which mutes the
  ratio, most at 10k.
- *Fix:* add `incremental_fit_rss_mib` to the summary. Print its upper bound as candidate over
  baseline, that is `exp(-lower)` of the base-over-candidate interval, next to the
  difference-floor bound, and print the pass or fail of both limits directly. Do the same for
  the 10k wall limit.

R3. **minor: cell D is not fully specified.**
- (a) The pilot list in §4 ("cell A at 100k and at 10k, W, P") leaves out D, so D has no count
  rule.
- (b) A KKT refusal is plausible on a near-collinear dictionary. §4 makes any refusal fail the
  cell, yet the same refusal at both arms is the outcome the bitwise contract predicts.
  `probe_e.py` exits non-zero on the raised `CapabilityError`, and `outputs_equal` is then
  false.
- (c) The "nonregression" rule (lower bound of baseline over candidate at least 1.0) requires
  a significant speedup. That is stricter than nonregression and should say so.
- (d) Nothing confirms that D actually reaches the solver fallback that justifies it.
- *Fix:*
  - Pilot D, and size it on the 1.0 rule or on an upper bound of 1.10 for candidate over
    baseline.
  - Catch `CapabilityError` in `probe_e.py`, record its message and refusal in the digest, and
    count identical refusals at both arms as equal.
  - Count `_coordinate_descent` calls in D's profiled run, and record in the packet whether D
    was hard for the solver.

R4. **minor: the fast-suite oracle shares `_RLoss.path` and `xu`, so CI no longer pins the
path bit for bit.**
- `_reference_select` calls `lasso_solutions`, which goes through `_RLoss.solve`, `path`,
  `coefficients` and `xu`. Section 9 says so, and `test_the_penalized_columns_are_copied_once_per_problem`
  covers `xu`.
- But a future change inside `path`, such as dropping the warm start, would pass test 1. The
  warm-start check in `test_the_equivalence_sees_the_defects_hoisting_could_introduce` only
  shows that warm and cold paths differ; its comment ("the exact comparison must detect")
  overstates what it shows. The existing `test_atmle_engine.py` checks of `lasso_solutions` are
  approximate (`atol=1e-10`).
- *Fix:* add a small path oracle to the test file, written from the public pieces without a
  frozen class. Build `gram = z.T @ z / total` and `linear = z.T @ y / total` from a
  constructed `_RLoss`'s `z`, `y` and `total`, then loop `atmle._lasso` with the warm start.
  Map the result to the original scale with `x[:, usable]`, using the same `coefficients`
  arithmetic. Assert `array_equal` with `path(grid)` on the test-1 fixtures. The warm-start
  mutant then becomes one test 1 would catch.

R5. **minor: the `tracemalloc` bound has a thin margin, and the lazy check already covers what
it was tuned to catch.**
- The bound is 6.6 copies against a measured 6.17. The headroom of 0.43 copies is smaller than
  one dropped or kept NumPy temporary (about 0.8 copies here), so a NumPy change to temporary
  handling could fail it with no regression. That conflicts with CLAUDE.md's rule on version
  rounding.
- The bound also holds only for the fixture's 5 folds: 10 folds read 6.66.
- The eager-copy mutant it was tuned against (7.14) is already caught by
  `"xu" not in vars(problem)`. The defect only this test catches is a missing `del`, which
  reads 9.61.
- *Fix:* raise the bound to about 7.9 copies, the midpoint of 6.2 and 9.6. Rewrite the comment
  to name the missing `del` as the target and the vars check as the eager guard, and keep the
  fixture's fold count fixed in the comment.

R6. **nit: the harness lags the plan.**
- `capture_calls.py` builds only the cell A fixture, but §5 says captures are made for W and D
  too. Give it `--cell`, reusing `probe_e.py`'s fixture code.
- `study_replay.py` compares only kept rows. Also compare the failure counts in
  `outcomes.dropped`, and refuse when the sentinel does not match the arm.
- Plan §4 lists no 10k wall budget; state the 300 s that `compare.py` uses.
- `probe_e.py` hashes selections only where `hasattr(value, "selected")`. Assert
  `dictionary_widths` is non-empty, so a renamed field cannot silently drop the selections
  from the digest.

R7. **nit: stage.** E1 was implemented before this review read READY (plan §9). It is
disclosed and no acceptance run started, so nothing is invalid. The acceptance packet's
"Plan/design review" line should record the order.

## Re-check of rev 2.1

- Reviewer: Opus 5.5 medium subagent
- Date: 2026-11-14
- Stage: plan design review, narrow re-check of R1 to R6 (plan rev 2.1, cleverly-tmle
  `b560dcbc`)
- Run:
  - The test file at `b560dcbc`: 30 passed.
  - `compare.py summary` on the smoke file
    (`/tmp/claude-0/-home-user/2d48e66f-95e4-5816-95e0-150dcb4ac7c7/scratchpad/e/smoke.jsonl`,
    2 pairs of cell A at 10k).
  - A diff of `capture_calls.py`'s fixture block against `probe_e.py`'s: identical.

### Verdict

| component | verdict |
| --- | --- |
| E1 | **READY** for the pilot and the acceptance runs. The items below do not block. Fix N1 before any primary-cell result is read; fix N2 to N4 before the acceptance packet. |
| E2 | READY (gate only), unchanged. |

### Resolution

| # | status | evidence |
| --- | --- | --- |
| R1 | resolved | `probe_e.py` reads `VmHWM` before the reset and refuses the run (exit 4) if `VmHWM` stays more than 4 MiB above `VmRSS` after it. `peak_rss_mib` is the largest of the `VmHWM` readings. In the smoke data the whole-process peak equals the fit-stage peak, which fits a pre-fit RSS of about 246 MiB. |
| R2 | resolved | `summary` covers `incremental_fit_rss_mib` and prints `verdict_gain`, `verdict_wall_limit` (candidate over baseline at most 1.10, or the difference within 0.05 s) and `verdict_memory` (1.05, or within 20 MiB). The bounds are the right side of each interval. The smoke run shows a false wall verdict on 2 pairs only because t at 1 degree of freedom is 12.7; the point ratio is 1.94. |
| R3 | resolved | Cell D has its own 5-pair pilot, the 10k count rule and the 1.10 wall limit, with no gain required. `CleverlyError` is caught (`CapabilityError` is a subclass) and the refusal text is hashed, so identical refusals compare equal. The diagnostic capture found 1 coordinate-descent fallback at 100k. |
| R4 | resolved | `test_the_coefficient_path_equals_the_replaced_loop` pins `path` and `lasso_solutions` bit for bit against the replaced warm-started loop, which uses `_lasso` and the per-call `x[:, usable]`. A warm-start or column-copy defect inside `_RLoss` now fails in CI. |
| R5 | resolved | The bound is now 7.9 copies, between the measured 6.2 and the 9.6 of a fold problem kept into the next fold. The eager-copy case is caught by the `vars` check. |
| R6 | resolved | `capture_calls.py` builds every cell's fixture. `study_replay.py` checks the sentinel (a mismatch counts as a failure), compares the lost-replicate counts and excludes only `*_seconds` columns. The plan states wall budgets per n. `probe_e.py` raises when it hashed no selection. |

### Remaining items

N1. **minor: in a primary cell, a refusal at both arms should fail the cell.** Plan §4
"Failures" and `compare.py`'s `ok` filter count an identical refusal at both arms as a matched
pair in every cell. In cell D that is right. In A, W and P, the baseline completes today
(assessment), so a refusal there means the speed claim would be timing a refusal. *Fix:* limit
matched refusals to cell D in §4, and have `summary` withhold the gain verdict when any pair
of a primary cell is `refused`.

N2. **nit: `summary`'s verdicts ignore unmatched pairs.** The verdicts are computed over
matched pairs only. *Fix:* report one `verdict_cell` that also requires every pair matched,
`all_outputs_equal`, and no `failed`, `timed out` or `memory-guarded` status.

N3. **nit: a zero incremental peak breaks the memory interval.** `log(b / c)` with a zero
`incremental_fit_rss_mib` gives inf or NaN. The value is about 45 to 55 MiB at 10k, so this is
unlikely. *Fix:* when either value is 0, judge on the difference floor alone.

N4. **nit: `capture_calls.py`'s docstring is wrong about the fixture.** It says the script
reuses `probe_e.py`'s fixture code "by running it". It is a copy, currently identical. *Fix:*
correct the docstring, or import a shared fixture function so the two cannot drift.

## Author's note on N1 to N4

Adopted in rev 2.1 before any pilot: `compare.py` counts an identical refusal as matched in
cell D only, gives each cell one verdict that also requires every pair matched with equal output
hashes, judges memory on the 20 MiB floor alone where an incremental peak is 0, and the
`capture_calls.py` docstring now says its fixture is a copy of `probe_e.py`'s.
