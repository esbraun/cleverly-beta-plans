# Review 1 of plan-survival-memory.md (rev 1)

**Verdict: amend then implement.**

- Plan read: `rows/X137/plan-survival-memory.md` rev 1 at plans commit `bd71d00e`.
- Code read: cleverly-tmle `b8768726`; prototype diff `git -C /tmp/x137/wt diff b8768726 a91f87c4`;
  X168-F6 fix at `4b03d2a7` (`origin/claude/project-thread-xf4rn5`).
- Review stage: plan review (before implementation). Reviewer: independent subagent, adversarial.
- Counts: **1 blocker, 5 major, 6 minor, 1 nit.**

Scratch scripts cited below: `/tmp/x137/review1/ab.py` (public-API A/B, baseline vs prototype) and
`/tmp/x137/review1/hs.py` (`HazardState` bits and strides). The baseline tree was exported with
`git -C /tmp/x137/wt archive b8768726 src | tar -x -C /tmp/x137/review1/base`.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `covariate_history` at `data.py:3432-3447` does `hstack` then copying `nan_to_num` (0) | verified |
| stitch arrays `sequential.py:5822-5823`, pseudo-outcome `4657`, cumulative `535`, OOF `_nuisance.py:1519` (0) | verified |
| `HazardState` at `hazard.py:1047-1074`, `direction` at `2845-2915` (0) | verified |
| `stacked_design` at `pooled_hazards.py:176-200` (0) | off by a few lines: the function is `182-207` (nit 13) |
| R + 1 stacks held at `pooled_hazards.py:260-261` and `hazard.py:1702-1704`; `fit_on_rows` copies `design[rows]` at `_nuisance.py:1714-1716` (0) | verified |
| `RowDesign` precedent at `causal_data.py:247-327`; `_design_rows` at `_nuisance.py:1653-1661` (A) | verified |
| every pooled node has the same design under `refuse_pooled_designs` (`pooled_hazards.py:69-108`) (A) | verified for every design it admits: held treatment (later nodes are held and add no block, `data.py:3772-3775`), only an `L_1` block and only without a Markov order, so `window_covariates(t)` is `[W, L_1]` or `[W]` at every `t`; multinode hazard designs are refused (`hazard.py:2092`). Every pooled caller refuses first (`estimator.py:7939-7951`, `8227-8228`, `hazard.py:1698`); SDR, C-TMLE and drift pass `hazard_pooling` to it |
| `rows(index)` equals the stack's `[index]` with its flags; `rows(None)` keeps `vstack`'s order (A) | verified: an F-ordered node design gives an F-ordered stack and a C-ordered fancy index (numpy 2.5.4, scratch check); the prototype matches both |
| the gather holds no second copy (A) | verified for the cross-fitted path (traced peak 1.06 stacks for a 90% index at n = 20k, T = 20, w = 100). **Not** for `rows(None)`: 2.00 stacks (major 2) |
| the first/last node check (A) | not in the prototype; to be written |
| `nan_to_num(copy=False)` on the `hstack` result keeps the shipped values and order (B) | verified: `np.hstack` of a single block copies (`shares_memory` False) and keeps F order |
| prototype A to C are bit-identical through the public API | verified on 10 configurations (below) |
| `HazardState.__post_init__` in place gives the same numbers in the same memory order (C) | numbers verified; memory order **not** on the `full` branch with non-C logits (minor 7) |
| `bound` is `np.clip`, so "returns its input when nothing is clipped" is bit-safe (D) | verified: `np.clip` keeps `-0.0` and `nan` (scratch check) |
| cumulative products are already shared through `_fit_cache.cached` inside a fit (D) | verified: `sequential.py:470-497` |
| E: F6 adds `pooled_phases`, `pooled_bytes`, `POOLED = {c0 0, stack 1.068, rows 7.79}` | verified at `4b03d2a7`. The calibration has 55 cells, 9 of them single-fold (`folds=1`), all `jobs=1` |
| existing suites named in section 4 stay green | false as written (minor 8) |

Public-API A/B. Command: `python -I /tmp/x137/review1/ab.py <src> <out.pkl>` once with the baseline
tree and once with `/tmp/x137/wt/src`, then compare with `np.array_equal(..., equal_nan=True)`.
The fixture is n = 1,500, T = 5, censoring, logistic learners, `RegimeContrast` at horizons 2 and 5,
and the curve is compared. Output:

