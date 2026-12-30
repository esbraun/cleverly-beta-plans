# X380 probes

Run from a lean cleverly-tmle checkout at `3447345d`, with `PYTHONPATH=.` and `mkdir -p /tmp/x380` (sweeps write there).

| file | what it does |
| --- | --- |
| `jumps.py` | the five draws of the scope |
| `proto.py` | **the proposed rule**, as a patch over the library (`install(cap)`) |
| `x380plugin.py` | runs the library's tests on that patch: `PYTHONPATH=<probes> pytest -p x380plugin ...` |
| `cand.py`, `trans.py` | every candidate, computed on one fit; `T<d>` is the new root with cap `d`, `T<d>f` the same with a floor on the working variances |
| `one.py`, `two.py`, `tol.py` | the candidates on the five draws, and the numerical floor |
| `sweep.py`, `sweep.sh`, `read.py`, `cond.py` | the six designs that chose the rule |
| `confirm.py`, `confirm.sh` | six fresh designs |
| `reg.py`, `reg2.py` | the draws of the two registered studies of the correction |
| `point.py`, `snmm.py`, `repl.py` | point fits, blips and SDR; structural nested means; replicate weights |
| `fcp.py`, `dfs.py`, `table.py` | the point-treatment floors study; the degrees of freedom of a lost combination; the tables of the plan |

Added after the test was read, so neither can support a rule: `posthoc.py` describes the intervals that the cap withholds, `fcp1.py` prints the point fits whose error changes.
