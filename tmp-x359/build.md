You build one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation. The plan is final. Another model wrote it, and one will review your work.

- Library worktree: `tmle`, branch `codex/x359`, at BASE. Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X359/plan.md`, rev 5, at c230462fe465b1a89f5050e283d5214860186e1c, with scope.md, the scripts and reference numbers beside it, and the last check file: `plans/rows/X359/independent-plan-review-repeat-check.md`. Follow its order of section 8, steps 1 to 6.
- Shared files another branch also edits: `src/cleverly/estimators/tmle.py` (X366 on codex/x366, X353 on claude/project-thread-qe7h19, later X385), `inference/influence.py`, `inference/bootstrap.py` and `inference/results.py` (X334 on codex/x334), `_support.py` and the study page of `projection-methods`. Keep your edits small there, and name each function you touch in the report.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path. They download study data into the shared clone (plans guide/environment.md, "Throwaway clones for bulk data").
- BASE is the commit named in the local facts at the end of this file.
- Memory is short: at most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.

Do, in the plan's order of work:
1. Anything the plan wants settled before code: the plan cites an older commit. Go through every place of section 3 on BASE and say where it moved, and whether its meaning or a status order changed. X345 and X366 came after the plan: say where they meet it. Then the end condition of section 2a.4: the library's point and first-order curve must reproduce the reference (`evidence-check/ref9.py`) at 1e-8 of a standard error. If they do not, stop and report.
2. The code, exactly as the rule in section 2 and the list in section 3 say. Use what the library has before you write a helper. No extra options, no refactor outside the change.
3. The tests of section 4. For each named mutation, apply it, see the test fail, and take it out again. Compare with the plan's reference numbers.
4. Show that fits the plan does not touch keep their estimates, standard errors and intervals bit for bit against BASE.
5. Docs and docstrings of section 7, by the rules in `.claude/rules/`.
6. Studies (section 5). Do in this order and stop where told: the study's own checks, the control's joint mutation, a smoke of each new or changed group with a few draws, and the few-cluster probe's script with its planted shift. Run NO pilot of 10,000 draws, no probe at full size and no declared run here: they run on other machines from your commit. Leave for each an exact command, seeds, shards for 4 cores and 14 GB under 8 hours, the expected CPU-hours from a timed smoke, and the rule that turns the pilot into a size, written down before any draw is read. Write them to `scratch/runner-brief.md`.
7. The static tier, ruff, mypy, and every test file that names a function, class or field you changed, or that fits a route through the changed builder: find them with a search, not only by module name. Add the memory-guard tests of the same area (test_*memory*) and the tests that list reviewed functions. Run the same list on BASE and compare. A test that passes there and fails on yours is a defect of the build: repair it before you report. Failures from study data that a lean checkout lacks are listed apart. (X334's first build ran only the tests of its changed modules and broke 311 others.)
8. A supported route never loses its interval, record or label unless the plan says so (a spline reduction does, section 3.10). Until the study has run and passed, a label that rests on it stays as the plan orders for that time; if the plan is silent on it, ask. Leave your scratch files where they are: if a deletion is refused, do not try another command.

Do not sweep the whole test suite, neither on your change nor on the base: CI does that. The lists of step 7 are the limit. When the list of step 7 has more than about 150 files or needs over an hour, run on the base only what fails on yours, and cut the list to the files nearest the change: CI runs the rest. After a repair, rerun the failed tests and the files that the repair touches, not the list. (X334 and X345 spent four hours each on lists of 441 and 715 files, run twice.)

For each new check or guard, run it with every option that changes its inputs (baseline strata, clusters, weights, missing outcomes), at both the first fit and the second paths: fast bootstrap, saved results, replays.

Never change a threshold, seed, law, gate, floor or support label beyond what the plan states, and never weaken an existing test. If a shared test must change, say which and why.
If the plan is wrong, silent or contradicts the code on a point of the rule, do not choose. Finish what does not depend on it, and put the question at the top of your report with a short script that shows it.

End with a report in Markdown: open questions; every departure from the plan with its reason; files changed; each test of section 4 with its mutation and result; the bit-for-bit comparison; commands run with their last lines; what you could not check.
