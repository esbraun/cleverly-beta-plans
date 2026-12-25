# X133 plan review, round 4

**Verdict: amend then implement.** The plan should not go to the independent challenge yet. The new outcome count reads the outcome, not its noise. When baseline covariates explain most of the outcome,
the count passes in full while the noise is still rare or skewed, and the combined rule again breaks its level: it rejects 0.0765 of draws of one law and 0.0569 of draws of another, with the null true
in every rejecting draw by both readings. On the same laws a 95% interval with correct nuisances covers 0.950 and 0.951.

Read: rev 4, plans commit `18075934cf58d8e9dbb2e9810f90f45fdb92a22e`. Code: cleverly-tmle `eccc61e2`. Only round 3's fixes and the statements they touch were read.

New findings: 1 blocker, 1 major, 3 minors, 0 nits. Of round 3's 6 findings, 3 are closed (2, 3, 5), 2 are closed in part (4, 6) and 1 is not closed (1).

"Python" is `/home/user/cleverly-tmle/.venv/bin/python -B` with one BLAS thread. The scripts are in the appendix; the scratch copies were deleted.

## Round 3's findings

| finding | closed? | why |
| --- | --- | --- |
| 1, blocker: rare or skewed outcomes | **no** | The three laws of round 3 are repaired, but the cause is not (new finding 1). The study's new gate does not test the repair (new finding 2) |
| 2, major: false reason for the combined rule | yes, with the known leftover | 2.4 now gives the union bound as the only general guarantee, and the pilot has learners that react to the other fold. I read that code and did not rerun it: `CS` stays at the boundary in each mode, as the text says. The sentence before 2a.3's first table is already being fixed |
| 3, L3 and L4 not specified | yes | Both counts of step 1 pass on both laws in all of 2,000 draws (below) |
| 4, association ranking | in part | The ranking is in the pilot and works. Step 4 then removes the covariate that the ranking kept (new finding 3) |
| 5, dependent columns and the budget | yes | A copy of a covariate now leaves 21 columns. Two one-hots leave 10, because the budget of 24 does not allow splines for all |
| 6, numbers with no command | in part | `0 45` covers every cell of the table. "The laws that broke rev 3" (0.0008, 0.0007, 0.0007 and 0.0018 for the ATE) has no command (new finding 5) |

## New findings

### 1. Blocker: the outcome count measures the outcome, not its noise, so rare or skewed noise passes it

Step 1 takes `u` as `Y` minus one weighted mean. The statistic depends on `Y − b̂`. If `b(W)` varies much more than the noise, `u` is mostly `b(W)`, and the count is full whatever the noise is.
`Python count.py` (normal baseline of SD 1, centred lognormal noise of SD 0.1, 5,000 rows, two folds; 100 is needed) prints:

```
log SD 1 median count of Y 1270.0 of the residual 107.0
log SD 1.5 median count of Y 1261.0 of the residual 32.0
log SD 2 median count of Y 1259.0 of the residual 16.0
log SD 2.5 median count of Y 1270.0 of the residual 10.0
```

**Two families of laws**, both with constant overlap `g`, three covariates, proportional errors, fixed nuisance functions as in the plan's pilot, and the shipped dictionary:

- *cost*: `Y = baseline + noise`, the noise centred lognormal. The errors are constant, so they lie on the intercept.
- *chronic*: a binary outcome that is 1 for the share of rows that already have the condition, and occurs at a low rate in the rest. The errors lie in the rest.

`Python predict.py '(kind, log SD or rate, noise SD or prevalence, g, propensity error on the 1/g scale, n, K, ATE, CS/(0.75 SE), draws)' ...` prints:

```
('cost', 2.5, 0.5, 0.5, 2, 5000, 2, 0, 0.7, 4000) | fold 0.1405 combined 0.0765 null holds 0.884 both 0.0765 | oracle 95% CI covers 0.950 | refused 0.116 | with guard 0.0000 | k 3.5
('cost', 2.5, 0.07, 0.5, 8, 5000, 2, 0, 0.9, 10000) | fold 0.1429 combined 0.0569 null holds 0.997 both 0.0569 | oracle 95% CI covers 0.951 | refused 0.003 | with guard 0.0000 | k 4.0
('cost', 2.5, 0.3, 0.2, -3, 5000, 2, 0, 0.9, 3200) | fold 0.1291 combined 0.0441 null holds 0.954 both 0.0441 | oracle 95% CI covers 0.948 | refused 0.046 | with guard 0.0000 | k 3.7
('cost', 2.5, 0.5, 0.5, 2, 5000, 2, 0, 0.9, 3200) | fold 0.2691 combined 0.1888 null holds 0.073 both 0.0000 | oracle 95% CI covers 0.947 | refused 0.115 | with guard 0.0000 | k 3.5
('cost', 2, 0.5, 0.5, 2, 5000, 2, 0, 0.8, 2400) | fold 0.1021 combined 0.0433 null holds 0.433 both 0.0000 | oracle 95% CI covers 0.948 | refused 0.208 | with guard 0.0000 | k 3.1
('cost', 1.5, 0.1, 0.5, 2, 5000, 2, 0, 0.96, 2400) | fold 0.0350 combined 0.0050 null holds 0.996 both 0.0046 | oracle 95% CI covers 0.951 | refused 0.001 | with guard 0.0000 | k 4.0
('cost', 2.5, 0.3, 0.5, 2, 50000, 2, 0, 0.9, 1200) | fold 0.1025 combined 0.0392 null holds 0.738 both 0.0017 | oracle 95% CI covers 0.944 | refused 0.090 | with guard 0.0000 | k 16.0
('chronic', 0.0015, 0.05, 0.5, 8, 5000, 2, 0, 0.9, 2400) | fold 0.1796 combined 0.1175 null holds 0.698 both 0.0000 | oracle 95% CI covers 0.948 | refused 0.000 | with guard 0.0154 | k 2.7
('chronic', 0.003, 0.05, 0.5, 8, 5000, 2, 0, 0.9, 3200) | fold 0.1284 combined 0.0362 null holds 0.701 both 0.0000 | oracle 95% CI covers 0.950 | refused 0.000 | with guard 0.0003 | k 2.8
('chronic', 0.0015, 0.05, 0.5, 2, 5000, 2, 0, 0.9, 2400) | fold 0.1792 combined 0.0288 null holds 0.975 both 0.0167 | oracle 95% CI covers 0.948 | refused 0.000 | with guard 0.0154 | k 2.7
('chronic', 0.00015, 0.05, 0.5, 8, 50000, 2, 0, 0.9, 1200) | fold 0.1675 combined 0.0317 null holds 1.000 both 0.0317 | oracle 95% CI covers 0.948 | refused 0.000 | with guard 0.0317 | k 3.0
```

"Null holds" and "both" use the SE that the fit reports, which is how 2.1 defines the null; "both" is a rejection with that null true. By the population SE the null is true in every line. "Oracle" is the
interval of the same draws with the true nuisances. A refusal counts as no rejection.

| law | combined | null true and rejected | oracle coverage | how extreme |
| --- | --- | --- | --- | --- |
| cost, log SD 2.5, noise SD 0.5 (R² 0.80), `ĝ = 0.25` against 0.5 | **0.0765** (4,000 draws, SE 0.0042) | **0.0765** | 0.950 | very skewed noise, effective count about 10; overlap perfect; error in `ĝ` moderate to large |
| cost, log SD 2.5, noise SD 0.07, `ĝ = 0.1` against 0.5 | **0.0569** (10,000 draws, SE 0.0023) | **0.0569** | 0.951 | the same noise; large error in `ĝ` |
| chronic, 5% prevalence, incidence 0.0015, `ĝ = 0.1` against 0.5 | **0.1175** (2,400 draws) | 0 | 0.948 | about 2 new events per fold and arm; large error in `ĝ` |

**How far this reaches.** The strict excess needs very skewed noise. With log SD 2 the largest rate I found was 0.0433, and with 1.5 it was 0.0050. For the binary outcome, the rate exceeds 0.05 only when the null is placed at the
population SE, which is the plan's own convention in 2a.3 and section 5; by the reported SE the largest was 0.0317. The interval is sound on every line, so this is not a law on which the fit itself has failed.

**The sampling argument is otherwise right.** The dictionary reads only training rows, so choosing columns with the training outcomes keeps the conditional argument. The factor 3, the scaling by `n_v/n_train` and the weighted mean
match the pilot. The limit theorem is not contradicted: at a fixed law the events in the noise grow with `n`. But 2.5's reason, "no column rests on a bounded number of rows or events", is false as long as the count reads `Y`.

**Remediation.** The count must read residual noise. No stored prediction can supply it on training rows, because the fits that predicted those rows were trained on the fold being tested. There are two routes.

