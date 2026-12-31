You build one planned change to `cleverly`, a Python library for targeted maximum likelihood estimation: a warning, with no change to any number. The plan is final. Another model reviewed it, and will review your work.

- Library worktree: `tmle`, branch `codex/x393`, at BASE, the newest main, which holds X369 (PR 1385). Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X393/plan.md` rev 3, with `independent-plan-review-3.md`. Its four minor findings are part of your task: name the horizons in `h.targets` and all bounds that apply when they are few; shorten the message to the count, the first witness, "standard errors can be too small" and "fit again without `node_bounds` and compare"; correct the documentation sentences, found by text; use a policy that differs between folds in T4.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path. They download study data into the shared clone (plans guide/environment.md, "Throwaway clones for bulk data").
- BASE is the commit named in the local facts at the end of this file.
- Memory is short: at most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.

Do, in this order:
1. T1 to T3 of section 4, red on BASE: the two silent examples and the pooled case.
2. The witness function and its transport, sections 2 and 3. X369 also changed `_jackknife`; keep its argument `plans`.
3. The remaining tests of section 4. T2 also has bounds at two visits with a failure at the later horizon only.
4. For each mutation, a helper that always returns None among them, apply it, see the test fail, and take it out again.
5. Show that estimates, standard errors, intervals, statuses, failure lists and all earlier warnings equal BASE bit for bit, then repeat the study screen of section 5. A hit or a changed number stops you: diagnose it and write it down.
6. The documentation: both leaks of the review, and that silence does not show that the standard error is right.
7. The static tier, ruff, mypy, and every test file that names a function, class or field you changed, or that fits a route through the changed function: find them with a search, not only by module name. Add the memory-guard tests of the same area (test_*memory*) and the tests that list reviewed functions. Run the same list on BASE and compare. A test that passes there and fails on yours is a defect of the build: repair it before you report. Failures from study data that a lean checkout lacks are listed apart. (X334's first build ran only the tests of its changed modules and broke 311 others.)
8. A supported route never loses its interval, record or label unless the plan says so. Leave your scratch files where they are: if a deletion is refused, do not try another command.

Do not sweep the whole test suite, neither on your change nor on the base: CI does that. The lists of step 7 are the limit. When the list of step 7 has more than about 150 files or needs over an hour, run on the base only what fails on yours, and cut the list to the files nearest the change: CI runs the rest. After a repair, rerun the failed tests and the files that the repair touches, not the list. (X334 and X345 spent four hours each on lists of 441 and 715 files, run twice.)

For each new check or guard, run it with every option that changes its inputs (baseline strata, clusters, weights, missing outcomes), at both the first fit and the second paths: fast bootstrap, saved results, replays.

Never change a threshold, seed, law, gate, floor or support label beyond what the plan states, and never weaken an existing test. If a shared test must change, say which and why.
If the plan is wrong, silent or contradicts the code on a point of the rule, do not choose. Finish what does not depend on it, and put the question at the top of your report with a short script that shows it.

End with a report in Markdown: open questions; every departure from the plan with its reason; files changed; each test of section 4 with its mutation and result; the bit-for-bit comparison; commands run with their last lines; what you could not check.