```
iterated_mean|pooled=False|cf=True|jobs=1 (2, 5) bit-equal
iterated_mean|pooled=False|cf=False|jobs=1 (2, 5) bit-equal
iterated_mean|pooled=True|cf=True|jobs=1 (2, 5) bit-equal
iterated_mean|pooled=True|cf=True|jobs=2 (2, 5) bit-equal
iterated_mean|pooled=True|cf=False|jobs=1 (2, 5) bit-equal
hazard|pooled=False|cf=True|jobs=1 (2, 5) bit-equal
hazard|pooled=False|cf=False|jobs=1 (2, 5) bit-equal
hazard|pooled=True|cf=True|jobs=1 (2, 5) bit-equal
hazard|pooled=True|cf=True|jobs=2 (2, 5) bit-equal
hazard|pooled=True|cf=False|jobs=1 (2, 5) bit-equal
```

So `StackedRows` survives the loky process pool (pickling and memmapped read-only node designs), and
the single-fold path is equal. This run covers no full cells, weights, multinode designs, bounded
nodes or two causes. Major 4 covers that gap.

## Findings

### 1. blocker: the thresholds leave out audit-threshold cells, so F5 could be closed while it still breaches

Evidence. Audit README section 4 (`external-review/library-audit-2026-12-06/README.md:371`) applies
"> 8 copies of the largest design ... or a ladder extrapolation > 8 GB at n = 1M, p = 100" to **any
ladder fit**. X168-F5 reports the p ladder at 100k x 20: 39.3 designs for iterated mean and 70.3 for
hazard. It also scales the pooled fits to more than 70 GB at 1M. Plan section 5 applies its design rule
only "at R0", sets only "3 GB at R0" for pooled, and limits the 1M extrapolation to "node-wise". The p
ladder and the pooled n ladder are run but judged by nothing.

- p = 20. The breach there is the n x T part that does not grow with p. F5 puts it at about 0.6 GB
  (iterated mean) and 1.2 GB (hazard) per 100k rows, which is 35 to 70 designs of n x 21. D shares at
  most one (n, T) array per plan and releases fold outputs, and C trims the walk's temporaries. Neither
  brings 35 to 70 designs down to 8.
- Pooled at 1M after A. The training gather alone is about one stack: traced 1.06 stacks for a 90%
  index (A row of the table). F5 measures 1.63 GB per stack at 100k x 20, which scales to about
  15 GB at 1M, over 8 GB.

Remediation.
- Apply every section 4 memory threshold to every ladder cell the plan runs: the p ladder, and the
  pooled n ladder including the 1M extrapolation.
- Write down the expected result of each part (see minor 11).
- Where the row cannot meet a threshold analysis-preservingly, say so in the plan and keep that part
  of F5 open as a residual, or ask a plan review for an amendment (README: "a later plan review may
  amend them, a row may not"). Two cases are known now: the pooled training matrix the learner needs
  (open question 1) and the flat n x T part at p = 20.
- Do not report F5 as fixed on the R0 cells alone.

### 2. major: the single-fold pooled path holds two stacks, not "one gathered training block"

Evidence. In the single-fold path `cross_fit_companion` predicts with `_design_rows(matrix, None)`
(`_nuisance.py:1475`, through `predict_all`). `StackedRows.rows(None)` (prototype
`pooled_hazards.py:229-233`) holds T `column_stack` blocks and the `vstack` result at the same time.
Traced at n = 20k, T = 20, w = 100: `rows(None): peak/stack = 2.00, result F=True`, against
`rows(90% idx): peak/stack = 1.06`. That happens once per prediction design and per cause.

The plan's text in A and E, its E model ("one gathered training block") and its fixtures (all
cross-fitted) do not cover this. F6's calibration has 9 single-fold cells, so a refit that treats
both paths alike either under-predicts them or inflates the constant for every cross-fitted cell.

Remediation.
- Build `rows(None)` into one preallocated array. Fill node block `j` at rows `j*n:(j+1)*n`, in the
  order `vstack` gives: F when the node design is F-contiguous. Pin the flags in the StackedRows
  witness.
- Alternatively, model `folds == 1` separately in `pooled_bytes`.
- Add a `cross_fit=False` pooled cell to section 5 and to the memory tests.

### 3. major: the bit-for-bit witness rests on committed `.npz` values, against the float-version policy

Evidence. Plan section 4 records b8768726 values in an `.npz` and compares them with
`np.array_equal`. It says a library rounding change "regenerates them under the usual rule".
CLAUDE.md, "Tests and tooling", gives the opposite rule: "A test must tolerate rounding changes from
library versions and fail only on a real change". Versions float, so the test fails on every
NumPy or scikit-learn rounding change. Once the values are regenerated from the new code, the test
no longer compares anything with b8768726, so after its first regeneration it witnesses nothing.

