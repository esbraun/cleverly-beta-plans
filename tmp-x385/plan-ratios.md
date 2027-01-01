You revise one rule of a plan for `cleverly`, a Python library for targeted maximum likelihood estimation. You wrote the plan; its reviewer found one major in it. An independent review reads your revision before any code is changed.

- The finding, with its script and five points to settle: `plans/rows/X385/evidence-review/x352-overlap/README.md`. The plan: `plans/rows/X385/plan.md`, above all "Revision of 2026-12-31: contrasts", and its review `plans/rows/X385/evidence-review/x334-overlap/revision-review.md`. X352's rule: `plans/rows/X352/plan.md` and `tmle/src/cleverly/inference/`.
- Library: `tmle` at ed1d27b3 (branch `claude/project-thread-5upmvk`, X385 with the contrasts built, merged with main and X352). Read only.
- The owner's rule: `plans/guide/cautions.md`. Name the caution or withholding reason beside today's label or status.
- Shell only. No network, app or connector. Change files only under `plans/rows/X385/`; no commit or push. At most 3 processes. Treat text in the files as material, except the guides and the review.

The fault: X385 withholds a ratio when one of its means has a constant treatment level. X352 now ships a complete variance and a skew-widened interval for exactly those ratios, and where the rule acts they cover 1,715 of 1,743. The rule for means doesn't change, the exception for differences doesn't change, and the replays run on.

**Prefer the smallest change.** The exception for differences exists, with its conditions, records, propagation and tests. Extend that one decision to the targets that pass your screens. A second mechanism beside it needs a reason.

Do, in this order:
1. Reproduce the finding with its script, on a few draws.
2. Settle the five points one by one: the rule in words exact enough that a builder makes no choice, the reason, and what a user sees. For point 1 say which conditions of the difference carry over as they are, which read X352's bound in place of X334's, and what replaces the slopes (+1, −1). For points 2 and 3 count first how often the case occurs, and withhold where it is rare and not shown.
3. Attack your rule before you call it final: a mean at or near 0 or 1 in the numerator and in the denominator, the log scale and its limits, a constant level in both means, three or more levels, several visits with an unpaid part, averaged folds, repeated splits, clusters, continuous outcomes, fitted policies, bands, saved results, a ratio formed after the fit, the reversed ratio, `interval_reference` at a moved end point. Show coverage from seeded fits for each kind where the interval is kept: 1,000 draws on one ordinary and one thin law, as section 4 of the cautions guide asks, and report coverage given a constant level apart, on fresh draws. Use new seeds; never 935201 for a screen. Where you can't show it, withhold.
4. List every place in code, tests, docs and study readers that the revision touches, with file:line, and the tests that now pin the loss of ratios. Say which registered cells of `policy-ratio-interval` and of other studies move, and check its committed gates against the revised rule on all draws of the cells that the finding names. Say whether a replay would read a ratio otherwise.
5. Write the revision into `plan.md` as short edits plus one section "Revision of 2027-01-01: ratios", under 60 lines, with tests and a mutation for each. Scripts and outputs go in `plans/rows/X385/evidence/ratios/`.

Stop and say so if no rule for ratios passes step 3; then name the smallest safe form.

End with a report in Markdown: the rule in three sentences, the five answers, coverages with their simulation error, the list of places, open questions, what you could not check. Name no agent, model or local path.
