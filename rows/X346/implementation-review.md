**Verdict: merge after fixes.** Counts: 0 blocker, 1 major, 6 minor, 1 nit.

Reviewed `581e1a3a...d28908bc0` (part A). Python 3.13.14, pandas 3.1.1, polars 2.1.0, pyarrow 26.0.1, numpy 2.5.4.
No other version was run; compatibility with older ones was read from the code only.

## Verified, no finding

- **Plan.** Part A steps 1 to 6 are built, with test 5 and the frame edits of test 6. Nothing outside part A changed.
- **Sharing.** For all 253 sweep kinds, every array and pandas frame reachable from the result (closures included) was compared by
  shared memory with every pandas frame that was read. The only sharing found is finding 2. On main 197 kinds share.
- **Writable arrays.** No container of the 253 kinds holds one. By reading, each `with_*`, `from_*` and `subset` path copies or builds a new array.
- **`own_frame`.** Values survive for pandas (nullable, sparse, categorical, tz-aware, string, object, period, interval, Arrow-backed),
  polars (list, struct, categorical, enum, decimal, duration, array, null, binary, object) and Arrow tables with a dictionary column.
- **Writes in the library.** A syntax-tree scan of `src` for in-place operations on aliases, then a reading of each candidate that
  names container data: none writes to a container array. Mutating learners give the same estimates as main and leave the covariates
  alone on in-sample `TMLE`, `DRTMLE` and `CTMLE`, on `ContinuousSurvivalTMLE` (treatment, hazard and censoring learners), and with a
  mutating `working_basis` of the adaptive TMLE. The paths that skip `owned` index by mask or rows first, so they get a copy.
- **The sweep assertion is not vacuous.** With `freeze_arrays` dropped from `TwoPhaseRecord`, `tmle_two_phase` fails on it.
  `HOLD_NO_DATA` is checked both ways.
- **Mutations.** 19 single mutations against `test_data_ownership.py`: 9 fail it. The sweep catches a tenth (`TwoPhaseRecord`). Two of the
  other nine are finding 3. The other seven touch a copy that a later step repeats (cluster codes, unit ids, exact-time treatment,
  weights, `treatment_delta`, the outcome, the node matrix), so no array is shared without them.
- **Numbers in the PR body.** 87 of 123 cases fail on main; 1.4807 becomes -1.9414; the traced peak rises by 0.8 MB in sample and cross-fitted.
  Bit-for-bit equality over the 253 kinds was not re-run here.
- **Tests run.** About 60 modules in three runs that finished (known mechanisms, datasets, replicate weights, two-phase, case-control, longitudinal and exact-time data and
  engines, memory guards, caches, exposure ranking, Riesz): 3,836 passed, 5 failed (finding 1). A fourth run, of the plotting, joint, adaptive TMLE and structural modules,
  stopped at its time limit at 64%; the one failure up to there is the last section below.
- **Docs impact** passes, and a search of the waived pages for ownership and memory text contradicts no waiver. Ruff passes on the changed files, mypy on `frames.py`.
- **Cost**, 1,000,000 rows by 20 covariates, one thread, best of three:

  | step | main | branch |
  | --- | --- | --- |
  | `CausalData.from_frame`, pandas | 0.182 s, 194 MB peak | 0.195 s, 218 MB peak |
  | `LongitudinalData.from_frame`, pandas | 3.89 s, 476 MB peak | 3.82 s, 492 MB peak |
  | unused columns: pandas / polars / Arrow / Arrow-backed pandas | 0.085 / 0 / 0 / 0.001 s | 0.084 / 0.116 / 0.206 / 0.101 s |

## Findings

### 1. Major: five existing tests in three modules now fail

They pass on main. Each writes into a container, asserts that its array is writable, or compares it by identity. The PR would be red.

| test | why |
| --- | --- |
| `tests/unit/test_history_rows.py:209`, `test_outside_a_fit_a_block_written_in_place_is_filled` | asserts `data.time_varying[1]` is writable, then writes to it |
| `tests/unit/test_riesz_persistence.py:478`, `test_support_round_trip_and_mutation[False]` and `[True]` | writes to `original.history.observed`, which is now read-only |
| `tests/unit/test_rank_exposures_retention.py:1092`, `test_reading_a_fit_rebuilds_it_and_nothing_else_does` | `first.data.covariates[:] = 99.0` |
| `tests/unit/test_rank_exposures_retention.py:535`, `test_with_kept_fits_no_design_outlives_its_use` | line 481 skips the fit's own design by `ref() is not data.covariates`; the container holds a view, so it counts 1 |

The last is not a memory leak: the count stays at 1 for each of the three fits, which is that fit's own design.

