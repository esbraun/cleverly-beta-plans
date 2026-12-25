# X133 plan review, round 3

**Verdict: amend then implement.** The plan should not go to the independent challenge yet. The combined rule breaks its level: it rejects up to 0.082 of
draws of a bounded-outcome law, and 0.077 of draws of a skewed-outcome ATE law, with the null true in every draw, `alpha = 0.05`, `K = 2`. Both laws pass every check of section 2.5.
The end condition in 2a.4 is not met, because one more support rule brought the ATE law to 0.0008. That rule changes the theory section and the study, so its fix needs a repeat review.

Read: rev 3, plans commit `88ffd73da350fe368f6427546de1800bb3d6e584`. Code: cleverly-tmle `eccc61e2`. Only the round 2 fixes and the statements they touch were read.

New findings: 1 blocker, 1 major, 4 minors, 0 nits. Of round 2's 7 findings, 5 are closed, 1 is closed in part (2) and 1 is not closed (1).

"Python" is `/home/user/cleverly-tmle/.venv/bin/python -B` with one BLAS thread. The scripts are in the appendix; the scratch copies were deleted. "Fold" is the share of draws in which fold 1
rejects alone at `z_{α/(2K)}`; "combined" is the shipped rule.

## Round 2's findings

| finding | closed? | why |
| --- | --- | --- |
| 1, blocker: fold tail above its ceiling | **no** | The level is now claimed for the combined rule, and that wording is consistent in 2.3, 2.4, 2a.3 and 5. The union proof is a valid limit theorem at a fixed law. But the finite-sample evidence and the reason given for it are wrong (new findings 1 and 2) |
| 2, major: L3 and L4 cannot run | in part | A raise now counts as a failed draw, and L3 runs. L4 runs for some laws that fit its description and not for others (new finding 3) |
| 3, "finite-sample version" | yes | The check is called a practical guard, and the bound is called vacuous at the limit |
| 4, ties and discarded covariates | yes | The independence step ends, and a tie rule is stated. Two full one-hots beside five covariates now keep all five (10 columns) |
| 5, two readings of the 15-row refusal | yes | `m` reads training rows and the arms of the alias. Section 1, 2.5, 2a.2 and W9 agree |
| 6, budget | yes | 33 core-hours |
| 7, red N1 | yes | Declared with L1 to L5 and C1 to C4 |

## New findings

### 1. Blocker: the combined rule rejects a true null in more than 5% of draws when the outcome is rare or heavy-tailed

Section 2.4 says that the combined rule "rejected at most 0.0037 of boundary draws on every law the plan and both reviews tried", and 2a.3 calls a level at the support limit the hardest input. The search
varied the treated share, the propensity error, the noise size and `n`. It did not vary the **shape** of the outcome noise. Step 1 counts rows of an arm; it does not count outcome events.

The law: one binary covariate held by 75% of rows, `g = 0.5`, outcome Bernoulli(0.5) in the other 25%. In the large level the outcome is rare, `ĝ = 0.1`, and `b̂` is slightly high. The errors are
proportional. There are 937 treated rows of the level per fold at `n = 5,000`, nine times what step 1 needs, and `k = 2`. The ATE law has the same propensity error in both arms (`1/(1 − ĝ) = 1.11` against 2), and centred lognormal noise.

`Python events.py` (appendix) prints:

```
n 5000 rate 0.00192 ATE 0 CS 0.75 SE need 0 draws 8000 | fold 0.1643 combined 0.1181 null holds 0.4439 both 0.0000
n 5000 rate 0.00533 ATE 0 CS 0.75 SE need 0 draws 8000 | fold 0.0805 combined 0.0312 null holds 0.4339 both 0.0000
n 5000 rate 0.02133 ATE 0 CS 0.75 SE need 0 draws 8000 | fold 0.0386 combined 0.0059 null holds 0.4715 both 0.0000
n 50000 rate 0.00021 ATE 0 CS 0.72 SE need 0 draws 6000 | fold 0.1387 combined 0.0823 null holds 1.0000 both 0.0823
n 5000 rate None ATE 1 CS 0.60 SE need 0 draws 8000 | fold 0.1654 combined 0.0767 null holds 1.0000 both 0.0767
n 5000 rate None ATE 1 CS 0.60 SE need 100 draws 4000 | fold 0.0143 combined 0.0008 null holds 1.0000 both 0.0008
```

