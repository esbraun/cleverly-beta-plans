# Runs of plan rev 3

Library at `83bee4ba`. Put this folder, [../rev2](../rev2/) and [../groups](../groups/) on `PYTHONPATH`.

| script | output | what |
| --- | --- | --- |
| `simple.py` | | the two counts, 20 lines |
| `sim3.py 300 2101 <0-3>` | `out-simple1-*.txt`, `table-one-visit.txt` (`simpletab.py`) | 63 laws of one visit, 7 of them from the second review (R6490 to R8644). The raw output uses 4 standard deviations for continuous outcomes, the table 2 |
| `visits4.py 250 3101 <0-3>` | `out-simple2-*.txt`, `table-several-visits.txt` (`simpletab2.py`) | 43 laws of several visits. The raw output uses the line of 12 and 1 |
| `visits4.py 1500 3102 Y7,Z10,R9217,V2` | `out-simple2-more.txt` | four laws near the bottom, more draws |
| `paired2.py 80 4102 20`, `paired2.py 40 4101 30` | `out-simple3-20.txt` | few clusters |
| `x357b.py` | in the plan | X357's two laws |
| `today.py`, `today2.py` | | why today's label is `experimental` on some of these laws |

The tables also show the line of 20 followers that the scope named. It marks more sound fits (43% in place of 16% for fair overlap with 500 rows). It also marks four of the review's failing means in every sample, where the line of 12 marks the 12% to 29% that miss most.
In `sim3.py` the curve of each mean behind a difference is rebuilt from the first predictions. The study reads the fitted one.
