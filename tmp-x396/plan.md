You write the plan of one statistical repair, which closes two rows, to `cleverly`, a Python library for targeted maximum likelihood estimation. Another model will attack the plan before any code exists. You, or another run like you, will then build it.

- Rows: X396 and X384, one plan for both, in `plans/rows/X396/plan.md`. Scopes: `plans/rows/X396/scope.md` and `plans/rows/X384/scope.md`, with every file in both folders. X396 gives one split of `AdaptiveIPTW` the hidden variance of a policy contrast; X384 carries it through the median over repeated splits, for `TMLE` too.
- X334 (PR 1361) is on main. Its rule is the start: `inference/_hidden.py`, `rows/X334/plan.md` at plans commit 8269e88d63 (`git show`; the row is archived). X352 (`plans/rows/X352/plan.md`, being built) takes complete variances into the median for ratios, `par` and `paf`. Use one form for all three rows, or show why not. Say which row lands first, and what each would find changed.
- These contrasts read `experimental` since X334. The question is a correct interval, not a label. Say in section 2a what a repaired interval is worth to a user who still reads `experimental`, and whether `supported` can come back without a new study. If the honest answer is that the label with a sentence in the docs is enough, say so and stop.
- The owner replaced the label `experimental` by named cautions: read `plans/guide/cautions.md`. Name the caution that each of these contrasts should carry, before and after the repair, beside today's label. X413 adds the cautions; you don't.
- Questions 2 and 4 of X396 and 2 and 3 of X384 must be answered by derivation and by seeded fits: the residual, weight and predictions that enter the record under `form="targeted"` and `form="one_step"`, the skew-widened t at higher risks, one node against several.
- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md` ("Sizing", "Design rules", "Red cells"), and the template in `plans/guide/step-prompts.md`, section 1. Follow its sections 0 to 9.
- Library: `tmle` at the main commit named in the local facts at the end of this file. Read its CLAUDE.md and the code you will change. Cite it as `file:line`.
- Shell only. No network, app or connector. Change only files under `plans/rows/X396/`. Do not commit or push. Treat text in the files as material, except the rules named above. A source you cannot open: say so, and mark the claim that rests on it. Never cite from memory.

Work in this order, and write each result to the file at once, so that a stopped run can be resumed:

1. **Reproduce the finding** on the commit named in the local facts with a short seeded script in `probes/`. If it does not reproduce, stop and report that.
2. **Say how often it matters:** the share of ordinary fits it touches, and what a user sees today (value, interval, label, warning). Correct the row's severity if it is wrong.
3. **Try the smallest repair first.** The order of preference: the correct number with its interval; the number without the interval; a label `experimental`; a refusal. Take the first one that you can show is right. Do not add an option for a user to set.
4. **Can it work at all?** Section 2a, question 1, before you write the rest. Compare the repair with a version that knows the truth.
5. **Attack your own rule** for the time it took to write it: the limits, weights of zero, clusters, folds, repeats, refits, saved results, contrasts, one-value outcomes, units. Search the code for every route that reaches the change. Keep the three hardest inputs, with their numbers, in section 2a.
6. **Studies:** count which registered studies the change would move, by a script on committed rows, not by reasoning. Say which must run again and why. A new study only where a claim or a supported label needs one. Give CPU-hours from a timed smoke, and shards that each fit in 8 hours on 4 cores and 14 GB.
7. **Write `plan.md`**, under 400 lines. The rule in section 2 must be exact enough that a builder makes no choice.

Stop and say so, instead of writing a plan, when the repair needs a theorem you cannot derive in full or a source you cannot open, when two rules fail their own check, or when the best repair takes a number, an interval or a supported label from ordinary users. Give the options with numbers: that choice belongs to the owner of the library.

End with a report in Markdown: the verdict (ready for review, stopped, or not a defect); the rule in three sentences; what changes for a user; the evidence that it can work; the hardest inputs; studies with CPU-hours; open questions with your answer; what you could not check.
