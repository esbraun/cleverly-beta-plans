import sys, warnings, itertools; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from cleverly import effect_curves as ec
from tests.unit.test_score_silent_cells import assess
L=np.longdouble
def lse(x): x=np.asarray(x,L); return np.where(x>0,x+np.log1p(np.exp(-np.abs(x))),np.log1p(np.exp(-np.abs(x))))
def ex(x): x=np.asarray(x,L); return np.where(x>=0,1/(1+np.exp(-np.abs(x))),np.exp(-np.abs(x))/(1+np.exp(-np.abs(x))))
def solve2(G,B):  # B (n,2)
    det=G[0,0]*G[1,1]-G[0,1]*G[1,0]; inv=np.array([[G[1,1],-G[0,1]],[-G[1,0],G[0,0]]],L)/det
    return B@inv.T
def data(seed,n,kind):
    r=np.random.default_rng(seed); W=r.uniform(-1,1,n); S=r.normal(size=n)*.4+.3*W; Z=np.sin(2*W)+.2*S
    A=r.binomial(1,1/(1+np.exp(-.5*W))); Y=r.binomial(1,1/(1+np.exp(.4-.6*W-A*(.3+.8*S))))*1.
    d=pd.DataFrame(dict(Y=Y,A=A,W=W,S=S,Z=Z,psu=np.arange(n)%50,wt=np.where(np.arange(n)%9==0,0.,1+r.integers(0,3,n))))
    kw={}
    if kind in("weights","both"): kw["weights"]="wt"
    if kind in("cluster","both"): kw["cluster"]="psu"
    if kind=="missing": d.loc[r.random(n)<.1,"Y"]=np.nan; d["D"]=d.Y.notna().astype(int); kw["missingness"]="D"
    return d,kw
worst={}
def note(k,v): worst[k]=max(worst.get(k,0.),float(v))
for (kind,scale,(u,l)) in itertools.product(["iid","weights","cluster","both","missing"],["difference","log_ratio"],[(1,0),(1e-11,0),(1e11,0),(1e-4,3.)]):
    d,kw=data(3,700,kind); d["S"]=l+u*d.S; d["Z"]=d.Z/u if l==0 else d.Z+l
    got={}
    st,sb,sp=ec._target_scores,ec._score_block,ec._PairLoading
    ec._target_scores=lambda *a,**k:got.setdefault("t",st(*a,**k))
    ec._score_block=lambda *a:got.setdefault("b",[]).append(a) or sb(*a)
    try: res=assess(d,scale,**kw)
    except Exception as e: print(kind,scale,u,l,type(e).__name__,str(e)[:90]); continue
    finally: ec._target_scores,ec._score_block=st,sb
    p=got["t"].pooled; w=np.asarray(d.wt if "weights" in kw else np.ones(len(d)),L); w=w/w.mean()
    m=lambda x:np.mean(w*x)
    qt,qr,wt,wr,y=[np.asarray(x,L) for x in(p.q_t,p.q_r,p.weight_t,p.weight_r,p.y)]
    dt=qt+wt*(y-qt); dr=qr+wr*(y-qr); aug=[];pl=[]
    for nm,b in zip("SZ",got["b"]):
        s=np.asarray(d[nm],L); on=w>0; c=m(s); sd=np.sqrt(m((s-c)**2)); z=(s-c)/sd; phi=np.column_stack([np.ones(len(s),L),z])
        if scale=="difference":
            tau=qt-qr; ate=m(tau); risk=m(s*s-2*s*tau); a=s*s-2*s*(dt-dr); cur=w*(a-risk+2*ate*(dt-dr-ate)); psi=risk+ate**2
            G=(phi*w[:,None]).T@phi/len(s); bz=solve2(G,(m(phi[:,0]*tau),m(phi[:,1]*tau))*np.ones(2,L)[None])[0]; C=solve2(G,w[:,None]*phi*(dt-dr-phi@bz)[:,None])
            pl.append((s*s-2*s*tau,a))
        else:
            c0=np.log(m(qt)/m(qr)); f=lambda t,A,B:A*lse(-t)+B*lse(t); cc=np.full(len(s),c0)
            psi=m(f(s,qt,qr))-m(f(cc,qt,qr)); cur=w*((f(s,dt,dr)-m(f(s,qt,qr)))-(f(cc,dt,dr)-m(f(cc,qt,qr))))
            bz=np.zeros(2,L)
            for _ in range(60):
                e=ex(phi@bz); g=np.array([m(phi[:,k]*((qt+qr)*e-qt)) for k in(0,1)]); J=(phi*(w*(qt+qr)*e*(1-e))[:,None]).T@phi/len(s); bz=bz-solve2(J,g[None])[0]
            e=ex(phi@bz); C=-solve2(J,w[:,None]*phi*((dt+dr)*e-dt)[:,None]); pl.append((f(s,qt,qr),f(s,dt,dr)))
        T=np.array([[1,-c/sd],[0,1/sd]],L); bs=T@bz; Cs=C@T.T; g=b
        se=lambda x:np.sqrt(np.mean(x**2)/len(s)); k=f"{scale[:4]} "
        note(k+"risk pt/SE",abs(g[1]-psi)/se(cur)); note(k+"risk curve",np.max(abs(g[2]-cur))/np.std(cur))
        for j,q in enumerate(("int","slope")): note(k+q+" pt/SE",abs(g[3][j]-bs[j])/se(Cs[:,j])); note(k+q+" curve",np.max(abs(g[4][:,j]-Cs[:,j]))/np.std(Cs[:,j]))
        # solved equation of each calibration, in SE
        note(k+"score eq/SE",max(abs(np.mean(C[:,j]))/se(C[:,j]) for j in(0,1)))
        r=w*(cur*0+ (wt*(y-qt)*0)); 
    psi=m(pl[0][0]-pl[1][0]); cur=w*(pl[0][1]-pl[1][1]-psi); e=res.compared and [v for k,v in res.estimates.items() if "-" in k][0]
    note(scale[:4]+" pair pt/SE",abs(e.psi-psi)/np.sqrt(np.mean(cur**2)/len(cur)))
    note(scale[:4]+" pair SE vs first-order",abs(e.plugin_std_error/float(np.sqrt(np.sum(np.bincount(np.asarray(d.psu),(cur).astype(float))**2) if "cluster" in kw else np.sum(cur**2))/len(cur))-1))
for k,v in worst.items(): print(f"{k:36s}{v:.2e}")
