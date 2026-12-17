# Q3 step 0: Opus design review (2026-12-17)

**Verdict: APPROVE WITH CHANGES.** The changes are applied in `post-release.md` "Step 0" and in
`brief.md`.

| # | Finding | Remediation |
| --- | --- | --- |
| 1 | No known code path moves these rows between 9029c60e and 08a5e5ac. F1 and F5 were already in at 9029c60e. `inference/cluster.py` and `_arm_leverage.py` are unchanged. The `influence.py` and `replicate.py` diffs touch only paths this study does not reach. ATT_ARM_FLOOR moves only a shown label, which no property row records. Empirical check: 28 keys (two per option) × 4 draws, 19,756 rows, bytewise equal at both commits. | Basis for running step 0 |
| Blocker | `provenance-revisions.md` cannot declare a property RUN that differs from the primary's commit. | The records PR states the property RUN (9029c60e) in the combine commit, a `run.log` line and the study page, and commits the replay table as an artifact. A manifest `configuration` key records the property commit. |
| Major | A sample of one key per scenario and family is about 5% of keys. | Replay **every** finished key over the full 100-draw audit block. |
| Major | "Equal" was undefined. | Bytewise on every audit column (`requested_replicates` excepted, which is the run length). The replacement records and lost counts for those draws must match too. No tolerance. Text columns are compared by value, because pandas and pyarrow may store them as object or string. Any difference means a full rerun at main. |
| Should-fix | Code-path audit: memory preflight, X152-F4, X158-F6. | Run at `P_PROCS=3` on a 16 GB runner, as production did. A fit lost to the preflight would show as a lost-count difference. X152-F4 and X158-F6 would show as lost-record differences on the replayed draws. |
| Should-fix | The primary (stacked estimated ATT on `unequal_share`) runs at main, where the floor is 24. | The records PR states whether the primary's columns record a status. They do not; check at registration. |
| Minor | Full-rerun wall time. | If step 0 fails, use 16 runners × 6 shards (about 20 h) or 24 × 4 (about 13 h), not 12. |

Smoke at 08a5e5ac: 2 keys (`equal10__ipsi__j20`, `equal10_share__projection_difference__j6`)
replayed equal (`smoke/`).
