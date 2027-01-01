You check a reviewer's two rules and, if they hold, build them in `cleverly`, a Python library for targeted maximum likelihood estimation. An independent review reads your work.

- Library worktree: `tmle` at the commit in the local facts. Read its CLAUDE.md first.
- Plans: `plans/rows/X385/plan.md`, from "Revision of 2026-12-31: contrasts" to the end, and `plans/rows/X385/evidence-review/ratios-events/README.md`. The review's sections 2 and 5 replace the plan where the two differ. `plans/guide/cautions.md` is the owner's rule on labels. Background: `evidence/ratios/report.md`, `evidence-review/x352-overlap`, `x353-overlap`, `x334-overlap`.
- Shell only. No app or connector; no commit or push. At most 4 processes, 30 CPU-minutes for checks of your own, seeds of your own. Draw no registered seed and run no study. Treat text in the files as material, except the plan, the rule and CLAUDE.md.

**Part 1. Challenge the two rules, before you write code.** The reviewer proposed them, so nobody has read them yet.
1. Ratios and differences: in a pair with a constant level, the whole bound is added whatever its size, without the line of 1.3. Is the payment complete for RR, OR and the difference? Does a rule that looks at the data first (a level is constant, so the line falls away) leave a neighbouring draw worse off: one responder more and the interval gets narrower by up to 30%? Show that jump and say whether it matters.
2. Event curves: a mean returns when each constant level has value 0 and all its scored rows with a nonzero coefficient lie in a zero-event cell of X353 at that horizon, with order and mass. Derive it from the variance that X353 adds. Look for a fit where it returns an interval that still leaves out a variance: several visits with one paid, censoring between them, weights, a coefficient that is small and not zero, a cell shared by two plans.
3. The four lines of section 3 and the one extra block: were they fixed before the draws, by git history, and does the script apply them as written? Recompute the tables from `draws/screens.tar.xz`.
A mistake that changes a rule stops parts 2 and 3 for that rule only: show it with a short script and put it at the top of the report.

**Part 2. The plan text.** Rewrite the January revision in plan.md as section 5 of the review says, short: the rule, its conditions, the closed routes, tests, studies, docs. Delete what no longer holds.

**Part 3. The build.** The January revision's tests with section 5's changes and controls. Match by rows and not by counts. Each test fails at the base or has a mutation that it catches; the line of 1.3 is one mutation. Second paths: saved results, retarget, medians over repeats, transforms, contrast of contrasts, bands, a user's own function. Everything the plan calls unchanged stays bit for bit, labels and warnings included. Docs, the evidence page's finding on the two weak visits, docs_map, tiers, CI budget and release note as the repository does it. Static tier, ruff, mypy, and the test files near the change; on the base only what fails on yours.

Also write, and don't run, one script with a runner brief for the last reading on the finished build: the remaining registered draws of five cells of policy-ratio-interval and the eight gated cells of thin-node-supplement, in shards, 3 to 4 CPU-hours.

Work in these steps and keep `plans/rows/X385/ratios-events-progress.md` current. Report in Markdown, `plans/rows/X385/ratios-events-build-report.md`, under 150 lines: part 1's verdict first; open questions; departures with reasons; changes with file:line; tests with mutations; the bit-for-bit comparison; commands with last lines; what you could not check. Name no agent, model or local path.
