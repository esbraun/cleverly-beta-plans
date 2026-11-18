# X106 part J1 implementation review

Stage: **implementation review** of the J1 code (SurvivalCTMLE candidate retention, an
equivalence change that must leave every output bitwise equal to main). Reviewed:
`git diff origin/main` on cleverly-tmle branch `claude/project-thread-csqt70`, code head
`b2f092b1` on `origin/main` `5d34744c`, i.e. `src/cleverly/longitudinal/collaborative.py` and the
new `tests/unit/test_survival_ctmle_retention.py`. While the review ran, the branch gained
`434e0f97` ("Document the selection record's work counts"), which adds four lines to
`docs/technical-reference/collaborative-tmle.md` and no code. That commit is covered by the
prose run below. Context read: `design-review.md` (findings 1 to 17), `comparison-plan.md` rev 1,
`handoff.md`. Reviewer: independent implementation review, 2026-11-18.

## Verdict

**MERGE AFTER FIXES.** The retention is bitwise equivalent in every configuration I could reach,
and the tests are real. One major finding remains. The mechanism caches still keep a row-sized
mask per cached fit, so what the fit retains still grows with the number of covariates, which
contradicts the memory claim that rev 2 will make. The fix is a few lines and moves no number.

Counts: **blocker 0, major 1, minor 5, nit 6.**

## How the checks were made

Every run used the branch venv with `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` at 1, `n` ≤ 1,500, and a scratch directory under `/tmp/claude-0/j1-ir` that
was deleted afterwards. The baseline arm ran with `PYTHONPATH=/home/user/wt-base/src`, and each
run printed `cleverly.__file__`.

| check | result |
| --- | --- |
| `.venv/bin/ruff check` and `ruff format --check` on both files | clean |
| `.venv/bin/mypy src/cleverly/longitudinal/collaborative.py` | no issues |
| `pytest tests/unit/test_survival_ctmle_retention.py tests/unit/test_survival_ctmle.py -n 4` | 81 passed, 63.7 s wall |
| `pytest tests/unit/test_estimator_contract.py -k Survival` | 1 passed |
| prose tests (`tests/unit -k prose`, after `434e0f97`) | 33 passed |
| numpydoc `validate` on `SurvivalSelection`, `_PathCounts`, `SurvivalSelection.summary`, enabled checks only | no enabled-check errors (PR03 order already fails on main and is not enabled) |
| **randomized retention check.** The shipped `_HazardSelector.path` was driven against the test's `_reference_path` through a stub selector whose `position()` returns scripted risks keyed on `(terms, move, n_steps, start)`, with a deterministic start token chained through restarts. Risks were drawn from {0.5, 1, 1, 2, 2, 3, NaN, +inf, -inf, 0..4}, pools of 0 to 3 moves each, 15,000 tables under `greedy_rule` and 15,000 under a last-minimum mutant rule | 0 mismatches of `(terms, move, n_steps, start)` per path position. `rebuilt == 0` on every `greedy_rule` table. The mutant rule rebuilt on 6,944 tables and still matched. No assertion fired (`n_steps == steps[0]`, `key in risks`, `visited == keys`). At most 2 live positions at a `visit` under `greedy_rule`, and 3 under the mutant |
| end-to-end digests at both arms (estimates, fits, selection without the two new fields, fit_warnings, result summary, record summaries without "Solves", all warning texts) on a law with no censoring (`censoring_names == ()`), and on `_heavy_censoring` with outer `n_folds=2`, so that each cached fit holds two predicted-row masks | equal at both arms (`51fb968e…`, `e9c24dab…`) |
| existing harness logs at `b2f092b1` (`evidence/2026-11-15/witnesses-b2f092b1.log`, `replay-b2f092b1.log`): W1 to W9 including W3c, W7 on the separation law, and 7 study replays including glower, binarized and s2 | equal at both arms (read, not rerun) |
| residual mechanism cache after `run_selection(selector, [1, 2, 3])` on `_heavy_censoring` (n = 1,500, T = 3, p = 4) | 95 g1 and 166 g2 entries, 401 KB in total, of which 261 are distinct n-byte masks that all equal "every row". Main's g2 predictions alone would be 12.0 MB |

## Equivalence: what was checked and holds

- **Visit order and acceptance.** An accepted move is handed to `visit` in the first `score` call
  of the next pass. It is keyed `(accepted[:-1], accepted[-1], n_steps)` with the n_steps of the
  pass that scored it, because `greedy_rule` increments `steps` only on a pass that accepts
  nothing. When the rule ends right after an acceptance, the last position is accepted after the
  rule returns (`collaborative.py:1321-1322`). `len(accepted) == len(visited)` replaces
  `accepted not in accepted_at`, which is equivalent because `accepted` only grows.
  `assert visited == keys` (`:1324`) held on every table.
- **Retention and ties.** The incumbent is replaced only on a strict `_finite(...) <`, so the kept
  position is the first minimum in try order. That is the `np.argmin` of the `_finite`-mapped
  risks in `greedy_rule`, including NaN and ±inf, which both map to `+inf`, and all-infinite
  passes. Only a turn's best can be accepted or forced, so under `greedy_rule` nothing is rebuilt.
