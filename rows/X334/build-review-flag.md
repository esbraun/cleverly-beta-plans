# X334: review of the flag build

Head `61b1a14a` of `codex/x334`, against plan rev 19, section 3, item 7 and T14. Merge of main read separately at `5207cf10`.

**Result:** 0 blockers, 1 major, 5 minors. All go back in one repair run. The major was reported from outside this review and confirmed here. The study declarations are not part of this reading.

## Findings

1. **The bootstrap of a contrast built from two means is not a diagnostic.** `result.contrast()` on two levels gives the same difference as the reported one, with the added part and the flag. Its bootstrap reads as valid, with a percentile interval that leaves the added part out. The reported difference marks it a diagnostic. `derived_bootstrap` reads only the summaries of its inputs, and the means hold no added part. By the code the same holds with one decision. Witness: the first 120 rows of the fixture of `test_ipsi_e2e.py`, `odds x2 vs natural course` ([script](evidence-review/flag-build/boot19.py)). The contrast is `experimental` in any case.
2. `to_dict()["influence_curve_std_err"]` holds the reported SE and not that of the curve, on a policy-weighted fit with an added part. The builder reported it as an open question. The field is to be the SE of the curve on every fit.
3. The note of the bootstrap speaks of a node with one value also for a difference of two policies.
4. Two mutations pass the three test files of the flag: no flag on a contrast of a flagged contrast, and none on a transform of one ([script](evidence-review/flag-build/mut19.py)). T14 tests that route on a repeated fit alone. The restricted-mean call passes `reported_inputs`, which are risks and never flagged, so it does nothing.

5. **Major: `AdaptiveIPTW` contrasts of two policies read `supported` without the check** ([X396](../X396/scope.md)). Its targets record neither bounds nor the two means, so the constructor returns before the label for a missing record. Plan section 3, item 6, asks for `experimental` there. This review missed it: it read the routes that hold a record.
   - **Repair in this row:** the label, for a difference of two regimes that share a row, on a yes/no outcome. The means and static pairs keep theirs. No number changes.
   - **Not in this row:** the added variance. The records can be formed, but the interval needs its own search. On 400 fits a law ([script](../X396/evidence/aiptw_rule.py)), the normal interval with the added part covers .980, .920 and .978, against .828, .918 and .902 without it. The estimator has no outcome model for the third set of cuts, and its curve is not that of the searches. X396 stays open for it.
   - **Other routes:** one case of each of the 215 support rows with a yes/no outcome that can hold two policies was fitted ([script](evidence-review/flag-build/record_scan.py), [rows](evidence-review/flag-build/record_scan.jsonl)). Four rows report `supported` differences without a record beside the medians of G44, which the flag covers: `AI.known_regimes.targeted`, `.one_step` and their `.repeated` forms. Eight rows could not be read: `T16.dose_logit`, `T20`, `T48`, `T49.intermediate`, `T50.intermediate`, two of `G65` and `G68`. By the code, `T20` and `T48` take the record that every policy fit of `TMLE` gets. The scan reads one fit a row, so it does not show every option.
   - **Studies:** none of the three declared studies fits `AdaptiveIPTW`, so no run waits or is repeated.

6. **Minor: a contrast built from a policy difference drops the added part without a reason** ([X352's check](../X352/independent-plan-review-repeat-check.md), section 5). With one decision the input holds an added part and no flag, so nothing passes on. The new estimate reads `experimental` already.
   - **Repair:** a reason on the new estimate, for `result.contrast()` and a transform, on one split and on the median, and the limit in both inference pages. No number or label changes.

## What was checked

- The code of each route in the table of item 7, and each reader of a support record that was left as it was. Ratios refuse a contrast as input, so they need no flag.
- Package fits at `hazard-time-varying-multinode`, seed 73103: the number of decisions follows the time of the outcome (1, 2, 3), and with two splits the factors 1.217 and 1.347 leave the median unflagged and 1.243 and 1.447 flag it. `covariance()` agrees with the reported SE on the flagged fit.
- Eight mutations of the reviewer's own. Four fail as they should: the largest factor in place of the median, the flag of either band, and a wrong factor. Of the four that pass, two are finding 4. One is the restricted-mean argument, and one copies a label only where the ordinary record is `experimental`, which the test does not reach.
- The merge of main: every conflict keeps both sides, and a withheld difference takes no part, reason or label of this row.
- The changed tests: the old samples stay as unflagged cases, and the flagged contrasts of G29 and G63 are named one by one. No threshold, seed or gate moved.
- 383 tests of 11 affected modules pass.

## Check of the repair

2026-12-30, cleverly-tmle `d36748ce` (merge of main at `ef521ad4`) and `d88a7dde` (repair). Builder's report: `build-report-repair-d1.md` at `c65d4df9` on `codex/x334-build-2`.

**Result:** all six findings are closed, and the merge is right. 0 blockers, 0 majors, 3 minors, all in the reason text. One is repaired here, and two stand as limits.

- **Merge.** The commit was compared with git's own merge of the two parents. Outside the conflict blocks only two edits differ: a class reference and the fold case of the bootstrap spread. In the conflict blocks both sides are kept: the ordinary support of each record, and main's truncation text for each level. The fold case is needed. Main reads the curve without the covariance between folds there, and the shared helper now does too.
- **Repair.** By reading, the change to `src` moves labels, reasons, the bootstrap note and one column of `to_dict()`, and no estimate, variance or limit.
- **Finding 5** also holds with strata: a pair is labelled in the strata where it shares a row.

Minors:

1. On one split, a transform of the difference of two means drops the part that the plain difference adds, and no reason says so. On several splits it does. **Stands.** Both inference pages say that a transformed contrast skips the check and can be too short.
2. On several splits, that contrast gives no reason either when the plain difference is flagged in at least half of the splits. **Stands**, under the same sentence.
3. A repeated point fit without a matching support row prints the new reason twice. **Repaired** in [the patch](evidence-review/repair-d1-review.patch) on `d88a7dde`, with a test that fails without it.

A first version of the patch repaired all three. Its [independent reading](repair-d1-patch-reading.md) gave 3 majors, all right: the inner contrast ignored the scale, it called the user's gradient again, and with an even number of splits it changed a label. The library already says `experimental` or states the limit in every case, so more code was not worth it. The second version keeps the one line that the reading found sound. No number and no label moves with it, and the static tier passes.

**The docs build is red at `d88a7dde`.** Two method pages, `mtp-pricing.md` and `point-modified-treatment-policies.md`, link the ledger of moved results by a relative path that leaves `docs/`. The second commit of the patch gives them the address that the other pages use.

**One test is red at `d88a7dde`.** `test_method_evidence.py::TestDeclaredRules::test_every_verdict_writer_is_read_by_a_property_module` finds `tests/studies/x334_gates.py`. That module of `b1acab7d` writes verdicts, and no property module imports it, so the check that every verdict rule is declared does not reach it. The test is right. The repair belongs to the final study declarations: the property modules of the three studies must read the gates and declare their rules. No exemption.

**Not checked here:** the three study declarations of `b1acab7d` and their design. They wait for the larger pilots and the open groups, and get their own review before any run.
