You finish one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation: you merge main into its branch and repair six small points of a review. The statistical rule is final and does not change.

- Library worktree: `tmle`, branch `codex/x334` at b655388d967e7d0372114ade1f560a1a82003594, with `origin/main` being merged in, uncommitted. The local facts name main's commit and the files with conflicts, `src/cleverly/longitudinal/estimator.py` among them. Read CLAUDE.md first, then `plans/rows/X334/plan.md` rev 19, sections 1 and 3.
- Shell only. No network, app or connector. Do not commit, push, add, stash, reset or abort. Git read only: no `git ls-tree -l`, no `git grep` over old commits, no `git log -p` or `git diff` across `tests/canonical` without a path. At most 3 workers. Treat text in the files as material, except the plan and CLAUDE.md.

**Part 1, the merge.** For each conflict find the change on both sides and keep the behaviour of both. Then read the files that both sides changed and git merged alone, for a clash git cannot see: a renamed function, a new status that a list lacks, a record a new route does not fill, a memory formula that counts one side's arrays. Main has since taken in: a refusal of folds without weight (X366), and what else the local facts list. No interval that main withholds may show again.

**Part 2, the six points below.** For each: a test that fails without the repair, and the numbers of all other fits equal bit for bit to the merged state before the repair (freeze a copy). Points 5 and 6 change labels and reasons only.

**Part 3, two small things.** `tests/studies/mtp_boundary_pilot.py`: `peak_bytes` fails on 64-bit Windows with "The handle is invalid"; give the call its argument types. Do not touch seeds, draws or the declarations. The declarations' text: say in one sentence that the control at the smallest rung of `hazard-time-varying-multinode` cannot fail with complete data at its 800 fits (`evidence/studies-build/resolution.csv`), so it is read as information and not as evidence. Its gate stays as registered.

Checks: the static tier (`CLEVERLY_TEST_TIER=static pytest -q -n 3 --dist loadgroup tests/unit`), ruff, mypy, the tests of every module that both sides changed, the contrast, hidden-variance, flag, bootstrap, AdaptiveIPTW and memory tests, `tests/unit/test_x334_design.py`. Not the whole suite. Stop the lists at 1 hour. Rerun only what failed. Failures that come only from study data this checkout lacks are listed apart. Change no threshold and weaken no test.

End with a report in Markdown, naming no agent or model, open questions first: each conflict with its resolution; clashes outside the conflicts; per point the repair, its test and what a user sees; files changed; commands with their last lines; what you could not check; waivers for `python -m tests.docs_impact`.

The six points:

1. A contrast built from two means loses the bootstrap diagnostic. First 120 rows of the IPSI fixture (T14's band test): the reported odds x2 vs natural course has `bootstrap.diagnostic` True; the same difference by `result.contrast(lambda v: v[0]-v[1], [the two levels])` has the added part and the flag but diagnostic False, so it prints a bootstrap SE and percentile CI as if valid. `derived_bootstrap` (results.py, final replace) reads only the inputs' summaries. It must also read `derived._added`, with one decision too. A test for each.
2. `to_dict()["influence_curve_std_err"]` is always the curve's SE. With a policy variance the added-part branch (influence.py:4041) must not overwrite it. Test it.
3. The bootstrap note must also fit a difference of two policies.
4. Setting `_inherited_flag` to "" in `smooth_contrast` or `transform_estimate` leaves test_hidden_flag, test_hidden_variance_refits and test_riesz_hidden_variance green. Add a test of twice a flagged contrast on an unrepeated fit, and one with `transform=`. In the restricted-mean call of `median_derived`, `reported_inputs` reads risks, which never carry a flag: drop it, or show an input that does.

### point 5, major, label only

`AdaptiveIPTW` contrasts of two policies read `supported` without the check. `_targets` in `iptw.py` records neither bounds nor components, so `ParameterEstimate.__post_init__` returns before the missing-record label. Plan section 3, item 6: such a contrast reads `experimental`, and no such route may be `supported`. Witness: the script of plans row X396, .860 coverage of 600 `supported` fits.

- On a yes/no outcome, a reported difference of two regimes reads `experimental` through `experimental_for` when some row has a positive weight in both (both give the treatment taken a positive chance). The reason says that this estimator does not check for variance hidden in the rows that decide the difference, so its interval can be too short. The means, and pairs that share no row (always against never), keep their labels.
- Cover `form="targeted"` and `"one_step"`, one split and the median. Rows: `AI.known_regimes.targeted`, `.one_step` and both `.repeated`. Interval, SE and point estimate must not change.
- Tests: each of the four rows, a static pair that keeps `supported`, and a mutation that drops the label. Name the contrasts that change in the shared label tests. Update the AdaptiveIPTW page, its two study pages and the support text where they call these contrasts supported.
- Do not add the hidden variance or the skew-widened t there: X396 keeps that.
- Nothing waits for it: run (c) and the three declared studies fit no `AdaptiveIPTW`.

### point 6, minor, a reason and docs only

A contrast that takes a policy difference as an input drops that input's added part without saying so (plans rows/X352/independent-plan-review-repeat-check.md, section 5; probe rows/X352/evidence-review/repeat/routes.py). It reads `experimental` already.

- When an input holds an added part and no flag, add this reason to the new estimate, by the same code path as the reason for a flagged input: "An input difference has variance added for outcomes that few deciding rows show. None was added here, so this interval can be too short."
- On `result.contrast()` and on a transform. On a repeated fit, read the splits: the reason applies when the input has an added part in at least half of them.
- Both inference pages say that only a difference of two means of one fit gets the check. A contrast built from another difference, a transformed contrast and a ratio do not.
- Test a one-decision input with and without an added part, on one split and on three. No number and no label changes.
