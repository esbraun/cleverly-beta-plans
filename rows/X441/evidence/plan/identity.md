Write z for the normal critical value. On the working scale S² = sum over units of
[sum of the original weighted component ICs in that unit, times their signed
link slopes divided by fold size and fold count]². All rows enter, including
prediction terms on nonresponders. S' changes slopes only. This is noise for
the scan, not necessarily the delivered variance V (df, node, skew and other
adjustments). For level, difference, log RR, log OR, natural log ratio use
(1,0), (1,-1), (1/x,-1/y), (1/[x(1-x)],-1/[y(1-y)]), (1/x,-1/o).
Natural uses the received arm in moves. For range logit transport back
by x(1-x) at baseline. Average signed link moves before abs D, or pool means
first on pooled routes. Cluster sums precede squares even across folds.
Cj is the same unit norm squared of the j followers' joint residual only,
all positive-weight active responders of that arm, anywhere. It is not an
additive component of S² in general because of cross terms.
At an empty cut E=(D+zS')²-z²S², so z²(S²+E/z²)= (D+zS')².
Today the arm adds [max(E,other reaches²)/z²-Cj]+. If E wins and
the positive part binds above zero, the resulting squared radius on this
proxy loses z²Cj again. No residual inside this cut can pay that credit.
If clipped, it loses only E when E>0. This is a second debit against the
same noise budget, not two literal copies of a variance component. Other
arms, slope floor, prior allowance or node variance can mask it.
PAR and PAF use the same net-empty expression with (-1,1) or
(-1/o,b/o²), keeping displacement floors where applicable, and debit Cj
after maximization too. _cluster_bound is identity. No such inference for
slope-only routes or nonempty reaches. See inference/_hidden.py:379-450,
859-1048,1073-1144,1214-1347 and influence.py:3050-3057.

For the risk-only normal alternative let N be a standard normal. For fixed
d>=0, s>0 define T(r)=P(|d+sN|>r). Splitting the two tails gives the
equation in rules.md. Its derivative in r is minus the sum of two positive
densities divided by s. Its derivative in d is the density at (d-r)/s
minus that at (-d-r)/s, divided by s, nonnegative for nonnegative d and r.
Thus its root at alpha is unique, lies between zero and d+zs, and dominates
z*s. At d=0 the root is z*s, and the first derivative in d is zero.
For the 95% screen d is a valid lower bracket as T(d)>=.5. For production
use zero as the lower bracket for all alpha. At s=0 take d. The shifted
normal assumption is only a device for constructing a sensitivity radius.
There is no conditional-coverage result for selected prefixes.

Limit check. With a fixed number of policies and folds, suppose the largest
empty mass is o_p(n^-1/2) and the component Gram norm O_p(n^-1). Bounded
gradients on compact interiors give D=o_p(n^-1/2) and the gradient change
o_p(1), hence S'^2-S²=o_p(1/n). For fallback D use the raw risk and S'=S.
The additional positive squared radius is bounded above by
[D²+2zDS'+z²(S'^2-S²)]+, uniformly o_p(1/n). The per-level maximum,
finite sum, node deduction and existing lower bound cannot increase the
order. A bounded-cluster example sufficient for the mass premise is
O_p(log n) empty rows with bounded weights and fold totals proportional
to n. Fitted orders need that premise checked or assumed. This argument
does not infer it by treating sorted rows as independent.
