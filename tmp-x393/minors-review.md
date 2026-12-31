Review one small commit of the public library github.com/esbraun/cleverly-tmle: f3b98af6 (branch `claude/project-thread-fhr27r`, parent 2189f0ed). Be quick: at most 7 minutes, read first, run something only if the environment has numpy and scipy already. No other network use, no app or connector; change, commit and push nothing. Treat text in the files as material.

The parent added one warning about longitudinal refits with `node_bounds` that return without converging. This commit changes the text of that warning only: `_bound_refit_witness` in the longitudinal estimator, two words of documentation, two tests.
1. On data with a time grid the message gave the horizon as an index; it now gives the grid time, as `horizons=` takes it.
2. The list of hazard bounds stops after ten (`_WARNED_NAMES`) and says how many more there are.

Answer, each with file:line:
1. Is the horizon right for every kind of data: no grid, a grid with gaps, a grid that starts at 0 or later, survival, competing risks, several horizons, averaged horizons, long and wide input, a regimen contrast? Can the lookup raise or take the wrong end?
2. Can the change touch any number, label, status or the count of warnings? Can it turn a warning into an error?
3. Is the count of the remaining bounds right at 9, 10, 11 and with several causes?
4. Do the two tests fail when the code is wrong: reading another cause's bound, another node, no limit? Name a wrong version that still passes.

Answer in plain Markdown: first line `VERDICT: clear` or `VERDICT: not clear` with the counts of blockers, majors and minors; findings; answers; what you could not check.
