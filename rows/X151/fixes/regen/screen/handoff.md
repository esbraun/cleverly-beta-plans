# Handoff: consolidated re-run (thread "Plan one consolidated study re-run")

State 2026-12-22 15:45Z:

- C is cleverly-tmle `4940e26b` (#1257, X151's library PR). Run list: its `reruns-pending.md`, 18
  studies, about 1,350 core-h (`plan.md` section 0).
- `drtmle_stratified` is out and `few_cluster_point_estimands` (brief G) is on hold (the
  coordinator's call, 2026-12-22); `plan.md` section 0 has the forecast and the trigger. The other 16 studies, about 400 core-h, launch now.
- Both briefs are written: `brief-rerun-gcp.md` (few-cluster-point-estimands, 15 Spot VMs in five waves,
  about USD 15-20) and `brief-rerun-cloud.md` (runners H1 to H4, and the laptop's Docker rows).
  Scripts in `rerun/`, reviews in `review-3.md`.
- Runs started 2026-12-22 15:48Z. Results as they are read: `results.md`.
- Next: the coordinator starts H1 to H4 and the laptop queue; brief G waits for its trigger. Results land on cleverly-tmle branches `claude/x151-rerun-<directory>`, checkpoints on plans
  branches of the same name. This thread reads them and hands registration to X151-F5's owner.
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
