# X141 part 1, implementation review 4

Commit read: cleverly-tmle `claude/project-thread-dy0om6` at `983bdf19`. The diff read is
`git diff 777ea33a 983bdf19 -- src docs tests/unit/test_atmle_streamed.py`. Context read:
`impl-review-3.md` (K1, m1, m2, N1 to N4, and its Remediation table). The citations were checked
against `rows/X141/sources-ssnal.md` (`origin/claude/x141-sources-ssnal`) and
`rows/X141/sources-solver.md` (`origin/claude/x141-sources-solver`). The hook part of the diff
(`tests/canonical/atmle_equivalence.py`, its test) is in `c1-design-review-4.md`.

**Verdict: approve.**

Counts: blocker 0, major 0, minor 0, nit 2.

Every review-3 finding is fixed or soundly answered. Mutation confirms the new tests.

Tests run (scratch worktree of `983bdf19`, `PYTHONPATH` set to its `src`; `cleverly.__file__`
checked):

| command | result |
| --- | --- |
| `pytest -n 4 test_memory_budget.py test_targeting_curve_memory.py test_atmle_refusals.py test_atmle_equivalence_hook.py test_atmle_streamed.py test_test_tiers.py` | 383 passed, 82 s |
| `pytest test_atmle_streamed.py -k "100_covariates or refresh_updates" --durations` | 2 passed; the new test takes 0.32 s |
| `ruff check`, `ruff format --check` on the changed files and the page | clean |

`nox -s docs` was not run.

Mutants (each applied to the scratch copy, then the named test run):

| mutant | target | result |
| --- | --- | --- |
| delete `self.updates += changed` (`atmle.py:929`) | `test_the_active_factor_is_refactored_after_refresh_updates` | killed: `assert 0 == 64` |
| `excess=None` at both `check_selection_budget` calls | `test_the_default_and_additive_widths_on_100_covariates` | killed |
| `line_matches` ignores `error` | hook tests | killed (N1's new test) |

## Review-3 findings, checked

| finding | check | result |
| --- | --- | --- |
| K1 | A real refusal on 100 continuous covariates at n = 4,000 reads "on 5,551 effect and 11,102 bias dictionary columns ... would need about 4.7 GiB", and its alternative reads "which has 1,202 bias columns and needs about 102 MiB". The page gives the same figures, rounding 102 to "about 100 MiB". At n = 40,000 the prediction is still 4.7 GiB, which bears out "its screen term does not depend on $n$". The new test pins the widths exactly and the sizes in 4.5 to 4.9 GiB and 90 to 115 MiB. The widths are deterministic and the bands absorb rounding. No other page or docstring keeps 127,082, 600 GiB or 1,412. | fixed |
| m1 | `max(counts) == REFRESH`; the mutant is killed | fixed |
| m2 | The page now says "at least two thirds ... where the screens keep most columns; ... where they drop most columns it can be 2.6 times the peak". That agrees with the refusal and with review 2's 0.39 measurements. | fixed (nit A) |
| N1 | `test_a_replicate_that_raised_does_not_match_even_with_matching_calls`; the mutant is killed | fixed |
| N2 | Accepted: one study per record directory, dedup by key, and a count mismatch fails safe | accepted, sound |
| N3 | The test asserts "computed at the dictionary widths before the screens", and the `excess=None` mutant is killed. `check_memory_budget` now ends the factor or `excess` sentence with a full stop and starts "The available memory is read once ..." as a sentence of its own. | fixed |
| N4 | `_newton`: "the method's convergence theorem needs neither full rank nor a unique solution (Li, Sun and Toh 2018, Theorem 2, under its summable stopping criterion; ...). This code stops by step caps instead, so the optimality check of `_slack` decides whether a point is accepted." This matches sources-ssnal.md: Theorem 2 needs criterion (A), with `sum eps_k < inf`, and gives convergence without uniqueness. The reading list now says Tibshirani's Lemma 1 gives "a unique fit and $\ell_1$ norm", which matches sources-solver.md (Lemma 1 (ii) and (iii), and its note that "the fitted values and l1 norm are still unique by Lemma 1"). | fixed |

## The refusal sentence, at every caller of `check_memory_budget`

The callers are `targeting_curves.py:593` and `:772`, and `atmle.py:3051`, `:3332` and `:3358`.
Only the two selection calls pass `excess`. Every other caller gets "... The prediction may exceed
the true peak by up to a factor of X. The available memory is read once, before the stage
starts, so a request that would just fit can be refused." The `what` strings that end in a comma
(the half-sample draws) still lead into "would need about ...". The selection refusal, printed in
full, reads:

> ... would need about 4.7 GiB above the arrays already held, and 1,000,000 bytes is the budget
> max_memory_bytes sets. The prediction is computed at the dictionary widths before the screens,
> so it may exceed the true peak by up to a factor of 1.5 when the screens keep most columns and
> by more when they drop most. The available memory is read once, before the stage starts, so a
> request that would just fit can be refused. Pass working_basis=cleverly.WorkingBasis(interactions=False)
> ..., which has 1,202 bias columns and needs about 102 MiB, or a transformer with fewer columns.
> Or pass max_memory_bytes= (in bytes) to set the budget yourself.

Each sentence is correct and reads well. No test or document matched the old ", and the available
memory" text.

## Nits

- **A. The 2.6 figure has no witness among the tests the sentence cites.**
  - Where: `docs/technical-reference/adaptive-tmle.md:189-193`.
  - The two cited tests assert `peak >= prediction / 1.5`, and only on fixtures that keep at
    least 90% of the columns. The figure comes from review 2's probe (ratio 0.39 on two
    fixtures), not from a committed test.
  - Failure scenario: a reader takes 2.6 as a bound. On other fixtures it can be larger, and
    the refusal itself says only "by more".
  - Remediation: write "on the fixtures measured, about 2.6 times the peak". Leave the cited
    tests attached to the two-thirds clause only.
- **B. The `excess` entry in the docstring wraps badly.**
  - Where: `utils/memory.py:266-268` (line 267).
  - The first line ends after "the true peak, where", well short of the margin.
  - Remediation: reflow the entry. It is cosmetic only.

No new bug was found in the diff.

## Remediation

Nit A: the 2.6 sentence now says "on the fixtures measured", after the tests it does not rest on. Nit B: the `excess` docstring rewrapped (cleverly-tmle `9c641c0d`).
