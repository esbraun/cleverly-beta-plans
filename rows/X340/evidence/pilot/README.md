# The pilot of cumulative-bound-omission

Run at cleverly-tmle `a3c27f4b`, code digest `f30020f0bfe4`, stream `x340-pilot`: 73,800 draws of the 25 cells, no failed fit, 3 h 40 min
on 4 cores (14.6 CPU-hours). [gates.csv](gates.csv) holds every gate and [decisions.csv](decisions.csv) what the pilot rules say.

**Every gate passes and every cell reads `declare`.** The readings nearest a line:

| cell | reading | line |
| --- | --- | --- |
| B1, shown for a small reach | .920, lower 99% limit .904, on 2,166 draws | .90 |
| B1, all shown | .921, lower limit .905 | .90 |
| E1, shown | .942, lower limit .929 | .925 |
| E2, share shown | .81 | .85 |
| C4, clipped | .823, upper limit .839 | .90 |

At the pilot's own readings the declared draw counts pass the coverage and share gates together with probability above .99 (the design test
computes it from the table of readings, `tests/studies/cumulative_bound_omission_pilot.csv` in cleverly-tmle).

**On the run's commit.** Main was merged after the pilot, with changes in the hazard engine. Draws 0 to 11 of every cell, both arms, were
fitted again on the merged code: every number and status is equal, with a largest difference of 0. So the pilot stands.
