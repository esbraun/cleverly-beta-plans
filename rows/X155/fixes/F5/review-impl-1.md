# X155-F5 implementation review 1

Branch `claude/x155-f5` @ 9143fa83 (one commit on origin/main bcf54f01). Reviewed from exported
trees `/tmp/f5r` (branch) and `/tmp/f5m` (main); `cleverly.__file__` confirmed in each.

## Verdict: merge

The fix is exact and does what the finding asks. I found no blocker or major issue. The minor
items and nits below can be fixed before merge or left as follow-ups.

## What I checked

1. **Exactness, unit level.** A differential harness (`/tmp/claude-0/f5/unit.py`) ran 40 random
   histories on both trees. They had 0-5 categorical columns over value pairs {0,1}, {0,2},
   {-1,3}, {0,-0.0}, {-0.0,1} and constant columns, 0-2 continuous columns, random training
   masks, and n from 5 to 400. Each history was evaluated at the training state, at a state with
   unseen categorical values (7.0), and at the negated history. For the default and the `Linear`
   dictionaries, `evaluate`, `low_columns`, `_codes` (codes and known) and `n_columns` matched on
   all 760 arrays, bit for bit and including the sign bit.
   - On ties and `-0.0`: main stored `-0.0` inside its level tuples (the new test's failure on
     main shows `(0.0, 1.0, -0.0)`). Its dict lookup treated `-0.0 == 0.0`. The branch's `+ 0.0`
     normalisation gives the same codes. Structured-view `np.unique(axis=0)` sorts
     lexicographically with float semantics, which matches the Python tuple sort.
   - No categorical columns: `levels` has shape `(1, 0)`, so `len` is 1, as `((),)` was, and
     `_codes` returns early.
   - NaN: the two trees would differ on NaN, but no NaN can reach these histories. The point data
     is validated, and `LongitudinalData.covariate_history` applies `nan_to_num`.
2. **Exactness, end to end.** `/tmp/claude-0/f5/harness.py` ran these fits with fixed seeds on
   both trees:
   - point ATE with the default dictionary and with appendix tuning (one continuous covariate
     plus binary covariates, including a {0,2} column with `-0.0` and a {-1,3} column)
   - declared `Linear`, with default and appendix tuning
   - an all-categorical history, default and appendix
   - a saturated `Tensor(Indicators, Indicators)`
   - no categorical columns, appendix
   - two-policy and one-policy MTP dose fits with binary covariates, default and appendix
   - the longitudinal NESTED3 contrast with appendix tuning
   - the `make_longitudinal` panel contrast with the default dictionary and with
     `Linear` + appendix

   I collected 2,725 arrays: psi, SE, inference, every stage's alpha and alpha_star, the
   evaluated direct representers at every state, the fluctuation traces, and every numeric field
   of `stacks` and `repeats`. All were identical (`np.array_equal`). Two NESTED3 default-dictionary
   cells raised the same `DataError` (no minimum-distance solution) on both trees. That is
   pre-existing and unrelated to this change. "study moved: none" holds.
3. **Readers.** In src, only `_codes` reads `StageDictionary.levels`, and only `fit_dictionary`
   reads `len(levels)`. `knots` is read by `evaluate`, `low_columns` and the T-DENSE test's
   `dataclasses.replace`. `column_values` is read only by `low_columns`. Diagnostics read
   `terms` and `n_columns`, which are unchanged. Persistence and serialize do not touch
   dictionaries. Nothing compares or hashes a `StageDictionary` or a `DirectRepresenter`. These
   types were already unhashable and not comparable by value whenever `knots` was non-empty.
   - Pickle round-trip: `test_the_stored_representer_reproduces_its_arrays` and
     `tests/unit/test_riesz_persistence.py` pass.
   - Test runs on the branch:
     - `test_riesz_direct.py` + `test_riesz_persistence.py`: 127 passed.
     - `test_riesz_longitudinal.py`, `test_riesz_nested.py` and `test_riesz_refusals.py`, with
       `-k "direct or dictionary or population or appendix"`: 19 passed.
     - ruff, ruff format and mypy on the changed files are clean.
