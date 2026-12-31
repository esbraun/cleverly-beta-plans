# Runs of plan rev 3

Library at `83bee4ba`. Copy the scripts of [../groups](../groups/) and then those of this folder into one directory and run them there. `reach.py` here is a stub in place of the dropped finer count. `paired2.py` also needs a checkout of the library, whose path it holds.

| script | output | what |
| --- | --- | --- |
| `simple.py` | | the two counts and the bias of limits |
| `sim3.py 300 2101 <0-3>` | `out-plain1-*.txt` | 63 laws of one visit, 7 of them from the second review (R6490 to R8644). Each mean is read with its own final curve |
| `visits4.py 250 3101 <0-3>` | `out-plain2-*.txt` | 43 laws of several visits. R9217 is the second review's law |
| `visits4.py 1500 3102 Y7,Z10,R9217,V2` | `out-plain2-more.txt` | four laws again, more draws |
| `paired2.py 80 4101 30`, `paired2.py 80 4102 20` | `out-plain3-*.txt` | few clusters |
| `x357b.py` | `out-x357.txt` | X357's two laws |
| `mix.py 3000 1` | `out-mix.txt` | X338's law with few followers under a bound |
| `today.py`, `today2.py` | | why today's label is `experimental` on some of these laws |

In the tables `fire`, `silent` and `cov_silent` read `poor_overlap` alone, as the study does. `followers` and `shift` are its two counts, `limit` the bias of the limits, and `fire20` the line of 20 followers that the scope named. `miss` is the share of all draws that show an interval, miss and carry no `poor_overlap`.