Remediation.
- Make the equivalence gate a same-environment A/B: the baseline tree and the candidate, run in one
  venv on one fixture matrix, as `/tmp/x137/review1/ab.py` does above, extended to the matrix of
  major 4. Record its output in the PR body and the plans row. The harness's per-cell estimate check
  in section 5 is the scale part of the same gate.
- In the fast suite, compare against reference expressions in the same process. Copy the shipped
  `hstack` + `nan_to_num` into the test, the materialised `vstack` and its `[index]`, and the shipped
  `HazardState`, `direction` and `_score_parts` expressions as test-local functions. Compare with
  `np.array_equal` and equal strides. Those comparisons tolerate library versions because both sides
  run on the same versions.

### 4. major: the witness matrix misses the branches C and D change

Evidence. `direction` (`hazard.py:2885-2913`) branches on `inputs.weighted` (observation weights in
the loss), `inputs.weight` (trims), 4-D per-unit coefficients (MSM targets), `inputs.multinode`
(`prefix_sum`) and `node_bounds`. `HazardState.__post_init__` branches on `full`
(`hazard.py:1055-1058`). The plan's list (section 4) has trims, bounded nodes, one and two causes,
censoring, and cross-fitted and single-fold fits. It lacks:

- observation weights;
- an MSM or working-model target;
- a multinode hazard design (node-wise);
- full cells (the prototype already changes a layout there, minor 7) and empty cells;
- separable effects and clusters;
- pooled `n_jobs > 1` (StackedRows pickling; it works in the A/B above, but nothing pins it);
- time-varying covariates on the hazard route, for B's per-node keys;
- a walk that rejects a step or does not converge, for `walk_curve`'s early release of the start
  state;
- a fit where no bound binds, for D's raw/bounded sharing.

Nothing checks that C's in-place operations write only to temporaries they allocated: an argument
or a state array is shared, and the fit cache may already have frozen it.

Remediation.
- Add each item above to the A/B matrix of major 3. Use `tests/unit/test_hazard_full_cells.py`,
  `test_hazard_empty_cells.py`, `test_hazard_multinode.py`, `test_hazard_msm.py` and
  `test_hazard_node_bounds.py` for fixtures.
- In the fast suite, call `HazardState`, `direction` and `_score_parts` with read-only inputs
  (`flags.writeable = False`), so any write to an argument raises. Compare their outputs, including
  strides, with the test-local shipped expressions.
- Add a mutation control: an `out=` aimed at an input must fail that test.

### 5. major: the memory regression tests have no mutation control and depend on learner versions

Evidence. Section 4 gives the pooled bound as "1.6 times one stack plus the node-wise peak of the
same fit" with no fixture (T, R, w). With few nodes, one stack is a few designs. Take T = 4: one stack
is about 4 designs and the node-wise peak about 11 designs, so the bound is about 17 designs. The
baseline's R + 1 = 3 stacks plus a training copy come to about 16 designs. The test then passes on
b8768726 and guards nothing.

The node-wise bounds are "fixed design multiples ... with 15% headroom". A reverted B (one more
history copy) adds about 1 design to about 8, roughly 12%, under the headroom. `tracemalloc` also
counts the learner's NumPy allocations, which move between scikit-learn versions, against the
CLAUDE.md float-version rule. The plan also does not name the new module's xdist group or its CI
budget (`tests/ci-budget.json`).

Remediation.
- Fix each fixture (for example T >= 8, two plans, w >= 20) and use a stub learner that allocates
  almost nothing, such as a constant or memorising learner.
- Express each bound in the library's own arrays and show in the PR that it fails under a mutation:
  a materialised stack for A, `copy=True` for B, and the shipped allocating `__post_init__` for C.
- Give the test's margin against the bound for each mutation.
- State the module's tier, its group and its measured time against `tests/ci-budget.json`.

### 6. major: E's check is one-sided, so a guard that over-predicts more after B to D would pass

Evidence. E requires only that the guard "never under-predict a calibration cell". It refits the
node-wise constants only "if a node-wise prediction falls below its measured peak". F6's table
already shows node-wise peak/prediction ratios of 0.36 to 0.70, so the guard over-predicts by 1.4 to
2.8 times. B to D lower those peaks and leave the predictions unchanged, so the over-prediction grows.

Audit section 4's guard row makes "refuses a fit that completes in 15 GB with an explicit
`max_memory_bytes`" a major. The pooled refit has the same exposure if the single-fold cells inflate
the constant (major 2).

Remediation.
- After B to D, record peak/prediction for the node-wise guard cells and every pooled calibration
  cell.
