# X316 repeat review of checkpoint and recovery changes

**Queue as is for the two-ID smoke after assignment and preflight.**
The smoke recovery changes pass static review. **Hold the census draft.**
One census-only should-fix remains, with no declaration change. No launch,
transfer, measurement, reservation or approval follows from this review.

Compared plans `d415f824ba8f3ef1dc6d1d7665f55d22d967c8bc` through
`8936746e114b303906370e5c37aecdf6ec3556c2` against the O1–O6 review and
its remediation table. Smoke blob `c42302a04aa08608e8cbd64c63472974f5bf9df9`,
census draft `9ca6e11c519e89ef7f79f88fa76b73c67df3c650`, unchanged design
`4570240eb56af5ef3ed31c6c91d11fa508293b59`. Library
`4332c5dfc7721a44a5da9f863219f77b1f2d248a`, base
`db5a9683934db995ba3cf55a94ab8915f22b5108`, replay
`b2f4682e2f092fb12d26601734a12f632f1bce7f`, recount
`1e23413a320e43f17133c04f6d0da55f58b670ac`. No tests, probes or fits.

## Finding

**O6 still open, should-fix.** The stated split is missing from the diff.
In width-census-draft.md:113,621–666 a replacement restores report.json
outside out, then needs the reduce helper. The installation block still
ends with `bash reduce write` and `bash save report.json`. Running the
block stops at the write guard on the restored file. Skipping it leaves
no helper for the check. The exclusive create and byte comparison in
tests/studies/curve_levels_recount.py:564–575 protect the existing bytes.

End the common installation block after the heredoc. Put write and save
in a separate fresh-only block. After verifying the restored merge,
match the restored report digest to the durable original receipt, including
the original exit and blocker disposition. Run only a pending check.
If the verified check was recorded already, reconcile it and hand off.
Missing or conflicting receipts require review. Keep the adverse exit
and message checks intact. Repeat review of this change before use.

## Other fixes

| Item | Static assessment |
| --- | --- |
| O1 | Closed. Census lines 74–93 resolve origin in the checkpoint worktree and require one exact remote ref matching the archived SHA. Smoke stays independently pinned. |
| O2 | Closed. Smoke lines 100–126,444–497,550–598 and census lines 187–200 require durable step records, independent listings for every attempt, complete pairs and fresh verified downloads. Unknown status blocks dispatch. Encountering an unseen failure cannot justify continuing from an earlier clean acknowledgement. |
| O3 | Schedule corrected, feasibility pending. Census lines 242–252,302–342,381–397,563–576 use absolute 390-second intervals with at most 389 seconds for the whole acknowledgement path. The planned 779-second bound leaves 121 seconds to 900. Confirm the six concurrent transfers and serial operator work fit with margin before assignment. |
| O4 | Closed. Census lines 270–367,399–433 launch isolated groups, retain the failed group for shutdown, bound escalation and require independent quiescence checks before stopped backups. Uncertain ownership or exits stop recovery. |
| O5 | Closed. Smoke lines 509–537,588–598 and census lines 548–567 compare every committed path and blob within the cumulative smoke or individual census key before staging. Stale historical prefixes receive separate treatment. |

## Repeat design assessment

No affected statistical cells. The gated table and joint deterministic
intersection in [the design review](width-design-review.md) carry forward.
The direct isolated worker retains the side cwd, interpreter, absolute head
driver, six indices and resume protocol of tests/studies/curve_levels_replay.py:741–850.
The two smoke witnesses per side, 1,600 paired census IDs, historical and
live checks, 1,592 threshold and adverse-result policy are unchanged.
No new control, power calculation or statistical claim is introduced.
Smoke gives operational evidence only. Census sizing, budget, final review
and the separate decision await accepted smoke measurements.

## Remediation

| Finding | Change |
| --- | --- |
| O6 | 185d5c16b9ec ends the install block after the heredoc. A new report requires a verified merge and no unresolved attempt. Restored reports skip creation and proceed to verification only. |