- *A veto on evaluation rows.* After the dictionary is fixed, take the outcome count of `Y − b̂_v` over the fold's own rows, for each arm and column, and refuse the call when it is below `r_n`. This reads the tested rows, but it changes neither the
  dictionary nor the statistic. It only turns some rejections into refusals, so the rejection rate can only fall. "With guard" above is this rule: every cost law goes to 0. It is not sufficient alone. The chronic law keeps 0.0154 at
  5,000 rows and 0.0317 at 50,000, because `b̂`'s own error differs between the two groups and that difference passes the count.
- *A training-only residual.* Regress `Y` on the candidate covariates in the arm's training rows and count the residuals. This was not tried. It would also remove the group difference in the chronic law.

Then do the following.
- Search again at the new limit, with outcomes that covariates explain. Report power, since either rule may drop columns or refuse.
- Add a cost law and a chronic law to 2a.3, W13 and the gated study cells.
- Withdraw "at most 0.0033 on the laws of 2a.3" as a guide to the hardest input, and correct the refusal text and the docs row that speak of outcome events: the events that matter are those the covariates do not predict.
- If a remainder is accepted (for example, log SD above 2), say so in 2.4 and in the docs, with its rate.

2a.4's end condition is not met: the veto alone brings every law that I tried below 0.05.

### 2. Major: L6 cannot detect a missing outcome count, and the reason given that it can fail is about another law

Section 5 says of L5 and L6: "They can fail: without the outcome count, L6's law at two events per fold rejects at 0.08 to 0.12." L6's law has 43 and 77 events. There the count passes and the column is kept (`k = 2.0`), so deleting the count changes nothing
in either cell. The quoted rates also belong to a propensity error of 8, while L6 uses 2 at 5,000 rows. `Python rule4.py` (2,000 draws each) prints:

```
no check, 2 events per fold, error 2.0 fold 0.117 combined 0.0335
no check, 2 events per fold, error 8.0 fold 0.1225 combined 0.0855
```

So with L6's own error at 5,000 rows, even two events and no count would pass a gate of 0.05. D1 runs the two-event law, but D1 is not gated. The gated study would register the outcome rule without a cell that fails when the rule is absent.

Remediation: add a gated cell with two events per fold and propensity error 8, run through the public call with the count on, with the shipped decision at most 0.05. Report the same fits with the count off beside it, and require that rate to have a lower bound above 0.05.
Correct the sentence. Do the same for the laws of finding 1.

### 3. Minor: step 4 removes the covariate that step 3's ranking was added to keep, so W9's new case fails

W9 says that with 40 covariates and treatment driven by the last, the last "must be kept". `Python rank.py` (5,000 rows, folds of 500, 20 draws each) prints:

```
slope 1 last covariate kept: shipped rule 0.7 leverage step off 1.0
slope 3 last covariate kept: shipped rule 0.05 leverage step off 1.0
slope 6 last covariate kept: shipped rule 0.0 leverage step off 1.0
```

The ranking works. The leverage step then demotes the column whose removal lowers leverage most, and that is the column that drives treatment. The level is not affected; the test loses the direction that matters most for confounding.
Remediation: in step 4, demote in reverse order of association, or keep the rule and state the loss. Either way make W9's case agree with the rule.

### 4. Minor: the refusal at `m < 15` can no longer be reached, and four places still rely on it

The intercept's row count is `m` itself, and step 1 needs at least 100. So every call with `m` below 100 refuses. `Python rule4.py`:

```
n 1500 K 10 m 69.7 refuses True
n 2500 K 10 m 124.0 refuses False
n 900 K 5 m 85.0 refuses True
```

W9's case at `m` of 15.1 cannot run. Section 1's row, the termination argument in step 4 and the "empty cells" row of 2a.2 name the old limit. 2a.3's first table has cells with 31 rows per arm, which now refuse.
Remediation: delete the 15-row refusal, state the limit of 100 rows per arm and fold (178 at 50,000) in section 1 and the docs, and put W9's cases at both sides of it.

### 5. Minor: a constant outcome can pass the count, and one paragraph has no command

`Python count.py` prints:

```
constant outcome 0.0 | count intercept 0.0 linear column 0.0 need 100.0
constant outcome 1.0 | count intercept 0.0 linear column 0.0 need 100.0
constant outcome 0.3 | count intercept 1270.0 linear column 707.3558225645477 need 100.0
constant outcome 0.1 | count intercept 1270.0 linear column 707.3558225645477 need 100.0
```

