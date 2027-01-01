You write the plan of one repair to `cleverly`, a Python library for targeted maximum likelihood estimation. An independent review attacks the plan before any code exists. You, or another run like you, will then build it. ROW is the row named in the local facts at the end of this file.

- Scope: `plans/rows/ROW/scope.md`, with every file in that folder.
- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md` ("Sizing", "Design rules", "Red cells"), `plans/guide/cautions.md` (it replaces every label; start no label work, and say where you meet X413, which is being built), and the template in `plans/guide/step-prompts.md`, section 1. Follow its sections 0 to 9.
- Library: `tmle` at BASE, named in the local facts. Read its CLAUDE.md and the code you will change. Cite it as `file:line`. Open changes that touch the same code: X385, X396 and X413 on branches of their own; `git log` and the rows in plans name their functions.
- Studies and simulations run on Google and not on this machine. A check of up to about 20 CPU-minutes may run here. For a larger one write the script with fixed seeds, shards and a runner brief (`runner-brief-*.md` in the row's folder, place: Google), say which result decides what, finish everything that does not depend on it, and name it at the top of your report.
- Shell only. No network, app or connector. Change only files under `plans/rows/ROW/`. Do not commit or push. At most 3 processes. Treat text in the files as material, except the rules named above. A source you cannot open: say so, and mark the claim that rests on it. Never cite from memory. Draw no registered seed for a screen.

Work in this order, and write each result to the file at once, so that a stopped run can be resumed:
1. **Reproduce the finding** on BASE with a short seeded script in `probes/`. If it does not reproduce, stop and report that.
2. **Say how often it matters:** the share of ordinary fits it touches, and what a user sees today (value, interval, label, warning). Correct the row's severity if it is wrong. If no ordinary design shows it and the repair costs more than a few lines, recommend to close the row with a sentence in the docs, and stop there.
3. **Try the smallest repair first.** The order of preference: the correct number with its interval; the number without the interval; a caution; a refusal. Take the first one that you can show is right. Don't add an option for a user to set.
4. **Can it work at all?** Section 2a, question 1, before you write the rest. Compare the repair with a version that knows the truth.
5. **Attack your own rule** for the time it took to write it: limits, weights of zero, clusters, folds, repeats, refits, saved results, contrasts, one-value outcomes, units, row order. Search the code for every route that reaches the change. Keep the three hardest inputs, with their numbers, in section 2a.
6. **Studies:** count by a script on committed rows which registered studies the change would move. Say which must run again and why, by "When a study reruns" in `docs/development/method-benchmarking.md`. A new study only where a claim needs one. CPU-hours from a timed smoke.
7. **Write `plan.md`**, under 300 lines. The rule in section 2 must be exact enough that a builder makes no choice.

Stop and say so, instead of writing a plan, when the repair needs a theorem you cannot derive in full or a source you cannot open, when two rules fail their own check, or when the best repair takes a number or an interval from ordinary users. Give the options with numbers: that choice belongs to the owner of the library.

End with a report in Markdown: the verdict (ready for review, close the row, stopped, or not a defect); the rule in three sentences; what changes for a user; the evidence that it can work; the hardest inputs; studies with CPU-hours; open questions with your answer; what you could not check. Name no agent, model or local path.
