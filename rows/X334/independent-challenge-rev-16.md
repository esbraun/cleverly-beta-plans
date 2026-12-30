# Stop | X334 rev 16

**4 blockers · 2 major · 2 minor**

Verified both HEADs with git rev-parse. tmle d68f6ab26cbd288c25bdb884354463b739e87d5e, plans be19e73c2fe871236ce4f2aa63b9a733d879909a. Plan locations below are relative to rows/X334. Library locations are relative to tmle. Rev 16 is simulated.

## Blocker 1 | The threshold failed its own acceptance rule
§§2, 2a.3, 7, 9, plan.md:125–129,310–345,606–610,630. High confidence.

The original prospective fallback was F=1 (evidence/flag_search.py:8–19), never a passing value. At 1 the later fix log gives .8891 minimum conditional coverage and 46.42% flagged on average. The first grid rejected every choice, including two laws below .92 at 1.3. The second rule moves the minimum from 10% retained to 50% and changes 5% to 7% for the smallest groups, extending that joint cap to all laws. A reasonable separate measure of population harm, but it changes the claim after seeing the failures. If u is retention and c conditional coverage, the joint miss probability is u(1-c). At u=.10 the new cap permits c=.30. Flagging more misses can indeed hide them from that statistic (line 315). Failure at several F does not imply equal risk or impossibility for every decision rule.

Even that relaxed rule failed prospectively. evidence/flag-test.log:1–3 gives .9087 versus .92 and .0912 versus .07, with 17/20773 below .93, eight below .92, minimum .8818. The latter frequency clauses pass. The header, test section, proposed docs and open question disclose failure clearly. The label and study promotion at lines 121 and 546 still assume acceptance. Frequencies over chosen grids (including symmetry repeats on fix), after excluding laws with <80% usable and small retained fractions for conditional summaries, are not probabilities for a user's law. The test pools existing experimental routes too. The log alone cannot establish the attribution to ≤15 rows or the count of four breaches (script header says three). The .945 fraction isn't a column of the supplied log. No basis to certify 1.05 on the reused test.

Smallest immediate fix is to withhold the multi-node support claim pending prospective validation. Keep F only as a diagnostic. Predeclare a conditional floor with uncertainty, lost-fit handling, actual supported strata, tails and a useful retention target. Test on independent streams. See simulations below.

## Blocker 2 | A clean common node changes inference and selects severe one-sided errors
§§2, 2a.3, 3.7, 7, plan.md:120–131,220–232,277,412,606–608. High confidence for the rule. No claim of an existing support classification for these synthetic records.

Balanced randomized trial, J levels each m times. First half has risk q, second half 1−q. Plans put mass .8 vs .2 uniformly on first half, remainder uniformly on second. Fit pooled level means. Prepend a common fair coin randomized within each level, with no effect or interaction. The common ratio is one and its residual and gap are zero. Dropping it preserves the target .6(2q−1), curve, groups and T exactly. A constant leading node with chance one has the same algebra. This refutes the inference at line 277 about one difference implying no change. A shared node in general can alter weights, so counting differing nodes alone also fails.

E counts minority outcomes. Each curve term is 1.2 times its centered minority indicator. Each constant level adds (1.2/J times q_bound/z)^2, all others zero. More minority events reduce empty levels and raise V. The flag thus preferentially retains high estimates. At 50 levels of 100 with 55 expected minority outcomes, 10.53% retained, coverage .85869 ± .00480 Monte Carlo SE, all .14131 misses below the lower endpoint, +1.513 SD shift. Joint miss .01488 passes even the original 5% cap. At 25 per level the shift is +1.862 and coverage .73207. Mirroring reverses the misses. Even 100 per level can fail. The few-rows explanation in §7 is inadequate. With one node the 50×100 law still costs 1.441 times bare length while plain normal covers .945. With 20×50 and risk .1 the flag never fires. These are designed stresses and a comparator, not prevalence estimates.

Smallest numerical repair tried here is keeping T on the retained fits too, giving .96638 conditional at 50×100 but only .92443 at 50×25. Collapse truly inert prefixes for invariance. Avoid outcome-selected support. Universal experimental status for affected contrasts leaves A's numbers and zero supported fits, resolving the claim only. B leaves the conditional failure unchanged. Linear interpolation of SE multipliers across [1.1,1.5] improves conditional coverage to .92118 at 50×100, still .82954 at 50×25. No general fix proved.

Output key for trial.py and binary.py below, after input and shift where present. Usable fits, unflagged count, flagged share, conditional coverage, its MCSE, truth below and above among retained, all-fit coverage A, rev 15, normal, B, smooth, then smooth and rev 15 on A's retained subset, mean SE factors A, rev 15, smooth, and share within .01 of 1.3. MCSE for any all-fit fraction p is sqrt(p(1−p)/usable). Multipliers are also length ratios to bare skew here. The script verifies both node counts with actual rev 15 estimate objects on first and extreme draws of each law. The 50,000 per law use the equivalent sufficient statistics.
**trial.py**

```python
import numpy as np
from scipy.stats import t
from cleverly.inference._hidden import Node,Population,PolicyRecord
from cleverly.inference.influence import ParameterEstimate as PE
Z=1.959963984540054
def check(count,m,f,z,c,q):
    J=len(count);n=J*m;i=np.arange(n);a=i//m
    y=np.where(a<J//2,i%m<count[a],i%m>=count[a]).astype(float)
    p=np.where(np.arange(J)<J//2,count/m,1-count/m)
    rep=lambda x:np.broadcast_to(x,(n,len(x)))
    g=rep(np.ones(J)/J);coin=rep([.5,.5])
    last=Node(a,g,g,i>=0);first=Node(i%2,coin,coin,i>=0)
    for nodes in [(last,),(first,last)]:
        pop=Population(i,np.ones(n),y,(len(nodes),None),nodes)
        def arm(k):
            b=np.where(np.arange(J)<J//2,1+.6*k,1-.6*k)/J
            h=b@p;d=J*b[a]*(y-p[a])
            rec=PolicyRecord(pop,(coin,rep(b))[-len(nodes):],
                (rep([h,h]),rep(p))[-len(nodes):],(i*0.,y-p[a])[-len(nodes):])
            return PE(str(k),h,d,d@d/n**2,n,n,scale='level',bounds=(0.,1.),_record=rec)
        l,r=arm(1),arm(-1);d=l.influence_curve-r.influence_curve
        e=PE('delta',l.psi-r.psi,d,d@d/n**2,n,n,bounds=(-1.,1.),components=(l,r))
        se=np.sqrt(e.variance);truth=.6*(2*q-1)
        assert e.interval_scale=='skew_t'
        assert np.allclose([e.std_error/se,(e.psi-truth)/se,abs(e.psi-e.ci[int(z<0)])/e.std_error],[f,z,c],rtol=1e-8)
def show(f,z,c):
    U=f<=1.3*(1+1e-9);A=np.where(U,1,f)
    smooth=1+(f-1)*np.clip((f-1.1)/.4,0,1)
    hit=lambda m:abs(z)<=c*m
    p=hit(1)[U].mean()
    print(len(f),U.sum(),*(round(float(i),5) for i in
      [1-U.mean(),p,np.sqrt(p*(1-p)/U.sum()),(z[U]>c[U]).mean(),(z[U]<-c[U]).mean(),
       hit(A).mean(),hit(f).mean(),(abs(z)<=Z).mean(),hit(1).mean(),hit(smooth).mean(),
       hit(smooth)[U].mean(),hit(f)[U].mean(),A.mean(),f.mean(),smooth.mean(),
       (abs(f-1.3)<.01).mean()]))
if __name__=='__main__':
 for J,m,q in [(50,100,.011),(40,100,.01),(30,100,.01),(20,100,.0115),(50,25,.04),(20,50,.1)]:
    seed=[6172026,J,m];n=m*J
    E=np.random.default_rng(seed).binomial(m,q,(50000,J));p=E/m
    s,u,v=[(E*(1-p)**j+(m-E)*(-p)**j).sum(1) for j in (2,3,4)]
    z=(E.sum(1)-n*q)/np.sqrt(s)
    empty=((E==0)|(E==m)).sum(1)
    crit=t.ppf(.975,np.maximum(5,2/np.maximum(v/s**2-1/(n-m*empty),1e-12)))
    c=crit+np.maximum(0,-np.sign(z)*u/(6*s**1.5)*(2*Z**2+1))
    f=np.sqrt(1+empty*((1-.025**(1/m))*m/Z)**2/s)
    for j in [0,np.argmin(f),np.argmax(f)]:check(E[j],m,f[j],z[j],c[j],q)
    print(J,m,q,'shift',round((E.sum(1)[f<=1.3000000013].mean()-n*q)/np.sqrt(n*q*(1-q)),4))
    show(f,z,c)
```

**trial.out**

```text
50 100 0.011 shift 1.5133
50000 5265 0.8947 0.85869 0.0048 0.14131 0.0 0.9849 0.99624 0.94502 0.96238 0.99138 0.92118 0.96638 1.41322 1.44059 1.36946 0.03772
40 100 0.01 shift 1.8402
50000 2378 0.95244 0.78133 0.00848 0.21867 0.0 0.98958 0.99732 0.94642 0.9594 0.99334 0.86754 0.94407 1.50994 1.52224 1.4799 0.02148
30 100 0.01 shift 1.6766
50000 3647 0.92706 0.83192 0.00619 0.16808 0.0 0.98774 0.9975 0.93406 0.9664 0.99302 0.90513 0.96573 1.50979 1.52798 1.48244 0.02236
20 100 0.0115 shift 1.075
50000 13684 0.72632 0.95586 0.00176 0.04414 0.0 0.98792 0.995 0.93702 0.96222 0.98982 0.9628 0.98173 1.3596 1.41935 1.33681 0.04446
50 25 0.04 shift 1.8623
50000 2329 0.95342 0.73207 0.00918 0.26793 0.0 0.98728 0.99624 0.93892 0.95318 0.9909 0.82954 0.92443 1.47954 1.49185 1.44285 0.02052
20 50 0.1 shift -0.0072
50000 50000 0.0 0.95648 0.00091 0.01884 0.02468 0.95648 0.95698 0.94012 0.95648 0.95648 0.95648 0.95698 1.0 1.00199 1.0 0.0
```


