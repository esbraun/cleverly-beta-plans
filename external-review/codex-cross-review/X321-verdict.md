# X321: verification of the Codex findings

Reviewed at cleverly-tmle `c2a1d7be`. Probes ran against that checkout's code with the study's library versions (numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1). No study and no test suite was run.

| # | Codex | verdict | my severity | already in a Claude review, or known? |
| --- | --- | --- | --- | --- |
| 1 | blocker | partly confirmed: false for two rules (S7 and S5 upper ends), not for the SG rows | blocker for the merge, text only | the shortfall was known, the false sentence was not flagged |
| 2 | blocker | confirmed, but no number or printed text carries the license | minor | no; older than this change |
| 3 | blocker | partly confirmed: the summary has the gap, the declared run cannot reach it | minor | no |
| 4 | major | confirmed as arithmetic; the pilot shares make it remote | minor | known: an accepted design choice |
| 5 | major | partly confirmed: the omissions are real, the joint probability does not move | nit | mostly: the design review recomputed it with the dependence |
| 6 | major | partly confirmed: the width is not named, the docs do not promise it | nit | yes, implementation review 1, finding 6 |
| 7 | major | not a defect at this commit; one test helper needs work at registration | minor | known: progress.md lists the registration |
| 8 | minor | confirmed | minor | no; the plan has the same error |

**Study D (`ovb-limit-default-level`) is running at `3c19a0c6`. No finding needs a stop, a rerun, or a change to its code, seeds, gates or draws.** Findings 3 and 4 each add one check on the merged rows.

## 1. The sentence "covered at the nominal level"

**Evidence.** `_interpretation.py:2931` and `:3271` print "The one-sided 97.5% limits of this bound covered at the nominal level". I recomputed one-sided coverage at .975 from the committed `interval_calibration` rows, with 99% exact intervals.

| ends | one-sided coverage | 99% interval |
| --- | ---: | --- |
| S7 `optimal` upper, 4,000 stored draws | .9613 | .9527 to .9687 |
| the same, 8,000 pilot draws | .9650 | .9594 to .9701 |
| S5 `z0` upper, 3,791 stored draws (Codex missed this one) | .9639 | .9553 to .9712 |
| the same, 3,768 pilot draws (pooled with the stored ones: .9665, upper end .9716) | .9692 | .9612 to .9760 |
| the other 24 learned-rule ends | .9685 to .9795 | each reaches .975 |
| the 18 cited SG ends (normal limits) | .9710 to .9818 | each reaches .975, or lies above it (O2 `cde_z0` upper) |

- The sentence is false for `learned_rule+optimal_rule` and `intermediate+learned_rule`. The gate was two-sided (.9407 and .9449), so the license follows the study's declared rule; the words do not.
- The SG half does not hold as a contradiction. The stored one-sided coverage is near .975, and the sentence already says that the study read normal limits that can differ from the printed one. It should still say that the gate was two-sided.

**Independence.** The shortfall was known: `plan.md:30` "One-sided coverage was published with no verdict"; `design-review.md` should-fix 1 for .95; `learned-rule-ovb-limits.md`, "Exact endpoints", gives S7's .961. `GREEN_CELL_READING` in the study module promises the lowest coverage in the sentence once study D is registered. No review says that the present sentence is false.

**Fix.** In both builders, say that the two-sided interval about each end passed its calibration band, and give the lowest one-sided coverage of the rule's cells (about .961 for S7, .964 for S5). The docs lines that Codex cites (`validation-methods.md:2054-2057`) state the level and claim no nominal coverage, so they can stay. No rerun. Study D's `upper_level_coverage` has a floor of .955, so a pass there does not make the present sentence true.

## 2. A license beside refused limits

**Probe.** O1 `ate`, n = 2,000, cf .3 and .2, `level=0.975`, `nu2_estimator="plugin"`: `ci_lower` raises `CapabilityError`, while `limit_reading.licensed` is `True`, rung `L2`, and `limit_descriptive` is `False`. A pickle copy keeps it. `to_dict()` has no license key, neither summary prints the evidence sentence, `robustness_value()` returns none, and `rva_reading` is not licensed.

**Severity.** Minor. Only the raw attribute is wrong, and there is no limit to misread. The base commit `e4fbbc29` made the same unconditional call (`omitted_variable.py:3718`), so this change did not add it. No Claude review has it.

**Fix.** At `omitted_variable.py:3740-3743`, set both readings only when `_has_limits(elements)`. Add a refusal test at `level=0.975`. Study D reads the doubly robust limits, so it is not affected.

## 3. A missing low-level flag

**Probe.** I set `covered_850` to missing on every measured row and called the shipped `summarize_properties`. `level_control` reads 0 successes, passes, and `pf.differential` reports no disagreement. With 20,000 draws the upper end is .000265, as Codex says. Missing `covered`, `covered_975` or `covered_995` fails its gate, so only the low control passes for the wrong reason.

