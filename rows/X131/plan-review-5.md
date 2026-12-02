# X131 plan rev 6: narrow review (review 5)

Opus medium, 2026-12-02. Scope: rev 6 only (2.3 reference paragraph, section 5 P0 outcome, Q5).

**Verdict: amend, then implement.**

**Major A: the "Hotelling's F" label is wrong.** Hotelling's T² centres the covariance at the sample
mean; `null_wald` centres it at the null (score form). By Sherman–Morrison `W0 = n q/(1+q)` with
`T² = (n−1) q`, so `T² = (n−1) W0/(n−W0)` and the Hotelling p-value reads `W0 (n−r)/(r (n−W0))` on
`F(r, n−r)`. At n = 2000, r = 8 the critical W is 15.507 (χ²), 15.486 (correct conversion), 15.599
(shipped scaling): the shipped formula is an ad hoc 3% deflation, and adds 1.4% to the variance
against a measured 4-6% excess, so it does not "correct the tail". Power cost negligible (λ = 20:
.9155 to .9135). Fix: (a) declare it a conservative scaling, or (b) use the correct conversion.

**Major B: rev 6 presents an override of the stop rule as a pass.** The rule fires under F on the
original draws (C censoring .0551, .0554, .0573). The diagnosis is not P0 as defined, though fewer
m only makes firing easier and it passes under χ² too. Three independent χ² runs on C m = 10 read
.0541, .0563, .0524: repeating until the gate passes is selection. Fix: retitle as an explicit
override with reason and owner sign-off; pool all independent draws including the abandoned root;
restate the rule as pooled (point ≤ 0.055 and Wilson lower ≤ 0.055).

**Minors.** (1) Pooled numbers right; say how far below 0.055 (1.6 and 1.2 SE under F), per gate
0.9967 at .054, family-wise 0.961 at .054 and about 0.86 at .056. (2) The `_pit.py` docstring
quotes only the diagnosis rates. (3) Rows are i.i.d. only on oracle curves; on cross-fitted curves
no finite-sample reference has theory. (4) Pseudo-inverse with r = rank is fine.

**Nits.** The diagnosis script's `p_chi2` line was edited after its JSON was committed (result
neutral): note it. Cite Q5's card id.

## Remediation (rev 7)

| finding | action |
| --- | --- |
| Major A | adopted as neither (a) nor (b): the F scaling is reverted (cleverly-tmle e572025a9); χ²(r) stays, since the correct conversion reads as χ² at this n and a deflation without theory is not chosen on merit. 2.3 rewritten. |
| Major B | adopted: section 5 paragraph retitled "stop-rule override", pooled over all three χ² draw sets (.0543/.0538, 60,000 draws), restated pooled rule, Eric card (Q6). |
| Minor 1 | adopted (χ² figures: 0.8 and 1.3 SE below 0.055; 0.997 per gate, 0.96 family-wise at .054, 0.86 at .056). |
| Minor 2 | moot: the F docstring text is reverted. |
| Minor 3 | adopted in 2.3. |
| Minor 4 | no change. |
| Nits | adopted (diagnosis docstring notes the result-neutral edit; Q5 cites the card). |
