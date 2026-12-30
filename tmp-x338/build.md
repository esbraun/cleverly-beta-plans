You build one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation. The plan is final. Another model reviewed it, and one will review your work.

- Library worktree: `tmle`, branch `codex/x338`, at BASE. Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X338/plan.md`, rev 10, with `independent-plan-review-repeat.md`, `independent-plan-review-check.md`, `probes/` and `evidence/` beside it. The rule and both cuts are final. The owner has accepted the lost intervals (section "Owner decision"): read it as answered yes. Read section 5 with the sentence on gross losses above 1% in any other ordinary design.
- The plan cites lines at fcae02df and 3447345d. BASE is newer (X380 and others): find each anchor again and list in the report where one moved in meaning, not only in line.
- Shared files other branches also edit: `longitudinal/estimator.py`, `sequential.py`, `hazard.py`, `inference/influence.py`, `inference/results.py` (X353 on claude/project-thread-qe7h19, X334 on codex/x334, X381 on codex/x381, X394). They may merge first. Keep your edits small there, and name each function you touch in the report.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path. They download study data into the shared clone (plans guide/environment.md, "Throwaway clones for bulk data").
- BASE is the commit named in the local facts at the end of this file.
- Memory is short: at most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.

Do, in the plan's order:
1. **The rule**, sections 2 and 3: the omission and reach of each working-model, blip and inner coefficient, the status order, the isolation of the inner fit, derived functions, replays, refits, warnings. Use the helpers of `_omission.py` that the library has. No extra option, no refactor outside the change.
2. **The tests** T1 to T10 of section 4, with the hand numbers of the plan. For each mutation the plan names, apply it, see the test fail, and take it out again.
3. Show that nothing else moves: points, reported curves, plug-in spreads, statuses and labels of every fit without a joint hit are the same bit for bit against BASE, over all admitted engines, means and plan contrasts included. List each fit that loses an interval, with its R and H.
4. Plots, summaries and assessment of section 6, docs and docstrings of section 7, by the rules in `.claude/rules/`. The new evidence page and grid entries wait for the study: name them in the report as open.
5. **Study code** of section 5: the driver and laws of `msm-cumulative-bound`, its gates and sizing with their tests, and the few-event change (`before()`). Do not register or declare it, and freeze no pilot numbers.
6. **Two scripts for other machines**, each resumable by draw number, checkpointing, with single-threaded workers, and tried here on at most 20 draws per part: (a) the build probes, 2,000 pairs each of C2, C3, C4, C9 and E2 in phase 0, with the summary that section 5 asks for, C4's reference first; (b) the registered audit, steps 1 to 6 of "Registered studies and X54", with its projected cost after 200 draws and its cap of 100 CPU-hours. Do not run either in full. Write the exact commands, the expected hours and the memory into the report.
7. The static tier, ruff, mypy, and every test file that names a function, class or field you changed, or that fits a route through the changed builder: find them with a search, not only by module name. Add the memory-guard tests of the same area (test_*memory*) and the tests that list reviewed functions. Run the same list on BASE and compare. A test that passes there and fails on yours is a defect of the build: repair it before you report. Failures from study data that a lean checkout lacks are listed apart. (X334's first build ran only the tests of its changed modules and broke 311 others.)
8. A supported route never loses its interval, record or label unless the plan says so. Leave your scratch files where they are: if a deletion is refused, do not try another command.

Do not sweep the whole test suite, neither on your change nor on the base: CI does that. The lists of step 7 are the limit. When the list of step 7 has more than about 150 files or needs over an hour, run on the base only what fails on yours, and cut the list to the files nearest the change: CI runs the rest. After a repair, rerun the failed tests and the files that the repair touches, not the list. (X334 and X345 spent four hours each on lists of 441 and 715 files, run twice.)

For each new check or guard, run it with every option that changes its inputs (baseline strata, clusters, weights, missing outcomes), at both the first fit and the second paths: fast bootstrap, saved results, replays.

Never change a threshold, seed, law, gate, floor or support label beyond what the plan states, and never weaken an existing test. If a shared test must change, say which and why.
If the plan is wrong, silent or contradicts the code on a point of the rule, do not choose. Finish what does not depend on it, and put the question at the top of your report with a short script that shows it.

End with a report in Markdown: open questions; every departure from the plan with its reason; files changed; each test of section 4 with its mutation and result; the bit-for-bit comparison; commands run with their last lines; what you could not check.