| law | n | events per fold, treated, in the level | CS, in SE | fold | combined | null true, by the fit's own SE | rejects and null true |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rare binary outcome, arm mean | 5,000 | 1.8 | 0.75 | 0.1643 | **0.1181** | 0.44 of draws | 0 |
| the same | 5,000 | 5 | 0.75 | 0.0805 | 0.0312 | 0.43 | 0 |
| the same | 5,000 | 20 | 0.75 | 0.0386 | 0.0059 | 0.47 | 0 |
| the same | 50,000 | 2 | 0.72 | 0.1387 | **0.0823** | 1.00 | **0.0823** |
| lognormal noise (log SD 2.5, SD 0.1), ATE | 5,000 | | 0.60 | 0.1654 | **0.0767** | 1.00 | **0.0767** |

The last two columns are needed because 2.1 defines the null with the SE that the fit reports, which is random. In the first row that SE falls when few events occur, so the null fails narrowly in exactly the draws that reject.
The pilot and the study place the boundary at the population SE, and by that convention the largest rate is 0.118. By the strict reading it is 0.082 (6,000 draws, SE 0.0035). In the last two rows the null is true in every draw, so no
choice of convention rescues the rule. The largest rate that I found by the population convention was 0.1713 (arm mean, the same lognormal noise, 8,000 draws, an exploratory run of the same law with `CS = 0.75 SE`).

**Why.** With a fraction `e^{-λ}` of folds holding no event, `b̂ − Y` is constant over the arm's rows. The statistic then sits above its mean by `(1/ĝ − 1/g)·P(Y = 1)`, and the jackknife sees almost no variance. The jackknife error and the
statistic's error have the same cause, so few events in the whole sample are enough. The two folds need not both be extreme.

**The limit theorem is not contradicted.** At a fixed law the event count grows with `n`. But the failure is not at small `n`: at 50,000 rows it is 0.082. The outcome's SD in the level
(0.044 at 5,000 rows, 0.015 at 50,000) is not the "nearly deterministic" case that 2.3 excludes by argument only, since nothing in the code detects it. The plan's own hardest law has an SD of 0.05.

**L5 passes while this holds.** Its law has normal noise, an expected rate near 0.0016 and a ceiling of 0.05. It would take a thirtyfold error to turn it red. The study would then register a claim that a rare-outcome user can refute.

**Remediation.** Add an outcome support rule to step 1, read from training rows only, so the conditional argument stays intact. I tried one: for each arm and each level, `(Σ u²)²/Σ u⁴` over the arm's training rows, with `u` the outcome
minus its mean there; for a rare binary outcome this is close to the number of events. Below the requirement, the column is dropped. With 100 required the ATE law gives fold 0.0143 and combined 0.0008 (last line above). My exploratory runs
of the two arm-mean laws, at 0.675 and 0.60 SE, gave combined 0.0008 and 0.0009 against 0.0905 and 0.0970 without the rule. Then:

- State the rule for splines, linear columns, the **intercept** and a user basis, with the residual that it uses, how it scales with `n_v` and `n`, and that too little outcome support for the intercept refuses.
- Search `n`, event rate, noise shape, propensity error and level share at the new limit, and put the result in 2a.3.
- Replace L5's law, or add a cell, with the worst law of that search. Add a witness to W13: a rare outcome in a well-populated level.
- Withdraw "at most 0.0037 on every law tried" (2.4), "the highest combined rate" and "hardest input" (2a.3), and "never level" (2.5). State the outcome requirement in the docs.
- Say in section 5 whether a cell's null is placed at the population SE or at the reported SE, and report the share of draws in which it holds.

### 2. Major: the reason given for the combined rule is false, and no pilot tests dependence between folds

Section 2.4 says the combined rule is safe "because the folds would have to err together"; 2a.3 says the same. That holds only when the `ŝ_v` are similar and do not depend on the other fold. The learner of fold 2 trains on fold 1, so
`ŝ_2` is a function of fold 1. If `ŝ_2` is small when fold 1's error is large, the rule rejects whenever **either** fold exceeds. The rate then tends to `2p − p²`, with `p` the fold tail. The null allows this: the product of the two errors stays at the
boundary while their ratio, which sets `ŝ_v`, changes. With normal folds (`p = 0.0125` on one side) and `ŝ_v` multiplied by `q` when the other fold exceeds:

