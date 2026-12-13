# X141 part 1, implementation review 3

Commit read: cleverly-tmle `claude/project-thread-dy0om6` at `777ea33a`. The new code read is
`git diff 0040fc95 777ea33a`. Context read: `impl-review-2.md` with its Remediation section, and
`plan.md` section 5 (C1). The citations were checked against `rows/X141/sources-solver.md`
(`origin/claude/x141-sources-solver`) and `rows/X141/sources-ssnal.md`
(`origin/claude/x141-sources-ssnal`, the local remote-tracking ref; the branch is gone from the
remote).

The branch moved during this review, to `131b8026` ("cap and guard mismatch dumps, skip broken
record lines", C1 design review 2). That commit changes only the hook and its test. It was not
reviewed beyond reading its diff, and no finding below depends on it.

**Verdict: changes requested.**

Counts: blocker 0, major 1, minor 2, nit 4.

Most of the review-2 remediations work. Mutation confirms it for J2's two terms, for two of m1's
three witnesses, and for the hook's dedup, completeness, refusal and value checks. J1 is fixed.

The major finding is in the new documentation. The worked example on the adaptive TMLE page
gives a dictionary width and a predicted memory that the shipped code does not produce, and it is
wrong by a factor of more than 100.

Tests run (scratch worktree of `777ea33a`, `PYTHONPATH` set to it):

| command | result |
| --- | --- |
| `pytest -n 4 test_atmle_equivalence_hook.py test_assessment_cache_budget.py test_test_tiers.py test_memory_budget.py test_atmle_streamed.py` | 150 passed, 260 s |
| `pytest -n 4 --durations test_atmle_equivalence_hook.py test_docs_map.py` plus the two new J2 tests | 23 passed. The new tests take 8.9 s (row arrays), 8.4 s and 1.5 s (build share), and 0.5 to 2.5 s each (hook). |
| `ruff check`, `ruff format --check` on the changed files | clean |
| `mypy` (project configuration) | clean. `tests/` is outside mypy's `files`; a direct run on the hook reports one `savez_compressed` argument-type error, which is not gated. |

Mutants (each applied to the scratch copy, then the named test run):

| mutant | target | result |
| --- | --- | --- |
| `_ROW_VECTORS = 0` | `test_the_row_arrays_of_the_prediction_hold_on_long_narrow_data` | killed |
| `_BUILD_SHARE = 1` | `test_building_the_dictionary_holds_at_most_one_block_beside_its_output` | killed (both parameters) |
| `REFRESH = 10**9` | `test_the_active_factor_is_refactored_after_refresh_updates` | killed |
| drop `self.updates += changed` | same test | **survived** (m1 below) |
| `_refactor` pivot check `and True` | `test_a_nearly_dependent_block_is_not_factored_from_scratch` | killed |
| dense curvature `direction @ direction` | `test_the_dense_step_uses_the_curvature_of_the_active_block` | killed |
| hook: dedup keeps the last line in file order | hook tests | killed |
| hook: `summarize` `match` ignores `complete` | hook tests | killed |
| hook: a candidate refusal with no reference refusal matches | hook tests | killed |
| hook: dictionary values unchecked (`gap is None` only) | hook tests | killed |
| hook: `line_matches` ignores `error` | hook tests | **survived** (nit N1) |

## Major

### K1. The worked example in "Memory and run time" does not match the shipped code

The text is `docs/technical-reference/adaptive-tmle.md:183-185` (commit `27483ded`):

> with 100 continuous covariates the bias dictionary has 127,082 columns and the prediction is
> about 600 GiB, which refuses before any learner runs, while the additive basis has 1,412.

**Failure scenario.** A user with 100 covariates reads that the default fit needs about 600 GiB,
and that the additive basis has 1,412 columns. The shipped code predicts 4.7 GiB for that fit,
which many machines can run. The additive basis has 1,202 columns. The page overstates the cost
of the default basis by a factor of about 128, and it is the page the refusal itself points to.

**Evidence.**

- `WorkingBasis().fit(W)` on 100 continuous covariates gives 5,550 columns: 600 linear and hinge
  terms plus 4,950 pairwise products. The effect dictionary is 5,551 wide with its constant, and
  the bias dictionary is `2 * 5,551 = 11,102`.
- The screen term `8 * 5 * 11,102^2` is 4.6 GiB.
- A real fit (n = 4,000, p = 100, `max_memory_bytes=10**6`) refused with: "Selecting adaptive
  TMLE's working models on 5,551 effect and 11,102 bias dictionary columns ... would need about
  4.7 GiB ... `cleverly.WorkingBasis(interactions=False)` ..., which has 1,202 bias columns and
  needs about 102 MiB".
- No test pins the figures on the page.

**Remediation.** Replace the figures with the ones the code gives: 11,102 bias columns and about
4.7 GiB, against 1,202 columns and about 100 MiB for the additive basis. Say at which n the
memory figures hold; the screen term does not depend on n. Better, take them from a small fast
test that computes the widths and the prediction, so the page cannot drift again. If the 600 GiB
figure was meant for a different basis, name that basis.

## Minor

### m1. The refresh test does not fail when the update count is not kept

The test is `tests/unit/test_atmle_streamed.py`,
`test_the_active_factor_is_refactored_after_refresh_updates`. The code is `atmle.py:927`,
`self.updates += changed`.

**Failure scenario.** A change that stops counting updates never refactors the kept factor.
Rounding then grows without limit over long feature-sign runs. That is the defect the refresh
exists to prevent, and review 2 (m1) named this exact mutant as a survivor.

The test asserts only these two things:

- `max(counts) <= REFRESH`;
- `min(counts[REFRESH:]) < REFRESH`.

With the count dropped, every count is 0, so both assertions hold. The solve check at 1e-10 also
passes, because 74 well-conditioned additions do not accumulate visible error. The remediation
row in review 2 says "Each fails with its mutant", which holds for `REFRESH = 10**9` only.

**Evidence.** The mutant that deletes `self.updates += changed` passes the test (1 passed,
0.19 s). The `REFRESH = 10**9` mutant is killed.

**Remediation.** Assert that the count reaches the threshold before it resets:
`assert max(counts) == atmle._ActiveCholesky.REFRESH`. At the shipped code the count climbs 1 to
64 and then resets to 0. Alternatively, spy on `_refactor` and assert that it is called once
after `REFRESH` single additions.

### m2. The page still says the prediction is tight wherever the `q^2` terms dominate

The text is `docs/technical-reference/adaptive-tmle.md:186-190`: "measured ... at least two
thirds of it where the $q^2$ terms dominate (`test_the_selection_peak_is_within_its_prediction`)".

**Failure scenario.** The m2 remediation corrected the refusal: the prediction is computed at
the widths before the screens, so it can exceed the true peak by more than 1.5 times. The page
was not updated, and it still states a two-thirds floor. Review 2 measured 0.39 on two fixtures
where the pre-screen `q^2` term dominates the prediction and the screens drop most columns
(3,000 x 30 collinear, and rare binary). The cited test holds only because it asserts that
`kept >= 0.9 q_b`.

**Remediation.** Qualify the claim to match the refusal. For example: "at least two thirds where
the $q^2$ terms dominate and the screens keep most columns; where they drop most, the prediction
can be more than twice the peak, because it is computed before the screens."

## Nits

- **N1** (`tests/canonical/atmle_equivalence.py:line_matches`;
  `tests/unit/test_atmle_equivalence_hook.py`). Nothing witnesses the rule that a replicate which
  raised fails even when all its calls match. `test_a_failed_replicate_fails_the_run` writes a
  line whose `match` is computed in the test's own `_line`. The refusal test's call list already
  holds a non-matching call. Both pass with `line_matches` ignoring `error`. Add
  `assert not hook.line_matches("DataError('x')", [])`, or a call list that matches.
- **N2** (`summarize`, `complete`). Completeness compares the number of distinct keys with the
  expected count. It does not compare the key set with the declared one, and it does not filter
  by `study`. A record directory that holds one extra stray key and lacks one declared key reads
  as complete. This fails safe in the usual cases: two studies in one directory over-count, and
  a cached replicate that was not refit under-counts. Comparing against the declared key set,
  scenario by replicate, closes the gap.
- **N3** (`atmle.py` `check_selection_budget`, `utils/memory.py` `excess=`). No test asserts the
  new sentence. Passing `excess=None` would bring back the false "up to a factor of 1.5" sentence,
  and no test would fail. Its join is also clumsy: "... and by more when they drop most, and the
  available memory is read once ...". A single `match=` on "before the screens" in an existing
  refusal test would fix the first point.
- **N4** (citations). Each matches the sources files on the point it cites. Two are worded more
  broadly than the sources support:
  - `_newton`'s docstring credits "the convergence" to Li, Sun and Toh's Theorem 2. That theorem
    needs stopping criterion (A), with summable `eps_k`. The implementation stops each inner
    solve by step caps (`_NEWTON_INNER`, a `1e-14` floor, no decrease) and caps `sigma`.
    Correctness rests on the KKT check that every solution passes, not on the theorem. Write
    "the method's convergence (LST Theorem 2)" or "the method converges in exact arithmetic
    under its criterion (A)".
  - The reading list labels Tibshirani (2013) Lemma 1 "uniqueness". Lemma 1 gives a unique fit
    and `l1` norm, not a unique solution. `references.md` states it correctly.

  The other claims are accurate: EHJT Section 3.1, Theorem 1, the one-at-a-time condition and
  the independence assumption of Section 2; LBRN Algorithm 1, Theorem 3.3 as a sketch, and
  footnote 3; LST Theorems 2 and 3, Proposition 1 and Remark 1, with no tuning constants;
  Rockafellar's rate theorems needing uniqueness; DGHL Section 2.1, and the `R'R = X'X` identity
  not stated there. Each "version read" matches the sources tables. Tseng (2001) was removed with
  no citation of it left in `docs/` or `src/`.

## Review-2 findings, checked

| finding | check | result |
| --- | --- | --- |
| J1 | `_DIRECT_FITS` declares 2 fits for `estimators/atmle.py`, with a reason; `test_assessment_cache_budget.py` passes | fixed |
| J2 `_ROW_VECTORS` | new test, 100,000 x 2 at 4 MiB blocks: `peak <= prediction` and `>= prediction / 1.5`; the mutant is killed | fixed |
| J2 `_BUILD_SHARE` | new test measures `phi` and `psi`'s transient against one block, on both parametrizations, with a precondition that the output exceeds two blocks; the mutant kills both | fixed. It witnesses the build directly rather than through the prediction, which is the tighter check. |
| m1 refresh | see minor m1 | partly fixed |
| m1 refactor pivot | a fresh factor on a block 1e-7 from dependent goes through `_refactor` (6 changes exceed the 25% share); the mutant is killed | fixed |
| m1 dense curvature | the spy compares each step's curvature with `d'G_AA d` with `follow` forced to `False`; the mutant is killed | fixed |
| m2 | the refusal states that the prediction is computed before the screens, and that it may be more than 1.5 times the peak where they drop most. Checked in a real refusal (K1 evidence). | fixed in the message; the page is minor m2, and there is no test (N3) |
| m3 | plan section 5 now gives the hooked-against-unhooked check to the row thread and the hook note to `run.log`; the hook records the module hashes there | fixed by the plan amendment |
| n1 | accepted | — |

## Hook at `777ea33a`, checked and found correct

- **Install.**
  - `install` wraps `select_working_model`, `WorkingDictionary` (only `.fit` is used at runtime
    in `atmle.py`; the other uses are annotations) and the three counted solver functions, by
    module global.
  - `_select` calls both functions positionally, which matches the hook's signatures.
  - The `_Columns` basis reaches the reference through `__array__`.
  - `rest` is `(limit,)`, which the reference does not take.
- **Refusals.**
  - Candidate and reference errors are caught.
  - A candidate refusal matches only on the same class.
  - A refusal by the reference alone is a mismatch.
  - The candidate's result or error is returned or raised after the record.
  - A refusal by both codes still fails the replicate through `fit_cell`'s `DataError`. That
    agrees with the plan: "any failure is a moved result".
- **Line rule.** `match` is `error is None` and every call matching. A replicate with no calls
  matches, which is right for a cell that makes none.
- **Dedup.** The line with the largest `written_ns` wins whatever the file order. A replicate
  written more than once with different verdicts is listed in `conflicting_duplicates`. The
  dedup mutant is killed.
- **Counters.** Each count is the difference of the process-wide counter around the candidate
  call only. The reference shares none of the counted functions: it imports only `LassoSolution`
  and `Selection` from `atmle`. Its constants are pinned at the `bcf54f01` values (1e-8, 100,
  1e-10), and those values were checked against `git show bcf54f01`.
- **The run note.**
  - `publish_run` calls `declared_run.regenerate` by module global, so the patched `noted`
    runs.
  - Both `publish_run` and `regenerate.main` clear `RUN_NOTES` before the call.
  - The note is appended in `noted`'s `finally`, and `publish_run` writes `RUN_NOTES` to
    `run.log` in its own `finally` afterwards, so the note reaches the log on success and on
    failure.
  - A smoke run calls `regenerate` directly and writes no log, so its note is dropped. That is
    harmless.
- **The npz dump.** At `777ea33a` it is unbounded, and a failed save, or a partly written record
  line read by `_reference_seconds`, would raise from inside the hook or the note. `131b8026`
  caps the dumps, catches save errors and skips broken lines (C1 design review 2), so these
  points are not raised here.
- **Tiers.** `atmle_equivalence_hook` is in `ONCE`; its subject is a validation harness, not the
  library. `test_test_tiers` passes.

## Remediation

| finding | change |
| --- | --- |
| K1 | |
| m1 | |
| m2 | |
| N1-N4 | |

## Remediation (cleverly-tmle `e`-head after `131b8026`)

| finding | change |
| --- | --- |
| K1 | The page gives the code's figures: 5,551 effect and 11,102 bias columns, about 4.7 GiB at n = 4,000 (screen term independent of n), additive 1,202 bias columns and about 100 MiB. `test_the_default_and_additive_widths_on_100_covariates` pins them from a real refusal (about 1 s). The 127,082 came from X154's harness law, not continuous covariates. |
| m1 | The refresh test asserts `max(counts) == REFRESH`. |
| m2 | The page says "at least two thirds ... where the screens keep most columns; ... where they drop most columns it can be 2.6 times the peak". |
| N1 | `test_a_replicate_that_raised_does_not_match_even_with_matching_calls`. |
| N2 | Accepted: the count is per study directory, which holds one study, and dedup is by key; a count mismatch fails safe. |
| N3 | The new test asserts the excess sentence; the message now has separate sentences. |
| N4 | `_newton`'s docstring names LST's summable stopping criterion and says the optimality check decides acceptance; the reading list says Lemma 1 gives a unique fit and l1 norm. |
