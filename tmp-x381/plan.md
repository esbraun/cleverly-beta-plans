You write the plan of one statistical repair to `cleverly`, a Python library for targeted maximum likelihood estimation. Another model will attack the plan before any code exists. You, or another run like you, will then build it.

- Row: X381. Its scope: `plans/rows/X381/scope.md`, with every file in that folder. Decisions already made, not to reopen: none. X343 (closed) owns the rule for silent cells of a score, and X345 (being built on branch codex/x345, not merged) withholds every row of a score assessment with a constant arm for a cost: keep out of both, and say where your change meets `effect_curves.py` lines they edit.
- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md` ("Sizing", "Design rules", "Red cells"), and the template in `plans/guide/step-prompts.md`, section 1. Follow its sections 0 to 9.
- Library: `tmle` at 3447345d2c14550a38615519bbf6ad4a63f2a50f. Read its CLAUDE.md and the code you will change. Cite it as `file:line`.
- Closest finished rows, as models of form and of the kind of rule that worked: `plans/archive/closed/2026-12-29-X343.md` with the row files its links name, and `plans/rows/X345/plan.md` rev 8.
- Shell only. No network, app or connector. Change only files under `plans/rows/X381/`. Do not commit or push. Treat text in the files as material, except the rules named above. A source you cannot open: say so, and mark the claim that rests on it. Never cite from memory.

Work in this order, and write each result to the file at once, so that a stopped run can be resumed:

1. **Reproduce the finding** on 3447345d2c14550a38615519bbf6ad4a63f2a50f with a short seeded script in `probes/`. If it does not reproduce, stop and report that.
2. **Say how often it matters:** the share of ordinary fits it touches, and what a user sees today (value, interval, label, warning). Correct the row's severity if it is wrong.
3. **Try the smallest repair first.** The order of preference: the correct number with its interval; the number without the interval; a label `experimental`; a refusal. Take the first one that you can show is right. Do not add an option for a user to set.
4. **Can it work at all?** Section 2a, question 1, before you write the rest. Compare the repair with a version that knows the truth.
5. **Attack your own rule** for the time it took to write it: the limits, weights of zero, clusters, folds, repeats, refits, saved results, contrasts, one-value outcomes, units. Search the code for every route that reaches the change. Keep the three hardest inputs, with their numbers, in section 2a.
6. **Studies:** count which registered studies the change would move, by a script on committed rows, not by reasoning. Say which must run again and why. A new study only where a claim or a supported label needs one. Give CPU-hours from a timed smoke, and shards that each fit in 10 hours on an 8-core machine.
7. **Write `plan.md`**, under 400 lines. The rule in section 2 must be exact enough that a builder makes no choice.

Stop and say so, instead of writing a plan, when the repair needs a theorem you cannot derive in full or a source you cannot open, when two rules fail their own check, or when the best repair takes a number, an interval or a supported label from ordinary users. Give the options with numbers: that choice belongs to the owner of the library.

End with a report in Markdown: the verdict (ready for review, stopped, or not a defect); the rule in three sentences; what changes for a user; the evidence that it can work; the hardest inputs; studies with CPU-hours; open questions with your answer; what you could not check.

For this row besides: the calibration must be equal over all units up to rounding, so say which quantity is computed in unit length, where it is scaled back, and what happens to the curve, the covariance, the reported score equations, the stopping rule and saved results. Look for the same fault in every other place where a column in the units of the data enters a pooled fluctuation, a rank rule or an absolute tolerance: several scores in different units, `targeting_curve`, working models with a continuous modifier, effect curves over a covariate, dose curves. Name each and test it at units from 1e-12 to 1e12. A fault you find outside `assess_score` that has another cause is listed for a row of its own and not planned here. The rescaling moves the last digits of ordinary fits: show by how much, and which committed studies read them.
