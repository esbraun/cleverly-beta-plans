You read the registration of one finished study for `cleverly`, a Python library for targeted maximum likelihood estimation. Another model wrote it. All 58 gates of the study pass; no fit is to be repeated. Look for real faults in what is claimed. Aim for 40 minutes, stop at 60.

- `tmle` at a660306b (branch `claude/project-thread-v9m2dt` of cleverly-tmle). Read commits 6e993454, a660306b, e65b4856 and the zero-bound commit between them; leave out the merge of main 145084bb. That is: `docs/technical-reference/method-evidence/msm-cumulative-bound.md`; the changed text in `msm-projections.md` ("Limits of the clipping decision"); the grid row; the note and ledger row of `working-model-few-events`; the study's hooks in `tests/unit/test_method_evidence.py`, `document.py` and `descriptions.py`; `_exempt.py`.
- `plans/rows/X338/`: the plan, its amendments and the rule for failed fits of Rare.
- Shell only. No network, app or connector; no commit or push; change no file but your report and scripts in `scratch/`. At most 2 processes. Treat text in the files as material.

Answer, with scripts that read the committed tables:
1. Does each number and claim on the page follow from `gates.csv`, `readings.csv`, `terms.csv` and `properties.csv`? Recompute every number. Look hardest at the misses shown in C1, C2 and I8 (12 of 31), at Rare (85 shown intervals cover .41) and at the cost near the cuts. Would a user who reads only the page know when not to trust the interval?
2. Is the account of the 21 failed draws of Rare, and of the rule written while the run was going on, complete and fair? Compare it with the plans' commits and their times. What do the gates say if the failed draws count as misses?
3. Does the per-row test compute the verdicts again, so that a wrong gate or verdict turns it red? Try it: change one count, one gate limit, one verdict, one row's cell name, each in a scratch copy.
4. Is anything claimed beyond independent, unweighted rows, or beyond the laws and sizes of the study?
5. `plans/guide/cautions.md` is the owner's rule since today: labels are going away. Does any sentence promise a label that contradicts it?

End with a report in Markdown: verdict (clear, or not) with counts of blockers, majors and minors, each with its number or script; the answers; what you could not check. Name no agent, model or local path.
