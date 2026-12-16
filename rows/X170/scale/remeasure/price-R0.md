# The walk's price at R0, from the plan alone

`/tmp` script run by the X170 thread at cleverly-tmle `9cfc0cd6` on the X170 route's R0 frame
(n = 100,000, p = 100, two causes, L0 treatment), without fitting: `_planned_fits` took 0.28 s,
and `fit` raised the warning before its first nuisance fit (the script stops at `_initial`).

- Walk grid: 37,913 event-support times (57,980 distinct times).
- Price: 2.7 core-hours (1.9 to 6.3), extrapolated past the calibrated cells.
- Warning: "CostWarning: The targeting walk is estimated at about 2.7 core-hours (1.9 to 6.3), a
  wall time of 1.9 hours to 6.3 hours on one core whatever the fit has, since its steps run in
  turn. It visits each of the 100,000 units at about 37,913 grid times for each of its 2 causes
  on every pass (57,980 times with a hazard learner that jumps at every time) (extrapolated past
  the calibrated cells), so it grows about as the square of the units: ... Price a change with
  planned_fits() before fitting."

Script: [price_r0.py](price_r0.py).
