# Independent static preflight for warning recovery and H re-pins

**Pass for coordinator release** at plans `7c80c675205b22181127bc3906c55bc72f07fcdb`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Scope is the unstarted capped control and two unlaunched H assignments only. No execution, network, worker inspection or new result interpretation.

## Recovery

At the original plans revision `107d54050cc1800a008ee54d758221a7ad0e40ea`, `one` sanitized three files in a loop and left the caller's `file` pointing at stderr. The upload used the intact prefix. The next status read therefore targeted `uncapped.stderr.status` and failed before the second iteration. The deposited status is zero, all six ordered stages are present and stderr ends at the end marker. At both receipt commit `a3957a6817c967443a6508fa85d7f11e1d3374f0` and the proposed pin, the four uncapped files form tree `26d86c94fb71f3587e8823883bfa24babf3ab811` and the environment blob is `f3e1dcf801c8b9f657f7637d5408697ce44cba5e`. No capped output is tracked. The coordinator supplied the private deposit verification, absence of a capped start or survivor and retirement of the original worker and disk.

[Dispatcher](../briefs/short.sh) now makes `file` local. The explicit `res-late-warnings-capped` case precedes the wildcard, checks both identities and clean inputs, and uses literal paths for one capped invocation and its status and line-count checks. The original probe is unchanged. Isolation, locked dev setup, six single-thread settings, 90 seconds, 8 GiB address ceiling, 3 GiB reserve and group cleanup remain. Never dispatch the original pair.

Use the [recovery brief](../briefs/R-swap-warning.md) on a fresh one-hour lease and unused prefix after reconciling both deposits. Preserve environment and warn-capped packets including native stderr. The shell pins the old environment blob but does not compare new runtime values automatically. Verify package versions, Python, CPU count and thread settings across leases, six stages, markers and warning controls before interpretation. Hold differences or ambiguous starts without replay.

## H and other callers

Both old pins would lose the caller's prefix after the first upload. Use the reviewed revision for both.

- [Buffer](../briefs/H-buffer.md) compared with `d02d989859b7b47ea657a43d3c1d84b41554a38a` retains the brief, buffer and ladder code, both med and imed L0 100000 × 20 JSONL inputs and statuses, control then med then imed, and 300 seconds each. New L1 deposits are outside the read set. Group cleanup now also covers buffer.
- [Threads](../briefs/H-threads.md) compared with `6cc1456ff2aea886c9188cd53705f36ab82b5ecc` retains the brief, probe, verified LightGBM wheel requirement, eight ordered cells, 120 seconds each and group cleanup.

Both retain locked dev and study extras, hash seed zero, per-case backup before status, empty stderr and three-line checks. No other R, A or H dispatch examined depends on a caller's `file` surviving `one`. The ladder and post-fit loops use separate output handling, A snapshots call `save_part`, and R staging helpers scope their own filenames. No additional re-pin indicated for this defect.
