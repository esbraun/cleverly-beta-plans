# X344 check of the independent plan review, repeat

Checked: the dose count with test 3 and the rule for a failed control in plan rev 4 (`1c273c7a`), against the library at `0c2e4d0b`. The report is
[independent-plan-review-repeat.md](independent-plan-review-repeat.md).

**Recommendation: write the three points below into the plan. The row is then ready to implement, with no further plan review.** There is no blocker and no major.

| finding | their rating | verdict | checked severity |
| --- | --- | --- | --- |
| 1. The count is wrong on the classifier-ratio route | major | confirmed | minor |
| 2. Test 3 does not name the density settings | minor | confirmed | minor |
| 3. Test 12 does not say how two readings of a control combine | minor | confirmed | minor |

**1.** The code has two routes for a dose (`_nuisance.py:3258` onward). With a classifier ratio the mechanism is one stacked classifier per policy over dose and covariates, and with a
density of declared atoms it is one classifier of the atoms on the covariates. The plan describes only the second. It is minor, because the row O5 already refuses a classifier ratio on another axis, so no
label is wrong today or with the change. The recorded count would be wrong, 3 in place of a design of 153 columns at 13 atoms.
**Change, section 3 item 3:** "The count of the mechanism holds for the density route, read from the route that the fit resolved. A classifier ratio reads infinite."
**Test 3:** a default-route fit with 13 atoms records infinity. Assert the recorded value, since the label is withheld either way.

**2.** Without `density_bins=13` the default route fits the stacked classifier and has no label before the mutation, so the control proves nothing. **Change, test 3:** name `density_bins=13` and the
settings of O5, and assert that the recorded maximum is 3.

**3.** A control is read on the survival and on the censoring curve. **Change, section 2a question 4:** "A control passes when both of its readings pass. One failed reading is a failed
control, gives the caps of the committed cells to both curves, and stops the row, also when an ordinary gate fails too." This is the strict reading, and the one the stop rule needs. Test 12 plants each one-sided
failure, and a failed control together with a failed ordinary gate. Name the criterion for K1 and K2 (the lower Wilson limit) in the same place.

## Remediation (plan rev 5)

All three changes are in the plan: finding 1 in section 3 item 3 and test 3, finding 2 in test 3, finding 3 in section 2a question 4 and test 12.
