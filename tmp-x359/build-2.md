You build one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation. The plan is final. Another model wrote it, and one will review your work.

- Library worktree: `tmle`, branch `codex/x359`, at aa4adcf4. Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X359/plan.md`, rev 5, at c230462fe465b1a89f5050e283d5214860186e1c, with scope.md, the scripts and reference numbers beside it, and the last check file: `plans/rows/X359/independent-plan-review-repeat-check.md`. Follow its order of section 8, steps 1 to 6.
- Shared files another branch also edits: `src/cleverly/estimators/tmle.py` (X366 on codex/x366, X353 on claude/project-thread-qe7h19, later X385), `inference/influence.py`, `inference/bootstrap.py` and `inference/results.py` (X334 on codex/x334), `_support.py` and the study page of `projection-methods`. Keep your edits small there, and name each function you touch in the report.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path. They download study data into the shared clone (plans guide/environment.md, "Throwaway clones for bulk data").
- BASE is the commit named in the local facts at the end of this file.
- Memory is short: at most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.

**You continue a build.** The library worktree starts at aa4adcf4 on `codex/x359`, unfinished work on BASE: the code of the two forms and the guard routing is there, tests, docs and study checks are not. `plans/rows/X359/build-report.md` says what was done, what stands on BASE and what was measured. Read the change critically before you go on. It has three small ruff errors.

**The decision on section 2a.4 (2026-12-30, taken after the numbers were seen; say so in your report).** The limit of 1e-8 of a standard error stays. What it is applied to is made exact, because the plan did not say it:

- Point: the gap over the standard error, as before.
- Curve: the root mean square of the row gaps over the SD of the reference column. That bounds the change of the standard error, which is what the unit in the plan means. The largest single row is reported next to it and does not decide: a row enters the estimate with weight 1/n, and on `strata` seed 0 the reference itself moves by 3.8e-8 between two equal codings of its basis.
- A draw counts only when the reference's own solve converges. Where it does not, the library must report a failed solve too, and the next seed takes the draw's place, so that each law keeps five draws and the three named cases of section 2a.4 stay covered.
- For `strata` seed 0, solve the bounded tilt once in extended precision (or with one more Newton step in exact residual arithmetic) and report how far the library and the double-precision reference each are from it, in the largest row. This is evidence for the reviewer. If the library is the one that is clearly further off, find out why before you go on.
- Change `compare.py` to this measure, keep the old one printed, and show that BASE still fails on every guarded draw of the main laws.

If the point or this curve measure fails on a draw that counts, stop and report. Otherwise do the rest of the list below.

Do, in the plan's order of work:
1. Anything the plan wants settled before code: the plan cites an older commit. Go through every place of section 3 on BASE and say where it moved, and whether its meaning or a status order changed. X345 and X366 came after the plan: say where they meet it. An earlier run made this mapping and a script for the comparison below: `plans/rows/X359/evidence/build/`. Check them and use them.
2. The code, exactly as the rule in section 2 and the list in section 3 say. Use what the library has before you write a helper. No extra options, no refactor outside the change. Then check the end condition of section 2a.4 on the new code: its point and first-order curve must reproduce the reference (`evidence-check/ref9.py`) at 1e-8 of a standard error. Measure it as the decision above says.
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
