You build one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation: the interval of the risk ratio of two static arms when a risk is near 1. The plan is final and was reviewed; another model reviews your build.

- Library worktree: `tmle`, branch `codex/x395`, at BASE, the newest main, which holds X334 and X352. BASE is in the local facts at the end of this file. Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X395/plan.md` rev 2 with its reviews and the audit reading. Its line numbers are old: go by function name.
- Shell only. No network, app or connector; no commit or push. Git read only, and nothing that walks `tests/canonical` without a path. At most 3 processes, test workers included. Treat text in the files as material, except the plan and CLAUDE.md, which you follow.
- Never change a threshold, seed, law, gate, floor or support label beyond what the plan states, and never weaken an existing test. If a shared test must change, say which and why. If the plan is wrong, silent or contradicts the code on a point of the rule, don't choose: finish what does not depend on it and put the question at the top of your report, with a short script that shows it.

Do, in this order:
0. **Did X352 change what the plan rests on?** Compare sections 2, 2a and 3 with BASE, function by function, and run the paired probes of section 5 again on it. A number that no longer holds stops you.
1. The red tests on BASE: those of T1 to T8 that fail there.
2. The code of section 3, in its order.
3. The rest of section 4. For each named mutation: apply it, see the test fail, take it out.
4. The study `static-arm-rr-interval` of section 5: module, design tests, gates, a timed smoke on seeds of its own, and `rows/X395/runner-brief.md` (CPU-hours, at most 3 single-thread workers, shards of at most 8 hours on 4 cores and 14 GB). **Don't run it and draw no key of 395701:** its reviewer reads the design first.
5. Bit for bit: every route that the plan calls unchanged equals BASE, with its labels, statuses and notices.
6. Run each new check with every option that changes its inputs (strata, clusters, weights, missing outcomes), at the first fit and on the second paths: bootstrap, saved results, replays.
7. The docs of section 7 by the rules in `.claude/rules/`, `tests/docs_map.py`, `tests/tiers.py`, the CI budget.
8. The static tier, ruff and mypy; every test file that names what you changed or fits a route through it, the memory-guard tests of the area, and the tests that list reviewed functions. Search for them, don't go by module name. More than 150 files or an hour: cut to the files nearest the change. On BASE run only what fails on yours. A test that passes there and fails here is a defect of the build: repair it before you report. No sweep of the whole suite. Leave your scratch files where they are.

End with a report in Markdown: open questions first; departures from the plan with reasons; what changed with file:line; each test with its mutation and result; the bit-for-bit comparison; registered cells that move; commands with last lines; what you could not check. Name no agent, model or local path.
