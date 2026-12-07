Verdict: merge

Counts: blocker 0, major 0, minor 0, nit 0 (new). Carried: m1 (node/draw loops unwitnessed),
accepted in review 1.

Reviewed: commit 726e8889 (the M1 witness) on `claude/project-thread-qmmow1`, and the reworded
waivers in `pr-body.md`. Unchanged code was not re-reviewed.

## M1: fixed

- `test_a_later_regimen_too_wide_alone_is_refused_before_any_learner`
  (`tests/unit/test_riesz_longitudinal.py:706-737`) builds the review-1 failing input: `S` has 2
  values among `A1 == 1` rows and 3 among `A1 == 0` rows, so only regimen "never" is over the limit
  (4,097 columns; "always" has 2,049). Learners raise if fitted. It asserts that plan and fit
  refuse with the same record and that the message names `'never'` and `4097 columns`.
- On the branch it passes (0.48 s, with the related wide-dictionary test).
- Mutation: in a scratch copy (`git archive HEAD` into `/tmp/claude-0/x155-review2/tree`, run with
  `PYTHONPATH` on that copy's `src`, confirmed by `cleverly.__file__`), `for plan in state.plans:`
  at `src/cleverly/riesz/longitudinal.py:986` was changed to `state.plans[:1]`. Running
  `test_riesz_longitudinal.py` and `test_riesz_direct.py` gave 1 failed, 119 passed. The new test
  is the only failure: `planned_fits` did not raise `CapabilityError`. Review 1 recorded 119
  passed under the same mutation, so the new test closes the gap.
- The repository was not edited. `git status --short` is clean before and after.
- The PR body's test bullet ("fails if the preflight checks only the first regimen") matches what
  the mutation shows.

## m2: fixed

- The waiver now reads: "docs/technical-reference/scope-and-refusals.md: its R-D4 row (trigger,
  code, remedy) still holds; the refusal text is unchanged and only fires earlier, in planned_fits
  too". The row (line 1099) gives "a default direct dictionary above 4,096 columns in one stage",
  `implementation_gap`, R2, and the remedy. All of it is still true. No refusal message string
  changed in the src diff. The reason is true.
- The `capabilities.md` waiver was also reworded, to "no capability, label or refusal text
  changed". That is true. Its 4,096 sentence (lines 166-167, "the fit stops before any model")
  still holds.

## docs_impact

`python -m tests.docs_impact --worktree --body-file .../pr-body.md`: PASS. `riesz-tmle.md` is ok,
and the four waivers are accepted.

## m1 (carried, accepted)

Draw and node coverage still rests on inspection. The new test's oversized node is the last one,
and `repeats=1`. This was accepted in review 1 and is not counted again.
