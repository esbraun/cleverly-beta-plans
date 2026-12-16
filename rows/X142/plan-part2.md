# X142 part 2 plan: the binned density's hazard table, filled in row blocks

Rev 2.1, 2026-12-16 (plan review 1: NOT READY, 3 majors, 5 minors, 2 nits; all taken. Review 2: READY with three minors and three nits, all taken in 2.1). Comparison plan under the scaling
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md).
Owner: X142 thread. Baseline: cleverly-tmle main `69c0b783` (after part 1, #1184; part 1 did not
touch `density.py`, so the pilot's `528e136b` and the baseline have the same `_long_expansion`).
Evidence: [audit-evidence-X156.md](audit-evidence-X156.md),
[audit-evidence-X136.md](audit-evidence-X136.md).

## 1. What is slow and what is large

Every density-route fit (a continuous treatment's binned density: point shifts, dose curves, MSMs,
`ratio="density"`) builds, per fold, the pooled hazard table of `_long_expansion`
(`src/cleverly/learners/density.py:1545`): one record per unit and bin up to its own,
`R = sum_i (min(b_i, K - 1) + 1)` records by `p + K` columns (dense route).

- **Time.** The covariate block is filled column by column,
  `np.take(covariates[:, j], rows, out=design[:, j])`. Each write is strided by the row width of a
  C-order table, so it touches a new cache line per element. Measured on main (cProfile,
  harness point law, `ratio="density"`, L0): at 10k x 100 (355 encoded columns), default bins,
  32.1 of 35.7 s are in `_long_expansion` (X156); at 30k, `density_bins=17`, 45.3 of 51.0 s
  (this plan's pilot, `part2-pilot/`). At R0 (100k, 17 bins) X156 measured 204 s of overhead in a
  210 s fit.
- **Memory.** The table is held once (the comment at line 1573: stacking held it twice, fixed
  earlier). Per fold the peak is the table, `8 R (p + K)` bytes, plus about five record-length
  vectors (`rows`/`source`, `target`, `sample_weight[rows][source]`, `units`, `groups`: about
  `40 R` bytes, negligible at p = 355, about 40% of the table at p = 2, K = 10), plus whatever the
  learner copies. Measured with tracemalloc around each fold (pilot, 20k x 100, 10 bins,
  `LogisticRegression`): the table +11.4 designs of X, the learner fit +0.5, the fit's peak 13.8.
  The learner's share depends on the learner: X156's R1 (CatBoost) peaked at 33.8 designs against
  21 at R0; a `ScreenedLearner` copies `X[:, mask]` (close to a second table); a Super Learner's
  inner folds copy `design[train]`. R0 arithmetic: 10 folds give 90k training rows x about 18.5
  records x 390 columns x 8 bytes, about 5.2 GB or 18 designs, against the observed 21.

## 2. The change (bitwise-preserving)

`_long_expansion`'s dense branch fills the table in row blocks of
`m = _fill_records(p, width) = max(1, _FILL_ELEMENTS // (p + width))` records, from a module
constant `_FILL_ELEMENTS = 1 << 22` (32 MB per block at most, at any width). Tests patch
`_fill_records` itself, so the block length in records is what they set:

```
design[s:e, :p] = covariates[rows[s:e]]          # contiguous row writes
design[s:e, p] = index[s:e]
design[s:e, p + 1 :] = index[s:e, None] == arange(1, width)   # bool to float: 0.0 / 1.0
```

Every entry gets the value it gets now (`np.take` and fancy indexing copy the same float64s;
`np.equal(..., casting="unsafe")` into float writes 0.0 and 1.0, as the bool assignment does),
so the table is byte-identical (`tobytes()`) to the current one, and every fit and estimate is
unchanged bit for bit. Each block's covariates come from `covariates[rows[s:e]]`, one block-sized
temporary (no preallocated buffer: review 2 measured that `np.take(..., out=)` with the default
`mode="raise"` buffers `out` and so allocates a second block). The fill's transient peak is one
block plus its bool temporary, at most about 36 MB. The review's prototype matched the current table byte for byte on float64, float32,
int64, int32, bool and float16 covariates, `index_only` both ways, n = 0, 1, 7, 50, 200, capped
bins, block sizes 1, 3, 7, `-0.0` and NaN entries, F-order input and p = 0. The comments at
`density.py:1573-1580`, which describe the column loop, are rewritten. The sparse
branch (`_long_sparse`) and `index_only` keep their paths; `index_only` takes the same row-block
fill with `width = 1`.

## 3. What stays large, and why

The table is the method: a pooled hazard regression is fitted on `R` records, and a learner
needs them as one matrix. At R0 the largest bin count the existing guard admits (17) holds 6.9 GB,
21 designs (X156), over the audit's 3 GB / 8-designs memory line. No result-preserving change
shrinks the table a general learner reads: float32 changes the fit; feeding records in chunks
needs an out-of-core learner, which the library does not ship (nuisance learners are the user's,
Eric 11-29). One narrower case could: a `ScreenedLearner` reads only its kept columns, so a table
of those columns alone would give its pipeline the same matrix; recorded as a possible follow-up
in `progress.md`, not part of this plan. The density route is not the default for a dose policy
(the classifier route is, and passes R0 at 3.2 designs, X156), and the guard refuses a table over
the available memory before any learner and names the largest affordable `density_bins`.

**Part 3 (separate plan, independent of X95): a user budget on the point route.** Point TMLE's
`_point_memory_scope` (`src/cleverly/estimators/tmle.py`, near line 5385) refuses
`max_memory_bytes` for every continuous treatment, and the density guard's message says the
budget does not change it (`density.py:299`). X136's note asks for the table to be counted so the
budget can cover continuous treatments. That is the point route's own change: it does not go
through the curve's study route that X95 fixes. It becomes X142 part 3, with its own plan,
review and PR, tracked in `progress.md` as the owner of X136's handover. 9z's curve and MSM
budget keep their X95 dependency.

**Relation to 9z.** The dose curve and the MSM call the same `_long_expansion`, and X158 measured
1,641 s of overhead for the 17-bin curve. Part 2 claims none of 9z's closing criteria; the 9z plan
re-baselines after part 2 merges. This change is recorded in the fix table as entry 9aa
(the hazard table fill, from X156's evidence, which filed no finding).

## 4. Alternatives considered

- `covariates[rows]` in one call: a second table-sized temporary (the reason the column loop
  exists).
- `np.take(covariates, rows, axis=0, out=design[:, :p])`: `out` must be contiguous; a column slice
  of the table is not.
- Building the table in F order: changes the learner's input layout (sklearn copies or not
  depending on the solver), so results could move at rounding; rejected.

## 5. Fixtures and acceptance

Same machine (4 cores), seeds and dependency versions; baseline `69c0b783` against the candidate.

| cell | entry | n | p | bins | runs | measure |
| --- | --- | --- | --- | --- | --- | --- |
| E-fill | `_long_expansion` alone: `rng = default_rng(0)`, covariates `rng.normal(size=(60000, 355))`, `bins = rng.integers(0, 34, 60000)`, `n_hazards = 34` | 60k | 355 | 34 | 5 A B B A pairs | wall (median of paired ratios), peak |
| Q-eq | `part2-pilot/q_eq.py`, derived from this plan's pilot `breakdown.py` (not X136's `fitted_probe.py`): point TMLE, two shifts, `LogisticRegression` on every column, 3 folds, BLAS threads 1 | 20k | 100 | 10 | 1 each | estimate, SE, out-of-fold densities (equivalence) |
| D-small | X156's pilot-den: point MTP, `ratio="density"`, default bins, L0 | 10k | 100 | default (167) | one A B B A pair | wall, ratio of means (non-regression) |
| D-30 | the same at `density_bins=17` | 30k | 100 | 17 | one A B B A pair | wall, ratio of means; cProfile share in a separate diagnostic run |
| D-R0 | X156's R0-den17 harness cell (`rows/X142/X156-scale/specs/`) | 100k | 100 | 17 | baseline twice, candidate once | wall, overhead, peak |

The L0 learner reads only `X[:, :5]` (`harness/learners.py:86-89`), so the D cells time the
route and Q-eq, whose learner reads the whole table, carries the end-to-end equivalence.
Q-eq captures the densities by wrapping `fit_conditional_density` and saving each returned
`ConditionalDensity.probabilities` per call, and compares them with `tobytes()`. E-fill's table
is about 1.05M records x 389 columns, about 3.3 GB per run over 20 runs: check free memory
before it starts.

Acceptance, fixed now:

- **Equivalence:** the table, target and source rows byte-identical (`tobytes()`, dtype, shape,
  C-contiguity) to the current code on every unit fixture; at Q-eq the estimates, SEs and every
  out-of-fold density value exactly equal to the baseline's.
- **Time:** E-fill median paired ratio at least 4x (pilot 7x); D-small candidate at most 1.05x
  the baseline (non-regression); D-R0 overhead at most 0.5x the re-measured baseline's (not
  X156's 204 s, which ran on a loaded machine).
- **Memory:** D-R0 candidate peak at most the larger of the two baseline peaks plus
  max(64 MB, 1%).

## 6. Tests

- Extend the existing bitwise `_stacked` test in `tests/unit/test_density_long_design.py` (no
  second reference copy), comparing with `tobytes()` (`array_equal` treats `-0.0` and `0.0` as
  equal): `_fill_records` monkeypatched to return 1, 3 and 7 records (the test asserts the block length
  it sees), so blocks end inside a unit's records,
  `index_only` both ways, an int and a float32 input, capped bins, n = 0 and 1.
- The mutation control is a one-off run, recorded in the PR (a test cannot mutate production
  code): an off-by-one block end (`s:e - 1`) on a fixture whose skipped rows have nonzero
  covariates, which the extended test must fail.
- Memory: tracemalloc peak of `_long_expansion` at most the table plus one block (`m x p` x 8)
  plus `rows`, `index`, `bins[rows]`, the bool temporary and `target` (about `25 R` bytes),
  at a fixture of about 200 MB, checked against `tests/ci-budget.json` and its tier. The existing
  `test_table_is_held_once` ceilings stay: review 1 measured its ratios at 1.48 against the
  1.6 ceiling (bins = 10, where one block can cover every record) and 1.08 against 1.3
  (bins = 60). The first margin is narrow but holds.

## 7. Studies

The table is bitwise identical, so nothing a study reads moves: study moved: none.

## 8. Rollback

If equality fails on any fixture, keep the column loop. The time target missing alone ships the
change (it is exact) and records the measured gain. Run `python -m tests.docs_impact` on the PR
body; no user-facing text is expected to change.
