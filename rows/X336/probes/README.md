# X336 probes

Run on 2026-12-25 at cleverly-tmle `36e56a91`. The scripts read each other from `/tmp/x336`, so copy them there. "Prototype" is that commit with [prototype.patch](prototype.patch), run by putting its `src` first on `PYTHONPATH`. The patch is a probe and not the implementation: it has no tests, and it has the traps that section 3 of the plan lists.

| script | what it answers |
| --- | --- |
| `law.py` | the law of the scope's evidence, and the shared fits |
| `r1.py`, `sim.py` | findings 1, 2 and 8: one sample, then coverage over 200 samples |
| `rd.py` | finding 3, and the corrected risk difference |
| `thin.py`, `thin2.py`, `patchc.py` | finding 4: today, the cap alone, and the correction, by design type and units |
| `r2.py`, `r3.py`, `r4.py`, `r6.py` | findings 5, 6 and 7: every other route |
| `r5.py` | the traps: contrasts, curve points and the heterogeneity test beside the coefficients |
| `pilot.py` | the study's cells. `pilot-results.txt` holds its tables |
| `score.py` | the risk difference with a declared propensity |
| `cov3.py`, `cov3.txt` | the matched correction of rev 2: its exact expectation and coverage on 11 layouts. "unit" keeps the per-unit maps, "flat" does not |
| `identity.py` | JK1 against the clustered fit |
| `exact.py`, `cover.py`, `cover2.py`, `t1.py`, `width.py`, `paired.py`, `rank.py`, `score2.py`, `silent.py` | the review's checks of rev 1, run against the first prototype |

`prototype.patch` is the rev 2 prototype. It covers the variance and the degrees of freedom on the point and longitudinal routes, and not the score, the joint test or the refit rule.

The `rev2-*.py` scripts are the second review's: the form from explicit matrices, the joint test, certainty units, the score's cells, a hidden constant cell and two units in a pair. Drop the prefix to run them.

`bound_check.py` compares the bound B of rev 4 with brute force. The `rev3-*.py` scripts are the third review's.