### Further evidence for blockers 1 and 2 | Binary path search

Same column key as trial.py, prefixed with the zero-based law number. Discovery varied sample size, overlap, risk, agreement and levels. This confirmation uses new streams, known mechanism, saturated path means, binary treatments, and the directly imported nodes_search.parts of flag_search.py. We require every path occupied and positive curve variance as in the search for these fully stochastic laws. All-fit coverage means all usable fits. To count every omission as a miss multiply by usable/30000. The df uses carrying rows per src/cleverly/inference/influence.py:2859–2868,1782–1829. This is an idealized search, not a package label or a simulation of nuisance learning.

Rows 0–3 all retain a majority yet miss .88. In row 0 only two expected rows follow 11. The gap is at node 1, with node 2 shared. For a singleton on 11 the full-weight cut sees only one realized weight, and the residual on that path is zero. A loses 4.39 percentage points overall versus rev 15. Conditional coverage .80064 ± .00294, versus .86216 keeping T. Even rev 15 is weak. Reversing risk (rows 2–3) reverses tail imbalance within noise. Rows 4 and 7 give ordinary two- and four-node comparisons. Rows 5–6 use the plan's half_a and none_a path laws, with exact cell regressions instead of fitted noise covariates. At half_a form B drops coverage to .81613, and at none_a A covers .97130 while the mean factor falls from 1.178 to 1.100. The .34 vs pilot .43 flag share on half_a is not an estimate of a package discrepancy. Universal experimental labeling retains A's coverage with no supported subset. Neither smoothing nor reverting to rev 15 guarantees adequate coverage.
**binary.py**

```python
import sys
sys.path.append('plans/rows/X334/evidence')
import flag_search as fs
import numpy as np
from scipy.stats import t
def run(n,g,a,b,q,R,seed):
    K,P,pr,prod=fs.ns.setup(g,a,b)
    G=prod(g,0,K);w=prod(a,0,K)-prod(b,0,K);d=w/G
    rng=np.random.default_rng(seed)
    N=rng.multinomial(n,G,R);N=N[(N>0).all(1)]
    E=rng.binomial(N,q);m=E/N
    s,u,v=[((E*(1-m)**j+(N-E)*(-m)**j)*d**j).sum(1) for j in (2,3,4)]
    ok=s>1e-14
    T=fs.ns.parts(n,g,a,b,N*1.,E*1.)[2][ok]
    s,u,v=s[ok],u[ok],v[ok]
    f=np.sqrt(1+n*n*T/s)
    z=((m[ok]-q)*w).sum(1)*n/np.sqrt(s)
    crit=t.ppf(.975,np.maximum(5,2/np.maximum(v/s**2-1/((N*((E>0)&(E<N)&(d!=0))).sum(1)[ok]),1e-12)))
    side=crit+np.maximum(0,-np.sign(z)*u/(6*s**1.5)*(2*1.959964**2+1))
    return f,z,side
from trial import show
from flag_cells import LAWS
for i,(n,g,a,b,q) in enumerate([
 (2000,[.05,.02],[.9,.15],[.3,.15],[.2,.2,.15,.5]),
 (1000,[.1,.03],[.9,.18],[.3,.18],[.2,.2,.15,.5]),
 (2000,[.05,.03],[.9,.18],[.3,.18],[.2,.2,.15,.5]),
 (2000,[.05,.03],[.9,.18],[.3,.18],[.8,.8,.85,.5]),
 (2000,[.5,.5],[.9,.18],[.3,.18],[.2,.2,.15,.5]),
 (3000,*LAWS['half_a']),(3000,*LAWS['none_a']),
 (4000,[.5]*4,[.8,.7,.6,.5],[.2,.3,.4,.5],[.2,.4]*8)]):
    print(i,end=' ')
    show(*run(n,g,a,b,q,30000,81541+i))
```

**binary.out**

```text
0 25987 18529 0.28699 0.80064 0.00294 0.12904 0.07032 0.82276 0.86663 0.66272 0.69454 0.83126 0.81591 0.86216 1.29027 1.33083 1.29384 0.00812
1 28481 22499 0.21003 0.86239 0.0023 0.07365 0.06396 0.85425 0.85738 0.72719 0.74404 0.85362 0.86262 0.86635 1.17054 1.17698 1.16928 0.00063
2 28557 22562 0.20993 0.85037 0.00237 0.08257 0.06706 0.84855 0.85268 0.70477 0.72245 0.84883 0.8509 0.8556 1.1896 1.19645 1.18931 0.00158
3 28547 22524 0.21099 0.85256 0.00236 0.06655 0.08089 0.84923 0.8534 0.70519 0.72263 0.84951 0.85313 0.85784 1.19091 1.19763 1.19058 0.00105
4 30000 30000 0.0 0.94917 0.00127 0.0249 0.02593 0.94917 0.94917 0.94887 0.94917 0.94917 0.94917 0.94917 1.0 1.0 1.0 0.0
5 30000 19693 0.34357 0.99939 0.00018 0.0 0.00061 0.9996 0.9996 0.79883 0.81613 0.9996 0.99939 0.99939 1.9971 1.99818 1.9971 0.0
6 30000 22188 0.2604 0.96503 0.00123 0.01627 0.0187 0.9713 0.98183 0.94893 0.9584 0.97237 0.96971 0.97927 1.10041 1.178 1.0889 0.02537
7 30000 30000 0.0 0.94787 0.00128 0.02667 0.02547 0.94787 0.94787 0.9477 0.94787 0.94787 0.94787 0.94787 1.0 1.0 1.0 0.0
```


### Package check for blocker 2 | One node can have the registered excess
§2, plan.md:116–123,292. High confidence. One treatment, 1,000 rows. In the first 3% of a uniform baseline, chance of treatment .2 and either risk .01, elsewhere .5 and .15. Compare always treat to treating above the 9.5th percentile of the population, with fitted main-effects logistic learners. Null effect. The code below reuses tests/studies/correlated_contrast_interval.py:175–185,201–213,262–283 for its frame and fit. Rev 16 and 15 are identical here.

All 1,250 supply inference, 1,132 supported. Among them the mean ratio to bare is 1.4098, 58.83% above 1.3, coverage .9938 vs normal .9435 and bare skew .9629. Mean length is 1.5422 times normal. SE/SD 1.3503 vs .9778. Repeating at 12.5% with different draws gives a smaller excess, and with constant .15 risk it declines further. This establishes the cost under the label, not a reason to remove protection indiscriminately. It is a false positive for excess-width prevention even though at some sparse laws T is needed. The least disruptive disclosure is to show the enlargement on one node too. Any support change needs its own evidence.

Run each script with argument 1250. After risk and supported count, output gives supported fraction within that filter, mean factor, share over threshold, coverage rev 15, normal, bare skew, length over normal, then SE/SD with and without T.
**point95.py**

```python
import warnings,sys
warnings.filterwarnings('ignore')
import numpy as np
from dataclasses import replace
from tests.studies import correlated_contrast_interval as c
for q in [.01]:
    rows=[]
    for j in range(int(sys.argv[1])):
        rng=np.random.default_rng([77411,j])
        d,_,_,cov,_,g,_,known=c._point('two_ways',rng,1000)
        d['S']=(d.X<.03).astype(int)
        d['g1']=np.where(d.S,.2,.5);d['g0']=1-d.g1
        d.A=rng.binomial(1,d.g1);d.Y=rng.binomial(1,np.where(d.S,q,.15))
        d.X=(d.X>.095).astype(int)
        rule=c.Rule(lambda h:(np.asarray(h['X'])>.8).astype(float),name='rule',rule_kind='known')
        e,t=c._fit_point(d,0,None,['X','S'],c._logistic(),g,dict(interventions=[c.Static(1),rule]),{})
        if not e.supplies_inference:continue

        b=replace(e);object.__setattr__(b,'_added',0.)
        f=e.std_error/b.std_error
        hit=lambda x:x.ci[0]<=0<=x.ci[1]
        rows.append([e.support.label=='supported',f,f>1.3000000013,hit(e),abs(e.psi)<=1.959964*b.std_error,hit(b),np.ptp(e.ci)/(3.919928*b.std_error),e.std_error,b.std_error,e.psi])
    x=np.array(rows);print('eligible',len(x));x=x[x[:,0]==1];print(q,len(x),np.round(x[:,:7].mean(0),4),'SE/SD built,bare',np.round(x[:,7:9].mean(0)/x[:,9].std(ddof=1),4))
```

**point95.out**

```text
eligible 1250
0.01 1132 [1.     1.4098 0.5883 0.9938 0.9435 0.9629 1.5422] SE/SD built,bare [1.3503 0.9778]
```

**point.py**

