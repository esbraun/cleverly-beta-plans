**Verdict: amend then implement.** Both majors of review 5 are fixed in substance: the Bernstein bound holds in every run tried, and `design_df` reaches every joint test. One defect is left in the rule that decides *when* the bound is used: floating-point underflow makes some extreme p-values look resolved, and they are then printed without a bound. One sentence and one test settle it. No further change to theory, study or scope is needed.

# X319 plan review 6

Plan rev 6 read at plans `46277bbb`, code at cleverly-tmle `f82cf47f`. 2026-12-24. Counts: **0 blockers, 1 major, 4 minors, 1 nit**.

Scope: the diff from `e476530e` and the sections it touched. Abbreviations are the plan's. Scripts are in the appendix. They ran beside a copy of `pilot/joint.py` with the worktree's Python and one or two BLAS threads.

## Verified claims

| claim | verdict |
| --- | --- |
| the empirical Bernstein bound, its formula and its inputs in [0, 1] | right. No unresolved run gave a bound below the true p-value: 0 of 669 thin runs (`stop.py`) |
| "a very small p-value reads about p < 0.0006" | right: the last term is 6.2e-04 at 20,000 matrices. At 5,000 it is 2.5e-03, so those fits double at least twice |
| the draws stop early | right. In `stop.py` and `bound.py` no run went past twice the first 20,000. The factor of 16 is a ceiling, and 17 s x 16 = 4.5 minutes |
| the mean plus two standard errors fails the new test | right: below the thin term's own p-value in 8, 12 and 20 of 20 seeds (4 rows) and 16, 20 and 20 (5 rows) at the three `T^2` |
| `ClusterReference` computes the design df before `deciding_df` | right (`I:930-937`, then `I:938-948`). It is `None` only when both counts reach 40 (`C:1986`) |
| both stamps can set it, per stratum | right: `stamp_inference` (`I:1170-1174`), `restamp_cluster_reference` (`I:1091-1092`), and both read `_rows(name)` |
| `median_estimates` lists its fields | right (`I:4670`), and `reference_df` there is the smallest of the draws |
| no other rebuild between a projection fit and its joint test drops the field | right. The other field-by-field rebuilds are the fold-evaluated ones (`T:12030`, `_strata.py:930`), before the stamp and refused for a projection, and `two_phase.py:1405`, which refuses `effect_modification` (`two_phase.py:1064`). `_with_floors` and the reclassification use `replace` |
| `heterogeneity_test` has one caller in `src` | right (`E:2107`) |
| a replicate fit keeps `reference_df` | right (`effect_curves.py:235-238`) |
| tolerance 0.0575 at 0.05 | right: three times the root of 0.0015^2 + 0.002^2 |
| the tests at `:545`, `:564` and `:572`, and `test_rule_widened_interval.py:1017` | right, and two more are affected: finding 3 |

## Major

### 1. Underflow makes an unresolved p-value read as resolved

Section 2 calls a p-value resolved "when it is above zero and that error is at most 20% of it". Where one thin term meets a very large statistic, all the chi-square tails are tiny. Their squares underflow in double precision below about 1e-162, so the sample variance is 0 (or far too small) while the mean is still above zero. The error is then "0% of it" and the rule says resolved. This is the exact-zero case of review 5, one step before zero.

`under.py`, 40 seeds a line, 20,000 matrices. The thin term's own `t(K - 1)` p-value is a proven lower bound of the true one:

| design | T^2 | proven lower bound | called resolved | printed p |
| --- | --- | --- | --- | --- |
| 5 rows, 4 terms | 100,000 | 6.0e-10 | 14 of 40 | 5e-267 to 3e-167 |
| 4 rows, 2 terms | 300,000 | 1.3e-08 | 3 of 40 | 3e-268 to 9e-193 |
| 4 rows, 3 terms | 1,000,000 | 2.2e-09 | 20 of 40 | 9e-317 to 4e-181 |
| 4 rows, 8 terms | 1,000,000 | 2.2e-09 | 11 of 40 | 4e-290 to 2e-177 |

