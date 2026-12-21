# Handoff: consolidated re-run (thread "Plan one consolidated study re-run")

State 2026-12-21 02:45Z:

- Eric chose "Replay check only" (21:56Z) and "After every study-moving fix lands" (22:17Z).
- Done and reviewed:
  - `plan.md` rev 3, after design review 1 and confirming review 2 (`review-1.md`,
    `review-2.md`);
  - `audit-map.md`;
  - `screen_replay.py`, sha256 `3d683f85…`;
  - `brief-dry-pass.md`, after a brief check whose fixes are in.
- Dry pass at D = e42b72ba, K = 2, done (runner branches `claude/x151-screen-dry-out-1` @
  fd62fa112e2 and `-2` @ ab6fcd36477; keep them until step 4). Combined over 204 registered
  studies: 78 replay unchanged, 126 re-run (`dry/combined-classified.json`). Unchanged at D is
  not a selection: the final replay at C decides.
- About 57 studies are stale on main already (`dry/stale-at-main.md`): records hold identity
  Wald intervals while main builds range-logit / MOVER intervals, and 118 study modules write
  `inference_scale` "identity" as a literal. Sent to the coordinator for an owner 12-21 02:20Z;
  the label fix must land before the re-run.
- Next:
  1. Tool follow-ups in `dry/stale-at-main.md` (timing columns, aggregate extras), with a review.
  2. Adapters for the streams that are not replayable, and settle the S3 failures.
- Waiting on:
  - X151's library PR. The X151 thread sends its merge commit and the reruns-pending list.
  - The M-class audit rows and the C-class audit rows (`audit-map.md`).
  - C, the commit those land at, after which step 4 runs.
- Before step 4:
  - the `hunks` scratch-commit control;
  - the audit of design-determined lines;
  - an A/A replay.