```python
import warnings,sys
warnings.filterwarnings('ignore')
import numpy as np
from dataclasses import replace
from tests.studies import correlated_contrast_interval as c
for q in [.01,.15]:
    rows=[]
    for j in range(int(sys.argv[1])):
        rng=np.random.default_rng([66411,j])
        d,_,_,cov,_,g,_,known=c._point('two_ways',rng,1000)
        d['S']=(d.X<.03).astype(int)
        d['g1']=np.where(d.S,.2,.5);d['g0']=1-d.g1
        d.A=rng.binomial(1,d.g1);d.Y=rng.binomial(1,np.where(d.S,q,.15))
        d.X=(d.X>.125).astype(int)
        rule=c.Rule(lambda h:(np.asarray(h['X'])>.8).astype(float),name='rule',rule_kind='known')
        e,t=c._fit_point(d,0,None,['X','S'],c._logistic(),g,dict(interventions=[c.Static(1),rule]),{})
        if not e.supplies_inference:continue

        b=replace(e);object.__setattr__(b,'_added',0.)
        f=e.std_error/b.std_error
        hit=lambda x:x.ci[0]<=0<=x.ci[1]
        rows.append([e.support.label=='supported',f,f>1.3000000013,hit(e),abs(e.psi)<=1.959964*b.std_error,hit(b),np.ptp(e.ci)/(3.919928*b.std_error),e.std_error,b.std_error,e.psi])
    x=np.array(rows);print('eligible',len(x));x=x[x[:,0]==1];print(q,len(x),np.round(x[:,:7].mean(0),4),'SE/SD built,bare',np.round(x[:,7:9].mean(0)/x[:,9].std(ddof=1),4))
```

**point.out**

```text
eligible 1250
0.01 1128 [1.     1.2455 0.3395 0.9858 0.9521 0.9583 1.3219] SE/SD built,bare [1.2382 1.0061]
eligible 1250
0.15 1128 [1.     1.0998 0.1498 0.9725 0.9433 0.9512 1.1811] SE/SD built,bare [1.0659 0.9817]
```


## Blocker 3 | Repeated fits can raise instead of returning a median
§§2a.2, 3.7, 4, plan.md:186,412–416,442. High confidence under the proposed per-split stamp.

src/cleverly/longitudinal/estimator.py:9531 calls median_estimates. Equal inference status bypasses status reconciliation (inference/influence.py:5760–5765). Support equality is checked before discarding components at 6026–6032. Simulating just the proposed support change on real two-repeat fits gives 5/80 failures across two contrasts on 40 independent datasets. One failure aborts the fit. Example seed 73103 has factors 1.2175 and 1.347. The median uses part.variance, excluding _added, even if every split was widened. Don't propagate a reason claiming that this median was widened. Both the adjusted median normal comparator and a descriptive plain normal comparator on the central curve are included. The central curve alone omits split displacement. All 80 medians existed before, with .9375 coverage.

Smallest fix tested is to combine the original supports first, then mark a median with any flagged split experimental with a distinct reason. Zero failures, .9375 coverage, 68.75% so marked. Retain the existing equality check for all other reasons. For learned means the intended once-only decision is sound but needs an explicit deferral in construction. src/cleverly/interventions/learned.py:1880–1904 allows differing support only for indistinguishable policies. Unconditional stamping in __post_init__ would be too early. Test mixed medians and means through their builders and on replay.
**repeatcurve.py**

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np
from dataclasses import replace
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly.inference.influence import median_estimates,with_precedent_status
from cleverly._support import experimental_for
rows=[]
for i in range(40):
    d,truth=h.draw_from_seed('multinode',2000,73100+i)
    fit=h.LTMLE(h.regimens(),reference=h.REFERENCE,n_folds=2,repeats=2,simultaneous=False,
      survival_model='hazard',targeting=h.ALGORITHM,tol=h.TOL,random_state=0,
      **h.learners('both_correct')).fit(d,**h.law.LAW.columns())
    for label in ['policy','rule']:
        name=h.contrast_name(label,3)
        parts=[r.estimates[name] for r in fit.repeats]
        def merge(xs):
            return median_estimates(with_precedent_status([{name:x} for x in xs]))[name]
        med=merge(parts);flags=[];changed=[]
        for e in parts:
            flag=e.std_error>1.3000000013*np.sqrt(e.variance)
            flags.append(flag)
            changed.append(replace(e,support=experimental_for(e.support,'Flagged.')) if flag else e)
        failed=False
        try:merge(changed)
        except ValueError as err:
            assert 'different support records' in str(err)
            if not any(x[0] for x in rows):print(i,label,[round(float(e.std_error/np.sqrt(e.variance)),4) for e in parts],err)
            failed=True
        fixed=replace(med,support=experimental_for(med.support,'Flagged split.')) if any(flags) else med
        t=truth[name];hit=lambda x:x.ci[0]<=t<=x.ci[1]
        rows.append([failed,any(flags),all(flags),hit(med),abs(t-med.psi)<=1.959964*med.std_error,hit(fixed),fixed._added>0,abs(t-med.psi)<=1.959964*np.std(med.influence_curve,ddof=1)/np.sqrt(med.n)])
print('mixed failures, any, both, rev15 median, normal adjusted, fixed, median has T, normal curve')
print(len(rows),np.mean(rows,0))
```

**repeatcurve.out**

```text
3 policy [1.2175, 1.347] ate_regimen[policy vs never @ t=3] carries different support records across repeats; a median over draws estimates one configuration, and combining two would label the median with one draw's evidence
mixed failures, any, both, rev15 median, normal adjusted, fixed, median has T, normal curve
80 [0.0625 0.6875 0.625  0.9375 0.9375 0.9375 0.     0.9375]
```


## Blocker 4 | Gates can pass while the displayed inference fails
§§2a.4, 5, 7, plan.md:367–368,452–464,535–548,568,605–611. High confidence.

A constructive mutation works on ANY passing run of the two studies. Leave the first row, its controls and all unflagged intervals unchanged. Multiply the positive added SE contribution on already flagged contrasts by 100 and preserve their reason. Every reported interval still covering before covers after, the band critical value uses curves, flag share and conditional rows are identical. Even verifying the exact formula can be evaded by a faulty bound inflated only on those cuts. No gate can see arbitrarily bad excess length. Conversely always-off on the hazard study returns the passing bare row three times and no mismatches, if all bare rows pass and counts suffice. The flag/part/reason equivalence checks consistency, not correctness. The special half_hidden and none_hidden controls can catch global omission and broad inflation, not these route-specific faults.

Example counts, no losses, all ancillary controls and other rows held at passing values. Take 15,600 estimates with bare SE/SD 1, 14,820 bare hits and 5,850 retained with 5,460 hits. Widening 390 misses yields 15,210 reported hits. Exact lower ends exceed .92. All 390 retained misses may be on one side (6.67%). If 1,950 retained are actually supported, including those misses, and 3,900 experimental for another reason all cover, supported coverage is .80. Even without such mixing, put all 780 misses of a bare band among the 5,850 bands with no flagged member. Both unconditional band rows cover .95 and pass, but supported joint coverage is .8667. The pointwise joint control can still fail as required. This is a logical witness, not estimated prevalence. §5 omits the band conditional on support and equates unflagged with supported despite lines 527,547. Gate both populations separately wherever a claim is made.

The old hazard verdict used actual inference (tests/studies/evidence/properties.py:547–566, property_verdicts.py:1524–1542,972–980), including the ratio, coverage ceiling and efficiency. MTP's option used reported SE and symmetric z limits (tests/studies/mtp_policy_variance_properties.py:401–463,742–757), including nominal coverage on tau5. Keep its old z control distinct from bare skew, or even the coverage statistic changes. Preserve its nominal clause explicitly. The published upper calibration screens no longer constrain what users see. Line 535 discloses the switch but “no gate ... removed” overstates equivalence. The exception for these two after seeing red is material given line 568.

Independent package pilot below, same law, separate draws. For rule, A reports SE/SD 1.321 vs rev 15 1.379 vs bare .992, A length 1.392 times normal. Conditional shift +.447 SD and 4/93 misses all below, compared with the plan's .041/0. Policy +.414 SD, 3/148 and 1/148. One retained comparison of each kind was already experimental. Among those actually supported the shifts are +.463 and +.420 SD, coverage .957 and .973. Compare plan.md:539–544, cross-fit .021/0, pricing .008/.008 and 0/.007. Selection is directional in some laws, not a universal sign or equal-tail guarantee. Do not read directional evidence, a one-sided test, or an unbiased selected point from that label. Show actual status, multiplier, threshold proximity, reason, conditional bias and both tails. No per-study prevalence extrapolation from these pilots.

Smallest study fix tested is to keep the old reported-SE screen alongside the estimator diagnostic. It identifies both pilot ratios above 1.07. Predeclare an upper length or retention limit per relevant law, enforce exact parts with an independent oracle, and score actual supported individual and joint outputs, including adequate counts. If those fail, withdraw that claim. Unconditional coverage alone cannot license it.

At fixed V the operational threshold is T/V > .69000000338 approximately. For an unadjusted symmetric example, estimate .022, SE .010, large df and zero acceleration, just below gives [.0024,.0416], just above [−.00348,.04748], flipping rejection and status. With fixed fit alpha, rereading levels does not move the flag. In the pilot 23.75% of fits split the two labels by the flag, 61.67% had at least one flag in this pair. One flagged member downgrades the band, leaves the other pointwise results alone and cannot lower their critical value. A smooth SE removes the length jump but keeps the selection if labels still switch.

The script reads h.csv generated by the exact command in its first line, with the supplied evidence/flag_probe.py:20–32 (root 3340016). That pilot filters withheld outcomes. These 240 draws returned all nine contrasts. The final CP calculations also show standalone gate examples and power.
**hazard2.py**

```python
# h.csv from evidence/flag_probe.py run scratch/h.csv hazard/multinode/2000 240 80000
import numpy as np,pandas as pd
from scipy.stats import beta,binom
d=pd.read_csv('scratch/h.csv')
assert len(d)==2160
flags=[]
for label in ['rule','policy']:
    x=d[d.name.str.contains(label+' vs never @ t=3')].reset_index(drop=True)
    err=x.estimate-x.truth;sd=err.std();f=x.se_built/x.se
    u=f<=1.3000000013;flags.append(~u);A=np.where(u,1,f)
    print('actual supported among retained',sum(u & x.label.eq('supported')));y=err[u];s=x.se[u];r=abs(err)/x.se
    print(label,len(x),'retained',u.sum(),'flag,near,shift,SE/SD,SE/RMSE,below,above')
    print(np.round([1-u.mean(),(abs(f-1.3)<.01).mean(),y.mean()/sd,s.mean()/y.std(),s.mean()/np.sqrt((y*y).mean()),x.low[u].mean(),x.high[u].mean()],4))
    v=u & x.label.eq('supported');smooth=1+(f-1)*np.clip((f-1.1)/.4,0,1)
    print('supported shift,below,above,coverage, smooth SE/SD all',np.round([err[v].mean()/sd,x.low[v].mean(),x.high[v].mean(),x.bare[v].mean(),(smooth*x.se).mean()/sd],4))
    print('A,15,normal,B,U, A SE/SD,15 SE/SD,B SE/SD, A length/Wald')
    print(np.round([np.where(u,x.bare,x.built).mean(),x.built.mean(),(r<=1.959964).mean(),x.bare.mean(),x.bare[u].mean(),(x.se*A).mean()/sd,x.se_built.mean()/sd,x.se.mean()/sd,(x.length*A/(3.919928*x.se)).mean()],4))
    print('closest each side rep,factor,bare length,A length')
    for side in [u,~u]:
        j=abs(f[side]-1.3).idxmin()
        print(x.rep[j],round(f[j],6),round(x.length[j],6),round(x.length[j]*A[j],6))
