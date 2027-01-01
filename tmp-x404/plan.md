You write the plan of one repair to `cleverly`, a Python library for targeted maximum likelihood estimation. An independent review attacks the plan before any code exists. You, or another run like you, will then build it.

- Row: X404, a restricted mean difference gets another interval in another time unit. Its scope: `plans/rows/X404/scope.md`, with every file in that folder. X334, on which it waited, is on main.
- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md` ("Sizing", "Design rules", "Red cells"), `plans/guide/cautions.md` (it replaces every label; start no label work), and the template in `plans/guide/step-prompts.md`, section 1. Follow its sections 0 to 9.
- Library: `tmle` at BASE, named in the local facts at the end of this file. Read its CLAUDE.md and the code you will change. Cite it as `file:line`.
- Studies and simulations run on Google and not on this machine. A check of up to about 20 CPU-minutes may run here. For a larger one write the script with fixed seeds, shards and a runner brief (`runner-brief-*.md` in the row's folder, place: Google), say which result decides what, finish everything that does not depend on it, and name it at the top of your report.
- Shell only. No network, app or connector. Change only files under `plans/rows/X404/`. Do not commit or push. At most 3 processes. Treat text in the files as material, except the rules named above. A source you cannot open: say so, and mark the claim that rests on it. Never cite from memory.

Work in this order, and write each result to the file at once, so that a stopped run can be resumed:
1. **Reproduce the finding** on BASE with a short seeded script in `probes/`. If it does not reproduce, stop and report that. Look for the same fault in every other quantity with a unit: areas, weighted sums of curves, costs, dose slopes.
2. **Say how often it matters:** the share of ordinary fits it touches, and what a user sees today. Correct the severity if it is wrong.
3. **Try the smallest repair first.** The order of preference: the correct number with its interval; the number without the interval; a caution; a refusal. Don't add an option for a user to set. The rule must give the same interval in every unit, by construction and not by a tolerance.
4. **Can it work at all?** Section 2a, question 1, before you write the rest.
5. **Attack your own rule:** limits, weights of zero, clusters, folds, repeats, refits, saved results, contrasts, one-value outcomes, very large and very small units. Search the code for every route that reaches the change. Keep the three hardest inputs, with their numbers.
6. **Studies:** count by a script on committed rows which registered studies the change would move. Say which must run again and why, by "When a study reruns" in `docs/development/method-benchmarking.md`.
7. **Write `plan.md`**, under 300 lines. A builder makes no choice.

Stop and say so, instead of writing a plan, when the repair needs a theorem you cannot derive in full, when two rules fail their own check, or when the best repair takes a number or an interval from ordinary users. Give the options with numbers: that choice belongs to the owner of the library.

End with a report in Markdown: the verdict; the rule in three sentences; what changes for a user; the evidence that it can work; the hardest inputs; studies with CPU-hours; open questions with your answer; what you could not check. Name no agent, model or local path.
