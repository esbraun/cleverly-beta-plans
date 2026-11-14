# X106 part B comparison plan: targeting-curve half samples in bounded batches

Rev 1, 2026-11-14 (cloud thread "Batch targeting curves to cut memory"). Follows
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
   mutation routes `fixed_shares` or `fixed_weights` (today recomputed inside the score loop;
   the values are unchanged, only hoisted).
2. For each block of `b` draws: draw `rng.random((b, U))`, take `np.argsort(keys, axis=1)`
   exactly as today, keep the first `floor(U/2)` columns, build that block's unit mask, release
   keys and indices, then run every score's existing reduction on the block (shipped rule via
   `_shipped_draws`, mutation routes via `block_weights`) and release the block.
3. `paired=False`: each later score keeps its own generator,
   `default_rng([0 if random_state is None else random_state, index])` as at `:495`, created once
   and carried across blocks, so its draws are the same stream as one `(D, U)` call.
4. Caller-supplied `masks=` are used as given, sliced into the same blocks, never regenerated.

Why this is bitwise: `Generator.random` filled in successive row blocks reproduces one `(D, U)`
call (checked on NumPy 2.5.4 for block sizes 1, 7, 13, 29; the CI witness keeps checking it on
whatever NumPy CI resolves); a row-wise argsort depends only on its row; every reduction
(`np.add.reduceat`, `np.cumsum`, `np.sum` along the last axis) is per draw row, which the existing
reduction chunking already relies on. `argpartition` and `Generator.permutation` or `choice` are
rejected: the first changes which unit wins a key tie, the others change RNG consumption.

