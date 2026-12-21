amend then implement

X184 revision 1 at plans main bfa472c872e7, library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.
Blocker 1, major 1, minor 0, nit 0.

| Claim checked | Verdict |
| --- | --- |
| Scope and sources | No finding. EFA-014, B5 journey, adjacent, observe and continuation agree with the failure and controls. CDR-004, X157-F5 and X159-F4 are relevant analogues. I checked the cited ranges and used the recorded replay for the numerical baseline. |
| Theory | No finding. Incidence, difference and log-ratio scores, tau rescaling of lost time, negative sum for survival time and reversed survival limits are preserved. No change to identification, censoring, targeting or variance switch. No reduced regression on an estimated index under the linear-remainder audit. |
| Exact time | No finding. Both constructors check the float domain. Parsing the token recovers the same float even after removing a terminal decimal zero. Forward lookup, exact membership, the untargeted diagnostic and truth keys fit that design. No migration under CLAUDE.md. |
| Labels | Findings below. Stored-name checks catch the proposed comma collision but two paths evade them. |
| Acceptance | No finding on time identity. Ordered capture matches the builder loops including interleaved ratios. Both spacings and variance routes, singleton and full selections, initial arrays, frame, dict, save and load cover the same coordinates. Signed differences, sign reversal, distinct bootstrap draws, covariance basis rows and derived variance can detect wrong-column reads. Preserve the stride including restrictions and longitudinal regime permutation. |
| Studies | No finding. The cited grids, including bootstrap and refuter imports of law.TIMES and _longitudinal_calibration_laws.py:276, retain their keys. The calibration fit uses a singleton at survival_calibration_continuous.py:463. Only fitted and initial reads at 742 and 760 need the exact token. Truth, record pin and local delegate stay aligned. Under testing-strategy and method-benchmarking inputs, numerical fits and verdicts stay unchanged. No run, power calculation or red-cell decision applies. |
| Plots and assessment | No finding on times. Curve, restricted and band joins use corrected keys. Exact overlap selection has absent-neighbor and differing retention witnesses. Weight, summary and calibration labels are covered, calibration keeps its index. E-value uses the risk index. Other refits and diagnostics reuse records, arrays or shared names. No new result, family, target, engine, method, option, support key, sweep kind or matrix entry. |
| Docs and dependencies | No finding. Technical pages, API docstrings, dataset reference and docs-impact check cover the change. Library command git grep -n X184 -- docs tests returned no matches. Check docs_map if adding a module. No open question. |
| Nuisances | No finding. The change ships and inspects no learner. Existing Cox hazard libraries, main-terms and penalized logistic treatment candidates and longitudinal soft-label logistic continuation fits serve estimator slots only. No learner tracking, certification gate or change to user validation guidance. |

## Findings

1. **Blocker. A reverse ratio can receive a different pair's support and name.**
   With reference "a" and other regimes "b vs a" and "a vs b", the stored ratios
   have distinct keys. But the generated ratio of "a" over "b vs a" has the name of
   the stored ratio of "a vs b" over "a". At survival/result.py:1488–1514 the first
   successful text lookup wins. It copies that unrelated pair's support even with a
   custom output name. Reasons can differ by followers and visit caps
   (longitudinal_result.py:354–362,1060–1077). Looking up the returned default name
   also returns a different estimate. Even two labels "a" and "a vs a" make opposite
   orders spell alike, including reversed restricted differences at result.py:1946–1963.
   Resolve stored support by actual pair and reference orientation only. Guard generated
   reverse and derived names against a different coordinate, either in validation or at
   generation, retaining unambiguous punctuation. Test with different pair-specific reasons,
   both directions and a reversed restricted contrast.
2. **Major. Normalized reference duplicates disappear before the proposed guard.**
   longitudinal.py:571–592,805–812 stringifies mapping keys. With keys 1, "1" and
   "z", the default reference occurs twice. longitudinal_result.py:1040–1044 keeps
   only the first occurrence, so no duplicate reaches build. The initial slot dictionary
   at 481–488 instead takes the last occurrence from the record at longitudinal.py:2376.
   Reject duplicate normalized regime labels before reference ordering, preferably at
   construction. Pin this input and an ordinary non-first reference with unequal initial
   values. This is accepted runtime input even though the annotation asks for strings.

## Constructor and name check

From the pinned library checkout, run this standard input through
.venv/Scripts/python.exe -B -. The order expression mirrors longitudinal_result.py:1041–1043.
No study or suite ran.

    from cleverly.survival import ContinuousLongitudinalTMLE as M
    from cleverly.survival.result import contrast_name as c
    for d in ({"a":0,"b vs a":1,"a vs b":0},{1:0,"1":1,"z":0}):
     m=M([2],regimens=d)
     L=[r.label for r in m._regimens]
     print(L,[L.index(m.reference)]+[i for i,x in enumerate(L) if x!=m.reference])
    for a,b in [("a","b vs a"),("a vs b","a")]: print(c("rr_regimen",a,b,None,2.))

Observed output

    ['a', 'b vs a', 'a vs b'] [0, 1, 2]
    ['1', '1', 'z'] [0, 2]
    rr_regimen[a vs b vs a @ t=2]
    rr_regimen[a vs b vs a @ t=2]

## Remediation

| Finding | Decision | Sections changed | Reason for rejection |
| --- | --- | --- | --- |
| 1 (blocker) | Adopted | §3 items 3–5, §4 and §7 separate reference support from naming and distinguish colliding derived coordinates. | — |
| 2 (major) | Adopted | §3 item 2, §4 and §7 require unique string labels before ordering and test initial slots under permutation. | — |
