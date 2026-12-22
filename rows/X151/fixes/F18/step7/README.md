# X151-F18 step 7: registered run output

Run at cleverly-tmle `0d99f0708cb29cd344fc5cd0d58c24dec888008a`, all 194,000 replicates.
`cleverly_path` was redacted to `<redacted-vm-home>/src/cleverly/__init__.py` in every unit's metadata and in the logs. Nothing else was changed.

- `summary.json` and `report.txt` come from `summarize`. Its output on the originals and on the redacted copies is byte-identical.
- `SHA256SUMS.txt` lists the hash of each original, the hash of its redacted copy, and the file. Every array and every other metadata field was checked to be equal.
- The units and logs are on the branches `claude/x151-f18-step7-out-1` to `-4`.
- Shard 3 was preempted once and resumed from a snapshot. Its first VM's logs were lost, so its `core.log` shows only the resume and its `sl.log` starts at the 21st unit. The units of the first VM are complete.