None occurs at `T^2` of 30,000 or less. A strong dense term beside a thin one reaches 100,000 only at a z of about 316, so the reach is narrow and no decision changes. But the test then prints an equality that is false by more than 150 orders of magnitude, which is what the rule exists to prevent.
Section 4 catches it only by luck. It checks "the reported bound", and here no bound is reported, so a test that reads flagged values alone passes.

*Fix.* Compute the relative error on the averages divided by their largest: `r = p_m / max(p_m)`, resolved when `max(p_m) > 0` and `sd(r) / sqrt(N) <= 0.2 mean(r)`. The number is the same wherever nothing underflows. In `under.py` it calls none of the 1,120 runs resolved.
Section 4: the *reported p-value*, flagged or not, is at least the thin term's own on every seed. Add `T^2` of 100,000 for the five-row design. The mutation that takes the error on the unscaled averages must fail.

## Minors

2. *The confidence of the bound.* The plan says it "holds at any law". It holds with probability 0.99 at one fixed N. The rule looks up to five times and stops on what it sees, so the guarantee is 0.95. In practice the bound has room (0 of 669 runs below the truth). Use `delta = 0.01 / 5` at each look and say "with probability at least 0.99 over the draws". The last term is then 8.1e-04 at 20,000 matrices, still under the stop of 0.001, so nearly every run stops where it does now. The docs read "about p < 0.0008".
3. *Two more existing tests change.* `_null_cluster_test` (`tests/unit/test_conditional_contrast.py:1201`) builds estimates by hand with `reference_df` only and calls `heterogeneity_test` directly. `test_the_hotelling_reference_at_one_term_is_the_squared_t` (`:594`) and `test_the_few_cluster_test_holds_its_size_at_five_clusters_and_three_terms` (`:601`) read it. Without `design_df` they lose the Hotelling law, and they carry no `DecidingDesign`. Name them. The second calls the test 4,000 times, so at 0.1 s or more a call it needs a cheaper form, such as one cached reference.
4. *Bounds are not only for thin terms.* The plan says "with a thin term a very small p-value reads about p < 0.0006". An ordinary dense clustered fit does too: at 60 clusters and 6 terms every run is unresolved at `T^2` = 120, where the true value is 2.4e-11, and 1 of 6 at 80 (`stop.py`). The bound is valid there. Say in section 2 and in the docs that it applies to any test that draws units, and that only a fit with no unit above the 0.004 bound prints such a value in full.
   State the combination under 40 clusters as well: the reported value is the larger of the Hotelling p-value and the bound, and `p_value_is_bound` is set only when the bound is the larger.
5. *The bound test does not see the variance term.* At `T^2` of 3,000 and above the last term alone (6.2e-04) exceeds the thin term's p-value, so dropping `sqrt(2 v log(2/delta) / N)` passes on all 20 seeds of each line (`bound.py`). Add a direct check of the formula on a fixed vector of averages against a hand-computed number.

## Nit

6. The mutation that reads the stamped `d_e` as the design df does not fail on dense terms (review 5: 0.041 at 24 clusters). Say that it must fail on the designs with one term on five clusters. The table of section 3 could also name `design_df` in the row of `ParameterEstimate`.

## Review 5's findings

| finding | state |
| --- | --- |
| 1 the bound | fixed: the formula, the stop and the test. The resolved rule is open: finding 1 |
| 2 `design_df` | fixed, at every site: both stamps, the median, strata, unequal weights, replicate weights and unclustered fits (no cluster reference, so `None`) |
| 3 existing tests | fixed for those it named. Finding 3 for two more |
| 4 time | fixed |
| 5 tolerance | fixed |

## Checks