print('mixed, either',np.mean(flags[0]!=flags[1]),np.mean(flags[0]|flags[1]))
lo=lambda k,n:beta.ppf(.005,k,n-k+1)
for k,n in [(14820,15600),(15288,15600),(5460,5850),(2106,2250)]:
    print(k,n,round(lo(k,n),5))
for n in [400,888,1344,5772,15600]:
    k=next(k for k in range(int(.92*n),n+1) if lo(k,n)>=.92)
    print(n,k,'power at .959, .95, .94',np.round(binom.sf(k-1,n,[.959,.95,.94]),6))
print('primary pass averaging random count')
u=np.arange(400,1350);k=binom.ppf(.995,u,.92)+1
print(sum(binom.pmf(u,2400,.37)*binom.sf(k-1,u,.959)))
```

**hazard2.out**

```text
actual supported among retained 92
rule 240 retained 93 flag,near,shift,SE/SD,SE/RMSE,below,above
[0.6125 0.0292 0.4468 1.1107 1.0116 0.043  0.    ]
supported shift,below,above,coverage, smooth SE/SD all [0.4625 0.0435 0.     0.9565 1.307 ]
A,15,normal,B,U, A SE/SD,15 SE/SD,B SE/SD, A length/Wald
[0.9792 0.9833 0.9542 0.9583 0.957  1.3211 1.3787 0.9922 1.3918]
closest each side rep,factor,bare length,A length
80209 1.299404 0.082265 0.082265
80079 1.303417 0.08915 0.1162
actual supported among retained 147
policy 240 retained 148 flag,near,shift,SE/SD,SE/RMSE,below,above
[0.3833 0.0167 0.4141 1.1652 1.0692 0.0203 0.0068]
supported shift,below,above,coverage, smooth SE/SD all [0.4203 0.0204 0.0068 0.9728 1.2048]
A,15,normal,B,U, A SE/SD,15 SE/SD,B SE/SD, A length/Wald
[0.9833 0.9875 0.95   0.9583 0.973  1.2052 1.271  1.0241 1.2915]
closest each side rep,factor,bare length,A length
80106 1.299313 0.05516 0.05516
80228 1.301001 0.045492 0.059185
mixed, either 0.2375 0.6166666666666667
14820 15600 0.94533
15288 15600 0.97693
5460 5850 0.92449
2106 2250 0.92154
400 382 power at .959, .95, .94 [0.711314 0.377067 0.120721]
888 838 power at .959, .95, .94 [0.988751 0.827047 0.35379 ]
1344 1262 power at .959, .95, .94 [0.999799 0.96926  0.590827]
5772 5364 power at .959, .95, .94 [1.       1.       0.999616]
15600 14439 power at .959, .95, .94 [1. 1. 1.]
primary pass averaging random count
0.9887504023733836
```


## Major 1 | Reloading a support reason on a different bound can describe an increase that disappeared
§§2a.2, 3.7, 8, plan.md:193,412–418,618. High confidence for the internal record, medium for user exposure.

src/cleverly/longitudinal/estimator.py:15980–16010,16113–16130 takes fitted support, then replaces components. _support.py:6744–6782 changes truncation and floor text, preserving unrelated reasons. In 59 eligible comparisons from 30 ordinary iterated-mean fits at a .05 lower bound (one withheld), 5 would retain a false increase reason if source flags simply survive. A policy went from 1.3004 to 1.223. Both labels in that example are experimental for potentially different reasons. This applies to a new analysis at another bound and to copying a flagged object into a clean contrast. Fixed sensitivity endpoints are different. The public truncation table here returns points only (estimator.py:16696–16714), so this is a record inconsistency and repeat risk, not evidence of a printed wrong CI there. The targeted hazard version refused replay and was excluded.

Keep pre-flag support separately, inherit the other conditions and derive the new reason once from the replayed records. Zero stale reasons in the same check with unchanged A coverage .9661. Preserve any historically required caution separately. Test both transitions and equal-bound round trips.
**replay.py**

```python
import warnings
warnings.filterwarnings('ignore')
from dataclasses import replace
import numpy as np
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly.longitudinal.estimator import _refit_bound,_with_support_of
from cleverly._support import experimental_for
rows=[]
for i in range(30):
    d,truth=h.draw_from_seed('multinode',2000,86200+i)
    from tests.studies.hazard_time_varying_multinode_properties import iterated_fit;fit=iterated_fit('multinode',d)
    replay=_refit_bound(fit,fit.repeats[0],(.05,1.))
    for label in ['rule','policy']:
        name=h.contrast_name(label,3);a=fit[name];b=replay.estimates[name];t=truth[name]
        if not (a.supplies_inference and b.supplies_inference):continue
        factor=lambda e:e.std_error/np.sqrt(e.variance)
        old,new=[factor(e)>1.3000000013 for e in [a,b]]
        reason='Hidden bound raised SE.'
        tagged=replace(a,support=experimental_for(a.support,reason)) if old else a
        inherit=lambda source:_with_support_of(b,source,few={name:None})
        stamp=lambda e:replace(e,support=experimental_for(e.support,reason)) if new and reason not in e.support.reason else e
        wrong=stamp(inherit(tagged));fixed=stamp(inherit(a))
        stale=(reason in wrong.support.reason)!=new
        if stale and not any(x[2] for x in rows):print(i,label,round(factor(a),4),round(factor(b),4),wrong.support.label,fixed.support.label)
        bare=replace(b);object.__setattr__(bare,'_added',0.)
        hit=lambda e:e.ci[0]<=t<=e.ci[1]
        rows.append([old,new,stale,(reason in fixed.support.reason)!=new,hit(b),abs(t-b.psi)<=1.959964*bare.std_error,hit(b if new else bare)])
print('old,new,stale,fixed stale,15,normal,A before/after label fix',len(rows),np.mean(rows,0))
```

**replay.out**

```text
2 policy 1.3004 1.223 experimental experimental
old,new,stale,fixed stale,15,normal,A before/after label fix 59 [0.49152542 0.40677966 0.08474576 0.         0.96610169 0.91525424
 0.96610169]
```


## Major 2 | The proposed study is internally inconsistent and its success probability is overstated
§§2a.4, 5, plan.md:361–368,456–463,492–501,523–527,548. High confidence on arithmetic, medium on intended precedence.

The generic first row inherits existing gates. For two_stochastic that makes the bare interval both the positive required to pass .92 and the negative required to fail it (tests/studies/correlated_contrast_interval.py:475–483,515–525). Counting losses against the positive and for the control only strengthens the contradiction. Its .688 bare vs 1.000 reported in evidence/simple-forms-study.csv:15 explains the stakes. Line 494 exempts it from the third row only. The half_hidden bare control at .820 would likewise contradict applying the generic two-sided rule at 497. Specify a cell-by-statistic matrix. In these two cells the positive floor must be reported only, bare is a negative control and the retained floor applies only to half_hidden. Keep policy_pair's two-sided checks and explicitly place none_hidden's ceiling and tails. Restrict the flag biconditional to eligible multi-node contrasts, since a positive part at one node deliberately has no flag.

For the two red studies and policy_pair, reported is a superset of bare on each fit. With the same or a stricter bare coverage floor its new lower-bound row is mathematically redundant. For primary gates with a weaker bare floor it can bind, and the negative-control laws can fail it. The retained row can fail independently (e.g. assign all 780 misses to the 5,850 retained in the example above). The 400 count catches all-on where enforced. None_hidden's share ceiling catches overflagging only. The equality check catches inconsistent stamping, not two coordinated mistakes. Add explicit mutation tests per route.

Power from hazard2.py above uses the same central 99% CP convention as tests/studies/mtp_policy_variance_properties.py:912–917. At 888 retained, need 838 hits. At .959 the probability is .988751 and averaging over Binomial(2400,.37) gives .988750. At .95 and .94 with 888 retained it is .827 and .354. A minimum of 400 gives only .377 at .95. The “each over .99” statement does not follow from the printed pilot, and for boundaries only ten pilots are mentioned. Even independent .99 rows need multiplicity accounting. The .02 family risk at line 361 needs a specified joint calculation. Predeclare counts using retention and power uncertainty or mark pass probabilities unknown.

No finding on explicit count reductions or seed shopping. Hazard primary 2,400 and calibration 15,600 agree with tests/studies/canonical_hazard_time_varying_multinode.py:68–71 and hazard_time_varying_multinode_properties.py:138–145. MTP pricing 6,000, boundaries 3,600, primaries 1,800 per mtp_policy_variance_properties.py:254–265 and canonical_mtp_policy_variance.py:171–175. Correlated 4,000 and old thresholds match correlated_contrast_interval.py:66–87,475–493. Exclude old hazard roots 20261902/2026190201, MTP 20265005/2026500501 and correlated 3341026/3341027. The plan requires fresh roots but does not supply them. The changes in the object being judged and effective conditional sample sizes are the relaxation.

## Minor 1 | A saved fit does not apply a new flag on read
§2a.2, plan.md:193, §3.7:412. High confidence. Older artifacts are explicitly outside compatibility, but the stated load behavior is false. src/cleverly/estimators/serialize.py:338–358 warns without migrating. inference/influence.py:2760–2766 saves the computed part and support. Loading 16 actual fits (32 time-3 comparisons) ran no constructor. Rebuilding changed 22 reasons and 10 SEs. Document historical output and require a refit for new semantics, or version and reject old state. Add a same-version round trip for both branches.
**saved.py**

```python
import warnings
warnings.filterwarnings('ignore')
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference.influence import ParameterEstimate as PE
from cleverly._support import experimental_for
import numpy as np
from dataclasses import replace
rows=[]
for i in range(16):
 d,truth=h.draw_from_seed('multinode',2000,73190+i)
 fit=h.fit('multinode',d);blob=dumps(fit);calls=[]
 original=PE.__post_init__
 def counted(self):
    calls.append(1);original(self)
 PE.__post_init__=counted
 try: loaded=loads(blob)
 finally:PE.__post_init__=original
 for label in ['rule','policy']:
    name=h.contrast_name(label,3);e=loaded[name];t=truth[name]
    assert e.ci==fit[name].ci and not calls
    flag=e.std_error>1.3000000013*np.sqrt(e.variance)
    fixed=replace(e,support=experimental_for(e.support,'Flagged.')) if flag else replace(e)
    if not flag:object.__setattr__(fixed,'_added',0.)
    hit=lambda x:x.ci[0]<=t<=x.ci[1]
    rows.append([flag,e.support!=fixed.support,e.std_error!=fixed.std_error,hit(e),abs(e.psi-t)<=1.959964*np.sqrt(e.variance),hit(fixed)])
