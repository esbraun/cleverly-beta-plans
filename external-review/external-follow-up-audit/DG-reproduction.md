# Fixed interval scope reproduction

The [independent job](briefs/DG-target-review.md) used a new dedicated GCP worker and isolated interpreters at [plans d3ad7db8981](runs/wave-support-target-review.txt). Library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Run from the audit directory via `bash briefs/short.sh support-target-review "$REV"` at that revision. The release verifies the three original probe hashes. Originals remained untouched. Deposits through dae27763d33.

| Probe | First result | Reproduction | Lines | Shared SHA-256 |
| --- | --- | --- | ---: | --- |
| tilt | [original](runs/G/tilt-scope.jsonl) | [repeat](runs/target-review/tilt.jsonl) | 89 | `27ab95ad292c4d2a72bfef9b0488be8a70c504406ed7c8341d5e174434291886` |
| boot | [original](runs/evidence/boot-targets.jsonl) | [repeat](runs/target-review/boot.jsonl) | 6 | `5d60d8c28f6fb3438ebba0d8dcc9372cb40046b3acd028c070f7877876bcb9c1` |
| band | [original](runs/evidence/band-targets.jsonl) | [repeat](runs/target-review/band.jsonl) | 8 | `b61ae2b11ddee5d94b54a38b7f799c35ba17eb765b3a89173cf3c7d16357d5f0` |

All 103 records matched byte for byte, including warnings, controls and numerical results. All six statuses were zero and stderr files empty. [Tilt review](reviews/G-tilt-scope-challenge.md) distinguishes the explicit license, descriptive controls and narrow evidence sentence. [Target review](reviews/D-targets-challenge.md) distinguishes arm-specific percentile intervals from the measured difference, and expanded simultaneous families from the seven-member default. See [tilt results](G-tilt-scope-results.md) and [bootstrap and band results](D-targets-results.md). These are repeated observations of fixed public calls. The replications supply no new sampling information and cannot establish calibration.
