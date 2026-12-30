# X380 probes

## First rule, rejected

Run from a lean cleverly-tmle checkout at `3447345d`, with `PYTHONPATH=.` and `mkdir -p /tmp/x380` (sweeps write there).

| file | what it does |
| --- | --- |
| `jumps.py` | the five draws of the scope |
| `proto.py` | the first rule, as a patch over the library (`install(cap)`) |
| `x380plugin.py` | runs the library's tests on that patch: `PYTHONPATH=<probes> pytest -p x380plugin ...` |
| `cand.py`, `trans.py` | every candidate, computed on one fit; `T<d>` is the new root with cap `d`, `T<d>f` the same with a floor on the working variances |
| `one.py`, `two.py`, `tol.py` | the candidates on the five draws, and the numerical floor |
| `sweep.py`, `sweep.sh`, `read.py`, `cond.py` | the six designs that chose the rule |
| `confirm.py`, `confirm.sh` | six fresh designs |
| `reg.py`, `reg2.py` | the draws of the two registered studies of the correction |
| `point.py`, `snmm.py`, `repl.py` | point fits, blips and SDR; structural nested means; replicate weights |
| `fcp.py`, `dfs.py`, `table.py` | the point-treatment floors study; the degrees of freedom of a lost combination; the tables of the plan |

Added after the test was read, so neither can support a rule: `posthoc.py` describes the intervals that the cap withholds, `fcp1.py` prints the point fits whose error changes.

## Second rule, rejected

| file | what it does |
| --- | --- |
| `proto2.py`, `x380plugin2.py` | **the second rule**, and the plugin that runs the library's tests on it |
| `emul.py` | the first look at it, from the shares that the first sweeps stored. Draws already read |
| `sw2.py`, `tab2.py` | one pass per draw with main, no correction and the second rule, and its tables |
| `confirm2.sh` | its declared test ([confirmation-2.md](../confirmation-2.md)) |
| `why2.py` | what the failures of that test share, after the reading |
| `repl2.py` | the second rule on a replicate-weight design against the linearized clustered error |
| `shown.py`, `label.py` | whether the oversized errors come with an interval, and what the user reads beside one |

## Third rule

Use the parent of the two repositories as the working directory, with
`tmle/src` and `tmle` first on `PYTHONPATH`, bytecode disabled and one numerical
thread. Each script runs serially. These are planning tools for `3447345d`.
The earlier cap prototypes above are historical.

| File | Use |
| --- | --- |
| `label.py`, `rank.py`, `supported.py` | [reproduction and labels](../rank.md) before selection |
| `pilot.py`, `choose.py`, `oracle.py` | earlier draws, conditional oracle and selection in [feasibility](../feasibility.md) |
| `guard.py`, `x380plugin3.py` | frozen prototype and in-memory test patch |
| `attack.py`, `bounds3.py`, `exact.py`, `ordinary3.py` | numerical attacks and public-fit activation check |
| `confirm3.py` | [frozen test](../confirmation-3.md), completed and read once. Use [the report](../results-3.md). No additional runs. |
| `registry3.py` | screen of declarations, history and committed summary rows |
| `thin3.py 0`, `thin3.py 1`, `thin3.py 0 tail` | streamed tables, targeted refits and all individual flags |
| `few3.py point`, `few3.py panel`, `cost3.py` | paired study probes and X54 planning budget in [studies](../studies.md) |
