# X314 route driver second repeat

Static review from `200246fe1c79` to `57ce1c3a0cbf` against
[availability rev 2](route-availability.md). No blocker, major or minor.
[Previous major 1](route-driver-repeat.md) resolved. No tests, probes
or studies run. The outside hold remains in force.

- `route_driver.py` lines 214-257 remove progress writes from the drain.
  Count published records for progress. Closed or broken stderr no longer
  prevents exclusive marker creation. Pending work is cancelled after an
  error, remaining completed results are inspected, and collection fails
  after draining. Report stdout is separate from collection.
- `test_route_driver.py` lines 81-126 retain failure-first coverage and
  add success, failure, success with broken stdout and closed stderr.
  The checks require zero stdout writes, both exact success envelopes,
  a sanitized worker marker for the failed key, failed collection and
  rejection on reopen.
- Publication and storage failure controls still cover each independent
  channel. Preserve private stderr and investigate a failed collection
  before retry even when storage could not publish a marker.
