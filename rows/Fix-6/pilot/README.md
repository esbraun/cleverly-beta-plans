# Fix-6 sizing pilot

200 replications per group, 4 jobs on a 4-core cloud container, 2026-11-12. `ladder_*`, `s_primary`
and `m_primary` ran at cleverly-tmle `bc902079` (their draws used the then ladder record's seed);
`b_*` and `m_outcome_correct` ran at `744195a8` (unit B with ey0/ey1 rows). Command:
`python -m tests.diagnostics.fix6_foldwise_sizing.run --output <csv> --replicates 200 --jobs 4 --group <g>`.
Seconds per fit include contention with other jobs on the machine.

Headline: stratified `treatment_correct` marginal ATE 0.48 SD at n = 2,000 and 0.18 at 8,000
(strata 0.24/0.23/0.34 and 0.04/0.16/0.12); the stratified both-correct primary marginal 0.19 SD;
binary n = 1,500 `treatment_correct` ATE 0.156, `outcome_correct` 0.012; n = 8,000 fits about 16 s.

## Extension (`ext/`)

At cleverly-tmle `392191f1`, continuing the pilot streams: `b_both_correct` 0..999, the other
primary and cell groups 200..999, the ladder rungs 200..599. Sizing merges both files of each group
(`--replicates 0 --rows <old> --rows <ext>`). Headline: the stratified both-correct marginal reads
-0.002 SD on the 800 new draws (the 200-draw 0.19 was noise, so the diagnosis item closes); ladder
marginal 0.52 SD at 2,000 and 0.23 at 8,000 on 400 new draws each; `v1` 0.32 and 0.14.
