# Evidence for rev 11: the reach

All on cleverly-tmle `77e5cae9`, seeds in the scripts. `jobs.txt` lists every run. Paths point at `/tmp/ev`; copy the folder there.

- `cap.py`: the prototype of the reach (`rms` with the followers' residual, `max` with the larger of the two, `mass`). It reads iterated-mean fits. On a hazard fit it returns 0, so the rows of C6 and K3 are left out of the table. At a stochastic node it leaves the density ratio out.
- `cellscap.py` runs the cells of the study, `advcap.py` the laws built against a rule, `c1cap.py` declared draws of `cumulative-bound-rate`, `fccap.py` the few-cluster study's property stream. `readcap.py` prints [table.txt](table.txt).
- `cells.py`, `read.py` and `roc.py`: the test statistic $z$ and the lower cuts, both rejected. `fcw.py`, `readw.py`: the few-cluster study with a right and with a constant outcome model, beside the unclipped fit.
- `B1_floor_replay.py`: the implementation review's script, 1,000 draws a design.

Each entry of the table is the share shown, the coverage of the shown intervals, and the coverage of the unclipped fit on the same draws. `old5` is the 5% line, `R` the ratio alone, `capmax.329` the rule of rev 11, and `cap only` the reach (first root mean square) without the ratio.
