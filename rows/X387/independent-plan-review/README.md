# Scripts of the independent plan review of X387

Library at `ce2f794c`, its locked environment. Set `PROBES` to `rows/X387/probes`, and run from this folder with
`python -W ignore`. Streams start with 3871 to 3874, none of them a study stream.

| script | what it shows | last output |
| --- | --- | --- |
| `own.py` | nine laws at one visit: today's hidden interval, the plan's rule, the limit by follower count | table of M1 |
| `oracle.py` | the plan's own exact check with four followers | .622, .984, .992 |
| `large.py` | the plan's width at 400, 2,000 and 10,000 people | .967, .966, .965 |
| `attack2.py` | two visits, a high mean with a level of zeros, its mirror | table of M2 |
| `events.py 250` | event curves of `thin-node-supplement`, fresh draws | table of section 4 |
| `pairlaw.py` | X385's counterexample read as one mean | section 1 |

`events.py` also needs the library's repository root on the path (`tests.studies`), and `pairlaw.py` the folder
`rows/X385/evidence/ratios-pairs-repair`. Both paths stand at the top of the scripts.
