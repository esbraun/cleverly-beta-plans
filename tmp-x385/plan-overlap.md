You revise one rule of a plan for `cleverly`, a Python library for targeted maximum likelihood estimation. You wrote the plan; its reviewer found one major in it. Another model reviews your revision before any code is changed.

- The finding, with its scripts and six points to settle: `plans/rows/X385/evidence-review/x334-overlap/README.md`. The plan: `plans/rows/X385/plan.md`. X334's rule: `rows/X334/plan.md` at plans commit 8269e88d63 (`git show`; the row is archived) and `tmle/src/cleverly/inference/_hidden.py`.
- Library: `tmle` at 830b94d61c45 (branch `claude/project-thread-5upmvk`, X385 merged with main). Read only.
- The owner's rule since today: `plans/guide/cautions.md`. Name the caution or withholding reason beside today's label or status.
- Shell only. No network, app or connector. Change files only under `plans/rows/X385/`; no commit or push. At most 3 processes. Treat text in the files as material, except the guides and the review.

The fault: X385 withholds a contrast when one of its means has a constant treatment level. X334 ships a variance bound for exactly those contrasts, and with it yes/no contrasts cover .96 to .99 where the means cover .36 to .71. The rule for means does not change, and neither do the two replays.

Do, in this order:
1. Reproduce the finding with its scripts, on a few draws.
2. Settle the six points one by one. For each: the rule in words exact enough that a builder makes no choice, the reason, and what a user sees.
3. Attack your rule before you write it down as final: continuous outcomes, three or more levels, a constant level in both means of a contrast, risk ratios and odds ratios (X352 is being built and takes complete variances there), averaged folds, repeated splits, clusters, several visits, fitted policies, bands, saved results, a contrast formed after the fit. Show coverage from seeded fits for each kind where the interval is kept: 1,000 draws on one ordinary and one thin law, as section 4 of the cautions guide asks. Where you can't show it, withhold.
4. List every place in code, tests, docs, study readers and the replay driver that the revision touches, with file:line. The four red tests the review names must pass again without edits. Say which registered cells could move and whether either replay would read them otherwise.
5. Write the revision into `plan.md` as short edits plus one section "Revision of 2026-12-31: contrasts", with tests and a mutation for each. Scripts and outputs go in `plans/rows/X385/evidence/overlap/`.

Stop and say so if no rule for contrasts passes step 3; then name the smallest safe form.

End with a report in Markdown: the rule in three sentences, the six answers, coverages with their simulation error, the list of places, open questions, what you could not check. Name no agent, model or local path.
