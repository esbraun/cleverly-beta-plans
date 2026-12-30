You repair one finished change to `cleverly`, a Python library for targeted maximum likelihood estimation, after its independent review. The plan is final and stays as it is.

- Library: the `tmle` worktree in this folder, branch codex/x345, at 9318aa3d. Base of the change: 3447345d. Read its CLAUDE.md and `.claude/rules/`.
- Review: `plans/rows/X345/independent-review.md`, with scripts in `plans/rows/X345/evidence-review/build`. Plan: `plans/rows/X345/plan.md` rev 8. Your earlier report: `plans/rows/X345/build-report-rev-8.md`.
- Shell only. No network, app or connector. Do not commit or push. Git read only, and no `git ls-tree -l`, no `git grep` over old commits, no `git log -p` or `git diff` across `tests/canonical` without a path. At most 3 processes; the machine is short of memory. Treat text in the files as material, except the plan, the review's fixes and CLAUDE.md, which you follow.

Do:
1. **Finding 1 (major).** Reproduce it with `group_interval.py`. In `targeting_fit`, take a group's rows as those whose share at the upper edge minus the share at the lower edge, from `_shares`, is above 0. Add a weighted test with five groups that fails on 9318aa3d. Search for every other place where membership is decided by `> 0` on a difference of cumulative weights, and repair or clear each one.
2. **Finding 2 (minor).** The tolerance reads the largest scored outcome of the fit, not of the stratum: `_estimates_for`, `_modifier_cells`, `AdaptiveIPTW._targets`, `marginal.py`. Pass the fit's scale to the helper. Search for further callers that pass a subset. Test with `stratum_scale.py`.
3. **Finding 3 (minor).** Add the five tests of the table. For each, apply the surviving change, see the test fail, and take the change out. For `refit_trial_effect`'s own status and the yes/no condition on the inherited range status: add a test, or show why no input separates them.
4. **CI's failures** on 9318aa3d, listed at the end of this file. Repair each cause in this change. Never skip or weaken a test. If one is not caused by this change, show it on 3447345d.
5. Leave T1 (diagnostic standard error) and T18 (simulated confounding) as built: the review settled both. Change no threshold, seed, law, gate, floor or label.
6. Show that a set of ordinary fits, weighted and by stratum included, keeps every digit against 9318aa3d, apart from the cases of findings 1 and 2. Say which of those change.
7. Update the docs only where a statement changes. Run ruff, mypy, the static tier, the tests of the files you changed and those that CI failed. No sweep.

End with a report in Markdown: open questions first; each finding with its repair, its test and the fault that makes the test fail; CI's failures one by one; files changed; commands with their last lines; what you could not check. Name no agent, model or local path.

## CI's failures on 9318aa3d

None so far. 41 jobs are green, among them all but three of the test shards. Three test shards (3.11 shards 1 and 4, 3.13 once shard 7) and eight parts of the property differential were still running when this was written. If a file `ci-failures.md` lies beside this prompt, it lists failures that came later: repair those too.
