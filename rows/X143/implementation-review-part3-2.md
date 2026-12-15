# Implementation review: X143 part 3, round 2 (head 58d1416c)

**Verdict: APPROVE.** There is no blocker and no major finding. Round 1's major (F1) and its minor F3 are both fixed, and each new test fails under its mutation. One minor finding remains, in the plan's record of F2: plan item 7 claims something that a constructed input contradicts. It does not block, but the sentence should be corrected before the PR.

Scope: `git diff d66d2c42..58d1416c`, which touches three things:

- `_refill` in balance.py now has a typed return.
- test_balance_point_scale.py has a reworked error test and a new clip-order test.
- One row in validation-methods.md is rewritten.

There is no other code change. I also read plan rev 5 item 7 (plans commit 67f7692badc) and the remediation table in implementation-review-part3-1.md.

## Checks

- `ruff check` and `ruff format --check` pass on the changed paths (33 files already formatted).
- `MYPYPATH=src mypy src/cleverly/sensitivity` reports no issues in 31 files.
- The targeted tests pass at `-n 4`: test_balance_point_scale, test_balance_time_scale, test_covariate_balance_bands, test_balance_bands_designs and test_balance_redraw_pass (293 passed, 27.5 s).
- I ran the mutations in a scratch worktree at 58d1416c (`scratchpad/p3mut2`, since removed). The p3 worktree was not edited and is clean.

| id | mutation | result |
| --- | --- | --- |
| M1 | drop the `try/finally` in `_moments` (refill only on success) | `test_the_spread_pass_leaves_the_table_as_it_found_it` FAILS (1 failed, 71 passed) |
| M6 | remove `check_clipped(probabilities)` | `test_the_clip_check_runs_before_the_moments` FAILS |
| M7 | move `check_clipped` after the moment passes, just before `layout` | `test_the_clip_check_runs_before_the_moments` FAILS |

## Round 1 findings

- **F1 (major): fixed.**
  - The test now patches `np.square` to raise after the in-place `np.subtract`. It then asserts the error's text and that the table's bytes are unchanged.
  - M1 now fails the test, so the patched `np.square` is reached inside the `try`, not before it.
  - The patch lives in a `MonkeyPatch.context()`, so it cannot leak into other tests.
  - The docs row now says "after an error inside it", which is accurate.
- **F3 (minor): fixed.** The new test records the order of `check_clipped` and `_group_moments` and requires the check to raise before any moment pass. M6 and M7 both fail it.
- **N1: fixed.** `_refill` now returns `Callable[[FloatArray], None]`.
- **N2–N5: accepted.** The `Docs-waiver:` lines go in the PR body. N3–N5 are covered by the oracle's repeated calls and by the edge probe.

## Findings

### Minor

**R2-F1. Plan item 7's record of F2 claims more than holds: "which calls warn at all are unchanged" is false.**

The cause: the means-only passes no longer form the weighted-group variances. On main, a weighted variance could overflow where no other sum does.

A probe shows it. The probe is `impl3/warn_sweep.py` and `impl3/warn_one.py`, run on the oracle's `binary-ate` fit. It sets covariate 0 to its standardized values times 10^e, for e in [150, 154.5]:

- For e from about 152.74 to 152.87 (7 of 200 grid points), the head emits **no** warning, while main emits one or two (`overflow encountered in reduce`, from `fromnumeric.py:83`).
- Under `warnings.simplefilter("error")` at e = 152.8:
  - main raises `RuntimeWarning: overflow encountered in reduce`;
  - the head returns a table.
- At every scale, the returned tables are bitwise equal.

The input is absurd (covariates near 1e153). The warned quantity, the weighted-group variance, was never used by main either. No value changes, so this does not block. But the plan states "Values, exception types and which calls warn at all are unchanged" as a contract, and it is false.

Suggested wording:

> Values and exception types are unchanged. Warnings may differ in order, count and text, and a call whose only overflow was in a weighted-group variance (a variance main formed and never used) no longer warns. Under `error::RuntimeWarning` such a call returns its table instead of raising.

The same correction applies to any PR text that repeats the claim.

## Commands run

```
cd p3 && git diff d66d2c42..58d1416c
ruff check / ruff format --check (changed paths), MYPYPATH=src mypy src/cleverly/sensitivity
PYTHONPATH=$PWD/src:$PWD python -m pytest -q -n 4 <five balance files>        # 293 passed
git worktree add --detach scratchpad/p3mut2 58d1416c; mutations M1, M6, M7; pytest test_balance_point_scale.py; worktree removed
python scratchpad/impl3/warn_sweep.py   # found 7 scales: live warns 0, frozen warns 1-2, tables bitwise equal
python scratchpad/impl3/warn_one.py     # e = 152.8: frozen raises under "error", live returns
```

## Remediation

| # | change |
| --- | --- |
| R2-F1 | Plan item 7 states the one call kind that no longer warns (an overflow only in a discarded weighted variance), and that under `error::RuntimeWarning` it returns the table; the PR body says the same. Probes in `evidence/part3/impl1/`. |
