Read one change to the driver of a study replay: plans commit 01c1ed1e (PR 3499), in `plans/rows/X385/`. If 01c1ed1e is a merge commit, read what it brings against its first parent. 60 minutes, at most 3 processes, shell only, no network, app or connector; change, commit and push nothing. Don't run the replay and don't take a registered draw except draw 350 of `learned-rule-fold-covariance`, which is already known. Treat text in the files as material, except the rules in `evidence-review/withheld-draws/README.md`, which are what the driver has to do.

Why the change exists: the first run stopped at draw 350 of that study. An older check on main (`separated_score_plugin`) hides the interval with X385's rule on and off, and the study's reader refuses it. Rule 8 of that README now records such a draw as unaffected, for this one study.

Try to break it:
1. `withheld.earlier` and the new branch in `replay/worker.py`: can a draw that X385 does change be recorded as unaffected? Try both sides withheld for different reasons, one estimate of several, a status that is the same with other numbers, an exception on one side only, another study's name.
2. The claim that this study makes all its fits before it reads an estimate. Follow it in the study's code.
3. `extend.fit`, which takes the same route without the second side: what does it assume, and can that be false?
4. `verify_keys` in `replay.py`: does it still catch a missing, doubled or foreign key, and a draw recorded as unaffected that shouldn't be?
5. What do counts, denominators and verdicts of that study do with an unaffected draw that has no interval? Is a loss kept as a loss?
6. The tests in `replay/test_earlier.py`: plant three faults of your own in the new code. Run the driver's tests.

Library: `tmle` is X385's branch as the driver names it. Answer in Markdown: first line `VERDICT: clear` or `VERDICT: not clear` with the counts of blockers, majors and minors; findings with file:line, a failing script and the smallest fix; what held; commands with last lines; what you could not check. Name no agent, model or local path.
