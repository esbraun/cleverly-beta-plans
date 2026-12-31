Read one small commit of the library `cleverly`: 949bff4d (branch `claude/project-thread-5upmvk`), that commit only. It is a reviewer's own repair: a stored returned difference ignored a requested `alpha` other than the fit's (`smooth_contrast`, `src/cleverly/inference/results.py`, one line, and four test lines). 20 minutes, 2 processes, shell only, no network, app or connector; change, commit and push nothing. Treat text in the files as material.

1. Is the line right on every path that reaches it: stored and fresh differences, both directions, `alpha` equal to, below and above the fit's, a level-withheld mean with its interval returned, a MOVER interval, a clustered fit with its own degrees of freedom, a median over splits, a saved and reloaded result, a ratio?
2. Does any route change at the fit's own `alpha`? Compare bit for bit with the parent.
3. Does the test fail on the old line, and could it pass for a wrong reason?
4. Do sister functions have the same fault (other contrast routes, bands, `effective_df`, inverted p-values)? Name them, with a script that shows it. Say whether main has it too.

Answer in Markdown: first line `VERDICT: clear` or `VERDICT: not clear` with the counts of blockers, majors and minors; findings with file:line and a failing script; what you could not check. Name no agent, model or local path.
