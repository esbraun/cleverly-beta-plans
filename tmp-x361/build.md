You build one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation. The plan is final. Another model reviewed it, and will review your work.

- Library worktree: `tmle`, branch `codex/x361`, at BASE, the newest main. Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X361/plan.md` rev 2, with `independent-plan-review.md`, `independent-plan-review-check.md` and `independent-plan-review-repeat.md`, which clears rev 2. The owner has approved assumption A. The limit is four coefficients. Two minors of the last reading are part of your task: 5 to 20 pieces show no fault only with one flexible helper at a time, so correct that sentence wherever it goes; and add the 1:1 trial of 500 rows with 20 pieces in all three helpers as a label test, supported on BASE and experimental after.
- X356 (`codex/x356`) changes `estimators/reduced.py`. Keep your edits there small and list them.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path. They download study data into the shared clone (plans guide/environment.md, "Throwaway clones for bulk data").
- BASE is the commit named in the local facts at the end of this file.
- Memory is short: at most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.

Do, in this order:
1. The controls of section 8, frozen on BASE, and the width declarations of the study learners. Then the red tests: seed 50100 in sample with a declaration and with estimated probabilities, and the twelve outcomes of the table in section 1.
2. The decision as one pure record beside `guard_in_force`, with the reader of section 2, and tests at four and five pieces for each slot.
3. The fit, its storage, retarget, refit and the refusals; then support, notices and reports.
4. The rest of the test table of section 4. For each mutation, the removal of the foldwise exemption among them, apply it, see the test fail, and take it out again.
5. Show bit for bit that every foldwise fit, every simple fit, every projection and every empty guard equals BASE, notices included, and repeat the mapping and the paired smoke of section 5. A registered number or label that moves stops you: write it down.
6. Docs and docstrings of section 7, by the rules in `.claude/rules/`.
7. The static tier, ruff, mypy, and every test file that names a function, class or field you changed, or that fits a route through the changed function: find them with a search, not only by module name. Add the memory-guard tests of the same area (test_*memory*) and the tests that list reviewed functions. Run the same list on BASE and compare. A test that passes there and fails on yours is a defect of the build: repair it before you report. Failures from study data that a lean checkout lacks are listed apart. (X334's first build ran only the tests of its changed modules and broke 311 others.)
8. A supported route never loses its interval, record or label unless the plan says so. Leave your scratch files where they are: if a deletion is refused, do not try another command.

Do not sweep the whole test suite, neither on your change nor on the base: CI does that. The lists of step 7 are the limit. When the list of step 7 has more than about 150 files or needs over an hour, run on the base only what fails on yours, and cut the list to the files nearest the change: CI runs the rest. After a repair, rerun the failed tests and the files that the repair touches, not the list. (X334 and X345 spent four hours each on lists of 441 and 715 files, run twice.)

For each new check or guard, run it with every option that changes its inputs (baseline strata, clusters, weights, missing outcomes), at both the first fit and the second paths: fast bootstrap, saved results, replays.

Never change a threshold, seed, law, gate, floor or support label beyond what the plan states, and never weaken an existing test. If a shared test must change, say which and why.
If the plan is wrong, silent or contradicts the code on a point of the rule, do not choose. Finish what does not depend on it, and put the question at the top of your report with a short script that shows it.

End with a report in Markdown: open questions; every departure from the plan with its reason; files changed; each test of section 4 with its mutation and result; the bit-for-bit comparison; commands run with their last lines; what you could not check.
