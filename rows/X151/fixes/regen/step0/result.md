# Q3 step 0 result (2026-12-18): PASS, 736 of 736 keys equal

- **Runner replay** at RUN 08a5e5ac, on plans `claude/x151-step0-replay` 97a68dd9dd6: 735 keys
  replayed bytewise equal. The 736th, `unequal_informative__tilt__j15`, could not be compared:
  its P7 output on `claude/x151-regen-property-P7` lacks `property-audit-rows.parquet` and
  `property-moments.parquet`, because plans `.gitignore` drops `*.parquet` and the runner never
  force-added them.
- **Fill.** The row thread reran that key's shard (63 of 96) at 9029c60e. All the other keys of
  shard 63 were already done, so only this key ran (809 CPU-s; `fill/regen.log`).
  - The regenerated `properties.csv`, `property-failure-accounting.csv` and
    `property-replacements.csv` are byte-identical to the committed P7 files.
  - `key.csv` matches except for cpu_seconds.
  - The regenerated files are in `fill/unequal_informative__tilt__j15/`; the parquets are
    force-added.
- **Replay of the filled key** at 08a5e5ac: equal (`replay/unequal_informative__tilt__j15.json`).
- **Conclusion.**
  - Under the reviewed rule (`review.md`), every finished key's audit block, replacements and
    lost counts are bytewise equal at RUN.
  - All 736 keys are finished at 9029c60e. P5 and P8 completed after the post-release note was
    written, so nothing remains to run on the property stream.
  - Q3 proceeds to the combine and the primary at RUN, declared as `review.md` requires.