| check | result |
| --- | --- |
| 1 code claims | no finding on a changed citation |
| 2 theory | findings 1 and 2. Nothing else changed |
| 3 sources, 4 scope, 10 nuisances | not touched |
| 5 tests | findings 1, 3, 5 and 6 |
| 6 studies | no finding. No gate, size or law changed. The joint gates read p-values at 0.05 and 0.01, where every run is resolved, so the resolution rule moves none |
| 7 plots and assessment | no finding. The three new fields are listed in section 6 |
| 8 docs | finding 4, one sentence |
| 9 open questions | not touched. Both recommendations stand |
| 11 `design_df` | no finding |
| 12 the bound | formula, stop and time right. Findings 1, 2 and 5 |
| 13 contradictions | none. Sections 2, 3 and 4 now agree on repeats and on the df below 40 clusters |

The fixes are local to section 2's resolution rule and section 4's list. A check of those lines is enough; no further full review is needed.

## Appendix: scripts and output

`under.py`

```python
# is a value the plan calls resolved at one look (20,000 matrices) really resolved?
import numpy as np, joint; from scipy import stats
from scipy.special import logsumexp
def G(X):
    L=np.linalg.cholesky(X.T@X); Z=np.linalg.solve(L,X.T).T; return np.einsum('ip,iq->ipq',Z,Z)
rng=np.random.default_rng(1)
for K,q in ((4,2),(4,3),(5,4),(4,8)):
    X=rng.normal(size=(8000,q)); X[:,0]=0; X[:K,0]=1; H=G(X); F=[joint.reference(H,N=20000,seed=s).reshape(-1,8) for s in range(40)]
    for t in (3e3,1e4,3e4,1e5,3e5,1e6,3e6):
        own=2*stats.t.sf(t**.5,K-1); a=[];b=[]; z=0
        for f in F:
            p=stats.chi2.sf(t/f,q).mean(1); m=p.mean(); s=np.sqrt(p.var(ddof=1)/len(p)); z+=m==0
            if m>0 and s<=.2*m: a.append(m)
            top=p.max()
            if top>0:
                r=p/top
                if np.sqrt(r.var(ddof=1)/len(r))<=.2*r.mean(): b.append(m)
        print(f"K {K} q {q} T2 {t:g}: own t p {own:.1e}; plan calls resolved {len(a)}/40"+(f", printed p {min(a):.0e} to {max(a):.0e}" if a else "")+f"; resolved with p scaled by its largest {len(b)}/40; exact zeros {z}",flush=True)
```

`stop.py`

```python
import numpy as np, joint, sys; from scipy import stats
def G(X,c=None):
    L=np.linalg.cholesky(X.T@X); Z=np.linalg.solve(L,X.T).T
    if c is None: return np.einsum('ip,iq->ipq',Z,Z)
    H=np.zeros((c.max()+1,)+(X.shape[1],)*2); np.add.at(H,c,np.einsum('ip,iq->ipq',Z,Z)); return H
def rule(F,t,q,N0,D=.01):
    for k in range(5):
        N=N0*2**k; p=stats.chi2.sf(t/F[:N*8].reshape(-1,8),q).mean(1); m=p.mean(); v=p.var(ddof=1); L=np.log(2/D)
        b=m+np.sqrt(2*v*L/N)+7*L/(3*(N-1)); res=m>0 and np.sqrt(v/N)<=.2*m
        if res or b<.001: break
    return m,b,res,2**k,np.sqrt(v/N)
rng=np.random.default_rng(0)
def des(name):
    if name[0]=='thin':
        _,K,q=name; X=rng.normal(size=(8000,q)); X[:,0]=0; X[:K,0]=1; return G(X),q
    _,J,q=name; c=np.repeat(np.arange(J),20); return G(rng.normal(size=(20*J,q))+rng.normal(size=(J,q))[c]*.5,c),q
for name in (('thin',4,2),('thin',5,4),('dense',60,6),('dense',100,3),('dense',24,4)):
    H,q=des(name); S=100 if name[0]=='thin' else 6
    big=np.concatenate([joint.reference(H,N=320000 if name[0]=='thin' else 40000,seed=9000+s) for s in range(8)])
    F=[joint.reference(H,N=320000 if name[0]=='thin' and s<8 else 80000 if name[0]=='thin' else 40000,seed=s) for s in range(S)]
    for t in ((60,150,300,500,1000,3000) if name[0]=='thin' else (20,40,60,80,120,200)):
        P=stats.chi2.sf(t/big.reshape(-1,8),q).mean(1); true=P.mean(); R=[rule(f,t,q,20000) for f in F]
        rs=[r for r in R if r[2]]; un=[r for r in R if not r[2]]
        print(name,"T2",t,f"true {true:.2e} (se {P.std()/len(P)**.5:.1e}) chi2 {stats.chi2.sf(t,q):.1e}; resolved {len(rs)}/{S}, their p/true",(f"{min(r[0] for r in rs)/true:.2f}-{max(r[0] for r in rs)/true:.2f}, >3SE low {sum(true>r[0]+3*r[4] for r in rs)}" if rs else "-"),"; unresolved bound",(f"{min(r[1] for r in un):.1e}-{max(r[1] for r in un):.1e}, below true {sum(r[1]<true for r in un)}, max mult {max(r[3] for r in un)}" if un else "-"),flush=True)
```

