# X167-F1 plan review 3 (rev 3, delta)

Reviewer: Opus (medium), subagent. Code pinned at `4b50873d` (checked with `git log -1`).

Scope: this is a delta re-check of review 2's must-fix items 1, 4 and 5, plus the new "Time class"
section. Items 2 and 3 and the should-fix items wait for the implementation review.

Scratch scripts are in `/tmp/x167rev3/`: `stats.py`, `cache.py` and `cache_negzero.py`. They ran
in the cleverly-tmle `.venv` (numpy 2.5.5, torch 2.15.0+cpu). Plan line numbers refer to
`plan.md` rev 3.

## Verdict

**Ready after listed fixes.**

- Must-fix 1 (statistics) and must-fix 5 (float32 cache) are closed. Both now match the pin bit
  for bit, checked numerically below.
- Must-fix 4 (guard) is mostly closed. The functional form, the C/F marks, the grid, the held-out
  cells and the calibration rule all fit the module's pipeline. Two parts are wrong or missing:
  - the placement in `predict()` (new must-fix 1);
  - the activation term, which leaves out the forward chunk (new must-fix 2).
- The Time class section uses the audit plan's classes and thresholds correctly. Its decision rule
  reads the wrong cell (new must-fix 3).

Neither guard must-fix changes the chosen design. Implementation of changes 1 to 9 can start once
must-fix 2's chunk-row formula is settled. Must-fix 1 and 3 must land before the calibration and
check-cell briefs (order steps 3 and 6).

## Review-2 delta closure

| item | closed? | evidence |
| --- | --- | --- |
| 1 carry on `(n,1)` blocks and the F-ordered baseline | yes | see "Must-fix 1 check" below |
| 4 guard grid and form | partly | new must-fix 1 and 2; should-fix 4 and 5 |
| 5 per-epoch rebuild | yes, design; measurement short | see "Must-fix 5 check" below; should-fix 6 |

### Must-fix 1 check (change 2, plan:94-111)

The pin's `_token_scale` (`transformer.py:1403-1411`) works like this:

- `present` is `(n,S,1)`.
- `total` is `present.sum(axis=0)`, of shape `(S,1)`, with inner extent `S >= 5`, so the sum is
  sequential.
- `centre` and the spread are axis-0 sums of fresh C-ordered `(n,S,W)` products.
- The spread uses the *unmasked* `centre`. The `np.where(total > 0, centre, 0)` applies only to the
  returned value.

Rev 3 matches each point:

- the statistics run on the padded C-ordered chunk;
- each pass is carried in `(S,W)`, and the totals in `(S,1)`;
- the spread pass uses the unmasked centre (plan:100-103).

`stats.py` reimplements this end to end. It reads only the statistics, through a `padded(rows)`
that follows change 1's order (zeros, blocks, scalars, `np.where` mask). The setup:

- n = 1,009, T = 3, an F-ordered baseline with `-0.0` entries;
- a `w_t = 1` block and unequal node widths (1, 3, 2);
- masked tokens and zero weights;
- non-contiguous fold rows (909 rows);
- chunks of 7, 13, 50 and 4,096 rows.

Results:

- **Exactness:** centre and scale are `np.array_equal` to the pin, sign bits included, for every
  chunk size.
- **Carry start:** starting the carry from zeros and starting it from the first chunk's sum both
  give exact results. NumPy's axis-0 sum starts from the additive identity, so an all-`-0.0`
  column sums to `+0.0` either way. The `-0.0` concern does not arise.
- **Mutation control:** a pairwise 1-D sum of the `(n,1)` block differs from the pin, so plan:231's
  mutation control is live.

Closed.

### Must-fix 5 check (change 4, plan:129-142)

`cache.py` (R = 2) checks the cache design against the pin. It builds the compact float32 cache
from *unmasked* raw blocks: `np.where(visible, (x - centre) / scale, 0)`, then a cast. It then
assembles batches in two steps:

