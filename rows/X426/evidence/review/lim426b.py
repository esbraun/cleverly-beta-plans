import sys; P="/home/user/plans-x399/rows/X426/independent-plan-review"; sys.path.insert(0,P)
import warnings; warnings.simplefilter("ignore")
import inspect,mar,numpy as np
# my calculation with the repaired rule for empty cuts of means and differences
s=inspect.getsource(mar.added)
def r(a,b):
    global s; assert s.count(a)==1,a; s=s.replace(a,b)
r("b_ = lin if kind in","b_ = EMPTY(kind, x, y, X, Y, d, v1, var0, z, qq * ms[e], vv) if kind in (\"ate\", \"ey0\", \"ey1\") else lin if kind in")
def EMPTY(kind,x,y,X,Y,d,v1,var0,z,floor,vv):
    empty=np.isnan(vv); f=floor**2; S=np.sqrt(var0)
    if kind=="ate": return max(f,(np.sqrt(d)+z*S)**2-z*z*var0 if empty else d)
    u,U=(x,X) if kind=="ey1" else (y,Y)
    ok=0<u<1 and 1e-13<U<1-1e-13
    if ok:
        D=abs(mar.logit(U)-mar.logit(u))*u*(1-u); S1=S*u*(1-u)/(U*(1-U))
    else: D=np.sqrt(d); S1=S
    return max(f,(D+z*S1)**2-z*z*var0 if empty else max(d,D*D))
mar.EMPTY=EMPTY; exec("from __future__ import annotations\n"+s,mar.__dict__)
name,a,b,cf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=="1"
lr=lambda: mar.LogisticRegression(C=1e6,max_iter=500)
bad={k:[0,0.,0] for k in mar.KINDS}
for i in range(a,b):
    d,cov,_,m=mar.draw(name,i); o=mar.c.ix if cov==["W"] else lr
    f=mar.c.TMLE(outcome_learner=o(),treatment_learner=lr(),missingness_learner=o(),cross_fit=cf,n_folds=5,simultaneous=False,random_state=i,estimands=("ey0","ey1","ey_obs","ate","rr","or")).fit(d,delta="R",outcome="Y",treatment="A",covariates=cov).single()
    for k in mar.KINDS:
        e=f.ratio("ey0","ey_obs",kind="rr") if k=="nat" else f[k]
        want=max(0,mar.added(f,k)[0][4]); got=e._mar.gross if e._mar else 0.
        q=bad[k]; q[0]+=1; q[1]=max(q[1],abs(want-got)/(1+want)); q[2]+=want>0
print(name,cf,{k:(n,f"{x:.1e}",int(p)) for k,(n,x,p) in bad.items()})
