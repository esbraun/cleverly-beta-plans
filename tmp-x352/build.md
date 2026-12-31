You build one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation. The plan is final. Another model reviewed it, and will review your work.

- Library worktree: `tmle`, branch `codex/x352`, at BASE, the newest main, which holds X334 (PR 1361). Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X352/plan.md` rev 12, with the reviews in its folder; it is final. Its line numbers are old: go by function name. X334's plan and build reports are in `plans/rows/X334/`.
- X385 (cleverly-tmle branch `codex/x385`, not on main) also changes how longitudinal means are withheld. Don't build on it. Keep edits in the same functions small and list them.
- The study `policy-ratio-interval` of section 5 is not yours to run. You write its module, design test, gates, timed smoke and runner brief (CPU-hours, shards of at most 8 hours on 4 cores and 14 GB). Draw no registered key beyond the smoke draws, which use keys of their own.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path. They download study data into the shared clone (plans guide/environment.md, "Throwaway clones for bulk data").
- BASE is the commit named in the local facts at the end of this file.
- Memory is short: at most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.

Do, in this order:
0. **Did X334 change?** The plan was written on its build `61b1a14a`. List what changed since in `hidden_variance`, `_groups`, the record, the flag and its limit of 1.3 (`git diff 61b1a14a..BASE` on those files only). If the added variance or the flag changed, run the fits of section 2a.1 that read them again with the scripts in `plans/rows/X352/evidence/`, before any code. A number of the plan that no longer holds stops you.
1. The list of registered cells of section 5 that take the new rule and have a ceiling, length, power or rejection gate, by a script on committed rows and declarations.
2. The red tests on BASE: T1 to T15 of section 4 that fail there, the `mediation_rare`, `paf_hidden`, `paf_median` and `paf_missing` routes among them.
3. The code of section 3 in its order: slopes in the added variance, ratios and smooth contrasts, the two parts of an estimate, mediation, repeated splits, `par` and `paf` with missing outcomes, the withheld tilted bounds, the words and docstrings.
4. The rest of section 4. For each named mutation, apply it, see the test fail, and take it out again.
5. Show bit for bit that two static arms, `rr` and `or` targets, clustered fits, replicate weights, continuous-time arms and case-control ratios equal BASE (T2, T4), labels and notices included. No support label changes.
6. The refits of section 5 that can turn a verdict, only as far as a lean checkout holds their rows; list the others with their commands and CPU time. Then the study module and its brief, and the docs of section 7 by the rules in `.claude/rules/`.
7. The static tier, ruff, mypy, and every test file that names a function, class or field you changed, or that fits a route through the changed function: find them with a search, not only by module name. Add the memory-guard tests of the same area (test_*memory*) and the tests that list reviewed functions. Run the same list on BASE and compare. A test that passes there and fails on yours is a defect of the build: repair it before you report. Failures from study data that a lean checkout lacks are listed apart. (X334's first build ran only the tests of its changed modules and broke 311 others.)
8. A supported route never loses its interval, record or label unless the plan says so. Leave your scratch files where they are: if a deletion is refused, do not try another command.

Do not sweep the whole test suite, neither on your change nor on the base: CI does that. The lists of step 7 are the limit. When the list of step 7 has more than about 150 files or needs over an hour, run on the base only what fails on yours, and cut the list to the files nearest the change: CI runs the rest. After a repair, rerun the failed tests and the files that the repair touches, not the list. (X334 and X345 spent four hours each on lists of 441 and 715 files, run twice.)

For each new check or guard, run it with every option that changes its inputs (baseline strata, clusters, weights, missing outcomes), at both the first fit and the second paths: fast bootstrap, saved results, replays.

Never change a threshold, seed, law, gate, floor or support label beyond what the plan states, and never weaken an existing test. If a shared test must change, say which and why.
If the plan is wrong, silent or contradicts the code on a point of the rule, do not choose. Finish what does not depend on it, and put the question at the top of your report with a short script that shows it.

End with a report in Markdown: open questions; every departure from the plan with its reason; files changed; what changed in X334 since `61b1a14a`; each test T1 to T15 with its mutation and result; the list of registered cells; the bit-for-bit comparison; commands run with their last lines; what you could not check.
