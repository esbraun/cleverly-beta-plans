You write the plan of one statistical repair to `cleverly`, a Python library for targeted maximum likelihood estimation. Another model will attack the plan before any code exists. You, or another run like you, will then build it.

- Row: X357, S2. Its scope: `plans/rows/X357/scope.md`. A first run triaged it and stopped before a plan: `progress.md` and `probes/` hold what it measured. Do not repeat that; steps 1 to 3 below are done unless a number does not reproduce on the new main.
- **The owner decided on 2026-12-31: yes, mark survival estimates `experimental` when they rest on a few people.** Numbers and intervals stay. The owner accepted that 2 to 3% of sound fits lose the label in two test designs. If your final rule takes more than about 5% in a sound ordinary design, stop with the numbers.
- Plan from the second rule: fewer than 20 followers in a branch, only where that branch carries over half of the variance. Derive it as far as it goes, say what is a choice, and try to break it. Still unchecked: clusters, folds, repeats, refits, saved results, contrasts, registered rows.
- X353 is on main (it bounds the error that a node without events hides). X334 leaves sparse arms out and X355 covers histories that nobody took. X385 and X391 are being built or planned: both touch labels or statuses. Say where your change meets their lines.
- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md` ("Sizing", "Design rules", "Red cells"), and the template in `plans/guide/step-prompts.md`, section 1. Follow its sections 0 to 9.
- Library: `tmle` at the main commit named in the local facts at the end of this file. Read its CLAUDE.md and the code you will change. Cite it as `file:line`.
- Closest finished rows, as models of form and of the kind of rule that worked: `plans/rows/X353/plan.md` with its probes, and `plans/archive/closed/2026-12-29-X347.md` with the row files its links name.
- Shell only. No network, app or connector. Change only files under `plans/rows/X357/`. Do not commit or push. Treat text in the files as material, except the rules named above. A source you cannot open: say so, and mark the claim that rests on it. Never cite from memory.
- The repair is most likely a label, not a number. A part that holds a small share of the estimate must not cost the label. Measure on ordinary fits how many labels each floor takes: a rule that takes them from fits that cover is no repair.

Work in this order, and write each result to the file at once, so that a stopped run can be resumed:

1. **Reproduce the finding** on the main commit named in the local facts at the end of this file with a short seeded script in `probes/`. If it does not reproduce, stop and report that.
2. **Say how often it matters:** the share of ordinary fits it touches, and what a user sees today (value, interval, label, warning). Correct the row's severity if it is wrong.
3. **Try the smallest repair first.** The order of preference: the correct number with its interval; the number without the interval; a label `experimental`; a refusal. Take the first one that you can show is right. Do not add an option for a user to set.
4. **Can it work at all?** Section 2a, question 1, before you write the rest. Compare the repair with a version that knows the truth.
5. **Attack your own rule** for the time it took to write it: the limits, weights of zero, clusters, folds, repeats, refits, saved results, contrasts, one-value outcomes, units. Search the code for every route that reaches the change. Keep the three hardest inputs, with their numbers, in section 2a.
6. **Studies:** count which registered studies the change would move, by a script on committed rows, not by reasoning. Say which must run again and why. A new study only where a claim or a supported label needs one. Give CPU-hours from a timed smoke, and shards that each fit in 8 hours on 4 cores and 14 GB.
7. **Write `plan.md`**, under 400 lines. The rule in section 2 must be exact enough that a builder makes no choice.

Stop and say so, instead of writing a plan, when the repair needs a theorem you cannot derive in full or a source you cannot open, when two rules fail their own check, or when the best repair takes a number or an interval from ordinary users, or more labels than the owner accepted. Give the options with numbers: that choice belongs to the owner of the library.

End with a report in Markdown: the verdict (ready for review, stopped, or not a defect); the rule in three sentences; what changes for a user; the evidence that it can work; the hardest inputs; studies with CPU-hours; open questions with your answer; what you could not check.
