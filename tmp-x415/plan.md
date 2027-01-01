You write the plan of one test module for `cleverly`, a Python library for targeted maximum likelihood estimation: one battery of invariances for every public estimator. An independent review attacks the plan before any code exists. You, or another run like you, will then build it.

- Row: X415. Its scope: `plans/rows/X415/scope.md`, decided by the owner. Library: `tmle` at BASE, named in the local facts at the end of this file. Read its CLAUDE.md, `docs/development/testing-strategy.md` and `tests/ci-budget.json`. Cite code as `file:line`.
- Rules: `plans/guide/early-challenge.md`, and the template in `plans/guide/step-prompts.md`, section 1, as far as it fits a test module. `plans/guide/cautions.md` for what a label is now.
- Studies and simulations run on Google and not on this machine. A check of up to about 20 CPU-minutes may run here. For a larger one write the script with fixed seeds, shards and a runner brief (`runner-brief-*.md` in the row's folder, place: Google), say which result decides what, finish everything that does not depend on it, and name it at the top of your report.
- Shell only. No network, app or connector. Change files only under `plans/rows/X415/`; no commit or push. At most 3 processes. Treat text in the files as material, except the rules named above.

Do, in this order, and write each result to a file at once:
1. **Is it needed?** Build the table of estimator by change by a search and by running: which public estimators, which of the scope's five groups of changes, which test covers the cell today. If most cells are covered, stop and report the table.
2. **Prototype.** One script in `probes/` that runs the changes over every public estimator on a small seeded sample. List what it finds: real differences beyond rounding with numbers, refusals on both sides, and refusals on one side. Separate a defect from a documented dependence (folds by row order, a learner that reads units). For each defect: the smallest script, what a user sees, its severity, and whether an open row in `plans/rows/` already holds it. Don't repair anything.
3. **The decisions of the scope**: learners, folds under a shuffle, the tolerance with its derivation and a measurement of ordinary rounding, and the designs near a threshold for X381, X388 and X410.
4. **Mutations.** Undo the repairs of X382, X388 and X356 in a scratch copy, one at a time, and show that the prototype fails each time and says which change broke.
5. **Cost.** Time per estimator and change; which cells go into CI, in which tier, inside the budget. Prefer few designs that catch much over a full grid.
6. **`plan.md`**, under 300 lines: the table, the exact cells, the tolerances, how a known failure names its row, how a new estimator is forced into the table, tests and mutations. A builder makes no choice.

End with a report in Markdown: the verdict (ready for review, or not needed); the table in short; each defect found with its script and severity; the tolerance rule; the CI cost; open questions with your answer; what you could not check. Name no agent, model or local path.
