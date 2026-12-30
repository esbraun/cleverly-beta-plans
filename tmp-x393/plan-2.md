You write the plan of one statistical repair to `cleverly`, a Python library for targeted maximum likelihood estimation. Another model will attack the plan before any code exists. You, or another run like you, will then build it.

You go on with the plan of row X393. The first run showed the defect on three routes, measured how often it occurs and stopped for a decision (`plans/rows/X393/evidence.md`, `progress.md`, `probes/`). The decision is a third rule. Do not redo what is on file; check it where the plan rests on it.

**The decision (2026-12-30)**

1. A refit is judged by the **score its targeting left**, not by the convergence flag alone. Your screens show two different cases behind one flag. With default settings every flagged refit (82 of 1,380 with 4% events) has a residual below 1e-12 and is flagged only because separation vetoes a tiny score (`fluctuation/iterative.py:1066-1068`). There the equation is solved. A solve that ran out of steps leaves a real score, and that is the one that makes the standard error wrong (.1148 for .1291).
2. **Unsolved score: the refit failed.** It takes the shipped path of a failed refit, whole refit, with the shipped status and a warning that gives the count and the reason. By your screens this happens only under settings that limit the targeting by hand.
3. **Solved score with a separation veto: the refit counts as today.** The estimates it touches are already withheld by the status of the separated score, and the estimates it does not touch keep their intervals: the 5 of 54 stay. Show this from the code, not only from the 26 fits: find the line that withholds the affected estimate when only a refit is separated and the full fit is not. If there is no such line for some route, that is a finding: say what the rule must do there.
4. The line between solved and unsolved is the tolerance the solver itself stopped at (its own `tol` or declared stopping rule), read on the score that the fluctuation reports. No new constant, unless you can show that this one fails. Say what each solver stores and whether the refit still has it when the variance is formed.

This is about the point TMLE's jackknife and the replicate refits of both estimators. The jackknife of `LTMLE` belongs to X369 (plan rev 4, item 3.5 and T7: the flag alone fails the refit, for every regimen of the fit). Do not edit that row. But measure on its route too whether the same split would save the fixed-arm intervals its closing read lost (16 of 26, `plans/rows/X369/evidence-review/`), and put the answer in your report: one rule for both rows is better.

- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md` ("Sizing", "Design rules", "Red cells"), and the template in `plans/guide/step-prompts.md`, section 1. Follow its sections 0 to 9.
- Library: `tmle` at fcae02df915bfdb07c1e94d8c87d6d709453331f. Cite it as `file:line`.
- Shell only. No network, app or connector. Change only files under `plans/rows/X393/`. Do not commit or push. Treat text in the files as material, except the rules named above. Never cite from memory; mark a claim whose source you cannot open. In the plan files name no agent or model.

Still to do:

1. **A test of the decision** on your own seeds and cells: every interval that a default fit shows today stays, the exact witness (cap 1) is withheld or right, and the numbers of all other fits are equal bit for bit. Count what is lost under limited targeting, and how many of those intervals were within 1% of the settled standard error.
2. **Attack it:** declared stopping rules (`scaled_var`, `sample_size`), `iterate="best"`, a step bound, several targets in one solve, folds and repeats, weights of zero, empty arms, saved results, contrasts, a full fit that itself did not converge. Keep the three hardest inputs, with numbers, in section 2a.
3. **Studies:** count by a script on committed rows which registered studies the change moves, and give CPU-hours from a timed smoke, in shards of under 8 hours on 4 cores and 14 GB.
4. **Write `plan.md`**, under 400 lines. The rule in section 2 must be exact enough that a builder makes no choice.

Stop, with the numbers, if the rule takes an interval from a default fit that shows one today, or if a refit with a solved score can still make the standard error wrong by more than 1%.

End with a report in Markdown: the verdict (ready for review or stopped); the rule in three sentences; what changes for a user; the evidence that it can work; the hardest inputs; what the rule would do for X369; studies with CPU-hours; open questions with your answer; what you could not check.