`bound.py`

```python
import numpy as np, joint; from scipy import stats
rng=np.random.default_rng(1)
def G(X):
    L=np.linalg.cholesky(X.T@X); Z=np.linalg.solve(L,X.T).T; return np.einsum('ip,iq->ipq',Z,Z)
def rule(F,t,q,D):
    for k in range(5):
        N=20000*2**k; p=stats.chi2.sf(t/F[:N*8].reshape(-1,8),q).mean(1); m=p.mean(); s=np.sqrt(p.var(ddof=1)/N); L=np.log(2/D); d=7*L/(3*(N-1))
        b=m+s*np.sqrt(2*L)+d; res=m>0 and s<=.2*m
        if res or b<.001: break
    return m,s,b,m+d,res,2**k
for K,q in ((4,2),(5,4)):
    X=rng.normal(size=(8000,q)); X[:,0]=0; X[:K,0]=1; H=G(X); F=[joint.reference(H,N=80000,seed=50+s) for s in range(20)]
    for t in (300,500,3000,1e4,1e6):
        own=2*stats.t.sf(t**.5,K-1)
        for D in (.01,.002):
            R=[rule(f,t,q,D) for f in F]; print(K,q,"T2 %g own %.1e delta %g:"%(t,own,D),"resolved",sum(r[4] for r in R),"max mult",max(r[5] for r in R),"bound >= own",sum(r[2]>=own for r in R if not r[4]),"; mean+2SE < own",sum(r[0]+2*r[1]<own for r in R),"; bound without variance term < own",sum(r[3]<own for r in R),flush=True)
# ordinary dense rows fits
for n,q in ((500,3),(1000,5)):
    H=G(rng.normal(size=(n,q))); print("rows",n,"terms",q,"units drawn",int((np.trace(H,axis1=1,axis2=2)>.004).sum()))
print("last term, 20000 and 5000 at .01:",7*np.log(200)/(3*19999),7*np.log(200)/(3*4999),"at .002:",7*np.log(1000)/(3*19999))
```

