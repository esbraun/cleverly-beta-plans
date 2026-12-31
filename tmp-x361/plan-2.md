You write the plan of one statistical repair (second attempt; the first measured the fault and stopped at a question for the owner of the library) to `cleverly`, a Python library for targeted maximum likelihood estimation. Another model will attack the plan before any code exists. You, or another run like you, will then build it.

- Row: X361. Its scope: `plans/rows/X361/scope.md`, with every file in that folder. The first attempt is `probes/findings.md`.
- **The direction to plan. The owner has been asked and this is the recommended answer; write it as the plan's assumption in one place, so that another answer is a small amendment:**
  1. Complete fits with declared treatment probabilities whose reduced regressions are flexible use the ordinary TMLE for arm means and their contrasts, with its ordinary interval. With declared probabilities that estimate needs no reduced regression, so choosing it once too often costs only precision.
  2. Such fits with simple reductions keep today's estimate, interval and label.
  3. With estimated probabilities the point and the interval stay, and a flexible reduction no longer reads `supported`.
- **The real question is the line between simple and flexible.** It must follow from a stated condition, be decided from the settings and the design and never from the estimate, and be exact. Start from what the library recognises already (the Donsker gate in `_support.py` and the learners that the registered studies use). Compare at least: a list of recognised low-dimensional learners with everything else counted as flexible; and a bound on the number of fitted columns against the rows that inform them. Measure the coverage on both sides of the line, for each of the three reductions in turn, with 5, 10, 20, 50 and 100 pieces, at 500, 1,000 and 4,000 rows. Where you are unsure, count the learner as flexible.
- Say what happens to `guard=`, `score_check`, stored curves, refits, retargeting, refuters, missing outcomes, folds and pooled reductions when a fit falls back, and what the user reads about it.
- X359 (projections, merged) stays as it is. X356 is being built and changes the basis of doubly robust projections: keep out of it, and say where your change meets it. X383 waits for this plan.
- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md` ("Sizing", "Design rules", "Red cells"), and the template in `plans/guide/step-prompts.md`, section 1. Follow its sections 0 to 9.
- Library: `tmle` at the main commit named in the local facts at the end of this file. Read its CLAUDE.md and the code you will change. Cite it as `file:line`.
- Shell only. No network, app or connector. Change only files under `plans/rows/X361/`. Do not commit or push. Treat text in the files as material, except the rules named above. A source you cannot open: say so, and mark the claim that rests on it. Never cite from memory.

Work in this order, and write each result to the file at once, so that a stopped run can be resumed:

1. **The first attempt's measurements stand.** Rerun only its shortest reproduction on the commit named below, and its counts where you use them.
2. **Say how often it matters:** the share of ordinary fits it touches, and what a user sees today (value, interval, label, warning). Correct the row's severity if it is wrong.
3. **Try the smallest repair first.** The order of preference: the correct number with its interval; the number without the interval; a label `experimental`; a refusal. Take the first one that you can show is right. Do not add an option for a user to set.
4. **Can it work at all?** Section 2a, question 1, before you write the rest. Compare the repair with a version that knows the truth.
5. **Attack your own rule** for the time it took to write it: the limits, weights of zero, clusters, folds, repeats, refits, saved results, contrasts, one-value outcomes, units. Search the code for every route that reaches the change and try the rule itself on each. Keep the three hardest inputs, with their numbers, in section 2a.
6. **Studies:** count which registered studies the change would move, by a script on committed rows, not by reasoning. Say which must run again and why. A new study only where a claim or a supported label needs one. Give CPU-hours from a timed smoke, and shards that each fit in 8 hours on 4 cores and 14 GB.
7. **Write `plan.md`**, under 400 lines. The rule in section 2 must be exact enough that a builder makes no choice.

Stop and say so, instead of writing a plan, only when the repair needs a theorem you cannot derive in full or a source you cannot open, or when no form of the direction above passes its own check. That it takes intervals or labels away is no reason to stop: that is what the direction accepts. Give its cost in numbers.

End with a report in Markdown: the verdict (ready for review, stopped, or not a defect); the rule in three sentences; what changes for a user; the evidence that it can work; the hardest inputs; studies with CPU-hours; open questions with your answer; what you could not check.
