# Claim ledger: msm-projections

Main-path words: 2,055 before, 1,972 after (budget 2,000). No cell moved; no code cell changed.

| cell | claim (short) | fate |
| --- | --- | --- |
| plan | the graph shows what we assume causes what | dropped (narration of the page) |
| plan | key assumption: no unrecorded factor drives both schedule and score | dropped (repeats `title` "causal only if no unrecorded factor drove both", `identify-reading` "no hidden confounding" and `interpret`) |
| plan | confounders, precision variable, post-assignment events stay out | kept |
| setup-heading | every fit names its scikit-learn models and seeds, so reruns match | reworded ("sets its seeds") |
| data-heading | the code renames the columns and records contact counts | reworded (rename dropped: visible in the code) |
| data-reading | row layout: score, `cadence`, three standardized pre-assignment characteristics | reworded |
| data-reading | the score is in simulated units with no fixed range | dropped (repeats `title` "in simulated units with no fixed range") |
| data-reading | the score has no good or bad direction; with a real score its meaning says whether a rise is good | kept |
| identify-reading | the summary lists the conditions | dropped (narration of the output) |
| identify-reading | well-defined treatment (also called consistency) | reworded (dropped the alias, which the output does not print) |
| estimate-arms-heading | in-sample fitting is safe for simple regressions because they barely overfit | reworded |
| trend-reading | the nearest registered study, T18, uses a two-level treatment | dropped (repeats `method-evidence` "checks a line in a two-level treatment", under Go deeper) |
| sensitivity-reading | in the worst case a factor weaker than 0.394 on both sides cannot pull the slope to zero | dropped (repeats `sensitivity-heading` "A confounder weaker than that on both sides cannot erase the trend" and the 0.394 in the first paragraph) |
| sensitivity-reading | robustness value for the lower 95% limit is 0.366; staff must judge whether a factor as strong as discharge risk or age is missing | reworded |
| interpret | the interval covered 94% of the time in the page's simulation | dropped (repeats `trend-reading` "covered the true slope 94% of the time") |
| interpret | interval covers sampling variation only and needs both models reasonably accurate | kept |