print('calls, n, flagged, reason changed, SE changed, 15, normal, rebuilt A',len(calls),len(rows),np.mean(rows,0))
```

**saved.out**

```text
calls, n, flagged, reason changed, SE changed, 15, normal, rebuilt A 0 32 [0.6875 0.6875 0.3125 1.     1.     1.    ]
```


## Minor 2 | The numerical edge tests disagree
§§2, 2a.3, 3.7, 4, plan.md:75,306,412,439,442. High confidence on the examples. No measured effect on the chosen grid.

With V=1 even a representably higher factor can be unflagged. T14 must use values at and beyond the tolerated boundary, not the next floating point T above .69. Also evidence/flag_search.py:67–92 uses the imported nodes_search.py:11–17 reach routine. Its np.isclose retains default absolute tolerance, unlike src/cleverly/inference/_hidden.py:202–223. The T11 ordering values are collapsed. This two-entry unit test isolates order using equal masses, not a population frequency claim. Use the same symmetric relative predicate throughout and compare eligibility and final limits too. The search uses n for df rather than carrying rows and never checks actual support or dispatches static cases back to MOVER, so matching a sum does not certify the interval.

Additional arithmetic for blocker 1. For a law with all fits usable and retained, evidence/flag_search.py:120–129 reruns below .945, then below .935 from the joint miss trigger. With independent binomial stages of 1,000, 6,000 and 40,000, a true .940 law ends up reported below .945 with probability .683, compared with .947 on an unconditional 6,000 draws. At .945 the probabilities are .225 and .485. The screen protects against noisy extreme failures but leaves lucky first stages intact. Describe observed rates as screened estimates and validate with uniform precision or independent audits of apparent passes.
**edge.py**

```python
import sys
sys.path.append('plans/rows/X334/evidence')
from flag_search import ns
from cleverly.inference._hidden import _reach
import numpy as np
from scipy.stats import binom
w=np.array([9e-9,1e-9]);m=np.ones(2);y=np.array([0.,1.])
print('reach shipped, search',_reach(w,m,y,.05)/2,ns.reach(w[None],m[None],y[None],(1-y)[None],2)[0])
threshold=1.3*(1+1e-9)
for a in [.69,np.nextafter(.69,np.inf),.690000002,.690000004]:
    print(a,np.sqrt(1+a),np.sqrt(1+a)>threshold)
for p in [.94,.945,.95]:
    s1=binom.cdf(944,1000,p)
    s2=binom.cdf(5669,6000,p)
    s3=binom.cdf(37799,40000,p)
    go=binom.cdf(5609,6000,p)
    print('p, P(read under .945) stages 1, 2 alone, adaptive',p,s1,s2,s1*(s2-go+go*s3))
```

**edge.out**

```text
reach shipped, search 0.4875 0.0
0.69 1.3 False
0.6900000000000001 1.3 False
0.690000002 1.3000000007692307 False
0.690000004 1.3000000015384614 True
p, P(read under .945) stages 1, 2 alone, adaptive 0.94 0.7212585290896318 0.9470377047987273 0.6830586424877716
p, P(read under .945) stages 1, 2 alone, adaptive 0.945 0.4642066108672948 0.48535911201882126 0.22520944683806454
p, P(read under .945) stages 1, 2 alone, adaptive 0.95 0.21007607928073713 0.03692271437974304 0.007756550495772192
```


## Checks that passed and interpretation

- No finding on the arithmetic of the factor for positive V. Compare the net supplement after crediting existing node variance to the actual baseline variance including policy or leverage adjustments. Zero V with positive residual T needs the stated special case. Under the fixed-law assumptions and positive limiting curve variance in plan.md:109 the flag probability goes to zero. The skew interval contains the normal curve interval and reading another confidence level on the same fit keeps the same T and flag. Swapping binary outcomes with equivariant predictions preserves the factor and exchanges the tails. This does not guarantee symmetry from arbitrary refitted learners.
- No finding on the ordinary in-sample, stacked and cross-fitted single-split routes with records, observation weights, or time-specific survival node counts. The pilot's first-visit records have one node and third-visit records three. Separable effects are explicitly exempt. Common weights can still affect calibration. Fold-averaged policies must preserve the declared weighting. The repeated case is addressed separately.
- No finding on scope of actual clusters, reference df, curve t, or withheld intervals (src/cleverly/inference/influence.py:2806–2827,3028–3058). Survey replicate fits and their refits retain a design reference when reporting (inference/replicate.py:886–921,1094–1147). Cluster jackknife preserves cluster eligibility restrictions (inference/cluster_jackknife.py:808–843). Both refit routes deserve explicit exclusion tests for stale reasons on intermediate objects. They have no dedicated flag tests in the plan. Weights alone do not imply a design reference.
- No finding on inheriting a skew parent’s addition at a fixed sensitivity end (inference/influence.py:5022–5038) or on curve standardization and whole-band labels (inference/multiplier.py:570–606,1522–1554, _support.py:6316–6322,6970–7055). Specify where the label lives since IntervalReference itself returns numbers and status at influence.py:5076–5088. Test a MOVER parent with a skew end too. T14 covers the skew parent. No new verdict for a band selected by the absence of flags was provided.
- No finding on choosing reported variance as the denominator for MTP. It is an SE factor. The interval takes the union of skew with curve variance plus the part and a normal policy interval (inference/influence.py:3178–3207). Line 125 should say bare reported interval. Exact length need not jump by the same factor. The correction to registered-reading.md is necessary. contrast_margins and simple_forms_probe ratios against curve SE cannot be used directly for these options.

Small MTP check with the registered pricing laws. Output gives estimator, eligible count, fraction already supported, proposed flagged share, wrong share using curve denominator, SE factor, length factor, coverage rev 15, normal on curve, A and B. These are implementation probes with 30 draws per route, not candidate laws offered as evidence of undercoverage.
**mtp.py**

```python
import sys,warnings
warnings.filterwarnings("ignore")
sys.path.append('plans/rows/X334/evidence')
from flag_probe import cells
from dataclasses import replace
import numpy as np
for label in ['ltmle','sdr']:
    key='mtp/pricing_'+label+'_tau5/option'
    draw,fit=cells()[key];rows=[]
    for i in range(30):
        d,truth=draw(39730+i);r=fit(d)
        for k,t in truth.items():
            e=r[k]
            if e.components is None or not e.supplies_inference:continue
            bare=replace(e);object.__setattr__(bare,'_added',0.)
            f=e.std_error/bare.std_error;flag=f>1.3000000013
            curve=np.sqrt(e.policy.influence_variance)
            wrong=e._added>.69000000338*curve**2
            hit=lambda x:x.ci[0]<=t<=x.ci[1]
            rows.append([e.support.label=='supported',flag,wrong,f,np.ptp(e.ci)/np.ptp(bare.ci),hit(e),abs(t-e.psi)<=1.959964*curve,hit(e if flag else bare),hit(bare)])
    print(label,len(rows),np.round(np.mean(rows,0),4))