```text
under.py
K 4 q 2 T2 3000: own t p 1.3e-05; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 2 T2 10000: own t p 2.2e-06; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 2 T2 30000: own t p 4.2e-07; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 2 T2 100000: own t p 7.0e-08; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 2 T2 300000: own t p 1.3e-08; plan calls resolved 3/40, printed p 3e-268 to 9e-193; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 2 T2 1e+06: own t p 2.2e-09; plan calls resolved 12/40, printed p 2e-314 to 5e-163; resolved with p scaled by its largest 0/40; exact zeros 15
K 4 q 2 T2 3e+06: own t p 4.2e-10; plan calls resolved 2/40, printed p 3e-304 to 4e-225; resolved with p scaled by its largest 0/40; exact zeros 30
K 4 q 3 T2 3000: own t p 1.3e-05; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 3 T2 10000: own t p 2.2e-06; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 3 T2 30000: own t p 4.2e-07; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 3 T2 100000: own t p 7.0e-08; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 3 T2 300000: own t p 1.3e-08; plan calls resolved 4/40, printed p 3e-234 to 4e-166; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 3 T2 1e+06: own t p 2.2e-09; plan calls resolved 20/40, printed p 9e-317 to 4e-181; resolved with p scaled by its largest 0/40; exact zeros 10
K 4 q 3 T2 3e+06: own t p 4.2e-10; plan calls resolved 3/40, printed p 3e-279 to 3e-203; resolved with p scaled by its largest 0/40; exact zeros 34
K 5 q 4 T2 3000: own t p 6.7e-07; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 5 q 4 T2 10000: own t p 6.0e-08; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 5 q 4 T2 30000: own t p 6.7e-09; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 5 q 4 T2 100000: own t p 6.0e-10; plan calls resolved 14/40, printed p 5e-267 to 3e-167; resolved with p scaled by its largest 0/40; exact zeros 1
K 5 q 4 T2 300000: own t p 6.7e-11; plan calls resolved 6/40, printed p 2e-307 to 7e-185; resolved with p scaled by its largest 0/40; exact zeros 30
K 5 q 4 T2 1e+06: own t p 6.0e-12; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 39
K 5 q 4 T2 3e+06: own t p 6.7e-13; plan calls resolved 1/40, printed p 7e-214 to 7e-214; resolved with p scaled by its largest 0/40; exact zeros 39
K 4 q 8 T2 3000: own t p 1.3e-05; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 8 T2 10000: own t p 2.2e-06; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 8 T2 30000: own t p 4.2e-07; plan calls resolved 0/40; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 8 T2 100000: own t p 7.0e-08; plan calls resolved 1/40, printed p 2e-185 to 2e-185; resolved with p scaled by its largest 0/40; exact zeros 0
K 4 q 8 T2 300000: own t p 1.3e-08; plan calls resolved 12/40, printed p 9e-307 to 5e-167; resolved with p scaled by its largest 0/40; exact zeros 3
K 4 q 8 T2 1e+06: own t p 2.2e-09; plan calls resolved 11/40, printed p 4e-290 to 2e-177; resolved with p scaled by its largest 0/40; exact zeros 20
K 4 q 8 T2 3e+06: own t p 4.2e-10; plan calls resolved 2/40, printed p 3e-289 to 1e-280; resolved with p scaled by its largest 0/40; exact zeros 37

stop.py
('thin', 4, 2) T2 60 true 4.56e-03 (se 2.1e-05) chi2 9.4e-14; resolved 100/100, their p/true 0.87-1.11, >3SE low 0 ; unresolved bound -
('thin', 4, 2) T2 150 true 1.17e-03 (se 1.1e-05) chi2 2.7e-33; resolved 100/100, their p/true 0.76-1.21, >3SE low 1 ; unresolved bound -
('thin', 4, 2) T2 300 true 4.18e-04 (se 6.4e-06) chi2 7.2e-66; resolved 100/100, their p/true 0.62-1.37, >3SE low 1 ; unresolved bound -
('thin', 4, 2) T2 500 true 1.95e-04 (se 4.4e-06) chi2 2.7e-109; resolved 36/100, their p/true 0.61-1.56, >3SE low 1 ; unresolved bound 5.9e-04-9.9e-04, below true 0, max mult 2
('thin', 4, 2) T2 1000 true 7.05e-05 (se 2.7e-06) chi2 7.1e-218; resolved 0/100, their p/true - ; unresolved bound 6.5e-04-9.6e-04, below true 0, max mult 1
('thin', 4, 2) T2 3000 true 1.52e-05 (se 1.3e-06) chi2 0.0e+00; resolved 0/100, their p/true - ; unresolved bound 6.2e-04-8.0e-04, below true 0, max mult 1
('thin', 5, 4) T2 60 true 1.66e-03 (se 1.1e-05) chi2 2.9e-12; resolved 100/100, their p/true 0.81-1.16, >3SE low 1 ; unresolved bound -
('thin', 5, 4) T2 150 true 2.63e-04 (se 4.2e-06) chi2 2.0e-31; resolved 95/100, their p/true 0.62-1.45, >3SE low 1 ; unresolved bound 9.0e-04-9.7e-04, below true 0, max mult 1
('thin', 5, 4) T2 300 true 6.32e-05 (se 2.0e-06) chi2 1.1e-63; resolved 0/100, their p/true - ; unresolved bound 6.7e-04-8.6e-04, below true 0, max mult 1
('thin', 5, 4) T2 500 true 2.15e-05 (se 1.1e-06) chi2 6.7e-107; resolved 0/100, their p/true - ; unresolved bound 6.3e-04-7.6e-04, below true 0, max mult 1
('thin', 5, 4) T2 1000 true 4.68e-06 (se 4.4e-07) chi2 3.6e-215; resolved 0/100, their p/true - ; unresolved bound 6.2e-04-7.2e-04, below true 0, max mult 1
('thin', 5, 4) T2 3000 true 2.54e-07 (se 6.2e-08) chi2 0.0e+00; resolved 0/100, their p/true - ; unresolved bound 6.2e-04-6.5e-04, below true 0, max mult 1
('dense', 60, 6) T2 20 true 1.33e-02 (se 1.9e-05) chi2 2.8e-03; resolved 6/6, their p/true 1.00-1.01, >3SE low 0 ; unresolved bound -
('dense', 60, 6) T2 40 true 8.16e-05 (se 4.0e-07) chi2 4.6e-07; resolved 6/6, their p/true 0.99-1.04, >3SE low 0 ; unresolved bound -
('dense', 60, 6) T2 60 true 9.80e-07 (se 1.5e-08) chi2 4.5e-11; resolved 6/6, their p/true 0.95-1.16, >3SE low 0 ; unresolved bound -
('dense', 60, 6) T2 80 true 2.03e-08 (se 8.2e-10) chi2 3.6e-15; resolved 5/6, their p/true 1.05-1.37, >3SE low 0 ; unresolved bound 6.2e-04-6.2e-04, below true 0, max mult 1
('dense', 60, 6) T2 120 true 2.41e-11 (se 4.2e-12) chi2 1.6e-23; resolved 0/6, their p/true - ; unresolved bound 6.2e-04-6.2e-04, below true 0, max mult 1
('dense', 60, 6) T2 200 true 2.32e-16 (se 1.3e-16) chi2 1.9e-40; resolved 0/6, their p/true - ; unresolved bound 6.2e-04-6.2e-04, below true 0, max mult 1
('dense', 100, 3) T2 20 true 5.03e-04 (se 9.4e-07) chi2 1.7e-04; resolved 6/6, their p/true 1.00-1.01, >3SE low 0 ; unresolved bound -
('dense', 100, 3) T2 40 true 4.17e-07 (se 2.9e-09) chi2 1.1e-08; resolved 6/6, their p/true 0.97-1.02, >3SE low 0 ; unresolved bound -
('dense', 100, 3) T2 60 true 8.55e-10 (se 2.2e-11) chi2 5.9e-13; resolved 6/6, their p/true 0.87-1.13, >3SE low 0 ; unresolved bound -
('dense', 100, 3) T2 80 true 3.52e-12 (se 2.4e-13) chi2 3.1e-17; resolved 3/6, their p/true 0.67-0.78, >3SE low 2 ; unresolved bound 6.2e-04-6.2e-04, below true 0, max mult 1
('dense', 100, 3) T2 120 true 2.20e-16 (se 4.7e-17) chi2 7.7e-26; resolved 1/6, their p/true 0.26-0.26, >3SE low 1 ; unresolved bound 6.2e-04-6.2e-04, below true 0, max mult 1
('dense', 100, 3) T2 200 true 5.64e-24 (se 2.8e-24) chi2 4.2e-43; resolved 0/6, their p/true - ; unresolved bound 6.2e-04-6.2e-04, below true 0, max mult 1
('dense', 24, 4) T2 20 true 1.24e-02 (se 3.1e-05) chi2 5.0e-04; resolved 6/6, their p/true 0.99-1.01, >3SE low 0 ; unresolved bound -
('dense', 24, 4) T2 40 true 4.03e-04 (se 3.3e-06) chi2 4.3e-08; resolved 6/6, their p/true 0.98-1.02, >3SE low 0 ; unresolved bound -
('dense', 24, 4) T2 60 true 3.13e-05 (se 6.7e-07) chi2 2.9e-12; resolved 6/6, their p/true 0.93-1.07, >3SE low 0 ; unresolved bound -
('dense', 24, 4) T2 80 true 4.04e-06 (se 1.8e-07) chi2 1.7e-16; resolved 5/6, their p/true 0.81-1.14, >3SE low 0 ; unresolved bound 6.3e-04-6.3e-04, below true 0, max mult 1
('dense', 24, 4) T2 120 true 1.58e-07 (se 2.0e-08) chi2 5.3e-25; resolved 1/6, their p/true 0.54-0.54, >3SE low 1 ; unresolved bound 6.2e-04-6.2e-04, below true 0, max mult 1
('dense', 24, 4) T2 200 true 1.13e-09 (se 3.7e-10) chi2 3.8e-42; resolved 0/6, their p/true - ; unresolved bound 6.2e-04-6.2e-04, below true 0, max mult 1

bound.py
4 2 T2 300 own 4.2e-04 delta 0.01: resolved 20 max mult 1 bound >= own 0 ; mean+2SE < own 1 ; bound without variance term < own 0
4 2 T2 300 own 4.2e-04 delta 0.002: resolved 20 max mult 1 bound >= own 0 ; mean+2SE < own 1 ; bound without variance term < own 0
4 2 T2 500 own 2.0e-04 delta 0.01: resolved 9 max mult 2 bound >= own 11 ; mean+2SE < own 1 ; bound without variance term < own 0
4 2 T2 500 own 2.0e-04 delta 0.002: resolved 18 max mult 2 bound >= own 2 ; mean+2SE < own 2 ; bound without variance term < own 0
4 2 T2 3000 own 1.3e-05 delta 0.01: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 8 ; bound without variance term < own 0
4 2 T2 3000 own 1.3e-05 delta 0.002: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 8 ; bound without variance term < own 0
4 2 T2 10000 own 2.2e-06 delta 0.01: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 12 ; bound without variance term < own 0
4 2 T2 10000 own 2.2e-06 delta 0.002: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 12 ; bound without variance term < own 0
4 2 T2 1e+06 own 2.2e-09 delta 0.01: resolved 7 max mult 1 bound >= own 13 ; mean+2SE < own 20 ; bound without variance term < own 0
4 2 T2 1e+06 own 2.2e-09 delta 0.002: resolved 7 max mult 1 bound >= own 13 ; mean+2SE < own 20 ; bound without variance term < own 0
5 4 T2 300 own 6.5e-05 delta 0.01: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 3 ; bound without variance term < own 0
5 4 T2 300 own 6.5e-05 delta 0.002: resolved 0 max mult 2 bound >= own 20 ; mean+2SE < own 3 ; bound without variance term < own 0
5 4 T2 500 own 2.4e-05 delta 0.01: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 5 ; bound without variance term < own 0
5 4 T2 500 own 2.4e-05 delta 0.002: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 5 ; bound without variance term < own 0
5 4 T2 3000 own 6.7e-07 delta 0.01: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 16 ; bound without variance term < own 0
5 4 T2 3000 own 6.7e-07 delta 0.002: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 16 ; bound without variance term < own 0
5 4 T2 10000 own 6.0e-08 delta 0.01: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 20 ; bound without variance term < own 0
5 4 T2 10000 own 6.0e-08 delta 0.002: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 20 ; bound without variance term < own 0
5 4 T2 1e+06 own 6.0e-12 delta 0.01: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 20 ; bound without variance term < own 0
5 4 T2 1e+06 own 6.0e-12 delta 0.002: resolved 0 max mult 1 bound >= own 20 ; mean+2SE < own 20 ; bound without variance term < own 0
rows 500 terms 3 units drawn 287
rows 1000 terms 5 units drawn 541
last term, 20000 and 5000 at .01: 0.0006181679344939956 0.0024730427129316702 at .002: 0.000805945079801906

```

