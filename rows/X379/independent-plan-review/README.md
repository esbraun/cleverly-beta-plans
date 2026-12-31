# Scripts of the independent plan review

Run with the library at `810f4aeb`, plus pandas and joblib, one BLAS thread. They read the prototype in `../probes/retry.py`.

| file | what it does |
| --- | --- |
| `sep.py` | the separation rule against an independent linear program, 6,000 samples, degrees 1 to 5 |
| `hunt.py` | looks for a fit that succeeds today and that the new check would refuse, 20,000 samples |
| `own.py`, `high_side.py` | inputs the plan does not name |
| `cover.py`, `coverx.py` | coverage in sample and with 5 folds: `coverx.py bin -4 .1 4000 1 800` is law, centre, slope, n, covariates, samples |
| `repair.diff` | the repair of M1, as a patch of a copy of `../probes/retry.py` |

For the repaired figures, patch a copy of `retry.py` and point the scripts at its folder. The split "plan refuses" is a
fit in which a fold's raw gap is above 1e-8.
