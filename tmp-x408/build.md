You build one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation. The plan is final. Another model reviewed it, and will review your work.

- Library worktree: `tmle`, branch `codex/x408`, at BASE, the newest main. Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X408/plan.md` rev 3, with `independent-plan-review.md`, `independent-plan-review-check.md` and `independent-plan-review-repeat.md`.
- **Seed 40827031 is reserved. Do not draw it, not one sample.** The single final test runs elsewhere, after the review of your build. You write its harness and break it on development seeds; you do not freeze it and do not run it.
- X385 (`codex/x385`) owns the scored levels, supplements, floors, primary statuses and shared status texts. Do not edit those lines.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path. They download study data into the shared clone (plans guide/environment.md, "Throwaway clones for bulk data").
- BASE is the commit named in the local facts at the end of this file.
- Memory is short: at most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.

Do, in this order:
0. Check the new text of sections 2.1a, 3 and 4 before any code: its author is the reviewer. Derive the leaves for the log and the logit link yourself, and run `independent-plan-review/r_leaf.py`, `r_link.py` and `r_table.py`. If you disagree on a point, stop there: write it down with a script that shows it, and end.
1. The table commit of section 3, alone, with its own test: main compares with the fit status and hides the standard error of a `sparse_arm_plugin` row. Keep it apart as a patch file `plans/rows/X408/evidence/build/table.patch` that applies to BASE, and write its exact file list in the report: it is committed first, and is the base of the comparison.
2. T1 to T7 of section 4, red on that state where the plan says they must be.
3. The records and the pure decision, then the hooks at fit, contrast, table, restricted means, repeats, refits, replays and saved results.
4. For each named mutation, apply it, see the test fail, and take it out again.
5. Show that every number equals BASE plus the table change bit for bit, and every status outside the rule too.
6. The harness of section 4 in `plans/rows/X408/evidence/harness/`: worker, comparator, expected decisions, seed schedule, each broken once on development fixtures as the plan lists. A runner brief beside it. Leave the text "Harness commit pending" as it is.
   Then docs and docstrings of section 7, by the rules in `.claude/rules/`.
7. The static tier, ruff, mypy, and every test file that names a function, class or field you changed, or that fits a route through the changed function: find them with a search, not only by module name. Add the memory-guard tests of the same area (test_*memory*) and the tests that list reviewed functions. Run the same list on BASE and compare. A test that passes there and fails on yours is a defect of the build: repair it before you report. Failures from study data that a lean checkout lacks are listed apart. (X334's first build ran only the tests of its changed modules and broke 311 others.)
8. A supported route never loses its interval, record or label unless the plan says so. Leave your scratch files where they are: if a deletion is refused, do not try another command.

Do not sweep the whole test suite, neither on your change nor on the base: CI does that. The lists of step 7 are the limit. When the list of step 7 has more than about 150 files or needs over an hour, run on the base only what fails on yours, and cut the list to the files nearest the change: CI runs the rest. After a repair, rerun the failed tests and the files that the repair touches, not the list. (X334 and X345 spent four hours each on lists of 441 and 715 files, run twice.)

For each new check or guard, run it with every option that changes its inputs (baseline strata, clusters, weights, missing outcomes), at both the first fit and the second paths: fast bootstrap, saved results, replays.

Never change a threshold, seed, law, gate, floor or support label beyond what the plan states, and never weaken an existing test. If a shared test must change, say which and why.
If the plan is wrong, silent or contradicts the code on a point of the rule, do not choose. Finish what does not depend on it, and put the question at the top of your report with a short script that shows it.

End with a report in Markdown: open questions; every departure from the plan with its reason; files changed; each test of section 4 with its mutation and result; the bit-for-bit comparison; commands run with their last lines; what you could not check.