- **Restarts and starts.** The start is replaced only when `n_steps` changes, and it is read from
  `kept[latest[0]]`. That is the latest accepted position, or the origin before any move, which
  matches main's `accepted_at[accepted] if accepted else cache[origin]`. The accept runs before
  the start is replaced, and the release of finished turns runs after the build, so the
  position the start is read from is always still held. `build` asserts that it uses the current
  pass's start (`:1260`).
- **Rebuild purity.** A rebuild uses the same terms, move, start and weights. `position()` is pure
  (design review, "Purity of the rebuild"). Byte equality of every array of a rebuilt position
  against the reference is tested under the last-minimum rule, with a rebuilt `n_steps > 0`
  position (`test_a_rule_the_retention_does_not_follow_gets_rebuilt_positions`).
- **Caches that hold fits only.** `treatment()` and `retention()` predict from the cached fits
  with the same design slices, `_predict` calls and assignment order as main. The M0 share is
  computed once and stored. ALL_CENSORED nodes are written per split before the fitted nodes,
  which are disjoint from them. A split with no fitted node keeps its ALL_CENSORED entries
  (`:893`). With no censoring columns, `parts` is empty and retention is all ones (digest
  above). `evaluate_at_observed` is now read at prediction time instead of fit time. That is
  equivalent because the constructor is the only place that sets it.
- **Folds first.** The `_g1` and `_g2` caches are keyed by branch, solves are pure, and no RNG
  is drawn, so running the folds before the full path moves nothing. The per-index CV
  accumulation runs in the same fold order and the same index order. `held` comes from index 0
  as before.
- **Double-counted warning.** `unfitted` is stored once per `(arm, horizon)` and added once per
  plan (`:2131`), which keeps main's per-regimen double count. The new unit test fails if the
  count drops to once per arm.
- **Non-finite CV risk.** The same `LongitudinalError` and message, raised for the first plan of
  the arm. The full-data path is now skipped before the raise, and no warning or exception sits
  inside the search that this could drop (design review, "Folds before the full path").
- **Callers.** No caller outside the module and its tests uses `_pairs`, `_g1`, `_g2`, `path` or
  `cross_validate` (grep of `src/` and `tests/`). The existing tests that call `path()` without
  `visit`, or `mechanisms.candidate(...)` (`test_survival_ctmle.py:346, 531, 555, 654, 691, 758,
  908`), use values only and pass. `SurvivalSelection` is `"argument"` in the estimator
  contract, and that test passes. Plotting reads only existing fields. Pickle and `serialize`
  round trips pass (`test_check_10_the_fit_is_deterministic_and_round_trips`).

## Design-review findings, code side

| # | status |
| --- | --- |
| 1 natural ties | resolved in the unit tests: the tie and restart law, plus the mutation on the instrument law (see minor 4 for one gap) |
| 2 W7 on a separation law | resolved: `test_regimens_on_one_arm_count_its_unconverged_fits_once_each` asserts `0 < c2 < c3` |
| 3 growth in p and nodes | positions resolved (O(1) in p). Mechanism-cache masks are not: major 1 |
| 4 all-censored node | resolved: a crafted training mask in the reference-mechanism test, asserted reached |
| 5 bound derivation and loop-variable leak | resolved: the leak is gone with `visit`, and the test writes the bound as a sum |
| 6 a rule mutant that rebuilds | resolved, with a rebuilt position at `n_steps > 0` |
| 11 strict counts | resolved: `KeyError` on a missing branch, length asserted |
| 14 unscored key | resolved as an `assert` (nit 1) |
| 15 planning ids in source | resolved in source. One commit message still carries one (nit 6) |
| 16 naming and typing | resolved: `_PathCounts`, and a typed `_selection_record` in place of `**fields` |
| 17 tie source | resolved in the `path` docstring |
| 7, 8, 9, 10, 12, 13 | plan or harness side, for rev 2. The harness now hashes statuses and summaries, and the "Solves" row is tested in code but still undeclared in the plan |

## Findings

### 1. Major. Each cached fit keeps its own row-sized mask, so retention still grows with p

`_splits` builds fresh `everyone` and outer-fold `predict` arrays on every call
(`collaborative.py:792-803`), and every `_TreatmentFits` and `_RetentionFits` stores them
(`:839, :844, :893, :907`). Measured on `_heavy_censoring`, 261 cache entries held 261 distinct
n-byte masks that all equal "every row". The total is O(branches × reached term sets × n) bytes,
times the number of outer folds on the full branch. Reached term sets grow roughly as p²/2 per
mechanism. At p = 30, n = 100k and the default 5 selection folds, that is about 6 branches ×
~1,000 entries × 100 KB, roughly 0.6 GB, and about 1.2 GB with `n_folds=3`. This is 8·T·L times
smaller than main's predictions, so it is not an OOM. It does contradict the handoff's "a fit holds
at most 4 + (finished keys) positions, independent of p" if rev 2 states that as the fit's memory,
and finding 3 is about exactly this growth. `test_the_mechanism_cache_holds_fits_not_rows`
asserts one mask per part, so it accepts the duplication.

