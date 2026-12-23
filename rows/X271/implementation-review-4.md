merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

Static repeat review of library 92ddf74ca52..5125640e155 against X271 revision 3, limited to the shared witness after CI run 51213476985 job 158190244330. No local tests, mutations, studies or docs-impact run. CI verification remains separate.

## Verified, no finding

- tests/unit/test_option_outcome_by_arm_witness.py:365–402 keeps all twelve combinations of three settings and four operations. The same two means from 2,000 observations with seed 712 must be interior and ordered. Every result still checks arithmetic, finite positive standard error, unchanged parent support and a single binary qualification.
- For the pooled means, estimators/base.py:1361–1440 reconstructs the unreported native ratio and requires matching log intervals. _support_rows.py:391 identifies canonical-tmle for T01.binary. Both RR and OR retain the supported row assertion and now require exactly that evidence and unchanged limits.
- For subtraction and division, inference/results.py:901–903 and estimators/base.py:1220–1231 apply the custom function rule in _support.py:425–461. A quotient can equal RR while lacking its registered operation. The previous pooled expectation conflated them. Each callback now requires experimental status, no row, empty evidence and both explanations. The pooled case retains T01.binary as input provenance and rejects a false missing derived permission.
- T53 in-sample permits the two means and stacked restricts Wald support to ATE (_support_rows.py:4800–4814). Neither permits derived estimates. _support.py:326–336,396–422,450–461 preserves this restriction through the callback check and keeps the binary condition once. All four operations in each setting still require experimental status, empty evidence, one derived refusal and the ATE restriction exactly when stacked. The direct, retargeting and registry checks remain intact.
- The shared edit is disclosed in pr-body.md. No production change, threshold adjustment, skip or exemption. A callback inheriting the pooled row or a native ratio losing it would fail the revised test.

## Findings

None. No further remediation requested.
