You build one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation. The plan is final. Another model wrote it, and one will review your work.

- Library worktree: `tmle`, branch `codex/x366`, at BASE. Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X366/plan.md`, rev 3, at 9d4a174251d469c482affecc4abd68e51245f6e4, with scope.md, the scripts and reference numbers beside it, and the last check file: `plans/rows/X366/independent-plan-review-repeat-check.md`.
- Shared files another branch also edits: `src/cleverly/estimators/tmle.py` (X345 on codex/x345, X353 on claude/project-thread-qe7h19, later X385), `ctmle.py`, `inference/bootstrap.py` and `inference/results.py` (X334 on codex/x334). Keep your edits small there, and name each function you touch in the report.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path. They download study data into the shared clone (plans guide/environment.md, "Throwaway clones for bulk data").
- BASE is the commit named in the local facts at the end of this file.
- Memory is short: at most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.

Do, in the plan's order of work:
1. Anything the plan wants settled before code: the plan cites 3447345d. Go through every place of section 3 on BASE and say where it moved, and whether its meaning or a status order changed. Then try `probes/trial.patch` on a copy: it is evidence and not the build. Also do section 5's check of the smallest weight of every weighted design, and write the list to `scratch/`.
2. The code, exactly as the rule in section 2 and the list in section 3 say. Use what the library has before you write a helper. No extra options, no refactor outside the change.
3. The tests of section 4. For each named mutation, apply it, see the test fail, and take it out again. Compare with the plan's reference numbers.
4. Show that fits the plan does not touch keep their estimates, standard errors and intervals bit for bit against BASE.
5. Docs and docstrings of section 7, by the rules in `.claude/rules/`.
6. This row has no study. Run both null controls of the plan and the reviews' `rule.py`, `allfail.py`, `later.py`, `reuse.py`, `change.py`, `cause.py`, `paired.py` and `sim.py` on BASE and on your change, and put the comparison in the report.
7. The static tier, ruff, mypy, and every test file that names a function, class or field you changed, or that fits a route through the changed builder: find them with a search, not only by module name. Add the memory-guard tests of the same area (test_*memory*) and the tests that list reviewed functions. Run the same list on BASE and compare. A test that passes there and fails on yours is a defect of the build: repair it before you report. Failures from study data that a lean checkout lacks are listed apart. (X334's first build ran only the tests of its changed modules and broke 311 others.)
8. A working model with a weightless fold stays without its interval, as on BASE: rule R7 left the plan (X397). A supported route never loses its interval, record or label unless the plan says so. Leave your scratch files where they are: if a deletion is refused, do not try another command.

Do not sweep the whole test suite, neither on your change nor on the base: CI does that. The lists of step 7 are the limit. When the list of step 7 has more than about 150 files or needs over an hour, run on the base only what fails on yours, and cut the list to the files nearest the change: CI runs the rest. After a repair, rerun the failed tests and the files that the repair touches, not the list. (X334 and X345 spent four hours each on lists of 441 and 715 files, run twice.)

For each new check or guard, run it with every option that changes its inputs (baseline strata, clusters, weights, missing outcomes), at both the first fit and the second paths: fast bootstrap, saved results, replays.

Never change a threshold, seed, law, gate, floor or support label beyond what the plan states, and never weaken an existing test. If a shared test must change, say which and why.
If the plan is wrong, silent or contradicts the code on a point of the rule, do not choose. Finish what does not depend on it, and put the question at the top of your report with a short script that shows it.

End with a report in Markdown: open questions; every departure from the plan with its reason; files changed; each test of section 4 with its mutation and result; the bit-for-bit comparison; commands run with their last lines; what you could not check.
