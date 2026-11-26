# X121 part (e) plan review 2 (`plan-e.md` rev 2)

Checked rev 2's section "Rev 2: answers to review 1" against review 1, and the rest of the plan
where the answers change it. Repo read at `e671bb7c` (`git show HEAD:` for the notebook, since
another session is editing it). Nothing in cleverly-tmle was edited or run.

Extra reads this round: the notebook's `title`, `trend-reading`, `interpret`, `protocol`,
`assessment-reading`, `method-evidence` and `saturated` cells; every `namespace[...]` key the
callback reads; `changed_fields` users in `tests/unit/tutorial_semantics/`; the user guide's
over-time call (`longitudinal.md:1185-1225`); `example-notebooks.md:347-358` (method-evidence
parts); `_support_rows.py:340-365`; the anchor in `validation-methods.md:882`.

## Review 1 findings

| id | status | note |
| --- | --- | --- |
| B1 | no finding | The sentence now names the same yes-or-no fit's arm differences and says the logit coefficient has none. The anchor `#omitted-variable-bounds-robustness-value-benchmark-and-contours` resolves (`validation-methods.md:882`). See n2 for whether J fits that ATE |
| M1 | resolved to minor (n1) | The ledger exists and is arithmetically right (net -5). The B row is too low for the readings rev 2 itself drafts, and one of its cuts breaks a rule. See n1 and n3 |
| M2 | no finding | |
| M3 | no finding | The reading and the `h_msm1` assertion are as asked. 1032.8 rounds to 1,033 |
| M4 | resolved, with nit n4 | Outcome, the third intercurrent entry and the rationale wording change; fields printed, named and asserted with `changed_fields` (exists, used by three other callbacks) |
| M5 | partly resolved (minor, n2) | Main path: C prints `rv` only, so the unbacked `rva` is gone. That was the major part. The F half is declined without a reason; see n2 |
| M6 | no finding | Fit-level witness at 0.1 plus `covers` on the page's fit, as asked. At n = 3,000 the interaction's half-width is about 0.02, so excluding 0 is easy; covering 0.1 on one seed must be confirmed when implemented |
| m1 | no finding | Threshold 1e-6 is fine: the two solutions differ by about 1e-4 on the log-odds scale |
| m2 | resolved, with nit n5 | |
| m3 | no finding | The guide passes `random_state=0` as a keyword and explicit learners (fit 0.5 s). The fallback wording is acceptable; record which form was used |
| m4 | no finding | |
| m5 | no finding | The configuration matches `band-t-reference.md` |
| m6 | no finding | Add `generated_r400.py` and its log to section 3's file list and to `_assert_unprinted_sources` |
| m7 | no finding | |
| m8 | no finding | |
| N1 | no finding | |
| N2 | no finding | |

## New or residual findings

| id | severity | finding | evidence | fix |
| --- | --- | --- | --- | --- |
| n1 | minor | The ledger's B row (+120) is lower than the readings rev 2 drafts. The concentration reading as written under M3 is about 48 words, the AUC reading under m8 about 35, the calibration reading under M2 about 28, and the R2 reading about 20. That is about 130 before the heading change, the sentence that names which model each check comes from, and the sentence on the two figures. A realistic B is +150 to +170, which puts the page at about 1,997 to 2,017 words, over the 1,990 target and possibly over the gate. n3 adds about 15 more. The plan measures before re-execution, which catches this, but it names no reserve cuts | rev 2 M2, M3, m8 texts; ledger | List reserve cuts that keep every claim, in order of use: about 25 words from `title` (181 words now; the "line does not fit" paragraph repeats `interpret`), and about 20 from `interpret` (165; the assumptions sentence can shed "beyond what the data can check" style qualifiers only if the condition stays). Use them if the measured count exceeds 1,990 |
| n2 | minor | Two gaps in F. (a) The arm means and contrasts print `supported` because of row `T36.three_arm` (the plug-in omitted-variable standard-error study, `_support_rows.py:355-363`). F still names only the yes-or-no `tmle3` study for them, so a reader sees `supported` on continuous contrasts with no study on the page that explains it. The method-evidence rule asks for "one row for each fit ... a link to the registered study page" (`example-notebooks.md:356`). (b) Rev 2's B1 answer names `ATE(reference="low")` on `binary_study` but does not say whether J fits it. If J fits it and prints a label, F needs its study too, and the lesson needs the reading of its `rv` | `example-notebooks.md:349-358`; rev 2 B1 and M5 rows | (a) Until the coordinator answers the `T36.three_arm` question, add the plug-in study page as the study behind the arm fits' printed label, with one clause that it checks the bound's standard error and not the interval of the effect (its stated limit). (b) Decide: either J states the bound in prose only and fits no ATE (simplest, no budget), or it fits it, prints `rv`, and F names its study |
| n3 | minor | The `trend-reading` cut moves the 4,000-draw coverage result to `method-evidence`. The rule for page simulations says the method-evidence sentence only says a page simulation checks a reading, and "Quote its result in the reading that uses it" (`example-notebooks.md:357`). The result is what lets the reader use an `experimental` interval, so it belongs in `trend-reading`. I suggested this move in review 1 (M1); that suggestion was wrong | `trend-reading` at `e671bb7c`: "A separate simulation for this page, on 4,000 data sets, found that the interval covered the true slope 94% of the time" | Keep one short clause in `trend-reading` ("a simulation for this page found the interval covered the true slope about 95% of the time", about 17 words) and move only the bands sentence and the note [2] detail. Charge the difference to the reserve cuts in n1 |
| n4 | nit | M4 keeps the hypothetical strategy for death "and says why in the field" but gives no reason, and the protocol rule asks each field to be checkable against the generator. The simulation records no deaths, so either strategy is a statement of intent | rev 2 M4; `example-notebooks.md:191-193` | Write the reason into the plan, for example that it keeps the estimand the same as the main analysis's, and say that the simulation has no deaths |
| n5 | nit | m2's list of names the callback reads has 8 entries; the callback reads 35 (`arm_result`, `arm_contrasts`, `assessment`, `support`, `trend_result`, `contacts_design`, and others). The prefixes avoid all of them, so nothing breaks, but the stated rule is narrower than the real one | `grep -o 'namespace\["[a-z_]*"\]' tests/unit/tutorial_semantics/msm_projections.py` | State the rule as "no new cell rebinds any key the callback reads from `namespace`", with C's `arm_contrasts` the one deliberate move (same object, now bound earlier) |

## Summary

Every blocker and major finding of review 1 is resolved, apart from the F half of M5, which is now
minor. Rev 2 adds no scientific error. The remaining items are budget bookkeeping (n1, n3), the
study attribution in F (n2), and two nits. All can be settled during implementation, because the
plan measures the word count before re-execution.

Verdict: implement