Required fix (bitwise neutral): share the masks. Either memoize `_splits` per branch in
`_Mechanisms`, which the caches already assume because they key on branch alone, or store a
fold index and `None` for "every row" and build the mask at prediction time. Then have the test
assert that the masks are shared, for example that the distinct mask ids across all entries
number at most the splits per branch. If the masks stay per entry, rev 2 must state the residual
as O(branches × term sets × n) bytes, with the wide cell measuring it.

### 2. Minor. Every candidate build now re-predicts g1 and g2

`candidate()` calls `treatment()` and `retention()`, which now predict from fits on every call.
The g2 prediction costs `n_levels × fitted nodes` logistic predictions, each with a
`_g2_design` build, for every scored position. Main paid this once per term set. The handoff
records about 6% at 100k (86.6 s against 81.6 s, single runs) and 142.4 s against 138.7 s on S1,
so this is inside the 1.15 limit but is the change's whole time cost. No fix is required for
merge. The acceptance cells must measure it on the final head, not the prototype, and the
`_Mechanisms` docstring should name the cost, which it now attributes only to the cumulative
products. A one-entry memo of the last g2 key per branch would recover most of it, because
consecutive builds in a pass share the g2 set across all g1 moves.

### 3. Minor. Two new tests repeat full fits that the suite already runs (about 60 s CPU)

`test_fit_refits_reproduce_the_counts` (29.9 s) runs two instrument fits only to compare counts.
`test_check_10_the_fit_is_deterministic_and_round_trips` already runs the same two fits, on the
same law and learner, with `n_jobs` 1 and 2. `test_a_fit_keeps_at_most_the_positions_its_path_can_read`
(29.8 s) runs `run_selection` twice over two horizons. Fix: move the count equality into
check_10, which also adds the `n_jobs` dimension, and drop the separate test. Consider one
horizon with `keys = 2` for the bound test, or share the reference run with a module fixture.

### 4. Minor. The tie witness does not show the tie inside one pass

`test_the_witness_law_ties_and_restarts` asserts that some path risk repeats and that some
position has `n_steps > 0`. Accepted positions can repeat a risk without a tied pass. The
mutation test proves a tie inside a pass indirectly, through `rebuilt > 0`. Design finding 1
asked for the tied risks of one pass to be bitwise equal, and for the first tied move in try
order to be the accepted one. Fix: record the `(accepted, n_steps)` turn risks through a spy on
`score` or `position`, and assert both on one tied pass.

### 5. Minor. The missing-count error test can pass for the wrong reason

`test_a_missing_path_count_is_an_error` expects any `KeyError` after it stubs `cross_validate`
with a hard-coded length of 10. Any other `KeyError` on the way, or a change of pool size, would
still pass or would fail obscurely. Fix: `pytest.raises(KeyError, match="cv1")`, with the risk
length taken from `sum(map(len, selector.pools)) + 1`.

### 6. Minor. The reference-mechanism test never sets `evaluate_at_observed`

The flag now acts at prediction time instead of fit time. Only the mutation-hook test
(`test_survival_ctmle.py:310`) exercises it, and that test checks only that the output differs.
Fix: also run the reference-mechanism comparison with a `_Mechanisms(...,
evaluate_at_observed=True)` instance, a cheap loop over the same branches.

### 7. Nit. The safety checks are bare `assert`s

`assert key in risks` (`:1274`) replaces main's implicit `KeyError` for an unscored key. Under
`python -O` it disappears, and an unscored key would then be built silently. A `raise
AssertionError` or `RuntimeError` keeps the check under `-O`. Optional for the other two
invariants.

### 8. Nit. mypy on the new test file

`got` is first a `_Treatment` and then a `_Retention` (`test_survival_ctmle_retention.py:433, 440`),
which gives 4 mypy errors. Tests are outside mypy's `files`, so CI does not fail, but separate
names cost nothing.

### 9. Nit. Records of regimens on one arm now share their arrays

`replace(record, arm=plan.label)` (`:2134`) gives two regimens on one arm the same
`train_loss`, `train_penalty` and `train_risk` arrays. Main built separate arrays per regimen
(`cv_risk` was already shared through `np.asarray`). Values are equal and the dataclass is
frozen. Only an in-place write by a user could tell the difference. Note it in rev 2, or copy
the three arrays.

### 10. Nit. The "Solves" header row is terse for a summary reader

The row reads `Solves: 1529, 388 on full data`. "Targeting solves" or "Hazard solves" names what
is counted. Keep the test in step. The row itself is an output change that the plan must
declare (design finding 8).

### 11. Nit. The `path` docstring has no Parameters entry for `visit`

The method is private, so numpydoc does not gate it. The behaviour is described in prose. A short
Parameters section for `visit` would make the callback contract, `(index, position)` in path
order and released unless kept, easier to find.

### 12. Nit. A planning id in a commit message

Commit `781f9bbf` is titled "... (X106 J1 prototype)". Source is clean. Squash or reword before
the PR, or keep the id in the PR body only.

## Counts

blocker 0, major 1, minor 5, nit 6.
