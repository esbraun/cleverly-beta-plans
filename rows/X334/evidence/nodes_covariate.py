"""The added variance of a contrast over two binary nodes with a binary covariate L between them, so that a fit also has a residual of the
node 1 regression. Known mechanism, saturated regressions, vectorised over draws. Both policies are stochastic and may read L at node 2.
Rules: mover = today; none = nothing added; rev8 = plain squares in V and one sum; rev9 = the credit factor of a unit's whole signed sum, and
the nodes added as SEs (hidden_variance.added). Printed: laws, laws under .93, under .92, lowest; the SE factors; the worst laws of rev9.
Arguments: laws, draws, seed, kind (any, tilt, cancel). With "check" it compares 40 draws with the reference."""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore")
H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence-review")]
import numpy as np,pandas as pd,itertools
from multiprocessing import get_context
from cand import candidates
from nodes_search import reach
from hidden_variance import added
Z=1.959963984540054
C=np.array(list(itertools.product((0,1),repeat=3)));A1,L,A2=C.T;IX={tuple(c):i for i,c in enumerate(C)}
pr=lambda p,a:np.where(a==1,p,1-p)
def fit(n,l,g1,g2,p1,p0,N,E):
    """N, E: draws x 8 cells (a1, l, a2) of rows and events. p1, p0: (chance at node 1, chances at node 2 for L = 0 and 1)."""
    R=len(N);yb=np.divide(E,N,out=np.zeros_like(E),where=N>0);NL=np.stack([N[:,(A1==a)&(L==b)].sum(1) for a,b in zip(A1,L)],1);NA=np.stack([N[:,A1==a].sum(1) for a in A1],1);lh=NL/NA
    G1=pr(g1,A1);G2=pr(g2[L],A2);out={}
    for nm,(u,v) in(("1",p1),("0",p0)):
        v=np.asarray(v);q2=yb[:,[IX[a,b,0] for a,b in zip(A1,L)]]*(1-v[L])+yb[:,[IX[a,b,1] for a,b in zip(A1,L)]]*v[L]
        q1=sum(np.where(L==b,lh*q2,0)[:,[IX[a,b,0] for a in A1]] for b in(0,1));out[nm]=dict(w1=pr(u,A1)/G1,w=pr(u,A1)*pr(v[L],A2)/G1/G2,r=q2-q1,q1=q1,psi=u*q1[:,4]+(1-u)*q1[:,0],v=v)
    o,z=out["1"],out["0"];gr=[] # node, sign, mass, order c, followers' H, weight of node 1 residual, r, prediction node k
    for lev in(0,1):
        d=pr(p1[0],lev)-pr(p0[0],lev)
        if abs(d)>1e-12:
            f=o if d>0 else z;at=A1==lev;gr.append((1,np.sign(d),np.full(8,abs(d)),np.full(8,abs(d)/pr(g1,lev)),np.where(at,abs(d)/G1*pr(f["v"][L],A2)/G2,0),np.where(at,abs(d)/G1,0),f["r"],f["q1"][:,[IX[lev,0,0]]*8]))
        d=pr(np.asarray(p1[1]),lev)-pr(np.asarray(p0[1]),lev);s=np.minimum(pr(p1[0],A1),pr(p0[0],A1))/G1
        for sg in(1,-1):
            m=np.where(sg*d[L]>1e-12,s*abs(d[L]),0)
            if m.any(): gr.append((2,sg,m,m/pr(g2[L],lev),np.where(A2==lev,m/G2,0),np.zeros(8),0.,yb[:,[IX[a,b,lev] for a,b in zip(A1,L)]]))
    return yb,o,z,gr
def parts(n,yb,gr,N,E):
    F=N-E;R=len(N);es=[];rs=[]
    for k,sg,M,c,H,w,r,Q in gr:
        use=M>0;fol=H>0;o1,o0=E*fol,F*fol;B=lambda o,u:np.where(u,o,-np.inf)*np.ones((R,1));x=np.maximum.reduce([reach(B(c,use),N*M,o1,o0,n),reach(B(-Q,use),N*M,o1,o0,n,0),reach(B(Q,use),N*M,o1,o0,n,1)])
        if k==1: x=np.maximum.reduce([x,reach(B(H,fol),N*H,o1,o0,n),reach(B(-yb,fol&(N>0)),N*H,o1,o0,n,0),reach(B(yb,fol&(N>0)),N*H,o1,o0,n,1)])
        rs.append((x/Z)**2);es.append((H*(1-yb)+w*r,H*(0-yb)+w*r))
    out={}
    S=[sum(e[j]**2 for e in es) for j in(0,1)];t=[sum(g[1]*e[j] for g,e in zip(gr,es)) for j in(0,1)];f=[np.minimum(1,np.divide(a**2,b,out=np.ones_like(b),where=b>0)) for a,b in zip(t,S)]
    pl=0.;nd={1:np.zeros(R),2:np.zeros(R)}
    for g,e,x in zip(gr,es,rs):
        pl=pl+np.maximum(0,x-((E*e[0]**2+F*e[1]**2).sum(1))/n**2);nd[g[0]]+=np.maximum(0,x-((E*f[0]*e[0]**2+F*f[1]*e[1]**2).sum(1))/n**2)
    return pl,(np.sqrt(nd[1])+np.sqrt(nd[2]))**2
def sample(n,l,g1,g2,q,R,rng):
    pc=pr(g1,A1)*pr(l[A1],L)*pr(g2[L],A2);N=rng.multinomial(n,pc,R).astype(float);return N,rng.binomial(N.astype(int),q).astype(float)