- Refit the node-wise constants when any ratio falls below the band the calibration had before the
  change. Otherwise record the post-change band as the reason for keeping them.
- Check that no cell that completes within 15 GB is refused at `max_memory_bytes` of 15 GB.
- Rerun the calibration on the final code with all of A to D, not on the prototype.

### 7. minor: the prototype `HazardState` changes the `hazards` layout on the `full` branch for non-C logits

Evidence. `python -I /tmp/x137/review1/hs.py <src> <pkl>` on the two trees, logits of shape
(300, 6, 2, 3), C-, F- and permuted-ordered, with and without `full`. Every value is bit-equal, but
the strides differ:

```
('F', False) haz equal LAYOUT base=(False, False, (8, 4800, 2400, 28800)) proto=(False, True, (8, 2400, 14400, 28800))
('T', False) haz equal LAYOUT base=(False, False, (8, 4800, 2400, 28800)) proto=(False, True, (8, 2400, 14400, 28800))
```

(`False` in the key means `full` is given.) Every C case and every `full=None` case keeps its layout.
The shipped constructors build C-ordered logits (`from_hazards`, `moved`), so this is probably
unreachable today. Still, the plan's "same memory order" is not unconditional, and a later
reduction over `hazards` can differ in its last bits by layout.

Remediation. On the `full` branch keep the shipped expression `expo / denominator[..., None]`, or
assert C-contiguous logits in `__post_init__`. Pin the strides in the C witness (major 4).

### 8. minor: existing tests index the stack, and section 4 names files that do not exist

Evidence. `tests/unit/test_longitudinal_pooled_censoring.py:159-166` indexes `stacked[...]`. On the
prototype (`PYTHONPATH=/tmp/x137/wt/src pytest tests/unit/test_longitudinal_pooled_censoring.py -k
stacked_design_sets`) it fails with `TypeError: 'StackedRows' object is not subscriptable`. 1 failed.
`tests/unit/test_keep_learners_longitudinal.py:356-358` does the same.

Section 4 lists `test_pooled_hazards*.py` and `test_memory_guard*.py`, which match no file. The
pooled tests are `test_hazard_pooled.py` and `test_longitudinal_pooled_censoring.py`, and the guard
test is `test_longitudinal_memory_guard*.py`.

Remediation. Update the two tests to `.rows(...)` and add them to the code table. Correct the
"must stay green" list.

### 9. minor: D is inconsistent about `bound`, and its read-only sharing reaches callers outside a fit

Evidence. D says "`bound` returns its input when nothing is clipped". The code table says
`utils/bounds.py`: "none". `frozen` applied outside an active fit cache would make a caller-visible
array read-only, but only on data where no bound binds. Inside a fit, `cumulative_with_unbounded`
already shares its arrays frozen (`sequential.py:492-497`).

Remediation. Do the sharing in `_cumulative_with_unbounded` only. Define "nothing clipped" as
`np.clip(x)` equal to `x` bit for bit (`np.clip` keeps `-0.0` and `nan`), and share only under
`_fit_cache.active()`. Drop the `bound` sentence, and pin the case where no bound binds (major 4).

### 10. minor: B hands a read-only array to readers that used to get a fresh writable one

Evidence. Inside a fit, the cached history reaches several readers directly:

- the learner's `predict` on the single-fold outcome design (`sequential.py:3507-3509`, then
  `_design_rows(design, None)`);
- `riesz/longitudinal.py:236`, `852`, through `np.asarray`, which does not copy;
- `refute.py:1448`;
- `data.py:3550`, `3645` (the frames built from its columns).

A grep of `src/` for in-place writes on design-like arrays found no writer. scikit-learn's
`LinearRegression` and `Ridge` with `copy_X=False` accept a read-only X and give the same
prediction (scratch check). The plan's only witness is "a write raises".

Remediation. Record the reader sweep in the plan, run the fast suite with B, and add a test that
two nodes past the last covariate block get the same object inside a fit. That test witnesses the
sharing itself.

### 11. minor: the measurement protocol falls short of the review procedure

