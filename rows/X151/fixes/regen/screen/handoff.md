# Handoff: consolidated re-run (thread "Plan one consolidated study re-run")

State 2026-12-23 18:15Z:

- C is cleverly-tmle `4940e26b` (#1257). Of the 17 studies kept in the run list, 15 have run and been
  read: `results.md`. X151 registered nine in cleverly-tmle #1267; six more are in #1288.
- `adaptive_iptw_pairing` is still running on the laptop. Checkpoints: plans branch
  `claude/x151-rerun-adaptive_iptw_pairing`. Results land on the cleverly-tmle branch of the same name.
  Next: read it, add its row to `results.md`, and tell the X151 thread.
- `few_cluster_point_estimands` (brief G) is on hold for a fix that narrows clustered intervals at 9 to
  20 clusters (X313 is the candidate). X187 part B merged 2026-12-23 and does not release it: `plan.md`
  section 0.
- No fix merged in #1285, or by Codex in #1275, #1276, #1284, #1286 and #1287, gives another study a
  reason to rerun. Each of those pull requests classifies its studies, or changes labels alone.
- Everything below is history of the replay screen, kept for its findings.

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
  `inference_scale` "identity" as a literal. cleverly-tmle #1232 (merged, `4b1b2f40`) lists
  the 62 stale studies in `recorded-before.md`: none re-runs. `reruns-pending.md` keeps
  `two_phase_tmle`, `ltmle_few_cluster` and `adaptive_iptw_pairing`, all in the run list. No label fix is needed:
  `inference_scale` names the SE scale, not the interval shape (schema and a test say so).
- X151 F5 0.2.12 constants selected (Eric 12-21 16:06Z, plans #1856,
  rows/X151/fixes/F5/v0212/results-v3.md): kappa 0 (no clustered term), weighted df-cap scope,
  b 0, F 20, F_att 24, F_is 160, propensity calibration k_min 20, ARM_LEVERAGE_EXACT on. On tmle
  claude/x151-f5-v0212 @ 96d25cc5, not final: X151 sends the library PR merge commit and the
  reruns-pending list after step 7.
- Next (dropped by rev 4):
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
