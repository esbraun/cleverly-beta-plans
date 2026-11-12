# Fix-6 sizing pilot

200 replications per group, 4 jobs on a 4-core cloud container, 2026-11-12. `ladder_*`, `s_primary`
and `m_primary` ran at cleverly-tmle `bc902079` (their draws used the then ladder record's seed);
`b_*` and `m_outcome_correct` ran at `744195a8` (unit B with ey0/ey1 rows). Command:
`python -m tests.diagnostics.fix6_foldwise_sizing.run --output <csv> --replicates 200 --jobs 4 --group <g>`.
Seconds per fit include contention with other jobs on the machine.

Headline: stratified `treatment_correct` marginal ATE 0.48 SD at n = 2,000 and 0.18 at 8,000
(strata 0.24/0.23/0.34 and 0.04/0.16/0.12); the stratified both-correct primary marginal 0.19 SD;
binary n = 1,500 `treatment_correct` ATE 0.156, `outcome_correct` 0.012; n = 8,000 fits about 16 s.
