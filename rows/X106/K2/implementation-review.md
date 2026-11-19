# X106 part K2 implementation review

Reviewed: K2a `git diff 70ccd44 075ac8b` (`af93f88 Read each row's observed-arm column in one pass
in the C-TMLE search (X106 K2a)`, `075ac8b Give the K2a work guard a positive control and the
derivative and OAT sites`) and K2b `git diff 075ac8b ae7de2b` (`ae7de2b Report the C-TMLE search's
candidates, mechanism fits and solves per branch (X106 K2b)`), against comparison-plan.md rev 2
(K2a and K2b sections) and design-review.md (reviews 1 and 2; findings 14 to 17 carried into
implementation). Worktrees: baseline `/tmp/claude-0/wtk2/base` (`70ccd44`), K2a
`/tmp/claude-0/wtk2/k2a`, K2b `/tmp/claude-0/wtk2/k2b`, each imported through its own
`PYTHONPATH`. Python 3.13.14, NumPy 2.5.4, five thread variables at 1. Opus implementation review,
2026-11-18. No repository file was changed; scratch scripts only.

## Verdict

| subpart | verdict | conditions |
| --- | --- | --- |
| K2a observed-arm columns | **MERGE AFTER FIXES** | No code change. Fix the harness (findings 1 and 2) before the plan's untimed bitwise cells and timed pairs are run, since one planned cell cannot run as written |
| K2b search counts | **MERGE AFTER FIXES** | Findings 3 to 6 (one vacuous test, sum-only wrappers, the repeats statement, the `candidates` name); nits 7 to 10 optional |

The code of both subparts is correct: every count I checked matches an independent per-branch
count, and every output is bitwise the baseline on 15 configurations.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 (harness, not code) |
| minor | 5 |
| nit | 4 |

## What was checked

### K2a

- **Scope.** `Propensity.columns_for` (20 lines) and three call sites: `_derivative_nuisances`
  (`ctmle.py:3551`), `_outcome_adaptive_nuisances` (3665) and `_Selector._fluctuate` (4863). No
  other `column_for` caller changed. The derivative site gained `dtype=int` implicitly
  (`columns_for` always returns int64); the old site had no dtype, which is int64 for any
  non-empty treatment, as the plan says.
- **Equivalence by reasoning.** `columns_for` iterates arms last to first, so the first matching
  arm wins; `values == self.arms[j]` compares float64 with a Python float, which is the same
  double comparison `level == float(arm)` makes; NaN matches nothing and `-0.0 == 0.0` in both.
  The `KeyError` takes the first unmatched element in C order, which is input order for the 1-D
  inputs every caller passes, and formats `float(np.float64)` with `!r` exactly as `column_for`
  does. The gather and reduction downstream are unchanged calls on identical int64 indices.
- **Equivalence by fuzz** (scratch `adv.py`, K2a import): 10,836 comparisons of `columns_for`
  against the verbatim comprehension, including the result dtype and the exception type and text.
  Arm tuples: two-arm both orders, `(1,0,2)`, `(2,0,1)`, duplicated `(1,0,1)`, `(-0.0, 1)`,
  `(0, 0.5, 1e300, -3.25)`, a NaN arm, an inf arm. Levels: random draws of length 0 to 7 from
  `{0, -0, 1, 2, 0.5, 1e300, -3.25, ±inf, NaN, 3, nextafter(1, 2)}` as float64 arrays, float32
  arrays (with overflow to inf), lists and tuples, plus int64, int8, uint8 and bool arrays. Zero
  mismatches.
