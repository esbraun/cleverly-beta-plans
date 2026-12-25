# X314 independent remediation review of missing-data targeting

**No blocker, major or minor in the proposed remedy for [finding 1](independent-plan-review-4.md).**
Static review of [missing safety](missing-safety.md) rev 3 and [plan](plan.md)
at 98dfa1d758d5 against library 68579f9b8f07. The hold remains. No fits or studies run.

- In `fluctuation/mechanism.py:782–884`, a converged free answer without a
  failure marker that misses qualification reaches recovery. So does a
  rejected clipped answer after hybrid search. Zero mass, true free
  nonconvergence and failure flags retain their exits. None explains the
  reported small-score success. In `_missing_step.py` the qualifier maps
  back to the original design and checks actual clipped predictions.
- In `_bounded_root.py`, preserving the first assembly protects certified
  disconnected roots and calls without a qualifier. Retrying only a verified
  assembly rejected by the qualifier avoids mistaking unsolved blocks for
  failures. The joint callback covers entry, neighbors, ordinary steps and
  plateau probes. The plateau flag must follow that callback. Keep full
  normalization, map each scale once and recheck the returned endpoint.
- A fresh scalar pass has one tight directional advance. The joint pass has
  100 BFGS attempts per column **total** and up to 20 restart sweeps with
  one polish each. A stall, separation, earlier unverified assembly or
  exhausted search can still refuse a fit. None licenses a relaxed return.
  The final mapped, gain, displacement and assembled score checks remain.
- The draw 0 and disconnected controls distinguish continuation from
  weakening the certificate. Unchanged qualified roots, independent scalar
  predictions, rejected plateau and margin cases and exhaustion cover the
  alternate exits. Keep the impossible-score and rollback controls.
- Pair keys 0–39 separately for each of the four missing routes against
  e8935ffeb594, with complete unique records and no new loss. The
  [probe](route_probe.py) suppresses warnings and saves at most one point.
  Its return counts cannot establish availability of individual targets,
  SEs or intervals. Apply plan §3's additional full-fit checks for every
  affected setting and size before more fixtures. The independent repeat
  and the coupled outcome repair remain necessary.
