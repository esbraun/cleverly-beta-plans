You register three finished simulation studies in `cleverly`, a Python library for targeted maximum likelihood estimation. The method they test is built and reviewed. Another model will review your work.

- Library worktree: `tmle`, branch `codex/x334-registration`, at BASE `0a9a8bf6f3423a9887a63240b5f62c2244985708`. Read its CLAUDE.md first, then `docs/development/method-benchmarking.md`, `docs/development/testing-strategy.md` and the pages they name for your files.
- Specification: `plans/rows/X334/registration.md`, all seven points. Then `plans/rows/X334/studies/`, `design-review-3.md` and the plan where the specification points to them.
- Two studies are complete in the worktree: `correlated-contrast-interval` and `hazard-time-varying-multinode`. The files of `mtp-policy-variance` arrive later on the same pattern: build its definition, tests, page and ledger rows now, and leave its artifacts and numbers open in one named place each, listed in the report. No made-up number, no placeholder that a reader or a test could take for a result.
- No study draw. No change to a gate, limit, seed, count, label, support row or result, nor to library code under `src/`.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path. They download study data into the shared clone (plans guide/environment.md, "Throwaway clones for bulk data").
- BASE is the commit named in the local facts at the end of this file.
- Memory is short: at most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.

Do, in this order:
1. List what the old run of each study left in code, tests, ledgers, pages and grid, by a search, with the file and line. This list is what you empty.
2. One definition a study (point 1), with the driver behind `regenerate.py`. Show in a dry run that its seeds, shards and collection equal the declared ones, without a fit.
3. The recomputed verdicts (point 2). For each control, change one committed row in memory, see the test turn red, and restore it: reported coverage, length, the `supported` subset, the flag share, the parts. Recompute every gate of `gates.csv` from the fits by a second short script of your own that shares no code with the study, and compare.
4. Smaller files (points 3 and 4): every verdict and printed number equal before and after; list what was dropped, with sizes.
5. Pages and ledgers (points 5 and 6), by the rules in `.claude/rules/`; screens and audits written by their own tools only.
6. The checks that the specification lists, for the three studies.
7. The static tier, ruff, mypy, and every test file that names a function, class or field you changed, or that fits a route through the changed function: find them with a search, not only by module name. Add the memory-guard tests of the same area (test_*memory*) and the tests that list reviewed functions. Run the same list on BASE and compare. A test that passes there and fails on yours is a defect of the build: repair it before you report. Failures from study data that a lean checkout lacks are listed apart. (X334's first build ran only the tests of its changed modules and broke 311 others.)
8. A supported route never loses its interval, record or label unless the plan says so. Leave your scratch files where they are: if a deletion is refused, do not try another command.

Do not sweep the whole test suite, neither on your change nor on the base: CI does that. The lists of step 7 are the limit. When the list of step 7 has more than about 150 files or needs over an hour, run on the base only what fails on yours, and cut the list to the files nearest the change: CI runs the rest. After a repair, rerun the failed tests and the files that the repair touches, not the list. (X334 and X345 spent four hours each on lists of 441 and 715 files, run twice.)

For each new check or guard, run it with every option that changes its inputs (baseline strata, clusters, weights, missing outcomes), at both the first fit and the second paths: fast bootstrap, saved results, replays.

Never change a threshold, seed, law, gate, floor or support label beyond what the plan states, and never weaken an existing test. If a shared test must change, say which and why.
If the plan is wrong, silent or contradicts the code on a point of the rule, do not choose. Finish what does not depend on it, and put the question at the top of your report with a short script that shows it.

End with a report in Markdown: open questions; every departure from the plan with its reason; files changed; each test of section 4 with its mutation and result; the bit-for-bit comparison; commands run with their last lines; what you could not check.
