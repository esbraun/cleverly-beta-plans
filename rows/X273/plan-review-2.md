implement

X273 rev 2 at plans `83f3e1eee186489b82aeb64c1ac03c40537f71a7`, library `bdeda5662418857d758475b5b8d540aefb53ce54`. Static repeat review of the remediation table and changes since `2291db9520aed1c45950f87a50b9471ec6e66339`. No runs.

0 blockers, 0 majors, 0 minors, 0 nits.

| Claim checked | Verdict |
| --- | --- |
| 1. Mixed binary ATE | Resolved. _support_rows.py:2571–2620 and _support.py:662,2028–2035,2093–2102,3349–3368 confirm the family mismatch. The restricted P1 lookup restores the original key before bounds and nuisance checks at :5384–5402. Attaching native context after :3651–3667 isolates cache hits. Same-split comparisons, standalone ratios and altered conditions discriminate the intended boundary. |
| 2. Final interval qualification | Resolved. influence.py:1049–1064 and tmle.py:1392–1417 stamp provisional records. The common arm return at :5246–5262 follows score updates and precedes bands on the headline path (:5105–5110,5167–5180). Direct retarget (:8896–8908) remains uncorrected. The planned completion check covers skipped and partial counts at _arm_leverage.py:917–931. The sparse path retains its existing status and note (:780–815,932–947). The dense headline and draw controls distinguish premature approval from failure to finalize. |
| 2. Sweeps | Resolved. positivity.py:1712,1770–1792 and _derived.py:54–78 supply the actual requests and draw fluctuations. Passing those requests through tmle.py:5373–5421 avoids classifying rendered keys and preserves current bounds and stored conditions at :8945–8961. Fitted-bound, narrower-bound, sparse and ratio-only checks cover the changed paths. |
| 3. Evidence | Resolved. method-evidence/ctmle-derivative.md:145 reports calibration for 1 vs 0. Line 139 checks bias and SE ratio without a coverage claim. ctmle_derivative_properties.py:213–220 confirms the clustered cell. |
| Effects on accepted scope | No finding. No new learner inspection, statistical procedure, study or evidence claim. |

## Findings

None.
