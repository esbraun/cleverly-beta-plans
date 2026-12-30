# X338: answers to the independent reading of the audit script

The reading found 3 blockers, 4 majors and 1 minor. All stand and all are repaired. It asked for a stop. **The audit was not stopped**, for the reasons below.

| Finding | Repair |
| --- | --- |
| B1, checkpoints can mix groups or lose a part | `audit_checkpoint.py` names the group and the row range in each part. It refuses a foreign group, a gap, a changed order, a second source digest and falling CPU time |
| B2, a restore forgets CPU time and the over-budget mark | `restore` demands `--lost` hours and charges them. The mark is saved and restored |
| B3, the projection covers one family | New `audit_status.py` projects all groups, families and both sides |
| M1, saves are not atomic | One read transaction, and the part is renamed into place |
| M2, a family in no group goes unnoticed | `audit_status.py` holds the 17 expected counts and reports any family that is missing, short or unexpected |
| M3, a request key holds a memory address | The base side compares requests without addresses. A failed family now makes the process end with an error |
| M4, no report after a stop at the cap | `audit_status.py` reads the ledgers of any stopped run |
| m1, the cap has a default and accepts `nan` | The cap is required, finite and at most 100 hours |

## Why the audit goes on

- B1 and B2 need a restore, and none was made. The parts pushed at 2026-12-30 22:00Z have no gap, one source version for each side and rising CPU time.
- M3 acts only on the base side, which had not started.
- B3 is a forecast. The new script projects 53 CPU-hours for the whole audit, against a cap of 100, and each group still has its own hard cap.
- The ledger keeps one source digest for each side. The change side therefore keeps its first script, and the base side takes the repaired one. The repair changes no fit, request or seed.

## Tests of the repair

- The real checkpoints of all four groups restore, and a further save on top of them works. A missing part, a foreign group, a missing `--lost` and an existing ledger are refused.
- Four real requests of `lmtp_ltmle_msm`, marked as clipped by hand: the first script stops at `unmatched IDs` after one pair, the repaired one pairs all four. With a request altered by hand it ends with an error.
- A synthetic complete audit gives exit 0. A missing pair gives 1, and so did a missing family, a missing screen and an unresolved draw, added in turn. CPU time over the cap gives 2.

The strict bound on CPU time stays as it was: the watchdog looks twice a second and keeps a reserve of one CPU minute.

## Second reading

The [second reading](audit-script-reading-2.md) lets the base side run and found six points in the two helper scripts, none in a fit. All are repaired.

| Finding | Repair |
| --- | --- |
| A save could join two histories, and an old part of another group passed | A save compares every row of the ledger with the stored rows first. A part may hold only families of its group |
| The projection underpriced work to come | A family without a clip is priced at the upper 95% limit of its share of clips, an unstarted one at 5%. A slow pair raises the price at once. The output says that this is a forecast. The hard limit is the four caps, which add up to 100 hours |
| Exit 0 missed unresolved calculations inside a result and absent fields | Both count as unresolved, and so does a pair without its four comparisons |
| A refused save could spoil the parts | The new part is checked before it is written |
| A restore lost the lists of requests | Each part carries them |
| A family with an error printed `done` | It prints `open` |

The checkpoints of 2026-12-30 23:17Z restore, save and read with the repaired scripts: 79,158 screens, no unresolved result, 49 CPU-hours projected. One draw of `blip_projection_ladder` clips outside the expected designs (`l_2000`, draw 24). Its clipped coefficient has ratio .9955 and reach .002, far from the rule.
