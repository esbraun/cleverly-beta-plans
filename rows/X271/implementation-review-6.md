merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

Static repeat review of X271 revision 3 from 2949063415f through ffe79122c1b. Reviewed d588987f675 for interactions with 29ac96dbf48 and excluded unrelated upstream work. No local tests, mutations, studies or docs-impact run. The GCP recheck and green CI remain separate gates.

## Verified, no finding

- The reported GCP inventory failure follows from src/cleverly/_support_rows.py:226,2799-2812. C10.multi_arm accepts P1 and P2 together, but its multi_arm derivative target prevents automatic addition of derived. The old expected set had one extra ID. The plan explicitly excludes this row from ratio licenses.
- tests/unit/test_point_contrast_support.py:496-546 keeps exact equality for every registered point row granting derived and a second exact equality for POINT_RATIOS. Removing C10 from EXCLUDED corrects the expected membership. The direct lookup still fails on deletion. Changing its family, clearing its target, restoring derived or adding a ratio binding would each fail a check. Both ratio refusals remain in the loop. No skip, exemption, tolerance or threshold change. The PR body records the edit.
- For a three-arm mixed native request with reference 0, _support.py:5539-5553 selects only the 1 versus 0 ATE. The completed interval gate at 4016-4034 still applies. RR and OR for those same arms at alpha .05 both return no study at _support_rows.py:504-506. tests/unit/test_ctmle_derivative_support.py:158-180 independently checks the public mixed and separate requests and compares the eligible difference with its standalone fit.
- No combined resolution changes in the merged source or reading guide. The row-specific fix changes one test only. No estimator arithmetic, learner selection, evidence claim, plot, assessment or documentation waiver changed.

## Findings

None. No further remediation requested.
