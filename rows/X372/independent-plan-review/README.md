# Scripts of the plan review

Run from any folder with one thread and `PYTHONPATH=<tmle>/src:<tmle>:<this row>/probes`. They use the plan's prototype in `probes/guard.py`.

| script | question | CPU time |
| --- | --- | --- |
| `bound.py` | Is B at least the relative score of 4,500 random and aimed recodings, and equal to a dense computation? | 1 min |
| `sweep.py N KINDS` | Does an ordinary fit lose its converged verdict? Kinds are in `rev2dat.py` | 1 min for 8 |
| `polynomial.py KIND N` | The same for raw powers of an age, a year or an income | seconds |
| `rounding.py 300`, `2000`, `8000`, `light`, `year` | When does rounding in B exceed `tol`? | under 1 min each |
| `size.py` | Memory and time of the walk | 20 s |