- zero-fill a float32 padded buffer and scatter the cached blocks into it;
- for each regimen, copy that buffer and overwrite column 0 of the 2T treatment and censoring
  tokens with `np.where(visible, (arm or 1.0 - c) / s, 0)` cast to float32.

It compares the result with the pin's `torch.as_tensor(_standardized(...), float32)` for the
observed pass and for `regimen_values`, at the int32 bit level, on three batches:

| batch | observed | regimen |
| --- | --- | --- |
| all rows | equal | equal |
| 64 random rows | equal | equal |
| one row | equal | equal |

The checks covered:

- padded positions and masked positions, including masked entries of `1e300`;
- a substitution at masked treatment and censoring tokens, which stays `+0.0`.

`cache_negzero.py` adds a baseline column that is `-0.0` throughout. It gives 1,009 `-0.0` entries
in the pin's observed input, and the cache reproduces them bit for bit. Plan:135-136's claim
("padded and masked positions are exactly `+0.0` at the pin") holds. Visible `-0.0` survives in
both paths, because both evaluate `-0.0 - (+0.0)` elementwise.

The design is closed. The measurement part of review 2 item 5 is only partly carried; see
should-fix 6.

## Must-fix

### 1. The joint term's placement in `predict()` does not fit `predict()`'s structure (change 10, plan:253-270)

At the pin, `predict()` (`_memory_guard.py:1458-1491`) computes the following:

- `whole = max(draw, pooled)` is a per-draw size.
- `workers = (m - 1) * whole + min(jobs, F) * w * whole + started` is computed only when
  `jobs > 1` and `folds > 1`.
- `bootstrap` multiplies `whole` by `min(jobs, replicates)`.
- `predicted = MARGIN * (kept + max(workers, bootstrap) + band + learner)`.

Rev 3 says three things. "`whole_joint = jobs x TORCH_BYTES + panel`", "the per-worker
`TORCH_BYTES` enters `whole`", and the joint term "enters `kept` beside `pooled` and `drift`".
Read against the code, each is wrong or incomplete:

- **`TORCH_BYTES` in `whole` is scaled twice and missing at one job.** Inside `whole`, a
  `jobs x TORCH_BYTES` term is multiplied again by `(m - 1) + min(jobs, F) w` and by
  `min(jobs, replicates)`. At `jobs = 1`, `workers` is 0. But the default route (`n_jobs=1`) fits
  every network in the parent, which imports torch. So torch's rise must count once in the
  parent at every job count. It must count once more per started worker when `jobs > 1`, in
  `started` beside `WORKER_BYTES`: `jobs * (WORKER_BYTES + TORCH_BYTES) + HELPER_BYTES`.
- **The per-worker joint arrays have no `jobs > 1` home.** The cache, chunks, parameters,
  activations and ensemble mean are listed "per concurrent worker (`effective_jobs`)" (plan:259).
  But only `kept` is named, and `kept` is the parent's term. At one job they belong in the parent.
  At `jobs > 1` they are `min(jobs, folds)` times the per-worker sum, plus the parent's panel.
- **The joint phase is added to the recursion phase's workers.** Plan:266-268 says correctly that
  the phases do not overlap. But putting the joint term inside `kept`'s `max` and leaving
  `max(workers, bootstrap)` outside it adds the joint phase to the recursion's fold fan-out. The
  fan-out runs after the networks are freed.
  - For the stacked fit at `n_jobs=4`, that over-predicts by the whole worker term.
  - This works against the target's "neither refuses a fit that fits" clause (plan:36-38) and
    against `FACTOR = 3.5`.

Fix: write the joint fit's prediction as explicit phases. One form:

```
joint_phase     = panel_parent + TORCH_BYTES + (per_worker                 if jobs == 1
                  else min(jobs, folds) * per_worker + panel_shm
                       + jobs * (WORKER_BYTES + TORCH_BYTES) + HELPER_BYTES)
recursion_phase = kept + max(workers, bootstrap)      # today's terms; for "network" the targeting step's
predicted       = MARGIN * (max(joint_phase, recursion_phase) + band + learner)
```

Then say how it lands:

