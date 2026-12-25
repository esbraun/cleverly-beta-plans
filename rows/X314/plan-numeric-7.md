Amend then implement after independent clearance. 0 blockers, 0 majors, 1 minor, 0 nits.

# X314 internal numerical and transaction review, rev 7

Plans `acc89a01c181` against `1f0f44796a59`, library objects at `613d6582743`. Static repeat of [numerical review 6](plan-numeric-6.md) and the transaction finding of [plan review 6](plan-review-6.md), including their responses. No tests, replay, launch or empirical assessment. The hold stays.

| Claim | Verdict |
| --- | --- |
| Full design and coefficient convention | Verified. The binary and separate widths and blocked scaling match `fluctuation/reduced.py:255–290`, `fluctuation/mechanism.py:900–927` and `estimators/targeting.py:1480–1569`. Independent selected columns and the exact span test on every positive row force the true rank. The selected diagonal submatrix makes B surjective. The proposed right inverse solves the constraint in the orthogonal complement of the kernel. Thus copies split equally and (1,2) receives (1,2)/5 times the increment. Re-forming outputs after rounding and reusing the coefficient on carries is necessary. |
| Major 1, separation | Resolved. Positive W and certified nonsingular G give an exact weighted projection. Its residual multiplied by W annihilates C and hence H. A weak separator strict on even one positive row contradicts the strict signs. Both separator fixtures retain the direction or fail certification. The pure group indicator projects its residual exactly, giving zero adjusted margin even when its scalar score passes. |
| Major 2, convergence | Resolved. The weighted projection preserves every fitted directional score, so its maximum norm controls each relative score. For the tiny constant the projected residual is the prevalence error, unchanged by units. The two nearly identical group columns still span both group indicators. At identity the two projected errors are opposite and have magnitude one tenth. The checks cover the all-close shortcut, warm, hybrid and recovery paths before acceptance and distinguish internal misses from a caller veto (`fluctuation/iterative.py:1443–1512`, `fluctuation/mechanism.py:731–867`). |
| Certification and fallback | Verified for both projection inequalities. Multiplying the solution error by RG gives the preconditioned residual. The induced norm bound controls its inverse by the geometric series. Exact dyadic accumulation and rational solves settle equality, strict margins and ill-conditioned cases when enclosures cannot. See finding 1 for the separate absolute score. |
| Minor 3, guard | Resolved. `fluctuation/_score.py:181–184` clips the objective input. The two offset guards at `fluctuation/mechanism.py:432–435,468–472` are distinct. |
| Transaction minor | Resolved. The check precedes prime consumption, either intermediate order and closing carry or column split (`estimators/targeting.py:2184–2198,2251–2276,2323–2351,3475–3509`). Plan §§3–4 and the repair preserve the original decision and reason, distinguish outcome and treatment messages, and require rollback even for a small restated score. Ordinary stall and final checks remain separate (`estimators/targeting.py:2396–2488,2543–2555`). |

## 1. Minor. Pin certification of the original absolute score

[Targeting repair](targeting-repair.md) lines 49, 57, 72–78 require exact inputs and proved inequalities, but the explicit enclosure recipe names only G and b. Make clear that the initial F comparison also uses outward bounds and exact fallback, including the divisor and tolerance product. Preserve any existing floating solver checks separately. The row ordering reference at `fluctuation/_score.py:135–153` forms a rounded residual.

A deterministic check uses two unit weights, constant $H=2^{30}$, $A=(0,1)$, $s=(1/2,1/2-2^{-54})$ and $\tau=10^{-10}$. The second subtraction rounds halfway to $1/2$ under ties to even, giving floating F zero. Exact F is $2^{-24}>2\tau$, while $u=2^{-55}$ on both rows and both signed margins are positive. Thus even a correct projection certificate cannot enforce the absolute check on its own. Pin refusal of this proposed endpoint at the inner check.

## Response

| Minor | Adoption |
| --- | --- |
| 1 | Certification arithmetic explicitly includes the absolute score, divisor and threshold. Keep independent floating checks and pin the two-row rounding control. |
