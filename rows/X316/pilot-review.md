Needs another review. 1 blocker, 1 major, 0 minor, 0 nit.

# X316 fixed-arm pilot implementation review

Static review of library b2bbab09483 and 1b9b44df74f with dependencies at
1b9b44df74f against plan rev 2, early-fit and the study guides. No tests, Python,
fits, benchmarks or launches. Adaptive arms, sizing, design and the runner brief are
separate gates. This review authorizes no run.

## Verified, no finding

- The new unit file uses injected functions and synthetic outcomes. No worker or
  estimator dispatch, no shared test or exemption edits, no changed thresholds.
- G17 at 2,000 uses smoke root 3160510 and pilot 3160502. The calibration replacement
  is 3160511. None reaches retired 3160503. The suffix continues pilot IDs 400–1599
  with the same four-word encoding. Modulo shards select absolute IDs, including
  on extension. Merge checks each request and ordered part before the full join.
- One owner draw and fit supplies all released endpoints together. Scored masks use
  time minus one for both cumulative arrays. Warnings and timings survive a caught
  fit error. The shared driver preserves position, kill handling and systematic stops.
- Clean pushed upstream, source tree, thread and external output guards apply even
  to smoke. Resume compares provenance, design, jobs, phase and shard. Use a tracking
  branch at the pinned commit, identical jobs on merge, and verified snapshots of
  request.json and complete checkpoint files. The CLI does not enforce GCP placement.
  Verify recovery and replay in reviewed smoke before scaling.

## Findings

1. **Blocker** — tests/studies/curve_levels_pilot.py:145–154,180–186 and
   tests/unit/test_curve_levels_pilot.py:92–99. The extraction handler has the
   error classes reversed. A changed target or configuration raises ValueError
   (curve_levels.py:229–264). A mixed pilot accepts that as a lost draw. A zero
   SE raises InvalidInterval, a FloatingPointError (221,273). The shared driver
   checkpoints a plain fitting-error message (evidence/replication.py:394–412).
   With one success alongside it, _vectors tries to parse that text as JSON and
   fails again on resume. Catch curves.InvalidInterval alone for the lost vector,
   propagate structural errors and test both with injected fixtures. Guard the
   decoder against non-envelope failures, including errors escaping sampling or
   diagnostics, so those stop with their original context. No other sibling
   curve-level driver decodes failure messages this way.

2. **Major** — tests/studies/curve_levels_pilot.py:235–255. A successful G17
   draw can lose both unscored arms or all node diagnostics and still pass merge.
   The pure success fixture itself passes with only one convergence flag. An
   extraction loss skips diagnostic checks entirely despite a completed fit.
   Check the exact fitted plan and horizon roster including all G17 arms,
   node times, counts and finite support summaries for completed fits, retaining
   legitimate empty nodes and nonconvergence. Require the corresponding failure
   stage for a missing fit. Pin dropped plans, missing nodes and missing
   extraction diagnostics with synthetic mutations. This concerns the collected
   fields only. The design tables in plan §5.2 remain a separate deliverable.

## Remediation for repeat review

| Finding | Library commit | Change and synthetic checks |
| --- | --- | --- |
| 1, shared with primary repeat | `9c06254e86d` | Only InvalidInterval enters the extraction loss path. Structural ValueError propagates. A marked pilot_loss object carries the failed draw through the row check. The decoder checks the record class, stage and replicate, and reports plain or malformed failures with the original context. Fixtures cover mixed success and loss, retained messages, warnings, clocks and diagnostics, structural errors and escaped worker errors. |
| 2 | `9f69648c777` | Every completed fit, including a numerical extraction loss, requires the full plan and visit roster, convergence and iteration fields, support summaries and ordered nodes with feasible counts and minima. Only a fitting loss can lack the fit. Mutations remove G17 coordinates at both sizes, drop an interior node, change its time and counts, inject nonfinite summaries, remove extraction diagnostics and change failure stage. Empty nodes and nonconvergence remain valid. |

Ruff formatting and lint checked both pilot files. Static work only. The fixtures use injected functions and constructed outcomes. No Python execution, tests, workers, fits or runs. Independent review pending.
