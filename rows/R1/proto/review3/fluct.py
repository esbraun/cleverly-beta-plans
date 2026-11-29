# Review 3: does the logistic fluctuation move D-Qwrong's bias on law NA relative to the first-order
# remainder that rev-3 napoint.py gates on?  Per draw (training fold 0.9 n, default learner, CV over
# the six-value grid), per arm a: first-order E[g_a (ah - a0)(Q0 - Qbar)] (napoint.py's statistic)
# and the TMLE bias given ah with the per-arm epsilon solved from the population score
# E[g_a ah (Q0 - expit(logit Qbar + eps ah))] = 0 (review2/limitfluct.py method, alpha-bar replaced
# by the fitted ah): bias = E[Q* - Q0].  Same for C-additive.  Also prints the variance of the
# influence function at the main-terms limit Qbar (what the study's MC SD estimates) against the
# efficient variance that napoint.py uses for its 99% half-widths.
# usage: fluct.py R    (run from any directory)
import sys
from scipy.optimize import brentq
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
R=int(sys.argv[1]); rng=np.random.default_rng(2026); law="NA"
g1=ex(LAWS[law][0]()); PA={1:g1,0:1-g1}; Q0={a:ex(LAWS[law][1](a)) for a in (1,0)}
Qb=main_terms_limit(law); Vs=variances(law); lgt=lambda p: np.log(p/(1-p))
# IF variance at Qbar with alpha0 (the D-Qwrong / C-additive limit influence function)
psi={a:np.sum(pw*Q0[a]) for a in (1,0)}
def vwrong(a):
    return np.sum(pw*((Qb[a]-psi[a])**2+(Q0[a]*(1-Q0[a])+(Q0[a]-Qb[a])**2)/PA[a]+2*(Qb[a]-psi[a])*(Q0[a]-Qb[a])))
v1,v0=vwrong(1),vwrong(0)
# ATE: cross term of the two arm IFs
cov=np.sum(pw*((Q0[1]-psi[1])*(Q0[0]-psi[0])-(Q0[1]-Qb[1])*(Q0[0]-Qb[0])))
vate=v1+v0-2*cov
print(f"IF variance at Qbar: ey1 {v1:.3f} (efficient {Vs['ey1']:.3f}); ey0 {v0:.3f} ({Vs['ey0']:.3f}); ate {vate:.3f} ({Vs['ate']:.3f})")
def tmle_bias(ah,a):
    sc=lambda e: np.sum(pw*PA[a]*ah*(Q0[a]-ex(lgt(Qb[a])+e*ah)))
    e=brentq(sc,-5,5); return np.sum(pw*(ex(lgt(Qb[a])+e*ah)-Q0[a])),e
NS=(1000,2000,4000); OUT={}
for n in NS:
    m=int(0.9*n); J=max(4,int(m**0.2))
    for r in range(R):
        W,A,_=sample(m,law,rng)
        for d,mk in (("cos",lambda X: cos_dense(X,W,J)),("add",lambda X: add_dict(X,W))):
            Bs=mk(W); Bq=mk(Wq); fo={}; tm={}; ep={}
            for a in (1,0):
                sel,f=cv_fit(Bs*(A==a)[:,None],Bs,rng); ah=Bq@f[sel]
                fo[a]=np.sum(pw*PA[a]*(ah-1/PA[a])*(Q0[a]-Qb[a])); tm[a],ep[a]=tmle_bias(ah,a)
            for k,x,y in (('ey1',fo[1],tm[1]),('ey0',fo[0],tm[0]),('ate',fo[1]-fo[0],tm[1]-tm[0])):
                OUT.setdefault((d,k,n),[]).append((x,y))
            OUT.setdefault((d,'eps',n),[]).append((ep[1],ep[0]))
for n in NS:
    for d in ("cos","add"):
        e=np.array(OUT[(d,'eps',n)])
        line=[]
        for k in ('ey1','ey0','ate'):
            v=np.array(OUT[(d,k,n)]); diff=v[:,1]-v[:,0]
            line.append(f"{k} first {v[:,0].mean():+.5f} tmle {v[:,1].mean():+.5f} diff {diff.mean():+.5f}±{diff.std()/np.sqrt(len(diff)):.5f}")
        print(f"n={n} {'D-Qwrong ' if d=='cos' else 'C-additive'} eps1 {e[:,0].mean():+.3f} eps0 {e[:,1].mean():+.3f} | "+"; ".join(line))
