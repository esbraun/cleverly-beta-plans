# Scripts of the independent plan review

Run on cleverly-tmle `fcae02df` from its root, with `../probes` and this folder on `PYTHONPATH`, one numerical thread. Outputs went to `/tmp/r/out`; the paths in the scripts say so.

| script | what it does | output |
| --- | --- | --- |
| `hard.py`, `read_hard.py` | the six designs that failed the first two rules, draws 120000 to 123999 | `hard.out` |
| `dirs.py`, `rd.py` | one weight for each direction in place of one for all, on the first draws of two of them | `dirs.out` |
| `joint.py` | joint Wald tests at the truth, first design of `hard.py` | `joint.out` |
| `hardx.py`, `c2.py` | mean standard error over spread, which X54's width limit reads, at 11 and 30 clusters | `c2.out` |
| `two.py`, `attack2.py` | inputs the plan does not name | `two.out`, `attack2.out` |
| `blip.py`, `rb.py` | `BlipProjection` on 500 rows; needs the study modules of `feec0717` on the path | `blip.out` |
| `x54.py`, `ov.py`, `cost.py` | the recorded CPU time of X54's two reruns, and a timing check | `x54.out` |
