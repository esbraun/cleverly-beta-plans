# X385: last independent reading before the merge

Head: cleverly-tmle branch `claude/project-thread-5upmvk` (PR 1392) at `ea485a09a`. Read only `git diff 5a30a6eaf..ea485a09a`, 17 files, and say clear or what must change. Answer as results/<stamp>-X385-last-reading.md.

1. **The reader major**: `_reported` in tests/studies/_learned_rule_fold_covariance_law.py now reads strictly with the four permitted statuses. Limits kept under separated_score_plugin still stop it. Test: test_refused_status_with_finite_limits, for both studies.
2. **Minors**: the withheld count prints once (evidence/document.py), a withheld standard error keeps its value, and both pilots leave withheld draws out of the upper end (test_pilot_upper_end_leaves_withheld_draws_out).
3. **Docs**: the public signature of ParameterEstimate leaves out every parameter that starts with "_". Three documented ones lost their docstring entry and have a comment at the field instead. The docs build is clean with -W.
4. **The rows**: recorded-before.md says how the readings were taken (edd7cb45, screens against full refits). Where each number comes from:
   - 929 and 927 of 1,000 (arm means), 1 of 1,000: the 17 marked samples refitted with the check, rows/X385/evidence-review/first-run/lost17.py, attached here as lost17.py. 7 of the 16 lost means and 14 of the 16 lost contrasts had covered. All floors hold: .9055 and .9032.
   - 7,162 of 7,200 and the strata counts: in_sample.out and strata_cells.json in rows/X385/evidence-review/first-run on plans main.
   - 17 of 60,000 and 3 of 200,000: few.py and few.json, here. regimen_gap and rows_sdr: the study draws a withheld sample again, so 146 and 2 samples are replaced.
   - 4 and not 8 already withheld: third-run/optimal-regret-off.out.
5. **The new row**, learned_regimen_fold_covariance: U8 loses 178 of 8,000 (2.2%), over its 2% limit. Draws: a.jsonl here, reader read.py. The full counts of U6, O1, U4, U5, U7 and P1 are still running; I will only add those numbers.
