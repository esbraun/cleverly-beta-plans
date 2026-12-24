# X299 replay mechanics

Use only after preflight and coordinator release under the runner brief. One
private worker, one locked Python 3.13 dev + study environment, four sequential
processes. No additional smoke. These are the two historically timed fixed
workloads in the [R-124 brief](../../external-review/external-follow-up-audit/briefs/R-projection-warm.md).
No throughput extrapolation to a study. Keep the full hour and custody stops
from the runner brief. The launcher enforces per-cell limits only.

From a clean plans root checked out at the released full SHA `REV`, ensure
these plans commits and blobs are present. For a shallow checkout fetch the
missing objects before timing, or supply them in the private checkout bundle.

```bash
git fetch --no-tags --depth=1 origin 1ca15c3b195c08bf4dbd2c10f4dee542cc291330
git fetch --no-tags --depth=1 origin 42bd97e279ee541610e2651f2a07c89757e949d7
```

The launcher reads the seven historical blobs and reviewed probe with
`git show`, checks each Git hash and records the manifest in the private
archive. It never changes the source checkouts. The Python adapter compiles
the checked probe with exact single replacements. It drops the budget and
payload checks, removes report text, records complete Wald values and adjusts
expected counts and timing directions. Each invocation sets six native thread
limits, uses isolated Python, places the selected checkout's src first and
verifies the loaded package path. Leave the shared environment unchanged.

Set `BASE` and `CANDIDATE` to the released full library SHAs. Use absolute
paths for both clean checkouts, the shared interpreter `PY` and a new private
directory `OUT` outside all three checkouts. Use Linux with GNU time at
`/usr/bin/time`, GNU timeout, setsid and procfs. Run each line separately,
in order, checkpointing before advancing. Stop on any nonzero exit. Verify
the worker still has time for the cell plus custody before starting it.

```bash
bash rows/X299/replay.sh "$REV" "$BASE" "$CANDIDATE" "$BASE_LIB" "$PY" "$OUT" baseline inter30n10warm
bash rows/X299/replay.sh "$REV" "$BASE" "$CANDIDATE" "$BASE_LIB" "$PY" "$OUT" baseline linear70n10warm
bash rows/X299/replay.sh "$REV" "$BASE" "$CANDIDATE" "$CANDIDATE_LIB" "$PY" "$OUT" candidate inter30n10warm
bash rows/X299/replay.sh "$REV" "$BASE" "$CANDIDATE" "$CANDIDATE_LIB" "$PY" "$OUT" candidate linear70n10warm
"$PY" -I rows/X299/replay.py check "$REV" "$BASE" "$CANDIDATE" "$OUT"
```

Each `OUT/<arm>-<task>` directory is exclusive. Retain it privately even on
failure, including archive, events.jsonl, time, status and stderr. Never print
the inputs, events or learner logs. Only cell.json and the final summary.json
are compact plans receipts. Preserve cell identity in checkpoint paths.
After a restart follow the brief's custody rules, restore verified directories
and recheck a completed cell without execution by appending its arm and task
to the final check command. Never relaunch a touched case.

Each cell validates the four native reports, phase pairing and counts, then
the last-fit controls in forwarding and reuse order. The final check requires
matching environments and Wald results, including ordered terms by digest.
Clocks are seconds. Warm entries are indices 1–3. The median of paired ratios
and ratio of medians are distinct. Sensitivity adds build and plan to median
fit. Review every direction flag (index 0 is cold), reuse timing and measured
ratio before any claim. A successful validation confirms receipt integrity
and mechanical checks only. No retries for timing.
