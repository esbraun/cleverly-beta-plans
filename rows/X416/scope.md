# X416 scope: one tested runner for sharded studies

Opened on 2026-12-31 from an assessment of where review findings came from. Eric adopted it the same day.

**Why.** Much of the review effort on recent statistical rows went into the study code, not the library.

- [X353](../../archive/closed/2026-12-31-X353.md): five of the seven blockers in the finished change were in its study and tools.
- X338, [study reading](../X338/study-reading.md): missing coverage was cast to true, so a study without coverage values could pass, and the writer dropped evidence that the saved rows cannot give back.
- X338, [audit script reading](../X338/audit-script-reading.md): a restore accepted jobs of another machine, ignored conflicting digests, and could overwrite a surviving checkpoint.

**What exists** at cleverly-tmle `810f4aeb`. The replicate loop is shared already: `fit_replicates` and `fit_properties` in `tests/studies/evidence/replication.py` record a failed fit,
checkpoint each replicate, and resume under the driver's key, and `failures.py` judges a cell that lost replicates. Around that core each study writes its own parts:

- 29 modules in `tests/studies` define `shard_checkpoints`, in 12 different forms, and most also define `shard_payloads`;
- pilots, replays and audits outside the regeneration driver write their own checkpoints and restores;
- each study writes the reader that turns saved rows into verdicts, and so decides again what a missing value means.

**What to build,** in `tests/studies/evidence/`, on top of the core and not beside it:

1. one shard plan, from which a study gets its shard keys and checkpoints;
2. one runner for pilots, replays and audits, with a time limit, checkpoint, restore and merge. It refuses a checkpoint of another run, commit or declaration, and a merge with a shard
   missing or present twice;
3. one strict reader. It compares the saved rows with the declared cells and replicates and names each missing, repeated or foreign one. A missing or non-finite hit is never a hit: it counts as a miss, or as the study declared before
   the run.

**Decide in the plan.** How a withheld interval is read: the declaration of each study says so, because a miss is not always the cautious side. In a control that must fail, a miss helps it to
([X405, review](../X405/independent-plan-review.md)). Whether the postponed driver sources at plans commit `334bd59841c1` serve as a start.

**Acceptance.** Each fault above has a test that fails on the old behaviour: missing coverage, a dropped, repeated and foreign shard, a foreign checkpoint, an interrupted save, a failed fit. Two finished studies give the same rows and
verdicts through the new parts, byte for byte. New studies use them, and [the studies guide](../../guide/studies.md) says so.

**Not in scope:** a rerun of any study, or moving every old module. An old module moves when its study is next changed.
