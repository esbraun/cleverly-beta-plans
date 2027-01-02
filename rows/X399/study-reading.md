# X399: reading of the study

2027-01-02. Run on Google from 77aa2aa2; results on cleverly-tmle `codex/x399-results` at 8d18afa0. I recomputed every count from the rows, and the hashes match.

**Every check is clear.**

| cell | PAR all | PAR restored | PAF all | PAF restored |
| --- | ---: | ---: | ---: | ---: |
| ordinary, 4,000 | 3,826 | none | 3,844 | none |
| `few`, 12,000 | 11,746 | 2,494 of 2,512 | 11,675 | 2,489 of 2,512 |
| `ref_p2`, 12,000 | 11,980 | 2,289 of 2,293 | 11,987 | 2,285 of 2,285 |
| `extrap`, 12,000 | 11,869 | 4,443 of 4,493 | 11,864 | 4,446 of 4,493 |
| `multi_logit`, 4,000 | 3,675 | 455 of 500 (line .90) | 3,811 | 452 of 489 |
| `multi_tree`, 4,000, no gate | 3,593 | 350 of 373 | 3,750 | 342 of 360 |

The controls fail: `slope` PAR 3,614, `rev3` PAF 3,569, `extrap_slope` PAF 2,482 of 4,000.

What the overall counts hide:

- **Groups with both outcomes** are not protected: with three groups the PAR covers .856 of those fits with logistic regression and .817 with trees; in `extrap` 8 of 89 (PAR) and 0 of 89 (PAF). These intervals were shown before, and the change does not narrow them.
- **Groups where every responder had the outcome**, in `extrap`: 0 of 47. Too few responders to say more than "rare".
- **A nearly empty natural risk.** In 26 of 4,000 tree fits every fitted risk is almost 0, and the PAF reads about -7e7 with limits near 1e15. The point is as useless as the interval, and both were shown before.
