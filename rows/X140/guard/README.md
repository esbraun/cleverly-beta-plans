# Memory guard check

`run.sh` repeats the 25 whole-fit cells behind `SELECTION` in `_memory_guard.py` on the X140 code;
`out/` holds its output and `compare.py` divides each prediction by its peak. Every peak is
covered: each traced peak by the draw before the margin (1.06 times and up), each resident-set
peak by the margined prediction (1.21 times and up). So the constants stay. The highest ratio
rose from 1.90 to 2.05 because the peaks fell, so `SELECTION_FACTOR` is now 2.1.