- either as a new `Prediction` field, or as a `max` placed before `MARGIN`;
- which `FitCounts` field carries the joint counts;
- which family supplies `draw` for a `joint_initial="network"` fit.

Rename `whole_joint`, which collides with the local `whole`.

### 2. The forward chunk's activations are neither bounded by `CHUNK_BYTES` nor counted by the guard (changes 3, 10)

Change 3 sizes the forward chunks from the input width alone (plan:122):
`rows = CHUNK_BYTES // (S * W * 4 * (R + 1))`. Change 10's activation term uses `batch_size`
(64), the training mini-batch (plan:262-263).

But the per-epoch evaluation and the prediction run the network on `rows` rows under `no_grad`.
Their working set per row is about `S x (several x d_model + d_ff + n_heads x S)` floats per pass.
That depends on the network, not on `W`. For the default module (`d_model=32`, `d_ff=64`,
`n_heads=4`, `transformer.py:257-260`) at S = 21, it is on the order of 20 to 30 KB per unit. The
per-unit input is `S x W x 4 x (R + 1)` bytes:

| width | per-unit input | forward rows | activations |
| --- | --- | --- | --- |
| W = 355 (R0) | about 90 KB | about 750 | about 20 MB, negligible |
| W = 20 (p ladder at 20), R = 2 | about 5 KB | about 13,000 | a few hundred MB |
| W = 3 (the G63 law) | — | the default budget gives about 88,000 | grows with them |

The activation figures are estimates. At W = 20 the activations are a few hundred MB per worker at
n = 100k, against a compact design of about 70 MB, so they threaten the 8-design line on the p = 20
check cell. At W = 3 the rows are capped today only by the fold size.

The pin's evaluation was full-batch, so this is still far better than the pin. But neither the
budget nor the guard sees it. The calibration grid's p ladder runs at 5k, where the fold caps the
rows, so the fit cannot identify the term either.

Fix:

- Size the forward rows on input plus activations, for example
  `rows = max(1, CHUNK_BYTES // (S * (4 * W * (R + 1) + 4 * act_per_token)))` with
  `act_per_token` computed from `d_model`, `d_ff`, `n_heads` and S. Alternatively, cap the rows at
  a fixed count.
