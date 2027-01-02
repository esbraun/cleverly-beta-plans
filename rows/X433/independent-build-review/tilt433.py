import sys,os,warnings; warnings.simplefilter("ignore")
P="/home/user/plans-x399/rows"; sys.path[:0]=[f"{P}/X426/independent-plan-review",f"{P}/X424/independent-plan-review",f"{P}/X399/independent-plan-review"]
import numpy as np, inspect, mar, targeted as T
H=T.H
src=inspect.getsource(T.bound)
def r(a,b):
    global src; assert src.count(a)==1,a; src=src.replace(a,b)
r("def bound(arm, nat, alpha, B, O, mode):","def bound2(arm, nat, alpha, B, O, mode, par, I, N):")
r("b, cc = -1 / O, B / O**2","b, cc = (-1., 1.) if par else (-1 / O, B / O**2)\n    S = z*np.sqrt(np.sum((b*I+cc*N)**2))")
r("""                    if O1 > 1e-12:
                        reach = max(reach, abs(B / O - B1 / O1))""","""                    if par or O1 > 1e-12:
                        D = abs((O1-B1)-(O-B)) if par else abs(B / O - B1 / O1)
                        reach = max(reach, D)
                        if seen not in (0, 1):
                            S1 = S if par else z*np.sqrt(np.sum((-I/O1+B1/O1**2*N)**2))
                            reach = max(reach, np.sqrt(max(0., (D+S1)**2-S**2)))""")
exec("from __future__ import annotations\n"+src,T.__dict__)
G={}
def att(e,arm,nat,B,O,**k):
    old=T.ORIG(e,arm,nat,B,O,**k)
    if nat.tilt is None or not np.any(nat.tilt): return old
    par=e.scale!="fraction"; I,N=k["iid"]; n=len(I)
    b,c=(-1.,1.) if par else (-1/O,B/O**2)
    w=T.bound2(arm,nat,e.alpha,B,O,"targ",par,I,N); g=G.setdefault((e.scale,),[0,0,0,0,0])
    g[0]=max(g[0],abs(w-old._contrast.bound)/(1e-12+w)); g[1]+=w>0; g[2]+=1
    g[3]=max(g[3],np.abs(e.influence_curve/n-(b*I+c*N)).max()/np.abs(e.influence_curve/n).max())
    plain=T.ORIG(e,arm,nat,B,O,**{**k,"iid":None}); g[4]+=old._contrast.bound>plain._contrast.bound*(1+1e-9)
    return old
T.R_.attributable=att; T.MODE[0]="main"
from cleverly.sensitivity.missingness import missingness_tilt
lr=lambda: mar.LogisticRegression(C=1e6,max_iter=500)
name,a,b,cf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=="1"
for i in range(a,b):
    d,cov,_,m=mar.draw(name,i); o=mar.c.ix if cov==["W"] else lr
    f=mar.c.TMLE(outcome_learner=o(),treatment_learner=lr(),missingness_learner=o(),cross_fit=cf,n_folds=5,simultaneous=False,random_state=i,estimands=("par","paf")).fit(d,delta="R",outcome="Y",treatment="A",covariates=cov).single()
    missingness_tilt(f,[-1.,2.]).to_frame()
print(name,cf,{k:(f"{v[0]:.0e}",int(v[1]),v[2],f"curve {v[3]:.0e}","wider",int(v[4])) for k,v in G.items()})
