# X400: independent review of the finished change

**Verdict: 0 blockers, 0 majors, 0 minors. The hold is lifted.** Reviewed at cleverly-tmle b7018c7a, with main (e49b9c95) merged in as d9ee7904. The merge had no conflicts and needed no edit. The change moves no number and needs no study.

## What was checked, apart from the builder's own runs

1. **The rule, against a separately written list of names.** Random declarations used labels built to clash, such as `a vs b`, `a][S=1` and `b vs a, c`. The refusal agreed with the separate list every time.

   | part | declarations | clashes |
   | --- | --- | --- |
   | arms, regimens (TMLE and AdaptiveIPTW), odds and dose policies, with and without strata, through the preview | 6,717 | 550 |
   | structural blips and blip projections, through the preview | 8,293 | 1,038 |
   | exact-time risks, contrasts and restricted means, the check called directly | 20,000 | 74 |

   Every accepted declaration that was also fitted reported exactly the listed names (612 fits). DRTMLE, which the build did not test, refuses `a][S=1` in the preview and the fit, and keeps `a][S=9`.
2. **Ordinary fits.** In 54 existing test modules, each point fit's checked names were compared with the names it reported (about 2,900 fits of TMLE, AdaptiveIPTW, DRTMLE, CTMLE and the Riesz fit, on every axis). No reported name was missing from the check. In six fits the check also covered ratios or other targets that the fit then left out as undefined.
3. **Labels and arm reads.** In the same runs, 10,336 estimand kinds and 1,406 arm reads were computed with main's code and the new code. They differ only in the change's own tests, whose labels contain ` vs `, and there the new answer is the right one.
4. **Bit for bit.** `evidence/build/compare.py`, run on current main and on the merged branch: all 38 fits and 37 replays have equal digests. The only differing lines are the two policy clashes, now refused in the preview as well.
5. **Do the tests fail when the rule is wrong?** Eight planted faults not in the build report. Seven were caught: fold numbering one short, the first stratum skipped, the cap suffix ignored, the natural-course direction ignored, arms read against the first arm, leverage counted against the first regimen, and the restricted-loss difference unchecked. The eighth, one static mediation block left out, changes nothing, because those three names cannot coincide for two different levels.
6. **Departures.** Both early calls in `tmle.py` are needed, since the fast bootstrap and in-sample tuning skip the ordinary early check. Both edited tests keep their assertions: one now declares the reference it reads, the other gives its strata a column name.
7. **Documentation.** The examples in the ten pages match the behaviour seen above.

8. **Tests on the merged branch.** Static tier: 12,175 passed, 2 failed, both on a study file that a lean checkout lacks. The 54 modules: 2,710 passed, 15 failed, all on another such file. Sixteen nearby modules: 820 passed, 2 failed, again on absent study files. Ruff is clean.

The scripts are in [build-review-probes/](build-review-probes/).

## Not checked here

The rendered documentation pages and the study-data tests are left to CI.
