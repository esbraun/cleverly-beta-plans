# Void for the shipped route: the logger hid the unit groups

Every H1, H2 and H4 number in this directory, and every reading, sizing and decision taken from them, is void.
The cause is the study's `ensemble_log` (`tests/studies/mtp_ratio_second_order_run.py`), which wrapped `SuperLearner.fit` with `*args, **kwargs`.
The route hands unit groups only to a fit that names `groups`, so every logged ensemble ran on inner folds that split a unit's stacked copies (`ratio-fix-plan.md`, section 1).
The oracle arms H3 and H5 fit no Super Learner, and their numbers stand.

The logger is fixed on cleverly-tmle `claude/fix18-lawh` (39d4dfe, 19a0852f). `check_ensembles` now refuses an ungrouped node-2 fit.
Four grouped H2 fits at n = 8,000 (`../../stage6/h/`) read a `scale at 2` curve of 0.58 to 0.71, against the oracle's 0.88 to 1.06.
The b28b848 default therefore still falls short on law H.
The docs that quoted this directory are corrected in cleverly-tmle #907.
