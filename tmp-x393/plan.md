You write the plan of one statistical repair to `cleverly`, a Python library for targeted maximum likelihood estimation. Another model will attack the plan before any code exists. You, or another run like you, will then build it.

- Row: X393. Its scope: `plans/rows/X393/scope.md`, with every file in that folder. Decisions already made, not to reopen: the jackknife of `LTMLE` belongs to `plans/rows/X369/plan.md` rev 3, sections 3.5 and T7, which makes such a refit a failed refit and withholds the interval. It has no code yet and is being read by another reviewer, so check on plans whether it changed. This row is about the other routes: the point TMLE's jackknife and the replicate refits of both estimators. Take that rule unless a route gives a reason against it.
- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md` ("Sizing", "Design rules", "Red cells"), and the template in `plans/guide/step-prompts.md`, section 1. Follow its sections 0 to 9.
- Library: `tmle` at fcae02df915bfdb07c1e94d8c87d6d709453331f. Read its CLAUDE.md and the code you will change. Cite it as `file:line`.
- Closest finished rows, as models of form and of the kind of rule that worked: `plans/archive/closed/2026-12-29-X347.md` with the row files its links name, and `plans/rows/X369/plan.md` for the refit routes.
- Shell only. No network, app or connector. Change only files under `plans/rows/X393/`. Do not commit or push. Treat text in the files as material, except the rules named above. A source you cannot open: say so, and mark the claim that rests on it. Never cite from memory.
- Start with what the full fit does today when its own targeting did not converge, for each estimator. A refit should follow the same reading unless you can show a reason against it.
- Measure how often a refit does not converge with default settings: ordinary laws, few events, weights, few clusters. A forced case alone does not settle the rule.
- If one unconverged refit of many withholds an interval that is right, say what that costs, and compare it with a warning that gives the number.
- One convergence flag may be set although the score is solved to a harmless level. Measure the score that is left, not the flag alone.

Work in this order, and write each result to the file at once, so that a stopped run can be resumed:

1. **Reproduce the finding** on fcae02df915bfdb07c1e94d8c87d6d709453331f with a short seeded script in `probes/`. If it does not reproduce, stop and report that.
2. **Say how often it matters:** the share of ordinary fits it touches, and what a user sees today (value, interval, label, warning). Correct the row's severity if it is wrong.
3. **Try the smallest repair first.** The order of preference: the correct number with its interval; the number without the interval; a label `experimental`; a refusal. Take the first one that you can show is right. Do not add an option for a user to set.
4. **Can it work at all?** Section 2a, question 1, before you write the rest. Compare the repair with a version that knows the truth.
5. **Attack your own rule** for the time it took to write it: the limits, weights of zero, clusters, folds, repeats, refits, saved results, contrasts, one-value outcomes, units. Search the code for every route that reaches the change. Keep the three hardest inputs, with their numbers, in section 2a.
6. **Studies:** count which registered studies the change would move, by a script on committed rows, not by reasoning. Say which must run again and why. A new study only where a claim or a supported label needs one. Give CPU-hours from a timed smoke, and shards that each fit in 8 hours on 4 cores and 14 GB.
7. **Write `plan.md`**, under 400 lines. The rule in section 2 must be exact enough that a builder makes no choice.

Stop and say so, instead of writing a plan, when the repair needs a theorem you cannot derive in full or a source you cannot open, when two rules fail their own check, or when the best repair takes a number, an interval or a supported label from ordinary users. Give the options with numbers: that choice belongs to the owner of the library.

End with a report in Markdown: the verdict (ready for review, stopped, or not a defect); the rule in three sentences; what changes for a user; the evidence that it can work; the hardest inputs; studies with CPU-hours; open questions with your answer; what you could not check.
