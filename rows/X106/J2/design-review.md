# X106 part J2 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/J2/comparison-plan.md` rev 1, with the J2a prototype it cites. Binding context:
`rows/X106/plan.md` rev 3 sections 2 (modes E and G, 2.1 guard rules including "existing guards
(R2)", 2.2 counts, 2.3 witnesses, 2.4 studies) and 3.10 (J2 bullet), not reopened here;
`external-review/scaling-assessment-2026-11-14/review-procedure.md`; CLAUDE.md scientific-change
rules. Code: baseline cleverly-tmle main `70ccd44` (clean worktree), prototype `a40972b` on
`claude/project-thread-6so5bq` (a1 and a2 only; extracted read-only with `git archive`). Stage-0
evidence: `rows/X106/J2/evidence/2026-11-18-profile/`. Reviewer: independent design review,
2026-11-18.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| a1 shared per-plan and per-node arrays | REVISE | 1, 9, 10 |
| a2 observed-history design cache | REVISE | 1, 2 |
| a3 shared regimen arm in the node fluctuation | READY (nit 21 before the witness is written) | none |
| a4 presence check fast path | REVISE | 3 |
| c1 per-horizon hazard states released | READY (finding 6 before implementation) | none |
| c2 hazard path budget and `max_memory_bytes=` | REVISE | 4, 5 (7 and 8 before any run) |
| d1 retention guard (outline) | REVISE (its own revision and review, as planned) | 18 |

The mechanism is sound where it was checked: every probe below gave equal estimates at both arms,
the cache keys cannot collide while the cache holds their sources, and no shipped code writes into
a cached array. The two gating problems in J2a are memory regressions that the plan's cells cannot
see. First, the cache keeps every entry alive until the draw ends, including entries that are never
read again. Second, the design cache grows as `n·T²`, while the plan bounds it at `8n(p_0 + T)`.
Together they raise the traced peak of end-of-study `LTMLE`, `SDR` and `IPSI` fits by 1.4x to 2x,
and leave retention unchanged. a4's fast path is not exact on one constructible input. c2 calibrates
the default targeting but still not the default folds. It also gives `max_memory_bytes=None` a
meaning on `LTMLE` that J2d will contradict.

Counts: **blocker 0, major 5, minor 13, nit 4.**

## How the checks were made

The probes were small diagnostic runs on this container, with the five thread variables at 1, so
none counts toward a pilot. Each arm was selected with `PYTHONPATH` (main worktree `src`, or the
prototype extracted to `/tmp/claude-0/j2review/proto/src`), and each record printed
`cleverly.__file__`. Fixtures were the plan's `tfix.py` (GLM and logistic learners, three folds,
bands off) and `peaks.py` (the H17 fixtures). Scratch files are in `/tmp/claude-0/j2review/`.

**Traced peak and retention, baseline / prototype** (`mem.py`: tracemalloc over `fit`, then
retention after `gc.collect()`):

| fixture | peak MiB | retained MiB | first two psi |
| --- | --- | --- | --- |
| LTMLE end of study, T = 8, n = 5k | 9.9 / 14.8 | 9.2 / 9.2 | equal |
| SDR end of study, T = 8, n = 5k | 20.4 / 32.0 | 14.0 / 14.0 | equal |
| IPSI end of study, T = 4, n = 5k | 11.8 / 16.4 | 8.5 / 8.5 | equal |
| IPSI end of study, T = 16, n = 5k | 44.5 / 74.8 | 32.7 / 32.7 | equal |
| IPSI end of study, T = 32, n = 3k | 53.2 / 107.2 | 39.1 / 39.1 | equal |
| LTMLE survival, T = 4, n = 5k | 10.7 / 9.9 | 10.3 / 7.9 | equal |

**Cache census** (prototype, wrapping `cached`: calls, hits, bytes stored on a miss):

| fixture | history designs stored | `cumulative` hits / calls | `clever` hits / calls |
| --- | --- | --- | --- |
| IPSI T = 16 end of study | 16.2 MiB (history 5.8, history_design 10.4) | 0 / 16 (10.0 MiB held) | n/a |
| SDR T = 8 end of study | 4.5 MiB | 0 / 16 (5.1 MiB held) | 0 / 60 (3.8 MiB held) |
| LTMLE survival T = 4 | 1.4 MiB | 8 / 12 | 14 / 26 |

