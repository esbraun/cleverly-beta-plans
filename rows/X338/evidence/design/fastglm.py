"""Own one-step versions of the small-bound and auto fits on O, C8 and I8, checked against the library."""
import numpy as np,sys,json,time
from tests.studies import _msm_cumulative_bound_law as law
sig=lambda x:1/(1+np.exp(-np.clip(x,-35,35)))
def logit(X,y,w=None,it=12):
    b=np.zeros(X.shape[1])
    for _ in range(it):
        p=sig(X@b); v=p*(1-p); r=y-p
        if w is not None: v=v*w; r=r*w
        s=np.linalg.solve(X.T@(v[:,None]*X)+1e-10*np.eye(len(b)),X.T@r); b+=s
        if abs(s).max()<1e-9: break
    return b
def O(fr,bound):
    n=len(fr); W=fr.W.values; A=fr.A1.values; L=fr.L2.values; B=fr.A2.values; Y=fr.Y.values; one=np.ones(n)
    H1=np.column_stack([one,W]); g1=sig(H1@logit(H1,A)); H2=np.column_stack([one,W,A,L]); g2=sig(H2@logit(H2,B))
    cur=[];raws=[]
    for a,b in law.ARMS.values():
        HL=np.column_stack([one,W,L]); f1=A==a; f2=f1&(B==b)
        Q2=sig(HL@logit(HL[f2],Y[f2])); p1=g1 if a else 1-g1; p2=p1*(g2 if b else 1-g2)
        h1=1/np.maximum(p1,bound); h2=1/np.maximum(p2,bound)
        lo=lambda q:np.log(q/(1-q))
        # targeting with weights
        e=0.
        for _ in range(8): q=sig(lo(Q2[f2])+e); e+=(h2[f2]*(Y[f2]-q)).sum()/(h2[f2]*q*(1-q)).sum()
        Q2=sig(lo(Q2)+e); Q1=sig(H1@logit(H1[f1],Q2[f1])); e=0.
        for _ in range(8): q=sig(lo(Q1[f1])+e); e+=(h1[f1]*(Q2[f1]-q)).sum()/(h1[f1]*q*(1-q)).sum()
        Q1=sig(lo(Q1)+e); cur.append((Q1,f1*h1*(Q2-Q1)+f2*h2*(Y-Q2)))
    X=[np.column_stack([one]+[one*(k==j) for j in(1,2,3)]+[W]) for k in range(4)]
    G=np.linalg.inv(sum(x.T@x for x in X)/n); be=G@sum(x.T@q for x,(q,_) in zip(X,cur))/n
    D=sum(x*((q+u-x@be)[:,None]) for x,(q,u) in zip(X,cur))@G
    return be,np.sqrt(D.var(0,ddof=1)/n)
def Q(fr,rng,bound=1e-6):
    n=len(fr); W=fr.W.values; S=fr.S.values; A=fr.A1.values; C=fr.C1.values==1; one=np.ones(n)
    L=np.nan_to_num(fr.L2.values); B=np.nan_to_num(fr.A2.values); Y=np.nan_to_num(fr.Y.values)
    fold=rng.permutation(n)%2; H=np.column_stack([one,W,S,A]); H2=np.column_stack([H,L])
    r=np.zeros(n); g=np.zeros(n); q=np.zeros((2,n))
    for v in(0,1):
        t=fold!=v; e=~t
        r[e]=sig(H[e]@logit(H[t],C[t]*1.)); u=t&C; g[e]=sig(H2[e]@logit(H2[u],B[u]))
        for b in(0,1): z=u&(B==b); q[b,e]=sig(H2[e]@logit(H2[z],Y[z]))
    k=1/np.maximum(r,bound); lo=lambda x:np.log(x/(1-x)); U=np.zeros((2,n)); X=np.column_stack([one,W])
    for b in(0,1):
        z=C&(B==b); h=k*(1/(g if b else 1-g)); e=np.zeros(2)
        for _ in range(12):
            p=sig(lo(q[b][z])+X[z]@e); e+=np.linalg.solve(X[z].T@((h[z]*p*(1-p))[:,None]*X[z]),X[z].T@(h[z]*(Y[z]-p)))
        q[b]=sig(lo(q[b])+X@e); U[b]=z*(1/(g if b else 1-g))*(Y-q[b])
    d=q[1]-q[0]; du=U[1]-U[0]
    # inner
    Xc=X[C];kc=k[C];N=C.sum(); Gi=np.linalg.inv(Xc.T@(kc[:,None]*Xc)/N); bi=Gi@(Xc.T@(kc*d[C]))/N
    Di=Xc*(kc*(d[C]+du[C]-Xc@bi))[:,None]@Gi; out=[bi[1],np.sqrt(Di[:,1].var(ddof=1)/N)]
    m=np.zeros((n,2))
    for v in(0,1):
        t=(fold!=v)&C; e=fold==v
        for j in(0,1): m[e,j]=H[e]@np.linalg.lstsq(H[t],(X[:,j]*d)[t],rcond=None)[0]
    psi=m+(C*k)[:,None]*(X*(d+du)[:,None]-m); G=np.linalg.inv(X.T@X/n); bo=G@psi.mean(0)
    Do=(psi-X*(X@bo)[:,None])@G; return out+[bo[1],np.sqrt(Do[:,1].var(ddof=1)/n)]
if __name__=="__main__":
    np.seterr(all='ignore')
    if sys.argv[1]=="check":
        from tests.studies import msm_cumulative_bound as st
        for i in range(4):
            fr=law.draw("O",np.random.default_rng([5,i])); f=law.fit("O",fr,1e-6,1,1); a=O(fr,1e-6); v=list(f.estimates.values())
            print("O",[round(x.psi,5) for x in v],a[0].round(5),[round(x.plugin_std_error,5) for x in v],a[1].round(5))
            fr=law.draw("I8",np.random.default_rng([6,i])); f=law.fit("I8",fr,1e-6,1,1); a=Q(fr,np.random.default_rng(i))
            v=f["blip_projection[A2:1.0:W]"];w=f.node_fit(2)["msm_regimen[1.0:W]"]
            print("Q inner",w.psi,w.plugin_std_error,"outer",v.psi,v.plugin_std_error,"mine",np.round(a,5))
    else:
        t0=time.time(); TO=np.array(list(law.truth("O").values())); r=[]
        for i in range(int(sys.argv[2])):
            fr=law.draw("O",np.random.default_rng([15,i])); a=O(fr,1e-6); c=O(fr,"auto"=="x" or .00953); r.append(np.r_[abs(a[0]-TO)<=1.96*a[1],abs(c[0]-TO)<=1.96*c[1]])
        r=np.array(r,float); print("O n",len(r),"ref",r[:,:5].mean(0),"auto",r[:,5:].mean(0),"always lost",(r[:,3]>r[:,8]).mean(),time.time()-t0,flush=True)
        t0=time.time(); T=law.truth("C8")["W"]; r=[]
        for i in range(int(sys.argv[3])):
            rg=np.random.default_rng([16,i]); r.append(Q(law.draw("I8",rg),rg))
        r=np.array(r); np.save("q.npy",r)
        for nm,j in(("I8",0),("C8",2)): print(nm,len(r),"cov",(abs(r[:,j]-T)<=1.96*r[:,j+1]).mean(),"bias",r[:,j].mean()-T,"+-",r[:,j].std()/len(r)**.5,"ratio",np.sqrt((r[:,j+1]**2).mean())/r[:,j].std(),time.time()-t0)