- **Bitwise fits.** `child.py` digests (every estimate's psi, variance, curve and inference; every
  `CTMLESelection` field except K2b's three; the selected propensity and targeting outcome) at
  n = 2,000 on base, K2a and K2b: greedy, greedy with `patience=1`, ordered (logistic), ordered
  (`partial_correlation`), discrete, lasso `(0.1, 0.01)`, lasso default grid, learners,
  derivative, OAT shared, OAT per-arm, three-arm greedy, three-arm greedy with patience, greedy
  with `penalty=False`, and greedy with weights and 10% missing outcomes (after the harness fix in
  finding 1). All 15 digests are identical across the three arms.
- **Unit witnesses against the plan.** All present: equality on two and three arms, unsorted
  arms, float and int levels, empty, `-0.0`; the `KeyError` for `3.0` and NaN with the first
  unmatched level in input order (`[0, bad, 1, 5]`); the sorted-position and last-match mutation
  controls on `(1,0,2)` and `(1,0,1)`; the three-arm weighted `_fluctuate` treatment risk against
  the verbatim formula.
- **Review-2 finding 14: handled.** `test_the_guard_sees_a_per_row_lookup` swaps the verbatim
  comprehension in for `columns_for` and requires at least n counted calls, for greedy, derivative
  and OAT (shared). I also ran the K2a test file against the baseline source (copied out of the
  worktree, because the repository's conftest refuses a mixed import): the guard fails with
  19,000 (greedy), 1,000 (derivative) and 1,000 (OAT) calls, so it has teeth at all three sites,
  and the treatment-risk test passes there as it should.
- `pytest tests/unit/test_ctmle_search_speed.py`: 15 passed on K2a and on K2b.

### K2b

- **Count sites.** `candidates` at the top of `_Selector._fluctuate`; `target_solves` at the top
  of `_Selector.target`, whose only callers are `_fluctuate` and the logistic preorder;
  `mechanism_fits` at the top of `_fit_propensity_with` (callers: `propensity` after its cache
  check, the learners branch after its cache check, the logistic preorder, uncached) and `+count`
  in `_lasso_propensities` after its all-keys cache check. `PropensityArrays` entries go through
  `_array_propensity` and are not counted. The lasso final step calls `_fluctuate` on the
  analysis selector, so it counts on the analysis branch, as documented. `solve_submodel` has no
  caller in `ctmle.py` outside `target`.
- **Isolation.** One `_Selector` per draw (`ctmle.py:2795`, inside `CTMLE._nuisances`, which runs
  once per draw). Fold selectors are built fresh by `_fold_selector` (a new `_Selector`, not a
  copy), each with its own `_SearchWork`; the analysis selector holds references in `fold_work`,
  appended once per fold in `cross_validate` and once as a batch in `_cross_validate_patient`.
  Neither is called twice on one selector, and no other code constructs a `_Selector`. Counters
  cannot be shared or leak across branches or draws.
- **Per-branch counts against independent counters** (scratch `perbranch.py`): a wrapper on
  `_Selector.__init__` records creation order (analysis first, then folds in order); per-instance
  counters on `_fluctuate`, on `_fit_propensity_with`, on `ctmle.solve_submodel` attributed by a
  frame walk to the calling selector, and on `penalty_path` counted once per (selector, tag) times
  `len(lambdas)`. All three tuples match exactly on 13 configurations: greedy, greedy patience,
  ordered logistic, ordered logistic patience, lasso default grid (final step taken, `final=100`),
  lasso four penalties with and without patience (final step taken), lasso `cross_fit=False`,
  discrete, learners with two learners and one `PropensityArrays` entry, learners patience,
  three-arm greedy and three-arm lasso.
- **Not stored on results.** `_SearchWork` and `_Selector` are not reachable from the result;
  `counts()` returns plain `int` tuples. `serialize.dumps`/`loads` and `pickle` round-trip the new
  fields (checked on a `repeats=2` fit). `tests/unit/test_serialization.py` passes, including the
  memo walk.
- **Summary.** The "Search work" header row renders (`114 candidates, 66 mechanism fits, 114
  solves; 21 candidates on the analysis sample`) and is skipped when the fields are empty.
- **Docstrings.** The three fields are documented under `Parameters` in numpydoc form, and their
  content matches the code except the points in findings 5, 7 and 8.
- **Tests run on K2b** (`-n 4 --dist loadgroup`): `test_ctmle_search_counts.py`,
  `test_ctmle_search_speed.py` (24 passed); `test_summary_contract.py`, `test_summary_coverage.py`,
  `test_diagnostic_summary_stability.py`, `test_summary_and_message_accuracy.py`,
  `test_serialization.py`, `test_ctmle.py`, `test_ctmle_multi_arm_selector.py`,
  `test_ctmle_candidate_sequences.py`, `test_documentation_api.py` (3,925 passed, 1 skipped);
  `test_documentation_prose.py` (25 passed). `ruff check`, `ruff format --check` and `mypy` on the
  changed files: clean.
- **Review-2 finding 15: handled.** The lasso witness counts cache-miss calls of
  `_lasso_propensities` times `len(lambdas)`, the first of the two forms the review allowed.

## Findings

### 1. (major, harness; gates the evidence, not the code) The weights-and-missing-outcome cell cannot run

`child.py ... greedy:weights_missing 2000` fails on all three arms with `DataError: Y has 192
missing value(s) but no missingness indicator was supplied`. Adding `delta=` then fails with
`CapabilityError`: the selector strategies refuse cross-fitted arm-indexed estimands with missing
outcomes (X51). So the plan's untimed bitwise cell "greedy with sampling weights and 10% missing
outcomes" would fail identically on both arms, or be dropped, and `bitwise.log` and
`results.jsonl` are still empty, so nobody has seen this yet.

Evidence: with `frame["R"] = frame["Y"].notna().astype(int)`, `fit_kw["delta"] = "R"` and
`kw["cross_fit"] = False` for that case (scratch `child_wm.py`), the cell runs and the digest is
`dffa075d...` on base, K2a and K2b.

Required fix: make that change in `evidence/2026-11-18/child.py` and state in the evidence that
the cell is in-sample because of the X51 refusal.

### 2. (minor, harness) Review-2 finding 17 is half handled

`child.py` now asserts the selection record and `single.nuisance` for the selector strategies.
It still reads `getattr(nuisance, "targeting_outcome", None)` and skips that component when it
is missing, and the field loop skips any single result whose `extra["ctmle"]` is absent while the
assertion checks only the first record found (`selection = selection or ...`).

Required fix: for the selector strategies, assert `targeting_outcome` is present and assert a
`CTMLESelection` on every single result, so a renamed attribute fails the run.

### 3. (minor, K2b test) `test_counts_change_no_other_output` cannot fail

It compares a record with `dataclasses.replace(record, candidates=(), ...)`. `replace` copies
every other field object unchanged, so `a is b` holds for each by construction, whatever the
counters did to the fit. The real witness, "the digest of every K2a bitwise cell is unchanged by
K2b", lives in the harness (and holds: see What was checked).

Required fix: delete the test, or replace it with something that can fail (for example, a fit
with the three increments patched to no-ops compared field by field with a normal fit).

### 4. (minor, K2b test) The wrappers compare sums over branches, not each branch

The plan asks for "every branch against independent wrappers". The tests assert
`sum(record) == wrapper` (plus `len == 1 + n_folds` in one test, the analysis-branch hand count,
and `target_solves == candidates` per branch for greedy). A mutant `counts()` that reverses the
fold branches passes all 9 tests in `test_ctmle_search_counts.py` (scratch conftest mutation run;
a mutant moving solves from one fold to another is caught, by the per-branch greedy and preorder
equalities only).

Required fix: key the wrappers by selector instance, in construction order (wrap
`_Selector.__init__`; attribute `solve_submodel` by the calling selector, or count
`_fluctuate` per instance for candidates), and compare the tuples. `perbranch.py` shows this works
and matches on every configuration above.

### 5. (minor, K2b docs) Under `repeats` the record and its counts describe the first draw only

The plan says "Under `repeats`, each draw's record carries its own counts". There is no per-draw
record: `tmle.py:3263-3268` keeps `extra` from draw 0 only, and `RepeatFit` has no `extra`. On a
`repeats=2` greedy fit the `solve_submodel` wrapper saw 204 search solves; the record (and its
summary row) reports 114. Nothing in the field docstrings or the technical reference says the
counts are one draw's, so a reader of "Search work" undercounts the fit's work by a factor of R.

Required fix: say in the three field docstrings, or once in the class docstring, and in the
technical-reference paragraph that under `repeats` the record, its counts included, describes the
first draw. Correct the plan's sentence in the next revision.

### 6. (minor, K2b naming) `candidates` now means three different things

`CTMLE(candidates=...)` is the discrete strategy's declared covariate sets; the summary's
"Candidates: 5" row and `CTMLESelection.__repr__` (`candidates=5`) are the path length; the new
field `CTMLESelection.candidates` and the new summary row ("114 candidates") are fluctuations
scored per branch. The summary now prints "Candidates: 5" and "Search work: 114 candidates ... 21
candidates on the analysis sample" side by side. The plan chose the name, but the collision shows
only once rendered.

Required fix: rename the field and its summary word to something the record does not already use
(for example `fluctuations`, "114 fluctuations"; the repository keeps no compatibility, so this
costs one rename in code, test, docs and the plan). If the name stays, at least change the summary
wording so the two rows do not use the same noun for different quantities.

### 7. (nit, K2b docs) The patience caveat omits the logistic preorder

The technical reference says the counts under `patience` pass the stop "for `lasso` and
`learners`". The logistic preorder also fits and solves every one-covariate model before position
0: ordered-logistic with `patience=1` stops at position 1 with `mechanism_fits` 6 per branch (4
preorder fits, the intercept, one candidate). The `mechanism_fits` and `target_solves` docstrings
say nothing about patience. Add the preorder to the sentence, and the patience clause to the two
docstrings.

### 8. (nit, K2b code) The comment on the `mechanism_fits` increment is not true of every caller

`_fit_propensity_with` says "Every caller caches the result per branch, so each call is one
mechanism." The logistic preorder does not cache. The count is still right because `_ordering`
runs once per branch. Reword, for example "Each caller fits a mechanism once per branch (the
covariate-set and learner paths cache it; the preorder runs once)".

### 9. (nit, K2b test) The summary row is not pinned

The plan says "Summary text pinned in one test". The test checks `"Search work:"` and the total
candidate count only; swapping the mechanism-fit and solve numbers, or printing a fold's count as
the analysis sample's, passes. Compare the whole row text built from the record's tuples.

### 10. (nit, K2b test) Two small gaps in the strategy tests

The lasso test does not assert `candidates == target_solves` per branch, so the final step's
candidates are witnessed only through the solve sum. The learners test leaves the
unordered-candidates `UserWarning` unfiltered (the one warning in the file's run). Add the
equality, and expect or filter the warning.

## Housekeeping

- Evidence still to produce: `bitwise.log` and `results.jsonl` are empty, and review 2's
  finding 6 residual (`environment.json` with the pilot) is open. These are not part of this code
  review, but finding 1 must be fixed before that run.
- Commit messages carry the attribution lines.
- Scratch scripts: `/tmp/claude-0/-home-user/a3b8bbaa-c12f-5420-b21b-baefa82363c9/scratchpad/`
  (`adv.py`, `perbranch.py`, `rep.py`, `bw/`, `child_wm.py`, `gt/`).

## Remediation (implementer, 2026-11-18)

- 1 (major, harness): `child.py`'s `weights_missing` cell now adds an observation indicator
  (`delta="obs"`) and fits with `cross_fit=False`, since selector strategies refuse cross-fitted
  missing outcomes (roadmap X51). The bitwise cells were rerun under label `bitwise2`; the first
  run (label `bitwise`) stays in `results.jsonl` and `bitwise.log.first`.
- 2 (minor, harness): for selector strategies `child.py` asserts, for every draw's result, that
  the selection record and `nuisance.targeting_outcome` exist, and digests every draw's record.
- 3: `test_counting_changes_no_other_output` now refits with the counters made inert (a
  `_SearchWork` subclass that drops increments) and compares every other field bitwise, so a
  counter with a side effect on the search would fail it.
- 4: the wrappers count per selector instance in creation order (holding each instance, so ids
  are not reused) and every test compares the tuples branch by branch. Checked: a mutant that
  reverses the fold order fails 7 of 10 tests.
- 5: docstring, technical reference and plan say that with `repeats=` the record and its counts
  describe the first draw; `test_repeats_report_the_first_draw` pins it.
- 6: the count is renamed `candidate_fits` (summary text "candidate fits"), so it no longer
  collides with `candidates=` or the summary's "Candidates" row.
- 7: the technical reference's patience sentence names the logistic preorder.
- 8: the comment in `_fit_propensity_with` names both callers' behaviour.
- 9: the summary test pins the whole "Search work" header value through `Summary.header`.
- 10: the lasso test checks `target_solves == candidate_fits` per branch; the learners test
  filters its `UserWarning`.

K2b head after remediation: `20afa1a`.
