# X106 part B comparison plan: targeting-curve half samples in bounded batches

Rev 3, 2026-11-14 (cloud thread "Batch targeting curves to cut memory"). Rev 3 records what the
implementation and its review changed, before the acceptance runs were read (section 9). Rev 2 adopts every
finding of the [design review](design-review.md) (B1 REVISE, B2 REVISE; findings 1 to 16, cited
as DR*n* where each change lands). Follows
[`rows/X106/plan.md`](../plan.md) rev 3 (plans #649) section 2 and part B (3.2), and the
[review procedure](../../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
(plans #646), whose field list this plan fills in order. Terms (E, G, READY/REVISE/BLOCKED,
acceptance packet) are used as the X106 plan defines them.

## 1. Entry points, configurations, baseline and bottleneck

**Baseline revision.** cleverly-tmle `main` at the commit the part branch starts from. Today that
is `ace81996` (main is frozen for release PR #673); if #673 or another PR merges before the
acceptance runs, the branch is rebased and the baseline becomes the new merge base, recorded in
the evidence directory. Locators below are at `ace81996`.

**Public entry points** (all reach one kernel, `half_sample_draws`):

| entry point | where | route |
| --- | --- | --- |
| `IdentifiedEffect.targeting_curve(column, ...)` | `study.py:5675-5830` | external score, every study row evaluated (`U = n` iid, or clusters) |
| `EffectCurveResult.diagnostics.targeting_curve(...)` | `_curve_assessment.py:680-842` | split route, evaluation on the held-out part (`U ~ (1 - split) * n`) |
| `targeting_fit(...)` | `targeting_curves.py:1036-1209` | both facades call it after the ATE fit |
| `control_values(curve, ...)` | `targeting_curves.py:1584-1637` | the study's and unit tests' mutation controls |
| `half_sample_draws(evaluation, ...)` | `targeting_curves.py:429-534` | the kernel |
| `assess(...)` operation `targeting_curve` | `assessment.py:833` (capability), `:2637-2687` (argument binding to the diagnostics method's signature) | reaches the split facade with any keyword of its signature (DR9) |

Supported configurations: every configuration these accept today (one or two scores, iid or
clustered units, observation weights, the shipped rule and the four mutation keywords, `paired`,
caller-supplied `masks=`, `chunk=`). Nothing is excluded; the change is inside the kernel.

**Diagnosed bottleneck.** `_masks` (`targeting_curves.py:417-426`) builds the whole
`(D, U)` key matrix (`rng.random`, float64), its row-wise `argsort` (int64) and a float64
`(D, U)` mask before any reduction runs; `half_sample_draws` calls it once at `:485-486` and, for
`paired=False`, once more per later score at `:494-496`. The reductions are already chunked
(`:510-513`, about four million cells per chunk), but the masks are not. At least `24*D*U` bytes
coexist: 48 GB at `U = 1m`, `D = 2,000` (the default `n_half_samples`), 4.8 GB at `U = 100k`.

Evidence of the cost:

- source bound above, from the assessment (`scaling-assessment-2026-11-14.md`, "Allocations that
  block routine million-row use");
- assessment record `refuters/targeting_masks-10000.jsonl`: the mask primitive at `U = 10k`,
  `D = 2,000` holds 480 MB of simultaneous arrays, process RSS peak 648 MiB;
- this plan's probe at `ace81996` (synthetic evaluation, one untied score, `tracemalloc`):
  `half_sample_draws` peaks at **405 MB** at `U = n = 5,000`, `D = 2,000` (1.34 s) and 485 MB at
  10,000 (2.66 s). The 240 MB of masks plus about 165 MB of chunk temporaries.

## 2. Proposed change, dimensions and what stays expensive

### B1 (mode E, bitwise): draw masks in blocks

Restructure `half_sample_draws` so the block loop is outermost:

1. Per score, once, before any draw: the layout (rank order, tie starts), `full_m`, and for the
   mutation routes `fixed_shares` or `fixed_weights` (today computed once per score inside the
   score loop; the values are unchanged, only hoisted, so every score's arrays are now held at
   once and the byte model counts them, DR4a). Each output is preallocated as `np.empty(D)` and
   filled by block slices, which removes the per-block pieces and the final `np.concatenate`
   copy and is bitwise the same (DR4c).
2. For each block of `b` draws: draw `rng.random((b, U))`, take `np.argsort(keys, axis=1)`
   exactly as today, keep the first `floor(U/2)` columns, build that block's unit mask, release
   keys and indices, then run every score's existing reduction on the block (shipped rule via
   `_shipped_draws`, mutation routes via `block_weights`) and release the block. Keys come from
   a module-level `_keys(rng, shape)` helper (`rng.random(shape)`), which witness 3 patches. The
   generated mask is boolean: the bool to float conversion in `row_mask[:, order] * mass[order]`
   gives exactly 0.0 or 1.0 times the mass, so the product is bitwise the same, and the mask
   costs `U` bytes per draw instead of `8U` (DR16). `_masks(units, n_draws, rng)` stays, with the
   same signature and float output, as a wrapper over the block primitive, because two tests
   build caller masks with it (DR12).
3. `paired=False`: each later score keeps its own generator,
   `default_rng([0 if random_state is None else random_state, index])` as at `:495`, created once
   and carried across blocks, so its draws are the same stream as one `(D, U)` call.
4. Caller-supplied `masks=` are used as given, sliced into the same blocks, never regenerated;
   `D` is `masks.shape[0]` on that route. A caller mask of another dtype is converted to float
   one block slice at a time instead of copied whole (DR16).

Why this is bitwise: `Generator.random` filled in successive row blocks reproduces one `(D, U)`
call (checked on NumPy 2.5.4 for block sizes 1, 7, 13, 29 here and 1, 7, 13, 50 in the design
review; the CI witnesses keep checking it on every NumPy CI resolves); a row-wise argsort depends
only on its row (the review found blocked argsort, including `b = 1`, equal to the full call
under heavy key ties); every reduction (`np.add.reduceat`, `np.cumsum`, `np.sum` along the last
axis) is per draw row, which the existing reduction chunking already relies on (the review ran
the current kernel at `chunk` 1, 7, `None` and `D` over every route, ties, clusters, weights and
two scores: 0 differing arrays). `argpartition` is rejected because NumPy guarantees neither its
tie order nor the default argsort's, so there is no guarantee the half-sample sets would match
(the review observed 0 changed rows on one AVX-512 machine, which is no guarantee, DR3);
`argsort(kind="stable")`, `Generator.permutation` and `choice` are rejected because they change
the tie order or the RNG consumption.

**Block size.** `b = chunk` when the caller passes `chunk=` (its meaning stays "draws per
vectorised block", now covering mask generation too, and the docstring says the budget caps it,
DR10); otherwise `b = max(1, min(D, BLOCK_BYTES // per_draw))` with `BLOCK_BYTES = 64 MiB` and
`per_draw` from the byte model of B2. At large `U` one draw exceeds `BLOCK_BYTES` (about 128 MB on
the shipped route and 600 MB on the general route at `U = n = 1m`), so the working block is
`max(BLOCK_BYTES, per_draw)`, not at most 64 MiB (DR10). The old rule (four million cells of the
`(b, n)` reductions) is replaced because at `U = 5k` it alone gives 800-draw blocks and about
165 MB of temporaries, which would leave the CI guard below without a margin. Results do not
depend on `b` (witness 3.1).

### B2 (mode G): memory preflight with `max_memory_bytes=`

A shared helper `cleverly.utils.memory.check_memory_budget(predicted, *, max_memory_bytes, what,
override)` holds the X106 2.1 guard rules, so parts C1, D3 and J reuse it:

- budget: `max_memory_bytes` when given (overriding the default in both directions), else
  `available_memory()`; no check when that returns `None`;
- refusal: `MethodConfigurationError` (as the binned-density preflight,
  `learners/density.py:177-216`), naming the predicted bytes, the budget, and
  `max_memory_bytes=` as the override, with the X106 2.1 note that the reading is
  point-in-time and the prediction may exceed the true peak by up to the declared factor. It
  carries `RefusalReason.INVALID_DECLARATION`, the class default ("cannot run on the declared
  sample or design"), as the density refusal does, with no roadmap id and no new code (DR5).
  **This settles the refusal-code question of X106 2.1**: a resource guard is a permanent
  property of the method, not a capability gap, so it joins the existing resource refusal's
  class and code; the guard tests assert `error.reason`;
- validation: `max_memory_bytes` must be `None` or a positive integer, accepted through
  `operator.index` (so NumPy integers pass) and rejecting `bool`; otherwise `DataError`, as the
  module's other argument checks (DR6);
- meaning: the budget counts the bytes the guarded stage adds above arrays already held. It
  does not cap the process and does not cover the ATE fit or the pooled fluctuation; the
  docstrings and the technical reference say so (DR13).

The targeting-curve byte model, in `targeting_curves.py`:

```text
fixed     = setup + held + outputs
  setup   = c_u * n                          # np.unique(units, return_inverse) and _layout temporaries,
                                             # inverse, hoisted mass[order] and gamma[order] (DR4b)
  held    = S * c_lay * n                    # each score's layout and full_m
          + S * h_route(Q, E) * K            # hoisted fixed_weights (ranks="fixed": about 4 + 3Q + E
                                             # arrays) or fixed_shares (cut="fixed": Q arrays); 0 shipped (DR4a)
  outputs = 8 * D * keys * S                 # preallocated, exact (DR4c)
per_draw  = 16 * U                           # keys and argsort indices, then the boolean mask
          + U_unpaired                       # a later score's boolean unpaired mask
          + c_n(route) * n + c_K(route, Q, E) * K   # (b, n) row and (b, K) block temporaries
predicted = fixed + b * per_draw
```

`Q = |grid ∪ edges|`, `E` the group edges, `K` the largest tie-block count over the scores
(computed from the layouts before any draw), `U_unpaired = U` when `paired=False` with two
scores, `keys` the number of reported quantities. **Three routes** (DR4): shipped rule,
`ranks="fixed"`, and the general `block_weights` route (`cut="fixed"`, `tie_rule="at_or_above"`;
`scores="one_step"` takes the shipped route), whose block coefficient is about 76 at the default
grid by the review's probe and is modelled as an affine function of `Q` and `E`, calibrated at
the default grid and at a 40-point grid. All coefficients are calibrated by `tracemalloc` on the
implementation under NumPy 2.4.6 (what CI resolves on Python 3.11) and 2.5.4, taking the larger,
and written down as constants with the calibration fixture (DR11). Declared factor **k = 2**:
predicted at least the `tracemalloc` peak and at most twice it on the witness fixtures. k bounds
the `tracemalloc` peak only; sort-internal buffers and allocator overhead are not seen by it
(DR11). Arrays the caller already holds (the evaluation, caller masks) are not counted, because
`available_memory()` already excludes them.

Where it runs (DR6):

- **Facade entry**, before any fit: both facades (and so `assess()`) validate
  `max_memory_bytes` and run the preflight. The external route knows `n`, `U` (rows or
  `data.cluster`) and the score columns, so it builds the real layouts and `K`. The split route
  computes its unit split first (cheap, before the refit) and uses `n_eval` and `U_eval` with the
  bound `K <= n_eval`. Both facades use the shipped route.
- **Kernel**, in `half_sample_draws` before the first draw, for direct callers and
  `control_values`: if `fixed + per_draw > budget` it refuses; otherwise
  `b = min(b, (budget - fixed) // per_draw)`. On the caller-`masks=` route it never refuses and
  takes `b = max(1, ...)` (DR10).
- No check in `targeting_fit` before `_target`: it would predict a later stage from a second
  point-in-time reading (DR6). `targeting_fit` forwards the argument to the kernel.

The guard never lowers `n_half_samples` and never changes a result (blocks are bitwise-neutral).

### Dimensions and what remains expensive

| quantity | baseline | candidate |
| --- | --- | --- |
| mask memory | `24 * D * U` bytes | `max(64 MiB, per_draw)` working block (or the budget), plus `fixed` |
| reduction temporaries | about 4M cells per chunk times about 20 arrays | inside the same block |
| work | `O(D * U log U)` argsort, `O(D * (n + K))` reductions | unchanged |
| outputs | `D * keys * S` floats | unchanged |

Still expensive and outside B: the ATE fit itself; the pooled fluctuation's `(n, keys)` clever
covariate (`_row_columns`, about 240 MB at `n = 1m` for the default grid); the `O(D * U log U)`
argsort work, which grows the 1m wall time linearly in `D`. B makes 1m feasible in memory; it
does not make it fast.

## 3. Library alternatives

NumPy only, already a dependency. Rejected: `argpartition` (no tie-order guarantee, above),
`argsort(kind="stable")`, `permutation`/`choice` (tie order or RNG consumption). Adopted: a
boolean internal mask (exact, above); caller masks keep their dtype and are converted per block.
No native code: the cost was representation, not a slow kernel.

## 4. Fixtures, measurements and limits (fixed before any run)

### 4.1 Machine and isolation

Cloud machine class of the assessment (4-core quota, 15 to 16 GiB, `OMP_NUM_THREADS` and the
other thread variables at 1, NumPy 2.5.4 from `uv sync --locked --extra all`). Baseline and
candidate in separate worktrees; each arm's subprocess sets `PYTHONPATH=<arm worktree>/src`,
records `cleverly.__file__` and the worktree's `git rev-parse HEAD`, and the harness refuses a run
whose import path is outside the arm's worktree. Sentinel: the candidate exposes
`targeting_curves.BLOCK_BYTES`, the baseline does not; each run records `hasattr` and the harness
refuses a mismatch.

### 4.2 Fixture (`fixture.py` in the evidence directory)

`PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))`,
`W ~ U(-1, 1)^3`, `A ~ Bernoulli(expit(0.4 W1))`, `Y = W2 + A (1 + W1) + N(0, 1)`, score
`S = W1 + N(0, 0.25)` declared external from `("W1",)`, second score `T = W1 + W2 + N(0, 0.25)`.
`LinearRegression` / `LogisticRegression`, `outcome_by_arm=True`, `q_bounds=(-8, 9)`, default
folds, default grid, `groups=5`, `n_half_samples=2000`, `random_state=0`, fixture seed 20261114.
Same data, learners, folds and seeds in both arms.

### 4.3 Configurations

| id | entry | dimension stressed | n | arms | role |
| --- | --- | --- | --- | --- | --- |
| P10 | `IdentifiedEffect.targeting_curve("S")` | small-data control | 10k | both, paired | nonregression |
| P100 | same | primary | 100k | both, paired | memory gain, wall bound |
| P300 | same | capacity | 300k | candidate (baseline unsafe: 14.4 GB of masks by source bound) | new capacity |
| P1m | same | capacity | 1m | candidate (baseline: 48 GB by source bound) | new capacity |
| C100 | `compare="T"` | two scores, paired masks | 100k | both, once | equality, memory |
| U100 | `control_values(curve, paired=False, random_state=0)` on the C100 two-score curve (`compare="T"`) | unpaired streams | 100k | both, once | equality |
| K100 | clusters of 10 (`U = 10k`, `n = 100k`) | `U` apart from `n` | 100k | both, once | equality, memory |
| T100 | score rounded to 20 values | ties, small `K` | 100k | both, once | equality |
| S100 | `fit.effect_curve().diagnostics.targeting_curve()` | split route, `U = n/2` | 100k | both, once | equality, memory |
| M10 | `control_values(..., random_state=0)` with each of `cut="fixed"`, `ranks="fixed"`, `tie_rule="at_or_above"`, `scores="one_step"`, on a two-score curve | mutation routes | 10k | both, once | equality |

Every cell records completed, refused, timed out, memory-guarded, source-bound only or not
attempted, with stage records kept on failure (DR1: every `control_values` call passes
`random_state=0`, since its default `None` leaves the first score unseeded).

### 4.4 Measurement

Fresh subprocess per run, in pairs whose first arm alternates (pair i: baseline first when i is
even), a fixed order declared here (DR14). Flushed stage markers: `imports`, `fixture`, `curve`
(the whole public call, including the ATE fit), and for the cells that read it `control`. Per
stage: wall seconds; **stage peak RSS above start**, the gated stage memory metric, read as
`VmHWM` at the stage end after writing `5` to `/proc/self/clear_refs` at the stage start (which
resets `VmHWM`; checked working on this machine class), minus the start RSS, labelled
incremental-peak; and, reported beside it and not gated, end minus start RSS (DR7). Per process:
whole-process high-water RSS (`ru_maxrss`, and `psutil` polling of the process tree at 50 ms).
No cache is involved, so cold and warm runs do not apply (DR14). Per-run limits: wall timeout 10
minutes at 10k, 30 minutes at 100k, 30 and 90 minutes at P300 and P1m; a run whose polled RSS
passes 14 GiB is killed and recorded memory-guarded. Retry policy: none; a failed or killed run
is recorded with its partial stage records and counts as a failure of its cell, and only an
infrastructure stop (container restart) is rerun, recorded as such. The environment record holds
CPU model and quota, `MemAvailable`, the cgroup memory limit, Python, NumPy, SciPy,
scikit-learn and pandas versions, thread variables, and both arms' HEADs (DR14). A separate kernel run per arm (`half_sample_draws` on a synthetic evaluation of the same
`U`, `n`, no fit) at 10k and 100k attributes the change; it is reported, not gated. Profiles, if
any, are separate runs.

Equality: each run writes `curve.to_frame()` (and `control_values` output where run) as CSV with
`float.hex` values; the comparison requires byte-identical files between arms, including NaNs.

### 4.5 Acceptance limits

The pilot and count rule of X106 2.2 apply: 5 alternating pilot pairs at 100k and at 10k, which
do not count; acceptance count n is the smallest n >= 7 with
`t(0.975, n-1) * s_80 / sqrt(n) <= |log(pilot ratio) - log(limit)| / 2`; REVISE if n > 30 or if
the pilot ratio is already on the wrong side of the limit.

| claim | metric | limit |
| --- | --- | --- |
| primary (memory) | P100 whole-process peak RSS, paired log ratio baseline over candidate | lower 95% bound >= log(2), a peak at most half the baseline's |
| wall bound | P100 `curve` stage wall, paired ratio candidate over baseline | upper 95% bound <= 1.15 |
| small-data wall | P10 `curve` stage wall | upper 95% bound <= 1.10, with a 0.05 s absolute floor |
| small-data memory | P10 `curve` incremental RSS | upper 95% bound <= 1.05, with a 20 MiB floor |
| capacity | P300 and P1m complete | the run fits the 16 GiB machine: whole-process peak at most the candidate's own ATE-fit-only peak (a P300 and P1m `curve` run with `n_half_samples=2` and the same fixture, which the half-sample stage cannot exceed by design) plus 1 GiB; `curve` stage within 30 and 90 minutes (DR14) |
| semantics | every equality cell | byte-identical outputs |

A violated limit is REVISE for that claim, whatever the others show. Budget stops are censored
and reported as such.

### 4.6 Run budget and where it runs

Rough cost: about 1 to 2 minutes per 100k run, 15 to 25 runs at 100k, seconds at 10k, one 1m
run of up to an hour. If the measured pilot puts the whole set above 90 minutes, the remaining
runs go to a run-only runner thread with a mechanical brief (study-runner rules); otherwise they
run in this thread with foreground polling. Evidence:
`rows/X106/B/evidence/<date>/` (harness, fixture, commands, environment, raw JSONL stage records,
CSVs, failures, hashes).

## 5. Witnesses (fast suite, `tests/unit/test_targeting_curves.py`)

1. **Oracle.** A test-only copy of the baseline algorithm (`_masks` plus the old loop from
   `ace81996`, verbatim except that its key line calls the same `_keys` helper, so witness 3's
   patch reaches both) compared with `assert_array_equal` on every reported key: `U = n` of 1k,
   10k (`D = 200`) and 100k (`D = 8`), seeds 0, 1, 2; clusters (uneven sizes); two scores paired
   and `paired=False`; observation weights; each mutation keyword; caller masks. Under
   `random_state=None` the second score's unpaired stream is still seeded `[0, index]`, so its
   draws are compared bitwise directly (DR15).
2. **Block boundaries (DR2).** `chunk=1` and `chunk=7` (with `D` not a multiple of 7), `chunk=D`
   and the default, each over the whole witness 1 matrix (two scores paired and unpaired,
   clusters, weights, each mutation keyword, caller masks), all equal the oracle. At witness
   sizes the default block is at least `D`, so only `chunk=` exercises the multi-block path.
   Mutation control: a patched kernel that re-creates the primary generator per block, and one
   that re-creates the unpaired stream per block, must each fail this witness.
3. **Key ties (DR3).** `_keys` monkeypatched to round keys to two decimals makes many random-key
   ties; candidate equals the oracle under the same patch at the default block and at `chunk=1`.
   Mutation control: `argsort(kind="stable")` in the candidate's key ranking must fail it (the
   review saw it change up to 171 of 200 rows).
4. **Half-sample law.** Exactly `floor(U/2)` units per draw for odd and even `U`; whole clusters;
   paired-mask identity (two identical scores give identical draws when paired, different when
   `paired=False`); caller `masks=` are used as given (the 70-draw exhaustive test keeps
   passing, and a non-float caller mask gives the same draws as its float copy).
5. **Guard (X106 2.1, M3; DR4, DR5).** Predicted bytes >= the kernel's `tracemalloc` peak and
   <= 2x it, at the default block and at a budget-capped `b = 1`, on: untied, tied, clustered,
   two-score paired and unpaired, two-score `ranks="fixed"`, `cut="fixed"` at the default grid
   and at a 40-point grid. A budget one byte below the one-draw prediction refuses with
   `MethodConfigurationError` naming `max_memory_bytes`, with
   `error.reason == RefusalReason.INVALID_DECLARATION`; one byte above completes, at `b = 1`,
   and gives the oracle's draws. Two mutation controls must each fail "predicted >= measured":
   one drops the largest per-draw term, one drops the largest fixed term. Argument validation:
   `True`, 0, -1 and 1.5 raise `DataError`; `np.int64(10**9)` is accepted.
6. **Forwarding and entry checks (DR6, DR9).** A spy on `half_sample_draws` confirms
   `max_memory_bytes=` reaches it from both facades, `targeting_fit`, `control_values` and
   `assess(arguments={"targeting_curve": {"max_memory_bytes": ...}})`; the study facade's
   `**overrides` are not given it (the split facade has none). A facade given an invalid value or
   a budget below its one-draw prediction raises before any fit (a spy on the estimator's `fit`
   records zero calls).
7. **CI memory guard.** `tracemalloc` peak of `half_sample_draws` at `U = n = 5,000`,
   `D = 2,000`, one untied score, below **100 MB** (baseline 405 MB measured at `ace81996`,
   240 MB of masks by formula; the review predicts about 68 MB for the candidate); the baseline
   is not run in CI. Witnesses 5 and 7 run on every Python of the CI matrix (DR11).

No wall-clock test enters CI.

## 6. Studies

- B1 is bitwise (witnesses 1 to 3), so by X106 2.4 no registered study moves and none is
  regenerated. The validation-grid row on this path is the reporting-policy
  `targeting-curves` study (`tests/studies/targeting_curves.py`; it calls `targeting_fit`,
  `half_sample_draws` and `control_values`). Its module hash changes only because of the
  refactor; Python module hashes need nothing (CLAUDE.md).
- B2 regenerates nothing. The study's largest call is `k_untargeted_ratio`
  (`tests/studies/targeting_curves.py:1286-1316`): the facade and `control_values` at
  `K_RATIO_N = 20,000` with 1,000 draws (DR8), whose one-draw prediction is a few MB and whose
  default block is 64 MiB plus `fixed`, far below a worker's share at any declared `--jobs` on
  either machine (16 GiB / 4 workers, 34 GB / 16 workers). The fit groups are `n <= 2,000`. The
  acceptance packet lists the computed prediction per call.
- Other callers, all part of the same study's evidence and covered by the same bitwise argument:
  `tests/studies/targeting_curves_oracle.py:152` (kernel) and
  `tests/studies/targeting_curves_pilot.py:281` (split facade) (DR8). The packet records the
  `grep` of `tests/studies` and `tests/canonical`.

## 7. Option table (X106 M11)

| option | where it applies | elsewhere | pinned by | docs |
| --- | --- | --- | --- | --- |
| `max_memory_bytes=` | `half_sample_draws`, `control_values`, `targeting_fit`, `IdentifiedEffect.targeting_curve`, `EffectCurveResult.diagnostics.targeting_curve`, and through it `assess()`'s `targeting_curve` operation | no other call gains it; it bounds the half-sample stage only, not the ATE fit or the pooled fluctuation | witness 6 (`tests/unit/test_targeting_curves.py`, tests named `test_max_memory_bytes_reaches_the_draws_*`); no sweep or capability test enumerates these signatures today (DR9) | technical reference `conditional-effects.md` "Targeting curves" (a short memory paragraph stating what the budget counts), docstrings |

The study facade takes it as an explicit keyword before `**overrides`; the split facade has no
`**overrides`. Through `assess()` the value is recorded in the item's effective arguments like any
other argument: it is result-neutral and the user chose it, so replaying the item reproduces the
same request (DR9). If a later part gives `TMLE` its own `max_memory_bytes`, that part decides
whether the facades also forward it to the ATE fit.

Docs follow the documentation procedure: `python -m tests.prose`, judge every finding, refresh
the ledger with `--update`, record reasons in `tests/prose-report.md`, and `nox -s docs` before
handoff (DR13).

## 8. Owner, review and rollback

Owner: this thread (X106 part B), which implements, writes the acceptance packet
(`rows/X106/B/acceptance.md`) and runs the comparisons. Design review: Opus medium,
`rows/X106/B/design-review.md`. Implementation review: Opus medium on the branch. Rollback: the
change is confined to `targeting_curves.py`, the facades' keyword and `utils/memory.py`'s helper;
reverting the PR restores the baseline exactly. No fallback option is added, because B1 is
bitwise. After merge, P100 runs once on main to confirm the effect (procedure, "After merge").

## 9. Rev 3: changes from implementation and its review

Recorded after implementation and the implementation review, and before any acceptance result
was read (the pilot had set the counts only).

1. **Baseline.** Main moved to `1e6b8c8d` (#679, balance-over-time refusal coding, no file on
   this path), so the branch was rebased and the baseline is `1e6b8c8d`; candidate `755a13e6`.
2. **No `assess()` route (DR9 corrected).** `EffectCurveResult` has no assessment battery:
   `CurveDiagnostics` has the operation methods and `capabilities` only, and
   `fit.assess(arguments={"targeting_curve": ...})` raises `KeyError: unknown assessment
   operation(s)` (implementation review). The capability row is a listing. Section 1's and
   section 7's `assess()` entries are void, and witness 6 covers the two facades,
   `targeting_fit` and `control_values`.
3. **Tests** live in `tests/unit/test_targeting_curve_memory.py` (a new file, so parallel PRs do
   not touch `test_targeting_curves.py`), with every witness of section 5, plus a pin of the key
   stream (`_keys` equals `Generator.random`, review finding 4) and a spy on the facades'
   preflight dimensions (clusters, `compare=`, split rows; review finding 5).
4. **Factors.** k = 2 holds for the shipped and `ranks="fixed"` routes (measured
   predicted/peak 1.02 to 1.98 over a sweep of 960 fixtures on NumPy 2.4.6 and 2.5.4). The general
   route (`cut="fixed"`, `tie_rule="at_or_above"`), which only the mutation controls reach, costs
   less per draw in large blocks than in a block of one, and reaches 1.90 at the default block;
   it gets its own declared factor `GENERAL_DRAW_BYTES_FACTOR = 2.5` rather than a lower
   coefficient that would under-predict a block of one.
5. **Split-route preflight.** The score is unknown before the refit, so the facade bounds the
   tie count by the evaluation rows; its refusal says so and states a factor of 6 (2 x 3), since
   a score with few ties can cost about a third of that bound (review finding 3). The kernel's
   own check, with the real tie count, runs again after the refit.
6. **Order of checks.** The external facade's preflight runs after its capability refusals
   (repeats, settings) and before the ATE fit, so a refused configuration still gets its
   `CapabilityError` first (review finding 2).
7. **Stage memory metric** read as `VmHWM` after `clear_refs`, as rev 2 declared.