**Reach.** The declared run cannot produce it. `READS["measured"]` holds .85, and `read_parameter` stores a limit for each level or stops. A limit forced to `None` raises `CapabilityError`, and one forced to NaN raises `HarnessMismatch`. One real draw of each cell but S3 had no missing flag. `test_each_stored_limit_is_the_packages_at_its_level` also checks the stored levels against `READS`, on five of the cells. If `READS` itself lost .85, no gate would notice.

**Severity.** Minor. No Claude review has it.

**Fix.** Do not edit the running module: the merge must run at the shards' commit. After the merge, assert that `covered_850` and `covered_995` are 0 or 1 on every reported `__measured` row. Put the same check in `summarize_properties` later.

## 4. No gate on the coverage inside the row

**Probe.** Codex's numbers through the shipped summary: coverage .926 (.9211 to .9307), share .910 (lower end .9047), in-scope coverage .9187, `passed` true. The arithmetic holds.

**How likely.** The pilot shares are .960 to 1.0. If every draw outside the row covered, which is the worst case, S7 `optimal` upper would still read .933 inside at the measured strength, and S5 `z0` upper .940. The lowest worst case of any end is .927, from only 400 draws.

**Known.** `plan.md`, section 5: "The gates read all reported limits, and the coverage of the draws inside the row is published beside them." `plan-review.md:87` asked for that publication. This is an accepted choice, so minor.

**Fix.** Add no gate after the declaration. On registration, publish the 99% interval of the in-scope coverage and diagnose any cell whose lower end is below .92 before adding .95 to its rule. The rows hold `in_scope`, so no rerun is needed.

## 5. The joint pass probability

**Probe.** I ran the shipped `pass_probabilities` on the stored draws, then changed only what Codex names.

| calculation | joint probability |
| --- | ---: |
| shipped product | .9780 |
| union bound over every gate, which needs no independence | .9778 |
| S5 coverage and paired gates at the reported count | .9778 |
| S5 change and the union bound together | .9776 |

- The primary coverage gate passes with probability above .9999.
- The primary SE ratios are .963 to 1.025. After a 99% half width of about .03, the nearest is about 8 standard deviations inside the .80 to 1.20 gate.

The plan's target of .90 holds with a wide margin. `design-review.md:24` already gives .981 with the dependence between cells kept, and 1.000 for the primary phase. That makes it a nit: the test's text claims a little more than its code computes.

**Fix.** Optional: use the union bound, the S5 count, and the two primary gates. No effect on the run.

## 6. The width of an in-sample learned rule

**Probe.** The declared S10 fit on 700 rows. Its support reason states "6 columns" against "at least 2,000 rows"; `states_wide_design` is false, `width_fault` is `None`, and the causes hold `configuration` alone. The bound reads descriptive at .95 and .975. The mechanism is as Codex says. I did not run the seven-column example; it takes the same branch.

**What does not hold.** `inference.md:687-689` does not promise the width here: "The limits of an in-sample learned rule are descriptive at any width, because no registry row covers them." The docstring of `states_wide_design` also declares the exclusion.

**Known.** `implementation-review.md`, finding 6: "An in-sample learned rule past its studied width does not name it." It was closed by limiting the docs. The scope's criterion that every reader names the width is therefore met in the docs only, so nit.

**Fix.** None needed. Optionally read the learned-rule sentence as a third width kind. No study is affected.

## 7. Study D is not registered

**Evidence.** The study is absent from `registered()`, every `ovb_limit` rule names .975 only, and there is no evidence page. All of this is the planned state while the study runs (`progress.md`, "Next step"). It is unfinished work, not a fault.

**The real part.** `test_verdict_settings.py` reads `row.study_ids[0]` for every cell. I added a second study to the O1 row: `_differences` raises `KeyError: ovb-limit-coverage has no scenario 'O1_ate_lower'`. It fails loudly and cannot pass a wrong cell. The controls that plan section 4 asks for (a red, a missing and a misspelt cell in the second study) are not there; only the pending-rerun and duplicate-study tests are. `implementation-review.md`, finding 8, covered those two.

**Fix.** At registration, loop over `(study, cells)` in that helper and add the three controls. Minor, and due before .95 is licensed.

## 8. "Withholds the interval"

**Probe.** O2 `cde_z1`, one draw: status `sparse_arm_plugin`, label `experimental`, interval (.072, .209) returned, and both bound limits returned, unlicensed. E3 `rr[V=2]`, one draw: the same status, and `evalue()` returns the risk-ratio interval (.951, 1.122) with an unlicensed limit. The status record says `interval="shown"` (`_inference_status.py:1757`). The four cited texts are false. The conclusion, descriptive, is right.

**Known.** No review flags it. `plan.md:20` and `:186` make the same mistake ("the package refuses that estimate's interval").

**Fix.** Write "marks the interval experimental" in the three docs pages, in the module docstring of the study, and in the test docstring "which now withholds their intervals". Edit the study's docstring only after the merge of the shards.
