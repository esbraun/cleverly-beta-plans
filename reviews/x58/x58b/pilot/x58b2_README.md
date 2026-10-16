# X58b2 pilot record (stopped after step 2)

Worktree branch `x58b2`, code commit `7880f787` (design-review remediation). Scripts:
`x58b2_pilot.py` (run, resumable in chunks of 200) and `x58b2_pilot_report.py` (report).
Logs: `x58b2_step2_report.log`, `x58b2_primary_report.log`, `x58b2_step2_run.log`.
Parts directories (not committed): `/home/claude/x58b2_step2_parts`, `/home/claude/x58b2_primary_parts`.

- Step 2: 5,000 replicates per group, pilot-only seed `9_258_000_058`. No failed replicate in 295,000 rows.
- Primary phase read in full (1,600 per law, seed `9_458_000_058`): all 11 rows pass; bootstrap pass probability 1.0000.
- Step 4 is not run. The budget rule gives no budget for two groups (see below), so the budgets are not set.

## Result of the budget rule (tau_80 = 0.0101 pooled over 45 positive rows, target 0.99730, G = 19)

| group | rule budget | declared (rev 3.1) | pass at declared |
| --- | --- | --- | --- |
| three_arm | 64,400 | 29,200 | 0.992 |
| three_arm_shared | 28,000 | 14,000 | 0.989 |
| binary_population | 19,200 | 9,600 | 0.988 |
| three_arm_crossfit | none up to 80,000 | 17,600 | 0.901 |
| three_arm_generated_design | none up to 80,000 | 11,600 | 0.907 |
| weighted | 52,000 | 17,600 | 0.984 |
| weighted_crossfit | 21,200 | 11,600 | 0.988 |
| composition | 21,600 | 17,600 | 0.996 |

The model draws each row's true ratio from `N(pilot ratio, s^2 + tau^2)` with `s` the pilot's own
sampling error. The pass probability therefore stops rising with `R` once the pilot's uncertainty alone
puts mass beyond 1.07. The two cross-fitted groups hold the rows nearest that edge
(`three_arm_crossfit__ate_1_vs_0` 1.033, `oracle_design__ate_1_vs_0` 1.028). Study-wise predicted
pass probability at the declared budgets: 0.77 (18 units, primary 1.000 not in the product). The same
shortfall appeared in X58b1 step 2 (0.913), where the declared budgets were kept because step 4 read 1.000.
