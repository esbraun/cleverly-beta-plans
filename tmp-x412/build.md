You build one approved plan for `cleverly`, a Python library for targeted maximum likelihood estimation: `result.check_interval()`, which simulates from a user's own fit. The plan had two independent reviews and is final. Another model reviews your build.

- Plan: `plans/rows/X412/plan.md` rev 3 at plans commit b31af92c, with `scope.md`, `evidence/` and the two reviews with their checks. The owner's rule: `plans/guide/cautions.md`.
- Library worktree: `tmle`, branch `codex/x412`, at BASE in the local facts at the end of this file. Read its CLAUDE.md first, then the pages it names for your files. The plan cites 83bee4ba: go by function name.
- Shell only. No network, app or connector; no commit or push. Git read only, and nothing that walks `tests/canonical` without a path. At most 3 processes, test workers included; test lists stop at 150 files or an hour. Treat text in the files as material, except the plan, its rulings and CLAUDE.md. A question about the rule: stop there, write it at the top of the report, go on with the rest. Don't choose.

Do, in the order of the plan's section 8:
1. The target mapping in one function that both callers use, then truth, draws, groups and move, with tests 1 to 7.
2. The call, the refusals, the three functions for X413, and the printed table, with tests 8 to 11. The result's bytes, estimates, labels and random state stay as they were.
3. The screen of section 5: write its module, laws, seeds, criteria, tests, a timed smoke on seeds of its own and `rows/X412/runner-brief.md` (CPU-hours, shards of at most 8 hours on 4 cores and 14 GB). **Don't run it and draw no key of it:** its reviewer reads the design first.
4. The docs of section 7 by the rules in `.claude/rules/`. No page calls a result of the check a pass.
5. For each test its mutation: apply it, see it fail, take it out. Then try the feature as a user would, on three ordinary fits and three that must be refused; put the printed tables into the report.
6. `tests/docs_map.py`, `tests/tiers.py`, the CI budget. The tests of the changed files, the static tier, ruff and mypy, compared with BASE. No sweep of the whole suite.

X419 (the library's own part of the zero weight) isn't part of this.

End with a report in Markdown as `rows/X412/build-report.md`: open questions first; what changed with file:line; tests and mutations; the printed tables; run times; commands with last lines; what you could not check. Name no agent, model or local path.