Evidence. The review procedure (`review-procedure.md`, "Review the plan" and "Measure the public
workflow") requires:

- matched runs in alternating or randomised order, with a noise pilot before a threshold is set;
- worker memory when parallelism is part of the change (A changes what crosses the process
  boundary);
- the expected memory of each part and what remains expensive;
- an owner and a rollback route.

Section 5 has warm medians of 3 with no alternation and no pilot behind its 10% wall-time gate, no
`n_jobs > 1` pooled cell, no expected saving per part, and no owner or rollback. It also judges warm
medians where F5 used the largest of 3 warm fits.

Remediation.
- Alternate the baseline and candidate per repeat, and size the repeats from a pilot for the 10%
  gate.
- Judge memory on the statistic F5 used (the largest warm fit), with the medians beside it.
- Add one pooled `n_jobs = 4` cell.
- Give the expected designs saved by each of A to D, from the section 0 attribution.
- Name the owner, and the rollback: revert a part whose cell regresses.

### 12. minor: the docs list misses pages that F6 writes and A falsifies

Evidence. F6 (`4b03d2a7`) adds two statements that A makes false:

- `docs/user-guide/longitudinal-estimators.md`: "Pooling stacks one copy of the data per time point
  for each regimen and treatment level ... 9.8 GB against 1.6 GB".
- `docs/technical-reference/longitudinal-tmle.md` "pooled hazards in the guard": "At its peak a
  phase holds k + 1 stacks".

`docs/user-guide/run-time-and-memory.md` at b8768726 has no pooled figure, and `docs/roadmap.md` has
no X137 survival chokepoint list (grep for X137, "pooled stack" and `nan_to_num`), so those two
entries in plan section 7 change nothing.

Remediation. List both F6 pages in section 7, and drop the roadmap and run-time entries or mark them
"check only".

### 13. nit

`stacked_design` is at `pooled_hazards.py:182-207`, not `176-200`. Plan A says
`_design_rows` reads "any design with `rows()`" through "a small protocol", while the prototype
tests `not isinstance(design, np.ndarray)`. Either form is fine; say which, and type `fit_on_rows`'s
`design` as `Design`.

## Open questions

1. **Go further than one training block?** Agree, not in this row. The learner needs its training
   matrix, and fitting in node blocks is a different estimator. The consequence belongs in the plan,
   though: the pooled 1M extrapolation stays over 8 GB (finding 1), so either the residual stays
   open or a plan review amends the threshold. A disk-backed `np.memmap` for the gathered training
   rows would keep the bits, but it moves the cost to page cache and I/O. List it as an alternative
   the plan considered and rejected, not as work.
2. **Hold histories strongly or weakly?** Weakly in general, as the plan says. But on a design with no
   covariate block past node 1 (the F5 survival case), every node shares the one entry
   `last == 0` (or `1`). Holding that single entry strongly costs one design and removes the 1,080
   rebuilds that X168's profile puts at 85 of 161 s cumulative. X163's concern (T distinct
   histories) does not arise there. Recommend a strong hold for that shared entry only, and weak
   otherwise, if the time gate or a later time row wants it. It is analysis-neutral either way.

## Remediation (plan rev 2)

| finding | adopted / rejected | section changed | note |
| --- | --- | --- | --- |
| 1 blocker | adopted | 5 | every ladder cell judged; residuals (a) p = 20 records and (b) pooled training matrix at 1M named, kept open on F5, amendment of the pooled 1M line asked of the next review |
| 2 major | adopted | 1 A, 1 E, 4, 5 | `rows(None)` builds one preallocated array in `vstack`'s order (strides pinned); single-fold pooled cell measured and in the memory test; E models the single-fold path |
| 3 major | adopted | 4 | no recorded values: patched-in old paths and same-process references in the fast suite, the shadow run, and the A/B against b8768726 |
| 4 major | adopted | 4 | shadow plugin over the 40 existing survival/hazard/pooled/separable/competing modules with per-branch call counts; read-only state arrays in the walk witness; `HazardState` from read-only logits |
| 5 major | adopted | 4 | stub learner, 8 nodes, 42 columns; each bound paired with an old-path control that must breach it; measured margins in the test comments; tier and budget stated |
| 6 major | adopted | 1 E | two-sided check: ratios recorded before and after, node-wise refit when below the prior band, 15 GB refusal check, calibration on the final code |
| 7 minor | adopted | 1 C | in-place quotient only for C-ordered logits; strides pinned |
| 8 minor | adopted | 3, 4 | both tests use `.rows()`; file names corrected |
| 9 minor | adopted | 1 D | D dropped: it saves nothing at the measured peak |
| 10 minor | adopted | 4 | reader sweep recorded; sharing test (same object across nodes) |
| 11 minor | adopted | 5 | alternation, pilot for the time gate, largest warm fit, `n_jobs=4` pooled cell, expected savings per part, owner and rollback |
| 12 minor | adopted | 7 | F6's two pages listed; run-time page and roadmap marked check only |
| 13 nit | adopted | 0, 3 | wording; `Design` typing stated |
| Q2 | adopted with a measurement | 9 | strong hold of the single shared entry decided by the R0 time cell |