4. **Memory.**
   - The R0 record `/tmp/audit-X155/ladder-direct-linear-f5/riesz-R0/record.json` names
     `cleverly_commit` 9143fa83 and peak_rss 1.75e9 B (1.63 GiB), against 1.19 GB for the
     analytic route. The claim is plausible.
   - My tracemalloc run: `fit_dictionary` on one fold of 27,000 rows x 230 binary columns, with a
     `Linear` dictionary. Main holds 200.5 MB (peak 302 MB). The branch holds 0.5 MB (peak 51 MB,
     the transient `train` copy).
   - For the default dictionary on the same fold, the branch holds 51 MB, the `L x k` array.
   - Vectorised `_codes` takes 0.5 s on main's data, against 6.1 s for main's dict lookup.
5. **Tests.** I ran both new tests against main's src. Both fail:
   - the first at `isinstance(dictionary.levels, np.ndarray)`
   - the second at `.levels.shape`
6. **Rules.** The change adds no compatibility shim and no pickle backfill. The renamed type and
   the new field are documented under `Parameters` (numpydoc), as
   `.claude/rules/docstrings.md` requires for a frozen dataclass.

## Findings

### minor: the memory test does not measure the memory the finding was about
`tests/unit/test_riesz_direct.py:1629-1652` (`test_a_declared_dictionary_holds_no_joint_levels`)
- **Failure:** `held` adds up only `knots` and `column_values`, so the `< history.nbytes / 20`
  bound cannot see the joint levels. The test fails on main only because `levels` is a tuple,
  through `.shape`. A regression to boxed tuples or object storage in some other field would pass.
  The docstring's "about 20 MB of Python tuples" is never measured.
- **Fix:** wrap `fit_dictionary` in `tracemalloc` and assert that the retained size is below a
  bound, for example less than 1/10 of `history.nbytes`. Alternatively, use `pickle.dumps` length
  as a deterministic proxy. That gives a witness for the defect itself, not for one
  representation of it.

### minor: each fold still keeps an `n_train`-sized copy of every continuous column for a declared dictionary
`src/cleverly/riesz/dictionary.py:448` (`knots = tuple(np.sort(train[:, c]) ...)`, built before
the `dictionary is not None` branch)
- **Failure:** a declared dictionary reads `knots` only in `low_columns`, which runs under appendix
  tuning. Even so, each fold stores the sorted training values of every continuous column, and
  the stored `DirectRepresenter` keeps them inside the result and in a saved result.
  - At the R0 cell (70 continuous columns, 80k training rows, 5 folds) that is about
    70 x 80,000 x 8 B x 5 = 224 MB, roughly four copies of the 57 MB design.
  - That accounts for most of the 0.44 GB gap between the measured 1.63 GB and the analytic 1.19
    GB.
  - The finding did not name this copy, and main has it too, so it does not block the merge.
- **Fix (follow-up):** low_columns needs only `low_size` ECDF columns. For a declared dictionary,
  either store a fixed quantile grid, or compute `knots` lazily from the fold rows when the
  appendix start needs them. Alternatively, record this copy in the X155 evidence as a known
  remaining per-fold copy.

### minor: the disposition's "size R-D4 from their count before building anything else" is not done
`src/cleverly/riesz/dictionary.py:464-465`, `direct.py:240`, `longitudinal.py:273`
- **Failure:** when a default-dictionary fit will be refused by R-D4, it still builds the full
  `(L, k)` level array. In my run the `np.unique` peak was about 5x the categorical block. It also
  builds `Indicators(CELLS, tuple(range(L)))` of L Python ints on the first fold, and only then
  refuses. This is transient, and far smaller than before, so it is not a blocker. The PR body
  does not say that this part of the disposition was dropped.
- **Fix:** before building the sieve, compute `default_columns(len(positions), L, terms)` from
  `L = levels.shape[0]` and refuse there. Or state in the PR body that the refusal still follows
  the level build, and why that is acceptable.

### nit: the field docstring narrates the change history
`src/cleverly/riesz/dictionary.py:297-302`
- The `levels` entry says "An array, not Python tuples, so a fold ... (X155-F5)". That is
  rationale against a former implementation. The docstring should describe the current field.
  Row and finding tags do appear in src comments elsewhere (for example `X151-F12` and
  `X168-F6`).
- **Fix:** move the rationale to a `#` comment at the `np.unique` call, or drop it.

### nit: `column_values` sits after `n_train`, away from its companion fields
`src/cleverly/riesz/dictionary.py:308-320`
- The field is placed after `n_train`, so it is separated from `knots` and `levels`, the fields
  it parallels.
- **Fix:** move it next to `levels`. Callers pass it positionally, so the three constructor calls
  in `fit_dictionary` would need updating. Cosmetic only.