def draw(n,l,g1,g2,p1,p0,q,R,rng):
    v=lambda p:sum(pr(p[0],A1)*pr(l[A1],L)*pr(np.asarray(p[1])[L],A2)*q);tr=v(p1)-v(p0);N,E=sample(n,l,g1,g2,q,R,rng);k=(N>0).all(1);N,E=N[k],E[k];F=N-E
    yb,o,z,gr=fit(n,l,g1,g2,p1,p0,N,E);c=lambda y,x:x["w"]*(y-yb)+x["w1"]*x["r"];I1,I0=[c(y,o) for y in(1,0)],[c(y,z) for y in(1,0)];D=[a-b for a,b in zip(I1,I0)];mo=lambda x,j:(E*x[0]**j+F*x[1]**j).sum(1)
    s2=np.maximum(mo(D,2),1e-300);vv=s2/n/n;acc=mo(D,3)/(6*s2**1.5);nu=2/np.maximum(mo(D,4)/s2**2-1/n,1e-12);v1,v0=mo(I1,2)/n/n,mo(I0,2)/n/n;a,b=o["psi"],z["psi"];pl,nd=parts(n,yb,gr,N,E)
    ok=(v1>0)&(v0>0)&(vv>1e-12*np.maximum(v1,v0))&(a>0)&(a<1)&(b>0)&(b<1);r=np.clip((v1+v0-vv)/2/np.sqrt(np.maximum(v1*v0,1e-300)),-1,1)
    ci=lambda x:candidates(a-b,np.sqrt(x),a,np.sqrt(v1),b,np.sqrt(v0),r,acc,nu);J=ci(vv);I=dict(mover=J["mover"],none=J["skew_t"],rev8=ci(vv+pl)["skew_t"],rev9=ci(vv+nd)["skew_t"])
    return {**{k:((i[0]<=tr)&(tr<=i[1]))[ok].mean() for k,i in I.items()},"ok":ok.mean()*k.mean(),"f8":np.sqrt(1+pl/vv)[ok].mean(),"f9":np.sqrt(1+nd/vv)[ok].mean()}
def law(s,seed,kind):
    rng=np.random.default_rng([seed,s,7]);n=int(rng.choice([1000,3000,8000]));c=[.1,.2,.3,.4,.5,.6,.7,.8,.9];l=rng.choice([.1,.3,.5,.8],2);g1=rng.choice([.2,.3,.5,.7]);g2=rng.choice([.1,.2,.3,.5,.7],2)
    p1=(rng.choice(c),rng.choice(c,2));p0=(rng.choice(c),rng.choice(c,2))
    if kind=="tilt": o=rng.choice([.3,.5,2,3]);t=lambda g:o*g/(o*g+1-g);p0=(g1,g2);p1=(t(g1),t(g2))
    if kind=="cancel": a=rng.uniform(.5,.95);d=rng.uniform(.3,.95);b=rng.uniform(.05,.95*min(1,d/a),2);p1=(a,b);p0=(d,a*b/d)
    return n,l,g1,g2,p1,p0,10**rng.uniform(-3.3,-.1,8)
def one(a):
    s,R,seed,kind=a;x=law(s,seed,kind)
    if x[4][0]==x[5][0] and (np.asarray(x[4][1])==np.asarray(x[5][1])).all(): return None
    d=draw(*x,R,np.random.default_rng([seed,s,1]))
    return None if not d["ok"]>.8 else dict(s=s,n=x[0],g1=x[2],**d)
def check():
    big=0
    for s in range(40):
        n,l,g1,g2,p1,p0,q=law(s,3,("any","tilt","cancel")[s%3]);N,E=sample(n,l,g1,g2,q,1,np.random.default_rng(s))
        if not (N>0).all(): continue
        yb,o,z,gr=fit(n,l,g1,g2,p1,p0,N,E);b=parts(n,yb,gr,N,E)[1][0];ix=np.repeat(np.arange(8),N[0].astype(int));Y=np.concatenate([np.r_[np.ones(int(e)),np.zeros(int(m-e))] for m,e in zip(N[0],E[0])]);G=[]
        for k,sg,M,c,H,w,r,Q in gr:
            f=H[ix]>0;G.append(dict(node=k,sign=sg,e=H[ix]*(Y-yb[0][ix])+(w*r)[0][ix] if k==1 else H[ix]*(Y-yb[0][ix]),mass=M[ix],g=np.where(M>0,M/c.clip(1e-300),1)[ix],y=np.where(f,Y,np.nan),Q=np.broadcast_to(Q,(1,8))[0][ix],**(dict(H=H[ix],last=yb[0][ix]) if k==1 else {})))
        a=added(G,n);big=max(big,abs(a-b)/max(a,b,1e-300));
    print("largest relative difference from the reference %.1e"%big)
if __name__=="__main__":
    if sys.argv[1]=="check": check();sys.exit()
    n,R,seed=map(int,sys.argv[1:4]);kind=sys.argv[4]
    with get_context("spawn").Pool(4) as p:T=pd.DataFrame([x for x in p.map(one,[(s,R,seed,kind) for s in range(n)],chunksize=8) if x])
    print(kind,len(T),"laws |"," | ".join("%s: %d, %d, %.3f"%(c,(T[c]<.93).sum(),(T[c]<.92).sum(),T[c].min()) for c in("mover","none","rev8","rev9")),"| SE factor median %.3f %.3f, 95%%: %.2f %.2f"%(*T[["f8","f9"]].median(),*T[["f8","f9"]].quantile(.95)))
    pd.set_option("display.width",250);print(T.sort_values("rev9").head(4).round(3).to_string());print(T.sort_values("rev8").head(3).round(3).to_string())
