# DRTMLE_scale refitted without the calibrated variance

Diagnostic, not registered, 2026-12-22. `drraw.py` refits the cell's 800 registered draws at the run
commit `0d99f070` with `DRTMLE._calibrates_variance = False`, the setting that ships. `dread.py`
reads the three `.npy` files.

| estimand | coverage | coverage without the leverage factor | labelled | median SE / SD | registered, calibrated: coverage of supported fits, labelled |
| --- | --- | --- | --- | --- | --- |
| EY1 | 0.944 | 0.938 | 1 of 800 | 0.85 | 0.955, 19.4% |
| ATE | 0.929 | 0.915 | 1 of 800 | 0.84 | 0.956, 20.3% |

The root mean square SE over the SD is 1.65 (EY1) and 1.37 (ATE), because some fits have an SE four
times the median. So the median is the one to read. `DRTMLE` runs short here, almost always without
a label. The library states it in `inference.md` and in roadmap F44 (f).