**Block size.** `b = chunk` when the caller passes `chunk=` (its meaning stays "draws per
vectorised block", now covering mask generation too); otherwise
`b = max(1, min(D, BLOCK_BYTES // per_draw))` with `BLOCK_BYTES = 64 MiB` of per-block working
memory and `per_draw` from the byte model of B2. The old rule (four million cells of the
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
  point-in-time and the prediction may exceed the true peak by up to the declared factor. No
  roadmap id, no `RefusalReason` code. **This settles the refusal-code question of X106 2.1**:
  a resource guard is a permanent property of the method, not a capability gap, so it joins the
  existing resource refusal's class rather than adding a code;
- validation: `max_memory_bytes` must be `None` or a positive `int` (not `bool`); otherwise
  `DataError`, as the module's other argument checks.

The targeting-curve byte model, in `targeting_curves.py`:

```text
fixed      = 8 * (n + 3 * n * S_layouts + D * keys * S)   # inverse, layouts the kernel builds, outputs
per_draw   = 8 * (2 * U + U_unpaired + c_n * n + c_K * K) # keys+indices (mask after), unpaired masks,
                                                           # (b, n) row temporaries, (b, K) block temporaries
predicted  = fixed + b * per_draw
```

`K` is the largest tie-block count over the scores (computed from the layouts before any draw),
`U_unpaired = U` when `paired=False` with two scores, else 0, `keys` the number of reported
quantities. `c_n` and `c_K` are calibrated per route (shipped rule; general `block_weights`
route, whose per-cut shares add about `3 * |grid ∪ edges|` block-sized arrays) by `tracemalloc`
on the implementation, written down as constants with the calibration fixture, and kept
conservative: declared factor **k = 2** (predicted at least the measured peak and at most twice
it, on the witness fixtures). Arrays the caller already holds (the evaluation, caller masks) are
not counted, because `available_memory()` already excludes them.

Where it runs: in `half_sample_draws`, before the first draw. The guard's budget also caps the
block: if `fixed + per_draw > budget` it refuses; otherwise
`b = min(b, (budget - fixed) // per_draw)`. It never lowers `n_half_samples`, never refuses or
re-blocks caller-supplied `masks=` beyond slicing them, and never changes a result (blocks are
bitwise-neutral). `targeting_fit` runs the same check right after the layouts, before the
pooled fluctuation (`_target`), so a refusal comes before that work.

### Dimensions and what remains expensive

| quantity | baseline | candidate |
| --- | --- | --- |
| mask memory | `24 * D * U` bytes | `<= 64 MiB` working block (or the budget), plus `O(n)` |
| reduction temporaries | about 4M cells per chunk times about 20 arrays | inside the same block |
| work | `O(D * U log U)` argsort, `O(D * (n + K))` reductions | unchanged |
| outputs | `D * keys * S` floats | unchanged |

Still expensive and outside B: the ATE fit itself; the pooled fluctuation's `(n, keys)` clever
covariate (`_row_columns`, about 240 MB at `n = 1m` for the default grid); the `O(D * U log U)`
argsort work, which grows the 1m wall time linearly in `D`. B makes 1m feasible in memory; it
does not make it fast.

## 3. Library alternatives

NumPy only, already a dependency. Rejected: `argpartition` (ties, above), `permutation`/`choice`
(RNG consumption), a boolean mask (bitwise-identical after the float multiply, but a dtype change
of a value that `masks=` callers supply as floats; adopted only for the internally generated
mask if the implementation review agrees it is exactly neutral, with the oracle test proving it).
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
| U100 | `paired=False` through `control_values(curve, paired=False)` | unpaired streams | 100k | both, once | equality |
| K100 | clusters of 10 (`U = 10k`, `n = 100k`) | `U` apart from `n` | 100k | both, once | equality, memory |
| T100 | score rounded to 20 values | ties, small `K` | 100k | both, once | equality |
| S100 | `fit.effect_curve().diagnostics.targeting_curve()` | split route, `U = n/2` | 100k | both, once | equality, memory |
| M10 | `control_values` with each of `cut="fixed"`, `ranks="fixed"`, `tie_rule="at_or_above"`, `scores="one_step"` | mutation routes | 10k | both, once | equality |

Every cell records completed, refused, timed out, memory-guarded, source-bound only or not
attempted, with stage records kept on failure.

### 4.4 Measurement

Fresh subprocess per run, alternating ABAB from a coin-free fixed order (pair i: baseline first
when i is even). Flushed stage markers: `imports`, `fixture`, `curve` (the whole public call,
including the ATE fit), and for the cells that read it `control`. Per stage: wall seconds,
incremental RSS (stage end minus stage start, labelled incremental) and the sampled peak; per
process: whole-process high-water RSS (`ru_maxrss` and `psutil` polling of the process tree at
50 ms). A separate kernel run per arm (`half_sample_draws` on a synthetic evaluation of the same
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
| capacity | P300 and P1m complete | whole-process peak below 8 GiB at P300 and 12 GiB at P1m; `curve` stage within 20 and 60 minutes |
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

1. **Oracle.** A test-only copy of the baseline algorithm (`_masks` plus the old loop, verbatim
   from `ace81996`) compared with `assert_array_equal` on every reported key: `U = n` of 1k, 10k
   (`D = 200`) and 100k (`D = 8`), seeds 0, 1, 2; clusters (uneven sizes); two scores paired and
   `paired=False`; observation weights; each mutation keyword; `random_state=None` is excluded
   (unseeded) but its unpaired stream seed rule is checked through the stream construction.
2. **Block boundaries.** `chunk=1`, `7`, `D` and the default all equal the oracle; `D` not a
   multiple of 7.
3. **Key ties.** A patched key draw (a module-level `_keys(rng, shape)` helper monkeypatched to
   round keys to two decimals) makes many random-key ties; candidate equals the oracle under the
   same patch, so the tie winner is unchanged.
4. **Half-sample law.** Exactly `floor(U/2)` units per draw for odd and even `U`; whole clusters;
   paired-mask identity (two identical scores give identical draws when paired, different when
   `paired=False`); caller `masks=` (the 70-draw exhaustive test keeps passing) are not
   regenerated: a mutation control asserts that a supplied all-ones-first-half mask gives the
   deterministic result.
5. **Guard (X106 2.1, M3).** On untied, tied, clustered, two-score and mutation-route fixtures
   at small n: predicted bytes >= `tracemalloc` peak of the kernel and <= 2x it; a budget one
   byte below the one-draw prediction refuses with `MethodConfigurationError` naming
   `max_memory_bytes`, one byte above completes and gives the oracle's draws; a mutation control
   drops the largest per-draw term from the model (monkeypatched coefficient) and must fail
   "predicted >= measured"; argument validation (`True`, 0, -1, 1.5 raise `DataError`).
6. **Forwarding.** A spy on `half_sample_draws` confirms `max_memory_bytes=` reaches it from
   both facades, `targeting_fit` and `control_values`; the facades' `**overrides` are not given it.
7. **CI memory guard.** `tracemalloc` peak of `half_sample_draws` at `U = n = 5,000`,
   `D = 2,000`, one untied score, below **100 MB** (baseline 405 MB measured at `ace81996`,
   240 MB of masks by formula); the baseline is not run in CI.

No wall-clock test enters CI.

## 6. Studies

- B1 is bitwise (witnesses 1 to 3), so by X106 2.4 no registered study moves and none is
  regenerated. The validation-grid row on this path is the reporting-policy
  `targeting-curves` study (`tests/studies/targeting_curves.py`; it calls `targeting_fit`,
  `half_sample_draws` and `control_values`). Its module hash changes only because of the
  refactor; Python module hashes need nothing (CLAUDE.md).
- B2 regenerates nothing: the study's largest cell is `n = 2,000` (`PRIMARY_N`), whose one-draw
  prediction is under 1 MB and whose default block is 64 MiB plus `O(n)`, far below a worker's
  share at any declared `--jobs` on either machine (16 GiB / 4 workers, 34 GB / 16 workers).
  The acceptance packet lists the computed prediction per group.
- No other study calls these functions (`grep` of `tests/studies` and `tests/canonical`,
  recorded in the packet).

## 7. Option table (X106 M11)

| option | where it applies | elsewhere | pinned by | docs |
| --- | --- | --- | --- | --- |
| `max_memory_bytes=` | `half_sample_draws`, `control_values`, `targeting_fit`, `IdentifiedEffect.targeting_curve`, `EffectCurveResult.diagnostics.targeting_curve` | no other call gains it; it bounds the half-sample stage only, not the ATE fit | witness 6; the sweep or capability tests if they enumerate these signatures (checked in implementation) | technical reference `conditional-effects.md` "Targeting curves" (a short memory paragraph), docstrings |

The facades take it as an explicit keyword before `**overrides`. If a later part gives `TMLE`
its own `max_memory_bytes`, that part decides whether the facades also forward it to the ATE fit.

## 8. Owner, review and rollback

Owner: this thread (X106 part B), which implements, writes the acceptance packet
(`rows/X106/B/acceptance.md`) and runs the comparisons. Design review: Opus medium,
`rows/X106/B/design-review.md`. Implementation review: Opus medium on the branch. Rollback: the
change is confined to `targeting_curves.py`, the facades' keyword and `utils/memory.py`'s helper;
reverting the PR restores the baseline exactly. No fallback option is added, because B1 is
bitwise. After merge, P100 runs once on main to confirm the effect (procedure, "After merge").
