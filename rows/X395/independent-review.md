# X395 independent review of the build

Reviewed: cleverly-tmle `71983abf` against `3d3b8861`, 2026-12-31. Verdict: **the rule is built as planned.** 0 blockers, 1 major (tests only, the code is right), 0 minors. The major is fixed in `cbdf0d028b859275836fa38e6b78b019e15eb9dd` (branch `claude/project-thread-szgcdo`), read by another reader: the five faults are caught, 0 blockers, 1 major, 2 minors. The major is a sixth fault, `ratio()` giving the rule to continuous means in a fit with repeated splits (`estimators/base.py:1534`). The builder adds that test and one for the native odds ratio on top. The study's design has [its own review](design-review.md).

## Major: five planted faults passed the tests

I planted 15 faults, none of them from the builder's list ([script](evidence-review/build/mut.py), [results](evidence-review/build/mut.txt)). Six were caught, among them the wider t of the first plan. Nine passed:

| fault | reading |
| --- | --- |
| two-phase fit loses the rule, stratum of an IPTW fit loses the rule | gap: the short interval would come back without a sign. Test added |
| `ratio()` gives the rule to an odds ratio, or to a ratio of continuous means | gap: plan T7 names the odds ratio and T3 the continuous outcome. Test added |
| diagnostic bound of a withheld interval keeps the rule | gap. Test added |
| replicate weights not asked for | no gap: such a fit always has its own t reference, which already excludes it |
| fold-averaged report loses the rule (two places) | no gap: the library refuses a risk ratio there |
| a policy fit gets the rule from the native `rr` | no gap: the library refuses `rr` beside `interventions=` or `incremental=` |

After the added tests (one file, no library code) the five gaps are caught. The same tests also cover fold targeting and a direct effect at each level, which had none.

## What I checked

- **Rule.** I wrote the limits from plan section 2 and compared them on 3,162 fits of the study's laws and on 16 kinds of fit that take it ([first](evidence-review/build/routes.txt), [second](evidence-review/build/routes2.txt)): cross-fitted, in sample, fold targeting, weights, missing outcomes, DR-TMLE, known-probability IPTW, strata, three splits, two-phase, known treatment probabilities, three arms, and saved. All agree to rounding. The side that should not move equals today's bit for bit. `ratio()` gives the native interval on every two-arm route. My script asked for the wrong labels on the three-arm fit; the reading of the added tests compared both pairs there, and they match.
- **Exclusions.** Clusters, singleton ids (pooled, by fold and in strata), C-TMLE and IPTW with an estimated mechanism, and separated scores keep today's reading.
- **Outside the rule.** 263 readings on both versions, with the mark off: value, variance, limits, df, p-value, curve, status, scale and label are identical. 50 of them are widened with the mark on ([script](evidence-review/build/same.py)).
- **Checks.** mypy clean. The static tier in a lean checkout fails on the same 275 tests and 6 errors on the build and on the base, all for study files that are not on disk. 185 tests of the four nearest modules pass. The full suite, the docs build and the large study files are left to CI.
- **Shared tests.** Only assertions were added. No threshold, seed, floor or label moved.

## Open question of the builder

**Section 6 names an omitted-variable bound for `rr`, and the library refuses it.** The refusal is right and stays. That bound needs an estimate that is linear in the outcome regression, and the library points to the E-value instead. The plan's sentence was wrong, not the build. The test that checks the refusal is the right one.

## Departures

All accepted: the private field on `WaldTest` is for display only and is not in `to_dict()`. The group `tests/studies/*_interval.py` in the documentation map sends four interval studies to the inference page, which describes all of them. The four documentation waivers are true.

## For the registration

- [inference.md](https://github.com/esbraun/cleverly-tmle/blob/71983abf/docs/technical-reference/inference.md) and the validation grid say that the study has no verdict yet. Both change when it is read.
- The support text of a widened ratio says that the row measured the base interval. That stays true after the study.