```
Python -c "
import numpy as np
z=2.241403;Z=np.random.default_rng(0).normal(size=(4000000,2))
for q in (1,.1,.01):
    a=np.where(Z[:,1]>z,q,1);b=np.where(Z[:,0]>z,q,1);print(q,np.mean(a*(Z[:,0]-z)+b*(Z[:,1]-z)>0))"
1 0.000781
0.1 0.01389975
0.01 0.023443
```

So the combined rate moves by a factor of 30 with the dependence alone. The union bound protects the normal limit (0.025 here), but not the finite-sample excess: at the plan's fold tail of 0.0294 the bound is 0.058. Every level cell of both pilots uses fixed
nuisance errors that ignore the training rows, so they say nothing about dependence. This is a constructed learner, not an ordinary one, and I did not run it through a fit.

Remediation: delete the reason. Say that the combined rate was low for fixed errors of equal size in each fold, and that the only general guarantee is the union bound, which inherits the fold tail. Add one boundary cell to 2a.3
whose fold errors are functions of the other fold, both with a constant `ŝ` ratio and with the ratio above.

### 3. Minor: L4's law is not specified enough to say that it never raises

"`g` lies in about [0.4, 0.6]" fits laws that differ in leverage. In `Python basis.py` (appendix; 400 draws, training half of the sample), "W1 only" puts all the variation of `g` on the first covariate, and "W1..W3" spreads it:

```
L3 W1 only n 5000 eff rows min/median 160.0 193.0 need 100 below 0.0 | leverage median/max 0.017 0.021 over .07: 0.0
L3 W1..W3 n 5000 eff rows min/median 309.0 358.0 need 100 below 0.0 | leverage median/max 0.034 0.05 over .07: 0.0
L4 W1 only n 5000 eff rows min/median 329.0 369.0 need 100 below 0.0 | leverage median/max 0.017 0.02 over .07: 0.0
L4 W1..W3 n 5000 eff rows min/median 355.0 393.0 need 100 below 0.0 | leverage median/max 0.052 0.081 over .07: 0.03
L3 W1 only n 50000 eff rows min/median 1641.0 1730.0 need 178 below 0.0 | leverage median/max 0.002 0.002 over .07: 0.0
L3 W1..W3 n 50000 eff rows min/median 2698.0 2839.0 need 178 below 0.0 | leverage median/max 0.005 0.006 over .07: 0.0
```

A 3% raise rate is about 240 of 8,000 draws, and L4 allows 122 rejections. The design test would catch it, so the study is not at risk of a false pass. Remediation: write the coefficients of `g` for L3 and L4 in the plan, and let `g` depend on `W1` only.

### 4. Minor: the pilot does not implement the association ranking of step 2

When the linear columns do not fit the budget, step 2 keeps the covariates with the largest associations. The pilot keeps the first `budget − 1` in data order. With 40 covariates and treatment driven only by the last (`Python rule.py`, appendix):

```
d5 21
copy 6
2 one-hots 10
const 21
m 247.20000000000002 budget 8 k 8 corr of kept columns with last covariate 0.03
```

The covariate that matters is dropped. The two "6% treated" cells, the only ones near that branch, end at about one column, so no level number changes. But the ranking step has no pilot evidence and no unit test. Remediation: implement it in the pilot, or say that it is
untested there, and add a W9 case with more covariates than the budget. The rest of 2.5 matches the pilot: row support, `r_n`, `q`, the clipping, the leverage over all training rows, the tie rule and termination.

### 5. Minor: the budget counts columns that step 3 then removes

In the output above, a copy of one covariate reduces the dictionary from 21 columns to 6, and two full one-hots reduce it to 10: all continuous covariates become linear, because `q` is chosen before the dependent columns are left out. The level is not affected. Power is lost on a common encoding.
Remediation: apply step 3 to the linear columns first, then choose `q`, or state the loss.

### 6. Minor: two numbers in 2a.3 have no working command

`pilot_dictionary.py 0.07 0 23` stops before the two "errors in the first half, or eighth" rows, which are cells 23 and 24; the command should end at 25. The sentence "requiring 267 rows at `n = 50,000` still gave 0.0271" has no cell in the pilot. Add one, or mark it as an unrecorded run. One row reproduced
exactly: `pilot_dictionary.py 0.07 14 15` gave fold 0.0199 and combined 0.0003.

## Checks with no finding

