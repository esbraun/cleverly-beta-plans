# X338: result of the audit of the registered studies

300,910 requested draws of 16 families, 29.9 CPU-hours of the 100 allowed. No draw is missing and none raised. [Run record](evidence/audit/run.md), [comparisons for group C](evidence/audit/delta-C.json) and [D](evidence/audit/delta-D.json). The full records are on the branch `claude/x338-audit` (fc076a15).

| Where the bound clips | Draws | What the rule changes |
| --- | --- | --- |
| `working_model_few_events`, design `loss_confounded` | 1,923 of 2,000 | Withholds 633 intervals of the intercept, 578 of `d` and 580 of `V`, each of 2,000 |
| `three` (exploratory, not registered) | 410 of 410 | Withholds 92 of `W` and 11 of the dose |
| `blip_projection_ladder`, `l_2000`, draw 24 | 1 of 2,000 | Nothing. Ratio .996, reach .002, no interval or hit moves |
| All others | 0 of 296,500 | Nothing, since no value is clipped |

**Ordinary stop: clear.** Of 6,000 intervals in `loss_confounded`, 51 (.85%) are lost while no plan or contrast that the coefficient reads is withheld. The limit is 1%. For `three` it is 1 of 1,230. The intercept alone loses 41 of its 2,000 in this way, 2%, which the design's total includes.

**Gross losses above 1%.** They are in the two designs that section 1 of the plan names, at the sizes that it expected. The owner accepted them on 2026-12-30.

**Registered verdicts.** The only gates that read `loss_confounded` are the two losses to the few-event rule, below 1%. They were computed again on 2,000 draws for each term with replacement of withheld draws. Both read 0 of 2,000 before and after the change and pass. The two gates on `loss_nodes` do not move. So no registered verdict turns.

The committed rows of `working_model_few_events` move, because a withheld draw is replaced. Its result stands, with a row in `recorded-before.md` at registration and the shares above beside the gates. No study reruns for this row. X54's rerun was pending before and stays separate.

**Limits.** The audit ran on d897047f. Later changes on the branch touch the study, and one line of the rule for blips with features in extreme units. The incidents with the database lock are in the run record. They lost no draw.