Rounding leaves residuals near 1e-17, all alike, and the count is scale-free. A continuous outcome with a floor in some level gives this. Remediation: treat a residual spread below a relative tolerance as a count of zero, say so in step 1, and let W9's constant outcome
be 0.3 as well as 0. Also add the "laws that broke rev 3" and the 45-event ATE to the pilot, or give their command.

## Checks with no finding

- **L3 and L4 run.** `Python basis4.py` (2,000 draws at 5,000 rows, 100 at 50,000):

```
L3 n 5000 need 100 | rows count min 147.0 | both counts min/median 105.0 191.0 | draws where one fold raises 0.0
L4 n 5000 need 100 | rows count min 326.0 | both counts min/median 202.0 361.0 | draws where one fold raises 0.0
L3 n 50000 need 178 | rows count min 1670.0 | both counts min/median 1408.0 1726.0 | draws where one fold raises 0.0
```

  L3's margin is thin: the smallest count is 105 against 100. The design test must read it, because the outcome function `b` is not written in the plan and I used `W1 + W2`.
- **Dictionary sizes.** `Python rule4.py` prints `d5 21`, `copy 21`, `2 one-hots 10`.
- **The pilot's numbers.** Three rows of 2a.3 reproduce exactly. `pilot_dictionary.py 0.07 29 31` gives fold 0.0205 and 0.0275, combined 0.0007 and 0.0008. `pilot_dictionary.py 0.07 33 34` gives 0.0170 and 0.0033.
- **Gates and thresholds.** L1 to L4 are unchanged and can fail. L5's and L6's expected fold tails agree with the pilot. Their return rule (0.05 fold, 0.01 combined) is stricter than the gate.
- **Not tried.** The laws of finding 1 with learned nuisances, with more than two folds, or with missing outcomes; a rerun of the `dependent` and `power` commands.

## Appendix: scripts

`predict.py`

```python
import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X133")
from concurrent.futures import ProcessPoolExecutor
from pilot import critical, third_order
from pilot_dictionary import dictionary, rows_needed, support

# Y is mostly explained by a baseline covariate; residual noise is rare or skewed.
# kind "chronic": s = 1 has the condition at baseline (Y = 1 for sure), s = 0 gets it at rate q.
# kind "cost": Y = 1.0 * baseline + sigma * centred lognormal(log SD q).
def draw(kind, q, prev, g, n, rng):
    X = rng.random((n, 3)); A = (rng.random(n) < g) * 1.
    if kind == "chronic":
        X[:, 0] = X[:, 0] < prev; s = X[:, 0]
        b = np.where(s == 1, 1., q); Y = (rng.random(n) < b) * 1.; h = 1 - s
    else:                                # prev = noise SD; baseline standard normal
        X[:, 0] = rng.normal(size=n); b = X[:, 0]; h = np.ones(n); s2 = q * q
        Y = b + prev * (np.exp(q * rng.normal(size=n)) - np.exp(s2 / 2)) / np.sqrt((np.exp(s2) - 1) * np.exp(s2))
    return X, A, Y, b, h

def run(a):
    kind, q, prev, g, tp, n, K, ate, frac, R, seed = a
    rng = np.random.default_rng([seed, n]); out = []
    arms = lambda A, b, h, t: [(1, A, b + t * h, 1 / g + tp * h, 1 / g, g)] + ([(-1, 1 - A, b - t * h, 1 / (1 - g) + tp * h, 1 / (1 - g), 1 - g)] if ate else [])
    ic = lambda A, Y, b, h, t: sum(s * (B * p * (Y - bh) + bh) for s, B, bh, p, _, _ in arms(A, b, h, t))
    X, A, Y, b, h = draw(kind, q, prev, g, 1000000, np.random.default_rng(5))
    size = abs(tp) * np.mean(h) * (1 if ate else g); t = .001
    for _ in range(40): t = .5 * t + .5 * frac * .75 * ic(A, Y, b, h, t).std() / n**.5 / size
    theta = 0 if ate or kind == "cost" else prev + (1 - prev) * q
    z = critical(K)
    for _ in range(R):
        X, A, Y, b, h = draw(kind, q, prev, g, n, rng)
        se = ic(A, Y, b, h, t).std(ddof=1) / n**.5
        ok = [(s, B, b, p0) for s, B, _, _, p0, _ in arms(A, b, h, t)]
        ic0 = sum(s * (B * p * (Y - m) + m) for s, B, m, p in ok)
        cover = abs(ic0.mean() - theta) < 1.96 * ic0.std(ddof=1) / n**.5
        fold = rng.permutation(np.arange(n) % K); T, S, k, guard = [], [], 0, True
        L = arms(A, b, h, t)
        for v in range(K):
            e, tr = fold == v, fold != v
            Z = dictionary(X, tr, [x[1] for x in L], e.sum(), .07, Y)
            if Z is None: break
            for _, B, bh, _, _, _ in L:   # proposed guard: outcome count of the fold's own residuals
                guard &= np.ptp((Y - bh)[e & (B == 1)]) > 1e-9 and support(Z, e, [B], e.sum(), Y - bh) >= rows_needed(n)
            th, V = third_order(Z[e], [(s, B[e], B[e] * (bh - Y)[e], B[e] * p[e] - 1, (Z[tr] * B[tr][:, None]).T @ Z[tr] / tr.sum()) for s, B, bh, p, _, _ in L])
            T.append(th); S.append(V**.5); k = Z.shape[1]
        if Z is None: out.append((0, 0, 0, 0, cover, 1, 0)); continue
        rej = abs(np.mean(T)) > .75 * se + z * np.mean(S); null = size * t <= .75 * se
        out.append((abs(T[0]) > .75 * se + z * S[0], rej, null, rej and null, cover, 0, rej and guard, k))
    return [o + (0,) * (8 - len(o)) for o in out]

if __name__ == "__main__":
    cells = [eval(c) for c in sys.argv[1:]]
    with ProcessPoolExecutor(4) as pool:
        for c in cells:
            R = c[-1]; o = np.array(sum(pool.map(run, [c[:-1] + (R // 4, s) for s in range(4)]), []))
            print(c, "| fold %.4f combined %.4f null holds %.3f both %.4f | oracle 95%% CI covers %.3f | refused %.3f | with guard %.4f | k %.1f" % tuple(o.mean(0)), flush=True)
```