- **Can L1 to L4 fail?** Yes. Their gates read a fold tail against 1.5 times nominal, and the expected rates leave room. The exception is L5 (finding 1).
- **Red cells and pilot thresholds.** L5's return rule (fold tail above 0.05, or combined above 0.01) is stricter than its gate, which is coherent. Every gated cell has a reading.
- **Consistency of the claim.** 2.3, 2.4, 2a.3 and 5 all say "combined rule only" and all disclose a fold tail near 0.029. The disclosed excess is too low for the laws of finding 1, where one fold reaches 0.165.
- **Not tried.** The dependent learner on real fits, more than two folds beyond one exploratory cell (1.7 events per fold, `K = 10`: 0 of 800), and missing outcomes.

## Appendix: scripts

`events.py`

```python
import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X133")
from concurrent.futures import ProcessPoolExecutor
from pilot import critical, third_order
from pilot_dictionary import dictionary

def run(a):  # 75% of rows have r = 1; g = 0.5; ghat = 0.1 where r = 1; Y ~ Bernoulli(0.5) where r = 0; two folds
    n, q, ate, frac, need, R, seed = a      # q: outcome rate where r = 1, or None for lognormal noise (log SD 2.5, SD 0.1)
    rng, out, m1, s2 = np.random.default_rng([seed, n]), [], q or 0., 6.25
    def draw(n, rng):
        r, A = (rng.random(n) < .75)*1., (rng.random(n) < .5)*1.
        e = (rng.random(n) < q)*1. if q else .1*(np.exp(2.5*rng.normal(size=n))-np.exp(s2/2))/np.sqrt((np.exp(s2)-1)*np.exp(s2))
        return r, A, np.where(r == 1, e, rng.random(n) < .5)
    def arms(r, A, t):                      # (sign, arm, bhat, 1/ghat); both arms push the bias the same way
        b = np.where(r == 1, m1, .5)+t*r
        return [(1, A, b, 2+8*r)]+([(-1, 1-A, b, 2-r*8/9)] if ate else [])
    ic = lambda r, A, Y, t: sum(s*(B*p*(Y-b)+b) for s, B, b, p in arms(r, A, t))
    size, big, t = .375*(8+8/9*ate), draw(2000000, np.random.default_rng(5)), .001
    for _ in range(40):
        t = .5*t+.5*frac*.75*ic(*big, t).std()/n**.5/size
    for _ in range(R):
        r, A, Y = draw(n, rng); se = ic(r, A, Y, t).std(ddof=1)/n**.5; L = arms(r, A, t)
        fold, T, S, null = rng.permutation(np.arange(n) % 2), [], [], size*t <= .75*se
        for v in (0, 1):
            e, tr = fold == v, fold != v
            Z = dictionary(r[:, None], tr, [x[1] for x in L], e.sum(), .07)
            for _, B, _, _ in L:            # the remedy tried: outcome support, from training rows
                u = [(Y[i]-Y[i].mean())**2 for i in (tr & (B == 1) & (r == l) for l in (0, 1))]
                if min(x.sum()**2/max((x**2).sum(), 1e-300) for x in u) < need: Z = Z[:, :1]
            h, V = third_order(Z[e], [(s, B[e], B[e]*(b[e]-Y[e]), B[e]*p[e]-1, (Z[tr]*B[tr][:, None]).T@Z[tr]/tr.sum()) for s, B, b, p in L])
            T.append(h); S.append(V**.5)
        z = critical(2); rej = abs(np.mean(T)) > .75*se+z*np.mean(S)
        out.append((abs(T[0]) > .75*se+z*S[0], rej, null, rej and null))
    return out

if __name__ == "__main__":
    ev = lambda n, events: events/(.375*n/2)
    with ProcessPoolExecutor(4) as pool:
        for n, q, ate, frac, need, R in ((5000, ev(5000, 1.8), 0, 1, 0, 8000), (5000, ev(5000, 5), 0, 1, 0, 8000), (5000, ev(5000, 20), 0, 1, 0, 8000),
                (50000, ev(50000, 2.), 0, .96, 0, 6000), (5000, None, 1, .8, 0, 8000), (5000, None, 1, .8, 100, 4000)):
            o = np.array(sum(pool.map(run, [(n, q, ate, frac, need, R//4, s) for s in range(4)]), []))
            print(f"n {n} rate {q and round(q, 5)} ATE {ate} CS {.75*frac:.2f} SE need {need} draws {R} |", "fold %.4f combined %.4f null holds %.4f both %.4f" % tuple(o.mean(0)), flush=True)
```

