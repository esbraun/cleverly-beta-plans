merge after fixes

Blocker 0, major 0, minor 1, nit 0.

Reviewed X184 revision 2 against e42b72ba6b...b66b949934d on audit/x184, including the test follow-up.

## Verified, no finding

- Construction and retrieval. Each accepted positive finite float round trips through the shared decimal token. Removing a terminal .0 preserves its numeric identity. The builders check names before insertion, including covariance targets and restricted comparisons. The inverse risk table uses the same forward construction. No rounded alias, migration, new schema or changed fit, fold, mask, score or variance rule.
- B5. The independent ordered capture compares all 16 objects, the 12 curve rows and their singleton selections, limits, support, export and reload for both gaps and both variance choices. Initial values, covariance order, signed gradients, contrast variance, ratios and mixed-time refusals have independent checks. The cross-fit sign reversal has nonzero intervals. I ran the four association cases, sign reversal, early support, walk and law C join tests on Windows. All eight passed. An in-memory mutation restoring six significant digits in survival.result._t failed all four association cases. The one-second pair tripped the duplicate guard and the ten-second control caught the wrong literal keys.
- Adjacent cutoffs, single-event survival, longitudinal curves, multiplier and synthetic bootstrap draws, and truth at two times have distinct witnesses. Restricted means select their own grid for assessment. The extra change to validation/_interpretation.py is needed because reading a rounded suffix or the wrong grid can miscount observed events. The risk and restricted scope tests put events between the two cutoffs.
- Arms and causes. Normalization precedes reference ordering. Unequal original slots test the inverse permutation. Every forward difference protects the corresponding ratio spelling even when a ratio is absent. The ratio uses only the actual reference pair for stored support. Other pairs use both inputs. Distinct follower reasons test this independently of the quotient. Ordered tuple labels distinguish colliding comparisons including odds, complements and reversed restricted differences. Custom ratio labels cannot mask another stored value.
- Studies and sibling search. Checked time formatters, approximate selection, key suffixes and named study grids. The fixed short decimals and days reproduce the old keys. Law C reads both fitted values at 1.295446 while its truth and output identifier retain 1.29545 through both delegates. No change to the numeric column, evidence schema, seeds, thresholds, artifacts or provenance. No study or full suite ran in this review.
- Plots and assessment. Curve points and support notes follow captured objects. Overlap takes the second retention column and rejects a nearby absent time. Calibration still takes an index. E-value selection rejects mixed times. The supplied sweep, plot matrix and assessment log reports 1,940 passed and one skipped. No new kind, capability refusal, allow-list, matrix exception or exemption. Input errors and existing capability messages agree with the tests.
- Shared edits. The docs map adds the new formatter to continuous survival without narrowing coverage. Functional and curve fixture options retain prior defaults and enable the collision and close-time controls. Half and full years are exactly 15,778,800 and 31,557,600 seconds, so integer spelling loses no fraction. The first quartile is a Python float whose full repr identifies the experimental estimate. The Windows child runs the same wrong-hazard fixture and halving assertion with a checked exit and the same 60-second bound. The alarm path restores its handler. All other test additions extend coverage. No lowered floor, weaker tolerance, removed assertion or bypass.
- Project rules. The changed paths use Python 3.11–3.13 features, exact comparisons for identity and copied values, and approximate comparisons for independently computed quantities. No new inference or compatibility contract. The nuisance grep found no new learner class or settings read for support, learner implementation, certification or gate. Edited learner guidance places selection and validation with users and links the tools.
- Docs impact passed with the draft body. The result docstrings and four edited pages describe their respective selections and labels. The plot and refutation guide waivers accurately describe their coverage. The datasets table gives quantities without key syntax. Its waiver has the one issue below.

## Findings

1. **Minor** at src/cleverly/datasets/exact_times.py:146–153 and rows/X184/pr-body.md (datasets waiver). At b66b949934d the truth helper still has its original Returns text. The waiver says the linked docstring was updated and plan §7 explicitly calls for that edit. Add a sentence explaining that each time in a truth key parses back to the exact target float, including restricted horizons. This also makes the waiver accurate.

## Remediation

| Finding | Disposition | Verification |
| --- | --- | --- |
| 1 | Fixed at 24f98342bdf. The truth helper documents exact time keys and using the curve parameter. | Only three docstring lines changed. All 21 dataset tests, prose review, docs impact and the strict docs rebuild passed. No statistical claim or study changed. |

## CI remediation and independent review

- Job 156478226108 in 50709912878 caught an unregistered Python block in the continuous-time survival technical reference. The 7697 local documentation tests had not included that registration check.
- Fixed in `audit/x184-runtime` @ 01411db47ea. The new PRELUDES entry executes the unchanged example on a fit with events at both times. Four targeted checks, Ruff lint and formatting passed.
- Coordinator record of the fresh focused review of 24f98342bdf...01411db47ea. Verdict merge after fixes, no findings or outstanding fixes. Removing the registration in memory reproduced the failure. The example selected three later estimates, the two times had distinct risks, and two runs produced identical curve frames. Three targeted checks and docs impact passed. The change increases shared coverage with no exemption, threshold or claim change.
- Automatic review denied the reviewer's combined scratch cleanup and report command. The reviewer returned the verdict directly. The scratch subdirectories are inside the row's local virtual environment.
