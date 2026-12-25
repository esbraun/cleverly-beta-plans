Amend then repeat review. 0 blockers, 2 majors, 1 minor, 0 nits.

# X314 internal numerical plan review, rev 6

Plans `1f0f44796a59` against `1ee119830c0b`, library `613d6582743`. Static review only. The scope is finding 1 of [independent review 2](independent-plan-review-2.md), its response and the changed solver and fixture requirements in [targeting repair](targeting-repair.md) and [plan](plan.md). The hold stays. No launch, replay, test or empirical clearance.

| Claim | Verdict |
| --- | --- |
| A free exact root gives nonnegative gain | Yes. Taking expectation under the returned Bernoulli law leaves KL and the centered log odds product. On a constrained return only the actual log odds give the identity. The per-stratum gain check prevents compensation by other blocks or outcomes. |
| Endpoint and failure checks belong at the caller | Yes. See `estimators/targeting.py:1818–1873,2276–2315,3355–3409`. Both orders and closing consume the returned arrays. The last two paths restate equations on changed designs. The joint stall check at 2396–2488 cannot replace the proposed veto. |
| Deterministic bounded losses and free bracketing | Yes. With the first group pinned, the second probability solves $s=.005+.005t/c$. This gives .105 at the first specified c and $.005+.95t$ at the second. Both increase t above its already excessive value, strictly reducing likelihood. At the proposed free left endpoint the first score vanishes and the second contributes positively. At zero the sum is negative for either c. |
| Duplicated constant and carries | Yes for exact duplicates. Minimum norm splits the increment equally. A carry with columns (2,1) therefore gets 1.5 times the production increment. The test needs the distinct large carry to exercise refusal. Numeric carries need the new explicit clipping rule even when production is interior, unlike `fluctuation/mechanism.py:731–867`. |
| Separation and small-gradient safeguards | Incomplete for rescaled and nearly dependent columns. See findings 1 and 2. |

## 1. Major. A discarded separating direction passes both checks

[Targeting repair](targeting-repair.md) lines 47–49, 85–86. Take four unit-weight rows, two treated, $p=.5$, $y=2A-1$, $H=(1,2^{-60}y)$. The second column perfectly separates. The singular values are $2$ and $2^{-59}$. The cutoff $8\epsilon$ drops the latter. At zero, $z=v=y/2$ in retained-space arithmetic. All signed margins are positive. Both the original score and the null residual have maximum $2^{-59}$, below the default score limit and the proposed null allowance $64\epsilon\cdot4\cdot2$ respectively. The first column supplies all the scale for the second. Gain, identity and displacement all pass. This failure persists even with an exact SVD followed by the specified truncation. No finite free root exists.

Require separation checks on the original design before accepting either route. Equilibrate nonzero columns for detection and check orthogonality per column. Also handle nearly dependent combinations. Replacing column two by $1+2^{-51}y$ preserves a separator by subtraction and defeats per-column checks alone. Certify discarded directions as redundant or resolve feasibility with sufficient precision, withholding on unresolved ambiguity. Keep exact duplicates admissible and the minimum norm convention in original units. Pin both examples and a rescaled nonseparated control. A signed certificate in a smaller model cannot certify the full design.

## 2. Major. A full-rank free fit can stop far from the root solely by changing units

[Targeting repair](targeting-repair.md) lines 47–49, 85–86. Use the constant-column control with four treated of ten, unit weights, entry .3, and replace the constant by $h=2^{-45}$. The only singular direction is retained. At zero $F=h$ passes $10\,\mathrm{tol}$ at the default $10^{-10}$ (`estimators/targeting.py:368`). The projection gives $v=A-.4$, strictly signed with zero null residual in exact arithmetic. All remaining checks pass at identity. Yet the relative score is .1 and the unique fitted probability is .4 for every nonzero h. Even if one Newton update is mandatory, its increment is $.1/(.3\cdot.7)$, still short of the root and still passing both checks. The numeric route can take the all-close shortcut in `fluctuation/iterative.py:1461–1473` and `fluctuation/mechanism.py:751–779`. Repeating identity through the relative-only closing loop at `estimators/targeting.py:3355–3409` cannot repair this.

Keep the original checks and additionally gate convergence in retained prediction coordinates, for example by bounding the score along each retained direction relative to its weighted absolute mass. Require the analogous check on numeric proposals before consumption. Specify failure when the bounded candidate misses it. Pin equal fitted probabilities and scaled coefficients for the free control at both scales, and require a correct solve or explicit refusal for the numeric control. The existing tiny column with an **unsolved absolute** gradient misses this case. Keep the existing outer and closing rulers.

## 3. Minor. Correct the objective guard locator

[Targeting repair](targeting-repair.md) line 47 cites `fluctuation/_score.py:175–180`. The guard and likelihood are at 181–184 on the pinned solver. The two offset anchors are correct. Keep the extreme-logit test.

## Response

| Finding | Disposition | Changed section and reason |
| --- | --- | --- |
| Major 1 | Adopted | [Full design](targeting-repair.md#full-design-and-coefficient-convention), inner convergence and checks 4, 6–7. Exact spanning relations and certified independence prevent silent rank loss. The strictly signed null witness covers all original directions, including combinations across projection terms. |
| Major 2 | Adopted | [Inner convergence](targeting-repair.md#inner-convergence-on-both-routes), search and checks 6–7. The weighted projection bounds every relative directional score independently of units. Preserve the original absolute test and restated rulers, reject missed returns on either route and pin the scaled controls. |
| Minor 3 | Adopted | [Search and acceptance](targeting-repair.md#search-and-acceptance) cites the objective guard at 181–184. Check 3 retains extreme trial logits. |