`basis.py`

```python
import sys; sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X133')
import numpy as np, pilot_dictionary as P
# L3 / L4 user basis: intercept, 3 linear, f = 1/(1-ghat)-1/(1-g); 1/ghat = 1/g + t h, h linear in W1
for name,rg,miss,n,R in (("L3",.847,0,5000,400),("L4",.405,.25,5000,400),("L3",.847,0,50000,40)):
  for wt in ("W1 only","W1..W3"):
    raises=[0,0];E=[];LV=[]
    rng=np.random.default_rng(3)
    for _ in range(R):
        X=rng.random((n,3));C=X-.5
        lp=rg*2*C[:,0] if wt=="W1 only" else rg*2*C@np.array([.4,.35,-.25])
        g=1/(1+np.exp(-lp));h=np.sqrt(12)*C[:,0]
        M=(rng.random(n)>=miss);A=rng.random(n)<g
        t=(.75*2.1/np.sqrt(n)/.5/(1-miss))**.5
        gh=1/(1/g+t*h);f=1/(1-gh)-1/(1-g)
        tr=np.arange(n)<n//2
        arms=[(A&M)*1.,(~A&M)*1.]
        lin=np.sqrt(12)*C; F=np.c_[lin,f/f.std()]
        e=P.support(F,tr,arms,n//2);l=P.leverage(np.c_[np.ones(n),F],tr,arms,n//2)
        E.append(e);LV.append(l)
    E=np.array(E);LV=np.array(LV)
    print(name,wt,"n",n,"eff rows min/median",E.min().round(),np.median(E).round(),"need",round(P.rows_needed(n)),"below",np.mean(E<P.rows_needed(n)),"| leverage median/max",np.median(LV).round(3),LV.max().round(3),"over .07:",np.mean(LV>.07))
```

`rule.py`

```python
import sys; sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X133')
import numpy as np, pilot_dictionary as P
rng=np.random.default_rng(0); n=5000; tr=np.arange(n)<2500
X=rng.random((n,5)); c=rng.integers(0,3,n); d=rng.integers(0,3,n)
O=lambda c:np.eye(3)[c]
A=(rng.random(n)<.5)*1.
for nm,Q in (("d5",X),("copy",np.c_[X,X[:,4]]),("2 one-hots",np.c_[X,O(c),O(d)]),("const",np.c_[X,np.ones(n)])):
    print(nm,P.dictionary(Q,tr,[A,1-A],2500,.07).shape[1])
# over-budget choice: 40 covariates, signal only in the last
X=rng.random((n,40)); g=1/(1+np.exp(-6*(X[:,39]-.5)));A=(rng.random(n)<g)*1.
Z=P.dictionary(X,tr,[A,1-A],500,.07);m=min(A[tr].mean(),1-A[tr].mean())*500
print("m",m,"budget",int(m/np.log(m)**2),"k",Z.shape[1],"corr of kept columns with last covariate",abs(np.corrcoef(Z[:,1:].T,X[:,39])[-1,:-1]).max().round(2))
```

## Remediation (plan rev 4, 2026-12-25)

All six findings are adopted.

| finding | sections changed | what changed |
| --- | --- | --- |
| 1 | 1, 2.4, 2.5, 2a.3, 5, W13 | step 1 now also counts outcome support for each column, splines and the intercept included, and for a user basis. The requirement on that count is `r_n/3` in raw terms, because at the full `r_n` normal noise lost its splines and kNN power fell from 0.86 to 0. The review's laws give 0.0008, 0.0007 and 0.0007. A new search at the limit is in 2a.3, L6 gates its worst law, and the study says where the null sits. The claims named by the finding are withdrawn |
| 2 | 2.4, 2a.3 | the reason is deleted; the union bound is the only general guarantee, and its size at the measured fold tail is stated. The pilot has a cell whose learners react to the other fold: 0.0033 |
| 3 | 5 | `g` of L3 and L4 is written out and reads `W1` only |
| 4 | 2.5, W9 | the pilot ranks by association; W9 has the case |
| 5 | 2.5 | dependent columns leave before the budget is spent |
| 6 | 2a.3 | the command is `0 45`; the 267-row figure is gone |
