Merge after fixes. 0 blockers, 0 majors, 0 minors, 0 nits.

## Verified, no finding

- The sole major in worker-review.md is resolved. In 235c2b49d6d..fcc4b2ba633, _start_measurement saves each worker's VmHWM before any reset. _worker_peaks checks all final readings against their post-reset baselines and requires at least one increase before taking each PID's larger peak.
- I ran the three helpers from fcc4b2ba633 with simulated process counters on Python 3.13. Startup highs of 450 and 290 with final highs of 280 and 480 charged 930. From baselines of 220 each, both flat readings and a drop on one PID despite growth on the other failed. The selection phase won at 950 with 20 parent growth. The later phase won at 1040 with 40 parent growth and 1000 held.
- The 1,500 by 1,200 solve adds the corrected sum to parent growth. Both the 3,000 and 60,000 row fits pass it to the selection phase and retain the map-return RSS sum for the later phase. No threshold, route assertion, skip or exemption changed. This repeat did not rerun the Linux module or verify its logs.

## Findings

None.
