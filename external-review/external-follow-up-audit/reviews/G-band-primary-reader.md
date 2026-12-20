# G band primary reader preflight

**Conditional GO for the PJ1 and LJ1 primary readers only.** Hold both launches until the coordinator verifies and commits all three complete deposits and logs, checks the final read pin and issues a separate readout release. This static review makes no inference from partial records. It releases no fit, recovery, interpretation or confirmation.

Compared fit freeze `83b6258843cb6f82e8f94d73522afc02c7c37b90` with plans `f9567bd4db4f08ec7010b8397804cc89dab372cb` for library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The nine modules in the suite, R supervisor, revision 2 plan, pilot wave and production brief are unchanged. The shared dispatcher changed for other jobs. Its G reader still selects the study fixture, locked dev environment, single native threads, group cleanup, 600-second limit and correct argument order. Recheck those paths and the suite at READ_REV. Use the original fit freeze as origin and both endpoints for each command in [the brief](../briefs/G-band-main.md#primary-readout), on separate fresh workers.

## Before either launch

Require exactly the [released producers](../briefs/G-band-release.md) and revisions for PJ1 p0 [0,1250), LJ1 l0 [0,625) and LJ1 l1 [625,1250). Reconcile transport hashes, canonical paths, duplicate copies, pending files, waves, fit and verification statuses, stderr contents, verification receipts, resource logs, terminal uploads, finished state and worker cleanup. The reader checks each law independently, scans a limited glob, accepts a broader producer pattern and tests stderr existence only. It cannot establish the cross-law deposit gate or terminal proof. Any discrepancy holds release under the [prior review](G-band-main-review.md).

## Reader and return checks

The reader requires exact index coverage, matching metadata and seeds, validated completed calls and one ordered compressed-file digest receipt per window. A stale failure preserves the valid clean call. Missing eligible clean readings leave both decisions unresolved. With 1,250 eligible clean readings the unrounded upper tails use strict .001 alarms (89 nominal, 160 gross) and inclusive [.0001,.01] triggers. The first 100 pairs require 100 eligible plants and at least 80 signed detections (positive PJ1, negative LJ1). Weak sensitivity blocks favorable clearance while retaining clean alarms and triggers. Support strata are descriptive.

Verify one JSON record per law, read and fit pins, suite, wave, status, stderr, timing, receipts, denominators, marginal intervals, signs, tails and triggers. Inspect indexed failure messages and underlying warnings for refusals or public-check errors hidden by category totals. Preserve both readouts separately and stop for statistical review. No code or study was run for this preflight.