```

**mtp.out**

```text
ltmle 30 [0.     0.5    0.7    1.3834 1.3566 1.     0.8667 1.     0.9667]
sdr 30 [1.     0.5    0.7    1.3805 1.3498 1.     0.9    1.     0.9667]
```


## Decision and stopping rule

Stop this amendment before implementation. The original fallback F=1 also selects on outcomes. A smaller threshold lacks independent confirmation. The smallest defensible interim change is to keep rev 15 protection and withdraw support by design for the affected multi-node skew contrasts pending a new rule, with the repeated-fit stamp deferred. That is the rev 15 coverage and length column above with zero supported outputs on that route. It leaves unrelated MOVER pairs alone. It cannot meet the excess-length target and is a containment measure only. Smoothing reduces the hazard rule's SE/SD only to 1.307 and policy's to 1.205. Form B loses protection. Blanket experimental labeling with A costs every multi-node claim, including well-calibrated unaffected pairs, and changes no coverage. For a supported product, require a new prospective design before any further validation, with a prespecified scope independent of realized outcomes, calibrated printed intervals and a retained-support check. No tested threshold fixes all of these.

The fresh-search failure already triggers the return for decision at plan.md:341,617,630. That is distinct from automatically failing a future named study. The substantive reason for stopping rev 15 is already present (registered-reading.md:7–17,103–107). The independent pilot still shows that excess for A across users. The formal new-seed rev 16 stop in §§2a.4 and 5 has not been observed. Lines 366–368 do not specify what happens if only a reported floor, label check or minimum count fails in a redeclared study. Make each required failure block promotion. Do not reinterpret a red calibration verdict as a green one by switching which statistic is measured.

## Limits of this review

No rev 16 implementation, merged-main behavior, committed canonical draws, full refits, future seeds or joint pass probabilities were available for confirmation. The path experiments measure the proposed interval on sufficient statistics. They do not establish that any particular real support row admits the extreme law. No below-.88 result is asserted for G63 itself. No end-to-end survey, jackknife, bootstrap, fold-mean, leverage or merged replay certification. The pilot supports the direction of the hazard discrepancy, with too few draws for a formal study verdict. All runs were local. Only the directly imported numerical helper nodes_search.py was used from outside evidence within the plan row beyond the three specified documents. No review text was consulted.

## Commands and tools

PowerShell via the shell execution tool and session polling only. Commands are in run order, including unsuccessful probes. Here-string bodies are abbreviated by destination. The final evidence scripts and outputs are reproduced above. The common environment prefix was applied before each command. Polls read output only.

```powershell
# Common prefix
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"; $env:PYTHONDONTWRITEBYTECODE='1'; $env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $p='plans/rows/X334'; $e="$p/evidence"; $py='env/Scripts/python.exe'; 

