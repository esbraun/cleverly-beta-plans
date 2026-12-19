# Independent findings review of D

**D-001 confirmed, S1 under audit sections 3 and 9.** No revision needed. No other S1 or S2 in D.

I reran `probes/D/grid_fit.py` (seed 712) against `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` with Windows Python 3.13.18, `-B` and OMP, OpenBLAS and MKL threads each set to one. With the same 1,000 rows and learners, the default and 0.65 correction bounds yielded [0.043786, 0.164989] and [0.043567, 0.165179]. Both reported `supported`, T01.binary, empty limits and no scope warning. Changing only `g_bounds` to (0.35, 0.65) yielded `experimental` with the reason.

The strongest objection is that the options table calls this the same estimator (`docs/technical-reference/point-treatment-tmle.md:851`). But the bound changes the initial predictions used in targeting (`src/cleverly/fluctuation/iterative.py:712`, `src/cleverly/utils/bounds.py:89-99`). Both canonical constructors leave the default in place (`tests/studies/canonical_tmle.py:239-260`, `canonical_properties.py:453-467`). The bootstrap and band were unused. Neither the known limits nor the learner caveat identifies this unmeasured setting. X147-F7 covers naming, X150-F1 invalid bounds, and X151-F5/F18 sparse support. This finding concerns validation scope only. The interval change does not establish undercoverage.