`count.py`

```python
import sys; sys.path.insert(0,"/home/user/cleverly-beta-plans/rows/X133")
import numpy as np; from pilot_dictionary import support, rows_needed
rng=np.random.default_rng(0); n=5000; tr=np.arange(n)<2500; A=(rng.random(n)<.5)*1.; one=np.ones((n,1)); x=rng.random(n)
for c in (0.,1.,.3,.1): print("constant outcome",c,"| count intercept",support(one,tr,[A],2500,np.full(n,c)),"linear column",support((x-x[tr].mean())[:,None],tr,[A],2500,np.full(n,c)),"need",rows_needed(n))
for q in (1,1.5,2,2.5):
  a=[];r=[]
  for s in range(200):
    e=np.exp(q*rng.normal(size=n));e=.1*(e-np.exp(q*q/2))/np.sqrt((np.exp(q*q)-1)*np.exp(q*q)); b=rng.normal(size=n)
    a.append(support(one,tr,[A],2500,b+e));r.append(support(one,tr,[A],2500,e))
  print("log SD",q,"median count of Y",np.median(a).round(),"of the residual",np.median(r).round())
```

`rule4.py`

```python
import sys; sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X133')
import numpy as np, pilot_dictionary as P
rng=np.random.default_rng(0); n=5000; tr=np.arange(n)<2500
X=rng.random((n,5)); O=lambda c:np.eye(3)[c]; c=rng.integers(0,3,n); d=rng.integers(0,3,n)
A=(rng.random(n)<.5)*1.; Y=X[:,0]+rng.normal(size=n)
for nm,Q in (("d5",X),("copy",np.c_[X,X[:,4]]),("2 one-hots",np.c_[X,O(c),O(d)])): print(nm,P.dictionary(Q,tr,[A,1-A],2500,.07,Y).shape[1])
X=rng.random((n,40)); g=1/(1+np.exp(-3*(X[:,39]-.5)));A=(rng.random(n)<g)*1.;Y=rng.normal(size=n)
Z=P.dictionary(X,tr,[A,1-A],500,.07,Y); print("40 covariates: k",Z.shape[1],"best corr with last",abs(np.corrcoef(Z[:,1:].T,X[:,39])[-1,:-1]).max().round(2))
A=(rng.random(n)<.5)*1.
for K,N in ((10,1500),(10,2500),(5,900)):
    x=rng.random((N,3));a=(rng.random(N)<.5)*1.;t=np.arange(N)>=N//K
    print("n",N,"K",K,"m",round(min(a[t].mean(),1-a[t].mean())*N/K,1),"refuses",P.dictionary(x,t,[a,1-a],N//K,.07,rng.normal(size=N)) is None)
P.CELLS.update({f"2 events, error {e}":(P.few_events(2/937.5,tp=e),5000,2,4000) for e in (2.,8.)})
for e in (2.,8.):
    o=np.array(P.run((f"2 events, error {e}",0,2000,1)));print("no check, 2 events per fold, error",e,"fold",o[:,0].mean(),"combined",o[:,1].mean())
```