# 1
git -C tmle rev-parse HEAD; git -C plans rev-parse HEAD; New-Item -ItemType Directory -Force scratch | Out-Null; Get-Content "$p/scope.md","$p/registered-reading.md"; Select-String '^#' "$p/plan.md"; Get-ChildItem "$e/flag_*.py","$e/flag-*.log","$e/simple_forms*.py","$e/simple-forms-*.csv" | Select-Object Name,Length
# 2
Get-Content "$e/flag_*.py","$e/flag-*.log"
# 3
$i=0; Get-Content "$p/plan.md" | ForEach-Object {$i++; if ($i -in 114..142 -or $i -in 304..422) {"$i $_"}}
# 4
Get-Content "$e/simple_forms*.py","$e/simple-forms-*.csv","$e/contrast_probe.py","$e/contrast_margins.py","$e/ablate_added.py"; Get-Content "$e/registered-margins.csv" | Select-Object -First 2; foreach ($f in "cand","nodes_search","nodes_covariate"){if(Test-Path "$e/$f.py"){Get-Content "$e/$f.py"}else{Write-Output "missing $f"}}
# 5
Test-Path "$p/evidence-review/nodes_search.py"; Get-Content "$e/hidden_variance.py"; Import-Csv "$e/registered-margins.csv" | Group-Object study | ForEach-Object {"$($_.Name) $($_.Count) $(($_.Group | Measure-Object -Property mean -Maximum).Maximum)"}; $i=0; Get-Content "$p/plan.md" | ForEach-Object {$i++; if ($i -ge 423) {"$i $_"}}
# 6
$i=0; Get-Content "$p/plan.md" | ForEach-Object {$i++; if ($i -in 484..499 -or $i -in 1..36 -or $i -in 177..202) {"$i $_"}}; Get-Content "$p/evidence-review/nodes_search.py"; rg -n 'two_stochastic|REPLICATES|SEED' tmle/tests/studies/*correlated*
# 7
rg -n 'two_stochastic|REPLICATES|SEED|FITS|calibration|coverage' tmle/tests/studies -g '*correlated_contrast*' -g '*mtp_policy_variance*' -g '*hazard_time_varying_multinode*' | Select-Object -First 130; Get-Content tmle/src/cleverly/inference/_hidden.py | Select-Object -First 180; & $py -c "import cleverly; from tests.studies import canonical_hazard_time_varying_multinode as h;print(h.FITS)"
# 8
& $py "$e/flag_probe.py" run scratch/h.csv hazard/multinode/2000 240 80000
# 9
Get-Content scratch/h.csv -TotalCount 10; Get-Content tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -Skip 128 -First 115; rg -n 'REPLICATES|CALIBRATION|BAND|simultaneous' tmle/tests/studies/hazard_time_varying_multinode_properties.py; rg -n 'def |added|experimental_for' tmle/src/cleverly/inference/influence.py | Select-String 'added|experimental_for|variance|standard|std_error|interval_reference|post_init|support|difference|skew|with_components'
# 10
'[body]' | Set-Content -Encoding utf8 scratch/report.md
Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 2805 -First 34; rg -n 'def experimental_for|def .*band|class .*Band' tmle/src/cleverly/inference | Select-Object -First 50; (Get-Content scratch/h.csv).Count
# 11
Get-Content tmle/src/cleverly/inference/_hidden.py | Select-Object -Skip 180; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 3027 -First 85; Get-Content tmle/src/cleverly/inference/multiplier.py | Select-Object -Skip 500 -First 109; rg -n 'def experimental_for|jackknife|replay' tmle/src/cleverly -g '*.py' | Select-String 'def |class ' | Select-Object -First 60
# 12
'[body]' | Set-Content -Encoding utf8 scratch/grid.py
& $py scratch/grid.py
# 13
(Get-Content scratch/grid.py).Replace('b,N,E)','b,N*1.,E)') | Set-Content scratch/grid.py; & $py scratch/grid.py; (Get-Content scratch/h.csv).Count
# 14
(Get-Content scratch/grid.py).Replace('N*1.,E)','N*1.,E*1.)') | Set-Content scratch/grid.py; & $py scratch/grid.py
# 15
'[body]' | Set-Content -Encoding utf8 scratch/explore.py
& $py -u scratch/explore.py > scratch/explore.txt
# 16
Get-Content scratch/explore.txt; (Get-Content scratch/h.csv).Count; $i=0; Get-Content "$p/plan.md" | ForEach-Object {$i++; if ($i -in 37..113 -or $i -in 143..176 -or $i -in 203..303) {"$i $_"}}
# 17
# poll 46369
# 18
Get-Content scratch/explore.txt; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 2838 -First 86; Get-Content tmle/src/cleverly/_support.py | Select-Object -Skip 6294 -First 22; rg -n 'reference_df|replace\(|support=' tmle/src/cleverly/inference/replicate.py tmle/src/cleverly/inference/cluster_jackknife.py
# 19
'[body]' | Set-Content -Encoding utf8 scratch/tune.py
& $py scratch/tune.py; Get-Content scratch/explore.txt -Tail 4; (Get-Content scratch/h.csv).Count
# 20
'[body]' | Set-Content -Encoding utf8 scratch/levels.py
& $py scratch/levels.py
# 21
(Get-Content scratch/levels.py).Replace('3*J*m','10*J*m').Replace('2/3','9/10').Replace('3*J)','10*J)').Replace('[.1,np.repeat','[.01,np.repeat').Replace('>=100','>=20') | Set-Content scratch/levels.py; & $py scratch/levels.py; Get-Content tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -Skip 254 -First 80; rg -n 'def .*|support|_added' tmle/src/cleverly/inference/multiplier.py | Select-String 'support|_added'; (Get-Content scratch/h.csv).Count
# 22
(Get-Content scratch/levels.py).Replace('10*J*m','2*J*m').Replace('9/10','1/2').Replace('10*J)','2*J)').Replace('[.01,np.repeat','[.001,np.repeat').Replace('2,3,4,5,6,8,10,15,20,30','15,25,30,40,50').Replace('.001,.003,.005,.007,.009,.012,.015','.009,.0095,.01,.0105,.011,.0115').Replace('>=20','>=200') | Set-Content scratch/levels2.py; & $py scratch/levels2.py; rg -n 'def satterthwaite_df|def skew_widened_ci|def carrying_rows' tmle/src/cleverly; Get-Content tmle/tests/studies/correlated_contrast_interval.py | Select-Object -Skip 56 -First 33; rg -n 'def .*|variance|estimate' tmle/tests/studies/evidence/asymmetric_refit.py | Select-String 'curve_se|std_error|def run_study|_added'; rg -n 'def (_load|record_for|_moved_verdicts)' tmle/tests/studies/evidence
# 23
Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 1781 -First 63; Get-Content tmle/src/cleverly/inference/delta.py | Select-Object -Skip 452 -First 66; Get-Content tmle/tests/studies/evidence/asymmetric_audit.py | Select-Object -Skip 627 -First 20; Get-Content tmle/tests/studies/evidence/band_rerun.py | Select-Object -Skip 473 -First 12; Get-Content tmle/tests/studies/evidence/interval_audit.py | Select-Object -Skip 693 -First 30; (Get-Content scratch/h.csv).Count; & $py -c "from cleverly.inference.influence import ParameterEstimate;import inspect;print(inspect.signature(ParameterEstimate))"
# 24
'[body]' | Set-Content -Encoding utf8 scratch/balanced.py
& $py scratch/balanced.py; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 2740 -First 31; rg -n 'def _range_scale|_record:' tmle/src/cleverly/inference/influence.py
# 25
Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 2985 -First 31; (Get-Content scratch/h.csv).Count; Get-Content tmle/tests/studies/hazard_time_varying_multinode_properties.py | Select-Object -Skip 760 -First 70; rg -n 'def .*support|support=' tmle/src/cleverly/longitudinal/hazard.py | Select-Object -Last 22
# 26
'[body]' | Set-Content -Encoding utf8 scratch/trial.py
& $py scratch/trial.py | Tee-Object scratch/trial.out
# 27
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE trial.py***'
Get-Content scratch/trial.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE trial.out***'
Get-Content scratch/trial.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
(Get-Content scratch/h.csv).Count
# 28
Get-Content scratch/grid.py; rg -n 'support|_added|def .*replay' tmle/src/cleverly/sensitivity -g '*bound*' | Select-Object -First 34; rg -n 'replay_support\(|def band_support|def .*band.*support|def median_estimates' tmle/src/cleverly; rg -n 'coverage|SE_RATIO|se_ratio|def .*pass' tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -Last 46; rg -n 'POWER|CONTRAST|COEFFICIENTS|JOINT|RULE|POLICY' tmle/tests/studies/canonical_hazard_time_varying_multinode.py
# 29
Get-Content tmle/src/cleverly/longitudinal/estimator.py | Select-Object -Skip 16064 -First 99; Get-Content tmle/src/cleverly/_support.py | Select-Object -Skip 6970 -First 95; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 5779 -First 52; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 5012 -First 45; Get-Content tmle/tests/studies/canonical_hazard_time_varying_multinode.py | Select-Object -Skip 145 -First 49; (Get-Content scratch/h.csv).Count
# 30
Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 5923 -First 159; Get-Content tmle/src/cleverly/_support.py | Select-Object -Skip 6313 -First 19; Get-Content tmle/src/cleverly/_support.py | Select-Object -Skip 6743 -First 46; rg -n 'median_estimates|_replayed_history_labels|_history_labels|with_precedent_status' tmle/src/cleverly/longitudinal; Get-Content tmle/tests/studies/canonical_hazard_time_varying_multinode.py | Select-Object -Skip 374 -First 47
# 31
Get-Content tmle/src/cleverly/longitudinal/estimator.py | Select-Object -Skip 9507 -First 55; rg -n 'n_repeats|n_splits' tmle/src/cleverly/longitudinal/estimator.py | Select-Object -First 10; (Get-Content scratch/h.csv).Count; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 5875 -First 47
# 32
& $py -c "from tests.studies import canonical_hazard_time_varying_multinode as h; import inspect; print(inspect.signature(h.LTMLE))"; rg -n 'def with_precedent_status|different support records' tmle/src/cleverly/inference/influence.py; rg -n 'def .*bounds|def .*curve|def .*replay' tmle/src/cleverly/longitudinal/estimator.py | Select-Object -Last 33
# 33
'[body]' | Set-Content -Encoding utf8 scratch/repeat.py
& $py -u scratch/repeat.py | Tee-Object scratch/repeat.out
# 34
Get-Content scratch/repeat.out; (Get-Content scratch/h.csv).Count; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 5730 -First 49; Get-Content tmle/src/cleverly/longitudinal/estimator.py | Select-Object -Skip 16510 -First 40; rg -n 'support|flag|replace' tmle/src/cleverly/inference/influence.py | Select-String '60[0-9][0-9]|61[0-9][0-9]'
# 35
'[body]' | Set-Content -Encoding utf8 scratch/hazard.py
& $py scratch/hazard.py | Tee-Object scratch/hazard.out; Get-Content scratch/repeat.out; Get-Content tmle/src/cleverly/longitudinal/estimator.py | Select-Object -Skip 16550 -First 72
# 36
Import-Csv scratch/h.csv | Group-Object name,label | Select-Object Count,Name; Get-Content tmle/src/cleverly/longitudinal/estimator.py | Select-Object -Skip 16622 -First 54; Get-Content scratch/repeat.out
# 37
(Get-Content scratch/hazard.py).Replace(" and (d.label=='supported').all()","").Replace('    y=err[u]',"    print('actual supported among retained',sum(u & x.label.eq('supported')));y=err[u]") | Set-Content scratch/hazard.py; & $py scratch/hazard.py | Tee-Object scratch/hazard.out; Get-Content scratch/repeat.out; Get-Content tmle/src/cleverly/longitudinal/estimator.py | Select-Object -Skip 16676 -First 38
# 38
Get-Content tmle/src/cleverly/longitudinal/estimator.py | Select-Object -Skip 15951 -First 74; Get-Content scratch/repeat.out; rg -n 'class Support|def support_conditions' tmle/src/cleverly/_support.py; rg -n 'save|load' tmle/src/cleverly/longitudinal/estimator.py | Select-Object -First 14; rg -n 'def .*support|def .*split' tmle/src/cleverly/interventions/learned.py | Select-Object -Last 14
# 39
'[body]' | Set-Content -Encoding utf8 scratch/replay.py
& $py -u scratch/replay.py | Tee-Object scratch/replay.out
# 40
Get-Content scratch/repeat.out; Get-Content tmle/tests/studies/canonical_hazard_time_varying_multinode.py | Select-Object -Skip 421 -First 65; Get-Content tmle/src/cleverly/interventions/learned.py | Select-Object -Skip 1879 -First 82; rg -n 'def .*fit|regimen|iterated_mean' tmle/tests/studies/hazard_time_varying_multinode_properties.py | Select-Object -First 26
# 41
Get-Content tmle/tests/studies/hazard_time_varying_multinode_properties.py | Select-Object -Skip 288 -First 42; Get-Content scratch/repeat.out
# 42
(Get-Content scratch/replay.py).Replace("fit=h.fit","from tests.studies.hazard_time_varying_multinode_properties import iterated_fit;fit=iterated_fit") | Set-Content scratch/replay.py; & $py -u scratch/replay.py | Tee-Object scratch/replay.out
# 43
(Get-Content scratch/grid.py -TotalCount 20).Replace("1/n,1e-12","1/((N*((E>0)&(E<N)&(d!=0))).sum(1)[ok]),1e-12") | Set-Content scratch/binary.py; Get-Content scratch/binary.py -Tail 4; Get-Content scratch/repeat.out; Get-Content scratch/replay.out
# 44
'[body]' | Add-Content -Encoding utf8 scratch/binary.py
& $py scratch/binary.py | Tee-Object scratch/binary.out; Get-Content scratch/repeat.out,scratch/replay.out
# 45
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE repeat.py***'
Get-Content scratch/repeat.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE repeat.out***'
Get-Content scratch/repeat.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
(Get-Content scratch/binary.py).Replace('show(run','show(*run') | Set-Content scratch/binary.py; & $py scratch/binary.py | Tee-Object scratch/binary.out; Get-Content scratch/replay.out
# 46
# poll 29607
# 47
# poll 36640
# 48
# poll 45455
# 49
# poll 46369
# 50
(Get-Content scratch/replay.py).Replace('        factor=lambda','        if not (a.supplies_inference and b.supplies_inference):continue' + [Environment]::NewLine + '        factor=lambda') | Set-Content scratch/replay.py; & $py -u scratch/replay.py | Tee-Object scratch/replay.out
# 51
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE binary.py***'
Get-Content scratch/binary.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE binary.out***'
Get-Content scratch/binary.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Get-Content scratch/replay.out; rg -n 'coverage|se_ratio|calibration' tmle/tests/studies/evidence/property_verdicts.py | Select-Object -First 48; rg -n 'replicates|REPLICATES|6_000|ROUND_TWO' tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -First 34; rg -n 'simultaneous_coverage|joint' tmle/tests/studies/evidence/simultaneous.py | Select-Object -First 22
# 52
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE replay.py***'
Get-Content scratch/replay.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE replay.out***'
Get-Content scratch/replay.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Get-Content tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -Skip 423 -First 113; Get-Content tmle/tests/studies/evidence/property_verdicts.py | Select-Object -Skip 913 -First 47; Get-Content tmle/tests/studies/correlated_contrast_interval.py | Select-Object -Skip 502 -First 62; rg -n 'def replicate_row|def calibration_verdicts' tmle/tests/studies/evidence
# 53
Get-Content tmle/tests/studies/evidence/properties.py | Select-Object -Skip 527 -First 78; Get-Content tmle/tests/studies/evidence/property_verdicts.py | Select-Object -Skip 1482 -First 64; Get-Content tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -Skip 378 -First 47; Get-Content tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -Skip 683 -First 112; Get-Content tmle/tests/studies/correlated_contrast_interval.py | Select-Object -Skip 466 -First 28; rg -n 'def .*save|def .*load|version' tmle/src/cleverly/estimators/serialize.py | Select-Object -First 28
# 54
Get-Content tmle/src/cleverly/estimators/serialize.py | Select-Object -Skip 322 -First 55; Get-Content tmle/tests/studies/canonical_hazard_time_varying_multinode.py | Select-Object -Skip 330 -First 43; rg -n 'class |def |^LAW' tmle/tests/studies -g '*multinode*law*' | Select-Object -First 25
# 55
'[body]' | Set-Content -Encoding utf8 scratch/saved.py
& $py scratch/saved.py | Tee-Object scratch/saved.out
# 56
Get-Content scratch/saved.out; Get-Content tmle/tests/studies/canonical_hazard_time_varying_multinode.py | Select-Object -Skip 275 -First 44; Get-Content tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -Skip 600 -First 41; rg -n 'se_ic|def readings' tmle/tests/studies/canonical_mtp_policy_variance.py; rg -n 'raw|def |tolerance' "$e/flag_search.py" | Select-Object -Last 18; Get-Content tmle/tests/studies/evidence/property_verdicts.py | Select-Object -Skip 964 -First 18
# 57
# poll 75722
# 58
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE saved.py***'
Get-Content scratch/saved.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE saved.out***'
Get-Content scratch/saved.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE hazard.py***'
Get-Content scratch/hazard.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE hazard.out***'
Get-Content scratch/hazard.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'

# 59
Get-Content tmle/tests/studies/canonical_mtp_policy_variance.py | Select-Object -Skip 500 -First 31; rg -n 'repeats|split|support' tmle/src/cleverly/interventions/learned.py | Select-String '19[6789][0-9]|20[0-6][0-9]'; Get-Content tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -Skip 1350 -First 40; rg -n 'def _default_variance|_added|policy' tmle/src/cleverly/inference/influence.py | Select-String '31[0-9][0-9]|33[0-3][0-9]|36[7-9][0-9]'; rg -n 'multiple|skew|def .*interval|def .*curve' tmle/src/cleverly/inference/influence.py | Select-Object -Last 25; Get-Content scratch/report.md -TotalCount 9; Get-Content scratch/report.md -Tail 8
# 60
Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 3195 -First 44; Get-Content tmle/src/cleverly/inference/multiplier.py | Select-Object -Skip 1521 -First 36; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 3687 -First 37; Get-Content tmle/tests/studies/mtp_policy_variance_properties.py | Select-Object -Skip 542 -First 38; Get-Content tmle/tests/studies/hazard_time_varying_multinode_properties.py | Select-Object -Skip 136 -First 16; Get-Content tmle/tests/studies/canonical_hazard_time_varying_multinode.py | Select-Object -Skip 61 -First 17; Get-Content "$e/flag-test.log"
# 61
Get-Content tmle/tests/studies/correlated_contrast_interval.py | Select-Object -Skip 113 -First 150; rg -n 'policy_weighted.*simultaneous|simultaneous.*policy_weighted' tmle/src/cleverly; rg -n 'def .*\(' tmle/src/cleverly/inference/replicate.py | Select-Object -Last 12; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 3311 -First 21
# 62
Get-Content tmle/tests/studies/correlated_contrast_interval.py | Select-Object -Skip 261 -First 45; Get-Content tmle/tests/studies/correlated_contrast_interval.py | Select-Object -Skip 25 -First 23; rg -n 'automatic|reference_df|support' tmle/src/cleverly/inference/replicate.py | Select-String '89[0-9]|90[0-9]|91[0-9]|92[0-9]'; rg -n 'def .*interval|def .*bound|interval_reference' tmle/src/cleverly/sensitivity/_limits.py
# 63
'[body]' | Set-Content -Encoding utf8 scratch/single.py
& $py scratch/single.py 35
# 64
'[body]' | Set-Content -Encoding utf8 scratch/one.py
& $py scratch/one.py 30
# 65
(Get-Content scratch/one.py).Replace("dict(treatment_probabilities={0:'g0',1:'g1'})","{}").Replace("        rule=c.Rule","        d.X=(d.X>.8).astype(int)"+[Environment]::NewLine+"        rule=c.Rule") | Set-Content scratch/onefit.py; & $py scratch/onefit.py 30
# 66
(Get-Content scratch/onefit.py).Replace("        b=replace","        if not j:print(e.support.reason)"+[Environment]::NewLine+"        b=replace") | Set-Content scratch/why.py; & $py scratch/why.py 2
# 67
(Get-Content scratch/why.py).Replace("X<.06","X<.03").Replace("S,.05","S,.2").Replace("X>.8","X>.075") | Set-Content scratch/why2.py; & $py scratch/why2.py 50
# 68
(Get-Content scratch/why2.py).Replace("X>.075","X>.125").Replace("[.01,.05,.15]","[.01,.15]").Replace("        if not j:print(e.support.reason)","").Replace("    x=np.array(rows);print","    x=np.array(rows);print('eligible',len(x));x=x[x[:,0]==1];print") | Set-Content scratch/point.py; & $py -u scratch/point.py 1250 | Tee-Object scratch/point.out
# 69
Get-Content scratch/point.out -ErrorAction SilentlyContinue; Get-Content tmle/tests/studies/evidence/property_verdicts.py | Select-Object -Skip 1558 -First 14; Get-Content tmle/src/cleverly/inference/replicate.py | Select-Object -Skip 860 -First 69; rg -n 'def with_components|def carry_support' tmle/src/cleverly/inference/influence.py; rg -n 'def .*support|_added|support=' tmle/src/cleverly/inference/cluster_jackknife.py; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 4748 -First 53
# 70
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Get-Content scratch/point.out -ErrorAction SilentlyContinue; Get-Content scratch/binary.py; Get-Content scratch/point.py
# 71
(Get-Content scratch/point.py).Replace('X>.125','X>.095').Replace('[.01,.15]','[.01]').Replace('66411','77411') | Set-Content scratch/point95.py; & $py -u scratch/point95.py 1250 | Tee-Object scratch/point95.out
# 72
# poll 34815
# 73
# poll 17224
# 74
'[body]' | Set-Content -Encoding utf8 scratch/mtp.py
& $py -u scratch/mtp.py | Tee-Object scratch/mtp.out
# 75
# poll 35667
# 76
Get-Content scratch/mtp.out -ErrorAction SilentlyContinue; Get-Content tmle/src/cleverly/inference/cluster_jackknife.py | Select-Object -Skip 808 -First 38; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 1511 -First 43; rg -n 'def (_reference|replicate_reference)' tmle/src/cleverly/inference/replicate.py; rg -n 'def .*|_added' tmle/src/cleverly/inference/multiplier.py | Select-String 'critical|_added'; Get-Content scratch/report.md | Select-String '^##'
# 77
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE point95.py***'
Get-Content scratch/point95.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE point95.out***'
Get-Content scratch/point95.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE point.py***'
Get-Content scratch/point.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE point.out***'
Get-Content scratch/point.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Get-Content scratch/mtp.out -ErrorAction SilentlyContinue; Get-Content tmle/src/cleverly/inference/replicate.py | Select-Object -Skip 608 -First 14; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 3176 -First 20; rg -n 'def _refit_bound|def _with_support_of' tmle/src/cleverly/longitudinal/estimator.py
# 78
# poll 42525
# 79
Get-Content scratch/mtp.out -ErrorAction SilentlyContinue; Get-ChildItem scratch | Select-Object Name,Length; rg -n 'def .*|coverage' tmle/tests/studies/evidence/asymmetric_refit.py | Select-String '943|9[56][0-9]|97[0-9]'; rg -n 'bound|alpha|support' tmle/src/cleverly/sensitivity/_limits.py | Select-Object -First 19; Get-Content tmle/src/cleverly/inference/influence.py | Select-Object -Skip 5063 -First 39; Import-Csv "$e/registered-margins.csv" | Where-Object {[double]$_.mean -gt 1.1} | Select-Object study,group,mean,needed | Format-Table -AutoSize
# 80
'[body]' | Set-Content -Encoding utf8 scratch/edge.py
& $py scratch/edge.py | Tee-Object scratch/edge.out; Get-Content scratch/mtp.out; Get-Content scratch/report.md | Select-String '^\*\*\*FILE'
# 81
(Get-Content scratch/edge.py).Replace('5579','5609') | Set-Content scratch/edge.py; & $py scratch/edge.py | Tee-Object scratch/edge.out; Get-Content scratch/mtp.out; rg -n 'def .*|replace' tmle/src/cleverly/inference/influence.py | Select-String '50[1-9][0-9]|27[56][0-9]'
# 82
# poll 42525
# 83
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE edge.py***'
Get-Content scratch/edge.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE edge.out***'
Get-Content scratch/edge.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Get-Content scratch/mtp.out; Get-Content "$p/registered-reading.md" | Select-String -Pattern 'confirmed|merge|Form|must show|1.07' | ForEach-Object {$_.LineNumber}; rg -n 'def _reach|distinct =' tmle/src/cleverly/inference/_hidden.py; rg -n 'def _readings|def _limits' tmle/tests/studies/correlated_contrast_interval.py
# 84
# poll 42525
# 85
(Get-Content scratch/repeat.py).Replace("hit(fixed),fixed._added>0","hit(fixed),fixed._added>0,abs(t-med.psi)<=1.959964*np.std(med.influence_curve,ddof=1)/np.sqrt(med.n)").Replace("median has T","median has T, normal curve") | Set-Content scratch/repeatcurve.py; & $py -u scratch/repeatcurve.py | Tee-Object scratch/repeatcurve.out
# 86
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE mtp.py***'
Get-Content scratch/mtp.py | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Add-Content scratch/report.md -Encoding utf8 -Value '***FILE mtp.out***'
Get-Content scratch/mtp.out | Add-Content scratch/report.md -Encoding utf8
Add-Content scratch/report.md -Encoding utf8 -Value '***END***'
Get-Content scratch/repeatcurve.out; Get-Content scratch/mtp.out; Get-Content scratch/report.md | Select-String 'FILE|END\*\*\*' | Measure-Object
# 87
(Get-Content scratch/hazard.py).Replace("    print('A,15","    v=u & x.label.eq('supported');smooth=1+(f-1)*np.clip((f-1.1)/.4,0,1)"+[Environment]::NewLine+"    print('supported shift,below,above,coverage, smooth SE/SD all',np.round([err[v].mean()/sd,x.low[v].mean(),x.high[v].mean(),x.bare[v].mean(),(smooth*x.se).mean()/sd],4))"+[Environment]::NewLine+"    print('A,15") | Set-Content scratch/hazard2.py; & $py scratch/hazard2.py | Tee-Object scratch/hazard2.out; Get-Content scratch/repeatcurve.out
# 88
'[body]' | Add-Content -Encoding utf8 scratch/report.md
Get-Content scratch/repeatcurve.out; Get-Content scratch/report.md | Select-String '^#{1,3} '
# 89
# poll 81490
# 90
'[body]' | Set-Content -Encoding utf8 scratch/finish.py
Get-Content scratch/repeatcurve.out; Get-Content scratch/finish.py -Tail 7
# 91
# poll 81490
# 92
# poll 81490
# Final formatting and checks
'[command list]' | Set-Content -Encoding utf8 scratch/commands.txt
& $py scratch/finish.py; Get-Content scratch/report.md -TotalCount 7; Get-Content scratch/report.md -Tail 7; Select-String -Path scratch/report.md -Pattern '^## |^\*\*[^*]+\.(py|out)\*\*'

```
