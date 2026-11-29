# Draft: a conservative-SE reading for guide/studies.md "Red cells"

Proposed for X94 S-a (`torch-mlp-learners`, design review 2, B1). It would go after the
"finite-sample red" bullet and change that bullet's coverage clause. Not applied to the plans
repo. The code it describes is `mlp_reading` in `tests/studies/torch_mlp_learners_properties.py`
(commit 6223c35ea, which can be reverted on its own).

---

- A red calibration row is a finite-sample red only when the 99% interval of its SE ratio
  contains 1, the upper end of its coverage interval is at or above 0.95, and the diagnosis
  finds no defect. The coverage clause is one-sided, because over-coverage alone is no defect.
- A declaration may also give a red calibration row a conservative reading, before the run and
  only when a pilot diagnosis places the departure on the conservative side with no defect
  found. The row reads *conservative* when two things hold. First, its 99% SE-ratio interval
  lies wholly above 1 and has a lower end at or below the band's upper edge (1.07). Second, the
  lower end of its exact 99% coverage interval is at or above the band's coverage floor
  (0.92). This rule only fails to reject: at R = 2,800 it reads a true ratio of 1.10 as
  conservative about 73% of the time. So the row is published as "conservative, by up to about
  10%", never as calibrated. It registers a learner-named conservative-SE shortfall row with an
  owner in the Red-cell owners table, and it adds no green calibration row to the grid. A row
  stays a defect suspect in any of these cases: the whole interval lies above 1.07; the interval
  lies wholly below 1 and outside the finite-sample rule, since the anti-conservative side keeps
  the full band test; or the interval is conservative but the coverage is below the floor,
  which a too-large SE does not produce. The declaration states the designed chance of each
  reading at its R and the pilot's measured dispersion, and it applies the reading to every
  calibration cell of the arm alike.
