# X317 CI remediation and independent reviews

| Finding | Remediation | Repeat verdict |
| --- | --- | --- |
| 159466784111, test_record_summaries.py:178. The cross-fitted fixture has an unscored mean. | fc358daceef pins the mixed summary, a fully measured example, in-sample warning and a known supported control. Also corrected the outdated statement that repeated fits have no row. Four focused checks passed. | Independent review passed 80dd900923c..fc358daceef. Each original control remains. The measured split conditions and partition wording agree with the key. No threshold or exemption moved. |
| 159466784148, test_support_reason_text.py:481. The target reason dropped structural learner advice. | 904d1dbf4db preserves either existing rate sentence. Both learner variants failed before and passed after among nine targeted checks. | A separate reviewer passed fc358daceef..904d1dbf4db. The shared test pins the target, original row and supported siblings. Both learner types still check the unavailable assessment. Point-only records gain no advice. Remaining generic-only checks concern point contrasts or bootstrap, outside G42. No learner gate or new statistical claim. |

The notebook reads labels only. This correction affects reason strings and docstrings, with no change to fitted results, stamps or displayed labels. CI rechecks the saved outputs.

## Final shard and review

Job 159466784018 found the same lost advice for the plain learner and both mixed summary widths. 729933daa19 adds the two named WIDER_THAN_WIDTH entries. A fresh reviewer ran both cases and verified only the never-treated mean has the experimental marker, both widths are 85 with the required support column and 71 without it, all other tables fit, and the 78-character standard remains intact. Both entries are necessary and pinned. 24 focused checks passed. No fixture or rendering behavior changed.