`rank.py`

```python
import sys; sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X133')
import numpy as np, pilot_dictionary as P
tr=np.arange(5000)<2500; n=5000
for slope in (1,3,6):
    r=[]
    for s in range(20):
        rng=np.random.default_rng(s); X=rng.random((n,40));g=1/(1+np.exp(-slope*(X[:,39]-.5)));A=(rng.random(n)<g)*1.;Y=rng.normal(size=n)
        for lim in (.07,9.):   # 9 = leverage limit off, step 1 and the ranking on
            Z=P.dictionary(X,tr,[A,1-A],500,lim,Y); r.append(Z.shape[1]>1 and abs(np.corrcoef(Z[:,1:].T,X[:,39])[-1,:-1]).max()>.99)
    print("slope",slope,"last covariate kept: shipped rule",np.mean(r[::2]),"leverage step off",np.mean(r[1::2]))
```

`basis4.py`

```python
import sys; sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X133')
import numpy as np, pilot_dictionary as P
# both counts of step 1 on L3's and L4's user basis, W1-only propensity as rev 4 writes it, normal noise SD 1
for name,c,miss,n,R in (("L3",1.69,0,5000,2000),("L4",.81,.25,5000,2000),("L3",1.69,0,50000,100)):
    rng=np.random.default_rng(3);rows=[];both=[]
    for _ in range(R):
        X=rng.random((n,3));C=X-.5;g=1/(1+np.exp(-c*C[:,0]));h=np.sqrt(12)*C[:,0]
        M=rng.random(n)>=miss;A=rng.random(n)<g;Y=C[:,0]+C[:,1]+rng.normal(size=n)
        t=(.75*2.1/np.sqrt(n)/.5/(1-miss))**.5;gh=1/(1/g+t*h);f=1/(1-gh)-1/(1-g)
        F=np.c_[np.ones(n),np.sqrt(12)*C,f/f.std()];tr=np.arange(n)<n//2;arms=[(A&M)*1.,(~A&M)*1.]
        rows.append(P.support(F,tr,arms,n//2));both.append(P.support(F,tr,arms,n//2,Y))
    need=P.rows_needed(n);rows,both=np.array(rows),np.array(both)
    print(name,"n",n,"need",round(need),"| rows count min",rows.min().round(),"| both counts min/median",both.min().round(),np.median(both).round(),"| draws where one fold raises",np.mean(both<need))
```

## Remediation in rev 5

| finding | outcome |
| --- | --- |
| 1, blocker | adopted, both routes. Step 1 counts the residual of a training-row regression of `Y` on the covariates; every linear cost and prevalent law of this review with noise log SD 2 or more, or few events, now refuses. New laws with a curved signal (2a.3) showed that this alone is not enough: up to 0.42. Step 5, the veto on out-of-fold residuals pooled over the folds, takes them to 0 to 0.002. Power is unchanged. 2.4 withdraws 0.0033 as a guide to the hardest input; refusal text, 2a.3, W13, docs row changed. No remainder above 0.05 is known |
| 2, major | adopted: cells L7 (two events, propensity error 8) and L8 (curved cost law), and M2 and M3, which require the same fits to reject above 0.05 with the check off. The sentence about L6 is corrected |
| 3, minor | adopted: step 4 demotes the least associated covariate first. With 40 covariates the treatment's driver is now kept in 20 of 20 draws at each slope, and power on the pilot's laws does not fall |
| 4, minor | adopted: the 15-row refusal is gone; the limit of 100 (178 at 50,000) is stated in section 1; step 4, 2a.2, 2a.3 and W9 follow |
| 5, minor | adopted, and wider than reported: a level without an event also passed on rounding residuals, which gave 0.021 to 0.023 on the two-event law and 0.0005 once fixed. `pilot_dictionary.py reviewed` runs review 3's laws |
| L3 and L4 | `b` is written down; the design test reads both counts |
