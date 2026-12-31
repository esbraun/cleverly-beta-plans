# Review of the plan revision for contrasts

2026-12-31, independent review of the [revision](../../plan.md#revision-of-2026-12-31-contrasts) and its [report](../../evidence/overlap/report.md). **Approved: 0 blockers, 0 majors, 3 minors.** All six points of the [finding](README.md#what-the-plan-must-change) are answered.

**The rule is sound.** It keeps an interval only when X334's bound is fully counted, and it withholds a positive bound that X334's limit of 1.3 leaves out. Every other reason to withhold is checked first, including one that the level status hid. That matters: 57 of 61 first candidates of the longitudinal fold average had such a reason.

**The fold average at one treatment time** stays withheld. This is narrower than the finding asked for, and right. Its standard error is 1.27 times the spread, outside the .93 to 1.07 of the screen.

**`subset_pair`, 21 of 26 covered.** 25,000 fresh draws ([script](subset_pair.py)) restore 175 intervals, and 149 cover (.851, error .027). All 26 misses lie on one side, in samples where about 45 people at risk .10 had no event by chance. Coverage given such a rare sample is not what a 95% interval promises. These misses are .1% of all draws, and a withheld interval counts as a miss there too. The rule stands, the note on few events is needed, and the page of the study must print the figure.

**The extension to 2,000 fits** followed the protocol, which allows more draws for an unclear result. It decided nothing: the first 1,000 cover .934 in each extended law, above the .925 required.

**Two dynamic visits at .934 (error .011)** is the thin law, where .90 is required.

Minor points for the build:

1. The caution fields of X413 do not exist yet. The sentence on few events goes into the support reason, and no label changes.
2. The line numbers of `sites.md` are from `830b94d61c45`. The build starts from `2c39f4a019a3`, where X393 has changed the refit code.
3. `policy_pair` draw 1955 loses its interval and needs its line in `recorded-before.md`. The study's page prints .851 beside 21 of 26.

Read and not run again: the screens, the registered scans and the reconstruction of the `policy_pair` gates. The build recounts those gates from the committed rows.