One draw of the survival fit held two `LongitudinalData` objects. Both reach the cache through
`_fit_mechanism` (`estimator.py:5536` to `sequential.py:2537`), which gave 6 misses of
`covariate_history` for 4 nodes.

**Hazard path.**

- `peaks.py` fixtures 5 and 7 at `targeting="iterative"`: baseline 313.9 and 393.5 MB, prototype
  314.9 and 394.2 MB.
- `hz.py`: an `LTMLE` hazard fit, n = 5k, T = 6, static arms, iterative. It holds 6 live
  `HazardState`s at once (weakref count on `solve_per_horizon`'s states). Every
  `influence_curve_scaled` in the result is a `(5000,)` view whose base has shape `(2, 1, 6, 5000)`.
- `c1sim.py` emulates c1 by monkeypatching `solve_per_horizon` and `influence`, so each horizon's
  influence is computed at once and the state is dropped (full curve arrays kept, which bounds c1
  from above). Fixtures 5 and 7 iterative fell to 191.5 and 221.8 MB. Both are below the one-step
  record (219.8, 241.8) and the prediction (249.1, 290.4).
- The prediction at `(1000, 7, 1, 8, 128)` is 290.4 MB, which confirms the plan's figure.

**Exactness and code reads.**

- a4: `np.isfinite(np.longdouble('1e400'))` is `True`, but `astype(float)` gives `inf`, so the
  fast path reports the value absent, with a `RuntimeWarning`. A `float` subclass fails
  `type(v) is float`.
- Read-only inputs: every member of `default_library` for both tasks, `GLM`, `LogisticRegression`
  and `LinearRegression` fit and predict on a read-only `X`.
- `cloudpickle` round trip on NumPy 2.5.5 keeps `writeable=False` and the identity of shared
  arrays.
- Code reads:
  - Every in-draw caller of `cumulative_with_unbounded` (20 call sites) passes the fit's `g_bounds`.
  - `_clever_covariate` always receives `numerator[:, time - 1]`.
  - `Mechanism`, `Plan`, `LongitudinalData` and `RegimenMasks` are frozen dataclasses, and a ratio
    trim makes a new `Mechanism` by `replace` (`estimator.py:7049`, `:7360`).
  - No in-place write into a cached array was found in `longitudinal/` or `fluctuation/`.
  - `path_slots` is called at `estimator.py:6341`, `:6702`, `:7261` and `hazard.py:1759`, and the
    H17 guard is reached only when `not later_covariates` (`estimator.py:6331-6341`).

## Findings

### 1. Major (a1, a2). The cache keeps every entry until the draw ends, so end-of-study fits peak higher and retain no less

`cached` stores each value with its sources in a dict that lives for the whole draw
(`_fit_cache.py`, `_FitCache.entries`). An entry that is never read again stays alive until the draw
returns, even when the baseline would have freed it at once. On fits with one horizon there is
little to share, so this is pure lifetime extension:

- SDR and IPSI miss on every `cumulative` and `clever` call (0 hits), yet hold those values.
- Every node's history designs are held as well.

Measured above, the prototype raises the traced peak by 1.49x (LTMLE T = 8), 1.57x (SDR T = 8),
1.68x (IPSI T = 16) and 2.0x (IPSI T = 32), and leaves retention unchanged. The stage-0 table
already shows SDR and IPSI with the largest peak-over-retention gaps (405/279, 446/329 MiB at 100k),
and this would widen them. No cell catches it. N1 is T = 2, N2 and M1 to M3 are survival S8, and T1
measures wall time only.

Correction:

- (a) Make a1 entries weak in the value. Keep a `weakref` to each array, or to a small holder for
  tuple and `RegimenMasks` values, and keep the sources only while the value lives (for example,
  hold them on the holder). A value then lives exactly as long as some record or reader holds it.
  That is the sharing a1 claims ("what survives is only what the result itself references").
- (b) Give a2 a bounded lifetime (finding 2).
- (c) Add acceptance nonregression cells at 100k. These are traced peak and incremental stage RSS
  for LTMLE, SDR and IPSI at end of study with T = 8 (the stage-0 fixtures), plus one IPSI end of
  study at T = 32. Limits: traced peak ratio at most 1.05, and RSS at plan 2.2's 1.05 with its
  20 MiB floor. Fix them before the pilot.
- (d) Add a fast-suite guard: the traced peak of an SDR end-of-study fit at n = 2,000 and T = 8
  stays within 1.05 of a committed baseline figure. Check that the prototype fails it.
- (e) Add `SurvivalCTMLE` at the J1 fixture as a descriptive peak cell. J1 exists to release
  candidate arrays, and a draw-long cache must not undo it.

### 2. Major (a2). The design cache is `O(n·T²)`, not `8n(p_0 + T)`, and its time claim is not isolated

"What stays expensive" bounds the cached designs at "about `8 n (p_0 + T)` bytes at most". But
`covariate_history(t)` has width `w_t = p_0 + Σ_{s≤t} p_s`. The cache holds it for every `t`, and
holds `history_design(t, None, include_current)` (width `w_t` plus the arm blocks) for both values
of `include_current`, the Markov windows, and all of these again for each panel object in the draw
(see "How the checks were made"). That is about `8n · Σ_t (3 w_t + arms)`. At S8 (p_0 = 2, one
covariate per node after the first) `Σ_t w_t = 44` columns, so roughly 100 MiB at 100k, which
matches the prototype's 542 − 434 = 108 MiB. The plan's formula gives 8 MiB. At T = 32 the
cache doubles the fit's peak (table above).

T1 measures a2 and a4 together ("history designs and presence check together"). So a2, the
component that costs memory, has no cell showing its own time gain. The expected 1.15 is derived
from cumulative cProfile times that are nested (`history_design` calls `window_covariates`, which
calls `covariate_history`) and therefore not additive (procedure, "cumulative profile times are not
an additive partition").

Correction:

- (a) State the true bound, and put its `Σ_t w_t` term in J2d's prediction.
- (b) Bound the lifetime. Either release node `t`'s designs once the recursion has passed node `t`
  for every horizon, fold and regimen of the draw (state the loop order that makes this possible),
  or build one `nan_to_num`'d `(n, p_0 + Σp)` matrix per panel and serve `covariate_history(t)` as
  a column-prefix view. The second is `O(nT)`, but a view's memory layout differs from the shipped
  C-contiguous copy. Learner arithmetic is then not bitwise by argument and needs the full digest
  on every learner of the default library before it is chosen.
- (c) Attribute the time claim. Since each component is a separate commit, add an arm "candidate
  without the a2 commit" to T1 (or a separate cell T2 on I8), and fix a2's own limit before the
  pilot.
- (d) Report the prototype's unprofiled I8 wall before fixing T1's limit.

### 3. Major (a4). The fast path is not exact for `np.longdouble`, and its type tests must be subclass tests

The shipped rule (`data.py:4230-4239`) treats any `isinstance(value, (float, np.floating))` with
`np.isfinite(value)`, and every other non-`None`, non-pandas-`NAType` value as present. Fast path
A ("every type is `float` or a NumPy floating type", then `np.isfinite(values.astype(float))`)
differs on `np.longdouble`. A value above the float64 range is finite as a longdouble but becomes
`inf` after `astype(float)`, so the fit raises a missing-node `DataError` where the baseline does
not, and it also emits a `RuntimeWarning` (checked above). Fast path B ("no type is `NoneType`,
`NAType`, `float` or a NumPy floating type") is exact only if "is" means `issubclass`. A `float`
subclass holding NaN has `type(v) is not float` and must not be declared present.

Correction: restrict A to element types in exactly `{float, np.float64, np.float32, np.float16}`
(identity on the type). Define B as: no element type `t` with `t is type(None)`, or
`issubclass(t, (float, np.floating))`, or the shipped pandas test (`t.__name__ == "NAType"` and
`t.__module__.startswith("pandas")`). Everything else goes through the shipped loop. Add the
mutation control "longdouble sent through `astype`", which must fail on `np.longdouble('1e400')`,
beside the `2**1100` control.

### 4. Major (c2). The recalibration covers the default targeting but not the default folds

The re-measured `PEAKS` rows run `n_folds=1` with `iterate="best"` and logistic learners
(`peaks.py`). The defaults are `targeting="iterative"`, `iterate="last"` and `n_folds=10`
(`estimator.py:1406`, `:1629`, `:5073`). The plan's own diagnosis is that the guard "does not
cover the default targeting". The same reasoning applies to cross-fitting, which adds per-fold
models and predictions that the one-fold record never saw, and c2 still claims "guard correctness".

Correction: add to the c2 measurement at least two fixtures (one with J = 2) at `n_folds=10`, in
both targeting modes and at both `iterate` values. Refit on the maximum over everything measured.
State in the `PATH_SLOT_BYTES` comment exactly which configurations the prediction covers. If
folds do not raise the peak, say so with those rows as evidence.

### 5. Major (c2). One `max_memory_bytes=` with two meanings of `None`, and a silent no-op on unguarded paths

c2 adds `max_memory_bytes=` to `LTMLE`, with `None` meaning the fixed 2 GiB. Plan 2.1 R2 permits
keeping that budget. J2d then adds a guard on the same `LTMLE` argument, with `None` meaning
`available_memory()`. Until J2d lands, the argument is accepted and does nothing on every `LTMLE`
fit that never reaches `_enumerate_paths`: iterated mean, deterministic multi-node hazard, held or
single-node hazard, and covariates after baseline. CLAUDE.md requires an explicit refusal rather
than a convenient silent outcome.

Correction: rev 2 fixes the public contract now.

- (a) The docstring says what `None` means for each guard the estimator has, and that an explicit
  value replaces every guard's budget in both directions.
- (b) Pick one behaviour for an explicit value on a fit that reaches no guard and test it: either
  refuse with a message naming the hazard path-enumeration preflight (J2d removes the refusal), or
  document it as read only by that preflight.
- (c) Thread the value to all four `path_slots` call sites (`estimator.py:6341`, `:6702` (the
  part I preview), `:7261`, `hazard.py:1759`) and test each.
- (d) Name the estimators that reach `_enumerate_paths` instead of "the hazard routes that reach
  it".
- (e) Say what the `CausalStudy` facade does before D3: it guards at the default and its refusal
  names `LTMLE(max_memory_bytes=...)`, as plan 2.1 requires.

### 6. Minor (c1). Copy the kept slices, replace the basis list with one stack, and fix the route description

- The baseline files each curve as `np.asarray(curves[r, j, h])` (`hazard.py:4198`), a view.
  Checked: the base is the state's whole `(R, J, H, n)` array. So "keeps only that horizon's
  levels and curves slice" frees nothing unless the slice is copied. Write "a copy of
  `levels[:, :, h]` and `curves[:, :, h]`" (bitwise). Declare the side effect: retention also
  falls, by about `(H − 1)·R·J·H·n·8` bytes (about 90 MB at `hazard_t8`, 100k). J2c-M1 measures
  peak, so add retention as a reported, unlimited measure.
- "`np.asarray(basis)` once per outer iteration" must replace the list (`basis = np.stack([...])`
  and iterate its rows), not sit beside it. Otherwise two copies of `size·nTUJ` coexist through the
  Jacobian probes. Check that `_bounded_hazard_step` accepts the stacked array.
- `target_hazard_msm` does not call `_target`. It builds `reports` from one `walk_curve` state
  (`hazard.py:4316-4318`), so it moves with the `_cell_fits` change, not with `_target`'s.
- The emulation above shows c1 alone takes the iterative peak below the one-step record on fixtures
  5 and 7. State that c2's refit may then be close to a no-op.

### 7. Minor (c2). The admission test cannot run in the fast tier as written, and the record has no mutation control

"`max_memory_bytes` above the prediction admits a fit the 2 GiB limit refuses" would run a fit
predicted above 2 GiB. Instead, test the preflight: call `path_slots` (or `fit` with learners that
raise if touched, as the H26 test's `_Untouched`) with the budget one byte below and one byte above
the prediction (plan 2.1 M3). Add the M3 mutation control: dropping the `PATH_STATE_BYTES` term must
fail the `PEAKS` test. A refusal that names the override changes the H17 message, and moved
constants may move the H17 fixture (`test_hazard_multinode.py:971-974` asserts
`peak > limit >= path_peak(slots // 2)`). So replace "unchanged except the constants" with the
actual edits. R2 keeps the message, so declare the added clause as the 2.1 requirement it meets.

### 8. Minor (c2, studies). The listed cells include paths the guard never reaches, and omit the per-worker share

H17 runs only for `survival_model="hazard"`, multi-node, and `not later_covariates`
(`estimator.py:6331-6341`). The X70 (b2) and `hazard_time_varying_multinode` cells have covariates
after baseline and never reach it. The guard's registered cells are `canonical_hazard_multinode`'s
scenarios, including the five-node 32-path variant. List those, and every known-policy multi-node
fixture under `tests/unit/`, with old and new predictions. In both directions, list the band of
`(n, T, U, J, p)` whose outcome changes, not only the rise. Add the predicted bytes per worker at
each study's declared `--jobs` against the per-worker share (plan 2.1).

### 9. Minor (a1). Shared `RegimenMasks` are not frozen

The prototype's `frozen` marks only arrays, tuples and lists (`_fit_cache.py`, `frozen`). The
cached `Plan.masks` value is a `RegimenMasks` whose `uncensored`, `followed` and `event_free`
arrays stay writeable while every reader shares them. The plan says "its arrays are marked
read-only". Either freeze the array fields of a cached frozen dataclass, or state that masks are
exempt and why (no record holds them, and every reader takes `&` into a fresh array).

### 10. Minor (a1, m7). Two declared mutation controls cannot fail end to end

- **Bounds.** Within a draw, every caller passes the fit's `g_bounds` (20 call sites). A refit
  with other `g_bounds` is a new draw with a new cache. So "dropping `bounds` from the cumulative
  key must fail on the `g_bounds` refit" passes under the mutation.
- **Numerator pointer.** `_clever_covariate` always receives `numerator[:, time - 1]`, and `time`
  is in the key, so dropping the pointer cannot fail on a fit either.

Correction: make both unit witnesses inside one `fit_cache()` block. Call
`cumulative_with_unbounded` with two bound pairs and assert different values, and call
`_clever_covariate` with two columns of one numerator at the same `time`, each under its
mutation. Add mutation controls for a2's key (drop `include_current`, which must fail on a design
with a treatment node) and for `clever`'s `time`.

### 11. Minor (guards). "`covariate_history` is computed once per node per draw" is false on the prototype

One survival draw holds two panel objects, both entering through `_fit_mechanism`. At T = 4 that
gave 6 misses for 4 nodes. State the guard per panel object, and name where the second panel comes
from. Add the missing deterministic guards:

- a4: zero calls of `_categorical_value_is_present` on an object column of floats.
- c1: each `influence_curve_scaled` owns its data (`base is None`) or has a base of `n` values.

### 12. Minor (read-only, mode E). Declare the read-only change as a public behaviour change, and word it as "may be"

Read-only shared arrays are the right design: without them, a write through one record silently
changes another. CLAUDE.md permits the API change. Mode E's equality concerns values, so this is
acceptable if it is declared as a deviation, as a4's is, and not left under "E, bitwise".
Three corrections:

- (a) Read-only is not a property of the fields. Arrays built in a loky worker at `n_jobs > 1`
  (`utils/parallel.py`, joblib's default backend) or by a replay outside the cache come back
  writeable and unshared. The `RegimenFit` and `SequentialStep` docs should say that the arrays
  "may be shared between records and read-only; copy before writing".
- (b) Learners now receive read-only designs. `cross_fit_predictions` predicts on the cached
  design directly (`sequential.py:2524`, `:2542`), and `outcome_design` returns the cached history
  (`sequential.py:3331-3333`). A user learner that writes into `X` now raises, which is a refusal
  change. State it, cite that joblib already passes arguments over 1 MB to workers as read-only
  memmaps at `n_jobs > 1`, record that the default library tolerates it (checked above), and add
  a test with a learner that writes into `X`, so that the error is the declared one.
- (c) The plan says "the targeted test files below pass", but no list follows. Name them.

Pickling needs nothing: the read-only flag and the sharing both survive `cloudpickle` (checked).

### 13. Minor (scope). No bitwise cell at `n_jobs > 1`

At `n_jobs > 1` the fold recursions (`sequential.py:5534`, `sdr.py:534`, `:733`, `ipsi.py:580`,
`learned.py:846`) run in worker processes with no cache. Add one untimed bitwise cell at
`n_jobs=2` (LTMLE survival, three folds). State that the identity-count guards and M1/M2 hold at
`n_jobs=1`.

### 14. Minor (evidence). Several cited numbers are not in the raw output, and the duplicate census measures content, not construction

`profile-main-70ccd44.log` lacks:

- the S8 duplicate census (345 MiB);
- the cProfile tables;
- `hazard_t8` (861/321 MiB);
- the prototype's S8 figures (434/542 MiB) and its digest equality.

The scripts import from `/tmp/claude-0/j2/`, and `prof.py` needs the assessment's `probe.py`, which
is not copied. Add the missing raw outputs, and make the scripts run from the evidence directory.
`dup.py` groups by content hash, so coincidentally equal arrays count as "duplicate", for example
the 48.8 MiB of all-ones weights in IPSI, which a1 does not touch. Word the claim as "content-equal",
and derive expected gains only from the arrays a1 and a3 name.

### 15. Minor (K1). "Median of 3" has no lower bound

J2a-K1 asks for a "lower bound at least 1.5" from a median of three runs. Make it a paired cell
under plan 2.2 counts, or a descriptive kernel cell, with a4's acceptance resting on T1's
attribution (finding 2).

### 16. Minor (ordering). J2a moves the hazard path's peak, and `PEAKS` is a record, not a run

J2a's cache holds designs and cumulative products through hazard draws too. "J2a and J2c are
independent and can merge in either order" is true for code but not for the calibration. The
prototype adds about 1 MB on fixtures 5 and 7, which is small, but nothing in the fast suite would
notice more. J2a re-measures the eight fixtures in both modes on its candidate and shows each stays
at least 5 per cent under the prediction. Alternatively, c2 calibrates on a base that includes J2a.

### 17. Minor (witness). `digest.py` covers less than "every array, scalar and string reachable from the result"

It walks dataclass fields and the `__dict__` of `cleverly` objects only. For `__slots__` classes
and for non-`cleverly` objects (pandas frames, fitted scikit-learn models) it records only the type
name, and it stops silently at depth 18. Hash pandas objects by content, walk `__slots__`, fail on
truncation, and include the fit's recorded warnings.

### 18. Minor (d1). Deferral is acceptable; the d1 revision must contain these items

Deferral is sound. d1 calibrates on J2a's retained memory, and K7b set the precedent. The
revision, reviewed before implementation, must give:

- the prediction with every term:
  - per-horizon step arrays `n·T·R·H·J`;
  - shared per-plan arrays;
  - cached designs `8n·Σ_panels Σ_t (…)` from finding 2, not `c·n·Σp_t`;
  - SDR and IPSI fold mechanisms (folds × `n·T·R`);
  - influence curves `n·R·H·J`;
  - **repeats**: the result keeps every draw's fits (`estimator.py:5935`), so retention scales
    with `repeats`, which the outline's per-draw formula omits;
  - bootstrap replicates;
- the declared grid, `k`, and the M3 witnesses, including a mutation that drops one term;
- one `max_memory_bytes=` across this guard and H17, with its `None` semantics (finding 5);
- the deterministic multi-node hazard term over `n·T·R·H` (plan 3.10);
- per-worker bytes at `n_jobs > 1`;
- how the part I preview (`estimator.py:6702`) reports the prediction;
- the facade refusal naming the direct call;
- the registered cells per worker at each study's `--jobs`;
- a check that no fixture or registered cell that completes today refuses.

### 19. Nit. Keep `_fit_draw`'s signature

The prototype renames the body to `_fit_draw_shared` behind `_fit_draw(*args, **kwargs)`, which
erases the typed signature. Put `with fit_cache():` inside the original method.

### 20. Nit. Make the `clever` key complete, and fix the threading sentence

Add the numerator view's `shape` to the key beside its pointer and strides. On Python 3.14's
free-threaded build, threads inherit a copy of the context (`sys.flags.thread_inherit_context`), so
"a worker thread that does not inherit the context" depends on the Python version. State that a
shared cache is safe (a compute-then-store race only computes twice), or reset the variable in
workers.

### 21. Nit (a3). Name the solvers that reach the reuse

a3 is exact whenever it fires: the same expression on the same objects. But only the default
`_fluctuate_node` path files `observed` and the regimen arm as one object. Name the node solvers
that reach the reuse: `solve_fluctuation`'s Newton loops (`iterative.py:697`, `:850`, `:1194`), the
linear `moved`, and `map_arms` in `_fluctuate_node_bounded`. Run the "always reuse" mutation on one
of the ruled or bounded paths as well as point TMLE.

### 22. Nit. The c2 harness sentinel

For J2c, the sentinel "source hash of `hazard._target`" stays the same for a c2-only change if c2
lands in a separate commit. Use a constant that c2 changes (`PATH_SLOT_BYTES`), or hash both.

## Studies

"Bitwise, so no study regenerates" (plan 2.4) holds for a1 to a4 and c1, once the bitwise
witnesses pass on the listed configurations, findings 13 and 17 are applied, and finding 3's fix is
in. The read-only change cannot move a study's numbers. It can only make study code raise, so grep
`tests/studies/` and `tests/canonical/` for in-place writes into longitudinal result arrays and
record the result. c2 needs the corrected listing of finding 8.
