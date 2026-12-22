Merge after fixes. No integration fixes required.

0 blockers, 0 majors, 0 minors, 0 nits.

Repeat review of X219 Rev 3 at 5d4e15c2d64 against 7ad3df43da6 and #1257 at 4940e26bc9f. Scope follows implementation-review.md and claims-review-2.md. This checks the resolutions and interaction with the new variance code, excluding unrelated changes on main.

## Verified, no finding

- Both resolved option pages differ from the first parent only by the recorded-before notices. The LDB ladder correction and distinction between primary arm coverage and ATE calibration survive. The notices match tests/canonical/recorded-before.md lines 137 and 139 for F5 and F18. The paired single-draw SE factors were 0.996 to 1.023 for per-arm outcome fitting and 0.918 to 1.021 for restricted treatment fitting. Neither rescaling projected a failed verdict. These statements describe sensitivity of historical results. They supply no new ratio or stacked arm coverage evidence.
- On the binary LDA witness, stacked ATE with both means matches T54.stacked. Only ATE gets Wald evidence. In sample, all three have evidence. Adding RR or OR makes the whole request unmatched, including ATE. Numerical estimates and finite intervals still appear with experimental labels. Reconstructing a difference or ratio from the means does not license derived inference. The T53 sibling retains the same name restriction outside its in-sample binary case.
- The variance calculation and alignment in estimators/tmle.py are upstream of the support decision. Attaching calibration records by name preserves support. inference/influence.py line 1059 passes the name into the Wald check. estimators/_arm_leverage.py line 787 also passes it when rebuilding sparse support, then enforces the experimental label and adds the sparse evidence reference. Withheld inference still takes precedence. The row changes relative to #1257 cannot change the leverage factor, point estimate or interval calculation.
- Both option witness modules, test_arm_leverage.py and test_propensity_calibration.py passed together on Windows Python 3.13 (229 passed, 54 warnings). This includes the full-set mutation and mixed-request display checks. The merge did not edit the option witnesses, relax a gate or add an exemption. No new nuisance checks, plot routes or interpreter-sensitive logic. Docs impact passed with the draft body. The index lists study links and the inference page describes the unchanged correction and status rules.
- The option artifacts and ledger are unchanged from #1257. Neither a study fix nor evidence invalidating a passing verdict arose. No rerun or additional provenance change is warranted. No study or full suite was run.

## Findings

None.
