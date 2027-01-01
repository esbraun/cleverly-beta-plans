# X395 reading of static-arm-rr-interval

The study passes: all 8 cells, run once on `71983abf`, .84 CPU-hours. I read the 32,000 rows with [my own scoring](evidence-review/study/read_study.py) of the gates of plan section 5, without the study's scorer. Every count agrees ([output](evidence-review/study/read_study.txt)).

| law | coverage, all 4,000 | lower exact 99% limit | today's interval | log length | misses above, below | no interval |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| primary | .9635 | .9552 | .9150 | +16.6% | 101, 13 | 32 |
| median of three splits | .9598 | .9511 | .9030 | +16.7% | 119, 14 | 28 |
| fixed, 50 treated | .9642 | .9560 | .8442 | +20.0% | 0, 5 | 138 |
| ordinary | .9662 | .9582 | .9662 | 0 | 108, 1 | 26 |

- **Controls.** The rule rescues 218, 200 and 464 draws (150 needed) and loses none. Forced on the ordinary law it moves every interval shown (3,976), and the test of 1 falls from 23.2% to .05%, which is why the screen is there.
- **Among `supported` intervals** the coverage goes from .924, .913 and .876 to .972, .968 and .999.
- **Side by side.** In no draw did a limit move inwards, and in no draw did both limits move.
- **Limits of the claim.** At 50 treated rows the shown interval covers .999: of its 143 misses 138 had no interval and five lay below the truth. The two miss directions stay uneven. Both are on the page. The learners contain the truth in each law.
- **Not kept.** The rows hold no standard error and no acceleration.

Registered in the library on `claude/project-thread-szgcdo`: rows, verdicts, run record with the hash of the rows, a test that recomputes the verdicts, and the results in the inference page.

The builder's two test additions (`1ef352e7`) are read: 0 findings. Both faults of the reading, planted again, are caught.
