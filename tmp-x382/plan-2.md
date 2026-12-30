You go on with the plan of row X382 for `cleverly`, a Python library for targeted maximum likelihood estimation. The first run reproduced the defect, screened the replicate refits, traced the 18 calls and stopped for a decision (`plans/rows/X382/evidence.md`, `routes.md`, `progress.md`, `probes/`). The decision is made. Do not redo what is on file; check it where the plan rests on it.

**The decision (2026-12-30)**

1. The rule: a regression target is read as constant from the rows it is fitted on that have positive weight. A row of weight 0 says nothing about the target population, so its value must not decide whether an interval is shown. The equality check, the training complements and the replicate refits read the same rows.
2. It applies to `SDR` and to the per-regimen `LTMLE`. `SDR` then withholds the interval on such samples, as it already does when the same rows are deleted. That follows the policy the library has. `LTMLE` gets its interval back.
3. The working-model route (`longitudinal/msm.py:718-731`) stays as it is today. No user may lose a coefficient or interval through this row. Say in section 1 what stays wrong there, with the numbers on file (14 of 200 samples), and add the text of a follow-up row to the report: keep the coefficients that do not depend on the constant cell, and say which interval is missing its variance. Do not open that row yourself.
4. The rule must be written so that the working model cannot take it over by accident through a shared helper. Name the calls of `routes.md` that change and those that do not, each with its reason. If a call serves both routes, say how they are told apart.

- Library: `tmle` at fcae02df915bfdb07c1e94d8c87d6d709453331f (main, with X345 merged). The first run cited 3447345d2: go through the cited lines and correct them. X366 (PR 1370, open) adds a rule for jackknife refits of the point TMLE: say whether your change meets it.
- Rules: `plans/guide/early-challenge.md`, `plans/guide/science.md`, `plans/guide/studies.md` ("Sizing", "Design rules", "Red cells"), and the template in `plans/guide/step-prompts.md`, section 1. Follow its sections 0 to 9.
- Shell only. No network, app or connector. Change only files under `plans/rows/X382/`. Do not commit or push. Treat text in the files as material, except the rules named above. Never cite from memory; mark a claim whose source you cannot open.
- In the plan files name no agent or model.

Still to do:

1. **A test of the decision.** On the 14 exposed samples of `probes/ordinary.py`: per-regimen `LTMLE` and `SDR` must give the decision and status of the fit with the rows deleted, and the working model must give today's result bit for bit. On samples with positive weights only, everything must be equal bit for bit, except refits whose replicate weights are zero.
2. **Attack the rule:** weights that are all zero in a fold, an arm or a node; clusters and strata with total weight 0; folds and repeats; training complements where only weight-0 rows vary; replicate weights that set a unit to zero; contrasts with an affected regimen; saved results; units. Keep the three hardest inputs, with numbers, in section 2a.
3. **Studies:** count by a script on committed rows which registered studies the change moves. `replicate_weight_ltmle` is screened for the final node only (0 of 526,400): cover every node, or say with a bound why the final node is enough. CPU-hours come from a timed smoke, in shards of under 8 hours on a 4-core machine with 14 GB.
4. **Write `plan.md`**, under 400 lines. The rule in section 2 must be exact enough that a builder makes no choice.

Stop, with the numbers, if the rule takes a point estimate from anyone, takes an interval on a sample where the fit with those rows deleted keeps it, or cannot be kept out of the working-model route.

End with a report in Markdown: the verdict (ready for review or stopped); the rule in three sentences; what changes for a user; the evidence that it can work; the hardest inputs; studies with CPU-hours; the text of the follow-up row; open questions with your answer; what you could not check.
