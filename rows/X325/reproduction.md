## X325 reproduction, 2026-12-23

Run `python rows/X325/reproduce.py` with the library dependencies and
`cleverly-tmle/src` at b8da26d12e79ef2aeb272c4f4359bf7341aab83f on PYTHONPATH.
Python 3.13.7, 30 clusters of eight rows, three folds, equal weights.
Compare each one-sided 0.975 limit at zero strength to the corresponding
endpoint of the two-sided 0.95 ATE interval.

| Sampling | Interval | Limits |
| --- | --- | --- |
| Clusters | (0.06973602, 0.21359731) | (0.07004631, 0.21328702) |
| Rows | (0.02105643, 0.27532440) | (0.02079074, 0.27559009) |

Known-score ATT with four treated in every cluster and declared treatment
mass two or six fitted. With three or five treated and declared mass four
in every cluster it refused, citing the treated counts and recommending
stacking or dropping ATT. Both decisions are reversed relative to the
denominator. These deterministic checks measure neither coverage nor bias.
