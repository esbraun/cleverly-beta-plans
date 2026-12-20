# Handoff: consolidated re-run (thread "Plan one consolidated study re-run")

State 2026-12-20 23:00Z:

- Eric chose "Replay check only" (21:56Z) and "After every study-moving fix lands" (22:17Z).
- Done and reviewed:
  - `plan.md` rev 3, after design review 1 and confirming review 2 (`review-1.md`,
    `review-2.md`);
  - `audit-map.md`;
  - `screen_replay.py`, sha256 `3d683f85…`;
  - `brief-dry-pass.md`, after a brief check whose fixes are in.
- Next:
  1. Ask the coordinator for two Sonnet medium runners for the dry pass (shards 1/2 and 2/2), and
     read their branches `claude/x151-screen-dry-out-{1,2}`.
  2. Route each stale-at-D record to the coordinator.
  3. Write adapters for the streams that are not replayable.
- Waiting on:
  - X151's library PR. The X151 thread sends its merge commit and the reruns-pending list.
  - The M-class audit rows and the C-class audit rows (`audit-map.md`).
  - C, the commit those land at, after which step 4 runs.
- Before step 4:
  - the `hunks` scratch-commit control;
  - the audit of design-determined lines;
  - an A/A replay.