- Make the guard's activation term `max(batch_size x training factor, forward rows x no_grad
  factor)`.
- Keep the A/B forced-budget runs as written, because chunk size does not change the bits.

### 3. The Time class decision reads a cell that is not the default route (Time class, change 11)

The Time class section (plan:332-336) judges the default route correctly:

- `LTMLE(joint_learner=TDTransformer())`;
- `n_folds=10` and `n_jobs=1` (`estimator.py:11459`, `:11474`, checked);
- the default `joint_initial`, which is `"network"` (`estimator.py:11458`).

But it applies the rule "from change 11's R1 cell" (plan:349), and change 11's R1 cell is "R1
(stack with CatBoost recursion)" (plan:294). That is `joint_initial="stack"`, not the default, and
its network size is unstated.

The audit plan's class is "every route's default configuration gets an end-to-end R1 wall-time
class" (README:355-356). R1 is n = 100,000, p = 100 (README:350). The stack cell's wall time mixes
in the CatBoost recursion. It would also put a non-default configuration into the class, which
README:360-361 says is judged by the thresholds only.

Fix: add to change 11 an explicit default-route R1 time cell with these settings:

- `joint_initial="network"`;
- the default `TDTransformer()`;
- `n_folds=10` and `n_jobs=1`;
- 4 cores, with the README's thread settings.

Point the decision rule at that cell. Keep the stack R1 cell for memory and the recursion phase.

## Should-fix

1. **The cost statement should come from `planned_fits`, before training.** The audit plan's
   exemption is that the library "states its cost before running (from `planned_fits`) and names a
   cheaper option" (README:358-359). `LTMLE._planned_fits` already counts the joint learner
   (`estimator.py:8356-8370`). Plan:354-356 states the cost "before training", but uses "the
   measured per-epoch rate projected from the first epoch", which is only known after an epoch.
   Make two changes:
   - Base the before-running statement on the `planned_fits` network count (folds x
     `n_networks`) and the epoch bound.
   - Check that `planned_fits` counts `n_networks`.
   The first-epoch projection can follow as an additional progress line.
2. **The R1 time reading has no repeat rule.** The audit plan's verdict figures are "warm medians
   of at least 3 repeats" (README, "Measurement"). The provisional estimate is about 3.6 h on one
   thread, near the 4 h line, so one run near the boundary decides whether a major finding is
   filed. Do one of the following:
   - state that the multi-hour cell runs once, as a recorded exception;
   - add a rule: repeat when the reading is within, for example, 15 % of 1 h or 4 h.
3. **If X167-F3 triggers, its code lands after the only implementation review.** The R1 cell runs
   in order step 6, after the step 5 review (plan:368-374). Add a short review of the F3 change (the
   cost statement and docs) before the PR, as was done for the guard constants.
4. **State the linear program's objective and the factor fallback (change 10, plan:271-276).** The
   learner allowance is "fitted by linear program" with stated floors (`_memory_guard.py:100-102`).
   Rev 3 gives the floors but not the objective, for example minimising the largest margined ratio
   over the fitted cells. It also does not say what happens if a joint check cell's margined
   ratio exceeds `FACTOR = 3.5`. The precedent is `LEARNER_FACTOR` in `_factor()`
   (`:1715-1718`): add a joint branch rather than move the target.
5. **The `RANGE` puts R0 outside the calibrated range.** The grid's n spans 2k to 30k, so the R0
   verdict cell (100k) and every larger fit print "extrapolates". That matches the shipped
   families (`LEARNER_RANGE` n is up to 10k) and is acceptable. Say so in change 10, so that the
   held-out pass at 100k is read as an extrapolation check, not a range check.
6. **Wall-time measurement at a size where the overhead line bites.** Review 2 item 5 asked for
   pin-against-branch wall time "in the A/B job and at one 10k and one R0 cell". Rev 3 records it
   only in the A/B job (n = 2,000, plan:223). There, section 4's `max(2 min, ...)` floor makes the
   "must not exceed the pin by more than the overhead line" rule (plan:360-362) vacuous. The pin
   cannot run R0 (that is F1), but it fits at 10k: about 4 GB above the data by the problem
   paragraph's 0.39 GB per 1,000 units. Add one pin-against-branch 10k cell at the default network.
7. **The exact-statistics reference input.** The test copies the pin's `_token_scale` verbatim
   (plan:106-107). If its input is the branch's `padded(all rows)`, a bug in `padded` cancels on
   both sides. Feed the reference from a verbatim pin `panel_tokens` (`joint.py:274-306`) on the
   same data. Change 8's verbatim pin reference functions would cover this if the statistics test
   uses them.

## Notes

- Change 2's text at plan:102-103 leaves the carry's initial value unstated. Either choice is
  exact (see "Must-fix 1 check").
- The cache's "about half a design" (plan:132) holds: at R0, n_fit x 420 x 4 bytes is about 0.15 to
  0.17 GB, against a design of 0.33 GB.
- The calibration grid now varies n, width, T, R, `n_networks`, the network and `n_jobs`, each with
  a held-out cell. With the learner-allowance rule, the fitted coefficients (`TORCH_BYTES`, A, B)
  are identifiable, because the tiny and default networks change the activation bracket and
  `n_jobs` 1 against 4 separates the per-worker rise. The rule "if a held-out cell fails, the
  count moves into the fit" (plan:282-283) answers review 2's missing fallback.
- The time thresholds are transcribed correctly: usable under 1 h, slow 1 to 4 h and unusable over
  4 h on 4 cores. So are the "major unless stated" handling and the overhead line `max(2 min,
  0.5 x R1 learner time)`. Using that overhead line as a branch-against-pin no-regression bound
  goes beyond the audit plan, which defines overhead as R0 wall minus learner time. That is a
  reasonable addition, not a conflict.