## Remediation, plan rev 7

| finding | verdict | what changed |
| --- | --- | --- |
| 1 | adopted | the relative error reads the averages divided by their largest. The test checks the reported p-value, flagged or not, with the unscaled error as a mutation |
| 2 | adopted | delta is 0.01/5, and the text says 0.99 over the draws |
| 3 | adopted | both tests are named, the second with one cached reference |
| 4 | adopted | section 2 says which tests print a bound, and how it combines with the Hotelling p-value |
| 5 | adopted | a direct check of the formula |
| 6 | adopted | sections 3 and 4 |

## Check of rev 7

Only the changed lines of rev 7 (the uncommitted diff on `plan.md`) were checked, against sections 2 to 4, 6 and 7. Code at `f82cf47f`. 2026-12-24.

| finding | resolved | note |
| --- | --- | --- |
| 1 underflow | yes | On the 5-row, 4-term design at `T^2` = 100,000 the scaled rule calls 0 of 40 seeds resolved, and the unscaled one 14 of 40. Also 0 of 40 at 10,000 and at 1,000,000. With the scaled rule the reported p-value is at least the thin term's own in all 120 runs. Section 4 now checks the reported value, flagged or not. One word is loose: finding 8 |
| 2 confidence | yes | delta = 0.01/5 over at most five looks (the first and four doublings) gives 0.99. The last term at delta = 0.002 is 8.06e-04 at 20,000 matrices, so "about p < 0.0008" is right. It is 3.2e-03 at 5,000 and 1.6e-03 at 10,000, so fits that start at 5,000 double twice and reach the same number, inside the stated factor of 16 |
| 3 two more tests | yes | Both names, both lines and the helper's line are right. The cost of the second is still open: finding 7 |
| 4 which tests print a bound | yes | Agrees with "Small units", with the rule under 40 clusters and with `p_value_is_bound` in section 3 |
| 5 variance term | yes | The hand-computed check sees the term |
| 6 `d_e` mutation, `design_df` | yes | Limited to the designs with one term on five clusters. There section 2 gives 0% to 1.7% or a refusal, so the floor of 0.03 catches it. The `ParameterEstimate` row names the field and agrees with the joint-test row, the median row and section 6 |

New findings:

7. *Minor. One cached reference does not make the size test cheap.* The draws take only 0.05 s at five clusters and three terms. Each p-value then averages 160,000 chi-square tails, which takes about 0.019 s, so 4,000 calls still take about 76 s. *Fix:* let the test read the p-value from a cached table over `T^2`, or make far fewer calls through the real function and widen the binomial margin. The size itself is safe: the reference rejects 5.0% on this design, and the larger of the two p-values 0.5%.
8. *Nit. "Both are computed on the averages divided by their largest".* "Both" can be read to include the p-value that is printed. Say that only the resolved check uses `r`, and that the printed p-value and the bound use the undivided averages.

No contradiction with the rest of the plan was found.

**Verdict: implement.** No blocker or major is open. Findings 7 and 8 can be settled while implementing.

Both new findings (7, 8) are adopted in rev 7: the size test reads a cached table over `T^2`, and only the resolved check reads the scaled averages.