**Fix:** assert the refusal, or build the changed container with `dataclasses.replace`. At line 481 compare with `np.shares_memory`, or with `data.covariates.base`.
Add the modules to "Shared tests edited". Only targeted modules were run here, so run the whole fast suite in a full checkout or CI before merge.

### 2. Minor: the frame given to `DRTMLE(evaluation=...)` is still the caller's

`src/cleverly/estimators/drtmle.py:814` keeps the frame, and each fit prepares it again. After `c.loc[c.A == 1, "Y"] = 50` on that frame,
`result.estimator.refit(result.data)` holds another `nuisance.companion.data.outcome`. A polars frame built from a NumPy array that is then edited does the same.
`psi` does not move. It is an estimator setting, so the plan leaves it to part B. But the kind table of `own_copy` there copies only a *pandas* frame, so a polars or Arrow companion
would stay shared ("anything else: itself").

**Fix:** name it in the PR body as left to part B, and have part B's `own_copy` send every dataframe through `own_frame`. Nothing else of this kind was found.

### 3. Minor: two copies that fix real sharing have no test

Both arrays are shared on main, and `test_data_ownership.py` still passes when the copy is dropped:

- `src/cleverly/data/causal_data.py:2487`, `_with_components`: `with_treatment` on a vector treatment;
- `src/cleverly/longitudinal/data.py:3095`, `with_events(..., cause_event=)` on data with several causes.

**Fix:** add both to `FROM_ARRAYS`.

### 4. Minor: a shortcut in the exposure ranking no longer applies

`src/cleverly/exposure_ranking.py:541` skips the byte check of a design when `data.covariates is not recorded` is false. The container now stores a view, so the test
is always true and the check runs again for every kept fit: 10 `store.add` calls against 5 on main, for 5 candidates. That is 0.08 s against 0.05 s at 200,000 rows, so the cost is small,
but the docstring at line 533 is no longer true. It is the only identity test of a container array found in `src`.

**Fix:** at line 1619, after `kept_data = replace(stripped, covariates=design)`, set `design = kept_data.covariates`.

### 5. Minor: docstrings and a reference page describe the old state

- `src/cleverly/exposure_ranking.py:567-571`: "writing to its design changes no stored column", "after the caller wrote to that fit's design". The write is refused.
- `src/cleverly/longitudinal/data.py:4135` and `:5549`: "a block written in place between calls is filled correctly". No ordinary write can do this now.
- `docs/technical-reference/nuisance-learners.md:52` and `owned` (`src/cleverly/learners/_fitting.py:732`) give only the shared longitudinal history as the read-only input that a learner
  gets a copy of. A point fit's covariates now take the same path. The docs-impact tool does not route this page.

**Fix:** one sentence each.

### 6. Minor: "it does not pin the caller's whole block in memory" is false for a sliced Arrow table

`src/cleverly/study.py:9833`. Pickling a pyarrow slice writes the whole buffers. `own_frame` on a 100-row slice of a table of 1,000,000 rows and four float columns returns
a table that holds 32 MB. Main held a reference to the same buffers, so this is now a second copy of them. pandas (Arrow-backed too) and polars slices are cut to size.

**Fix:** copy a pyarrow table through an IPC stream, which cuts slices, or limit the sentence to pandas and polars.

### 7. Minor: "against 238 on main" does not match the check that ships

`pr-body.md`, Evidence. `writable_arrays` over the same 253 kinds on main's source gives 251: every kind except the two of `HOLD_NO_DATA`.

**Fix:** write 251, or name the script and commit behind 238.

### 8. Nit: `_node_matrix` copies twice

`src/cleverly/data/known_mechanism.py:1256`. Each caller passes an array it has just built, so `np.asarray` is enough. `_retention` does need its copy, for the mapping form.

## Outside this change

`tests/unit/test_plotting_x106.py::test_a_refusal_dropped_from_the_check_is_caught` fails here and on main's source in the same environment.

## Remediation, 2026-12-28

| finding | answer |
| --- | --- |
| 1 | Fixed. The five tests now assert the refusal, use a loaded panel (whose arrays take a write), or compare shared memory. |
| 2 | Left to part B. [plan.md](plan.md), part B step 1, now sends every dataframe through `own_frame`. |
| 3 | Fixed: `with_treatment-vector` and `panel-with_events-causes` in `FROM_ARRAYS`. |
| 4 | Fixed as proposed. |
| 5 | Fixed in the five places. |
| 6 | Fixed: an Arrow table is copied through an IPC stream, with a test on a slice. |
| 7 | Fixed: the pull request body says 251. |
| 8 | Fixed. |
