Design review 3 probes (declaration review at cleverly-tmle ec11f81f).
Run from a `git archive ec11f81f` copy as cwd with PYTHONPATH=src and the repo .venv python.
blocks.py   -> out_blocks.txt   calibration_stop block readings per gated arm from the committed pilot
spot.py     -> out_spot.txt     one draw per route refitted on the merged tree vs committed pilot rows
ci_full.py  -> out_ci_full.txt  density/DR pilot arms refitted: shipped (skew-t) vs committed symmetric coverage
ci_clf.py   -> out_ci_clf.txt   classifier G/T: shipped half-width over the symmetric one (5 draws each)
ci_long.py  -> out_ci_long.txt  LTMLE: interval scale (range_logit / mover) and half-width ratios (2 draws)
ci_probe.py                     interval_scale / df / acceleration of the point fits
